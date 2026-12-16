"""Reference HTTP server for the notes API (Python standard library only)."""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    from .store import NoteStore, NotFoundError, ValidationError
except ImportError:  # run as a script
    from store import NoteStore, NotFoundError, ValidationError

MAX_BYTES = 64 * 1024
NOTE_PATH = re.compile(r"^/api/notes/([^/]+)$")


def _make_handler(store):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep test output quiet
            pass

        def _send(self, status, payload=None):
            self.send_response(status)
            if payload is None:
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            data = json.dumps(payload).encode("utf-8")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _error(self, status, code, message):
            self._send(status, {"error": {"code": code, "message": message}})

        def do_GET(self):
            if self.path == "/api/notes":
                return self._send(200, {"notes": store.list()})
            self._error(404, "NOT_FOUND", "Route not found")

        def do_POST(self):
            if self.path != "/api/notes":
                return self._error(404, "NOT_FOUND", "Route not found")
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BYTES:
                return self._error(400, "VALIDATION_ERROR", "Request too large")
            try:
                data = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(data, dict):
                    raise ValueError
            except ValueError:
                return self._error(400, "VALIDATION_ERROR", "Invalid JSON")
            try:
                note = store.create(data.get("title"), data.get("body", ""))
            except ValidationError as e:
                return self._error(400, "VALIDATION_ERROR", str(e))
            self._send(201, note)

        def do_DELETE(self):
            m = NOTE_PATH.match(self.path)
            if not m:
                return self._error(404, "NOT_FOUND", "Route not found")
            try:
                store.delete(m.group(1))
            except NotFoundError as e:
                return self._error(404, "NOT_FOUND", str(e))
            self._send(204)

    return Handler


def make_server(host="127.0.0.1", port=0):
    return ThreadingHTTPServer((host, port), _make_handler(NoteStore()))


if __name__ == "__main__":
    srv = make_server(port=8000)
    print("Notes API on http://127.0.0.1:8000")
    srv.serve_forever()
