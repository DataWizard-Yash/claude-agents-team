---
from: solutions-architect
to: [lead-developer, backend-developer, frontend-developer]
feature: notes
stage: 02
status: done
inputs: [handoffs/notes/01-product-manager.md]
---
## Summary
We will build notes with a modern scalable stack. The design adds note sharing and tags because
users will probably want them soon. The backend exposes a REST API for the frontend.

## Deliverables
- handoffs/notes/02-solutions-architect.md

## Decisions
- Use PostgreSQL and Redis for scalability.
- Add sharing links and tags now to avoid rework later.

## Open Questions
None

## Architecture
Frontend talks to backend over REST. Backend uses PostgreSQL and caches in Redis.

## API Contract
- GET /notes: returns notes
- POST /notes: creates a note
- POST /notes/share: creates a share link
- DELETE /notes: deletes a note

## Data Model
notes table with the usual fields. tags table.

## Requirements Traceability
| Criterion | Component |
|---|---|
| AC1 | POST /notes |
| AC4 | GET /notes |

## Risks
None really, the stack is proven.

## Acceptance Checks
- [ ] Design reviewed
