"""Kiểu dữ liệu vào/ra của API (Pydantic)."""
from typing import List, Optional

from pydantic import BaseModel


class DetectionDetail(BaseModel):
    obj_id: int
    class_name: str
    confidence: float
    distance_z: float                 # Z hệ thống dùng
    distance_x: float
    z_ground: Optional[float] = None  # phương pháp chiếu mặt đường
    z_size: float                     # phương pháp kích thước mẫu
    distance_range: str
    is_truncated: bool
    estimation_method: str
    alert: Optional[str] = None
    bbox: List[int]


class ImageAnalysisResult(BaseModel):
    annotated_image: str
    image_width: int
    image_height: int
    yolo_ms: float
    total_ms: float
    hardware_summary: str
    object_count: int
    min_z: Optional[float] = None
    detections: List[DetectionDetail]


class VideoListItem(BaseModel):
    filename: str
    size_mb: float
    relative_path: str
