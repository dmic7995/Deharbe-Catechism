# Post-Einstein Recertification Workplan (`Deharbe-Catechism`)

This task is staged and ready to run as soon as **`dmic7995/Tempus-et-Relativitas`** (*Einstein y Santo Tomás*) finishes its recertification check.

## Current Baseline
- **Audit Command:** `python3 tools/scan_catechism.py`
- **Current Counts:** `86` sections (`clean=8`, `minor=35`, `restructure=43`, `total_flags=885`)
- **Generated Artifacts:**
  - `data/recertification/scan_report.json` — per-section, per-item flag log (`ABRUPT_OPEN`, `TRUNCATED_OR_SPLIT`, `ORPHAN_FRAGMENT`, `SHORT_JUNK`, `PAGE_LAYOUT_ARTIFACT`)
  - `data/recertification/manifest.json` — section grades
  - `data/recertification/worklist.json` — prioritized queue (`queued_after_einstein`)
  - `ORG_CHART.md` & `data/org_chart.json` — folder-structure org chart + page-layout region map

## Procedure (When Einstein Book Check Completes)
1. Run `python3 tools/local_model_sort.py` to list prioritized `restructure` and `minor` sections.
2. For each queued section, inspect `scan_report.json` and cross-check the corresponding page range in `/Users/danielmichael/Desktop/completecatechis00deharich.pdf` using `glm-ocr` (`1–2` pages per call) and `qwen3-embedding-0.6b` (`semantic_rank` / `embed_file`) for paragraph continuity.
3. Re-run `python3 tools/parse_catechism.py && python3 tools/scan_catechism.py && python3 tools/build_org_chart.py && python3 tools/verify_catechism.py`.
