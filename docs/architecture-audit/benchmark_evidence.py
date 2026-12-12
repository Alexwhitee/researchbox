"""Run from either checkout, e.g. python benchmark_evidence.py . --label current > results.jsonl."""
import argparse
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time


def measure(repo, label, size, seeds):
    sys.path.insert(0, str(repo / "research/skills/experiment-pipeline/tests"))
    from scenario import Project, CPU, CHECKS, read, write, load
    from workflow_policy import verify_evidence
    from workflow_runs import formal_sources

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        project = Project(root, mode="auto", limits={"wall_seconds": 3600}, target="analysis")
        code = CPU.replace("Path(p).read_text()", "Path(p).open().readline() if split == 'test' else Path(p).read_text()")
        project.prepare(code)
        plan = read(root / "experiment_cards.json")
        plan["cards"][1]["seed_protocol"] = {"seeds": list(range(seeds))}
        write(root / "experiment_cards.json", plan)
        target = root / "test.json"
        with target.open("wb") as stream:
            stream.write(b"[3,5]\n")
            block = b" " * 1048576
            stream.write(block[6:])
            for _ in range(size - 1):
                stream.write(block)
        project.trial()
        batch = project.spec(2)
        batch["jobs"] = [dict(batch["jobs"][0], seed=i, timeout_seconds=30) for i in range(seeds)]
        project.event("batch", **batch)
        project.execute(2)
        paths = [job["metrics"]["path"] for job in project.out["batch"]["jobs"]]
        write(root / "mean.json", {"score": 4})
        CHECKS["mean_of"] = paths
        project.analyze(n_seeds=seeds, evidence_pointer="mean.json#score")
        state = load(root)
        assert state["writable"]
        opens = []

        def count(event, args):
            if event == "open" and str(args[0]) == str(target):
                opens.append(1)

        sys.addaudithook(count)
        for func in (formal_sources, verify_evidence):
            for trial in range(6):
                opens.clear()
                start, cpu = time.perf_counter(), time.process_time()
                func(root, state)
                elapsed, seconds = time.perf_counter() - start, time.process_time() - cpu
                rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                print(json.dumps(dict(label=label, mib=size, seeds=seeds, entry=func.__name__, trial=trial,
                                      opens=len(opens), read_bytes=len(opens) * target.stat().st_size,
                                      wall_s=round(elapsed, 5), cpu_s=round(seconds, 5),
                                      peak_mib=round(rss / (1048576 if sys.platform == "darwin" else 1024), 2))),
                      flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("--label", required=True)
    parser.add_argument("--cell", nargs=2, type=int)
    args = parser.parse_args()
    if args.cell:
        measure(args.repo.resolve(), args.label, *args.cell)
    else:
        for size in (16, 128, 512):
            for count in (1, 4, 16):
                subprocess.run([sys.executable, __file__, str(args.repo), "--label", args.label,
                                "--cell", str(size), str(count)], check=True)
