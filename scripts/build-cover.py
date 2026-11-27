#!/usr/bin/env python3
"""
build-cover.py — KDP Print-Ready Wraparound Paperback Cover Compiler
Compiles /templates/cover.html.j2 + /styles/cover.css -> /output/cover-kdp-wrap.pdf
Exact Dimensions (136 pp., 6 x 9 in, 55 lb White Paper, 0.125 in bleed):
  Width  = 0.125 + 6.000 + 0.306 + 6.000 + 0.125 = 12.556 in (904.03 pt)
  Height = 0.125 + 9.000 + 0.125                 =  9.250 in (666.00 pt)

Usage:
  python3 scripts/build-cover.py              # Clean print-ready PDF (no guides)
  python3 scripts/build-cover.py --guides     # Proof PDF + PNG with trim/spine/barcode guides
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
import pymupdf
import weasyprint


ROOT = Path(__file__).resolve().parent.parent


def load_cover_assets(manifest_path: Path) -> tuple[dict, dict]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets_dir = ROOT / manifest.get("assets_dir", "assets/illustrations")
    by_id = {}
    for item in manifest["illustrations"]:
        if item["id"] in ("cover_front", "cover_back_spot"):
            p = assets_dir / item["filename"]
            entry = dict(item)
            entry["_exists"] = p.exists()
            entry["_file_uri"] = p.resolve().as_uri()
            by_id[item["id"]] = entry
    return by_id["cover_front"], by_id["cover_back_spot"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile KDP full wraparound paperback cover PDF.")
    parser.add_argument("--guides", action="store_true", help="Render proof version with trim, spine, and barcode guides")
    parser.add_argument("--dpi", type=int, default=180, help="Preview PNG export DPI")
    args = parser.parse_args()

    meta = json.loads((ROOT / "data/book-meta.json").read_text(encoding="utf-8"))
    front_art, back_art = load_cover_assets(ROOT / "data/illustrations-manifest.json")

    env = Environment(
        loader=FileSystemLoader(str(ROOT / "templates")),
        autoescape=select_autoescape(["html", "xml"]),
    )
    tpl = env.get_template("cover.html.j2")

    out_dir = ROOT / "output"
    previews_dir = out_dir / "previews"
    previews_dir.mkdir(parents=True, exist_ok=True)

    # Always compile clean print-ready PDF (zero guides)
    clean_html = tpl.render(meta=meta, front_art=front_art, back_art=back_art, show_guides=False)
    clean_pdf = out_dir / "cover-kdp-wrap.pdf"
    weasyprint.HTML(string=clean_html, base_url=str(ROOT / "templates") + "/").write_pdf(str(clean_pdf))

    # Render PNG preview (with or without guides)
    preview_html = tpl.render(meta=meta, front_art=front_art, back_art=back_art, show_guides=args.guides)
    preview_pdf = out_dir / "cover-kdp-proof-guides.pdf" if args.guides else clean_pdf
    if args.guides:
        weasyprint.HTML(string=preview_html, base_url=str(ROOT / "templates") + "/").write_pdf(str(preview_pdf))

    doc = pymupdf.open(str(preview_pdf))
    rect = doc[0].rect
    pix = doc[0].get_pixmap(dpi=args.dpi, alpha=False)
    png_name = "cover_kdp_wrap_guides.png" if args.guides else "cover_kdp_wrap.png"
    pix.save(str(previews_dir / png_name))

    print("\n=== KDP Cover Wrap Build Complete ===")
    print(f"  Print PDF  : {clean_pdf.relative_to(ROOT)} ({rect.width/72:.3f} x {rect.height/72:.3f} in)")
    print(f"  Preview PNG: {(previews_dir / png_name).relative_to(ROOT)}")
    print(f"  Front Art  : {'LIVE PNG' if front_art['_exists'] else 'LOCKED PLACEHOLDER (cover_front.png)'}")
    print(f"  Back Spot  : {'LIVE PNG' if back_art['_exists'] else 'LOCKED PLACEHOLDER (cover_back_spot.png)'}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
