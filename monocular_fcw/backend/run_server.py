"""
Khởi chạy server của hệ thống phân tích video camera hành trình.

    python backend/run_server.py            # chạy bình thường, tự mở trình duyệt
    python backend/run_server.py --dev      # chế độ phát triển: tự khởi động lại khi sửa code
    python backend/run_server.py --no-browser --port 8080
"""
import argparse
import sys
import threading
import webbrowser
from pathlib import Path

import uvicorn

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent
for p in (BACKEND_DIR, ROOT_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def main() -> None:
    parser = argparse.ArgumentParser(description="Server phân tích video camera hành trình")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--dev", action="store_true", help="Tự khởi động lại khi sửa code (chậm hơn)")
    parser.add_argument("--no-browser", action="store_true", help="Không tự mở trình duyệt")
    args = parser.parse_args()

    url = f"http://{args.host}:{args.port}"
    print("=" * 60)
    print(" PHÂN TÍCH VIDEO CAMERA HÀNH TRÌNH - ước lượng khoảng cách bằng camera đơn")
    print(f" Giao diện web : {url}")
    print(f" Tài liệu API  : {url}/docs")
    print(" Dừng server   : nhấn Ctrl+C")
    print("=" * 60)

    if not args.no_browser:
        threading.Timer(2.0, lambda: webbrowser.open(url)).start()

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.dev,
        reload_dirs=[str(BACKEND_DIR), str(ROOT_DIR / "src")] if args.dev else None,
        app_dir=str(BACKEND_DIR),
        log_level="info",
    )


if __name__ == "__main__":
    main()
