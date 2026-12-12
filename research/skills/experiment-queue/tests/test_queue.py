"""Tests for the experiment-queue scripts. No GPU, screen or SSH is needed: the host is faked.

Run:  python -I tests/test_queue.py     (from the skill directory)
What this does NOT cover: real `screen`, `nvidia-smi`, conda activation or SSH.
"""
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

import build_manifest as bm  # noqa: E402
import queue_manager as qm  # noqa: E402
import queue_status as qs  # noqa: E402


class FakeHost:
    """Replaces every call that touches the real machine."""

    def __init__(self, n_gpus=2, oom_first=(), die_silently=()):
        self.n_gpus = n_gpus
        self.screens = {}          # screen_name -> {"gpu": g, "job": id, "alive": bool}
        self.outputs = set()       # expected_output strings that "exist"
        self.oom_logs = set()      # job ids whose log shows OOM
        self.oom_first = set(oom_first)
        self.die_silently = set(die_silently)
        self.finished = []         # job ids to finish on the next tick
        self.max_running = 0
        self.launch_log = []

    def install(self, test):
        for name, fn in {
            "free_gpus": self.free_gpus, "screen_exists": self.screen_exists,
            "kill_screen": self.kill_screen, "launch_job": self.launch_job,
            "output_exists": self.output_exists, "detect_oom_in_log": self.detect_oom,
            "run": self.run, "resolve_conda_hook": lambda hook=None: "true",
        }.items():
            old = getattr(qm, name)
            setattr(qm, name, fn)
            test.addCleanup(setattr, qm, name, old)

    def free_gpus(self, allowed, threshold=500):
        # nvidia-smi right after a launch still shows the GPU idle (the job has not allocated
        # memory yet), so the scheduler's own bookkeeping is the only guard against sharing.
        return [g for g in allowed if g < self.n_gpus]

    def screen_exists(self, name):
        return name in self.screens

    def kill_screen(self, name):
        self.screens.pop(name, None)

    def launch_job(self, job, gpu, env, cwd, log_dir, hook):
        name = f"EQ_{job['id']}"
        self.screens[name] = {"gpu": gpu, "job": job["id"], "alive": True}
        self.launch_log.append((job["id"], gpu))
        self.max_running = max(self.max_running, len(self.screens))
        return name, 1000 + gpu

    def output_exists(self, pattern, cwd):
        return pattern in self.outputs

    def detect_oom(self, log_path):
        return Path(log_path).stem in self.oom_logs

    def run(self, cmd, check=False, capture=True):
        if cmd.startswith("kill -0"):
            pid = int(cmd.split()[2])
            alive = any(1000 + s["gpu"] == pid and s["alive"] for s in self.screens.values())
            return "", 0 if alive else 1
        return "", 0

    def tick(self, jobs_by_id):
        """Finish whatever was queued to finish; one tick = one poll interval of work."""
        for jid in list(self.finished):
            job = jobs_by_id[jid]
            self.outputs.add(job["expected_output"])
        self.finished.clear()


