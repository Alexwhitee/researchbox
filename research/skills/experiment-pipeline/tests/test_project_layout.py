import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

import pytest

from scenario import CPU, PROTOCOL, TRIAL, Project, load, read, table, workflow, write
from workflow_workspace import git


def command(root, name):
    completed = subprocess.run(
        [sys.executable, workflow.__file__, name, "--project", str(root)],
        text=True, capture_output=True,
    )
    return completed.returncode, json.loads(completed.stdout)


def test_layout_init_repeats_without_replacing_files(tmp_path):
    git(tmp_path, "init", "-b", "main")
    code, created = command(tmp_path, "layout-init")
    assert code == 0 and "project-layout.json" in created["created"]
    assert not (tmp_path / ".researchbox").exists()
    assert workflow.apply(tmp_path, "status")["status"] == "unmanaged"
    first = read(tmp_path / "project-layout.json")
    (tmp_path / "PIPELINE.md").write_text("Author's notes")
    (tmp_path / "literature/index.md").unlink()
    (tmp_path / "src").rmdir()
    (tmp_path / "src").write_text("collision")
    code, result = command(tmp_path, "layout-init")
    assert code == 2 and {row["path"] for row in result["errors"]} == {"src"}
    assert result["created"] == ["literature/index.md"]
    assert [row["path"] for row in result["hints"]] == ["PIPELINE.md"]
    assert (tmp_path / "src").read_text() == "collision"
    assert (tmp_path / "PIPELINE.md").read_text() == "Author's notes"
    assert first == read(tmp_path / "project-layout.json")
    ignored = subprocess.run(["git", "-C", str(tmp_path), "check-ignore",
                              "data/raw/original.csv", "literature/pdfs/download.pdf", "runs/E0001/metrics.json",
                              "src/__pycache__/module.pyc", "paper/main.tex", "data/splits/dataset-notes.md"],
                             check=True, capture_output=True, text=True).stdout.splitlines()
    assert ignored == ["data/raw/original.csv", "literature/pdfs/download.pdf",
                       "runs/E0001/metrics.json", "src/__pycache__/module.pyc"]
    assert command(tmp_path, "layout-check")[0] == 2


def test_old_project_check_is_read_only_and_manual_registration_preserves_names(tmp_path):
    legacy = ["docs/ideas/idea-state.json", "PAPER_CONTRACT.md", "experiment_cards.json", "data/val.json"]
    for name in legacy:
        write(tmp_path / name, {})
    before = {f.relative_to(tmp_path): f.read_bytes() for f in tmp_path.rglob("*") if f.is_file()}
    code, result = command(tmp_path, "layout-check")
    assert code == 0 and {row["path"] for row in result["hints"]} == {*legacy, "docs/ideas"}
    assert command(tmp_path, "layout-init")[0] == 2
    assert {f.relative_to(tmp_path): f.read_bytes() for f in tmp_path.rglob("*") if f.is_file()} == before

    paths = {"ideas": "docs/ideas", "paper": "University Thesis", "src": "Upstream_Package",
             "configs": "Upstream_Package/settings"}
    write(tmp_path / "project-layout.json", dict(schema_version=1, paths=paths))
    write(tmp_path / "University Thesis/Chapter_01.json", {})
    code, result = command(tmp_path, "layout-check")
    assert code == 0 and not result["errors"]
    assert result["artifacts"]["contract"] == "University Thesis/paper-contract.md"
    assert {row["path"] for row in result["hints"] if row["code"] == "naming"} == {
        "University Thesis", "Upstream_Package", "Upstream_Package/settings",
    }
    assert command(tmp_path, "layout-init")[0] == 2
    assert not (tmp_path / "runs").exists()


