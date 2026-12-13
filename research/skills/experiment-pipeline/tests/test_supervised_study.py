"""L1 only. Synthetic model messages, isolated test directory, real local CPU and evidence gates."""
import sys
import shutil
import pytest
import csv
import subprocess
from pathlib import Path

from scenario import Project, SCOPE, PROTOCOL, TRIAL, ideas, idea_run, workflow, load, read, write
import workflow_supervisor as driver


@pytest.mark.parametrize("target", ["draft", "review_ready"])
def test_delegated_study_resumes_between_steps(tmp_path, monkeypatch, target):
    from test_paper_delivery import TEXT, VERDICT
    from test_scientific_controls import RULE
    import workflow_paper
    strict = target == "review_ready"
    monkeypatch.setattr(workflow_paper, "compile_tex", lambda folder: b"%PDF-test")
    protocol = dict(PROTOCOL)
    if strict:
        protocol["statistics"] = dict(RULE, upper=5, minimum=1)

    root = tmp_path/"study"
    root.mkdir()
    source = Project(tmp_path/"fixture", mode="auto")
    source.full()
    source.analyze()
    source.draft()
    for name in SCOPE["data"]:
        shutil.copyfile(source.root/name, root/name)
    quote = "Evidence from a synthetic study. 10.1234/example"
    (root/"study.txt").write_text(quote)
    (root/"venue.txt").write_text("Synthetic venue rules")
    if strict:
        for i, data in enumerate(SCOPE["data"]):
            write(root/data, [dict(unit_id=f"{i}-{j}", value=3+i) for j in range(100)])
    materials = ["study.txt", "venue.txt"]
    if strict:
        (root/"ideas").mkdir()
        shutil.copyfile(source.root/"ideas/network.json", root/"ideas/network.json")
        ideas.pool(root/"ideas", "search", ideas.QUERIES)
        (root/"study.txt").write_text(quote + " " + ideas.QUOTE)
        materials.extend(["ideas/network.json", "ideas/search/manifest.json", "ideas/search/papers.jsonl"])
    scope = dict(SCOPE, materials=materials)
    s = workflow.apply(root, "start", dict(goal=ideas.IDEA["question"], scope=scope, billing="fixed",
                                          publication="Synthetic venue",
                                          limits={"wall_seconds":300}, target=target, prepare_only=True))
    reviews = []

    def model(work, message, read_only=False, timeout=1800):
        stage = load(root)["stage"]

        def copy(src, dest):
            (work/dest).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source.root/src, work/dest)
            return dest

        if stage == "survey":
            folder = work/"ideas"
            step = workflow.status(load(root))["next"]
            if step == "baseline":
                return dict(event="baseline", baseline=protocol["baseline"], source="fixture",
                            task="rank", metric="score", failure="noise", reproduction="local CPU"), []
            if step == "pool":
                idea_run.apply(folder, "pool", dict(candidates=[ideas.IDEA]))
                assessment = dict(gap="variance", counterexample="bias", probe="paired", cost="10s", stop="no gain")
                return dict(event="pool", order=["I1"], reason="one direction", assessment={"I1": assessment}), [
                    p.relative_to(work).as_posix() for p in folder.rglob("*") if p.is_file()
                    and not (root / p.relative_to(work)).exists()] + ["ideas/idea-state.json"]
            assert step == "synthesis"
            idea_run.apply(folder, "init", dict(goal=s["goal"], resources="CPU"))
            pos = dict(ideas.position_input(folder), baseline=protocol["baseline"])
            if strict:
                from workflow_state import sha
                bundle = read(folder/"source_bundle.json")
                write(folder/"source_bundle.json", dict(bundle, source_sha256=sha(work/"study.txt")))
            idea_run.apply(folder, "position", pos)
            (work/"literature").mkdir(exist_ok=True)
            (work/"literature/review.md").write_text("R1 fixed rank")
            return dict(event="synthesis", idea_dir="ideas", report="literature/review.md", survey_refs=["R1"]), [
                p.relative_to(work).as_posix() for p in folder.rglob("*") if p.is_file()
                and p.relative_to(work).as_posix() not in materials] + ["literature/review.md"]
        if stage == "investigate":
            if read_only:
                reviews.append(message)
                return ideas.review(number=len(reviews)), []
            if strict and not reviews:
                return dict(event="investigation", decision=ideas.keep()), []
            if not (work/"ideas/search").exists():
                ideas.pool(work/"ideas", "search", ideas.QUERIES)
                return dict(event="investigation", decision=ideas.keep()), [
                    "ideas/search/manifest.json", "ideas/search/papers.jsonl"]
            assert (work/"ideas/search/papers.jsonl").is_file()
            return dict(event="eligible"), [copy("report.md", "ideas/idea-report.md")]
        if stage == "plan":
            plan = read(source.root/"experiment_cards.json")
            plan["cards"] = plan["cards"][:2]
            for c in plan["cards"]:
                c.update(requirement="required", baselines=[protocol["baseline"]])
            name = "experiments/experiment-cards.json"
            write(work/name, plan)
            return dict(event="plan", protocol=protocol, matrix=[source.spec(1), source.spec(2)]), [
                name, copy("PAPER_CONTRACT.md","paper/paper-contract.md"),
                copy("inventory.json", "experiments/inventory.json")]
        if stage == "implement":
            name = copy("src/eval.py", "src/eval.py")
            if strict:
                path = work/name
                path.write_text(path.read_text().replace("sum(data)", "sum(row['value'] for row in data)")
                    .replace("n=len(data)", "n=len(data), observations=[dict(unit_id=r['unit_id'],"
                             "candidate=r['value'], baseline=1) for r in data]"))
            return dict(event="implementation"), [name]
        if stage == "verify":
            return dict(TRIAL, event="trial"), []
        if stage == "audit":
            from scenario import CHECKS
            name = "results/claim-ledger.csv"
            path = work/copy("claim-ledger.csv", name)
            old = load(source.root)["batches"][-1]["jobs"][0]["metrics"]["path"]
            live = load(root)["batches"][-1]["jobs"][0]["metrics"]["path"]
            path.write_text(path.read_text().replace(old,live))
            return dict(event="analysis", checks={"C1":CHECKS}, summary="fixture"), [
                name, copy("audit.md","results/audit.md")]
        if stage == "review":
            assert read_only and (work/"paper/main.pdf").is_file()
            return VERDICT, []
        assert stage == "write"
        old = load(source.root)["batches"][-1]["jobs"][0]["metrics"]["path"]
        live = load(root)["batches"][-1]["jobs"][0]["metrics"]["path"]
        path = work/copy("ms.csv", "paper/manuscript-ledger.csv")
        path.write_text(path.read_text().replace(old,live))
        if strict:
            with path.open() as file:
                row, = csv.DictReader(file)
            from scenario import table
            row.update(file="main.tex", evidence_quote=(work/live).read_text())
            table(path, list(row), [row])
            (work/"paper/main.tex").write_text("% Test\n\nR increases score\n\n"+TEXT)
            (work/"paper/references.bib").write_text("@article{test, doi={10.1234/example}}")
            return dict(event="draft", draft="paper/main.tex", venue_source="venue.txt", integrity_checked=True,
                        citations=dict(test=dict(doi="10.1234/example", source="study.txt", quote=quote)),
                        statistics_checked=True, citations_checked=True), ["paper/main.tex", "paper/references.bib",
                        "paper/manuscript-ledger.csv", copy("links.csv", "paper/claim-links.csv")]
        return dict(event="draft", integrity_checked=True, statistics_checked=True, citations_checked=True), [
            "paper/manuscript-ledger.csv", copy("paper.md","paper/paper.md"),copy("links.csv","paper/claim-links.csv")]

    # Only the fixture's evaluator runs here. The fake bwrap never goes into installed code.
    helper = tmp_path/"bwrap"
    helper.write_text("""#!/usr/bin/env python3
import os,sys
args=sys.argv
cmd=args[args.index('--')+1:]
i=args.index('--bind')
cmd=[x.replace(args[i+2],args[i+1]) for x in cmd]
os.execv(cmd[0], cmd)
""")
    monkeypatch.setattr(driver, "invoke", model)
    monkeypatch.setattr(driver, "doctor", lambda *a: dict(ok=True, missing=[]))
    real = subprocess.run

    def launch(args, **kwargs):
        if "_run" in args:
            script = Path(workflow.__file__).parent
            adapter = (f"import sys;sys.path.insert(0,{str(script)!r});import workflow,workflow_sandbox;"
                       f"workflow_sandbox.base_command=lambda:[sys.executable,{str(helper)!r}];"
                       "sys.exit(workflow.main())")
            args = [sys.executable, "-c", adapter, *args[2:]]
        return real(args, **kwargs)

    monkeypatch.setattr(subprocess, "run", launch)
    for _ in range(24):
        if s["status"] != "active":
            break
        s = workflow.apply(root, "supervise", dict(once=True))
        assert not s["driver"].get("error"), s["driver"]
    assert s["target_met"] and s["delivery_type"] == target and len(reviews) == 3
    assert s["discovery"]["order"] == ["I1"]
    assert s["development"]["scores"]["0"] == {"n": 100 if strict else 2, "baseline": 1}
    assert len(list(root.glob("runs/E*/*/run_manifest.json"))) == 2
