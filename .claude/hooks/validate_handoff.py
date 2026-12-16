#!/usr/bin/env python3
"""
Handoff validator: enforces the communication protocol in CLAUDE.md.

Two ways to run it:
  1. As a Claude Code PostToolUse hook (automatic). Claude Code sends the tool
     call as JSON on stdin. If the written file is a handoff and it is invalid,
     we exit with code 2 and print the problems to stderr. Claude Code shows
     that message to the agent, which must then fix the file.
  2. By hand:  python .claude/hooks/validate_handoff.py handoffs/<feature>/*.md

Standard library only: no pip install needed.
"""
import json
import re
import sys
from pathlib import Path

# ---- Protocol definition ----------------------------------------------------

REQUIRED_FIELDS = ["from", "to", "feature", "stage", "status"]
VALID_STATUS = {"done", "bugs-found", "blocked", "needs-input"}
# Only these (author, stage) pairs may report defects for other agents to fix.
BUGS_FOUND_ALLOWED = {("tester", "06"), ("lead-developer", "05")}
# Files in handoffs/ that are not handoffs (no frontmatter, never validated).
NON_HANDOFF_FILES = {"README.md", "00-request.md"}
VALID_AGENTS = {
    "product-manager", "solutions-architect", "lead-developer",
    "backend-developer", "frontend-developer", "tester", "reviewer",
}

COMMON_SECTIONS = ["Summary", "Deliverables", "Decisions", "Open Questions", "Acceptance Checks"]

# Extra sections each role must include (mirrors each agent file).
ROLE_SECTIONS = {
    "product-manager": ["User Stories", "Acceptance Criteria", "Out of Scope"],
    "solutions-architect": ["Architecture", "API Contract", "Data Model",
                            "Requirements Traceability", "Risks"],
    "lead-developer": [],  # depends on mode, see below
    "backend-developer": ["Tasks Completed", "Test Results"],
    "frontend-developer": ["Tasks Completed", "Test Results"],
    "tester": ["Test Results", "Bugs"],
}
LEAD_DEV_MODE_SECTIONS = {"03": ["Task Breakdown"], "05": ["Build Results"]}

REVIEW_FIELDS = ["reviewed", "verdict", "average_score"]
REVIEW_SECTIONS = ["Scores", "Required Changes", "Verified Claims"]
VALID_VERDICTS = {"approve", "changes-requested"}

# ---- Parsing -----------------------------------------------------------------

def parse_frontmatter(text):
    """Tiny YAML-subset parser: `key: value` and `key: [a, b]`. Strips # comments."""
    m = re.match(r"^﻿?---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return None, text
    data = {}
    for line in m.group(1).splitlines():
        line = re.sub(r"\s+#.*$", "", line).strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            value = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
        else:
            value = value.strip("'\"")
        data[key.strip()] = value
    return data, text[m.end():]


def get_sections(body):
    """Return {heading: content} for every '## Heading'."""
    sections, current, buf = {}, None, []
    for line in body.splitlines():
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            if current is not None:
                sections[current] = "\n".join(buf).strip()
            current, buf = h.group(1), []
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf).strip()
    return sections

# ---- Validation ----------------------------------------------------------------

