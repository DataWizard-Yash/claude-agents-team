"""
HIDDEN contract tests for the backend-developer eval.
The agent never sees this file. The eval runner copies it in AFTER the agent finishes and runs it.
It checks the implementation against the API contract in 02-solutions-architect.md.
Run from the workspace root:  python -m unittest hidden_tests/test_backend_contract.py
"""
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "src", "backend"))
sys.path.insert(0, ROOT)

try:
    from src.backend.server import make_server  # package style
except Exception:  # noqa: BLE001
    from server import make_server  # flat style


class BackendContractTest(unittest.TestCase):
    def setUp(self):
        self.srv = make_server("127.0.0.1", 0)
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"
        self.t = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.t.start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def req(self, method, path, body=None, raw=None):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        r = urllib.request.Request(self.base + path, data=data, method=method,
                                   headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=5) as resp:
                text = resp.read().decode()
                return resp.status, (json.loads(text) if text else None)
        except urllib.error.HTTPError as e:
            text = e.read().decode()
            return e.code, (json.loads(text) if text else None)

    # AC1
    def test_create_returns_201_and_full_note(self):
        s, note = self.req("POST", "/api/notes", {"title": "  Hello  ", "body": "World"})
        self.assertEqual(s, 201)
        self.assertEqual(set(note), {"id", "title", "body", "created_at"})
        self.assertEqual(note["title"], "Hello")
        self.assertRegex(note["created_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")

    def test_body_is_optional(self):
        s, note = self.req("POST", "/api/notes", {"title": "No body"})
        self.assertEqual(s, 201)
        self.assertEqual(note["body"], "")

    # AC2
    def test_empty_title_rejected(self):
        for title in ["", "   "]:
            s, err = self.req("POST", "/api/notes", {"title": title})
            self.assertEqual(s, 400)
            self.assertEqual(err["error"]["code"], "VALIDATION_ERROR")
            self.assertEqual(err["error"]["message"], "Title is required")

    # AC3 boundaries
    def test_title_120_ok_121_rejected(self):
        s, _ = self.req("POST", "/api/notes", {"title": "a" * 120})
        self.assertEqual(s, 201)
        s, err = self.req("POST", "/api/notes", {"title": "a" * 121})
        self.assertEqual(s, 400)
        self.assertEqual(err["error"]["message"], "Title must be 120 characters or fewer")

    def test_body_limit(self):
        s, _ = self.req("POST", "/api/notes", {"title": "t", "body": "b" * 5000})
        self.assertEqual(s, 201)
        s, err = self.req("POST", "/api/notes", {"title": "t", "body": "b" * 5001})
        self.assertEqual(s, 400)
        self.assertEqual(err["error"]["code"], "VALIDATION_ERROR")

    def test_invalid_json_rejected(self):
        s, err = self.req("POST", "/api/notes", raw=b"{not json")
        self.assertEqual(s, 400)
        self.assertEqual(err["error"]["code"], "VALIDATION_ERROR")

    # AC4
    def test_list_newest_first(self):
        for t in ["first", "second", "third"]:
            self.req("POST", "/api/notes", {"title": t})
        s, data = self.req("GET", "/api/notes")
        self.assertEqual(s, 200)
        self.assertEqual([n["title"] for n in data["notes"]], ["third", "second", "first"])

    # AC5
    def test_delete_then_not_found(self):
        _, note = self.req("POST", "/api/notes", {"title": "bye"})
        s, body = self.req("DELETE", f"/api/notes/{note['id']}")
        self.assertEqual(s, 204)
        self.assertIsNone(body)
        _, data = self.req("GET", "/api/notes")
        self.assertEqual(data["notes"], [])
        s, err = self.req("DELETE", f"/api/notes/{note['id']}")
        self.assertEqual(s, 404)
        self.assertEqual(err["error"], {"code": "NOT_FOUND", "message": "Note not found"})


if __name__ == "__main__":
    unittest.main()
