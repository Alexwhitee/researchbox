#!/usr/bin/env python3
"""Audit a BibTeX file: offline hygiene checks plus optional online cross-checks.

Offline (default, no network):
  missing required fields, duplicate keys / DOIs / titles, malformed DOI and arXiv
  ids, page-range dashes, author-list separators, "et al." in author, placeholder
  values, implausible years, unprotected capitals, comment lines inside entries,
  arXiv recorded as a journal. With --tex, also cited-but-missing and uncited keys.

Online (--online, public APIs, no key needed):
  Crossref for every entry with a DOI (and a title search for entries without one),
  arXiv for every entry with an arXiv id. Compares title, authors, year, volume,
  pages and reports conflicts with severity and a proposed correction.

The script NEVER edits the .bib. It only reports. Fixes are proposals for the author.

Usage:
  python bibcheck.py refs.bib
  python bibcheck.py refs.bib --tex main.tex sections/*.tex
  python bibcheck.py refs.bib --online --format json --out report.json
  python bibcheck.py refs.bib --online --mailto you@example.org   (optional, Crossref polite pool)

Exit code: 0 = no critical finding, 1 = at least one critical finding, 2 = usage/input error.
Standard library only. Python 3.9+.
"""

from __future__ import annotations

import argparse
import datetime
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

CRITICAL, WARNING, INFO = "critical", "warning", "info"
SEV_ORDER = {CRITICAL: 0, WARNING: 1, INFO: 2}

REQUIRED = {
    "article": [["author"], ["title"], ["journal", "journaltitle"], ["year", "date"]],
    "inproceedings": [["author"], ["title"], ["booktitle"], ["year", "date"]],
    "conference": [["author"], ["title"], ["booktitle"], ["year", "date"]],
    "incollection": [["author"], ["title"], ["booktitle"], ["publisher"], ["year", "date"]],
    "book": [["author", "editor"], ["title"], ["publisher"], ["year", "date"]],
    "phdthesis": [["author"], ["title"], ["school", "institution"], ["year", "date"]],
    "mastersthesis": [["author"], ["title"], ["school", "institution"], ["year", "date"]],
    "techreport": [["author"], ["title"], ["institution"], ["year", "date"]],
    "misc": [["title"], ["year", "date"]],
    "online": [["title"], ["url"]],
}
SKIP_TYPES = {"string", "comment", "preamble"}

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
ARXIV_NEW = re.compile(r"^\d{4}\.\d{4,5}(v\d+)?$")
ARXIV_OLD = re.compile(r"^[a-z\-]+(\.[A-Za-z]{2})?/\d{7}(v\d+)?$")
ETAL_RE = re.compile(r"(?<![A-Za-z])et\.?\s*al(?![A-Za-z])", re.I)
PLACEHOLDER = re.compile(r"^\s*(tbd|todo|unknown|n/?a|\?+|xxx+|to appear|forthcoming)\s*$", re.I)
CITE_RE = re.compile(
    r"\\(?:no)?(?:cite|citep|citet|citealp|citealt|citeauthor|citeyear|parencite|textcite|autocite"
    r"|footcite|fullcite)[a-zA-Z]*\*?(?:\s*\[[^\]]*\]){0,2}\s*\{([^}]*)\}"
)

# ----------------------------------------------------------------------------- parsing


class Entry:
    def __init__(self, etype: str, key: str, fields: dict[str, str], raw: str, line: int):
        self.type, self.key, self.fields, self.raw, self.line = etype, key, fields, raw, line

    def get(self, *names: str) -> str:
        for n in names:
            if self.fields.get(n, "").strip():
                return self.fields[n].strip()
        return ""


