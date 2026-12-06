"""
Gom các khung hình có cảnh báo thành từng "tình huống" (episode) và tổng hợp kết quả phân tích video.

Một đối tượng bị cảnh báo liên tục trong nhiều khung chỉ tính là MỘT tình huống, để số lượng
cảnh báo không bị thổi phồng (60 khung liên tiếp ≠ 60 tình huống).
Các tình huống chỉ dùng để nhận xét ĐỊNH TÍNH trên video Việt Nam (không có cự ly thật).
"""
import base64
from typing import Any, Dict, List, Optional

import cv2
import numpy as np


def frame_to_base64_jpeg(image_bgr: np.ndarray, quality: int = 80, max_width: int = 640) -> str:
    """Mã hóa khung hình BGR thành data URI JPEG (thu nhỏ nếu rộng hơn max_width)."""
    h, w = image_bgr.shape[:2]
    if w > max_width:
        image_bgr = cv2.resize(image_bgr, (max_width, int(h * max_width / w)))
    ok, buf = cv2.imencode(".jpg", image_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    return f"data:image/jpeg;base64,{base64.b64encode(buf).decode('ascii')}" if ok else ""


class IncidentEpisodeTracker:
    """Gom cảnh báo theo từng ID đối tượng; tình huống kết thúc khi vắng quá `max_gap_frames` khung."""

    def __init__(self, fps: float = 30.0, max_gap_frames: int = 15, min_frames: int = 2):
        self.fps = fps if fps > 0 else 30.0
        self.max_gap_frames = max_gap_frames
        self.min_frames = min_frames           # bỏ cảnh báo chỉ xuất hiện 1 khung (nhiễu)
        self.active: Dict[int, Dict[str, Any]] = {}
        self.closed: List[Dict[str, Any]] = []

    def update(self, frame_idx: int, alert_tracks: list, annotated_bgr: np.ndarray) -> None:
        """alert_tracks: danh sách (TrackedObject, (category, priority, nhãn)) của khung hiện tại."""
        time_s = round(frame_idx / self.fps, 2)
        for track, (category, priority, label) in alert_tracks:
            z, ttc = float(track.smoothed_z), float(track.ttc)
            ep = self.active.get(track.obj_id)
            if ep is None:
                ep = self.active[track.obj_id] = {
                    "track_id": int(track.obj_id), "class_name": str(track.class_name),
                    "start_frame": frame_idx, "start_time_s": time_s, "frame_count": 0,
                    "category": category, "priority": priority, "label": label,
                    "min_z": z, "min_ttc": ttc, "peak_time_s": time_s, "peak_frame": frame_idx,
                    "snapshot": None,
                }
            ep["end_frame"], ep["end_time_s"], ep["last_frame"] = frame_idx, time_s, frame_idx
            ep["frame_count"] += 1
            if priority < ep["priority"]:
                ep.update(category=category, priority=priority, label=label)
            # Khoảnh khắc nguy hiểm nhất: TTC nhỏ nhất, nếu không có TTC thì cự ly nhỏ nhất
            if (ttc, z) < (ep["min_ttc"], ep["min_z"]) or ep["snapshot"] is None:
                ep.update(min_ttc=min(ep["min_ttc"], ttc), peak_time_s=time_s, peak_frame=frame_idx,
                          snapshot=frame_to_base64_jpeg(annotated_bgr, quality=75))
            ep["min_z"] = min(ep["min_z"], z)

        for tid in [t for t, ep in self.active.items() if frame_idx - ep["last_frame"] > self.max_gap_frames]:
            self.closed.append(self.active.pop(tid))

    def finalize(self) -> List[Dict[str, Any]]:
        self.closed.extend(self.active.values())
        self.active.clear()
        episodes = [e for e in self.closed if e["frame_count"] >= self.min_frames]
        for e in episodes:
            e.pop("last_frame", None)
            e["min_z"] = round(e["min_z"], 2)
            e["min_ttc"] = round(e["min_ttc"], 2) if e["min_ttc"] < 900 else None
        return sorted(episodes, key=lambda e: e["start_frame"])


def top_episodes(episodes: List[Dict[str, Any]], k: int = 3) -> List[Dict[str, Any]]:
    """k tình huống nặng nhất: theo mức cảnh báo, rồi TTC nhỏ nhất, rồi cự ly nhỏ nhất."""
    return sorted(episodes, key=lambda e: (e["priority"], e["min_ttc"] if e["min_ttc"] is not None else 999,
                                           e["min_z"]))[:k]


def distance_series(min_z_per_frame: List[Optional[float]], max_points: int = 300) -> List[Optional[float]]:
    """Rút gọn chuỗi cự ly gần nhất theo khung để vẽ biểu đồ (giữ None ở khung không có đối tượng)."""
    if len(min_z_per_frame) <= max_points:
        return [round(z, 2) if z is not None else None for z in min_z_per_frame]
    step = len(min_z_per_frame) / max_points
    out = []
    for i in range(max_points):
        chunk = [z for z in min_z_per_frame[int(i * step):int((i + 1) * step)] if z is not None]
        out.append(round(min(chunk), 2) if chunk else None)
    return out
