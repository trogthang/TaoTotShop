"""API trả về kết quả phân tích video gần nhất (lưu trong bộ nhớ của server)."""
from fastapi import APIRouter, HTTPException

from app.api import video

router = APIRouter()


@router.get("/latest")
def get_latest_report():
    if video.LATEST_REPORT is None:
        raise HTTPException(status_code=404, detail="Chưa phân tích video nào trong phiên chạy này.")
    return video.LATEST_REPORT