def make_manifest(**over):
    m = {
        "project": "t", "cwd": ".", "conda": "env1", "gpus": [0, 1], "max_parallel": 2,
        "oom_retry": {"delay": 0, "max_attempts": 2},
        "phases": [{"name": "p1", "depends_on": [], "jobs": [
            {"id": f"j{i}", "cmd": f"python run.py --i {i}", "expected_output": f"out/j{i}.json"} for i in range(4)]}],
    }
    m.update(over)
    return m


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state_file = os.path.join(self.tmp.name, "state.json")
        self.log_dir = self.tmp.name

    def start(self, manifest, host):
        host.install(self)
        state = qm.load_state(self.state_file, manifest)
        qm.assign_jobs_to_phases(manifest, state)
        return state

    def jobs(self, state):
        return {j["id"]: j for j in state["jobs"]}

    def test_waves_never_share_a_gpu_or_exceed_max_parallel(self):
        m, host = make_manifest(), FakeHost(n_gpus=2)
        state = self.start(m, host)
        for _ in range(12):
            qm.step(m, state, self.state_file, self.log_dir)
            running = [j for j in state["jobs"] if j["status"] == "running"]
            self.assertLessEqual(len(running), 2)
            self.assertEqual(len({j["gpu"] for j in running}), len(running), "two jobs on one GPU")
            for j in running:  # finish all running jobs each tick
                host.outputs.add(j["expected_output"])
            if qm.all_done(state):
                break
        self.assertTrue(qm.all_done(state))
        self.assertEqual({j["status"] for j in state["jobs"]}, {"completed"})
        self.assertEqual(host.max_running, 2)
        self.assertEqual(state["phases"][0]["status"], "completed")

    def test_freed_gpu_is_reused_while_the_other_job_keeps_its_gpu(self):
        m, host = make_manifest(), FakeHost(n_gpus=2)
        state = self.start(m, host)
        qm.step(m, state, self.state_file, self.log_dir)            # j0 -> GPU0, j1 -> GPU1
        by_id = self.jobs(state)
        self.assertEqual((by_id["j0"]["gpu"], by_id["j1"]["gpu"]), (0, 1))
        host.outputs.add(by_id["j1"]["expected_output"])             # only the job on GPU1 finishes
        qm.step(m, state, self.state_file, self.log_dir)
        by_id = self.jobs(state)
        self.assertEqual(by_id["j0"]["status"], "running")
        self.assertEqual(by_id["j2"]["status"], "running")
        self.assertEqual(by_id["j2"]["gpu"], 1, "new job must not land on the GPU j0 still occupies")

    def test_state_is_persisted_and_resume_keeps_progress(self):
        m, host = make_manifest(), FakeHost()
        state = self.start(m, host)
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertTrue(Path(self.state_file).exists())
        resumed = qm.load_state(self.state_file, m)
        qm.assign_jobs_to_phases(m, resumed)  # idempotent: no duplicate jobs
        self.assertEqual(len(resumed["jobs"]), 4)
        self.assertEqual(sum(j["status"] == "running" for j in resumed["jobs"]), 2)

    def test_oom_retries_then_parks_as_stuck(self):
        m = make_manifest(phases=[{"name": "p1", "depends_on": [], "jobs": [
            {"id": "big", "cmd": "python r.py", "expected_output": "out/big.json"}]}])
        host = FakeHost(n_gpus=1)
        host.oom_logs.add("big")
        state = self.start(m, host)
        seen = []
        for _ in range(10):
            qm.step(m, state, self.state_file, self.log_dir)
            seen.append(self.jobs(state)["big"]["status"])
            if qm.all_done(state):
                break
        job = self.jobs(state)["big"]
        self.assertEqual(job["status"], "stuck")
        self.assertEqual(job["attempts"], 2)  # max_attempts honoured
        self.assertIn("failed_oom", seen + [job["error"] and "failed_oom"])
        self.assertEqual(host.screens, {})

    def test_oom_then_success_on_retry(self):
        m = make_manifest(phases=[{"name": "p1", "depends_on": [], "jobs": [
            {"id": "a", "cmd": "python r.py", "expected_output": "out/a.json"}]}])
        host = FakeHost(n_gpus=1)
        host.oom_logs.add("a")
        state = self.start(m, host)
        qm.step(m, state, self.state_file, self.log_dir)   # launch, attempt 1
        qm.step(m, state, self.state_file, self.log_dir)   # OOM seen, requeued (delay 0) -> relaunched
        self.assertEqual(self.jobs(state)["a"]["attempts"], 2)
        host.oom_logs.clear()
        host.outputs.add("out/a.json")
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["a"]["status"], "completed")

    def test_stale_screen_without_output_is_parked_and_screen_killed(self):
        m = make_manifest(phases=[{"name": "p1", "depends_on": [], "jobs": [
            {"id": "a", "cmd": "python r.py", "expected_output": "out/a.json"}]}])
        host = FakeHost(n_gpus=1)
        state = self.start(m, host)
        qm.step(m, state, self.state_file, self.log_dir)
        host.screens["EQ_a"]["alive"] = False       # python died, screen lingers
        qm.step(m, state, self.state_file, self.log_dir)
        job = self.jobs(state)["a"]
        self.assertEqual(job["status"], "stuck")
        self.assertIn("stale screen", job["error"])
        self.assertNotIn("EQ_a", host.screens)

    def test_stale_screen_with_output_counts_as_completed(self):
        m = make_manifest(phases=[{"name": "p1", "depends_on": [], "jobs": [
            {"id": "a", "cmd": "python r.py", "expected_output": "out/a.json"}]}])
        host = FakeHost(n_gpus=1)
        state = self.start(m, host)
        qm.step(m, state, self.state_file, self.log_dir)
        host.screens["EQ_a"]["alive"] = False
        host.outputs.add("out/a.json")
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["a"]["status"], "completed")
        self.assertNotIn("EQ_a", host.screens)

    def test_dependent_phase_waits_for_every_job_in_the_first_phase(self):
        m = make_manifest(phases=[
            {"name": "teach", "depends_on": [], "jobs": [
                {"id": "t1", "cmd": "x", "expected_output": "o/t1"}, {"id": "t2", "cmd": "x", "expected_output": "o/t2"}]},
            {"name": "student", "depends_on": "teach", "jobs": [   # bare string: normalised to a list
                {"id": "s1", "cmd": "x", "expected_output": "o/s1"}]},
        ])
        host = FakeHost(n_gpus=2)
        state = self.start(m, host)
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["s1"]["status"], "pending")
        host.outputs.add("o/t1")                       # only one teacher done
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["s1"]["status"], "pending")
        host.outputs.add("o/t2")
        qm.step(m, state, self.state_file, self.log_dir)   # teachers terminal; phase marked completed
        qm.step(m, state, self.state_file, self.log_dir)   # student launches on the next poll
        self.assertEqual(self.jobs(state)["s1"]["status"], "running")

    def test_stuck_teacher_still_releases_students(self):
        """Documented behaviour: `stuck` is terminal, so dependents launch. The skill tells the agent to check."""
        m = make_manifest(phases=[
            {"name": "teach", "depends_on": [], "jobs": [{"id": "t1", "cmd": "x", "expected_output": "o/t1"}]},
            {"name": "student", "depends_on": ["teach"], "jobs": [{"id": "s1", "cmd": "x", "expected_output": "o/s1"}]},
        ])
        host = FakeHost(n_gpus=1)
        state = self.start(m, host)
        qm.step(m, state, self.state_file, self.log_dir)
        host.screens["EQ_t1"]["alive"] = False
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["t1"]["status"], "stuck")
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["s1"]["status"], "running")

    def strict_fixture(self):
        directory = Path(self.log_dir)
        m = make_manifest(cwd=str(directory), strict=True, deadline_epoch=int(time.time()) + 120,
                          stop_file=str(directory / "STOP"), phases=[
             {"name": "teach", "jobs": [{"id": "t1", "cmd": "x", "expected_output": "teacher.json"}]},
             {"name": "student", "depends_on": ["teach"], "jobs": [
                 {"id": "s1", "cmd": "x", "expected_output": "student.json"}]}])
        host = FakeHost(n_gpus=1)
        state = self.start(m, host)
        original = qm.launch_strict_job
        self.addCleanup(setattr, qm, "launch_strict_job", original)

        def fake_launch(job, *args):
            saved = self.jobs(qm.load_state(self.state_file, m))
            self.assertEqual(saved[job["id"]]["status"], "running")
            host.launch_job(job, *args)

        qm.launch_strict_job = fake_launch
        return m, host, state

    def test_strict_queue_resumes_running_job_and_checks_exit(self):
        m, host, state = self.strict_fixture()
        directory = Path(self.log_dir)
        qm.step(m, state, self.state_file, self.log_dir)
        state = qm.load_state(self.state_file, m)
        (directory / "teacher.json").write_text("{}")
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(host.launch_log, [("t1", 0)])
        host.screens.pop("EQ_t1")
        (directory / "t1.exit").write_text("9\n")
        for _ in range(2):
            qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(host.launch_log, [("t1", 0)])
        self.assertEqual(self.jobs(state)["s1"]["error"], "dependency failed")

    def test_strict_queue_refuses_old_output(self):
        m, host, state = self.strict_fixture()
        (Path(self.log_dir) / "teacher.json").write_text("{}")
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["t1"]["status"], "stuck")
        self.assertEqual(host.launch_log, [])

    def test_strict_pause_resumes_without_consuming_attempts(self):
        m, host, state = self.strict_fixture()
        marker = Path(self.log_dir) / "PAUSE"
        m["pause_file"] = str(marker)
        marker.touch()
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(host.launch_log, [])
        self.assertEqual(self.jobs(state)["t1"]["attempts"], 0)
        marker.unlink()
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(host.launch_log, [("t1", 0)])

    def test_strict_queue_deadline_releases_no_new_job(self):
        m, host, state = self.strict_fixture()
        m["deadline_epoch"] = int(time.time()) - 1
        qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["t1"]["error"], "stop/deadline")
        self.assertEqual(host.launch_log, [])

    def test_strict_queue_accepts_success_and_launches_next_phase(self):
        m, host, state = self.strict_fixture()
        directory = Path(self.log_dir)
        qm.step(m, state, self.state_file, self.log_dir)
        host.screens.pop("EQ_t1")
        (directory / "teacher.json").write_text("{}")
        (directory / "t1.exit").write_text("0\n")
        for _ in range(2):
            qm.step(m, state, self.state_file, self.log_dir)
        self.assertEqual(self.jobs(state)["t1"]["status"], "completed")
        self.assertEqual(host.launch_log, [("t1", 0), ("s1", 0)])

    def test_strict_launch_records_command_exit_even_if_output_was_created(self):
        job = {"id": "job", "screen_name": "EQ_job", "cmd": "printf metric > metrics.json; exit 7"}

        def run_without_screen(command):
            result = subprocess.run(shlex.split(command)[3:], capture_output=True, text=True)
            return result.stdout, result.returncode

        with patch.object(qm, "run", run_without_screen):
            qm.launch_strict_job(job, 0, "test", self.log_dir, self.log_dir, "conda() { :; }")
        self.assertTrue((Path(self.log_dir) / "metrics.json").is_file())
        self.assertEqual(qm.exit_receipt(job, self.log_dir).read_text().strip(), "7")