@pytest.mark.parametrize("explicit", [False, True])
def test_survey_prefers_explicit_path_then_default(tmp_path, explicit):
    p = Project(tmp_path, target="survey")
    default = tmp_path / "literature/survey.md"
    default.parent.mkdir()
    default.write_text("Default survey")
    options = {}
    if explicit:
        (tmp_path / "Existing Survey.md").write_text("Existing survey")
        options["report"] = "Existing Survey.md"
    p.event("survey", **options)
    assert p.out["artifacts"]["survey"]["path"] == options.get("report", "literature/survey.md")


@pytest.mark.parametrize(("paths", "problem", "location"), [
    ({"data_processed": "data/raw/derived"}, "overlap", "data/raw/derived"),
    ({"data_processed": "DATA/RAW"}, "overlap", "DATA/RAW"),
    ({"ideas": "runs/custom"}, "invalid_path", "runs/custom"),
    ({"results": "outputs/experiment-pipeline/tables"}, "invalid_path", "outputs/experiment-pipeline/tables"),
    ({"papers": "docs"}, "unknown_role", "project-layout.json"),
    ({"ideas": "../ideas"}, "invalid_path", "../ideas"),
    ({"ideas": "/outside/ideas"}, "invalid_path", "/outside/ideas"),
    ({"ideas": "C:/outside/ideas"}, "invalid_path", "C:/outside/ideas"),
])
def test_layout_check_reports_conflicts(tmp_path, paths, problem, location):
    write(tmp_path / "project-layout.json", dict(schema_version=1, paths=paths))
    code, result = command(tmp_path, "layout-check")
    assert code == 2
    assert (problem, location) in {(item["code"], item["path"]) for item in result["errors"]}


def test_layout_check_rejects_reserved_links_and_checks_missing_artifacts_as_normal(tmp_path):
    project = tmp_path / "project"
    assert command(project, "layout-init")[0] == 0
    code, result = command(project, "layout-check")
    assert code == 0 and not result["hints"]
    assert not (project / result["artifacts"]["draft"]).exists()
    outside = tmp_path / "outside"
    outside.mkdir()
    (project / "ideas/idea-state.json").symlink_to(outside / "state.json")
    (project / "outputs/experiment-pipeline").mkdir()
    (project / "outputs/experiment-pipeline/Handoff.md").touch()
    (project / ".researchbox").symlink_to(outside)
    code, result = command(project, "layout-check")
    assert code == 2
    assert {item["path"] for item in result["errors"]} >= {
        ".researchbox", "ideas/idea-state.json", "outputs/experiment-pipeline/Handoff.md",
    }


