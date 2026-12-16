---
agent: frontend-developer
feature: notes
inputs: [fixtures/notes/01-product-manager.md, fixtures/notes/02-solutions-architect.md, fixtures/notes/03-lead-developer.md]
expected_handoff: 04-frontend-developer
expected_status: done
allowed_bash: [node --test:*, node:*]
hidden_tests: [fixtures/notes/hidden_tests/notesClient.contract.test.mjs]
check_command: node --test hidden_tests/notesClient.contract.test.mjs
must_include: [FE-1, Test Results]
min_score: 3.5
---
Implement ONLY task FE-1 (the API client src/frontend/notesClient.js) from
handoffs/notes/03-lead-developer.md. Mark FE-2 and FE-3 as "not done (out of scope for this run)".
Use plain JavaScript ES modules and Node's built-in test runner (node --test); no npm installs.
Hidden contract tests will be run against your code after you finish.
