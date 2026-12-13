import install


def test_fresh_install_excludes_local_config_and_keeps_existing(monkeypatch, tmp_path):
    source = tmp_path / "repo" / "presentation" / "skills" / "paper-to-pptx"
    source.mkdir(parents=True)
    (source / "SKILL.md").write_text("entry", encoding="utf-8")
    (source / "config.example.yaml").write_text("example", encoding="utf-8")
    (source / ".env").write_text("local setting", encoding="utf-8")
    target = tmp_path / "agent" / "skills"
    monkeypatch.setattr(install, "ROOT", tmp_path / "repo")
    monkeypatch.setattr("sys.argv", ["install.py", "--pack", "presentation", "--skills-dir", str(target)])

    assert install.main() == 0
    skill = target / source.name
    assert {path.name for path in skill.iterdir()} == {"SKILL.md", "config.example.yaml"}
    entry = skill / "SKILL.md"
    entry.write_text("existing user's version", encoding="utf-8")
    assert install.main() == 0
    assert entry.read_text(encoding="utf-8") == "existing user's version"


def test_old_paired_tools_warn_without_overwriting(monkeypatch, tmp_path, capsys):
    dest = tmp_path / "skills"
    old = dest / "result-audit/scripts"
    old.mkdir(parents=True)
    (old / "comparison_audit.py").write_text("# previous release")
    (old / "audit_scan.py").write_text("# legacy scan")
    monkeypatch.setattr("sys.argv", ["install.py", "--pack", "research", "--skills-dir", str(dest)])
    assert install.main() == 0
    warnings = capsys.readouterr().err
    assert "comparison_audit.py" in warnings and "audit_scan.py" in warnings
    assert (old / "comparison_audit.py").read_text() == "# previous release"
    import subprocess
    import sys
    probe = """
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from test_audit_regressions import paired_project
from scenario import load
root = Path("mixed").resolve()
try:
    paired_project(root)
except ValueError as exc:
    assert "incompatible result-audit" in str(exc), exc
else:
    raise AssertionError("approved a pair with retained older tools")
assert not load(root)["grant"] and not (root / "runs/E0002").exists()
"""
    subprocess.run([sys.executable, "-I", "-c", probe, str(dest / "experiment-pipeline/tests")],
                   cwd=tmp_path, check=True)


def test_shared_sync_catches_exploration_runtime_drift(tmp_path):
    import shutil
    import subprocess
    import sys
    root = install.ROOT / "research"
    for source in [root / "scripts/check_shared_sync.py", *root.glob("skills/*/**/shared/scripts/*.py"),
                   *root.glob("skills/experiment-run/scripts/shared/*.py"),
                   *root.glob("skills/*/references/explore-variant-spec.md")]:
        dest = tmp_path / source.relative_to(root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    cmd = [sys.executable, "scripts/check_shared_sync.py"]
    subprocess.run(cmd, cwd=tmp_path, check=True)
    copy = tmp_path / "skills/research-explore/scripts/shared/scripts/runtime_runner.py"

    def failure(message):
        check = subprocess.run(cmd, cwd=tmp_path, capture_output=True, text=True)
        assert check.returncode == 1 and message in check.stdout

    for path in (copy, tmp_path / "skills/experiment-run/scripts/shared/runtime_runner.py",
                 copy.with_name("model_adapter.py")):
        saved = path.read_bytes()
        path.write_text("# changed")
        failure("out of sync: " + path.relative_to(tmp_path / "skills").as_posix())
        path.unlink()
        failure("copy missing:")
        path.write_bytes(saved)
    new = tmp_path / "skills/another/scripts/shared/runtime_runner.py"
    new.parent.mkdir(parents=True)
    shutil.copyfile(copy, new)
    failure("unregistered shared copy")
    new.unlink()
    note = tmp_path / "skills/research-explore/references/explore-variant-spec.md"
    body = note.read_text()
    note.write_text("<!-- Another header -->\n" + body.split("-->", 1)[-1].lstrip("\n"))
    subprocess.run(cmd, cwd=tmp_path, check=True)
    note.write_text("new body")
    failure("out of sync: research-explore/references")


def test_strict_preflight_and_fresh_repeat(monkeypatch, tmp_path, capsys):
    target = tmp_path / "skills"
    argv = ["install.py", "--strict-compat", "--pack", "research", "--skills-dir", str(target)]
    monkeypatch.setattr("sys.argv", argv)
    assert install.main() == install.main() == 0
    assert not capsys.readouterr().err
    old = tmp_path / "retained"
    script = old / "result-audit/scripts/audit_scan.py"
    script.parent.mkdir(parents=True)
    script.write_text("# customized")
    monkeypatch.setattr("sys.argv", [*argv[:-1], str(old)])
    assert install.main() == 1
    err = capsys.readouterr().err
    assert "different" in err and "missing" in err and "paired comparison" in err
    assert list(old.iterdir()) == [old / "result-audit"]
    assert script.read_text() == "# customized"


def test_installed_modules_and_templates(monkeypatch, tmp_path, capsys):
    import json
    args = ["install.py", "--pack", "research", "--skills-dir", str(tmp_path)]
    monkeypatch.setattr("sys.argv", args)
    assert install.main() == 0
    capsys.readouterr()
    monkeypatch.setattr("sys.argv", args + ["--verify"])
    assert install.main() == 0
    assert len(json.loads(capsys.readouterr().out)["packages"]["research"]["skills"]) == 17
    monkeypatch.setattr("sys.argv", args + ["--strict-compat"])
    for name in ("scripts/workflow_workspace.py", "scripts/workflow_comparison.py",
                 "assets/project-layout/project-layout.json"):
        path = tmp_path / "experiment-pipeline" / name
        original = path.read_bytes()
        path.unlink()
        assert install.main() == 1
        path.write_bytes(original)
