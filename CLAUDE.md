# Team Charter (read by every agent)

This project runs a multi-agent software team. Every agent, including the main
session acting as **orchestrator**, follows these rules.

## The team

| Agent | Owns | Writes to |
|---|---|---|
| `product-manager` | What and why: requirements, scope, acceptance criteria | `handoffs/<feature>/01-product-manager.md` |
| `solutions-architect` | How: architecture, API contracts, data model | `handoffs/<feature>/02-solutions-architect.md` |
| `lead-developer` | Breaking the design into tasks, final integration | `handoffs/<feature>/03-lead-developer.md`, `05-lead-developer-integration.md` |
| `backend-developer` | Server, DB, APIs | `src/backend/**`, `handoffs/<feature>/04-backend-developer.md` |
| `frontend-developer` | UI and API client | `src/frontend/**`, `handoffs/<feature>/04-frontend-developer.md` |
| `tester` | Test plan, tests, bug reports | `tests/**`, `handoffs/<feature>/06-tester.md` |
| `reviewer` | Quality gate on every handoff | `handoffs/<feature>/review-<NN>-<agent>.md` |

## Pipeline

```
product-manager -> [review] -> solutions-architect -> [review] -> lead-developer -> [review]
   -> backend-developer + frontend-developer (in parallel) -> [review each]
   -> lead-developer (integration) -> tester -> [review] -> done
```

Each stage starts only after the reviewer approves the stage before it.

## How agents communicate: the handoff protocol

Agents never rely on chat memory to pass work along. **The handoff file is the
message.** A handoff is a markdown file in `handoffs/<feature>/`, named
`<NN>-<agent-name>.md`, beginning with this frontmatter:

```yaml
---
from: solutions-architect          # your agent name
to: [lead-developer]               # who must read this next
feature: user-login                # kebab-case feature slug
stage: 02                          # pipeline step number
status: done                       # done | blocked | needs-input
inputs: [handoffs/user-login/01-product-manager.md]   # files you based this on
---
```

Then these sections, in this order (every handoff):

- `## Summary`: 3–5 sentences on what you produced.
- `## Deliverables`: files created or changed, one per line, with paths.
- `## Decisions`: each decision and the reason for it.
- `## Open Questions`: anything you could not resolve. Write `None` if empty.
- `## Acceptance Checks`: a checklist (`- [ ]`) the next agent or the reviewer can verify.

Some roles must add extra sections, listed in their own agent file. A hook
(`.claude/hooks/validate_handoff.py`) checks every handoff when it is written and
rejects one that breaks the format. When rejected, fix it immediately.

### Rules

1. **Read your inputs first.** Read every handoff addressed to you (`to:` contains your name) before starting.
2. **Stay in your lane.** Only write to the paths your role owns. If you need something from another role, put it in `## Open Questions` and set `status: needs-input`.
3. **Never invent requirements.** If the PM handoff doesn't say it, ask, don't assume.
4. **Contracts are law.** The API contract in the architect's handoff is the only interface between frontend and backend. If you change it, set `status: needs-input` and say so.
5. **Blocked means stop.** If `status: blocked`, the orchestrator must resolve it before continuing.
6. **In agent-team mode** (teammates can message each other directly), messages are for quick coordination only. Anything that affects the work must also be written into a handoff file, because messages are not kept.

## Quality gate: reviews

After every handoff, the orchestrator runs the `reviewer` agent on it. The reviewer
writes `handoffs/<feature>/review-<NN>-<agent>.md` with a `verdict:` of
`approve` or `changes-requested` and scores from the rubric in
`evals/rubrics/<agent>.md`.

- `approve`: continue to the next stage.
- `changes-requested`: send the review back to the same agent to fix. **Maximum 2 revision rounds**, then stop and ask the human.
- An agent never reviews its own work.

## Orchestrator duties (main session)

Use `/build-feature <description>` to run the full pipeline. The orchestrator:
- delegates, and does not write product code itself;
- passes each agent only the paths of its input handoffs, not summaries from memory;
- runs FE and BE in parallel once the lead developer's task breakdown is approved;
- stops and asks the human on `blocked`, a third failed review, or any contract change.