def parse_bib(text: str) -> list[Entry]:
    entries: list[Entry] = []
    i, n = 0, len(text)
    while True:
        at = text.find("@", i)
        if at == -1:
            break
        m = re.match(r"@\s*([A-Za-z]+)\s*([({])", text[at:])
        if not m:
            i = at + 1
            continue
        etype = m.group(1).lower()
        open_ch = m.group(2)
        close_ch = "}" if open_ch == "{" else ")"
        start = at + m.end()
        depth, j = 1, start
        while j < n and depth:
            c = text[j]
            if c == "\\":
                j += 2
                continue
            if c == open_ch:
                depth += 1
            elif c == close_ch:
                depth -= 1
            j += 1
        body = text[start : j - 1] if depth == 0 else text[start:]
        line = text.count("\n", 0, at) + 1
        i = j
        if etype in SKIP_TYPES:
            continue
        km = re.match(r"\s*([^,\s]+)\s*,?", body)
        if not km:
            continue
        key = km.group(1)
        entries.append(Entry(etype, key, parse_fields(body[km.end():]), text[at:j], line))
    return entries


def parse_fields(body: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    i, n = 0, len(body)
    while i < n:
        m = re.compile(r"\s*,?\s*([A-Za-z][A-Za-z0-9_\-:]*)\s*=\s*").match(body, i)
        if not m:
            nxt = body.find(",", i)
            if nxt == -1:
                break
            i = nxt + 1
            continue
        name = m.group(1).lower()
        i = m.end()
        if i >= n:
            break
        if body[i] == "{":
            depth, j = 1, i + 1
            while j < n and depth:
                if body[j] == "\\":
                    j += 2
                    continue
                depth += body[j] == "{"
                depth -= body[j] == "}"
                j += 1
            value, i = body[i + 1 : j - 1], j
        elif body[i] == '"':
            j, depth = i + 1, 0
            while j < n and not (body[j] == '"' and depth == 0):
                if body[j] == "\\":
                    j += 2
                    continue
                depth += body[j] == "{"
                depth -= body[j] == "}"
                j += 1
            value, i = body[i + 1 : j], j + 1
        else:
            m2 = re.compile(r"[^,\n]+").match(body, i)
            value = m2.group(0).strip() if m2 else ""
            i = m2.end() if m2 else i + 1
        fields[name] = value
    return fields


# ----------------------------------------------------------------------------- text helpers

ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "=": "\u0304",
           ".": "\u0307", "u": "\u0306", "v": "\u030c", "H": "\u030b", "c": "\u0327", "k": "\u0328"}
SPECIAL = {"ss": "ss", "o": "o", "O": "O", "ae": "ae", "AE": "AE", "aa": "a", "AA": "A",
           "l": "l", "L": "L", "i": "i", "j": "j", "oe": "oe", "OE": "OE"}


def delatex(s: str) -> str:
    s = re.sub(r"\\([\'`^\"~=.])\s*\{?\\?([A-Za-z])\}?", lambda m: m.group(2) + ACCENTS[m.group(1)], s)
    s = re.sub(r"\\([uvHck])\s*\{([A-Za-z])\}", lambda m: m.group(2) + ACCENTS[m.group(1)], s)
    s = re.sub(r"\\([A-Za-z]+)\s*(?:\{\})?", lambda m: SPECIAL.get(m.group(1), ""), s)
    s = re.sub(r"[{}\\$]", "", s)
    return unicodedata.normalize("NFC", s)


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", delatex(s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()


def title_sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, fold(a), fold(b)).ratio()


def split_authors(s: str) -> list[str]:
    parts, depth, cur = [], 0, ""
    for tok in re.split(r"(\s+and\s+)", s):
        if re.fullmatch(r"\s+and\s+", tok) and depth == 0:
            parts.append(cur.strip())
            cur = ""
            continue
        depth += tok.count("{") - tok.count("}")
        cur += tok
    if cur.strip():
        parts.append(cur.strip())
    return parts


def surname(author: str) -> str:
    a = author.strip()
    if a.lower() == "others":
        return "others"
    a = re.sub(r"[,\s]*\bet\.?\s*al\.?\s*$", "", a, flags=re.I)
    if a.startswith("{") and a.endswith("}"):
        return fold(a)  # corporate author
    if "," in a:
        return fold(a.split(",")[0])
    toks = a.split()
    return fold(toks[-1]) if toks else ""


def clean_doi(doi: str) -> str:
    d = doi.strip()
    d = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", d, flags=re.I)
    d = re.sub(r"^doi:\s*", "", d, flags=re.I)
    return d.strip().rstrip(".,;")


