"""
Configuration and constants for Monocular FCW System.
"""
from pathlib import Path
from pydantic import BaseModel

# Project directory paths
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
BASE_DIR = BACKEND_DIR.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"
LOGS_DIR = OUTPUTS_DIR / "logs"
CHARTS_DIR = OUTPUTS_DIR / "charts"
VIDEOS_DIR = OUTPUTS_DIR / "videos"
CUSTOM_DATA_DIR = DATA_DIR / "custom_data"
FRONTEND_DIR = BASE_DIR / "frontend"
MODELS_DIR = BASE_DIR / "models"          # trọng số YOLOv8 (*.pt)

# Ensure runtime directories exist
LOGS_DIR.mkdir(parents=True, exist_ok=True)
CHARTS_DIR.mkdir(parents=True, exist_ok=True)
VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
CUSTOM_DATA_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)

class CameraSettings(BaseModel):
    """Thông số camera mặc định: camera P2 của KITTI."""
    fx: float = 721.5377
    fy: float = 721.5377
    cx: float = 609.5593
    cy: float = 172.8540
    height_m: float = 1.65


class ADASSettings(BaseModel):
    default_model: str = "yolov8n.pt"
    confidence_threshold: float = 0.35


camera_settings = CameraSettings()
adas_settings = ADASSettings()
