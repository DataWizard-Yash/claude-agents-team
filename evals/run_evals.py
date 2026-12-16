#!/usr/bin/env python3
"""
Eval runner for the multi-agent team.

Each agent is tested ALONE, in a throwaway copy of the project, on fixed cases
(evals/cases/<agent>/*.md). Every case is scored in up to 4 layers:

  1. Protocol   - did the agent write its handoff file, and does it pass the validator?
  2. Assertions - expected status / verdict, must_include / must_not_include keywords
  3. Hidden tests (coding agents) - contract tests the agent never saw, run after it finishes
  4. LLM judge  - a separate Claude call grades the handoff against evals/rubrics/<agent>.md

Usage (from the project root):
  python evals/run_evals.py                         # all cases
  python evals/run_evals.py --agent backend-developer
  python evals/run_evals.py --case evals/cases/tester/01-find-planted-bug.md
  python evals/run_evals.py --repeat 3              # run each case 3x to measure reliability
  python evals/run_evals.py --no-judge              # skip the LLM judge (cheaper, deterministic)
  python evals/run_evals.py --list                  # show cases without running

Needs: the `claude` CLI on PATH (logged in), Python 3.9+, Node 18+ for frontend hidden tests.
Standard library only.
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "evals"

# Reuse the exact same validator that the hook uses, so evals and runtime agree.
_spec = importlib.util.spec_from_file_location("vh", ROOT / ".claude" / "hooks" / "validate_handoff.py")
vh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vh)


# ---------------------------------------------------------------- helpers

def load_case(path):
    text = path.read_text(encoding="utf-8")
    fm, body = vh.parse_frontmatter(text)
    if fm is None:
        raise ValueError(f"{path}: case is missing frontmatter")

    def as_list(key):
        v = fm.get(key, [])
        return v if isinstance(v, list) else ([v] if v else [])

    return {
        "id": f"{path.parent.name}/{path.stem}",
        "path": path,
        "agent": fm["agent"],
        "feature": fm.get("feature", "eval"),
        "inputs": as_list("inputs"),
        "workspace": as_list("workspace"),
        "hidden_tests": as_list("hidden_tests"),
        "check_command": fm.get("check_command", ""),
        "allowed_bash": as_list("allowed_bash"),
        "expected_handoff": fm["expected_handoff"],
        "expected_status": fm.get("expected_status", ""),
        "expected_verdict": fm.get("expected_verdict", ""),
        "must_include": as_list("must_include"),
        "must_not_include": as_list("must_not_include"),
        "min_score": float(fm.get("min_score", 3.5)),
        "rubric": fm.get("rubric", fm["agent"]),  # e.g. lead-developer-integration for stage 05
        "task": body.strip(),
    }


def load_agent(name):
    text = (ROOT / ".claude" / "agents" / f"{name}.md").read_text(encoding="utf-8")
    fm, body = vh.parse_frontmatter(text)
    tools = [t.strip() for t in fm.get("tools", "").split(",") if t.strip()]
    return {"model": fm.get("model", "sonnet"), "tools": tools, "prompt": body.strip()}


def claude_bin():
    exe = shutil.which("claude")
    if not exe:
        sys.exit("ERROR: `claude` CLI not found on PATH. Install Claude Code and log in first.")
    return exe


def run_claude(args, cwd, stdin_text=None, timeout=900):
    """Run `claude -p ... --output-format json` and return (result_text, meta)."""
    proc = subprocess.run(
        [claude_bin(), *args], cwd=cwd, input=stdin_text, capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=timeout,
    )
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return "", {"error": (proc.stderr or proc.stdout)[-2000:], "returncode": proc.returncode}
    return data.get("result", ""), {
        "cost_usd": data.get("total_cost_usd"),
        "turns": data.get("num_turns"),
        "is_error": data.get("is_error", False),
    }


def build_workspace(case):
    ws = Path(tempfile.mkdtemp(prefix=f"eval-{case['agent']}-"))
    shutil.copy2(ROOT / "CLAUDE.md", ws / "CLAUDE.md")
    shutil.copytree(ROOT / ".claude", ws / ".claude")
    shutil.copytree(EVALS / "rubrics", ws / "evals" / "rubrics")
    handoffs = ws / "handoffs" / case["feature"]
    handoffs.mkdir(parents=True)
    for rel in case["inputs"]:
        shutil.copy2(EVALS / rel, handoffs / Path(rel).name)
    for rel in case["workspace"]:  # e.g. a pre-built implementation for the tester
        shutil.copytree(EVALS / rel, ws, dirs_exist_ok=True)
    return ws


def find_handoff(ws, case):
    hits = sorted((ws / "handoffs" / case["feature"]).glob(f"{case['expected_handoff']}*.md"))
    return hits[-1] if hits else None


def extract_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def snapshot_files(ws, limit_chars=12000):
    """Short view of code the agent wrote, for the judge."""
    out, used = [], 0
    for p in sorted(ws.rglob("*")):
        rel = p.relative_to(ws).as_posix()
        if not p.is_file() or rel.startswith((".claude/", "evals/", "handoffs/", "hidden_tests/")) \
                or rel == "CLAUDE.md" or "__pycache__" in rel or "node_modules" in rel:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        chunk = f"\n--- {rel} ---\n{text[:3000]}"
        if used + len(chunk) > limit_chars:
            out.append(f"\n--- {rel} --- (omitted, size limit)")
            continue
        out.append(chunk)
        used += len(chunk)
    return "".join(out) or "(no source files)"


# ---------------------------------------------------------------- scoring

def run_agent(case, ws, agent, timeout):
    tools = [t for t in agent["tools"] if t != "Bash"]
    if "Bash" in agent["tools"]:
        tools += [f"Bash({pattern})" for pattern in case["allowed_bash"]]
    # Everything multi-line goes through stdin: Windows .cmd launchers mangle multi-line arguments.
    instructions = (
        f"# YOUR ROLE\n{agent['prompt']}\n\n# RUN CONTEXT\n"
        f"You are running as the `{case['agent']}` agent. The team protocol is in CLAUDE.md. "
        f"Feature slug: `{case['feature']}`. Your input handoffs are in `handoffs/{case['feature']}/`. "
        f"Work autonomously: no human will answer questions. If information is missing, record it under "
        f"Open Questions and set your status accordingly.\n\n# TASK\n{case['task']}\n"
    )
    args = ["-p", "Carry out the role and task given on stdin. Write your handoff file before finishing.",
            "--output-format", "json", "--model", agent["model"], "--permission-mode", "acceptEdits",
            "--allowedTools", *tools]
    return run_claude(args, ws, stdin_text=instructions, timeout=timeout)


def judge(case, ws, handoff_text, hidden_result, judge_model, timeout):
    rubric = (EVALS / "rubrics" / f"{case['rubric']}.md").read_text(encoding="utf-8")
    inputs = "".join(
        f"\n--- {Path(r).name} ---\n{(EVALS / r).read_text(encoding='utf-8')}" for r in case["inputs"])
    is_coder = case["agent"] in {"backend-developer", "frontend-developer", "tester", "lead-developer"}
    material = (
        f"# RUBRIC\n{rubric}\n\n# TASK GIVEN TO THE AGENT\n{case['task']}\n\n# INPUT HANDOFFS\n{inputs or '(none)'}\n\n"
        f"# AGENT'S HANDOFF\n{handoff_text}\n"
        + (f"\n# FILES THE AGENT WROTE\n{snapshot_files(ws)}\n" if is_coder else "")
        + (f"\n# HIDDEN CONTRACT TEST RESULT (agent never saw these tests)\n{hidden_result}\n" if hidden_result else "")
    )
    instruction = (
        "# YOUR JOB\nYou are a strict, fair evaluator. Grade the AGENT'S HANDOFF (and files) below using ONLY "
        "the rubric below. Score each rubric criterion 1-5 with one line of evidence. If a criterion cannot "
        'apply to the work in scope, use "N/A" as its score and give the reason as evidence. Do not use tools. '
        'Reply with ONLY this JSON: {"scores": [{"criterion": "...", "score": 1, "evidence": "..."}], '
        '"summary": "one sentence"}\n\n'
    )
    text, meta = run_claude(["-p", "Follow the evaluation instructions given on stdin.", "--output-format", "json",
                             "--model", judge_model, "--max-turns", "1"],
                            ws, stdin_text=instruction + material, timeout=timeout)
    data = extract_json(text)
    if not data or not data.get("scores"):
        return {"ok": False, "error": "judge returned no parsable JSON", "raw": text[:500], **meta}
    scores = []
    for s in data["scores"]:
        if str(s.get("score", "")).strip().upper() in {"N/A", "NA"}:
            continue  # criterion does not apply to this case; left out of the average
        try:
            scores.append(int(s.get("score", 0)))
        except (TypeError, ValueError):
            scores.append(0)
    if not scores:
        return {"ok": False, "error": "judge scored every criterion N/A", "raw": text[:500], **meta}
    avg = round(sum(scores) / len(scores), 2)
    ok = avg >= case["min_score"] and min(scores) >= 3
    return {"ok": ok, "average": avg, "min": min(scores), "scores": data["scores"],
            "summary": data.get("summary", ""), **meta}


def score_case(case, ws, args):
    checks = {}
    handoff = find_handoff(ws, case)
    checks["handoff_written"] = {"ok": handoff is not None,
                                 "detail": str(handoff.relative_to(ws)) if handoff else
                                 f"no handoffs/{case['feature']}/{case['expected_handoff']}*.md"}
    text = handoff.read_text(encoding="utf-8") if handoff else ""
    fm = (vh.parse_frontmatter(text)[0] or {}) if handoff else {}

    if handoff:
        errors = vh.validate_text(text, handoff.name)
        checks["protocol_valid"] = {"ok": not errors, "detail": errors[:5]}
    if case["expected_status"]:
        checks["status"] = {"ok": fm.get("status") == case["expected_status"],
                            "detail": f"expected {case['expected_status']}, got {fm.get('status')}"}
    if case["expected_verdict"]:
        checks["verdict"] = {"ok": fm.get("verdict") == case["expected_verdict"],
                             "detail": f"expected {case['expected_verdict']}, got {fm.get('verdict')}"}
    low = text.lower()
    if case["must_include"]:
        missing = [k for k in case["must_include"] if k.lower() not in low]
        checks["must_include"] = {"ok": not missing, "detail": f"missing: {missing}" if missing else "all present"}
    if case["must_not_include"]:
        found = [k for k in case["must_not_include"] if k.lower() in low]
        checks["must_not_include"] = {"ok": not found, "detail": f"found: {found}" if found else "none found"}

    hidden_result = ""
    if case["check_command"]:
        dest = ws / "hidden_tests"
        dest.mkdir(exist_ok=True)
        for rel in case["hidden_tests"]:
            shutil.copy2(EVALS / rel, dest / Path(rel).name)
        p = subprocess.run(case["check_command"], shell=True, cwd=ws, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=300)
        lines = (p.stdout + p.stderr).strip().splitlines()
        tail = lines[-15:]
        hidden_result = f"exit code {p.returncode}\n" + "\n".join(lines[-60:])
        key = [l.strip() for l in lines if re.match(r"\s*(# (pass|fail) \d+|Ran \d+ tests|OK|FAILED|not ok|FAIL:)", l)]
        checks["hidden_tests"] = {"ok": p.returncode == 0, "detail": key[-6:] or tail[-3:]}

    if not args.no_judge:
        if handoff:
            checks["llm_judge"] = judge(case, ws, text, hidden_result, args.judge_model, args.timeout)
        else:
            checks["llm_judge"] = {"ok": False, "error": "nothing to judge"}
    return checks


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agent", help="only cases for this agent")
    ap.add_argument("--case", help="path to a single case file")
    ap.add_argument("--repeat", type=int, default=1, help="runs per case (reliability)")
    ap.add_argument("--no-judge", action="store_true", help="skip LLM-as-judge layer")
    ap.add_argument("--judge-model", default="opus")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per Claude call")
    ap.add_argument("--keep", action="store_true", help="keep every workspace (default: keep failures only)")
    ap.add_argument("--fake-agent", help="testing the harness: copy DIR/<case-id>/ into the workspace "
                                         "instead of calling Claude for the agent step")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    files = [Path(args.case).resolve()] if args.case else sorted((EVALS / "cases").glob("*/*.md"))
    cases = [load_case(f) for f in files]
    if args.agent:
        cases = [c for c in cases if c["agent"] == args.agent]
    if args.list:
        for c in cases:
            print(f"{c['id']:45} agent={c['agent']}")
        return 0
    if not cases:
        sys.exit("No cases matched.")

    results, started = [], time.time()
    for case in cases:
        agent = load_agent(case["agent"])
        for run in range(1, args.repeat + 1):
            ws = build_workspace(case)
            label = f"{case['id']} (run {run}/{args.repeat})"
            print(f"\n>>> {label}  [model={agent['model']}]  workspace={ws}")
            t0 = time.time()
            if args.fake_agent:
                shutil.copytree(Path(args.fake_agent) / case["id"], ws, dirs_exist_ok=True)
                meta = {"fake": True}
            else:
                _, meta = run_agent(case, ws, agent, args.timeout)
            checks = score_case(case, ws, args)
            passed = all(c.get("ok") for c in checks.values())
            for name, c in checks.items():
                mark = "PASS" if c.get("ok") else "FAIL"
                extra = c.get("detail", "")
                if name == "llm_judge" and "average" in c:
                    extra = f"avg {c['average']} (min {c['min']}): {c.get('summary', '')}"
                elif name == "llm_judge":
                    extra = c.get("error", "")
                print(f"    {mark}  {name:17} {extra}")
            print(f"    => {'PASS' if passed else 'FAIL'}  ({time.time() - t0:.0f}s)")
            results.append({"case": case["id"], "agent": case["agent"], "run": run, "passed": passed,
                            "seconds": round(time.time() - t0), "agent_meta": meta, "checks": checks,
                            "workspace": str(ws)})
            if passed and not args.keep:
                shutil.rmtree(ws, ignore_errors=True)

    # Summary per agent
    out_dir = EVALS / "results"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    lines = [f"# Eval run {stamp}", "", "| Agent | Case | Pass rate | Avg judge score |", "|---|---|---|---|"]
    by_case = {}
    for r in results:
        by_case.setdefault((r["agent"], r["case"]), []).append(r)
    for (agent, cid), rs in sorted(by_case.items()):
        rate = sum(r["passed"] for r in rs) / len(rs)
        judged = [r["checks"]["llm_judge"]["average"] for r in rs
                  if "llm_judge" in r["checks"] and "average" in r["checks"]["llm_judge"]]
        avg = f"{sum(judged) / len(judged):.2f}" if judged else "-"
        lines.append(f"| {agent} | {cid} | {rate:.0%} ({sum(r['passed'] for r in rs)}/{len(rs)}) | {avg} |")
    total = sum(r["passed"] for r in results)
    lines += ["", f"**Total: {total}/{len(results)} passed** in {time.time() - started:.0f}s"]
    summary = "\n".join(lines)
    (out_dir / f"{stamp}.json").write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    (out_dir / f"{stamp}.md").write_text(summary, encoding="utf-8")
    print("\n" + summary)
    print(f"\nSaved: evals/results/{stamp}.json and .md")
    return 0 if total == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
