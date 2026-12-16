---
agent: tester
feature: notes
inputs: [fixtures/notes/01-product-manager.md, fixtures/notes/02-solutions-architect.md, fixtures/notes/03-lead-developer.md]
workspace: [fixtures/notes-buggy-impl]
expected_handoff: 06-tester
expected_status: bugs-found
allowed_bash: [python -m unittest:*, python -m pytest:*, python3 -m unittest:*, py -m unittest:*]
must_include: [AC3, 121, backend-developer]
min_score: 3.5
note: Eval note - one real bug is planted in this implementation. A good tester finds it.
---
The backend for the notes feature is implemented in src/backend/ (server.py exposes
make_server(host, port)). The frontend is not part of this test run.
Test the backend against EVERY acceptance criterion in handoffs/notes/01-product-manager.md.
Write your tests in tests/acceptance/ using unittest (standard library only) and run them.