class ValidationTests(unittest.TestCase):
    def errs(self, **over):
        return qm.validate_manifest(make_manifest(**over))[0]

    def test_good_manifest_has_no_errors(self):
        self.assertEqual(self.errs(), [])

    def test_missing_expected_output(self):
        m = make_manifest()
        del m["phases"][0]["jobs"][0]["expected_output"]
        self.assertTrue(any("expected_output" in e for e in qm.validate_manifest(m)[0]))

    def test_duplicate_and_unsafe_ids(self):
        m = make_manifest()
        m["phases"][0]["jobs"][1]["id"] = "j0"
        m["phases"][0]["jobs"][2]["id"] = "bad id; rm -rf"
        errors = qm.validate_manifest(m)[0]
        self.assertTrue(any("duplicate job id" in e for e in errors))
        self.assertTrue(any("must match" in e for e in errors))

    def test_unresolved_placeholder_but_gpu_is_allowed(self):
        m = make_manifest()
        m["phases"][0]["jobs"][0]["cmd"] = "python r.py --dev ${GPU} --seed ${seed}"
        errors = qm.validate_manifest(m)[0]
        self.assertTrue(any("${seed}" in e for e in errors))
        self.assertFalse(any("${GPU}" in e for e in errors))

    def test_unknown_dependency_cycle_and_empty_phase(self):
        m = make_manifest(phases=[
            {"name": "a", "depends_on": ["b"], "jobs": [{"id": "a1", "cmd": "x", "expected_output": "o"}]},
            {"name": "b", "depends_on": ["a"], "jobs": [{"id": "b1", "cmd": "x", "expected_output": "o2"}]},
            {"name": "c", "depends_on": ["zzz"], "jobs": []},
        ])
        errors = qm.validate_manifest(m)[0]
        self.assertTrue(any("cycle" in e for e in errors))
        self.assertTrue(any("unknown phase" in e for e in errors))
        self.assertTrue(any("no jobs" in e for e in errors))

    def test_conda_env_name_is_restricted(self):
        self.assertTrue(any("conda env" in e for e in self.errs(conda="x; echo hi")))


