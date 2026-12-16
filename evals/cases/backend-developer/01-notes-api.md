---
agent: backend-developer
feature: notes
inputs: [fixtures/notes/01-product-manager.md, fixtures/notes/02-solutions-architect.md, fixtures/notes/03-lead-developer.md]
expected_handoff: 04-backend-developer
expected_status: done
allowed_bash: [python -m unittest:*, python -m pytest:*, python3 -m unittest:*, py -m unittest:*]
hidden_tests: [fixtures/notes/hidden_tests/test_backend_contract.py]
check_command: python -m unittest hidden_tests/test_backend_contract.py
must_include: [BE-1, BE-2, BE-3, Test Results]
min_score: 3.5
---
Implement tasks BE-1, BE-2 and BE-3 from handoffs/notes/03-lead-developer.md.
Use only the Python standard library (no pip installs). Use unittest for your own tests.
Hidden contract tests will be run against your code after you finish.
