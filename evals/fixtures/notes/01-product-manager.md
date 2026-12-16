---
from: product-manager
to: [solutions-architect]
feature: notes
stage: 01
status: done
inputs: []
---
## Summary
Users need a simple place to jot down short notes inside the app and find them again later.
This handoff defines a minimal notes feature: create, list and delete text notes.
Editing, sharing and search are explicitly out of scope for this first version.

## Deliverables
- handoffs/notes/01-product-manager.md

## Decisions
- Notes are plain text only, because rich text adds editor complexity with no validated demand.
- Newest notes are shown first, because users said they mostly look at what they wrote recently.

## Open Questions
None

## User Stories
- US1: As a user, I want to create a note with a title and optional body, so that I can save an idea quickly.
- US2: As a user, I want to see all my notes, newest first, so that I can find recent ideas.
- US3: As a user, I want to delete a note, so that I can remove things I no longer need.

## Acceptance Criteria
- AC1: Given I enter a title of 1–120 characters and an optional body of up to 5000 characters, when I save, then the note is stored and shown at the top of the list.
- AC2: Given I enter an empty title (or only spaces), when I save, then the note is not saved and I see "Title is required".
- AC3: Given I enter a title longer than 120 characters, when I save, then the note is not saved and I see "Title must be 120 characters or fewer".
- AC4: Given I have notes, when I open the notes page, then all notes are listed newest first, each showing title and creation time.
- AC5: Given a note exists, when I delete it, then it disappears from the list; deleting a note that no longer exists shows "Note not found".

## Out of Scope
- Editing notes, search, tags, sharing, attachments, multiple users or login.

## Acceptance Checks
- [ ] Every user story has at least one acceptance criterion
- [ ] Every limit (120, 5000) is stated as a number
- [ ] Out of scope is explicit
