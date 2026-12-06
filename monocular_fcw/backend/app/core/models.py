"""
Bộ nhớ đệm (cache) mô hình YOLOv8 dùng chung cho các API.
- Trọng số được tìm/tải về thư mục models/ thay vì rải ở thư mục đang chạy.
- Mỗi mô hình chỉ nạp một lần (~1 giây) rồi dùng lại cho mọi request.
"""
import logging
import sys
import threading
from functools import lru_cache
from pathlib import Path

import numpy as np

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.detector import YOLOv8Detector
from app.core.config import BASE_DIR, MODELS_DIR

logger = logging.getLogger("ModelCache")

# Khóa để 2 request không gọi predict() trên cùng một model cùng lúc
DETECTOR_LOCK = threading.Lock()

ALLOWED_MODELS = {"yolov8n.pt", "yolov8s.pt", "yolov8m.pt"}


def safe_filename(name: str) -> str:
    """Chỉ giữ tên tệp, loại bỏ mọi thành phần thư mục (chống path traversal '../')."""
    return Path(name).name


def resolve_model_path(model_name: str) -> str:
    """
    Trả về đường dẫn trọng số trong models/.
    Nếu chưa có, Ultralytics sẽ tự tải về đúng vị trí này ở lần chạy đầu (cần internet).
    Tệp .pt cũ nằm ở thư mục gốc dự án (do phiên bản trước để lại) cũng được dùng lại.
    """
    name = safe_filename(model_name) or "yolov8n.pt"
    if name not in ALLOWED_MODELS:
        name = "yolov8n.pt"
    target = MODELS_DIR / name
    legacy = BASE_DIR / name
    if not target.is_file() and legacy.is_file():
        return str(legacy)
    return str(target)


@lru_cache(maxsize=3)
def _load_detector(model_path: str) -> YOLOv8Detector:
    return YOLOv8Detector(model_path=model_path)


def get_detector(model_name: str, confidence: float) -> YOLOv8Detector:
    """Trả về detector đã nạp sẵn, cập nhật ngưỡng confidence theo request."""
    detector = _load_detector(resolve_model_path(model_name))
    detector.conf_thresh = confidence
    return detector


def warm_up(model_name: str = "yolov8n.pt") -> None:
    """
    Nạp sẵn mô hình và chạy thử 1 ảnh trống khi server khởi động,
    để lần bấm "Bắt đầu xử lý" đầu tiên không phải chờ nạp mô hình.
    """
    try:
        detector = get_detector(model_name, 0.35)
        with DETECTOR_LOCK:
            detector.detect_frame(np.zeros((384, 640, 3), dtype=np.uint8), frame_id=-1)
        logger.info(f"Đã nạp sẵn mô hình {model_name} trên thiết bị: {detector.device}")
    except Exception as exc:  # không chặn server nếu chưa tải được trọng số
        logger.warning(f"Chưa nạp sẵn được mô hình ({exc}). Mô hình sẽ được nạp ở lần xử lý đầu tiên.")