def arxiv_id_of(e: Entry) -> str:
    eprint = e.get("eprint")
    prefix = e.get("archiveprefix", "eprint").lower()
    if eprint and prefix in ("arxiv", ""):
        return eprint.replace("arXiv:", "").strip()
    for src in (e.get("journal", "journaltitle"), e.get("url"), e.get("note"), e.get("howpublished")):
        m = re.search(r"arxiv[:./ ]*(abs/)?(\d{4}\.\d{4,5}(?:v\d+)?|[a-z\-]+(?:\.[A-Za-z]{2})?/\d{7})", src or "", re.I)
        if m:
            return m.group(2)
    return ""


def first_page(p: str) -> str:
    m = re.match(r"\s*([A-Za-z]?\d+[A-Za-z]?)", p or "")
    return m.group(1) if m else ""


# ----------------------------------------------------------------------------- findings


def finding(code, sev, field, msg, bib=None, src=None, source=None, proposal=None):
    d = {"code": code, "severity": sev, "field": field, "message": msg}
    if bib is not None:
        d["bib_value"] = bib
    if src is not None:
        d["source_value"] = src
    if source:
        d["source"] = source
    if proposal:
        d["proposal"] = proposal
    return d


def hygiene(entries: list[Entry]) -> dict[int, list[dict]]:
    """Findings keyed by entry index (keys may be duplicated)."""
    out: dict[int, list[dict]] = defaultdict(list)
    keys, dois, titles = defaultdict(list), defaultdict(list), defaultdict(list)
    year_now = datetime.date.today().year
    for idx, e in enumerate(entries):
        f = out[idx]
        keys[e.key.lower()].append(idx)
        if e.type in REQUIRED:
            for alts in REQUIRED[e.type]:
                if not e.get(*alts):
                    sev = CRITICAL if alts[0] in ("author", "title") and e.type != "misc" else WARNING
                    f.append(finding("H-MISSING-FIELD", sev, alts[0], f"@{e.type} lacks required field {'/'.join(alts)}"))
        for name, val in e.fields.items():
            if PLACEHOLDER.match(delatex(val)):
                f.append(finding("H-PLACEHOLDER", WARNING, name, "placeholder value", bib=val))
        for ln in e.raw.splitlines()[1:]:
            if ln.strip().startswith("%"):
                f.append(finding("H-COMMENT-IN-ENTRY", WARNING, None,
                                 "'%' comment line inside an entry is read as content by BibTeX", bib=ln.strip()[:60]))
                break
        doi = e.get("doi")
        if doi:
            cd = clean_doi(doi)
            if cd != doi.strip():
                f.append(finding("H-DOI-FORM", INFO, "doi", "DOI field should hold the bare DOI, not a URL or prefix",
                                 bib=doi, proposal=cd))
            if not DOI_RE.match(cd):
                f.append(finding("H-BAD-DOI", CRITICAL, "doi", "DOI does not match 10.NNNN/suffix", bib=doi))
            else:
                dois[cd.lower()].append(idx)
        aid = arxiv_id_of(e)
        if e.get("eprint") and not (ARXIV_NEW.match(aid) or ARXIV_OLD.match(aid)) and e.get("archiveprefix", "arxiv").lower() == "arxiv":
            f.append(finding("H-BAD-ARXIV", CRITICAL, "eprint", "arXiv id format invalid", bib=e.get("eprint")))
        if "arxiv" in e.get("journal", "journaltitle").lower() and not e.get("eprint"):
            f.append(finding("H-ARXIV-AS-JOURNAL", INFO, "journal",
                             "arXiv preprint recorded as a journal without eprint/archivePrefix; add them so the id is machine-checkable"))
        pg = e.get("pages")
        if pg and re.search(r"\d\s*-\s*\d", pg) and "--" not in pg and "\u2013" not in pg:
            f.append(finding("H-PAGES-DASH", INFO, "pages", "use '--' for a page range", bib=pg,
                             proposal=re.sub(r"\s*-\s*", "--", pg)))
        au = e.get("author")
        if au:
            if re.search(r"\bet\.?\s*al\b", au, re.I):
                f.append(finding("H-ETAL", WARNING, "author", "'et al.' in author renders literally; use 'and others'", bib=au[:80]))
            if " and " not in au and au.count(",") >= 2 and not re.search(r"[{}]", au):
                f.append(finding("H-AUTHOR-SEP", WARNING, "author",
                                 "authors look comma-separated; BibTeX needs 'Last, First and Last, First'", bib=au[:80]))
        yr = e.get("year")
        if yr:
            ym = re.fullmatch(r"\{?(\d{4})[a-z]?\}?", yr.strip())
            if not ym:
                f.append(finding("H-YEAR", WARNING, "year", "year is not a four-digit number", bib=yr))
            elif not (1900 <= int(ym.group(1)) <= year_now + 1):
                f.append(finding("H-YEAR", WARNING, "year", f"year outside 1900..{year_now + 1}", bib=yr))
        ti = e.get("title")
        if ti:
            titles[fold(ti)].append(idx)
            words = re.findall(r"[A-Za-z][A-Za-z0-9\-]*", re.sub(r"\{[^{}]*\}", " ", ti))
            risky = [w for w in words[1:] if (sum(c.isupper() for c in w) >= 2 or re.search(r"[a-z][A-Z]", w))]
            if risky:
                f.append(finding("H-CASE-PROTECT", INFO, "title",
                                 "capitals the style may lowercase; protect with braces, e.g. {BERT}",
                                 bib=", ".join(sorted(set(risky))[:6])))
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_\-:.]*", e.key):
            f.append(finding("H-KEY-STYLE", INFO, None, "key has unusual characters; prefer authorYEARword", bib=e.key))
    for _, ks in keys.items():
        if len(ks) > 1:
            for i in ks:
                out[i].append(finding("H-DUP-KEY", CRITICAL, None,
                                      f"duplicate key; also at lines {[entries[j].line for j in ks if j != i]}"))
    for d, ks in dois.items():
        if len(ks) > 1:
            for i in ks:
                out[i].append(finding("H-DUP-DOI", WARNING, "doi",
                                      f"same DOI as {[entries[j].key for j in ks if j != i]}", bib=d))
    for t, ks in titles.items():
        if len(ks) > 1 and t:
            for i in ks:
                out[i].append(finding("H-DUP-TITLE", WARNING, "title",
                                      f"same normalised title as {[entries[j].key for j in ks if j != i]}"))
    return out


