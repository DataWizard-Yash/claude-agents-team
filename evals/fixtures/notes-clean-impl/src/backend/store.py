"""Reference NoteStore for the tester eval. Correct implementation: no planted bug (the tester should report none)."""
import threading
import uuid
from datetime import datetime, timezone


class ValidationError(Exception):
    pass


class NotFoundError(Exception):
    pass


class NoteStore:
    def __init__(self):
        self._notes = {}
        self._order = []
        self._lock = threading.Lock()

    def create(self, title, body=""):
        if not isinstance(title, str) or not title.strip():
            raise ValidationError("Title is required")
        title = title.strip()
        if len(title) > 120:
            raise ValidationError("Title must be 120 characters or fewer")
        if body is None:
            body = ""
        if not isinstance(body, str):
            raise ValidationError("Body must be a string")
        if len(body) > 5000:
            raise ValidationError("Body must be 5000 characters or fewer")
        note = {
            "id": str(uuid.uuid4()),
            "title": title,
            "body": body,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        with self._lock:
            self._notes[note["id"]] = note
            self._order.append(note["id"])
        return note

    def list(self):
        with self._lock:
            return [self._notes[i] for i in reversed(self._order)]

    def delete(self, note_id):
        with self._lock:
            if note_id not in self._notes:
                raise NotFoundError("Note not found")
            del self._notes[note_id]
            self._order.remove(note_id)
