# paper pack: P English paper chain

One coherent skill set for writing, checking, and defending English academic papers,
for Claude Code and Codex. The anchor is Supervisor-Skills (idea evaluation, planning,
writing, figures, rebuttal guidance, with the `docs/handbook/zh/` curriculum). Further skills
fill the gaps it left: venue compliance, simulated review (conference and journal,
with re-review), claim and integrity audit, statistics audit, LaTeX build and packaging,
submission statements (AI-use disclosure, CRediT, funding, cover letter), survey writing
and systematic-review screening. Several skills carry folded-in modes under `references/`
(for example `paper-writer` has an Introduction mode, `paper-polish` a revision gate,
`rebuttal-writer` a strategy layer). `paper-pipeline` routes between all of them.

Start with `paper-pipeline` if you are unsure which skill to use.

## Skills

## 0. Workflow and routing

| Skill | What it does |
|---|---|
| [`paper-pipeline`](skills/paper-pipeline/SKILL.md) | Routes an English academic paper project through its lifecycle, from idea to rebuttal, by detecting the current stage, naming the one skill... |

## 2. Literature research

| Skill | What it does |
|---|---|
| [`deep-research`](skills/deep-research/SKILL.md) | Runs a deep, survey-grade literature investigation on a research topic: freezes research questions, searches from multiple adversarial... |
| [`sr-screener`](skills/sr-screener/SKILL.md) | Screens bibliographic records against pre-specified eligibility criteria for systematic, scoping, and rapid reviews: confirms a protocol... |

## 3. Paper planning

| Skill | What it does |
|---|---|
| [`tech-paper-template`](skills/tech-paper-template/SKILL.md) | Structures a technical paper's full logical skeleton using a thinking-template table (research background, limitations, key idea or goal... |

## 4. Writing

| Skill | What it does |
|---|---|
| [`paper-writer`](skills/paper-writer/SKILL.md) | Drafts publishable paper prose from the author's own materials, from a single paragraph to a full manuscript, across STEM and non-STEM... |
| [`survey-paper-writer`](skills/survey-paper-writer/SKILL.md) | Plans and writes a survey or review article as a paper: freezes scope and contribution, designs a taxonomy, keeps per-paper literature... |

## 5. Figures

| Skill | What it does |
|---|---|
| [`figure-designer`](skills/figure-designer/SKILL.md) | Advises on the design of the three core figures in a technical paper: the Motivated Example (Figure 1), the Solution Overview... |

## 6. Polish and revision

| Skill | What it does |
|---|---|
| [`paper-polish`](skills/paper-polish/SKILL.md) | Polishes existing academic prose while preserving the author's meaning: grammar and flow repair, tone calibration against evidence... |

## 7. Review and audit

| Skill | What it does |
|---|---|
| [`integrity-audit`](skills/integrity-audit/SKILL.md) | Audits whether a paper's claims are actually supported: each cited claim against the cited source, each result claim against the author's... |
| [`pre-submission-reviewer`](skills/pre-submission-reviewer/SKILL.md) | Runs a pre-submission review of a technical paper across five dimensions: macro logic, writing details, English grammar, LaTeX formatting... |
| [`review-simulator`](skills/review-simulator/SKILL.md) | Simulates peer review of a manuscript with two to four mutually blind reviewer lenses, an evidence-anchored concern ledger, a separate... |
| [`stats-audit`](skills/stats-audit/SKILL.md) | Audits statistical reporting in a manuscript: what n counts, replication, what error bars and plus-minus values mean, test choice, multiple... |

## 8. Submission

| Skill | What it does |
|---|---|
| [`latex-toolkit`](skills/latex-toolkit/SKILL.md) | Handles the LaTeX side of a paper project: inspects the template and bibliography setup, compiles and triages the log into a short issue... |
| [`submission-package`](skills/submission-package/SKILL.md) | Assembles the non-manuscript parts of a submission from facts the authors confirm: AI-use disclosure statement checked against the venue's... |
| [`venue-compliance`](skills/venue-compliance/SKILL.md) | Audits a manuscript against one venue's submission rules: builds a dated venue profile from the official call, checks template and format... |

## 9. Rebuttal and response

| Skill | What it does |
|---|---|
| [`rebuttal-writer`](skills/rebuttal-writer/SKILL.md) | Plans and drafts the author response to reviews: per-concern strategy from the reviewer's mindset, then conference rebuttals fitted to the... |

## Layout

```
skills/<name>/   SKILL.md, PROVENANCE.md, agents/openai.yaml, references/, scripts/
(the curriculum lives outside this pack: docs/handbook/zh/ canonical, docs/handbook/en/ English mirror)
scripts/         lint_skills.py, lint_project.py, check_shared_sync.py, build_meta.py
AUTHORING.md     the contract every skill follows
```

## Install

Copy a skill folder (or all of `skills/`) into your agent's skills directory, for example
`~/.claude/skills/` for Claude Code. Each skill is self-contained. `agents/openai.yaml`
carries the Codex metadata. Scripts use only the Python standard library and take paths
as arguments.

## Maintain

```
pip install -r requirements-lint.txt
python scripts/build_meta.py      # regenerate INDEX.md and missing openai.yaml
python scripts/lint_skills.py
python scripts/lint_project.py
python scripts/check_shared_sync.py
```

## Limits worth knowing

- Venue rules (page limits, anonymity, disclosure) change every cycle. Only AAAI-27 has a
  script-backed profile; for other venues fill the profile template and verify against the
  official author kit.
- The journal response-letter rules in `rebuttal-writer` are tagged `[source]` or
  `[practice]`; treat `[practice]` as habit, not journal policy.
- `sr-screener` was tested end to end on a synthetic 10-record set with hand-written
  reviewer replies; no model was called.
- `latex-toolkit/scripts/compile_paper.py` was tested on crafted logs only, not a real
  TeX build, and `bibcheck.py` online mode needs network access.
- English-language papers only. Chinese thesis and journal writing are out of scope.

## License

See `LICENSE` and `THIRD_PARTY_NOTICES.md`. Licensing has not been reviewed; this is an exploratory collection.
