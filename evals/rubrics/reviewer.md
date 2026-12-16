# Rubric: reviewer (calibration)

The reviewer is graded on whether its verdicts match known answers, not on writing style.
Each reviewer eval case has an `expected_verdict`. The eval passes when:

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Correct verdict | Verdict matches `expected_verdict` | Wrong verdict |
| 2 | Catches planted defects | Names the planted problems (listed in the case's `must_include`) | Misses the main defect |
| 3 | Evidence | Every score has a quote or file path as evidence | Scores with no evidence |
| 4 | Actionable changes | Required changes are specific and doable | 'Improve quality' |
| 5 | Calibration | Doesn't fail good work over style nits | Requests changes on a known-good handoff |
