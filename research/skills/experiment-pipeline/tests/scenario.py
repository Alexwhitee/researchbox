"""Synthetic host, real idea checks and real CPU subprocesses. All writes stay under the supplied project."""
import csv
import json
from pathlib import Path
import sys

SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "experiment-pipeline/scripts"))
import workflow
from workflow_state import load as load, read, write
from workflow_policy import CONTRACTS
import claim_ledger
import idea_run

sys.path.insert(0, str(SKILLS / "research-idea/tests"))
import test_idea_run as ideas

SCOPE = dict(implement=True, commands=["src/eval.py"], data=["val.json", "test.json", "extra.json"])
PROTOCOL = dict(metric="score", baseline="fixed rank", direction="higher", min_delta=1, stop_delta=0,
                unit="points per query", rationale="one point practically meaningful in this fixture",
                uncertainty="paired interval", alternative="more compute", inconclusive="one new validation batch")
CPU = """import json, sys
from pathlib import Path
p, out, seed, split = sys.argv[1:]
data = json.loads(Path(p).read_text())
score = sum(data) / len(data)
Path(out).write_text(json.dumps(dict(score=score, baseline=1, n=len(data), split=split, seed=int(seed))))
"""
TRIAL = dict(real_input=True, recomputed=True, split_verified=True, no_leakage=True, fair=True,
             uncertainty="paired", failures="none", alternative="same compute", verdict="support", reason="delta +2")
CHECKS = dict(independence_basis="Disjoint synthetic cohorts fixed before selection",
              independence_limitations="No per-row IDs supplied for scalar fixtures", recomputed=True, fair=True, independent=True, uncertainty=True, alternatives=True, minimum_met=True,
              valuable=True)


def table(path, fields, items):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(items)


