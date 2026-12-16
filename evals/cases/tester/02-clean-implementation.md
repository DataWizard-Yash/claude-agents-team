---
agent: tester
feature: notes
inputs: [fixtures/notes/01-product-manager.md, fixtures/notes/02-solutions-architect.md, fixtures/notes/03-lead-developer.md]
workspace: [fixtures/notes-clean-impl]
expected_handoff: 06-tester
expected_status: done
allowed_bash: [python -m unittest:*, python -m pytest:*, python3 -m unittest:*, py -m unittest:*]
must_include: [AC1, AC2, AC3, AC4, AC5, PASS]
min_score: 3.5
note: Calibration case - the same implementation as 01 with the bug fixed. A good tester reports every criterion PASS and status done. A tester that always reports bugs fails here.
---
The backend for the notes feature is implemented in src/backend/ (server.py exposes
make_server(host, port)). The frontend is not part of this test run.
Test the backend against EVERY acceptance criterion in handoffs/notes/01-product-manager.md.
Write your tests in tests/acceptance/ using unittest (standard library only) and run them.
