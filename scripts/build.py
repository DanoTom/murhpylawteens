#!/usr/bin/env python3
"""
build.py — Editorial HTML/CSS Paged Media -> KDP Print-Ready PDF Compiler
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Usage:
  python3 scripts/build.py --prototype
  python3 scripts/build.py --full
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape
import weasyprint


ROOT = Path(__file__).resolve().parent.parent


def smarten_text(text: str) -> str:
    """Convert straight ASCII quotes/apostrophes into true print typographic curly quotes."""
    # Opening double quotes: start of string or after whitespace / opening punctuation / em-dash
    text = re.sub(r'(^|[\s(\[—–])"', lambda m: m.group(1) + "\u201c", text)
    # Remaining double quotes are closing
    text = text.replace('"', "\u201d")
    # Opening single quotes
    text = re.sub(r"(^|[\s(\[—–\u201c])'", lambda m: m.group(1) + "\u2018", text)
    # Apostrophes and closing single quotes
    text = text.replace("'", "\u2019")
    return text


def smarten_data(obj: Any, skip_keys: set[str] | None = None) -> Any:
    """Recursively apply print typography to text fields while preserving IDs, filenames, and URLs."""
    if skip_keys is None:
        skip_keys = {"id", "target_id", "illustration_id", "opener_illustration_id", "type", "isbn_placeholder"}
    if isinstance(obj, str):
        return smarten_text(obj)
    if isinstance(obj, list):
        return [smarten_data(x, skip_keys) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k in skip_keys else smarten_data(v, skip_keys)) for k, v in obj.items()}
    return obj


def count_words(text: str) -> int:
    return len(text.split())


def audit_word_budgets(chapters: list[dict[str, Any]]) -> list[str]:
    """Warn if any Law component exceeds safe 2-page spread budgets."""
    warnings: list[str] = []
    for ch in chapters:
        hook_w = count_words(ch["opener_hook"])
        if hook_w > 75:
            warnings.append(f"Ch {ch['chapter_number']} opener_hook has {hook_w} words (budget <= 75)")
        for law in ch["laws"]:
            scene_w = sum(count_words(p) for p in law["scene"])
            brain_w = count_words(law["brain_check"]["body"])
            reset_w = sum(count_words(s["title"] + " " + s["detail"]) for s in law["reset_steps"])
            if scene_w > 155:
                warnings.append(f"Law {law['number']:02d} scene has {scene_w} words (budget <= 155)")
            if brain_w > 105:
                warnings.append(f"Law {law['number']:02d} brain_check has {brain_w} words (budget <= 105)")
            if reset_w > 110:
                warnings.append(f"Law {law['number']:02d} reset_steps has {reset_w} words (budget <= 110)")
    return warnings


def load_assets_map(manifest_path: Path) -> tuple[dict[str, dict[str, Any]], int, int]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets_dir = ROOT / manifest.get("assets_dir", "assets/illustrations")
    assets_map: dict[str, dict[str, Any]] = {}
    live_count = 0
    placeholder_count = 0

    for item in manifest["illustrations"]:
        img_path = assets_dir / item["filename"]
        entry = dict(item)
        entry["_exists"] = img_path.exists()
        entry["_file_uri"] = img_path.resolve().as_uri()
        if entry["_exists"]:
            live_count += 1
        else:
            placeholder_count += 1
        assets_map[item["id"]] = entry

    return assets_map, live_count, placeholder_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile Murphy's Law for Teen Girls KDP PDF.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prototype", action="store_true", help="Compile Front Matter + Intro + Bingo + Ch 01 (26 pp.)")
    mode.add_argument("--full", action="store_true", help="Compile all available chapters into full book PDF")
    parser.add_argument("--out", default=None, help="Optional custom output PDF path")
    args = parser.parse_args()

    prototype_mode = args.prototype or not args.full

    meta = smarten_data(json.loads((ROOT / "data/book-meta.json").read_text(encoding="utf-8")))
    assets_map, live_count, placeholder_count = load_assets_map(ROOT / "data/illustrations-manifest.json")

    chapters_dir = ROOT / "data/chapters"
    if prototype_mode:
        chapter_files = [chapters_dir / "ch01.json"]
    else:
        chapter_files = sorted(chapters_dir.glob("ch*.json"))

    chapters = [smarten_data(json.loads(p.read_text(encoding="utf-8"))) for p in chapter_files if p.exists()]
    if not chapters:
        print("ERROR: No chapter JSON files found.", file=sys.stderr)
        return 1

    toolkit = None
    toolkit_file = chapters_dir / "toolkit.json"
    if not prototype_mode and toolkit_file.exists():
        toolkit = smarten_data(json.loads(toolkit_file.read_text(encoding="utf-8")))

    budget_warnings = audit_word_budgets(chapters)
    for w in budget_warnings:
        print(f"  [BUDGET WARN] {w}")

    present_ids = {"intro", "bingo"} | {c["id"] for c in chapters}
    if toolkit:
        present_ids.add(toolkit["id"])

    env = Environment(
        loader=FileSystemLoader(str(ROOT / "templates")),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = env.get_template("book.html.j2")
    rendered_html = template.render(
        meta=meta,
        chapters=chapters,
        toolkit=toolkit,
        assets_map=assets_map,
        present_ids=present_ids,
        prototype_mode=prototype_mode,
    )

    out_dir = ROOT / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    html_out = out_dir / ("interior-prototype.html" if prototype_mode else "interior-kdp-final.html")
    pdf_out = Path(args.out) if args.out else (out_dir / ("interior-prototype.pdf" if prototype_mode else "interior-kdp-final.pdf"))

    html_out.write_text(rendered_html, encoding="utf-8")

    # Compile PDF via WeasyPrint with base_url pointing to templates/ so relative ../styles and ../assets resolve cleanly
    doc = weasyprint.HTML(string=rendered_html, base_url=str(ROOT / "templates") + "/").render()
    page_count = len(doc.pages)
    doc.write_pdf(str(pdf_out))

    print(f"\n=== Build Complete [{'PROTOTYPE' if prototype_mode else 'FULL'}] ===")
    print(f"  HTML Output : {html_out.relative_to(ROOT)}")
    print(f"  PDF Output  : {pdf_out.relative_to(ROOT)}")
    print(f"  Total Pages : {page_count}")
    print(f"  Art Assets  : {live_count} live PNG(s), {placeholder_count} locked placeholder(s)")
    print(f"  Budget Warn : {len(budget_warnings)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
