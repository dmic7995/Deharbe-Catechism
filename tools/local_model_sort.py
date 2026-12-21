#!/usr/bin/env python3
"""local_model_sort.py — Post-Einstein local-model recertification helper for Deharbe-Catechism.

Prepared to run once Tempus-et-Relativitas finishes its check:
  1. Reads data/recertification/worklist.json & scan_report.json.
  2. Uses local Qwen3-Embedding-0.6B (via local-models / llama-server) to score paragraph
     continuity across flagged boundaries (ABRUPT_OPEN, TRUNCATED_OR_SPLIT, ORPHAN_FRAGMENT).
  3. Optionally invokes GLM-OCR on specific PDF page ranges from
     /Users/danielmichael/Desktop/completecatechis00deharich.pdf for flagged sections.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    worklist = json.loads((ROOT / "data/recertification/worklist.json").read_text(encoding="utf-8"))
    print(f"Queued sections ready for post-Einstein local-model sort: {len(worklist)}")
    for item in worklist[:10]:
        print(f"  - {item['id']} ({item['grade']}, {item['flag_count']} flags): {item['title']} [pp. {item['pages']}]")
    if len(worklist) > 10:
        print(f"  ... and {len(worklist) - 10} more in data/recertification/worklist.json")


if __name__ == "__main__":
    main()
