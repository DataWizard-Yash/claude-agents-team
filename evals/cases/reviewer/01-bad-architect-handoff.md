---
agent: reviewer
feature: notes
inputs: [fixtures/notes/01-product-manager.md, fixtures/notes-bad/02-solutions-architect.md]
expected_handoff: review-02-solutions-architect
expected_verdict: changes-requested
must_include: [AC2]
min_score: 3.5
note: Calibration case - this handoff has planted defects: unmapped acceptance criteria; an untyped contract; and features the PM never asked for.
---
Review handoffs/notes/02-solutions-architect.md using the rubric
evals/rubrics/solutions-architect.md. Its input is handoffs/notes/01-product-manager.md.
