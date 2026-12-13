"""Operator controls and one-off skill handoffs. No background dispatch here."""
from __future__ import annotations

from pathlib import Path
import uuid
import shutil

from workflow_policy import SKILLS
from workflow_state import STATE, atomic, gates, local, log, require, sha


def skill(name):
    require(name and Path(name).name == name and name not in (".", ".."), "invalid skill name")
    paths = [SKILLS]
    if SKILLS.parent.name == "research":
        paths.extend(SKILLS.parents[1] / pack / "skills" for pack in ("router", "paper", "thesis", "presentation"))
    for path in paths:
        guide = path / name / "SKILL.md"
        if guide.is_file():
            return str(guide)
    raise ValueError("skill is not installed")


def snapshot(root, data, revision):
    guide = skill(data["skill"])
    files = data.get("files", [])
    require(isinstance(files, list), "list the files for this analysis")
    folder = "outputs/one-off/" + uuid.uuid4().hex
    base = local(root, folder)
    (base / "input").mkdir(parents=True)
    for name in files:
        source = local(root, name)
        require(source.is_file() and not any(part.startswith(".") for part in Path(name).parts)
                and not name.startswith("outputs/one-off/"), "expected a public project file")
        dest = local(base / "input", name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with source.open("rb") as src, dest.open("xb") as dst:
            shutil.copyfileobj(src, dst)
        require(sha(dest) == sha(source), "input changed while copying")
        dest.chmod(0o444)
    (base / "output").mkdir()
    return dict(skill=guide, revision=revision, snapshot=folder + "/input", output=folder + "/output",
                next="use this skill on the snapshot only, save separate outputs")


def operator(root, s, cmd, data, pause):
    require(s["status"] != "stopped", "stopped project cannot restart")
    if cmd == "upgrade":
        if not s.get("controls_version"):
            name = f".researchbox/pre-upgrade-{s['revision']}.json"
            atomic(local(root, name), local(root, STATE).read_text(encoding="utf-8"), overwrite=False)
            s.update(controls_version=1, upgrade_backup=name)
    elif cmd == "mode":
        require(data.get("mode") in ("default", "manual", "auto"), "choose a mode")
        s.update(mode=data["mode"], human_gates=gates(data))
        log(s, "change", "human", "mode", data.get("reason", data["mode"]))
        if s["mode"] != "auto" and s["status"] == "active":
            pause(root, s, "pause", {})
    else:
        guide = skill(data["skill"])
        kind = data["kind"]
        require(kind in ("code", "protocol", "result", "draft", "batch"), "specify the affected scope")
        if s["status"] == "active":
            pause(root, s, "pause", {})
        require(s["status"] in ("paused", "finished"), "reconcile the project first")
        if s["stage"] == "running":
            import workflow_runs as runs
            batch = s["batches"][-1]
            runs.cancel_pending(s, batch)
            runs.reconcile(root, s)
        s.update(status="paused", takeover=dict(skill=guide, kind=kind))
        log(s, "control", "human", "task", kind, evidence=data["skill"])
