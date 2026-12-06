"""
API đánh giá KITTI: đọc kết quả do src/evaluator.py xuất ra (outputs/logs) và cho phép chạy lại.
Không có dữ liệu thật thì trả về has_data = False (không bao giờ sinh số giả).
"""
import csv
import json
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException

from app.core.config import DATA_DIR, LOGS_DIR, OUTPUTS_DIR
from app.core.models import DETECTOR_LOCK, resolve_model_path

logger = logging.getLogger("APIKitti")
router = APIRouter()


def _read_csv(name: str, limit: Optional[int] = None):
    path = LOGS_DIR / name
    if not path.is_file():
        return []
    with open(path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[:limit] if limit else rows


@router.get("/status")
def kitti_status():
    """Số ảnh/nhãn KITTI hiện có trong data/kitti."""
    root = DATA_DIR / "kitti"
    count = lambda sub, pat: len(list((root / sub).glob(pat))) if (root / sub).is_dir() else 0
    return {"so_anh": count("image_2", "*.png") + count("image_2", "*.jpg"),
            "so_nhan": count("label_2", "*.txt"), "so_calib": count("calib", "*.txt")}


@router.get("/summary")
def get_kitti_summary():
    """Bảng MAE theo dải × phương pháp và thông tin lần chạy (cấu hình máy, thời gian xử lý)."""
    rows = _read_csv("kitti_metrics.csv")
    info_path = LOGS_DIR / "kitti_run_info.json"
    info = json.loads(info_path.read_text(encoding="utf-8")) if info_path.is_file() else None
    return {"has_data": bool(rows) and info is not None, "rows": rows, "run_info": info}


@router.get("/matches")
def get_kitti_matches(limit: int = 50):
    """Đối chiếu từng đối tượng: cự ly thật (KITTI) và cự ly ước lượng của từng phương pháp."""
    rows = _read_csv("kitti_matches.csv", limit)
    return {"has_data": bool(rows), "rows": rows}


@router.get("/frames")
def get_kitti_frames(limit: int = 30):
    rows = _read_csv("kitti_frames.csv", limit)
    return {"has_data": bool(rows), "rows": rows}


@router.post("/evaluate")
def run_evaluation(max_frames: Optional[int] = None):
    """Chạy đánh giá trên data/kitti (có thể mất nhiều phút với toàn bộ tập)."""
    from src.evaluator import KITTIBatchEvaluator
    try:
        evaluator = KITTIBatchEvaluator(kitti_root=DATA_DIR / "kitti", output_dir=OUTPUTS_DIR,
                                        model_path=resolve_model_path("yolov8n.pt"))
        with DETECTOR_LOCK:
            result = evaluator.run_kitti_evaluation(max_frames=max_frames)
        return {"status": "ok", "so_anh": result["run_info"]["so_anh"]}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error(f"Lỗi đánh giá KITTI: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Lỗi khi đánh giá KITTI: {exc}")
