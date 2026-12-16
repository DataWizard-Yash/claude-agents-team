---
from: solutions-architect
to: [lead-developer, backend-developer, frontend-developer]
feature: notes
stage: 02
status: done
inputs: [handoffs/notes/01-product-manager.md]
---
## Summary
A small REST API served by a Python standard-library HTTP server, with an in-memory store, plus a
JavaScript API client used by the frontend. No database for v1: the PM scope has no persistence
requirement across restarts and no multi-user support. The contract below is binding for both sides.

## Deliverables
- handoffs/notes/02-solutions-architect.md

## Decisions
- Python stdlib `http.server` (ThreadingHTTPServer): zero dependencies, enough for single-user v1.
- In-memory store per server instance: matches scope (no login, no multi-user); swapping to SQLite later only touches the store class.
- Validation happens on BOTH client (fast feedback) and server (source of truth).
- UUID4 string ids, so ids can't be guessed by counting.

## Open Questions
None

## Architecture
- `src/backend/server.py`: HTTP routing + JSON in/out. Exposes `make_server(host="127.0.0.1", port=0)` returning a started-ready `ThreadingHTTPServer` (caller runs `serve_forever()`), each with its own empty in-memory store.
- `src/backend/store.py`: `NoteStore` class (create, list, delete); pure logic, unit-testable.
- `src/frontend/notesClient.js`: ES module API client used by UI components.
- `src/frontend/` UI: notes page with form, list, delete buttons.

## API Contract
Note object:
```
Note = { id: string (uuid4), title: string (1-120 chars, trimmed), body: string (0-5000 chars), created_at: string (ISO-8601 UTC, e.g. "2026-12-17T10:00:00Z") }
Error = { error: { code: "VALIDATION_ERROR" | "NOT_FOUND", message: string } }
```
| Method | Path | Request body | Success | Errors |
|---|---|---|---|---|
| GET | /api/notes | – | 200 `{ "notes": Note[] }` newest first | – |
| POST | /api/notes | `{ "title": string, "body"?: string }` | 201 `Note` | 400 `Error` VALIDATION_ERROR ("Title is required", "Title must be 120 characters or fewer", "Body must be 5000 characters or fewer", invalid JSON) |
| DELETE | /api/notes/{id} | – | 204 (empty body) | 404 `Error` NOT_FOUND ("Note not found") |

All responses with a body use `Content-Type: application/json`.

Frontend client (`src/frontend/notesClient.js`):
```
export class ApiError extends Error { status: number; code: string }
export function createNotesClient(baseUrl: string, fetchImpl = globalThis.fetch): {
  listNotes(): Promise<Note[]>,
  createNote(input: { title: string, body?: string }): Promise<Note>,
  deleteNote(id: string): Promise<void>
}
```
- Non-2xx responses throw `ApiError` with the HTTP status and the server's `error.code` and `error.message`.
- `createNote` validates the title first (trimmed, 1–120 chars) and throws `ApiError(status 0, code "VALIDATION_ERROR")` WITHOUT calling fetch when invalid.

## Data Model
In memory: `dict[str, Note]` keyed by id. Ordering by `created_at` descending, ties broken by insertion order (newest first).

## Requirements Traceability
| Criterion | Component |
|---|---|
| AC1 | POST /api/notes, NoteStore.create, notesClient.createNote, form UI |
| AC2 | server + client validation, VALIDATION_ERROR "Title is required" |
| AC3 | server + client validation, VALIDATION_ERROR "Title must be 120 characters or fewer" |
| AC4 | GET /api/notes (newest first), list UI |
| AC5 | DELETE /api/notes/{id}, NOT_FOUND "Note not found" |

## Risks
- Data lost on restart: accepted for v1 (no persistence requirement); store is isolated for a later swap.
- Large bodies: capped at 5000 chars server-side; requests over 64 KB rejected with 400.

## Acceptance Checks
- [ ] Every AC maps to a component
- [ ] Every contract field has a type
- [ ] Every error has a code and message
