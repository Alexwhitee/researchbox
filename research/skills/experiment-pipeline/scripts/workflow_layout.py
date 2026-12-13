"""Scaffold and inspect project locations without changing experiment state."""
from __future__ import annotations

from itertools import combinations
from pathlib import Path, PureWindowsPath
import re

from workflow_state import STATE, atomic, local, read, require

MANIFEST = "project-layout.json"
PIPELINE = "PIPELINE.md"
RUNS = "runs"
REPORT = "outputs/experiment-pipeline/handoff.md"
EVIDENCE_SCOPE = Path(REPORT).with_name("evidence-scope.json").as_posix()
HANDOFF = Path(REPORT).parent.as_posix()
ASSETS = Path(__file__).resolve().parent.parent / "assets"
TEMPLATE = ASSETS / "project-layout"
SCAFFOLD_MARK = "# ResearchBox project layout template"
RESERVED = (MANIFEST, PIPELINE, RUNS, ".git", ".researchbox", HANDOFF)
CODE_ROLES = {"src", "configs", "scripts"}
DEFAULT_ARTIFACTS = {
    "survey": ("literature", "survey.md"),
    "idea_report": ("ideas", "idea-report.md"),
    "contract": ("paper", "paper-contract.md"),
    "plan": ("experiments", "experiment-cards.json"),
    "inventory": ("experiments", "inventory.json"),
    "baseline": ("eval", "baseline-scores.json"),
    "audit": ("results", "audit.md"),
    "ledger": ("results", "claim-ledger.csv"),
    "draft": ("paper", "paper.md"),
    "ms_ledger": ("paper", "manuscript-ledger.csv"),
    "links": ("paper", "claim-links.csv"),
}
LEGACY = {
    "ideas": ("idea-state.json", "docs/ideas/idea-state.json", "docs/ideas"),
    "experiments": ("experiment-plan", "experiment_cards.json", "inventory.json"),
    "paper": ("PAPER_CONTRACT.md", "paper.md", "paper.tex", "thesis"),
    "results": ("claim-ledger.csv", "audit.md"),
    "eval": ("baseline_scores.json", "baseline.json"),
    "data_splits": ("val.json", "validation.json", "test.json", "data/val.json",
                    "data/validation.json", "data/test.json"),
    "data_processed": ("data/derived",),
}
KEBAB = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
IDENTIFIER = re.compile(r"I[1-9][0-9]*|E[0-9]{4}")


def issue(issues, code, path, message):
    issues.append(dict(code=code, path=path, message=message))


def relative_name(name):
    require(isinstance(name, str) and name and "\\" not in name and "\0" not in name
            and not PureWindowsPath(name).drive and "://" not in name, "use a portable project-relative path")
    path = Path(name)
    require(path.parts and not path.is_absolute() and ".." not in path.parts, "use a project-relative path")
    return path.as_posix()


def project_path(root, name, kind=None):
    name = relative_name(name)
    path = local(root, name)
    for parent in path.parents:
        if parent == root:
            break
        require(not parent.exists() or parent.is_dir(), f"parent is not a directory: {parent.relative_to(root)}")
    if kind is not None and path.exists():
        require(path.is_dir() if kind == "directory" else path.is_file(), f"expected {kind}: {name}")
    return path


def parts(name):
    return tuple(part.casefold() for part in Path(name).parts)


def contains(parent, child):
    return child[:len(parent)] == parent


def name_hint(hints, path, name):
    if not KEBAB.fullmatch(name) and not IDENTIFIER.fullmatch(name):
        issue(hints, "naming", path, "prefer lower-case kebab-case for new project materials")


