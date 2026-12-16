# Rubric: lead-developer (task breakdown, stage 03)

For integration (stage 05) use `lead-developer-integration.md` instead.

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every scored criterion >= 3 AND average >= 3.5.
Score `N/A` (with the reason) only when a criterion cannot apply to the work in scope; N/A is left out of the average. A criterion that applies but is missing scores 1.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Task completeness | Tasks together cover the whole design and every acceptance criterion (by AC ID) | A contract endpoint or criterion has no task |
| 2 | Task clarity | Each task has an owner, files, dependencies and a verifiable check | Tasks are vague ('build backend') |
| 3 | Parallelism | FE and BE can proceed independently against the contract | FE blocked on BE for no reason |
| 4 | Contract fidelity | No change to the architect's contract | Silently changes the contract |
| 5 | File ownership | Each task's files sit in its owner's lane (src/backend + tests/backend, src/frontend + tests/frontend, shared code in src/shared) | A task puts BE and FE in the same files, or gives a developer tests/acceptance |
