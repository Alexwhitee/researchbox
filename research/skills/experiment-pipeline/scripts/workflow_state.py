"""Project-local state and the safety boundary shared by managed ResearchBox commands."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import uuid

STATE = ".researchbox/workflow.json"
GATES = ("G1", "G2", "G3", "G4")
DEFAULT = ["G1", "G3"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(value):
    text = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verification_hash():
    """Return a fresh per-verification reader. Never reuse digests across actions."""
    seen = {}

    def identity(path):
        st = path.stat()
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

    def file_hash(path):
        path = Path(path)
        before = identity(path)
        if path not in seen:
            value = sha(path)
            require(before == identity(path), f"changed input during verification: {path.name}")
            seen[path] = before, value
        stamp, value = seen[path]
        require(stamp == before, f"changed input during verification: {path.name}")
        return value

    def finish():
        for path, (stamp, _) in seen.items():
            require(identity(path) == stamp, f"changed input during verification: {path.name}")

    file_hash.finish = finish
    return file_hash


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def local(root, name):
    path = Path(name)
    require(name and not path.is_absolute() and ".." not in path.parts, "use a project-relative path")
    full = root / path
    require(full.resolve() == full and full != root, f"unsafe project path: {name}")
    return full


def atomic(path, text, *, overwrite=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as f:
        try:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            Path(f.name).unlink(missing_ok=True)
            raise
    try:
        if overwrite:
            os.replace(f.name, path)
        else:
            os.link(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def write(path, value):
    atomic(path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def find_project(*paths):
    roots = set()
    for candidate in (Path.cwd(), *paths):
        if candidate:
            path = Path(candidate).resolve()
            for base in (path, *path.parents):
                if (base / ".researchbox").exists():
                    roots.add(base)
                    break
    require(len(roots) <= 1, "different managed projects")
    return next(iter(roots), None)


def gates(data, current=None):
    mode = data.get("mode")
    presets = {"manual": list(GATES), "auto": [], "default": DEFAULT, None: current if current is not None else DEFAULT}
    require(mode in presets, "unknown mode")
    items = data.get("human_gates", presets[mode])
    require(isinstance(items, list) and all(x in GATES for x in items), "unknown decision point")
    return [x for x in GATES if x in items]


def safe_input(value):
    if isinstance(value, dict):
        for key, item in value.items():
            require(not re.search(r"(?i)(password|api[_-]?key|secret|private[_-]?key|(?:^|[_-])token$|credential)", key),
                    "do not store credentials")
            safe_input(item)
    elif isinstance(value, list):
        for item in value:
            safe_input(item)
    elif isinstance(value, str):
        require(not re.search(r"(?i)(-----BEGIN .*PRIVATE KEY|bearer\s+\S+|--(?:token|password|api-key)\b"
                              r"|://[^/ ]+:[^/ ]+@|(?:token|password|api[_-]?key|secret)\s*[:=]\s*\S+)", value),
                "use redacted references only")


def load(root):
    s = read(local(root, STATE))
    require(s["schema_version"] == 1, "unsupported workflow version; read existing artifacts only")
    require(s["location"] == digest(str(root)), "project moved; import artifacts without reusing approvals")
    checksum = s.pop("checksum")
    require(checksum == digest(s), "workflow state damaged; reconcile from evidence before new work")
    return s


def save(root, s):
    s["revision"] += 1
    if s.get("controls_version"):
        record = dict(revision=s["revision"], stage=s["stage"], status=s["status"], time=now(),
                      round=s["round"], state_digest=digest(s))
        if s.get("driver"):
            record.update(calls=s["driver"]["calls"], failures=s["driver"].get("failures", 0),
                          last_event=s["driver"].get("last_event"), error=s["driver"].get("error"))
            previous = read(local(root, STATE)) if (root / STATE).exists() else {}
            if any(previous.get(k) != s[k] for k in ("stage", "status", "round")):
                write(local(root, f".researchbox/checkpoints/{s['revision']:09d}.json"), dict(s, checksum=digest(s)))
        write(local(root, f".researchbox/history/{s['revision']:09d}.json"), record)
    write(local(root, STATE), dict(s, checksum=digest(s)))
    log = local(root, "PIPELINE.md")
    old = log.read_text(encoding="utf-8") if log.exists() else "# PIPELINE\n"
    lines = []
    for d in s["decisions"]:
        if f"<!-- {d['id']} -->" not in old:
            lines.append(f"\n<!-- {d['id']} -->\n- {d['time']} · {d['gate']} · {d['source']} · "
                         f"{d['choice']} — {d['reason']} {d.get('evidence', '')}\n")
        if "expired" in d and f"<!-- expired {d['id']} -->" not in old:
            lines.append(f"\n<!-- expired {d['id']} -->\n- {d['gate']} · 决定 {d['id']} 已失效。{d['expired']}\n")
    if lines:
        atomic(log, old + "".join(lines))


@contextmanager
def locked(root, expected=None, create=False):
    require(root.is_dir(), "missing project directory")
    directory = local(root, STATE).parent
    if create:
        directory.mkdir(exist_ok=True)
    # Lock a stable inode, never the JSON inode replaced by atomic updates.
    if os.name == "nt":
        import msvcrt
        lock = open(directory / ".lock", "a+b")
        msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
    else:
        import fcntl
        lock = os.open(directory, os.O_RDONLY)
        fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        if create:
            require(not (root / STATE).exists(), "already managed; use resume")
            s = {"schema_version": 1, "location": digest(str(root)), "project_id": uuid.uuid4().hex,
                 "revision": 0, "round": 1, "stage": "survey", "status": "active",
                 "pending_decision": None, "decisions": [], "batches": [], "artifacts": {},
                 "selected_idea": None, "backup_ideas": [], "checks": {}, "gaps": []}
        else:
            s = load(root)
        require(expected is None or s["revision"] == expected, "stale workflow revision; refresh status")
        before = digest(s)
        yield s
        if create or digest(s) != before:
            save(root, s)
    finally:
        if os.name == "nt":
            lock.close()
        else:
            os.close(lock)


def log(s, gate, source, choice, reason, binding=None, evidence=""):
    require(isinstance(reason, str) and reason.strip(), "decision reason required")
    record = dict(id=f"{s['project_id']}-{len(s['decisions']) + 1}", round=s["round"], gate=gate,
                  source=source, choice=choice, time=now(), reason=reason, evidence=evidence,
                  binding=binding, scope=digest([s["scope"], s["budget"]["limits"]]))
    s["decisions"].append(record)
    return record


def artifact(root, name):
    return {"path": name, "sha256": sha(local(root, name))}


def verify(root, record, file_hash=sha):
    path = local(root, record["path"])
    require(file_hash(path) == record["sha256"], f"changed input: {record['path']}")
    return path
