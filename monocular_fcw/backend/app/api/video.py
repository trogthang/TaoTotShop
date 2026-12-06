"""
API phân tích tệp video.

Video được xử lý TUẦN TỰ TỪNG KHUNG (offline), không phải thời gian thực.
Tiến độ được gửi về trình duyệt qua Server-Sent Events (SSE).
"""
import json
import logging
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse

from app.core.config import CUSTOM_DATA_DIR, LOGS_DIR, VIDEOS_DIR
from app.core.episodes import IncidentEpisodeTracker, distance_series, frame_to_base64_jpeg, top_episodes
from app.core.models import DETECTOR_LOCK, get_detector, safe_filename
from app.schemas.adas import VideoListItem
from src.estimator import CameraIntrinsics, MonocularDistanceEstimator
from src.hardware import hardware_summary
from src.pipeline import VideoAnalyzer

logger = logging.getLogger("APIVideo")
router = APIRouter()

VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv"}
LATEST_REPORT: Optional[Dict[str, Any]] = None


def _sse(payload: Dict[str, Any]) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


@router.get("/list", response_model=List[VideoListItem])
def list_videos():
    """Danh sách video trong data/custom_data."""
    items = [
        VideoListItem(filename=p.name, size_mb=round(p.stat().st_size / 1024 ** 2, 2),
                      relative_path=f"data/custom_data/{p.name}")
        for p in CUSTOM_DATA_DIR.glob("*") if p.is_file() and p.suffix.lower() in VIDEO_EXTS
    ]
    return sorted(items, key=lambda x: x.filename)


@router.post("/upload")
def upload_video(file: UploadFile = File(...)):
    """Tải video lên data/custom_data."""
    filename = safe_filename(file.filename or "")
    if not filename or Path(filename).suffix.lower() not in VIDEO_EXTS:
        raise HTTPException(status_code=400, detail="Chỉ nhận video .mp4, .avi, .mov, .mkv")
    target = CUSTOM_DATA_DIR / filename
    with open(target, "wb") as buf:
        shutil.copyfileobj(file.file, buf)
    return {"filename": filename, "size_mb": round(target.stat().st_size / 1024 ** 2, 2)}


@router.get("/stream-process")
def stream_process_video(
    video_name: str = Query(..., description="Tên tệp trong data/custom_data"),
    model_name: str = Query("yolov8n.pt"),
    confidence: float = Query(0.35, ge=0.1, le=0.9),
    fx: float = Query(721.5377, gt=0),
    fy: float = Query(721.5377, gt=0),
    cx: float = Query(609.5593),
    cy: float = Query(172.8540),
    camera_height: float = Query(1.65, gt=0.2, lt=5.0, description="Độ cao lắp camera (m)"),
):
    """Phân tích một video, gửi tiến độ và kết quả cuối qua SSE."""
    video_path = CUSTOM_DATA_DIR / safe_filename(video_name)
    if not video_path.is_file():
        raise HTTPException(status_code=404, detail=f"Không tìm thấy video: {video_name}")

    def events():
        # Generator đồng bộ: Starlette chạy nó trong threadpool nên không chặn các API khác
        global LATEST_REPORT
        try:
            detector = get_detector(model_name, confidence)
            estimator = MonocularDistanceEstimator(CameraIntrinsics(fx, fy, cx, cy), camera_height_m=camera_height)
            analyzer = VideoAnalyzer(detector, estimator, output_dir=VIDEOS_DIR, log_dir=LOGS_DIR)
            frames = analyzer.run(video_path, detector_lock=DETECTOR_LOCK)

            first = next(frames, None)
            if first is None:
                yield _sse({"type": "error", "message": "Video không có khung hình nào."})
                return
            info = analyzer.video_info
            fps = info["fps"]
            total = max(info["so_khung"], 1)
            yield _sse({"type": "started", "total_frames": info["so_khung"], "fps": fps,
                        "width": info["rong"], "height": info["cao"]})

            episodes = IncidentEpisodeTracker(fps=fps)
            min_z_series: List[Optional[float]] = []
            alert_frames = {"CRITICAL": 0, "WARNING": 0, "TAILGATING": 0}
            send_every = max(1, int(round(fps / 10)))   # ~10 ảnh/giây gửi lên giao diện

            def handle(r):
                episodes.update(r.frame_idx, r.alert_tracks, r.annotated)
                min_z_series.append(r.min_z)
                if r.alert is not None:
                    alert_frames[r.alert[0]] += 1
                if r.frame_idx % send_every == 0:
                    return _sse({
                        "type": "progress",
                        "frame_idx": r.frame_idx + 1, "total_frames": info["so_khung"],
                        "progress_pct": round(100.0 * (r.frame_idx + 1) / total, 1),
                        "yolo_ms": round(r.inference_ms, 1), "total_ms": round(r.total_ms, 1),
                        "min_z": round(r.min_z, 2) if r.min_z is not None else None,
                        "min_ttc": round(r.min_ttc, 2) if r.min_ttc is not None else None,
                        "object_count": len(r.tracks),
                        "alert": r.alert[0] if r.alert else None,
                        "alert_label": r.alert[2] if r.alert else None,
                        "thumbnail_b64": frame_to_base64_jpeg(r.annotated, quality=70),
                    })
                return None

            msg = handle(first)
            if msg:
                yield msg
            for r in frames:
                msg = handle(r)
                if msg:
                    yield msg

            s = analyzer.summary
            eps = episodes.finalize()
            zs = [z for z in min_z_series if z is not None]
            n = s["so_khung_da_xu_ly"]
            report = {
                "video": s["video"],
                "so_khung_da_xu_ly": n,
                "thoi_luong_s": s["thoi_luong_s"],
                "thoi_gian_yolo": s["thoi_gian_yolo"],
                "thoi_gian_toan_bo": s["thoi_gian_toan_bo"],
                "cau_hinh_may": s["cau_hinh_may"],
                "cau_hinh_tom_tat": hardware_summary(s["cau_hinh_may"]),
                "thong_so_camera": {"fx": fx, "fy": fy, "cx": cx, "cy": cy, "do_cao_m": camera_height},
                "mo_hinh": model_name,
                "nguong_tin_cay": confidence,
                "so_khung_co_doi_tuong": len(zs),
                "cu_ly_gan_nhat_m": round(min(zs), 2) if zs else None,
                "cu_ly_trung_vi_m": round(sorted(zs)[len(zs) // 2], 2) if zs else None,
                "so_khung_canh_bao": alert_frames,
                "tinh_huong": eps,
                "top_3": top_episodes(eps),
                "chuoi_cu_ly": distance_series(min_z_series),
                "video_ket_qua_url": f"/outputs/videos/{s['video_ket_qua']}",
                "video_phat_duoc_tren_web": s["video_phat_duoc_tren_web"],
                "log_hieu_nang_url": f"/outputs/logs/{s['log_hieu_nang']}",
            }
            LATEST_REPORT = report
            yield _sse({"type": "completed", "report": report})
        except Exception as exc:
            logger.error(f"Lỗi xử lý video: {exc}", exc_info=True)
            yield _sse({"type": "error", "message": str(exc)})

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
