# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

The **AgriMacro Daily Premium Engine** is a Python data-automation pipeline that fetches agricultural commodity market data (futures quotes, macro/FX, COT positioning, USDA/NOAA/Brazil fundamentals), computes derived metrics, and generates a bilingual (Portuguese + English) daily report. It is built for a commodity-options trader/producer and is intended to feed a future static website / mobile app / video pipeline via JSON artifacts.

Primary documentation is in Portuguese: `README.md`, `GUIA_NAO_TECNICO.md` (non-technical guide), `PROJETO_COMPLETO_RESUMO.md` (full project summary). The codebase comments and most strings are a mix of Portuguese and English.

## Commands

```bash
# Install dependencies (Python 3.11+)
pip install -r requirements.txt

# Run the pipeline for today
python agrimacro_cli.py run

# Run for a specific date / timezone
python agrimacro_cli.py run --date 2025-12-20 --tz America/New_York
```

There is currently **no test suite** (no `tests/` dir, no `test_*.py`), despite `pytest`/`pytest-cov` being listed in `requirements.txt`. `mkdocs`/`mkdocs-material` are also listed but no `mkdocs.yml` exists. Don't assume `pytest` or `mkdocs build` will do anything meaningful yet.

API keys are loaded from environment variables or a `.env` file via `src/utils/config.py`. None are required to run — missing keys produce warnings, and affected data sources return "missing" data items rather than failing. Keys: `FRED_API_KEY`, `USDA_QUICKSTATS_KEY`, `USDA_MMN_KEY`, `CFTC_SOCRATA_APP_TOKEN`, `NOAA_TOKEN`, `TOMORROW_IO_API_KEY` (optional).

## Architecture

The flow is a linear orchestration in `src/agrimacro_engine.py::run()`:

1. **Fetch** — each module in `src/data_sources/` exposes a `fetch_*` function returning `(data_dict, quality_metrics_dict)`. Sources: `yahoo_finance_api.py` (futures quotes, the most-implemented source), `fred_api.py` (macro/FX), `cftc_socrata.py` (COT), `usda_noaa_api.py`, `cme_scraper.py`.
2. **Generate** — `src/report_logic/report_generator.py::generate_report_content()` computes spreads/commentary and builds the bilingual markdown.
3. **Save** — `src/utils/file_manager.py` writes per-date outputs to `output/YYYY-MM-DD/` (`report_pt.md`, `report_en.md`, `.html`, `full_data.json`, `data_quality.json`); `src/utils/historical_data.py` maintains rolling 30-record price/COT history (`history.json`, `price_history.json`, `cot_history.json`).

### Key conventions

- **Everything is a `DataItem`.** `src/models/data_models.py` defines the Pydantic contract: every numeric value is a `DataItem(value, metadata)` where `Metadata` carries `source`, `timestamp`, `unit`, and a `data_gap` flag. Missing data is represented explicitly via `DataItem.missing(source, unit)` (value=`None`, `data_gap=True`) — **never** fabricated. Report rendering shows `N/A (DATA GAP)` for these. Preserve this pattern when adding data points.
- **Data-source contract.** New fetchers should return `(Dict[str, DataItem | CMEQuote], quality_metrics)` where `quality_metrics` is `{"total": int, "gaps": int, "errors": {key: reason}}`, and degrade gracefully (return missing items) when keys/network are absent rather than raising.
- **Imports assume `src/` is on `sys.path`.** Modules import as `from models...`, `from data_sources...` (not `from src.models...`). `agrimacro_cli.py` inserts `src/` into the path; running modules directly from elsewhere will break imports.
- **Commodity universe** is defined by the symbol maps in `yahoo_finance_api.py` (`YAHOO_FINANCE_SYMBOLS`, `UNIT_MAPPING`): ZC, ZS, ZW, KE, ZM, ZL, SB, KC, CC, CT, LE, GF, HE.

### Implementation status / gotchas

- **The orchestrator is out of sync with the modules.** `src/agrimacro_engine.py::run()` calls fetchers with no arguments (e.g. `fetch_yahoo_finance_data()`) and calls `generate_report_content(run_date=..., yahoo_data=..., ...)`, but the actual signatures require `run_date` and `generate_report_content` takes a single `ReportData`. As a result `python agrimacro_cli.py run` currently fails at the first fetch. If you touch the run flow, reconcile the call sites with the real signatures in `src/data_sources/*` and `src/report_logic/report_generator.py`.
- `save_report_outputs()` is designed to receive rendered markdown (`str`), but `run()` passes `report_data.model_dump()` (a dict) — another drift to watch when fixing the pipeline.
- Several data sources (`cftc_socrata.py`, `usda_noaa_api.py`) are stubs that always return missing items; `cme_scraper.py` exists but isn't wired into `run()`. `yahoo_finance_api.py` is the most complete.

## Automation & outputs

- `.github/workflows/main.yml` runs the engine daily at 14:00 UTC (10:00 EST) and on manual `workflow_dispatch`, then commits any changes under `output/` back to `main`. API keys come from repository **Secrets**.
- The `output/` directory is intentionally **not** gitignored — generated reports are committed as the project's history. `.gitignore` excludes `tmp*.txt` and `*.lock` (stray temp files at the repo root are build/run artifacts and can be ignored).
