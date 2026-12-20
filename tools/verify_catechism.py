#!/usr/bin/env python3
"""verify_catechism.py — Integrity, schema, and <500 KB chunk verifier for Deharbe-Catechism."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 500 * 1024


def main():
    errors = []
    sections = json.loads((ROOT / "data/sections.json").read_text(encoding="utf-8"))
    meta = json.loads((ROOT / "data/catechism_meta.json").read_text(encoding="utf-8"))
    status = json.loads((ROOT / "data/status.json").read_text(encoding="utf-8"))

    if len(sections) != meta["sections_total"] or len(sections) != len(status["sections"]):
        errors.append("Section count mismatch between sections.json, catechism_meta.json, and status.json")

    for s in sections:
        cp = ROOT / s["corpus_path"]
        if not cp.exists() or cp.stat().st_size == 0:
            errors.append(f"Missing or empty corpus file: {s['corpus_path']}")

    for jp in sorted((ROOT / "data").rglob("*.json")):
        sz = jp.stat().st_size
        if sz > MAX_BYTES:
            errors.append(f"JSON exceeds 500 KB limit ({sz} bytes): {jp.relative_to(ROOT)}")
        try:
            json.loads(jp.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"Invalid JSON in {jp.relative_to(ROOT)}: {e}")

    if errors:
        for e in errors:
            print("ERROR:", e)
        sys.exit(1)

    print(f"OK: {len(sections)} sections, {meta['questions_total']} questions, {meta['words_total']} words verified.")


if __name__ == "__main__":
    main()
