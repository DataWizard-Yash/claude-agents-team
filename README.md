# Multi-Agent Software Team for Claude Code

Seven Claude Code agents: product manager, solutions architect, lead developer, backend
developer, frontend developer, tester and an independent reviewer. They work as a pipeline,
communicate through validated handoff files, pass a review gate at every stage, and each one
has its own evaluation suite.

```
CLAUDE.md                         Team charter: pipeline, handoff protocol, rules (every agent reads it)
.claude/
  settings.json                   Enables agent teams + registers the handoff-validator hook
  agents/*.md                     The 7 personas (role, inputs, outputs, tool limits, model)
  commands/build-feature.md       /build-feature: runs the whole pipeline
  hooks/validate_handoff.py       Rejects any handoff that breaks the protocol
handoffs/<feature>/               Where agents "talk": one file per stage + one review per stage
evals/
  run_evals.py                    Tests each agent alone on fixed cases
  cases/<agent>/*.md              Eval cases (incl. trap cases and a planted bug)
  rubrics/<agent>.md              Scoring rubrics (shared by the reviewer AND the eval judge)
  fixtures/                       Known-good / known-bad handoffs, buggy impl, hidden tests
```

## Requirements
- Claude Code (logged in), run from this folder.
- Python 3.9+ on PATH as `python` (used by the hook and evals; standard library only).
- Node 18+ (only for the frontend hidden tests).
- On Windows, Claude Code runs hooks through Git Bash. If `python` isn't found there, change the hook
  command in `.claude/settings.json` to `py` or the full path to python.exe.

## 1. Use it

Copy `CLAUDE.md` and `.claude/` into any project (or work in this folder), then in Claude Code:

```
/agents                          # check that the 7 agents are listed
/build-feature Users can create, list and delete short notes (title max 120 chars)
```

The main session becomes the **orchestrator**. It runs each agent in order, runs the reviewer after
each stage, loops back on `changes-requested` (max 2 times), runs backend and frontend in parallel,
routes `bugs-found` reports from integration or the tester back to their owners (max 2 loops),
and stops to ask you whenever an agent is `blocked` or needs input.

### Option B: agent-teams mode (agents message each other directly)
`settings.json` already sets `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`. Ask:

```
Create an agent team for the feature "<description>". Spawn teammates using the agent definitions
product-manager, solutions-architect, lead-developer, backend-developer, frontend-developer, tester
and reviewer. You are the lead: follow the pipeline and review gates in CLAUDE.md. Teammates may
message each other for quick coordination, but every decision must also be written to their
handoff file in handoffs/<feature>/.
```

Use subagent mode (`/build-feature`) by default: it's cheaper and more predictable. Agent teams are
experimental and cost more, because every teammate is a full session.

## 2. How agents communicate

**The handoff file is the message.** Agents don't rely on chat memory. Each stage writes
`handoffs/<feature>/<NN>-<agent>.md` with fixed frontmatter (`from`, `to`, `feature`, `stage`,
`status`, `inputs`) and fixed sections (Summary, Deliverables, Decisions, Open Questions, Acceptance
Checks, plus role-specific ones such as `## API Contract`). The next agent reads only the files
addressed to it. The human's request is saved word for word as `00-request.md`, so the PM and its
reviewer work from the original words rather than chat memory.

This is enforced, not just requested: `.claude/hooks/validate_handoff.py` runs after every Write/Edit.
If a handoff is malformed (missing section, invalid status, wrong file name), the hook exits with
code 2 and Claude Code sends the error back to the agent, which must fix it before moving on.

Check files by hand any time:
```
python .claude/hooks/validate_handoff.py handoffs/<feature>/*.md
```

## 3. How output is checked during a run (reviewer gate)

After every handoff, the `reviewer` agent (a fresh context, on Opus) scores it against
`evals/rubrics/<agent>.md`, verifies its claims (it actually re-runs the tests), and writes
`review-<NN>-<agent>.md` with `verdict: approve | changes-requested` (later rounds: `-r2`, `-r3`).
Pass bar: every criterion >= 3 and average >= 3.5 (criteria that cannot apply are scored N/A and left out).
Lead-developer integration (stage 05) uses its own rubric, `lead-developer-integration.md`. No agent reviews its own work.

## 4. How each agent is evaluated (offline evals)

```
python evals/run_evals.py --list
python evals/run_evals.py --agent backend-developer
python evals/run_evals.py --repeat 3          # reliability: does it pass 3 runs out of 3?
python evals/run_evals.py --no-judge         # cheap, deterministic layers only
```

Each case runs one agent **alone**, in a throwaway copy of the project, on fixed inputs, and scores it in 4 layers:

| Layer | What it checks | Example |
|---|---|---|
| 1. Protocol | handoff exists and passes the validator | missing `## API Contract` -> fail |
| 2. Assertions | expected `status`/`verdict`, must / must-not include | PM trap case must return `needs-input` |
| 3. Hidden tests | contract tests the agent never saw, run after it finishes | backend must return 400 on a 121-char title |
| 4. LLM judge | a separate Claude call grades against the rubric | architect avg >= 3.5, no criterion < 3 |

Trap and calibration cases matter most:
- **PM trap**: a vague request ("make it faster and better"). A good PM asks instead of inventing numbers.
- **Tester**: one implementation has a planted bug (the tester must find it and set `status: bugs-found`);
  the same implementation with the bug fixed must get `status: done`, so a tester that always cries bug fails.
- **Reviewer calibration**: a known-bad design must get `changes-requested`, and a known-good one must get `approve`.

Results go to `evals/results/<timestamp>.md/.json`. Failed workspaces are kept (path printed) so you can see what the agent did.

**Workflow:** whenever you edit an agent file, re-run that agent's evals. That's your regression test for prompts.
Add a case whenever an agent fails in real use, so the same failure gets caught next time.

## Adapting it
- Change stack conventions in `CLAUDE.md` (e.g. "backend is Next.js API routes + Prisma").
- Change models in each agent's frontmatter (`model: opus | sonnet | haiku | inherit`).
- Adding a role: create `.claude/agents/<name>.md`, add it to `VALID_AGENTS` and `ROLE_SECTIONS`
  in the validator, then add a rubric and at least two cases.
