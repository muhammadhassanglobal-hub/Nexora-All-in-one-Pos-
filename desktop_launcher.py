"""Nexora POS v5.0 — Windows Desktop Launcher with Permanent Local Disk Storage.

Serves the bundled Nexora POS web application locally on 127.0.0.1 using a
multi-threaded HTTP server, persists every shop's data safely on disk in
%LOCALAPPDATA%/NexoraPOS (preventing browser cache or port-change data loss),
and opens the app in a clean standalone Edge/Chrome desktop window.
"""

import http.server
import json
import os
import re
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
from pathlib import Path


def get_www_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "www"
    return Path(__file__).resolve().parent / "www"


def get_data_dir() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    else:
        base = Path.home() / ".local" / "share"
    d = base / "NexoraPOS" / "shops"
    d.mkdir(parents=True, exist_ok=True)
    return d


def safe_shop_id(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "_", (raw or "default").strip())
    return (cleaned[:64] or "default").lower()


def find_free_port(preferred: int = 8765) -> int:
    for port in (preferred, 8766, 8767, 0):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return s.getsockname()[1]
            except OSError:
                continue
    return 8765


DATA_DIR = get_data_dir()
WRITE_LOCK = threading.Lock()


class NexoraHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, code: int, obj) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/health":
            return self._send_json(200, {"ok": True, "mode": "desktop", "data_dir": str(DATA_DIR)})

        if parsed.path == "/api/shops":
            idx_file = DATA_DIR.parent / "shops_index.json"
            if idx_file.exists():
                try:
                    return self._send_json(200, json.loads(idx_file.read_text(encoding="utf-8")))
                except Exception:
                    pass
            return self._send_json(200, {"shops": [], "activeShopId": ""})

        if parsed.path == "/api/state":
            qs = urllib.parse.parse_qs(parsed.query)
            sid = safe_shop_id(qs.get("shop_id", ["default"])[0])
            f = DATA_DIR / f"{sid}.json"
            if f.exists():
                try:
                    return self._send_json(200, {"found": True, "state": json.loads(f.read_text(encoding="utf-8"))})
                except Exception as exc:
                    return self._send_json(500, {"found": False, "error": str(exc)})
            return self._send_json(200, {"found": False, "state": None})

        return super().do_GET()

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length > 0 else b"{}"

        if parsed.path == "/api/shops":
            try:
                data = json.loads(body.decode("utf-8"))
                idx_file = DATA_DIR.parent / "shops_index.json"
                tmp = DATA_DIR.parent / "shops_index.json.tmp"
                with WRITE_LOCK:
                    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                    os.replace(tmp, idx_file)
                return self._send_json(200, {"ok": True})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if parsed.path == "/api/state":
            qs = urllib.parse.parse_qs(parsed.query)
            sid = safe_shop_id(qs.get("shop_id", ["default"])[0])
            try:
                data = json.loads(body.decode("utf-8"))
                f = DATA_DIR / f"{sid}.json"
                tmp = DATA_DIR / f"{sid}.json.tmp"
                with WRITE_LOCK:
                    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                    os.replace(tmp, f)
                return self._send_json(200, {"ok": True, "shop_id": sid})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        return self._send_json(404, {"ok": False, "error": "Not found"})


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def open_app_window(url: str) -> None:
    candidates = [
        shutil.which("msedge"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for exe in candidates:
        if exe and os.path.exists(exe):
            try:
                subprocess.Popen([exe, f"--app={url}", "--window-size=1360,840"])
                return
            except OSError:
                pass
    webbrowser.open(url)


def main() -> None:
    www_dir = get_www_dir()
    os.chdir(www_dir)
    port = find_free_port(8765)
    url = f"http://127.0.0.1:{port}/index.html"

    httpd = ThreadingHTTPServer(("127.0.0.1", port), NexoraHandler)

    print("======================================================")
    print("  Nexora POS v5.0 — Multi-Shop & Multi-Branch Server")
    print(f"  URL:       {url}")
    print(f"  Data Dir:  {DATA_DIR}")
    print("  Keep this window open while using Nexora POS")
    print("======================================================")

    threading.Timer(0.6, open_app_window, args=(url,)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
