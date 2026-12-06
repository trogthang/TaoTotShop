"""
Ứng dụng FastAPI của hệ thống phân tích video camera hành trình.
Phục vụ các API xử lý (tiền tố /api) và giao diện web tĩnh (thư mục frontend/).
"""
import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import api_router
from app.core.config import DATA_DIR, FRONTEND_DIR, OUTPUTS_DIR, adas_settings
from app.core.models import warm_up

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
    datefmt="%H:%M:%S",
)
# Ultralytics in rất nhiều log mỗi khung hình -> chỉ giữ cảnh báo
logging.getLogger("ultralytics").setLevel(logging.WARNING)
logger = logging.getLogger("FCWApp")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info(f"Giao diện web: {FRONTEND_DIR}")
    # Nạp sẵn YOLOv8 ở luồng nền để server lên ngay, không phải chờ
    threading.Thread(target=warm_up, args=(adas_settings.default_model,), daemon=True).start()
    yield


app = FastAPI(
    title="API phân tích video camera hành trình",
    description="Ước lượng khoảng cách bằng camera đơn, phân tích video ngoại tuyến và đánh giá MAE trên KITTI.",
    version="3.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def no_stale_static_files(request: Request, call_next):
    """
    Bắt trình duyệt kiểm tra lại HTML/CSS/JS và biểu đồ mỗi lần tải trang.
    Không có header này, trình duyệt có thể dùng CSS cũ trong bộ nhớ đệm sau khi cập nhật giao diện
    (gây lỗi HTML mới + CSS cũ). File không đổi vẫn trả về 304 nên không tốn băng thông.
    """
    response = await call_next(request)
    if not request.url.path.startswith("/api"):
        response.headers["Cache-Control"] = "no-cache"
    return response


app.include_router(api_router, prefix="/api")

if OUTPUTS_DIR.exists():
    app.mount("/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")
if DATA_DIR.exists():
    app.mount("/data", StaticFiles(directory=str(DATA_DIR)), name="data")
# Giao diện web gắn ở "/" (phải đặt cuối cùng)
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