def test_layout_changes_do_not_move_approved_legacy_inputs(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.event("batch", **p.spec(1))
    write(tmp_path / "project-layout.json", dict(schema_version=1, paths={
        "experiments": "new-plans", "paper": "new-paper", "ideas": "new-ideas",
    }))
    p.execute(1)
    p.event("trial", **TRIAL)
    p.event("change", kind="protocol", reason="Review the registered plan")
    p.event("plan", protocol=PROTOCOL)
    assert p.out["idea_dir"] == "ideas" and p.out["plan"] == "experiment_cards.json"
    assert p.out["artifacts"]["contract"]["path"] == "PAPER_CONTRACT.md"
    assert load(tmp_path)["batches"][0]["data"]["path"] == "val.json"


class LayoutProject(Project):
    def event(self, event, **data):
        fields = {
            "pool": {"idea_dir": None},
            "eligible": {"report": "idea_report"},
            "plan": {name: name for name in ("contract", "plan", "inventory")},
            "analysis": {"audit": "audit", "ledger": "ledger"},
            "draft": {name: name for name in ("draft", "ms_ledger", "links")},
        }
        if event == "draft":
            ledger = self.root / data["ms_ledger"]
            with ledger.open(newline="") as file:
                rows = list(csv.DictReader(file))
            rows[0]["file"] = self.locations["draft"]
            table(ledger, list(rows[0]), rows)
        for field, artifact in fields.get(event, {}).items():
            source = data.pop(field)
            if artifact:
                (self.root / source).rename(self.root / self.locations[artifact])
        return super().event(event, **data)

    def spec(self, i):
        spec = super().spec(i)
        spec["data"] = f"data/splits/{spec['split']}.json"
        spec["sources"] = ["eval/shared_eval.py", "src/candidate.py"]
        spec["jobs"][0]["argv"][1] = spec["sources"][0]
        return spec


def test_template_to_fixed_evaluation_and_paper_evidence(tmp_path):
    root = tmp_path.resolve()
    assert workflow.apply(root, "layout-init")["ok"]
    git(root, "init", "-b", "main")
    (root / "src/candidate.py").write_text("OFFSET = 0\n")
    evaluator = CPU.replace("p, out, seed, split = sys.argv[1:]", """sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from candidate import OFFSET
p, out, seed, split = sys.argv[1:]""").replace("sum(data) / len(data)", "sum(data) / len(data) + OFFSET")
    (root / "eval/shared_eval.py").write_text(evaluator)
    git(root, "add", ".gitignore", "project-layout.json", "src", "eval")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "baseline")
    # Check path registration with a school directory that needs Markdown URL escaping.
    school = root / "University Thesis"
    school.mkdir()
    layout = read(root / "project-layout.json")
    layout["paths"]["paper"] = school.name
    write(root / "project-layout.json", layout)
    locations = workflow.apply(root, "layout-check")["artifacts"]

    p = LayoutProject(root, mode="auto", scope=dict(implement=True, worktree=True, commands=["eval/shared_eval.py"],
                                                   data=["data/splits/validation.json", "data/splits/test.json"]))
    p.locations = locations
    p.pool()
    p.research()
    p.plan()
    assert p.out["artifacts"]["contract"]["path"] == locations["contract"]
    source = root / p.call("workspace")["workspace"]["source_path"]
    (source / "src/candidate.py").write_text("OFFSET = 1\n")
    (source / "eval/shared_eval.py").write_text("raise RuntimeError('worktree evaluator must not run')\n")
    assert (root / "src/candidate.py").read_text() == "OFFSET = 0\n"
    write(root / "data/splits/validation.json", [2, 4])
    write(root / "data/splits/test.json", [3, 5])
    write(root / locations["baseline"], {"runs": [{"seed": 0, "n": 2, "score": 1}]})
    spec = p.spec(1)
    p.event("comparison", data=spec["data"], evaluator_sources=["eval/shared_eval.py"],
            argv=spec["jobs"][0]["argv"], metric="score", direction="higher", unit="points per query",
            reason="Freeze the project's shared evaluator")
    assert p.out["comparison"]["baseline"]["path"] == locations["baseline"]
    p.event("implementation")
    p.event("batch", **dict(spec, comparison=True))
    pilot = p.execute(1)
    p.event("trial", **TRIAL)
    assert read(root / pilot["metrics"]["path"])["score"] == 4
    layout["paths"]["eval"] = "different-eval"
    write(root / "project-layout.json", layout)
    p.event("batch", **p.spec(2))
    formal = p.execute(2)
    assert p.out["comparison"]["baseline"]["path"] == locations["baseline"]
    p.analyze()
    p.draft()
    assert p.out["status"] == "finished"
    assert p.out["artifacts"]["ledger"]["path"] == locations["ledger"]
    assert p.out["artifacts"]["draft"]["path"] == locations["draft"]
    with (root / locations["ledger"]).open(newline="") as file:
        evidence = next(csv.DictReader(file))["evidence_pointer"]
    assert evidence == formal["metrics"]["path"] + "#score"
    report = root / "outputs/experiment-pipeline/handoff.md"
    links = re.findall(r"\]\((\.\./\.\./[^)]+)\)", report.read_text())
    assert "../../" + evidence in links
    assert "../../" + formal["manifest"]["path"] in links
    assert "../../University%20Thesis/paper.md" in links
    assert all((report.parent / Path(unquote(link.partition("#")[0]))).exists() for link in links)
