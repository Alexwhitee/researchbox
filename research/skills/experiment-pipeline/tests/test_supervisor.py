from pathlib import Path
import json

import pytest
from scenario import workflow, load
import workflow_supervisor as supervisor


def enroll(root, **extra):
    return workflow.apply(root, "start", dict(goal="study", billing="fixed", target="survey",
                                              prepare_only=True, **extra))


def test_codex_process_and_restart(tmp_path, monkeypatch):
    executable = tmp_path / "codex"
    executable.write_text("""#!/usr/bin/env python3
import json, sys
from pathlib import Path
if 'login' in sys.argv: sys.exit(0)
if '--help' in sys.argv:
    print('--output-schema --output-last-message --ephemeral --sandbox')
    sys.exit(0)
assert '--ephemeral' in sys.argv
sys.stdin.read()
Path('literature').mkdir(exist_ok=True)
Path('literature/survey.md').write_text('Stand-alone test report')
out = Path(sys.argv[sys.argv.index('--output-last-message')+1])
out.write_text(json.dumps(dict(payload=json.dumps({'event':'survey'}), files=['literature/survey.md'])))
""")
    executable.chmod(0o755)
    import os
    monkeypatch.setenv("PATH", str(tmp_path)+os.pathsep+os.environ["PATH"])
    enroll(tmp_path)
    result = workflow.apply(tmp_path, "supervise")
    assert result["target_met"] and result["driver"]["calls"] == 1
    assert workflow.apply(tmp_path, "supervise")["driver"]["calls"] == 1
    assert (tmp_path/"literature/survey.md").is_file()


def test_no_auto_resume_or_mutation(tmp_path, monkeypatch):
    enroll(tmp_path)
    workflow.apply(tmp_path, "pause")
    assert workflow.apply(tmp_path, "supervise")["status"] == "paused"
    workflow.apply(tmp_path, "resume")
    monkeypatch.setattr(supervisor, "doctor", lambda *a: dict(ok=True, missing=[]))
    monkeypatch.setattr(supervisor, "invoke", lambda *a, **k: (dict(event="change",kind="budget"), []))
    result = workflow.apply(tmp_path, "supervise", dict(once=True))
    assert result["driver"]["failures"] == 1 and result["stage"] == "survey"
    assert "unexpected model event" in result["driver"]["error"]


def test_invalid_write_and_stale_reply(tmp_path):
    root = tmp_path.resolve()
    rev = enroll(root)["revision"]
    work = tmp_path / "scratch"
    work.mkdir()
    with pytest.raises(ValueError, match="outside stage"):
        supervisor.commit_event(workflow,root,rev,work,dict(literature="literature", ideas="ideas"),
                                dict(event="survey"),["PIPELINE.md"])
    workflow.apply(root,"pause")
    with pytest.raises(ValueError, match="stale"):
        supervisor.commit_event(workflow,root,rev,work,{},dict(event="survey"),[])


def test_driver_lock(tmp_path):
    fcntl = pytest.importorskip("fcntl")
    enroll(tmp_path)
    with (tmp_path/".researchbox/supervisor.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with pytest.raises(ValueError, match="another supervisor"):
            workflow.apply(tmp_path, "supervise")
