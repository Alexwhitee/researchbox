import pytest
from scenario import Project, CPU, write
import workflow_statistics as stats

RULE = dict(method="paired_bounded_mean", lower=0, upper=1, minimum=.1, alpha=.05,
            comparisons=2, independence="independent subjects")


def test_unsupported_statements_and_dataset_count(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    with pytest.raises(ValueError, match="dataset count"):
        p.analyze(n_datasets=99)
    p.analyze()
    for text in ("R decreases score", "R eliminates errors across all datasets", "R 显著提升得分",
                 "R causes gains", "R 在所有数据集上改善"):
        with pytest.raises(ValueError):
            p.draft(text)


def test_fake_sample_count(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare(CPU.replace("sum(data)", "sum(x['value'] for x in data)").replace("n=len(data)", "n=20000"))
    write(tmp_path / "val.json", [dict(unit_id=x, value=x) for x in (2, 4)])
    p.event("batch", **p.spec(1))
    job = p.execute(1)
    assert job["status"] == "failed" and "sample count" in job["reason"]


def test_recompute_independent_unit_mean_and_uncertainty(tmp_path):
    for diff, outcome in ((.8, "supported"), (.000001, "insufficient"), (-.8, "negative")):
        x, y = max(diff, 0), max(-diff, 0)
        obj = dict(n=500, score=x, baseline=y,
                   observations=[dict(unit_id=i, candidate=x, baseline=y) for i in range(500)])
        for path in ("a", "b"):
            write(tmp_path/path, obj)
        result = stats.interval(tmp_path, ["a", "b"], dict(direction="higher", delta=diff), RULE, "score")
        assert result["n"] == 500 and result["outcome"] == outcome
        with pytest.raises(ValueError, match="mean"):
            stats.observations(dict(obj, score=10), "score", RULE)
        obj["observations"][0]["unit_id"] = 1
        with pytest.raises(ValueError, match="duplicate"):
            stats.observations(obj, "score", RULE)