def configuration(root, errors, hints):
    defaults = read(TEMPLATE / MANIFEST)["paths"]
    paths = defaults.copy()
    registered = {}
    template_version = None
    present = False
    try:
        manifest = project_path(root, MANIFEST, "file")
        present = manifest.exists()
        if present:
            value = read(manifest)
            require(isinstance(value, dict) and type(value.get("schema_version")) is int
                    and value["schema_version"] == 1 and isinstance(value.get("paths"), dict)
                    and value.keys() <= {"schema_version", "paths", "template_version"},
                    "expected schema_version 1 and a paths object")
            template_version = value.get("template_version")
            require("template_version" not in value or type(template_version) is int and template_version == 1,
                    "unknown template_version")
            registered = value["paths"]
    except (OSError, RuntimeError, ValueError) as exc:
        issue(errors, "manifest", MANIFEST, str(exc))

    for role, name in registered.items():
        if role not in defaults:
            issue(errors, "unknown_role", MANIFEST, f"unknown layout role: {role}")
        elif not isinstance(name, str):
            issue(errors, "invalid_path", MANIFEST, f"{role} must be a project-relative directory")
        else:
            paths[role] = name

    valid = {}
    for role, name in paths.items():
        try:
            name = relative_name(name)
            paths[role] = name
            segments = parts(name)
            for reserved in RESERVED:
                fixed = parts(reserved)
                if role == "outputs" and reserved == HANDOFF and name == "outputs":
                    continue
                require(not contains(fixed, segments) and not contains(segments, fixed),
                        f"overlaps reserved path: {reserved}")
            require("idea-state.json" not in segments, "idea-state.json is reserved for the idea workflow")
            valid[role] = segments
            if role in registered:
                for component in Path(name).parts:
                    name_hint(hints, name, component)
        except (OSError, RuntimeError, ValueError) as exc:
            issue(errors, "invalid_path", name, f"{role}: {exc}")
    for (left, a), (right, b) in combinations(valid.items(), 2):
        if {left, right} <= CODE_ROLES and a != b:
            continue
        if contains(a, b) or contains(b, a):
            issue(errors, "overlap", paths[right], f"{right} overlaps {left} at {paths[left]}")
    return paths, registered, present, template_version


def artifact_paths(paths):
    return {key: f"{paths[role]}/{name}" for key, (role, name) in DEFAULT_ARTIFACTS.items()}


def defaults_for(root):
    errors, hints = [], []
    paths, registered, _, _ = configuration(root, errors, hints)
    require(not errors, "; ".join(f"{item['path']}: {item['message']}" for item in errors))
    for role in registered:
        project_path(root, paths[role], "directory")
    return dict(artifact_paths(paths), idea_dir=paths["ideas"])


def inspect(root):
    errors, hints = [], []
    if not root.is_dir():
        issue(errors, "project", ".", "missing project directory")
        return dict(ok=False, errors=errors, hints=hints)
    paths, registered, present, _ = configuration(root, errors, hints)
    folders = {}
    for role, name in paths.items():
        try:
            folders[role] = project_path(root, name, "directory")
        except (OSError, RuntimeError, ValueError) as exc:
            if not any(item["path"] == name for item in errors):
                issue(errors, "invalid_path", name, f"{role}: {exc}")
    fixed = {
        PIPELINE: "file", ".researchbox": "directory", STATE: "file", ".researchbox/worktrees": "directory",
        RUNS: "directory", "runs/_batches": "directory", "runs/_runtime": "directory", "runs/_sources": "directory",
        "outputs": "directory", HANDOFF: "directory", REPORT: "file", EVIDENCE_SCOPE: "file",
        "idea-state.json": "file",
    }
    for idea_folder in (folders.get("ideas"), root / "ideas", root / "docs/ideas"):
        if idea_folder is not None and idea_folder.is_dir():
            fixed[(idea_folder / "idea-state.json").relative_to(root).as_posix()] = "file"
    for name, kind in fixed.items():
        try:
            project_path(root, name, kind)
        except (OSError, RuntimeError, ValueError) as exc:
            issue(errors, "reserved_path", name, str(exc))
    # Diagnose the spelling of fixed names on both case-sensitive and case-insensitive filesystems.
    canonical = {name.casefold(): name for name in (MANIFEST, ".git", *fixed)}
    parents = {Path(name).parent for name in canonical.values()}
    for parent in sorted(parents):
        folder = root / parent
        try:
            if folder.is_dir() and folder.resolve() == folder:
                for entry in sorted(folder.iterdir()):
                    name = entry.relative_to(root).as_posix()
                    expected = canonical.get(name.casefold())
                    if expected is not None and name != expected:
                        issue(errors, "reserved_name", name, f"use the fixed name {expected}")
        except (OSError, RuntimeError) as exc:
            issue(errors, "unreadable_directory", parent.as_posix(), str(exc))
    try:
        git = project_path(root, ".git")
        require(not git.exists() or git.is_dir() or git.is_file(), "expected a Git directory or worktree file")
    except (OSError, RuntimeError, ValueError) as exc:
        issue(errors, "reserved_path", ".git", str(exc))
    for role, names in LEGACY.items():
        if role in registered:
            continue
        for name in names:
            if (root / name).exists():
                issue(hints, "legacy_location", name,
                      f"found a legacy {role} location; register its directory or keep passing the explicit path")
    for role in ("ideas", "experiments", "results", "data_splits"):
        folder = folders.get(role)
        try:
            if folder is not None and folder.is_dir():
                for file in sorted(folder.iterdir()):
                    if file.suffix.lower() in {".md", ".csv", ".json", ".yaml", ".yml"} and file.is_file():
                        name_hint(hints, file.relative_to(root).as_posix(), file.stem)
        except OSError as exc:
            issue(errors, "unreadable_directory", paths[role], str(exc))
    return dict(ok=not errors, manifest=MANIFEST if present else None, paths=paths,
                artifacts=artifact_paths(paths), errors=errors, hints=hints)


