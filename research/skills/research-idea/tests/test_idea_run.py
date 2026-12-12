"""Replay the host's judgments with synthetic search and reading artifacts. No network."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import check_idea_report as checker
from idea_evidence import citation_graph, file_hash, read
from idea_run import apply, write

QUERIES = ["ranking reversal", "ordering instability", "paired subsampling", "stable ranking", "small test sets"]
QUOTE = "We report aggregate variance for paired resampling."
IDEA = {"source": "author", "question": "测试集规模是否改变排名稳定性？",
        "hypothesis": "翻转概率随规模按 1/√n 衰减", "mechanism": "抽样噪声",
        "draft": "若抽样噪声占主导，翻转概率随规模按 1/√n 衰减。"}
TASK = {"task": "检验反例并重排投入", "resources": True}


def pool(root, folder, queries):
    ids = [f"q{i:02d}" for i in range(1, len(queries) + 1)]
    path = root / folder / "papers.jsonl"
    write(root, folder + "/manifest.json", {})
    path.write_text(json.dumps({"record_id": "paper-a", "query_matches": ids}) + "\n", encoding="utf-8")
    write(root, folder + "/manifest.json", {
        "status": "success", "artifacts": {"candidates_deduped": {"path": path.name, "sha256": file_hash(path)}},
        "attempts": [{"query_id": q, "status": "success"} for q in ids],
        "query_plan": {"items": [{"query_id": q, "query": text} for q, text in zip(ids, queries)]}})


def position_input(root):
    (root / "research-map.md").write_text("R1 → O1. 只报告了整体方差。", encoding="utf-8")
    write(root, "source_bundle.json", {"source_sha256": "a" * 64, "pages": [{"pdf_page": 2, "text": QUOTE}]})
    write(root, "network.json", {"meta": {"seed": "W1", "source": "openalex", "checked_at": "2026-01-05",
        "command": "citation-network", "coverage": {k: {"returned": 1, "status": "success"}
                                                  for k in ("references", "cited_by")}},
        "data": {"references": [{"openalex_id": "W2"}], "cited_by": [{"openalex_id": "W3"}]}})
    fact = {"record_id": "paper-a", "depth": "fulltext", "page": 2,
            "bundle": "source_bundle.json", "quote": QUOTE}
    return {"networks": ["network.json"], "facts": {"R1": fact}, "closest": "R1",
            "baseline": "配对重采样", "simple": "固定排名", "alternative": "标注偏差",
            "test": "按规模分层检验排名翻转率", "gaps": []}


def keep(cid="I1"):
    match = {"ref": "R1", "decisive": True, "overlap": "partial", "problem": "排名可信度",
             "mechanism": "同样采用配对重采样", "domain": "测试集", "insight": "只报告整体方差",
             "delta": "分规模验证翻转率"}
    return {"candidate_id": cid, "action": "keep", "reason": "判定规模边界",
            "novelty_status": "部分研究但关键缺口存在", "searches": ["search"],
            "claims": [{"text": IDEA["hypothesis"], "queries": QUERIES.copy(), "matches": [match],
                        "delta": "按规模检验排名变化"}]}


def review(cid="I1", number=1, channel="peer"):
    findings = [
        ("规模效应仍待分层验证", "标注噪声足以解释", "加入固定标注的对照"),
        ("随机分组也可能产生翻转", "簇大小可能是混杂因素", "保持簇大小并打乱分组"),
        ("重复训练的成本过高", "小样本波动可能改变排序", "优先在预算内重采样冻结预测"),
    ]
    finding, counter, resolution = findings[number - 1]
    return {"candidate_id": cid, "round": number, "channel": channel, "refs": ["R1"],
            "finding": finding, "counterargument": counter, "resolution": resolution}


def report_text():
    return (SKILL / "assets/example-report-investigated.md").read_text(encoding="utf-8")


class RunTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.do("init", goal="检验排名稳定性", resources="限 CPU，最多八小时")
        self.pos = position_input(self.root)
        self.do("position", **self.pos)
        self.do("pool", candidates=[IDEA])
        pool(self.root, "search", QUERIES)

    def do(self, command="status", **data):
        return apply(self.root, command, data)

    def ready(self):
        self.do("decide", **keep())
        for i in range(1, 4):
            result = self.do("review", **review(number=i))
        self.assertTrue(result["claim_eligible"])

    def test_repeated_peer_report_cannot_fill_another_round(self):
        self.do("decide", **keep())
        self.do("review", **review())
        duplicate = dict(review(), round=2, finding="  " + review()["finding"] + "。")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.do("review", **duplicate)
        self.assertFalse(self.do()["claim_eligible"])

    def test_graph_direction_shared_seed_and_duplicate_edges(self):
        other = read(self.root, "network.json")
        other["meta"]["seed"] = "W2"
        other["data"]["cited_by"] = [{"openalex_id": "W1"}]
        other["data"]["references"] = [{"openalex_id": "W4"}]
        write(self.root, "other.json", other)
        graph = citation_graph(self.root, ["network.json", "other.json"])
        edges = {(e["citing"], e["cited"]): e["via"] for e in graph["edges"]}
        self.assertEqual(set(edges), {("W1", "W2"), ("W3", "W1"), ("W2", "W4")})
        self.assertEqual(len(edges["W1", "W2"]), 2)

    def test_unusable_network_is_a_gap(self):
        network = read(self.root, "network.json")
        for d, stats in network["meta"]["coverage"].items():
            stats.update(status="failed", returned=0)
            network["data"][d] = []
        write(self.root, "network.json", network)
        with self.assertRaisesRegex(ValueError, "no usable"):
            self.do("position", **self.pos)
        self.pos["gaps"] = ["双向追踪失败"]
        self.assertEqual(self.do("position", **self.pos)["next"], "position")

    def test_quotes_versions_and_traversal(self):
        self.ready()
        fact = self.pos["facts"]["R1"]
        for change in ({"depth": "abstract"}, {"quote": "no such result"}, {"page": 1},
                       {"bundle": "../outside"}, {"page": True}):
            with self.assertRaises(ValueError):
                self.do("position", **dict(self.pos, facts={"R1": dict(fact, **change)}))
        bundle = read(self.root, "source_bundle.json")
        bundle["source_sha256"] = "b" * 64
        write(self.root, "source_bundle.json", bundle)
        self.assertEqual(self.do()["next"], "position")
        self.assertEqual(self.do("position", **self.pos)["next"], "decide")
        self.assertEqual(self.do("decide", **keep())["next"], "review")

    def test_structural_locator_and_abstract_neighbor(self):
        write(self.root, "source_bundle.json", {"source_sha256": "a" * 64,
              "unlocated_blocks": [{"id": "U3", "text": QUOTE}]})
        fact = self.pos["facts"]["R1"]
        del fact["page"]
        fact["block"] = "U3"
        self.pos["facts"]["R2"] = dict(fact, depth="abstract")
        self.do("position", **self.pos)
        data = keep()
        data["claims"][0]["matches"][0]["ref"] = "R2"
        with self.assertRaisesRegex(ValueError, "full text"):
            self.do("decide", **data)

    def test_claims_require_real_queries_and_nearest_work(self):
        for change in ({"text": "unwritten"}, {"queries": QUERIES[:4]}, {"queries": ["unexecuted"]},
                       {"matches": []}, {"matches": [{"ref": "R9"}]}):
            data = keep()
            data["claims"][0].update(change)
            with self.assertRaises(ValueError):
                self.do("decide", **data)
        data = keep()
        data["action"] = "retire"
        with self.assertRaisesRegex(ValueError, "verified coverage"):
            self.do("decide", **data)
        self.ready()
        (self.root / "search/papers.jsonl").write_text("", encoding="utf-8")
        self.assertEqual(self.do()["next"], "decide")

    def test_supplement_once_and_reuse(self):
        request = dict(candidate_id="I1", action="investigate", reason="分层结果待核",
                       searches=["search"], followup=["subgroup flips"])
        self.assertEqual(self.do("decide", **request)["next"], "supplement")
        pool(self.root, "extra", request["followup"])
        self.assertEqual(self.do("supplement", candidate_id="I1", search="extra")["next"], "decide")
        with self.assertRaises(ValueError):
            self.do("supplement", candidate_id="I1", search="extra")
        data = keep()
        data["claims"][0]["queries"].append("subgroup flips")
        self.assertEqual(self.do("decide", **data)["next"], "review")

    def test_failed_followup_cannot_be_counted_as_evidence(self):
        self.do("decide", candidate_id="I1", action="investigate", reason="缺方法",
                searches=["search"], followup=["broken"])
        write(self.root, "failed/manifest.json", {"status": "failed",
              "query_plan": {"items": [{"query": "broken"}]}})
        result = self.do("supplement", candidate_id="I1", search="failed")
        self.assertEqual(result["next"], "resolve_gap")
        with self.assertRaisesRegex(ValueError, "targeted"):
            self.do("decide", **keep())
        self.assertEqual(self.do()["outcome"], "insufficient")

    def test_resource_rejection_becomes_stale_on_changed_constraints(self):
        self.do("decide", candidate_id="I1", action="retire", reason="资源冲突", resource="限 CPU")
        result = self.do("update", resources="原来限 CPU，现在可以使用 GPU")
        self.assertEqual(result["next"], "decide")

    def test_shared_queries_and_failed_provider(self):
        data = keep()
        data["claims"].append(dict(data["claims"][0], text="若抽样噪声占主导"))
        self.assertEqual(self.do("decide", **data)["next"], "review")
        manifest = read(self.root, "search/manifest.json")
        manifest["attempts"][0]["status"] = "error"
        write(self.root, "search/manifest.json", manifest)
        with self.assertRaisesRegex(ValueError, "query not executed"):
            self.do("decide", **data)

    def test_retire_switch_preserves_constraints_and_pool_boundary(self):
        data = keep()
        data.update(action="retire", novelty_status="已充分研究")
        data["claims"][0]["matches"][0]["overlap"] = "high"
        self.do("decide", **data)
        self.do("update", tasks=[TASK])
        self.assertEqual(self.do("review", **review())["next"], "pool")
        second = dict(IDEA, mechanism="标注误差", draft="标注误差可能影响排名")
        result = self.do("pool", candidates=[dict(second, source="generated"), dict(IDEA, mechanism="样本偏差")],
                         reason="比较采样和标注机制")
        self.assertEqual(result["current"], "I3")
        for cid in ("I3", "I2"):
            self.do("decide", candidate_id=cid, action="retire", resource="限 CPU", reason="需要 GPU")
            result = self.do("review", **review(cid))
        self.assertEqual(result["outcome"], "no_qualified")
        with self.assertRaises(ValueError):
            self.do("pool", candidates=[IDEA])
        self.assertEqual(read(self.root, "idea-state.json")["resources"], "限 CPU，最多八小时")

    def test_park_not_confused_with_elimination(self):
        self.do("decide", candidate_id="I1", action="park", reason="标注数据暂缺", restart="获得标注时")
        self.assertEqual(self.do()["outcome"], "insufficient")
        self.assertEqual(self.do()["next"], "pool")
        self.do("pool", candidates=[dict(IDEA, mechanism="标签偏差")], reason="可用匿名重标记录")
        result = self.do("decide", candidate_id="I2", action="park", reason="缺少授权", restart="授权后")
        self.assertEqual(result["next"], "resolve_gap")
        self.assertEqual(result["outcome"], "insufficient")

    def test_self_review_of_rejected_alternative_limits_selection(self):
        self.do("update", tasks=[TASK])
        self.do("decide", candidate_id="I1", action="retire", reason="超预算", resource="限 CPU")
        self.do("review", **review(channel="self-review"))
        self.do("pool", candidates=[dict(IDEA, mechanism="标签偏差")], reason="对已有预测做分层")
        self.do("decide", **keep("I2"))
        result = self.do("review", **review("I2"))
        self.assertEqual(result["outcome"], "recommended")
        self.assertFalse(result["claim_eligible"])

    def test_resume_title_resources_tasks_and_missing_snapshot(self):
        self.ready()
        self.assertTrue(self.do("title", candidate_id="I1", title="新标题")["claim_eligible"])
        result = self.do("update", resources="限 CPU，最多一小时")
        self.assertEqual(result["candidates"]["I1"]["missing"], [3])
        self.do("review", **review(number=3))
        state = read(self.root, "idea-state.json")
        state["tasks"][1]["task"] = "更换竞争解释"
        result = self.do("update", tasks=state["tasks"])
        self.assertEqual(result["candidates"]["I1"]["missing"], [2])
        old = state["pool"][0]["latest"]["1"]["path"]
        write(self.root, old, {"finding": "旧审查，无输入快照"})
        self.assertEqual(self.do()["candidates"]["I1"]["missing"], [1, 2])

    def test_last_revision_rechecks_and_rejected_versions_are_preserved(self):
        self.ready()
        for n in range(3):
            proposed = dict(IDEA, mechanism=f"机制{n}", draft=f"调整{n}。" + IDEA["draft"])
            result = self.do("revise", candidate_id="I1", proposal=proposed, reason="重构")
            self.assertEqual(result, self.do())
            self.assertEqual(result["next"], "compare")
            result = self.do("compare", candidate_id="I1", choice="after" if n == 2 else "before",
                             searches=["search"], before_review="有效", after_review="新预测",
                             reason="比较辨别能力", improvement="testability")
        self.assertEqual((result["next"], result["revisions_left"]), ("decide", 0))
        self.assertFalse(result["claim_eligible"])
        self.ready()
        with self.assertRaises(ValueError):
            self.do("revise", candidate_id="I1", proposal=IDEA, reason="再修")
        item = read(self.root, "idea-state.json")["pool"][0]
        self.assertEqual(len(item["revisions"]), 7)

    def test_new_evidence_blocks_even_when_keeping_original(self):
        self.ready()
        self.do("revise", candidate_id="I1", proposal=dict(IDEA, draft=IDEA["draft"] + "新实验"), reason="验证")
        pool(self.root, "later", ["new finding"])
        result = self.do("compare", candidate_id="I1", choice="before", reason="反证",
                         before_review="需重新判断", after_review="未改善", searches=["later"])
        self.assertEqual(result["next"], "decide")
        self.assertFalse(result["claim_eligible"])

    def test_report_cli_and_self_review(self):
        self.ready()
        report = report_text()
        self.assertEqual(checker.check(report, self.root)[0], [])
        custom = (report.replace("gb-t-7714-2025-numeric", "custom\ncitation_style_source: lab")
                  .replace("R1: 1", "R1: lab-key").replace("ref-1", "lab-key"))
        self.assertEqual(checker.check(custom, self.root)[0], [])
        self.assertTrue(checker.check(custom.replace("](#lab-key)", "](#wrong)"), self.root)[0])
        self.assertTrue(checker.check(report.replace("部分研究但关键缺口存在", "未研究"), self.root)[0])
        self.assertTrue(checker.check(report.replace(IDEA["hypothesis"], "假设完全逆转", 1), self.root)[0])
        self.assertTrue(checker.check(report.replace("**失败样本**", "空"), self.root)[0])
        self.assertTrue(checker.check(report.replace("I1", "I3"), self.root)[0])
        path = self.root / "paper.md"
        path.write_text(report, encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", str(SKILL / "scripts/check_idea_report.py"),
                                 str(path), "--run-dir", str(self.root), "--json"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.do("review", **review(channel="self-review"))
        self.assertTrue(checker.check(report, self.root)[0])
        self.assertFalse(self.do()["claim_eligible"])


if __name__ == "__main__":
    unittest.main()