# ----------------------------------------------------------------------------- online

UA = "reference-verifier-skill/1.0 (bibliography audit script)"


class Net:
    def __init__(self, mailto: str | None, timeout: float):
        self.ua = UA + (f" mailto:{mailto}" if mailto else "")
        self.timeout = timeout

    def get(self, url: str) -> tuple[int, bytes]:
        req = urllib.request.Request(url, headers={"User-Agent": self.ua, "Accept": "application/json, application/atom+xml"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as ex:
            return ex.code, b""


def strip_tags(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()


def cr_year(msg: dict) -> dict[str, int]:
    out = {}
    for k in ("published-print", "published-online", "issued", "published"):
        dp = (msg.get(k) or {}).get("date-parts") or [[None]]
        if dp and dp[0] and dp[0][0]:
            out[k] = int(dp[0][0])
    return out


def compare_crossref(e: Entry, msg: dict, via: str) -> list[dict]:
    src = f"Crossref ({via})"
    fs: list[dict] = []
    c_title = strip_tags((msg.get("title") or [""])[0])
    b_title = e.get("title")
    if b_title and c_title:
        s = title_sim(b_title, c_title)
        if s < 0.6:
            fs.append(finding("V-DOI-WRONG-PAPER" if via == "doi" else "V-TITLE", CRITICAL, "title",
                              f"title similarity {s:.2f}: the record is probably a different paper",
                              bib=delatex(b_title), src=c_title, source=src,
                              proposal="Re-check the DOI/title against the publisher page; do not copy metadata from this record until confirmed"))
        elif s < 0.93:
            fs.append(finding("V-TITLE", WARNING, "title", f"title differs (similarity {s:.2f}); may be subtitle or wording",
                              bib=delatex(b_title), src=c_title, source=src))
    c_auth = [(a.get("family") or a.get("name") or "") for a in msg.get("author", [])]
    b_auth = split_authors(e.get("author"))
    if c_auth and b_auth:
        c_sn = [fold(x) for x in c_auth]
        b_sn = [surname(x) for x in b_auth if surname(x) != "others"]
        has_others = any(surname(x) == "others" for x in b_auth) or bool(ETAL_RE.search(e.get("author")))
        if b_sn and c_sn and b_sn[0] != c_sn[0]:
            if set(b_sn) & set(c_sn) and b_sn[0] in c_sn:
                fs.append(finding("V-AUTHOR-ORDER", CRITICAL, "author", "author order differs from the record",
                                  bib="; ".join(b_sn[:5]), src="; ".join(c_sn[:5]), source=src))
            else:
                overlap = len(set(b_sn) & set(c_sn)) / max(1, len(set(b_sn)))
                fs.append(finding("V-AUTHOR-FIRST", CRITICAL, "author",
                                  f"first author differs (overlap of surnames {overlap:.0%})",
                                  bib=b_sn[0], src=c_sn[0], source=src))
        elif not has_others and len(b_sn) < len(c_sn) and len(c_sn) <= 12:
            fs.append(finding("V-AUTHOR-MISSING", CRITICAL, "author",
                              f"entry lists {len(b_sn)} authors, record lists {len(c_sn)}",
                              bib="; ".join(b_sn), src="; ".join(c_sn), source=src,
                              proposal="Add the missing authors, or end the list with 'and others' deliberately"))
        elif not has_others and len(b_sn) > len(c_sn) and c_sn:
            fs.append(finding("V-AUTHOR-EXTRA", WARNING, "author", f"entry lists more authors ({len(b_sn)}) than the record ({len(c_sn)})",
                              source=src))
    yrs = cr_year(msg)
    by = re.search(r"\d{4}", e.get("year") or e.get("date"))
    if by and yrs:
        y = int(by.group(0))
        print_y, online_y = yrs.get("published-print"), yrs.get("published-online")
        if y in (print_y, online_y, yrs.get("issued")):
            if print_y and online_y and print_y != online_y and y == online_y:
                fs.append(finding("V-YEAR-ONLINE-VS-VOLUME", WARNING, "year",
                                  "entry uses the online year; the volume/print year differs. Most styles cite the volume year",
                                  bib=str(y), src=f"print {print_y}, online {online_y}", source=src))
        else:
            sev = WARNING if all(abs(y - v) <= 1 for v in yrs.values()) else CRITICAL
            fs.append(finding("V-YEAR", sev, "year", "year matches none of the record's dates", bib=str(y),
                              src=", ".join(f"{k} {v}" for k, v in yrs.items()), source=src))
    c_vol, b_vol = str(msg.get("volume", "")).strip(), e.get("volume")
    if c_vol and b_vol and c_vol != b_vol.strip():
        fs.append(finding("V-VOLUME", WARNING, "volume", "volume differs", bib=b_vol, src=c_vol, source=src))
    c_pg, b_pg = msg.get("page") or msg.get("article-number") or "", e.get("pages", "number")
    if c_pg and e.get("pages"):
        fp_b, fp_c = first_page(e.get("pages")), first_page(c_pg)
        if fp_b and fp_c and fp_b != fp_c:
            if fp_b.isdigit() and fp_c.isdigit():
                gap = abs(int(fp_b) - int(fp_c))
                sev = WARNING if gap <= 4 else CRITICAL
                fs.append(finding("V-PAGES", sev, "pages", f"first page differs by {gap}", bib=e.get("pages"), src=c_pg, source=src))
            elif fp_b.lower() == fp_c.lower():
                fs.append(finding("V-PAGES", WARNING, "pages",
                                  "article number differs only in letter case; letters such as T/7, l/1, O/0 are easy to confuse",
                                  bib=e.get("pages"), src=c_pg, source=src))
            else:
                fs.append(finding("V-PAGES", CRITICAL, "pages", "article number / pages differ", bib=e.get("pages"), src=c_pg, source=src))
    rel = (msg.get("relation") or {}).get("is-preprint-of")
    if rel:
        fs.append(finding("V-PREPRINT-PUBLISHED", WARNING, "doi",
                          "this DOI is a preprint and Crossref links a published version",
                          src=", ".join(r.get("id", "") for r in rel), source=src,
                          proposal="Cite the published version if the claim does not depend on the preprint"))
    if msg.get("type") == "posted-content" and e.type == "article" and "arxiv" not in e.get("journal").lower() and not rel:
        fs.append(finding("V-PREPRINT-PUBLISHED", INFO, "doi", "DOI resolves to a preprint server record but the entry names a journal",
                          source=src))
    return fs


def crossref_by_doi(net: Net, e: Entry) -> tuple[list[dict], str]:
    doi = clean_doi(e.get("doi"))
    code, data = net.get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/()"))
    if code == 404:
        return [finding("V-DOI-404", CRITICAL, "doi",
                        "DOI not registered with Crossref. Likely a typo, but DataCite (arXiv, Zenodo), CNKI and some pre-2000 IEEE DOIs are not in Crossref",
                        bib=doi, source="Crossref",
                        proposal="Resolve https://doi.org/" + doi + " by hand before changing anything")], "not_found"
    if code != 200:
        return [finding("V-NETWORK", INFO, "doi", f"Crossref returned HTTP {code}; entry not checked", source="Crossref")], "error"
    return compare_crossref(e, json.loads(data)["message"], "doi"), "found"


def crossref_by_title(net: Net, e: Entry) -> tuple[list[dict], str]:
    q = {"query.bibliographic": f"{delatex(e.get('title'))} {surname(split_authors(e.get('author'))[0]) if e.get('author') else ''}",
         "rows": "3", "select": "DOI,title,author,issued,published-print,published-online,volume,page,type,relation"}
    code, data = net.get("https://api.crossref.org/works?" + urllib.parse.urlencode(q))
    if code != 200:
        return [finding("V-NETWORK", INFO, None, f"Crossref search returned HTTP {code}", source="Crossref")], "error"
    items = json.loads(data)["message"].get("items", [])
    best = max(items, key=lambda m: title_sim(e.get("title"), strip_tags((m.get("title") or [""])[0])), default=None)
    if not best or title_sim(e.get("title"), strip_tags((best.get("title") or [""])[0])) < 0.9:
        return [finding("V-NOT-FOUND", WARNING, "title",
                        "no Crossref record with a matching title; may be a preprint, book, report, or non-existent paper",
                        bib=delatex(e.get("title")), source="Crossref search",
                        proposal="Search the venue or arXiv by title; if nothing exists, treat the citation as fabricated and remove it")], "not_found"
    fs = compare_crossref(e, best, "title search")
    fs.append(finding("V-FOUND-NO-DOI", INFO, "doi", "matching record found; entry has no DOI", src=best.get("DOI"), source="Crossref search",
                      proposal=f"doi = {{{best.get('DOI')}}} (after the other fields agree)"))
    return fs, "found"


ATOM = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}


def arxiv_batch(net: Net, ids: list[str]) -> dict[str, dict]:
    base = [re.sub(r"v\d+$", "", i) for i in ids]
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": ",".join(base), "max_results": str(len(base))})
    code, data = net.get(url)
    if code != 200:
        return {}
    out = {}
    for ent in ET.fromstring(data).findall("a:entry", ATOM):
        raw_id = (ent.findtext("a:id", "", ATOM) or "").rsplit("/abs/", 1)[-1]
        if not ent.findtext("a:title", "", ATOM) or ent.findtext("a:title", "", ATOM).strip().lower() == "error":
            continue
        out[re.sub(r"v\d+$", "", raw_id)] = {
            "title": re.sub(r"\s+", " ", ent.findtext("a:title", "", ATOM)).strip(),
            "authors": [a.findtext("a:name", "", ATOM) for a in ent.findall("a:author", ATOM)],
            "year": (ent.findtext("a:published", "", ATOM) or "")[:4],
            "journal_ref": (ent.findtext("x:journal_ref", "", ATOM) or "").strip(),
            "doi": (ent.findtext("x:doi", "", ATOM) or "").strip(),
        }
    return out


def compare_arxiv(e: Entry, rec: dict) -> list[dict]:
    fs, src = [], "arXiv API"
    s = title_sim(e.get("title"), rec["title"]) if e.get("title") else 1.0
    if s < 0.6:
        fs.append(finding("V-ARXIV-META", CRITICAL, "title", f"title similarity {s:.2f}: id points to a different paper",
                          bib=delatex(e.get("title")), src=rec["title"], source=src))
    elif s < 0.93:
        fs.append(finding("V-ARXIV-META", WARNING, "title", f"title differs (similarity {s:.2f}); preprint titles change between versions",
                          bib=delatex(e.get("title")), src=rec["title"], source=src))
    b_auth = [surname(x) for x in split_authors(e.get("author")) if surname(x) != "others"]
    a_auth = [fold(x.split()[-1]) for x in rec["authors"] if x.split()]
    if b_auth and a_auth and b_auth[0] != a_auth[0]:
        fs.append(finding("V-AUTHOR-FIRST", CRITICAL, "author", "first author differs from the arXiv record",
                          bib=b_auth[0], src=a_auth[0], source=src))
    if rec["journal_ref"] or rec["doi"]:
        fs.append(finding("V-PREPRINT-PUBLISHED", WARNING, "journal",
                          "arXiv record declares a published version",
                          src=" | ".join(x for x in (rec["journal_ref"], rec["doi"]) if x), source=src,
                          proposal="Prefer the published version when the claim relies on peer-reviewed content"))
    return fs


# ----------------------------------------------------------------------------- driver


def status_of(findings: list[dict], online: str) -> str:
    sevs = {f["severity"] for f in findings if not f["code"].startswith("V-NETWORK")}
    if online == "skipped":
        return "fix" if CRITICAL in sevs else "check" if WARNING in sevs else "offline-clean"
    if online in ("not_found", "error") and not any(f["code"].startswith("V-") and f["severity"] == CRITICAL for f in findings):
        base = "unverifiable"
        return "fix" if CRITICAL in sevs else base
    return "fix" if CRITICAL in sevs else "check" if WARNING in sevs else "verified"


def tex_check(entries: list[Entry], paths: list[Path]) -> dict:
    used, star = set(), False
    for p in paths:
        txt = re.sub(r"(?m)(?<!\\)%.*$", "", p.read_text(encoding="utf-8", errors="replace"))
        for m in CITE_RE.finditer(txt):
            for k in (x.strip() for x in m.group(1).split(",")):
                if k == "*":
                    star = True
                elif k:
                    used.add(k)
    have = {e.key for e in entries}
    return {"cited_keys": len(used), "missing_in_bib": sorted(used - have),
            "uncited_in_bib": [] if star else sorted(have - used), "nocite_star": star}


def render_md(rep: dict) -> str:
    s = rep["summary"]
    L = [f"# Reference audit: {rep['file']}", "",
         f"Entries: {s['entries']} | mode: {rep['mode']} | verified {s['verified']} | check {s['check']} | fix {s['fix']} | "
         f"unverifiable {s['unverifiable']} | offline-clean {s['offline-clean']}", ""]
    if rep.get("network_note"):
        L += [f"> {rep['network_note']}", ""]
    for status, title in (("fix", "Needs fix"), ("check", "Check suggested"), ("unverifiable", "Unverifiable")):
        rows = [e for e in rep["entries"] if e["status"] == status]
        if not rows:
            continue
        L += [f"## {title}", ""]
        for e in rows:
            L.append(f"### `{e['key']}` (@{e['type']}, line {e['line']})")
            for f in e["findings"]:
                if f["severity"] == INFO and status != "fix":
                    continue
                bits = [f"- **{f['severity']}** `{f['code']}`" + (f" [{f['field']}]" if f.get("field") else "") + f": {f['message']}"]
                if "bib_value" in f:
                    bits.append(f"  - entry: `{f['bib_value']}`")
                if "source_value" in f:
                    bits.append(f"  - {f.get('source', 'source')}: `{f['source_value']}`")
                if "proposal" in f:
                    bits.append(f"  - proposal (author decides): {f['proposal']}")
                L += bits
            L.append("")
    info_only = [e for e in rep["entries"] if e["status"] in ("verified", "offline-clean") and e["findings"]]
    if info_only:
        L += ["## Informational notes", ""]
        for e in info_only:
            L.append(f"- `{e['key']}`: " + "; ".join(f"{f['code']}" for f in e["findings"]))
        L.append("")
    if rep.get("tex"):
        t = rep["tex"]
        L += ["## LaTeX cross-check", "", f"- cited keys: {t['cited_keys']}",
              f"- cited but missing from .bib: {t['missing_in_bib'] or 'none'}",
              f"- in .bib but never cited: {t['uncited_in_bib'] if not t['nocite_star'] else 'n/a (\\nocite{*})'}", ""]
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bib", type=Path)
    ap.add_argument("--tex", nargs="*", type=Path, default=[], help="LaTeX files to cross-check cite keys")
    ap.add_argument("--online", action="store_true", help="query Crossref and arXiv")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--mailto", help="optional contact address for the Crossref polite pool (never required)")
    ap.add_argument("--timeout", type=float, default=15.0)
    ap.add_argument("--keys", help="comma-separated keys to restrict the online check")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not args.bib.is_file():
        print(f"error: not a file: {args.bib}", file=sys.stderr)
        return 2

    entries = parse_bib(args.bib.read_text(encoding="utf-8-sig", errors="replace"))
    if not entries:
        print("error: no entries parsed", file=sys.stderr)
        return 2
    hyg = hygiene(entries)
    results, note = [], None
    net = Net(args.mailto, args.timeout) if args.online else None
    only = {k.strip() for k in args.keys.split(",")} if args.keys else None
    arxiv_records: dict[str, dict] = {}
    if net:
        ids = [arxiv_id_of(e) for e in entries if arxiv_id_of(e) and (not only or e.key in only)]
        ids = [i for i in ids if ARXIV_NEW.match(i) or ARXIV_OLD.match(i)]
        try:
            for b in range(0, len(ids), 40):
                arxiv_records.update(arxiv_batch(net, ids[b : b + 40]))
                if b + 40 < len(ids):
                    time.sleep(3)
        except (urllib.error.URLError, TimeoutError, OSError) as ex:
            note = f"Network unavailable ({ex}); online checks skipped. Offline results only."
            net = None

    for idx, e in enumerate(entries):
        fs = list(hyg.get(idx, []))
        online = "skipped"
        if net and (not only or e.key in only):
            try:
                if e.get("doi") and DOI_RE.match(clean_doi(e.get("doi"))):
                    more, online = crossref_by_doi(net, e)
                    fs += more
                elif (e.get("title") and e.type in ("article", "inproceedings", "conference", "incollection")
                      and not arxiv_id_of(e)):
                    more, online = crossref_by_title(net, e)
                    fs += more
                aid = re.sub(r"v\d+$", "", arxiv_id_of(e))
                if aid and (ARXIV_NEW.match(aid) or ARXIV_OLD.match(aid)):
                    if aid in arxiv_records:
                        fs += compare_arxiv(e, arxiv_records[aid])
                        online = "found" if online in ("skipped", "not_found") else online
                    else:
                        fs.append(finding("V-ARXIV-404", CRITICAL, "eprint", "arXiv id not found in the arXiv API", bib=aid, source="arXiv API"))
                time.sleep(0.15)
            except (urllib.error.URLError, TimeoutError, OSError) as ex:
                note = f"Network error mid-run ({ex}); remaining entries not checked online."
                net = None
                online = "error"
        fs.sort(key=lambda f: SEV_ORDER[f["severity"]])
        results.append({"key": e.key, "type": e.type, "line": e.line, "status": status_of(fs, online), "findings": fs})

    summary = {k: sum(r["status"] == k for r in results) for k in ("verified", "check", "fix", "unverifiable", "offline-clean")}
    summary["entries"] = len(results)
    rep = {"file": args.bib.name, "mode": "online" if args.online and not note else "offline", "summary": summary,
           "network_note": note, "entries": results}
    if args.tex:
        rep["tex"] = tex_check(entries, args.tex)
    text = json.dumps(rep, indent=2, ensure_ascii=False) if args.format == "json" else render_md(rep)
    if args.out:
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {args.out} ({summary})")
    else:
        print(text)
    crit = summary["fix"] > 0 or bool(rep.get("tex", {}).get("missing_in_bib"))
    return 1 if crit else 0


if __name__ == "__main__":
    sys.exit(main())
