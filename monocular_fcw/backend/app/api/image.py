"""API phân tích một ảnh tĩnh: hiển thị cự ly của từng đối tượng theo cả hai phương pháp."""
import logging
import time
from typing import Optional

import cv2
import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.config import DATA_DIR
from app.core.episodes import frame_to_base64_jpeg
from app.core.models import DETECTOR_LOCK, get_detector
from app.schemas.adas import DetectionDetail, ImageAnalysisResult
from src import alerts
from src.estimator import CameraIntrinsics, MonocularDistanceEstimator
from src.hardware import get_hardware_info, hardware_summary
from src.tracker import FCWTracker
from src.visualizer import FCWVisualizer

logger = logging.getLogger("APIImage")
router = APIRouter()


@router.post("/analyze", response_model=ImageAnalysisResult)
def analyze_image(
    file: Optional[UploadFile] = File(None),
    use_sample: bool = Form(False),
    model_name: str = Form("yolov8n.pt"),
    confidence: float = Form(0.35),
    fx: float = Form(721.5377),
    fy: float = Form(721.5377),
    cx: float = Form(609.5593),
    cy: float = Form(172.8540),
    camera_height: float = Form(1.65),
):
    if use_sample or file is None:
        sample = DATA_DIR / "sample_road.jpg"
        if not sample.is_file():
            raise HTTPException(status_code=404, detail="Không tìm thấy ảnh mẫu data/sample_road.jpg")
        image = cv2.imread(str(sample))
    else:
        image = cv2.imdecode(np.frombuffer(file.file.read(), np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(status_code=400, detail="Không đọc được ảnh.")

    detector = get_detector(model_name, confidence)
    estimator = MonocularDistanceEstimator(CameraIntrinsics(fx, fy, cx, cy), camera_height_m=camera_height)

    t0 = time.perf_counter()
    with DETECTOR_LOCK:
        inf = detector.detect_frame(image, frame_id=0)
    estimations = estimator.estimate_batch(inf.detections)
    total_ms = (time.perf_counter() - t0) * 1000.0

    tracks = FCWTracker().update(estimations, dt=1 / 30)
    annotated = FCWVisualizer().draw_detections_and_distances(image, tracks, inf.inference_time_ms)

    details = []
    for t in tracks:
        e = t.last_estimation
        alert = alerts.classify_track(t)
        details.append(DetectionDetail(
            obj_id=int(t.obj_id), class_name=e.class_name, confidence=round(e.confidence, 2),
            distance_z=round(e.distance_z, 2), distance_x=round(e.distance_x, 2),
            z_ground=round(e.z_ground, 2) if e.z_ground is not None else None,
            z_size=round(e.z_size, 2), distance_range=e.distance_range, is_truncated=e.is_truncated,
            estimation_method=e.estimation_method, alert=alert[0] if alert else None,
            bbox=[int(v) for v in e.bbox_xyxy],
        ))
    details.sort(key=lambda d: d.distance_z)

    hw = get_hardware_info(detector.device)
    return ImageAnalysisResult(
        annotated_image=frame_to_base64_jpeg(annotated, quality=85, max_width=1280),
        image_width=image.shape[1], image_height=image.shape[0],
        yolo_ms=round(inf.inference_time_ms, 1), total_ms=round(total_ms, 1),
        hardware_summary=hardware_summary(hw),
        object_count=len(details),
        min_z=details[0].distance_z if details else None,
        detections=details,
    )
