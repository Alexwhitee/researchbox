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
