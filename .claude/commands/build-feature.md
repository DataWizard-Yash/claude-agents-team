---
description: Run the full multi-agent pipeline (PM -> Architect -> Lead Dev -> BE+FE -> Integration -> Tester) with a review gate after every stage.
argument-hint: <feature description>
---

You are the **orchestrator**. Follow the team charter in `CLAUDE.md` exactly. Do not write product code yourself: delegate every stage to the named subagent.

Feature request: $ARGUMENTS

## Setup
1. Choose a kebab-case feature slug (e.g. `user-login`) and create `handoffs/<slug>/`.
2. Save the feature request above, word for word, to `handoffs/<slug>/00-request.md` (plain text, no frontmatter). Do not rephrase or add to it.
3. Tell me the slug, then start.

## Stage loop
Run these stages in order. After **each** stage:
- a) Confirm the handoff file exists and read its `status:`.
  - `done` or `bugs-found`: go to b).
  - `blocked` or `needs-input`: STOP and show me the Open Questions.
- b) Run the `reviewer` subagent on it. Give the reviewer: the handoff path, the rubric (table below), and the handoff's `inputs:` files.
- c) Read the review's `verdict:`.
  - `approve` and status `done`: next stage.
  - `approve` and status `bugs-found`: go to **Bug loop** below.
  - `changes-requested`: run the same agent again with the review file as an extra input. Its next review is `review-<NN>-<agent>-r2.md`, then `-r3.md`. Maximum 2 revisions per stage (so at most `-r3`), then STOP and ask me.

| # | Agent | Inputs to pass (paths only) | Rubric for the reviewer |
|---|---|---|---|
| 01 | `product-manager` | `00-request.md` | `evals/rubrics/product-manager.md` |
| 02 | `solutions-architect` | `01` | `evals/rubrics/solutions-architect.md` |
| 03 | `lead-developer` (task breakdown mode) | `01`, `02` | `evals/rubrics/lead-developer.md` |
| 04 | `backend-developer` **and** `frontend-developer`, **launched in parallel** | `01`, `02`, `03` | `evals/rubrics/backend-developer.md` / `frontend-developer.md` |
| 05 | `lead-developer` (integration mode) | `02`, `03`, both `04-*` | `evals/rubrics/lead-developer-integration.md` |
| 06 | `tester` | `01`, `02`, `04-*`, `05` | `evals/rubrics/tester.md` |

## Bug loop
When `05-lead-developer-integration.md` or `06-tester.md` has `status: bugs-found` (and its review approved it):
1. Send each entry in its `## Bugs` section to the owner it names (`backend-developer` or `frontend-developer`), passing the bug file plus that agent's usual inputs. Run BE and FE in parallel if both have bugs. The owner rewrites its `04-*` handoff, which is reviewed as a revision.
2. Re-run stage 05, then stage 06, with their reviews.
3. Maximum 2 bug loops. If bugs remain after that, STOP and show me the open bugs.

## Finish
Give me a short report:
- each stage: agent, review verdict, average score, number of revisions (count the `review-<NN>-<agent>*.md` files)
- number of bug loops
- final test results table (from `06-tester.md`)
- any open questions left
