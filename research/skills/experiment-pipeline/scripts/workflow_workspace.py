"""Git identity and worktree allocation for a managed idea."""
from pathlib import Path
import subprocess

from workflow_state import digest, local, require


def git(root, *args, optional=False):
    result = subprocess.run(["git", "-C", str(root), *args], text=True, capture_output=True)
    if optional and result.returncode:
        return None
    require(result.returncode == 0, result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.strip()


def commit(root, ref):
    require(isinstance(ref, str) and ref.strip(), "provide a Git baseline commit")
    return git(root, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}")


def idea_key(s, idea_id=None):
    idea_id = idea_id or s.get("selected_idea")
    return digest([s["idea_dir"], idea_id])[:16] if idea_id and s.get("idea_dir") else None


def required(s):
    return idea_key(s) is not None and (
        s["scope"].get("worktree") is True or "workspaces" in s or (s.get("fallback_policy") is not None and not s.get("mandate"))
    )


def verify_path(root, entry):
    path = local(root, entry["path"])
    label = f'{path} ({entry["branch"]})'
    require(path.is_dir() and git(path, "rev-parse", "--show-toplevel", optional=True) == str(path)
            and git(path, "symbolic-ref", "--quiet", "HEAD", optional=True) == "refs/heads/" + entry["branch"]
            and git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
            == git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"),
            f"idea worktree mismatch: {label}")
    require(git(path, "merge-base", "--is-ancestor", entry["base_sha"], "HEAD", optional=True) is not None,
            f"idea worktree diverged from its registered baseline: {label}")
    return path


def register(root, s):
    key = idea_key(s)
    require(key, "select an idea before creating its workspace")
    top = git(root, "rev-parse", "--show-toplevel")
    prefix = root.relative_to(Path(top).resolve()).as_posix()
    entries = s.setdefault("workspaces", {})
    if "workspace_base" not in s:
        s["workspace_base"] = commit(root, s.get("base_commit", "HEAD"))
    base = s.get("idea_base", s["workspace_base"])
    if key not in entries:
        branch = f'exp/rb-{s["project_id"][:12]}/{s["selected_idea"].lower()}-{key}'
        path = f".researchbox/worktrees/{key}"
        require(git(root, "show-ref", "--verify", "--hash", f"refs/heads/{branch}", optional=True) is None
                and not local(root, path).exists(), f"idea workspace already exists: {local(root, path)} ({branch})")
        entries[key] = dict(idea_id=s["selected_idea"], idea_key=key, idea_dir=s["idea_dir"], base_sha=base,
                            branch=branch, path=path, source_path=(Path(path) / prefix).as_posix(), ready=False)
    entry = entries[key]
    require("idea_base" not in s or entry["base_sha"] == base, "idea already has a different baseline")
    return entry


def allocate(root, entry):
    path = local(root, entry["path"])
    if not entry["ready"] and not path.exists():
        ref = git(root, "show-ref", "--verify", "--hash", f'refs/heads/{entry["branch"]}', optional=True)
        require(ref in (None, entry["base_sha"]), f"unverified interrupted worktree: {path} ({entry['branch']})")
        path.parent.mkdir(parents=True, exist_ok=True)
        if ref is None:
            git(root, "worktree", "add", "-b", entry["branch"], str(path), entry["base_sha"])
        else:
            git(root, "worktree", "add", str(path), entry["branch"])
    verify_path(root, entry)
    entry["ready"] = True


def source(root, s):
    if not required(s):
        return root, None
    entry = s.get("workspaces", {}).get(idea_key(s))
    require(entry and entry["ready"], "create the selected idea workspace before implementation or trial")
    path = verify_path(root, entry)
    source_root = local(root, entry["source_path"])
    require(source_root.is_dir(), f"missing idea source directory: {source_root}")
    return source_root, dict(idea_id=entry["idea_id"], idea_key=entry["idea_key"], base_sha=entry["base_sha"],
                             branch=entry["branch"], head_sha=commit(path, "HEAD"),
                             dirty=bool(git(path, "status", "--porcelain", "--untracked-files=normal")))