class BuildManifestTests(unittest.TestCase):
    def test_grid_keeps_strict_policy(self):
        policy = dict(strict=True, deadline_epoch=2000000000, stop_file="STOP", pause_file="PAUSE")
        manifest = bm.build(dict(self.SPEC, **policy))
        self.assertEqual(policy, {key: manifest[key] for key in policy})
        self.assertEqual([], qm.validate_manifest(manifest)[0])

    SPEC = {
        "project": "grid", "cwd": "/w", "conda": "e", "gpus": [0, 1], "max_parallel": 2,
        "phases": [
            {"name": "teach", "grid": {"N": [1, 2]},
             "template": {"id": "t${N}", "cmd": "python t.py --n ${N}", "expected_output": "ck/t${N}.pt"}},
            {"name": "stud", "depends_on": ["teach"], "grid": {"N": [1, 2], "seed": [7, 8, 9]},
             "template": {"id": "s${seed}_N${N}", "cmd": "python s.py --n ${N} --seed ${seed} --dev ${GPU}",
                          "expected_output": "r/s${seed}_N${N}.json"}},
        ],
    }

    def test_grid_expansion_and_single_job_phase(self):
        m = bm.build(self.SPEC)
        self.assertEqual([len(p["jobs"]) for p in m["phases"]], [2, 6])
        self.assertEqual(m["phases"][1]["jobs"][0]["id"], "s7_N1")
        self.assertIn("${GPU}", m["phases"][1]["jobs"][0]["cmd"])
        self.assertEqual(qm.validate_manifest(m)[0], [])
        single = bm.build({"phases": [{"name": "one", "template": {"id": "x", "cmd": "c", "expected_output": "o"}}]})
        self.assertEqual(len(single["phases"][0]["jobs"]), 1)

    def test_cli_writes_valid_manifest_and_refuses_bad_one(self):
        with tempfile.TemporaryDirectory() as d:
            spec, out = Path(d) / "g.json", Path(d) / "m.json"
            spec.write_text(json.dumps(self.SPEC), encoding="utf-8")
            self.assertEqual(bm.main(["--config", str(spec), "--output", str(out)]), 0)
            self.assertEqual(len(json.loads(out.read_text(encoding="utf-8"))["phases"]), 2)
            bad = json.loads(json.dumps(self.SPEC))
            del bad["phases"][0]["template"]["expected_output"]
            spec.write_text(json.dumps(bad), encoding="utf-8")
            out.unlink()
            self.assertEqual(bm.main(["--config", str(spec), "--output", str(out)]), 1)
            self.assertFalse(out.exists())

    def test_shipped_example_spec_builds_and_validates(self):
        spec = SKILL / "assets" / "grid_spec.example.json"
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "m.json"
            self.assertEqual(bm.main(["--config", str(spec), "--output", str(out)]), 0)
            m = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual([len(p["jobs"]) for p in m["phases"]], [2, 6])


