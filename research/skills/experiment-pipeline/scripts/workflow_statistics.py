"""Recompute bounded paired means. Repeated seeds do not add independent units."""
import math
from statistics import fmean

from workflow_data import unit_ids
from workflow_state import digest, local, read, require, verify


def validate(rule):
    require(isinstance(rule, dict) and rule.get("method") == "paired_bounded_mean",
            "register paired_bounded_mean or use the assisted analysis workflow")
    for k in ("minimum", "lower", "upper", "alpha"):
        require(type(rule.get(k)) in (int, float) and math.isfinite(rule[k]), "invalid statistical bound")
    require(rule["upper"] > rule["lower"] and 0 < rule["alpha"] <= 0.1 and rule["minimum"] > 0
            and type(rule.get("comparisons")) is int and rule["comparisons"] >= 1, "invalid comparison protocol")
    require(isinstance(rule.get("independence"), str) and rule["independence"].strip(),
            "explain independent units and controls")


def observations(obj, key, rule):
    rows = obj.get("observations")
    require(isinstance(rows, list) and rows and len(rows) == obj["n"], "missing per-unit observations")
    unit_ids(rows, required=True)
    for arm, target in (("candidate", key), ("baseline", "baseline")):
        values = [r[arm] for r in rows]
        require(all(type(x) in (float, int) and rule["lower"] <= x <= rule["upper"] for x in values),
                "observation outside pre-registered bounds")
        require(type(obj[target]) in (int, float) and math.isclose(fmean(values), obj[target], abs_tol=1e-12),
                "reported mean does not match observations")
    return {str(r["unit_id"]).strip(): r["candidate"] - r["baseline"] for r in rows}


def check(root, batch, obj):
    if "unit_count" in batch:
        require(obj["n"] == batch["unit_count"], "sample count differs from registered units")
    if not batch.get("statistics"):
        return
    units = observations(obj, batch["metric"], batch["statistics"])
    expected = verify(root, batch["selection"]).read_text().splitlines()
    require(sorted(digest(k) for k in units) == expected, "observations differ from registered units")


def interval(root, paths, effect, rule, key):
    validate(rule)
    require(effect and "direction" in effect, "directional comparison required")
    arms = [observations(read(local(root, name)), key, rule) for name in sorted(paths)]
    require(all(r.keys() == arms[0].keys() for r in arms), "inconsistent repeated measurements")
    sign = 1 if effect["direction"] == "higher" else -1
    deltas = [sign * fmean(r[unit] for r in arms) for unit in arms[0]]
    estimate = fmean(deltas)
    require(math.isclose(estimate, effect["delta"], abs_tol=1e-12), "effect differs from raw data")
    # Hoeffding interval for independent paired differences in [-width, width].
    width = rule["upper"] - rule["lower"]
    radius = width * math.sqrt(2 * math.log(2 * rule["comparisons"] / rule["alpha"]) / len(deltas))
    lo, hi = estimate - radius, estimate + radius
    outcome = "supported" if lo >= rule["minimum"] else "negative" if hi < 0 else "insufficient"
    return dict(effect, interval=[lo, hi], n=len(deltas), repeats=len(arms), statistics=rule,
                outcome=outcome, passed=outcome == "supported")
