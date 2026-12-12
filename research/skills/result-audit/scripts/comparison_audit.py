"""Mechanical audit of two attempts under a declared evaluation protocol."""

from __future__ import annotations

import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import median
import subprocess
import sys


MANAGED_PAIR_VERSION = 1
REPORT_FORMAT = "researchbox-comparison-v1"
CONTROLS = {
    "accuracy": ("dataset_version", "metric_definition", "tuning_budget"),
    "median": ("workload", "environment", "warmup", "resource_limit", "unit"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def project_file(root, path):
    resolved = (root / path).resolve()
    require(resolved.is_relative_to(root), f"path is outside --root: {path}")
    return resolved


def read_object(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(data, dict), f"{path.name} must be a JSON object")
    return data


def timestamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(result.utcoffset() is not None, "timestamps require a UTC offset")
    return result


def read_table(path, keys, value_column=None, section=None):
    needed = set(keys)
    if value_column:
        needed.update(("value", "split"))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        headings = rows.fieldnames or []
        require(needed <= set(headings) and len(headings) == len(set(headings)),
                f"{path.name}: expected CSV columns {sorted(needed)}")
        result = {}
        for row in rows:
            label = f"{path.name}:{rows.line_num}"
            require(None not in row and all(row[k] is not None for k in needed), f"{label}: malformed row")
            key = tuple(row[k].strip() for k in keys)
            require(all(key) and key not in result, f"{label}: empty or duplicate evaluation key {key}")
            value = None
            if value_column:
                require(row["split"].strip() == section, f"{label}: split differs from {section}")
                try:
                    value = float(row["value"])
                except ValueError as exc:
                    raise ValueError(f"{label}: invalid metric value") from exc
                require(math.isfinite(value), f"{label}: non-finite metric value")
                if value_column == "accuracy":
                    require(value in (0, 1), f"{label}: correctness must be 0 or 1")
                else:
                    require(value > 0, f"{label}: ratio needs a positive measurement")
            result[key] = value
        require(result, f"{path.name}: no rows")
        return result


def managed_spec(root, manifest, run):
    """Only a frozen paired job may use one receipt for both named arms."""
    card = read_object(project_file(root, run["card_path"]))
    binding = card["workflow"]
    pair = binding["paired"]
    require(binding["run_id"] == run["run_id"], "unbound paired job")
    for ref in [pair["evaluation_units"], *(s["units"] for s in pair["selection_sets"])]:
        require(sha256(project_file(root, ref["path"])) == ref["sha256"], "paired unit list changed")
    summary = Path(manifest).with_name("metrics.json")
    require(any(a["kind"] == "metrics" and project_file(root, a["path"]) == project_file(root, summary)
                for a in run["artifacts"]), "unregistered managed summary")
    spec = dict(experiment_id=card["experiment_id"], claim_id=card["claim_id"], purpose="final",
                metric=pair["metric"], evaluation_split=card["split"], frozen_at=card["approval"]["approved_at"],
                evaluation_units=pair["evaluation_units"]["path"],
                selection_sets=[dict(split=s["split"], units=s["units"]["path"]) for s in pair["selection_sets"]])
    for arm in ("baseline", "candidate"):
        spec[arm] = dict(manifest=manifest, results=Path(manifest).with_name(arm + ".csv").as_posix(),
                         controls=pair["controls"])
    return spec, binding


def compare(spec_path, root):
    report = {"format": REPORT_FORMAT, "status": "PASS", "eligible_for_formal": False,
              "metrics": {}, "sources": {}, "findings": []}

    def finding(status, source, detail):
        report["findings"].append({"status": status, "source": source, "detail": detail})
        if status == "FAIL" or report["status"] == "PASS":
            report["status"] = status

    stamps = {}

    def source(path):
        st = path.stat()
        stamp = st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns
        if path not in stamps:
            stamps[path] = stamp
            report["sources"][path.relative_to(root).as_posix()] = sha256(path)
        require(stamps[path] == stamp, f"{path.name} changed during comparison")
        return path

    def checked(label, callback):
        try:
            return callback()
        except (FileNotFoundError, KeyError) as exc:
            finding("WARN", label, f"missing input or field: {exc}")
        except (OSError, ValueError, TypeError, AttributeError, csv.Error) as exc:
            finding("FAIL", label, str(exc))
        return None

    checked_manifests = set()

    def check_arm(name, contract, unit_path, keys, mode, split):
        arm = contract[name]
        manifest_path = source(project_file(root, arm["manifest"]))
        raw_path = source(project_file(root, arm["results"]))
        run = read_object(manifest_path)
        if run.get("schema_version") == "1.1" and manifest_path not in checked_manifests:
            checker = Path(__file__).resolve().parents[2] / "experiment-run/scripts/run_manifest.py"
            if not checker.is_file():
                finding("WARN", name, "install experiment-run to verify snapshot and data identity")
            else:
                result = subprocess.run([sys.executable, "-I", str(checker), "validate", str(manifest_path),
                                         "--base", str(root), "--check-files"], capture_output=True, text=True)
                require(result.returncode == 0, "snapshot, execution card, data or registered outputs changed")
                checked_manifests.add(manifest_path)
        require(run["experiment_id"] == contract["experiment_id"], "run belongs to a different experiment card")
        require(type(run["exit_code"]) is int and run["exit_code"] == 0 and run["timed_out"] is False,
                "run failed, timed out, or lacks a successful exit")
        require(timestamp(run["started_at"]) >= timestamp(contract["frozen_at"]), "run predates the declared protocol")
        for path, kind in ((raw_path, "metrics"), (unit_path, "artifact")):
            entries = [entry for entry in run["artifacts"] if entry.get("kind") == kind
                       and project_file(root, entry["path"]) == path]
            if not entries:
                finding("WARN", name, f"{path.name} was not registered in the run manifest as {kind}")
            else:
                require(len(entries) == 1 and entries[0].get("sha256") == report["sources"][path.relative_to(root).as_posix()],
                        f"{path.name} differs from the run manifest or has duplicate registrations")
        if run["manifest_completeness"] != "COMPLETE":
            finding("WARN", name, "run manifest is incomplete")
        environment = source(project_file(root, run["environment_path"]))
        require(report["sources"][environment.relative_to(root).as_posix()] == run["environment_sha256"],
                "the recorded environment snapshot changed")
        if contract["purpose"] == "final":
            card_path = source(project_file(root, run["card_path"]))
            require(report["sources"][card_path.relative_to(root).as_posix()] == run["card_sha256"],
                    "the execution card differs from the recorded card")
            if card_path.suffix.lower() != ".json":
                finding("WARN", name, "formal comparison needs a JSON execution card to check evidence eligibility")
            else:
                card = read_object(card_path)
                require(card["experiment_id"] == contract["experiment_id"], "execution card identity differs")
                require(card.get("paper_evidence_eligible") is True, "execution card is not eligible for paper evidence")
                flags = [card[k] == "approved" for k in ("status", "card_status") if k in card]
                if "approved" in card:
                    flags.append(card["approved"] is True)
                require(flags and all(flags), "execution card lacks consistent approval")
                require(card.get("evidence_label") != "PRELIMINARY_NON_PAPER"
                        and card.get("mode") not in ("debug", "cheap_evaluation", "diagnostic"),
                        "preliminary card cannot support a formal comparison")
        controls = arm["controls"]
        require(isinstance(controls, dict), "controls must be an object")
        for field in CONTROLS[mode]:
            if controls.get(field) is None or controls.get(field) == "":
                finding("WARN", name, f"missing comparison control: {field}")
        require(isinstance(run["run_id"], str) and run["run_id"].strip(), "run has no usable identity")
        return run["run_id"], raw_path, controls, read_table(raw_path, keys, mode, split)

    def calculate():
        path = source(project_file(root, spec_path.resolve()))
        report["spec"] = path.relative_to(root).as_posix()
        spec = read_object(path)
        managed = spec.get("schema_version") == "1.1" and "run_id" in spec
        if managed:
            spec, binding = managed_spec(root, report["spec"], spec)
        mode, purpose = spec["metric"], spec["purpose"]
        report.update(claim_id=spec["claim_id"], experiment_id=spec["experiment_id"], purpose=purpose, metric=mode)
        require(re.fullmatch(r"C[1-9]\d*", spec["claim_id"]), "claim_id must be a research claim ID")
        require(isinstance(spec["experiment_id"], str) and spec["experiment_id"].strip(), "experiment_id is required")
        require(mode in CONTROLS and purpose in ("final", "exploratory"), "unknown metric or comparison purpose")
        split, keys = spec["evaluation_split"], spec.get("keys", ["unit_id"])
        require(isinstance(split, str) and split.strip(), "evaluation_split must be named")
        require(isinstance(keys, list) and keys and keys[0] == "unit_id"
                and all(isinstance(key, str) and key and key not in ("split", "value") for key in keys)
                and len(keys) == len(set(keys)), "keys must start with unit_id and contain unique column names")
        unit_path = source(project_file(root, spec["evaluation_units"]))
        expected = read_table(unit_path, keys)
        if purpose == "final":
            checks = spec.get("selection_sets")
            if checks is None:
                finding("WARN", "selection_sets", "no declared model, configuration or threshold selection inputs")
            else:
                require(isinstance(checks, list), "selection_sets must be a list")
                evaluation_ids = {key[0] for key in expected}
                for entry in checks:
                    name = entry["split"]
                    require(name.strip().lower() not in {split.strip().lower(), "test", "held-out", "holdout"},
                            f"evaluation or test split was used for selection: {name}")
                    selection = source(project_file(root, entry["units"]))
                    ids = {key[0] for key in read_table(selection, ["unit_id"])}
                    require(not evaluation_ids.intersection(ids), f"{selection.name}: selection includes evaluation units")
        arms = [checked(name, lambda: check_arm(name, spec, unit_path, keys, mode, split))
                for name in ("baseline", "candidate")]
        if any(arm is None for arm in arms):
            return
        base, candidate = arms
        require((managed or base[0] != candidate[0]) and base[1] != candidate[1],
                "both arms reference the same run or raw result")
        require(base[2] == candidate[2], "compared runs declare different controls")
        for name, arm in zip(("baseline", "candidate"), arms):
            missing, extra = expected.keys() - arm[3].keys(), arm[3].keys() - expected.keys()
            if missing or extra:
                finding("FAIL", name, f"{arm[1].name}: missing {sorted(missing)[:3]}, unexpected {sorted(extra)[:3]}")
        if report["status"] == "FAIL":
            return
        if mode == "accuracy":
            b, c = (sum(arm[3].values()) / len(expected) for arm in arms)
            report["metrics"] = {"baseline_accuracy": b, "candidate_accuracy": c,
                                 "delta_percentage_points": (sum(candidate[3].values()) - sum(base[3].values())) / len(expected) * 100}
        else:
            b, c = (median(arm[3].values()) for arm in arms)
            ratio = c / b
            require(all(math.isfinite(x) for x in (b, c, ratio)), "median or ratio is not finite")
            report["metrics"] = {"baseline_median": b, "candidate_median": c, "candidate_over_baseline": ratio}
        if managed:
            # The same raw observations must support the worker summary and the paired report.
            summary_path = source(path.with_name("metrics.json"))
            summary = read_object(summary_path)
            value = summary
            for part in binding["criterion"]["metric"].split("."):
                value = value[part]
            require(summary["n"] == len(expected) and summary["split"] == split
                    and summary.get("seed") == binding["seed"]
                    and type(value) in (int, float) and type(summary["baseline"]) in (int, float)
                    and math.isclose(value, c) and math.isclose(summary["baseline"], b),
                    "paired measurements differ from registered summary")
        report["paired_units"] = len(expected)
        for path in stamps:
            source(path)
        report["eligible_for_formal"] = purpose == "final" and report["status"] == "PASS"

    checked("protocol", calculate)
    return report
