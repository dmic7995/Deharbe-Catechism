#!/usr/bin/env python3
"""scan_catechism.py — Disconnecting paragraph & page-layout auditor for Deharbe-Catechism.

Mirrors Tempus-et-Relativitas/tools/scan_recertify.py:
  - Detects SHORT_JUNK, ABRUPT_OPEN, TRUNCATED_OR_SPLIT, WORD_SPLIT, ORPHAN_FRAGMENT,
    DUPLICATE, and PAGE_LAYOUT_ARTIFACT (interleaved exam questions, running headers,
    marginal/footnote fragments).
  - Grades each section: clean (0 flags), minor (1-3 flags), restructure (4+ flags).
  - Writes data/recertification/scan_report.json, data/recertification/manifest.json,
    and data/recertification/worklist.json (ready for post-Einstein recertification).
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TERMINAL_RE = re.compile(r'[.!?»"\'\)\]:;”’]\s*$')
HYPHEN_SPLIT_RE = re.compile(r'[a-zA-Z]-$')
HEADER_ARTIFACT_RE = re.compile(
    r'(CATECHISM OF THE CATHOLIC|HISTORY OF REVEALED|ON THE COMMANDMENTS|THE MEANS OF GRACE|CHRISTIAN DOCTRINE)',
    re.I,
)


def scan_section(sec_meta, sec_data):
    issues = []
    items = sec_data.get("items", [])

    def flag(idx, kind, detail):
        issues.append({
            "section": sec_meta["id"],
            "index": idx,
            "kind": kind,
            "detail": detail,
        })

    for i, it in enumerate(items):
        k = it.get("k", "p")
        txt = (it.get("text") or "").strip()
        if not txt:
            continue

        if HEADER_ARTIFACT_RE.search(txt) and len(txt) < 80:
            flag(i, "PAGE_LAYOUT_ARTIFACT", f"Possible running header residue: {txt[:70]}")

        if len(txt) < 15 and k == "p":
            flag(i, "SHORT_JUNK", f"Very short fragment ({len(txt)} chars): {txt!r}")

        if k in ("p", "a") and txt and txt[0].islower():
            flag(i, "ABRUPT_OPEN", f"Starts lowercase: {txt[:70]}...")

        if k in ("p", "a", "app") and txt and not TERMINAL_RE.search(txt):
            flag(i, "TRUNCATED_OR_SPLIT", f"Lacks terminal punctuation: ...{txt[-60:]}")

        if i + 1 < len(items):
            nxt = items[i + 1]
            nxt_txt = (nxt.get("text") or "").strip()
            if txt == nxt_txt and k == nxt.get("k"):
                flag(i, "DUPLICATE", f"Exact duplicate of item [{i + 1}]")
            if HYPHEN_SPLIT_RE.search(txt) and nxt_txt and nxt_txt[0].islower():
                flag(i, "WORD_SPLIT", f"{txt[-20:]!r} + {nxt_txt[:20]!r}")
            if k in ("p", "a") and nxt.get("k") == "p" and nxt_txt and nxt_txt[0].islower():
                flag(i, "ORPHAN_FRAGMENT", f"[{i}]->[{i + 1}] continues lowercase")

    n_flags = len(issues)
    grade = "clean" if n_flags == 0 else ("minor" if n_flags <= 3 else "restructure")
    return grade, issues


def main():
    sections = json.loads((ROOT / "data/sections.json").read_text(encoding="utf-8"))
    chunk_cache = {}
    for cp in sorted((ROOT / "data/content").glob("*.json")):
        cname = cp.stem
        chunk_cache[cname] = {s["id"]: s for s in json.loads(cp.read_text(encoding="utf-8"))}

    recert_dir = ROOT / "data/recertification"
    recert_dir.mkdir(parents=True, exist_ok=True)

    report = {}
    manifest = {"total_sections": len(sections), "clean": 0, "minor": 0, "restructure": 0, "total_flags": 0, "sections": []}
    worklist = []

    for s in sections:
        sdata = chunk_cache[s["chunk"]][s["id"]]
        grade, issues = scan_section(s, sdata)
        manifest[grade] += 1
        manifest["total_flags"] += len(issues)
        report[s["id"]] = {
            "id": s["id"],
            "group": s["group"],
            "title": s["title"],
            "pages": s["pages"],
            "corpus_path": s["corpus_path"],
            "grade": grade,
            "flag_count": len(issues),
            "issues": issues,
        }
        manifest["sections"].append({
            "id": s["id"],
            "group": s["group"],
            "title": s["title"],
            "grade": grade,
            "flag_count": len(issues),
        })
        if issues:
            worklist.append({
                "id": s["id"],
                "group": s["group"],
                "title": s["title"],
                "pages": s["pages"],
                "grade": grade,
                "flag_count": len(issues),
                "status": "queued_after_einstein",
            })

    (recert_dir / "scan_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (recert_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (recert_dir / "worklist.json").write_text(json.dumps(worklist, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Scan complete: {manifest['total_sections']} sections | "
        f"clean={manifest['clean']}, minor={manifest['minor']}, restructure={manifest['restructure']} | "
        f"total_flags={manifest['total_flags']}"
    )


if __name__ == "__main__":
    main()
