"""Offline checks against literature-search and paper-card artifacts (stdlib only)."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(item, *names):
    require(isinstance(item, dict), "expected an object")
    for name in names:
        require(isinstance(item.get(name), str) and item[name].strip(), f"missing text: {name}")


def local(root: Path, name: str) -> Path:
    path = Path(name)
    require(not path.is_absolute() and ".." not in path.parts and path.parts, "unsafe relative path")
    resolved = (root / path).resolve()
    require(resolved.is_relative_to(root.resolve()), "path escapes working directory")
    return resolved


def read(root, name):
    return json.loads(local(root, name).read_text(encoding="utf-8"))


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def file_hash(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            sha.update(block)
    return sha.hexdigest()


def normalize(text):
    return " ".join(text.split())


def citation_graph(root, networks):
    """Keep seed-to-seed edges once, retaining all discovery paths and coverage."""
    require(isinstance(networks, list) and len(networks) <= 3, "use at most three seeds")
    seeds, edges = {}, {}
    for file in networks:
        env = read(root, file)
        meta = env["meta"]
        fields(meta, "seed", "source", "checked_at")
        seed = meta["seed"]
        require(meta["command"] == "citation-network" and seed not in seeds, "invalid or duplicate seed")
        seeds[seed] = {k: meta[k] for k in ("source", "checked_at", "coverage")}
        seeds[seed]["file"] = file
        for key in ("references", "cited_by"):
            rows = env["data"][key]
            stats = meta["coverage"][key]
            require(len(rows) == stats["returned"], "citation count mismatch")
            require(stats["status"] != "empty" or not rows, "inconsistent empty citation result")
            require(env.get("ok", True) or stats["status"] in ("partial", "failed", "skipped"),
                    "failed citation request cannot establish coverage")
            require(stats["status"] in ("success", "empty", "partial", "failed", "truncated",
                                        "limit_reached", "skipped"), "unknown citation status")
            for row in rows:
                other = (row.get("openalex_id") or row.get("doi") or row.get("ss_paper_id")
                         or row.get("arxiv_id"))
                if not other:
                    stats["unresolved"] = stats.get("unresolved", 0) + 1
                    continue
                other = other.removeprefix("https://openalex.org/")
                edge = (seed, other) if key == "references" else (other, seed)
                edges.setdefault(edge, []).append({"seed": seed, "direction": key,
                                                  "sources": row.get("sources") or [meta["source"]]})
    return {"seeds": seeds, "edges": [{"citing": a, "cited": b, "via": via}
                                     for (a, b), via in edges.items()]}


def verify_fact(root, fact):
    """A positive page or an actual unlocated block, never a guessed page."""
    fields(fact, "record_id", "bundle", "quote", "depth")
    require(fact["depth"] in ("fulltext", "abstract", "excerpt"), "invalid evidence depth")
    bundle = read(root, fact["bundle"])
    require(bundle.get("validation", {}).get("status") != "invalid", "invalid paper-card bundle")
    version = bundle["source_sha256"]
    require(re.fullmatch("[0-9a-f]{64}", version), "invalid source version")
    require(("page" in fact) != ("block" in fact), "specify exactly one page or block")
    if "page" in fact:
        page = fact["page"]
        require(type(page) is int and page > 0, "invalid page")
        rows = [p for p in bundle["pages"] if p["pdf_page"] == page]
    else:
        fields(fact, "block")
        rows = [b for b in bundle.get("unlocated_blocks", []) if b["id"] == fact["block"]]
    quote = normalize(fact["quote"])
    require(len(rows) == 1 and quote in normalize(rows[0]["text"]), "quote absent at source locator")
    require(len(quote.split()) <= 25 and len(quote) <= 250, "quote too long")
    return {"source_sha256": version, "bundle_sha256": digest(bundle)}


def position(root, data):
    graph = citation_graph(root, data["networks"])
    require(isinstance(data["gaps"], list), "gaps must be a list")
    sources = {}
    for ref, fact in data["facts"].items():
        require(re.fullmatch(r"R[1-9]\d*", ref), "invalid R id")
        sources[ref] = verify_fact(root, fact)
    if not data["gaps"]:
        fields(data, "closest", "baseline", "simple", "alternative", "test")
        require(data["closest"] in sources, "nearest work not grounded")
        require(data["facts"][data["closest"]]["depth"] == "fulltext", "closest work needs body evidence")
        require(graph["seeds"], "record missing seed coverage in gaps")
        require(any(s["status"] in ("success", "empty", "truncated", "limit_reached")
                    for seed in graph["seeds"].values() for s in seed["coverage"].values()),
                "no usable citation lookup; record a gap")
        if any(s["status"] not in ("success", "empty") or s.get("unresolved")
               for seed in graph["seeds"].values() for s in seed["coverage"].values()):
            fields(data, "coverage_limit")
    research_map = local(root, "research-map.md")
    require(research_map.read_text(encoding="utf-8").strip(), "empty research map")
    return graph, {"versions": sources, "graph": digest(graph), "map": file_hash(research_map)}


def search_pool(root, names):
    """Join real queries with deduplicated paper IDs. Never treat errors as negative results."""
    require(isinstance(names, list) and len(set(names)) == len(names), "duplicate or invalid searches")
    queries, papers, versions = {}, {}, {}
    for name in names:
        directory = local(root, name)
        manifest = read(root, str(Path(name) / "manifest.json"))
        require(manifest["status"] in ("success", "partial_success"), f"unusable search: {name}")
        versions[name] = digest(manifest)
        artifact = manifest["artifacts"]["candidates_deduped"]
        for entry in manifest["artifacts"].values():
            require(file_hash(local(directory, entry["path"])) == entry["sha256"], "literature pool hash mismatch")
        path = local(directory, artifact["path"])
        successful = {a["query_id"] for a in manifest["attempts"] if a["status"] in ("success", "partial")}
        ids = {}
        for q in manifest["query_plan"]["items"]:
            key = normalize(q["query"]).casefold()
            if q["query_id"] in successful:
                ids[q["query_id"]] = key
                queries.setdefault(key, set()).add(name)
        with path.open(encoding="utf-8") as rows:
            for line in rows:
                if line.strip():
                    row = json.loads(line)
                    papers.setdefault(row["record_id"], set()).update(
                        ids[q] for q in row["query_matches"] if q in ids)
    return queries, papers, versions


def check_claims(decision, draft, facts, pool, followup):
    queries, papers, _ = pool
    claims = decision["claims"]
    require(isinstance(claims, list) and 1 <= len(claims) <= 3, "expected 1-3 claims")
    used, seen, covered = set(), set(), False
    for claim in claims:
        fields(claim, "text", "delta")
        require(not claim.get("gaps"), "unresolved claim")
        require(claim["text"] in draft and claim["text"] not in seen, "claim must be unique and verbatim")
        seen.add(claim["text"])
        require(isinstance(claim["queries"], list), "expected a list of query strings")
        keys = {normalize(q).casefold() for q in claim["queries"]}
        require(keys and keys <= queries.keys(), "query not executed successfully")
        used.update(keys)
        refs = set()
        for match in claim["matches"]:
            ref = match["ref"]
            require(ref in facts and ref not in refs, "unknown or duplicate evidence anchor")
            refs.add(ref)
            require(keys & papers.get(facts[ref]["record_id"], set()), f"{ref} absent from claim search")
            fields(match, "problem", "mechanism", "insight", "domain", "delta")
            require(match["overlap"] in ("high", "partial", "low"), "unknown overlap")
            require(type(match["decisive"]) is bool, "invalid decisive flag")
            if match["decisive"]:
                require(facts[ref]["depth"] == "fulltext", f"{ref} needs full text")
                covered |= match["overlap"] == "high"
        require(any(m["decisive"] for m in claim["matches"]), "missing decisive comparison")
    require(set(followup) <= used, "include followup evidence in the comparisons")
    require(5 <= len(used) <= 25 + len(followup), "expected 5-25 distinct executed queries plus followup")
    require(not decision.get("gaps"), "unresolved gaps")
    if decision["action"] == "retire":
        require(covered and decision["novelty_status"] == "已充分研究", "retirement needs verified coverage")
    else:
        require(decision["novelty_status"] in ("未研究", "部分研究但关键缺口存在"), "novelty unresolved")
