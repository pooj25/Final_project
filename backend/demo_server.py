from __future__ import annotations

import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.app.services.detector import MODEL_VERSION, predict_news


class DemoHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/health":
            self.send_json({"status": "ok", "model_version": MODEL_VERSION})
            return
        if self.path == "/" or self.path.startswith("/src/"):
            self.serve_frontend_file()
            return
        self.send_json({"error": "Not found"}, status=404)

    def do_POST(self) -> None:
        if self.path != "/predict":
            self.send_json({"error": "Not found"}, status=404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            result = predict_news(
                payload.get("title", ""),
                payload.get("article", ""),
                payload.get("comments", []),
            )
            self.send_json(result.to_dict())
        except Exception as exc:
            self.send_json({"error": str(exc)}, status=400)

    def send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_cors_headers()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def serve_frontend_file(self) -> None:
        if self.path == "/":
            file_path = ROOT / "frontend" / "index.html"
        else:
            file_path = ROOT / "frontend" / self.path.lstrip("/")

        try:
            resolved = file_path.resolve()
            frontend_root = (ROOT / "frontend").resolve()
            if frontend_root not in resolved.parents and resolved != frontend_root:
                raise FileNotFoundError
            body = resolved.read_bytes()
            content_type = mimetypes.guess_type(str(resolved))[0] or "application/octet-stream"
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except FileNotFoundError:
            self.send_json({"error": "Frontend file not found"}, status=404)


def main() -> None:
    port = int(os.environ.get("DEMO_PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), DemoHandler)
    print(f"Demo API running at http://127.0.0.1:{port}")
    print(f"Open http://127.0.0.1:{port} in your browser.")
    server.serve_forever()


if __name__ == "__main__":
    main()
