#!/usr/bin/env python3
"""build_org_chart.py — Generates folder-structure organizational chart (ORG_CHART.md & data/org_chart.json)
mapping Parts -> Chapters -> Articles/Sections -> Corpus Markdown -> JSON Chunks -> Page Layout Regions & QA Grades.
"""

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def page_layout_for_section(sec):
    sid = sec["id"]
    if sid == "H-08":
        return ["Running Header", "Multi-Column Chronological Table (Popes, Dates, Notes)", "Page Number"]
    if sid.startswith("H-"):
        return ["Running Header", "Numbered Narrative Paragraphs", "Scripture Citations", "Bottom-of-Page Questions for Examination", "Page Number"]
    if sid.startswith("FM-"):
        return ["Running Header", "Front-Matter Prose / Abbreviations Table", "Roman Page Number"]
    return ["Running Header", "Numbered Question (Q.)", "Bold/Indented Answer (A.)", "Explanation & Scripture/Tradition Proofs", "Application Callout", "Page Number"]


def main():
    sections = json.loads((ROOT / "data/sections.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "data/recertification/manifest.json").read_text(encoding="utf-8"))
    grades = {s["id"]: s for s in manifest["sections"]}

    tree = defaultdict(list)
    for s in sections:
        g = grades.get(s["id"], {})
        entry = {
            "id": s["id"],
            "title": s["title"],
            "pages": s["pages"],
            "corpus_path": s["corpus_path"],
            "chunk": f"data/content/{s['chunk']}.json",
            "questions_count": s["questions_count"],
            "exam_count": s["exam_count"],
            "words": s["words"],
            "grade": g.get("grade", "unknown"),
            "flag_count": g.get("flag_count", 0),
            "page_layout_regions": page_layout_for_section(s),
        }
        tree[s["group"]].append(entry)

    org_json = {
        "work": "A Complete Catechism of the Catholic Religion (Deharbe, 6th American Ed., 1924)",
        "total_sections": len(sections),
        "recertification_summary": {
            "clean": manifest["clean"],
            "minor": manifest["minor"],
            "restructure": manifest["restructure"],
            "total_flags": manifest["total_flags"],
        },
        "groups": [{"group": grp, "sections": items} for grp, items in tree.items()],
    }
    (ROOT / "data/org_chart.json").write_text(json.dumps(org_json, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# Organizational Chart & Page-Layout Map — Deharbe’s *Complete Catechism*",
        "",
        f"- **Total Sections:** {len(sections)} | **QA Status:** `clean={manifest['clean']}`, `minor={manifest['minor']}`, `restructure={manifest['restructure']}` (`total_flags={manifest['total_flags']}`)",
        "- **Queue Status:** Ready for post-Einstein (`Tempus-et-Relativitas`) local-model recertification pass.",
        "",
        "## Page Layout Regions Accounted For",
        "",
        "| Book Division | Page Regions Accounted For |",
        "| :--- | :--- |",
        "| **Front Matter** (`FM-01`–`FM-03`) | Running Header, Front-Matter Prose / Abbreviations Key, Roman Page Number |",
        "| **History of Revealed Religion** (`H-00`–`H-07`) | Running Header, Numbered Narrative Paragraphs, Scripture Citations, Bottom-of-Page *Questions for Examination*, Page Number |",
        "| **Succession of Popes** (`H-08`) | Running Header, Multi-Column Chronological Table (Pontiff, Accession, Notes), Page Number |",
        "| **Christian Doctrine (Parts I–III & Recap)** | Running Header, Numbered Question (`Q.`), Answer (`A.`), Indented Explanation & Proofs, `Application.` Callout, Page Number |",
        "",
        "## Folder-Structure Organizational Chart",
        "",
        "```text",
        "Deharbe-Catechism/",
    ]

    for grp, items in tree.items():
        folder = items[0]["corpus_path"].rsplit("/", 1)[0]
        md.append(f"├── {folder}/  [{grp} — {len(items)} sections]")
        for idx, it in enumerate(items):
            branch = "└──" if idx == len(items) - 1 else "├──"
            fname = it["corpus_path"].rsplit("/", 1)[1]
            badge = f"[{it['grade'].upper()}: {it['flag_count']} flags]"
            md.append(f"│   {branch} {fname}  ({it['id']} · pp. {it['pages']} · {it['questions_count']} Qs) {badge}")
            md.append(f"│       └── {it['title']}")
    md.append("```")

    (ROOT / "ORG_CHART.md").write_text("\n".join(md), encoding="utf-8")
    print("Wrote ORG_CHART.md and data/org_chart.json")


if __name__ == "__main__":
    main()
