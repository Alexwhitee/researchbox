"""Local project backups, verification and export of inspectable run records."""
from pathlib import Path
import shutil
import tempfile

import workflow_layout as layout
from workflow_state import (STATE, artifact, atomic, digest, load, local, locked, now, read, require, sha,
                            verify, write)


def validate(root, s):
    require(not s.get("grant") and not any(b["status"] in ("running", "approved") for b in s["batches"]),
            "wait for running jobs and reconcile reservations")
    require(not any(s["budget"]["reserved"].values()), "unsettled reservations")
    for ref in s["artifacts"].values():
        verify(root, ref)
    for b in s["batches"]:
        for k in ("queue", "selection", "units"):
            if b.get(k):
                verify(root, b[k])
        for name, expected in b["snapshot"]["files"].items():
            verify(root, dict(path=b["snapshot"]["path"] + "/" + name, sha256=expected))
        for j in b["jobs"]:
            for k in ("card", "manifest", "metrics"):
                if k in j:
                    verify(root, j[k])
    if s.get("quality"):
        import workflow_paper
        workflow_paper.check(root, s)
    # The recorded command in a receipt contains the original absolute paths.
    # Verify that identity at the original location and the file digests while staged.
    if s.get("evidence_version") and "ledger" in s["artifacts"] and digest(str(root)) == s["location"]:
        from workflow_evidence import verify_evidence
        verify_evidence(root, s)


def files(root):
    from workflow_runs import EXCLUDE
    for path in root.rglob("*"):
        parts = path.relative_to(root).parts
        if parts[0] == ".researchbox":
            if parts[1:2] not in (("history",), ("checkpoints",), ("workflow.json",)):
                continue
        elif any(EXCLUDE.search(p) or p in ("__pycache__", ".git", "node_modules") for p in parts):
            continue
        if path.is_symlink() or not path.is_file() or path.suffix.lower() in (".key", ".pem", ".pyc"):
            continue
        yield path.relative_to(root).as_posix()


def backup(root, data):
    dest = Path(data["path"]).expanduser().resolve()
    require(not dest.exists() and root not in dest.parents and dest != root, "new external backup directory required")
    with locked(root, data.get("revision")) as s:
        require(not s.get("workspaces"), "back up linked Git worktrees and repository together externally")
        validate(root, s)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            folder = Path(tmp).resolve() / "archive"
            folder.mkdir(mode=0o700)
            hashes = {}
            for name in sorted(files(root)):
                path = local(root, name)
                target = local(folder / "project", name)
                target.parent.mkdir(parents=True, exist_ok=True)
                hashes[name] = sha(path)
                shutil.copy2(path, target)
                require(sha(target) == hashes[name], "file changed while copying")
            for name, expected in hashes.items():
                verify(root, dict(path=name, sha256=expected))
            validate(folder / "project", s)
            record = dict(schema=1, project=s["project_id"], location=s["location"],
                          revision=s["revision"], created=now(), files=hashes)
            write(folder / "manifest.json", record)
            folder.rename(dest)
    return dict(path=str(dest), project=record["project"], revision=record["revision"], sha256=sha(dest/"manifest.json"))


def restore(root, data):
    folder = Path(data["path"]).expanduser().resolve()
    require(not root.exists() and root.parent.is_dir(), "restore only into a missing original project directory")
    manifest = verify(folder, dict(path="manifest.json", sha256=data["sha256"]))
    record = read(manifest)
    require(record["schema"] == 1 and record["location"] == digest(str(root)), "wrong project location")
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        stage = Path(tmp).resolve() / "project"
        stage.mkdir(mode=0o700)
        for name, expected in record["files"].items():
            require(layout.relative_name(name) == name, "noncanonical backup path")
            source = verify(folder / "project", dict(path=name, sha256=expected))
            dest = local(stage, name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, dest)
            require(sha(dest) == expected, "backup changed during restore")
        s = read(local(stage, STATE))
        require(s.pop("checksum") == digest(s) and s["project_id"] == record["project"]
                and s["revision"] == record["revision"] and s["location"] == record["location"],
                "backup identity or checksum mismatch")
        validate(stage, s)
        if s["status"] == "active":
            s.update(status="paused", reason="已从备份恢复。核对备份时间之后的作业和费用，再明确恢复。")
            s["revision"] += 1
            write(local(stage, STATE), dict(s, checksum=digest(s)))
        require(not root.exists(), "project appeared during restore")
        stage.rename(root)
    restored = load(root)
    validate(root, restored)
    return restored


def export(root, s, out):
    paths = layout.inspect(root)["paths"]
    prefix = layout.HANDOFF + "/"
    results = paths["results"] + "/"
    records = {prefix + "resources.json": dict(budget=out["budget"], driver=s["driver"],
                                              deadline=s["scope"].get("deadline_epoch")),
               results + "coverage.json": out.get("coverage", {}),
               results + "statistics.json": dict(protocol=s.get("protocol"), findings=s.get("findings", [])),
               results + "limitations.json": dict(reason=s.get("reason"), limitations=s.get("limitations", []),
                                                 attempts=s.get("attempts"), iterations=s.get("iterations", []),
                                                 ideas=s.get("idea_history", [])),
               prefix + "runs.json": s["batches"]}
    for name, obj in records.items():
        write(local(root, name), obj)
    note = prefix + "reproduce.md"
    atomic(local(root, note), "# 复现说明\n\n先核对 delivery.json 的文件摘要。按 runs.json 中的轮次和"
           "依赖读取 snapshot、data、interpreter、jobs 的 argv、seed、card 和 manifest。"
           "以快照中的只读程序和原始输入在相同环境的新目录复跑，避免覆盖原证据。"
           "从 observations 按 statistics.json 中的统计协议重算，按记录的单位和阈值核验。"
           "原始材料的共享仍受授权约束。\n")
    refs = [*s["artifacts"].values(), *s.get("quality", {}).get("inputs", []),
            *s.get("quality", {}).get("reviews", []), *s["mandate"]["materials"].values()]
    refs.extend(artifact(root, name) for name in [*records, note, layout.REPORT, layout.EVIDENCE_SCOPE])
    for b in s["batches"]:
        refs.append(b["data"])
        for j in b["jobs"]:
            refs.extend(j[k] for k in ("card", "metrics", "manifest") if k in j)
    write(local(root, prefix + "delivery.json"), dict(project=s["project_id"], revision=s["revision"],
          target=s["target"], met=out["target_met"], delivery=out["delivery_type"], files=refs))
