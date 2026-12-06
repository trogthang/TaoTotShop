"""Các nhóm API."""
from fastapi import APIRouter

from app.api.image import router as image_router
from app.api.kitti import router as kitti_router
from app.api.report import router as report_router
from app.api.video import router as video_router

api_router = APIRouter()
api_router.include_router(video_router, prefix="/video", tags=["Phân tích video"])
api_router.include_router(report_router, prefix="/report", tags=["Kết quả phân tích video"])
api_router.include_router(image_router, prefix="/image", tags=["Phân tích ảnh tĩnh"])
api_router.include_router(kitti_router, prefix="/kitti", tags=["Đánh giá KITTI"])
