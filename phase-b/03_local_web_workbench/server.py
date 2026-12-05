#!/usr/bin/env python3
"""Local-First Interactive Web Workbench Server (http://127.0.0.1:8787)."""
import json
import os
import subprocess
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

PHASE_B_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPO_ROOT = os.path.dirname(PHASE_B_ROOT)
TEMPLATES_DIR = os.path.join(REPO_ROOT, "templates")
WORKBENCH_HTML = os.path.join(os.path.dirname(__file__), "index.html")
SHOTBOOK_FILE = os.path.join(PHASE_B_ROOT, "workspace_shotbook.json")
VERIFY_SCRIPT = os.path.join(PHASE_B_ROOT, "06_qa_gate_b_and_delivery", "verify_video.py")

class WorkbenchHandler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _local_request(self):
        host = self.headers.get("Host", "")
        valid_hosts = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
        origin = self.headers.get("Origin")
        return host in valid_hosts and origin in (None, f"http://{host}")

    def _json(self, code, data):
        return self._send(code, json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        if not self._local_request():
            return self._json(403, {"error": "仅接受本地工作台请求"})
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            with open(WORKBENCH_HTML, "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if parsed.path == "/api/templates":
            os.makedirs(TEMPLATES_DIR, exist_ok=True)
            data = []
            for sid in sorted(os.listdir(TEMPLATES_DIR)):
                p = os.path.join(TEMPLATES_DIR, sid, "style_spec.md")
                if os.path.isfile(p):
                    with open(p, encoding="utf-8") as f:
                        content = f.read()
                    data.append({"style_id": sid, "content": content})
            return self._send(200, json.dumps({"templates": data}, ensure_ascii=False).encode())
        if parsed.path == "/api/shotbook":
            if os.path.isfile(SHOTBOOK_FILE):
                with open(SHOTBOOK_FILE, "rb") as f:
                    return self._send(200, f.read())
            return self._send(200, json.dumps({"shots": []}).encode())
        self._send(404, json.dumps({"error": "Not found"}).encode())

    def do_POST(self):
        if not self._local_request():
            return self._json(403, {"error": "仅接受本地工作台请求"})
        if self.headers.get_content_type() != "application/json":
            return self._json(415, {"error": "需要 JSON 请求"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2_000_000:
                return self._json(413, {"error": "本地表单内容大小超出范围"})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict):
                return self._json(400, {"error": "需要 JSON 对象"})
        except (ValueError, UnicodeError):
            return self._json(400, {"error": "无效 JSON"})
        parsed = urlparse(self.path)

        if parsed.path == "/api/templates":
            style_id = payload.get("style_id", "")
            content = payload.get("content", "")
            if not isinstance(style_id, str) or not isinstance(content, str):
                return self._json(400, {"error": "风格 ID 和内容必须为文本"})
            sid = "".join(c for c in style_id if c.isalnum() or c in ("-", "_"))
            if not sid or sid != style_id or len(sid) > 64:
                return self._send(400, json.dumps({"error": "Invalid style_id"}).encode())
            tdir = os.path.join(TEMPLATES_DIR, sid)
            os.makedirs(tdir, exist_ok=True)
            with open(os.path.join(tdir, "style_spec.md"), "w", encoding="utf-8") as f:
                f.write(content)
            return self._send(200, json.dumps({"status": "saved", "style_id": sid}).encode())

        if parsed.path == "/api/shotbook":
            with open(SHOTBOOK_FILE, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            return self._send(200, json.dumps({"status": "saved", "path": "workspace_shotbook.json"}).encode())

        if parsed.path == "/api/verify":
            mp4 = payload.get("mp4_path", "")
            if not isinstance(mp4, str) or not mp4.lower().endswith(".mp4") or not os.path.isfile(mp4):
                return self._send(400, json.dumps({"error": "MP4 file not found"}).encode())
            proc = subprocess.run([sys.executable, VERIFY_SCRIPT, os.path.abspath(mp4)], capture_output=True, text=True)
            return self._send(200, proc.stdout.encode()) if proc.stdout else self._json(422, {"error": proc.stderr})

        if parsed.path == "/api/git-sync":
            msg = payload.get("message", "chore: update style templates and shotbook")
            if not isinstance(msg, str) or not msg.strip():
                return self._json(400, {"error": "请输入提交说明"})
            commands = [
                ["git", "add", "--", "templates"],
                ["git", "commit", "--only", "-m", msg, "--", "templates"],
            ]
            try:
                for command in commands:
                    result = subprocess.run(command, cwd=REPO_ROOT, check=True, capture_output=True, text=True)
            except subprocess.CalledProcessError as error:
                return self._json(422, {"error": error.stderr or error.stdout})
            except OSError as error:
                return self._json(422, {"error": str(error)})
            return self._json(200, {"result": result.stdout})

        self._send(404, json.dumps({"error": "Not found"}).encode())

def main():
    port = int(os.environ.get("WORKBENCH_PORT", "8787"))
    url = f"http://127.0.0.1:{port}"
    print(f"Knowledge Video Workbench running at: {url}")
    HTTPServer(("127.0.0.1", port), WorkbenchHandler).serve_forever()

if __name__ == "__main__":
    main()
