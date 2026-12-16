---
from: lead-developer
to: [backend-developer, frontend-developer]
feature: notes
stage: 03
status: done
inputs: [handoffs/notes/01-product-manager.md, handoffs/notes/02-solutions-architect.md]
---
## Summary
The notes feature is split into 3 backend and 3 frontend tasks. FE and BE can run in parallel:
the frontend builds against the API contract with a fake fetch until the backend is ready.

## Deliverables
- handoffs/notes/03-lead-developer.md

## Decisions
- BE-1 (store) before BE-2 (HTTP), so business rules are tested without HTTP.
- FE-1 (API client) first, so UI tasks use the real client with an injected fake fetch in tests.

## Open Questions
None

## Task Breakdown
| ID | Owner | Description | Files | Depends on | Acceptance check |
|---|---|---|---|---|---|
| BE-1 | backend-developer | NoteStore: create/list/delete with validation rules from contract | src/backend/store.py, tests/backend/test_store.py | – | unit tests for AC1–AC3, AC5 pass |
| BE-2 | backend-developer | HTTP server + routing, `make_server(host, port)` | src/backend/server.py, tests/backend/test_server.py | BE-1 | GET/POST/DELETE match contract incl. error bodies |
| BE-3 | backend-developer | Invalid JSON / oversized request handling | src/backend/server.py | BE-2 | 400 VALIDATION_ERROR on bad JSON and >64 KB |
| FE-1 | frontend-developer | `notesClient.js` per contract, incl. ApiError + client validation | src/frontend/notesClient.js, tests/frontend/notesClient.test.mjs | – | node --test passes with fake fetch |
| FE-2 | frontend-developer | Notes page: create form + validation messages | src/frontend/ | FE-1 | AC1–AC3 messages shown |
| FE-3 | frontend-developer | Notes list newest first + delete with "Note not found" handling | src/frontend/ | FE-1 | AC4, AC5 |

## Acceptance Checks
- [ ] Every task has an owner, files and a check
- [ ] No task changes the API contract
