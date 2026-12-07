"""HTTP server and static UI for the local synthetic demonstrator."""
from __future__ import annotations
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from .workflow import WorkflowStore, WorkflowError, public_approval

STORE = WorkflowStore()
ROOT = Path(__file__).resolve().parents[1]

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload, content_type="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 100_000:
            raise WorkflowError("Request body too large", 413)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            raise WorkflowError("Invalid JSON")

        if not isinstance(body, dict):
            raise WorkflowError("Request body must be a JSON object")

        return body

    def do_GET(self):
        path = urlparse(self.path).path
        try:
            if path == "/" or path == "/index.html":
                self._send(200, (ROOT / "web" / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/approvals":
                self._send(200, [public_approval(a) for a in STORE.approvals.values()])
            elif path.startswith("/api/approvals/"):
                approval_id = path.rsplit("/", 1)[-1]
                self._send(200, public_approval(STORE.get(approval_id)))
            elif path == "/api/audit":
                self._send(200, {"valid": STORE.verify_audit_chain(), "events": STORE.audit()})
            elif path == "/health":
                self._send(200, {"status": "ok", "mode": "synthetic-demo"})
            else:
                self._send(404, {"error": "Not found"})
        except WorkflowError as e:
            self._send(e.status, {"error": str(e)})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = self._body()
            if path == "/api/proposals":
                a = STORE.create(body)
                self._send(201, public_approval(a))
            elif path.startswith("/api/approvals/") and path.endswith("/decision"):
                approval_id = path.split("/")[-2]
                a = STORE.decide(approval_id, body.get("decision", ""),
                    self.headers.get("X-Demo-Reviewer", ""),
                    self.headers.get("X-Demo-Role", ""), body.get("comment", ""))
                self._send(200, public_approval(a))
            elif path.startswith("/api/approvals/") and path.endswith("/execute"):
                approval_id = path.split("/")[-2]
                self._send(200, public_approval(STORE.execute(approval_id)))
            else:
                self._send(404, {"error": "Not found"})
        except WorkflowError as e:
            self._send(e.status, {"error": str(e)})

    def log_message(self, fmt, *args):
        print("[http] " + fmt % args)

if __name__ == "__main__":
    host = os.environ.get("EASL_HOST", "127.0.0.1")
    port = int(os.environ.get("EASL_PORT", "8080"))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Enterprise Agent Safety Lab: http://{host}:{port}")
    print("Local-only synthetic demo. Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
