"""One synthetic topic through real pool, paper-card, report, contract and draft card CLIs."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "research" / "skills"
IDEA = SKILLS / "research-idea"
PLAN = SKILLS / "experiment-plan"
sys.path.insert(0, str(IDEA / "tests"))
from test_idea_run import IDEA as DRAFT, QUERIES, QUOTE, keep, position_input, report_text, review
sys.path.insert(0, str(SKILLS / "literature-search/scripts/pool"))
from search_runner import run_search, validate_bundle


class Handoff(unittest.TestCase):
    def test_topic_to_p0(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)

            def cli(script, *args, data=None):
                proc = subprocess.run([sys.executable, "-I", str(script), *map(str, args)],
                                      cwd=root, input=json.dumps(data), text=True, capture_output=True)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                return proc.stdout

            def action(name, data):
                return json.loads(cli(IDEA / "scripts/idea_run.py", root, name, data=data))

            action("init", {"goal": "检验排名稳定性", "resources": "仅 CPU，最多八小时"})
            pos = position_input(root)
            queries = root / "queries.json"
            queries.write_text(json.dumps(QUERIES), encoding="utf-8")
            run_search(topic="ranking", query_file=queries, output_dir=root / "search", scope_root=root,
                       provider_order=["openalex"], provider_functions={"openalex": lambda *a, **kw: [
                           {"id": "W1", "title": "配对抽样与排名方差", "publication_year": 2026}]})
            self.assertEqual(validate_bundle(root / "search"), [])
            paper = json.loads((root / "search/candidates_deduped.jsonl").read_text(encoding="utf-8"))
            pos["facts"]["R1"]["record_id"] = paper["record_id"]
            source = {"blocks": [{"id": "P2", "page": 2, "text": "Results. " + QUOTE}]}
            (root / "source.json").write_text(json.dumps(source), encoding="utf-8")
            cli(SKILLS / "paper-deep-reader/references/paper-card/scripts/prepare_paper.py",
                "source.json", "--output", "source_bundle.json")
            action("position", pos)
            action("pool", {"candidates": [DRAFT]})
            action("decide", keep())
            for i, finding in enumerate(["方差不足以估计翻转", "核对标签偏差", "限八小时先做分层"], 1):
                result = action("review", dict(review(number=i), finding=finding))
            self.assertTrue(result["claim_eligible"])
            report = report_text()
            (root / "report.md").write_text(report, encoding="utf-8")
            cli(IDEA / "scripts/check_idea_report.py", "report.md", "--run-dir", ".")
            alternative = re.search(r"\*\*最强替代解释\*\*：(.+)", report)[1]
            minimum = "独立用户保留集的误差改善区间下界达到 5 个百分点"
            contract = ("## Claims\n| id | statement | primary | minimum_convincing_evidence | anti_claim | where |\n"
                        "|---|---|---|---|---|---|\n"
                        f"| C2 | {DRAFT['hypothesis']} | true | {minimum} | {alternative} | §4 |\n")
            (root / "PAPER_CONTRACT.md").write_text(contract, encoding="utf-8")
            claims = json.loads(cli(ROOT / "contracts/ledger_map.py", "claims", "PAPER_CONTRACT.md"))
            self.assertEqual(claims[0]["anti_claim"], alternative)
            self.assertEqual(claims[0]["minimum_convincing_evidence"], minimum)
            plan = json.loads((PLAN / "assets/experiment-cards.template.json").read_text(encoding="utf-8"))
            plan["claims"] = claims
            card = plan["cards"][0]
            card.update(claim_id=claims[0]["id"], purpose="判别规模效应", hypothesis=DRAFT["hypothesis"],
                        changed_variables=["测试集规模"], controlled_variables=["固定用户构成", "固定模型对"],
                        datasets=["独立保留集"], baselines=["配对重采样", "固定概率模型"],
                        metrics=["翻转率预测绝对误差"], possible_confounders=[alternative],
                        expected_supporting_result=minimum, falsifying_result="风险平台",
                        expected_information_gain="扩充测试集是否值得", stop_condition="八个 CPU 小时",
                        completion_contract={"acceptance_condition": minimum, "rejection_condition": "区间上界低于阈值",
                                             "minimum_required_checks": ["独立用户", "标注一致性分层"]})
            self.assertEqual((card["claim_id"], card["status"], card["priority"]), ("C2", "draft", "P0"))
            (root / "cards.json").write_text(json.dumps(plan), encoding="utf-8")
            checked = json.loads(cli(PLAN / "scripts/validate_cards.py", "cards.json", "--strict", "--json"))
            self.assertEqual(checked["summary"]["runnable_now"], [])


if __name__ == "__main__":
    unittest.main()