class CliTests(unittest.TestCase):
    def run_py(self, *args):
        return subprocess.run([sys.executable, "-I", *map(str, args)], capture_output=True, text=True, encoding="utf-8")

    def test_help_for_every_script(self):
        for name in ("queue_manager.py", "build_manifest.py", "queue_status.py"):
            r = self.run_py(SCRIPTS / name, "--help")
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_dry_run_prints_plan_and_launches_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            mp = Path(d) / "m.json"
            mp.write_text(json.dumps(bm.build(BuildManifestTests.SPEC)), encoding="utf-8")
            r = self.run_py(SCRIPTS / "queue_manager.py", "--manifest", mp, "--dry-run")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("phase stud: 6 jobs", r.stdout)
            self.assertIn("Nothing was launched", r.stdout)
            self.assertEqual(list(Path(d).iterdir()), [mp])

    def test_dry_run_rejects_bad_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            m = bm.build(BuildManifestTests.SPEC)
            del m["phases"][0]["jobs"][0]["expected_output"]
            mp = Path(d) / "m.json"
            mp.write_text(json.dumps(m), encoding="utf-8")
            r = self.run_py(SCRIPTS / "queue_manager.py", "--manifest", mp, "--dry-run")
            self.assertEqual(r.returncode, 1)
            self.assertIn("expected_output", r.stdout)


class StatusTests(unittest.TestCase):
    STATE = {
        "meta": {"project": "p", "started": "2026-01-01T00:00:00.000000Z"},
        "phases": [{"name": "a", "depends_on": [], "status": "running"}],
        "jobs": [
            {"id": "j1", "phase": "a", "status": "completed", "attempts": 2, "expected_output": "o/j1.json",
             "started": "2026-01-01T00:00:00.000000Z", "completed": "2026-01-01T01:30:00.000000Z"},
            {"id": "j2", "phase": "a", "status": "stuck", "attempts": 1, "error": "Screen exited without expected output"},
            {"id": "j3", "phase": "a", "status": "running", "gpu": 1, "attempts": 1, "started": "2026-01-01T01:00:00.000000Z"},
            {"id": "j4", "phase": "a", "status": "pending", "attempts": 0},
        ],
    }

    def test_counts_exit_codes_and_markdown(self):
        counts, phases = qs.summarize(self.STATE)
        self.assertEqual(counts["completed"], 1)
        self.assertEqual(phases["a"]["oom_retries"], 1)
        self.assertEqual(qs.exit_code(counts), 1)                     # a stuck job
        self.assertEqual(qs.exit_code(qs.summarize({"jobs": [{"status": "running"}]})[0]), 2)
        self.assertEqual(qs.exit_code(qs.summarize({"jobs": [{"status": "completed"}]})[0]), 0)
        md = qs.render_markdown(self.STATE)
        self.assertIn("1h 30m", md)
        self.assertIn("`j2` (stuck", md)
        self.assertIn("audit it before claiming", md)
        self.assertIn("j2 [stuck]", qs.render_text(self.STATE, True))

    def test_unreadable_file_exit_3(self):
        self.assertEqual(qs.main(["definitely-missing.json"]), 3)


if __name__ == "__main__":
    unittest.main()