def validate_text(text, filename=None):
    """Return a list of human-readable problems ([] means valid)."""
    errors = []
    fm, body = parse_frontmatter(text)
    if fm is None:
        return ["Missing frontmatter. The file must start with a --- block (see CLAUDE.md)."]

    for f in REQUIRED_FIELDS:
        if not fm.get(f):
            errors.append(f"Frontmatter field '{f}' is missing or empty.")

    author = fm.get("from", "")
    if author and author not in VALID_AGENTS:
        errors.append(f"'from: {author}' is not a known agent. Use one of: {sorted(VALID_AGENTS)}.")

    to = fm.get("to")
    if to and not isinstance(to, list):
        errors.append("'to' must be a list, e.g. to: [lead-developer].")
    elif isinstance(to, list):
        unknown = [a for a in to if a not in VALID_AGENTS]
        if unknown:
            errors.append(f"'to' contains unknown agents: {unknown}.")

    status = fm.get("status", "")
    if status and status not in VALID_STATUS:
        errors.append(f"'status: {status}' is invalid. Use one of: {sorted(VALID_STATUS)}.")

    stage = str(fm.get("stage", ""))
    if stage and not re.fullmatch(r"\d{2}", stage):
        errors.append(f"'stage: {stage}' must be two digits, e.g. 02.")

    feature = fm.get("feature", "")
    if feature and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", feature):
        errors.append(f"'feature: {feature}' must be kebab-case, e.g. user-login.")

    sections = get_sections(body)

    # Reviews have their own shape.
    if author == "reviewer":
        for f in REVIEW_FIELDS:
            if not fm.get(f):
                errors.append(f"Review is missing frontmatter field '{f}'.")
        verdict = fm.get("verdict", "")
        if verdict and verdict not in VALID_VERDICTS:
            errors.append(f"'verdict: {verdict}' must be 'approve' or 'changes-requested'.")
        score = fm.get("average_score", "")
        if score:
            try:
                s = float(score)
                if not 1 <= s <= 5:
                    errors.append("'average_score' must be between 1 and 5.")
            except ValueError:
                errors.append("'average_score' must be a number.")
        required = REVIEW_SECTIONS
    else:
        required = list(COMMON_SECTIONS) + ROLE_SECTIONS.get(author, [])
        if author == "lead-developer":
            required += LEAD_DEV_MODE_SECTIONS.get(stage, [])

    if status == "bugs-found":
        if (author, stage) not in BUGS_FOUND_ALLOWED:
            errors.append("'status: bugs-found' is only for the tester (stage 06) and lead-developer "
                          "integration (stage 05). Use 'needs-input' or 'blocked' instead.")
        if "Bugs" not in required:
            required.append("Bugs")
        bugs = sections.get("Bugs", "")
        if bugs and bugs.strip().lower().rstrip(".") == "none":
            errors.append("'status: bugs-found' but '## Bugs' says None. List each bug with its owner, "
                          "or use 'status: done'.")

    for sec in required:
        if sec not in sections:
            errors.append(f"Missing section '## {sec}'.")
        elif not sections[sec]:
            errors.append(f"Section '## {sec}' is empty (write 'None' if nothing applies).")

    checks = sections.get("Acceptance Checks")
    if checks and author != "reviewer" and not re.search(r"^\s*- \[[ xX]\]", checks, re.M):
        errors.append("'## Acceptance Checks' must be a checklist using '- [ ]' items.")

    # Stable IDs, so later stages can trace work back to requirements (CLAUDE.md rule 6).
    if author == "product-manager":
        if sections.get("User Stories") and not re.search(r"\bUS\d+\b", sections["User Stories"]):
            errors.append("'## User Stories' must number each story: US1, US2, ...")
        if sections.get("Acceptance Criteria") and not re.search(r"\bAC\d+\b", sections["Acceptance Criteria"]):
            errors.append("'## Acceptance Criteria' must number each criterion: AC1, AC2, ...")

    # The file name must match the frontmatter, so agents can find each other's files.
    if filename and author and re.fullmatch(r"\d{2}", stage):
        name = Path(filename).name
        expected = f"review-{stage}-" if author == "reviewer" else f"{stage}-{author}"
        if not name.startswith(expected):
            errors.append(f"File name '{name}' should start with '{expected}' to match its frontmatter.")

    return errors


def is_handoff_path(path_str):
    p = path_str.replace("\\", "/")
    return "/handoffs/" in f"/{p}" and p.endswith(".md") and "/handoffs/schema/" not in p \
        and p.rsplit("/", 1)[-1] not in NON_HANDOFF_FILES

# ---- Entry points ------------------------------------------------------------

def run_as_hook():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # not our business
    path = (event.get("tool_input") or {}).get("file_path", "")
    if not path or not is_handoff_path(path):
        return 0
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return 0
    errors = validate_text(text, path)
    if errors:
        msg = (f"HANDOFF REJECTED: {path}\n"
               + "\n".join(f"  - {e}" for e in errors)
               + "\nFix the file now so it follows the handoff protocol in CLAUDE.md.")
        print(msg, file=sys.stderr)
        return 2  # exit code 2: Claude Code feeds stderr back to the agent
    return 0


def run_cli(paths):
    bad = 0
    for p in paths:
        errors = validate_text(Path(p).read_text(encoding="utf-8"), p)
        if errors:
            bad += 1
            print(f"FAIL {p}")
            for e in errors:
                print(f"   - {e}")
        else:
            print(f"OK   {p}")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(run_cli(sys.argv[1:]))
    sys.exit(run_as_hook())
