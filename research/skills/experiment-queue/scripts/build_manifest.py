#!/usr/bin/env python3
"""build_manifest.py: expand a grid spec into a queue_manager manifest.json.

Usage:
    python3 build_manifest.py --config grid_spec.json --output manifest.json
    python3 build_manifest.py --config grid_spec.yaml --output manifest.json   # needs PyYAML

The result is validated with the same rules queue_manager.py applies at launch
(unique safe job ids, expected_output on every job, no unresolved ${...}
placeholders, no dependency cycles). A spec that fails validation is not written
unless --force is given.

Grid spec:

project: my_grid_experiment
cwd: <REMOTE_PROJECT_DIR>
conda: my_env
gpus: [0, 1, 2, 3]
max_parallel: 4
oom_retry: {delay: 120, max_attempts: 3}
phases:
  - name: train_teachers
    grid: {N: [384, 512]}
    template:
      id: "teacher_N${N}"
      cmd: "python run_train.py --n_hidden ${N} --seed 42"
      expected_output: "checkpoints/teacher_N${N}.pt"
  - name: distill
    depends_on: [train_teachers]
    grid: {N: [384, 512], seed: [42, 200]}
    template:
      id: "s${seed}_N${N}"
      cmd: "python run_distill.py --n_hidden ${N} --seed ${seed}"
      expected_output: "results/distill_N${N}_seed${seed}.json"

Placeholders: ${name} is replaced from the grid values; ${GPU} is left in place
for queue_manager.py to fill with the assigned GPU index.
"""

import argparse
import itertools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from queue_manager import validate_manifest  # noqa: E402


def substitute(template, values):
    """Substitute ${var} placeholders in a string, dict or list."""
    if isinstance(template, str):
        def replace(match):
            key = match.group(1)
            return str(values[key]) if key in values else match.group(0)
        return re.sub(r"\$\{([^}]+)\}", replace, template)
    if isinstance(template, dict):
        return {k: substitute(v, values) for k, v in template.items()}
    if isinstance(template, list):
        return [substitute(v, values) for v in template]
    return template


def expand_grid(grid):
    """Cartesian product over the grid's value lists."""
    keys = list(grid.keys())
    for combo in itertools.product(*[grid[k] for k in keys]):
        yield dict(zip(keys, combo))


def build(config):
    out = {
        "project": config.get("project", "unknown"),
        "cwd": config.get("cwd", "."),
        "conda": config.get("conda", "base"),
        "gpus": config.get("gpus", list(range(8))),
        "max_parallel": config.get("max_parallel", 8),
        "oom_retry": config.get("oom_retry", {"delay": 120, "max_attempts": 3}),
        "phases": [],
    }
    for optional in ("conda_hook", "gpu_free_threshold_mib", "strict", "deadline_epoch", "stop_file", "pause_file"):
        if optional in config:
            out[optional] = config[optional]
    for phase in config.get("phases", []):
        phase_out = {"name": phase["name"], "depends_on": phase.get("depends_on", []), "jobs": []}
        grid = phase.get("grid", {})
        template = phase.get("template", {})
        if not grid:
            phase_out["jobs"].append({
                "id": template.get("id", phase["name"]),
                "cmd": template["cmd"],
                "expected_output": template.get("expected_output"),
            })
        else:
            for values in expand_grid(grid):
                job = {"id": substitute(template["id"], values), "cmd": substitute(template["cmd"], values)}
                if "expected_output" in template:
                    job["expected_output"] = substitute(template["expected_output"], values)
                phase_out["jobs"].append(job)
        out["phases"].append(phase_out)
    return out


def load_config(path):
    text = path.read_text(encoding="utf-8")
    if path.suffix in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError:
            raise SystemExit("PyYAML is not installed: pip install pyyaml, or write the grid spec as JSON.")
        return yaml.safe_load(text)
    return json.loads(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="grid spec, JSON or YAML")
    ap.add_argument("--output", required=True, help="manifest.json to write")
    ap.add_argument("--force", action="store_true", help="write the manifest even if validation fails")
    args = ap.parse_args(argv)

    manifest = build(load_config(Path(args.config)))
    errors, warnings = validate_manifest(manifest)
    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors and not args.force:
        print("Manifest not written (fix the grid spec, or pass --force).")
        return 1

    Path(args.output).write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    total = sum(len(ph["jobs"]) for ph in manifest["phases"])
    print(f"Built manifest with {len(manifest['phases'])} phases, {total} total jobs")
    print(f"Saved to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