def scaffold(root):
    errors, hints, created = [], [], []
    result = dict(ok=False, created=created, errors=errors, hints=hints)
    name = "."
    try:
        root.mkdir(parents=True, exist_ok=True)
        name = MANIFEST
        manifest = project_path(root, MANIFEST, "file")
        if not manifest.exists():
            conflicts = sorted(p.name for p in root.iterdir()
                               if not (p.name == ".git" and p.is_dir() and not p.is_symlink()))
            gitignore = root / ".gitignore"
            recognized = False
            if gitignore.is_file() and not gitignore.is_symlink():
                marker = (SCAFFOLD_MARK + "\n").encode("utf-8")
                with gitignore.open("rb") as ignore:
                    recognized = ignore.read(len(marker)) == marker
            if conflicts and not recognized and not manifest.exists():
                for name in conflicts:
                    issue(errors, "nonempty_project", name, "initialize an empty directory or check an existing layout")
                return result
            try:
                atomic(manifest, (TEMPLATE / MANIFEST).read_text(encoding="utf-8"), overwrite=False)
                created.append(MANIFEST)
            except FileExistsError:
                pass
    except (OSError, RuntimeError, ValueError) as exc:
        issue(errors, "initialization", name, str(exc))
        return result

    paths, _, _, version = configuration(root, errors, hints)
    if version != 1 or errors:
        if not errors:
            issue(errors, "existing_project", MANIFEST, "use layout-check for manually registered projects")
        return result

    dirs = [*paths.values(), RUNS]
    files = {
        ".gitignore": TEMPLATE / "gitignore.template",
        PIPELINE: ASSETS / "PIPELINE.template.md",
        f"{paths['data_splits']}/dataset-notes.md": TEMPLATE / "dataset-notes.md",
        f"{paths['literature']}/index.md": TEMPLATE / "literature-index.md",
    }
    for name in (*dirs, *files):
        try:
            path = project_path(root, name, "file" if name in files else "directory")
            if name in files:
                content = files[name].read_text(encoding="utf-8")
                try:
                    atomic(path, content, overwrite=False)
                    created.append(name)
                except FileExistsError:
                    if path.read_bytes() != content.encode("utf-8"):
                        issue(hints, "preserved", name, "kept the existing file")
            elif not path.exists():
                path.mkdir(parents=True, exist_ok=True)
                created.append(name)
        except (OSError, RuntimeError, ValueError) as exc:
            issue(errors, "conflict", name, str(exc))
    result["ok"] = not errors
    return result