class Project:
    def __init__(self, root, **options):
        self.root = Path(root)
        self.root.mkdir(exist_ok=True)
        self.prompts = []
        self.call("init", **dict(dict(goal="Rank stability", limits={"wall_seconds": 300}, scope=SCOPE), **options))

    def call(self, cmd="status", batch=None, **data):
        self.out = workflow.apply(self.root, cmd, data, batch)
        return self.out

    def event(self, event, **data):
        return self.call("record", event=event, **data)

    def answer(self, choice, **data):
        pending = self.out["pending_decision"]
        if pending:
            self.prompts.append(pending["gate"])
            return self.call("decide", id=pending["id"], choice=choice, reason="explicit test selection", **data)

    def pool(self, two=False):
        folder = self.root / "ideas"
        idea_run.apply(folder, "init", dict(goal="检验排名稳定性", resources="限 CPU，最多八小时"))
        idea_run.apply(folder, "position", ideas.position_input(folder))
        candidates = [ideas.IDEA]
        if two:
            candidates.append(dict(ideas.IDEA, question="Another question"))
        idea_run.apply(folder, "pool", dict(candidates=candidates))
        ideas.pool(folder, "search", ideas.QUERIES)
        self.event("pool", idea_dir="ideas", order=["I1", "I2"] if two else ["I1"], reason="testable")

    def research(self, cid="I1", channel="peer"):
        folder = self.root / "ideas"
        idea_run.apply(folder, "decide", ideas.keep(cid))
        for i in (1, 2, 3):
            idea_run.apply(folder, "review", ideas.review(cid, number=i, channel=channel))
        (self.root / "report.md").write_text(ideas.report_text().replace("I1", cid), encoding="utf-8")
        return self.event("eligible", report="report.md")

    def plan(self, ready=True, statement="R increases score", extra_metrics=()):
        plan = read(SKILLS / "experiment-plan/assets/example/cards.json")
        claim = dict(id="C1", statement=statement, primary=True, minimum_convincing_evidence="paired runs",
                     anti_claim="more compute")
        (self.root / "PAPER_CONTRACT.md").write_text(
            "| id | statement | primary | minimum_convincing_evidence | anti_claim | where |\n"
            f"|---|---|---|---|---|---|\n| C1 | {statement} | true | paired runs | more compute | Results |\n")
        cards = []
        for i in range(1, 5):
            item = dict(plan["cards"][int(i != 1)], id=f"E{i:04d}", status="draft", approval={},
                        dependencies=[] if i == 1 else ["E0001"], metrics=["score"], seed_protocol={"seeds": [0]},
                        budget={"gpu_hours": 0}, datasets=["validation" if i == 1 else "independent"])
            if i != 1:
                item["metrics"].extend(extra_metrics)
            cards.append(item)
        write(self.root / "experiment_cards.json", dict(claims=[claim], cards=cards))
        write(self.root / "inventory.json", [dict(name="local validation", state="verified" if ready else "unknown",
                                                allowed=True, required=True, use="validation")])
        self.event("plan", contract="PAPER_CONTRACT.md", inventory="inventory.json", plan="experiment_cards.json",
                   protocol=PROTOCOL)

    def prepare(self, code=CPU, trial_grant=False, **plan_options):
        self.pool()
        self.answer("I1", accept_trial=trial_grant)
        self.research()
        self.plan(**plan_options)
        self.answer("trial")
        if self.out["stage"] == "implement":
            self.implement(code)

    def implement(self, code=CPU):
        self.call("check", action="implement")
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src/eval.py").write_text(code)
        for name, values in zip(SCOPE["data"], ([2, 4], [3, 5], [4, 6])):
            write(self.root / name, values)
        self.event("implementation")

    def spec(self, i):
        return dict(id=f"B{i}", kind="trial" if i == 1 else "full" if i == 2 else "supplement",
                    sources=["src/eval.py"], data=SCOPE["data"][min(i - 1, 2)],
                    split="validation" if i == 1 else "test", independent=i != 1,
                    jobs=[dict(card_id=f"E{i:04d}", seed=0, timeout_seconds=10,
                               argv=["python", "src/eval.py", "{data}", "{metrics}", "{seed}", "{split}"])])

    def execute(self, i):
        self.call("dispatch", batch=f"B{i}")
        return self.out["batch"]["jobs"][0]

    def trial(self, **overrides):
        self.event("batch", **self.spec(1))
        self.execute(1)
        self.event("trial", **dict(TRIAL, **overrides))

    def full(self):
        self.prepare()
        self.trial()
        self.event("batch", **self.spec(2))
        self.answer("approve")
        self.execute(2)

    def analyze(self, complete=True, supplement=False, **changes):
        (self.root / "audit.md").write_text("Synthetic paired recomputation, controls identical.")
        metrics = self.out["batch"]["jobs"][0]["metrics"]["path"]
        score = read(self.root / metrics)["score"]
        row = dict(claim_id="C1", claim="R increases score", n_seeds=1, n_datasets=1,
                   evidence_pointer=metrics+"#score", value=score, raw_output_read="Y",
                   eval_type="real_gt", verdict="yes", integrity_status="pass", confidence="medium",
                   supports=f"Paired fixture score {score:g} vs fixed baseline 1",
                   does_not_support="other settings", missing_evidence="" if complete else "other setting",
                   revision="", next_step="document scope" if complete else "check independent setting", reason="")
        row.update(changes)
        table(self.root / "claim-ledger.csv", claim_ledger.FIELDS, [row])
        options = {}
        if supplement:
            options["supplement"] = dict(self.spec(3), same_method=True, new_information=True,
                                         gap=dict(claim_id="C1", missing="other setting", changes_if="survives shift"))
        return self.event("analysis", audit="audit.md", ledger="claim-ledger.csv", summary="Tested paired difference.",
                          checks={"C1": dict(CHECKS, minimum_met=complete)}, **options)

    def draft(self, sentence="R increases score", verdict="supported", extra=""):
        (self.root / "paper.md").write_text("# Synthetic paper\n\n" + sentence + extra)
        pointer = self.out["writable"]["C1"]["pointer"]
        raw = claim_ledger.split_pointer(pointer)[0]
        row = dict(claim_id="C001", high_impact="Y", verdict=verdict, text=sentence, file="paper.md", line=3,
                   section="Results", kind="strength", cite_keys="", read_scope="own-results", source_file=raw,
                   source_version="1", evidence_pointer=pointer,
                   evidence_quote=(self.root / raw).read_text(), notes="limited to synthetic setting")
        table(self.root / "ms.csv", list(row), [row])
        table(self.root / "links.csv", ["ms_claim_id", "claim_ref"], [dict(ms_claim_id="C001", claim_ref="C1")])
        self.event("draft", draft="paper.md", ms_ledger="ms.csv", links="links.csv", integrity_checked=True,
                   statistics_checked=True, citations_checked=True)


if __name__ == "__main__":
    if Path(sys.argv[1]).exists() and any(Path(sys.argv[1]).iterdir()):
        raise SystemExit("Use a new empty directory for this synthetic project.")
    project = Project(sys.argv[1], mode="auto")
    project.full()
    project.analyze()
    project.draft()
    assert not project.prompts and project.out["status"] == "finished"
    print(json.dumps({"contracts": str(CONTRACTS), "stage": project.out["stage"]}))
