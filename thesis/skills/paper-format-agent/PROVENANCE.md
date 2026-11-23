# Provenance: paper-format-agent

## Sources

| Project | Path |
|---|---|
| paper_format_agent (local copy in `2_学位论文写作`) | `SKILL.md`, `paper_format_agent/`, `templates/`, `tools/demo_content_guard.py`, `docs/` (USAGE, ARCHITECTURE, TEMPLATE_PACKS), `examples/`, `tests/`, `agents/openai.yaml` |

## Taken

- Python package modules `batch`, `calibration`, `cli`, `engines`, `ooxml`, `pipeline`, `quality`, `rules`, `scorer`, `service`, moved under `scripts/paper_format_agent/` (no install needed).
- `assets/templates/*.json`, `assets/synthetic_format_guide.md`, `assets/sample_format_report.json`.
- Tests: abstract_variants, batch, ieee_synthetic, pipeline_guard, quality, rules, scorer_diagnostics, service, templates.
- `agents/openai.yaml` unchanged.

## Adapted

- `service.py` and `cli.py`: removed the LLM suggestion parameters (`--use-llm`, `--llm-*`, `llm_suggestions.json`, `llm_used`). The upstream module was a stub that made no API call; removing it also removes the DEEPSEEK_API_KEY lookup and keeps the skill strictly local.
- `scripts/demo_content_guard.py` (was `tools/`): path fix. `tests/test_templates.py`: template path now `assets/templates`.
- `docs/USAGE.md`, `ARCHITECTURE.md`, `TEMPLATE_PACKS.md` became `references/` files; GUI, PR-check and release-audit sections removed; template doc rewritten to state that presets are not a CLI input.
- New: `scripts/run.py` (entry point with a clear missing-dependency message), `requirements.txt`, `tests/conftest.py`, `tests/test_end_to_end.py`.
- SKILL.md rewritten in Chinese for the thesis project; upstream "contribution" sections dropped.

## Original

SKILL.md text, routing, limits section, and the end-to-end test.

## Omitted

`gui.py`, `run_gui.py` (tkinter GUI), `mcp_server.py`, `server.json`, `docs/MCP.md`, `llm.py`, `release_audit.py` and its tool/test, `tools/benchmark_text_survival.py`, `tools/regression_runner.py`, `tools/validate_skill.py`, `tools/compile_check.py`, `docs/BENCHMARK.md`, `docs/CONTRIBUTOR_TASKS.md`, `docs/regression_manifest.sample.json`, CI and issue templates, `langgraph` dependency, the batch filter name `paper_llm_enhanced.docx` is kept as-is.

## Tests run

Throwaway venv with python-docx, lxml, pytest: 59 passed (pytest) and 59 OK (unittest with `PYTHONPATH=scripts`). Verified manually: `scripts/run.py` on a synthetic docx gives `content_changed: false`; `demo_content_guard.py` shows the guard aborting an injected text edit; missing-dependency path prints the install message.

## Chain integration (2026-11)

- Added an Overview section.
