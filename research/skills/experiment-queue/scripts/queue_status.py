#!/usr/bin/env python3
"""queue_status.py: read a queue_state.json and report progress.

Replaces the `ssh ... cat queue_state.json | jq` one-liner and works on a copy of
the file on any OS.

Usage:
    python queue_status.py queue_state.json                 # counts and running jobs
    python queue_status.py queue_state.json --stuck         # also list stuck / failed jobs with errors
    python queue_status.py queue_state.json --markdown out.md   # write the summary report
    python queue_status.py queue_state.json --json          # machine-readable counts

Fetch the remote file first, for example:
    ssh <host> 'cat "$REMOTE_RUN_DIR/queue_state.json"' > queue_state.json

Exit code: 0 when every job is completed, 1 when any job is stuck or failed,
2 when jobs are still pending or running, 3 on an unreadable file.
"""

import argparse
import json
import sys
from collections import Counter, OrderedDict
from datetime import datetime, timezone
from pathlib import Path

ORDER = ["completed", "running", "pending", "failed_oom", "failed_other", "stuck"]


def parse_ts(value):
    return datetime.fromisoformat(value.rstrip("Z")).replace(tzinfo=timezone.utc) if value else None


def summarize(state):
    jobs = state.get("jobs", [])
    counts = Counter(j.get("status", "unknown") for j in jobs)
    phases = OrderedDict()
    for p in state.get("phases", []):
        phases[p["name"]] = {"status": p.get("status"), "depends_on": p.get("depends_on", []), "counts": Counter(), "oom_retries": 0}
    for j in jobs:
        ph = phases.setdefault(j.get("phase", "?"), {"status": None, "depends_on": [], "counts": Counter(), "oom_retries": 0})
        ph["counts"][j.get("status", "unknown")] += 1
        if j.get("attempts", 0) > 1:
            ph["oom_retries"] += j["attempts"] - 1
    return counts, phases


def exit_code(counts):
    if counts.get("stuck") or counts.get("failed_oom") or counts.get("failed_other"):
        return 1
    if counts.get("pending") or counts.get("running"):
        return 2
    return 0


def fmt_counts(counts):
    keys = [k for k in ORDER if counts.get(k)] + [k for k in counts if k not in ORDER]
    return ", ".join(f"{counts[k]} {k}" for k in keys) or "no jobs"


def render_text(state, show_stuck):
    counts, phases = summarize(state)
    meta = state.get("meta", {})
    lines = [f"project: {meta.get('project', '?')}   started: {meta.get('started', '?')}",
             f"jobs: {sum(counts.values())}  ({fmt_counts(counts)})"]
    for name, ph in phases.items():
        lines.append(f"  phase {name} [{ph['status']}]: {fmt_counts(ph['counts'])}")
    running = [j for j in state.get("jobs", []) if j.get("status") == "running"]
    if running:
        lines.append("running:")
        for j in running:
            lines.append(f"  {j['id']} on GPU {j.get('gpu')} since {j.get('started')} (attempt {j.get('attempts')})")
    if show_stuck:
        bad = [j for j in state.get("jobs", []) if j.get("status") in ("stuck", "failed_oom", "failed_other")]
        if bad:
            lines.append("stuck or failed (inspect the per-job log before re-queueing):")
            for j in bad:
                lines.append(f"  {j['id']} [{j['status']}] attempts={j.get('attempts')} error={j.get('error')}")
    return "\n".join(lines)


def render_markdown(state):
    counts, phases = summarize(state)
    meta = state.get("meta", {})
    jobs = state.get("jobs", [])
    starts = [parse_ts(j.get("started")) for j in jobs if j.get("started")]
    ends = [parse_ts(j.get("completed")) for j in jobs if j.get("completed")]
    wall = ""
    if starts and ends:
        secs = int((max(ends) - min(starts)).total_seconds())
        wall = f"{secs // 3600}h {secs % 3600 // 60}m"
    retried_ok = sum(1 for j in jobs if j.get("status") == "completed" and j.get("attempts", 0) > 1)
    out = ["# Experiment Queue Summary", "",
           f"**Project**: {meta.get('project', '?')}",
           f"**Started**: {meta.get('started', '?')}",
           f"**Wall-clock (first start to last finish)**: {wall or 'n/a'}",
           f"**Jobs**: {fmt_counts(counts)}; {retried_ok} completed after an OOM retry", "",
           "## Phases", "", "| Phase | Jobs | Completed | Stuck | OOM retries |", "| --- | --- | --- | --- | --- |"]
    for name, ph in phases.items():
        out.append(f"| {name} | {sum(ph['counts'].values())} | {ph['counts'].get('completed', 0)} | {ph['counts'].get('stuck', 0)} | {ph['oom_retries']} |")
    bad = [j for j in jobs if j.get("status") in ("stuck", "failed_oom", "failed_other")]
    out += ["", "## Stuck or failed jobs", ""]
    out += [f"- `{j['id']}` ({j['status']}, attempts {j.get('attempts')}): {j.get('error')}" for j in bad] or ["None."]
    out += ["", "## Result files", ""]
    out += sorted({f"- `{j['expected_output']}`" for j in jobs if j.get("status") == "completed" and j.get("expected_output")}) or ["None."]
    out += ["", "A completed job means its expected output exists. It says nothing about whether the result is valid: audit it before claiming anything."]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("state", help="path to queue_state.json")
    ap.add_argument("--stuck", action="store_true", help="list stuck and failed jobs with their errors")
    ap.add_argument("--markdown", metavar="FILE", help="write the Markdown summary report to FILE")
    ap.add_argument("--json", action="store_true", help="print counts as JSON")
    args = ap.parse_args(argv)
    try:
        state = json.loads(Path(args.state).read_text(encoding="utf-8"))
        counts, phases = summarize(state)
    except (OSError, ValueError, KeyError) as exc:
        print(f"cannot read {args.state}: {exc}", file=sys.stderr)
        return 3
    if args.json:
        print(json.dumps({"counts": counts, "phases": {n: {"status": p["status"], "counts": p["counts"]} for n, p in phases.items()}}, indent=2))
    else:
        print(render_text(state, args.stuck))
    if args.markdown:
        Path(args.markdown).write_text(render_markdown(state), encoding="utf-8")
        print(f"wrote {args.markdown}")
    return exit_code(counts)


if __name__ == "__main__":
    sys.exit(main())
