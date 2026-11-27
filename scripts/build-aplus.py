#!/usr/bin/env python3
"""
build-aplus.py — Amazon KDP A+ Content High-Res PNG Builder
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Compiles /templates/aplus.html.j2 + /styles/aplus.css using real book artwork,
real bundled fonts, and real rendered interior spreads -> exports exact 2x Retina
Amazon KDP A+ Content RGB PNGs (< 2 MB each) directly to /output/aplus/:

  Full-Width Banners (1940 x 1200 px — 2x of KDP 970 x 600 px Standard Image Header With Text):
    1. aplus_01_hero_banner.png
    2. aplus_02_spread_anatomy.png
    3. aplus_03_chapters_overview.png
    4. aplus_04_why_teens_read_it.png
    5. aplus_05_gift_ready_closer.png

  Optional Individual Square Cards (600 x 600 px — 2x of KDP 220x220 / 300x300 Four/Three Images & Text):
    6. aplus_03_card1_school_hallway.png
    7. aplus_03_card2_group_chats.png
    8. aplus_03_card3_family_phones_bodies.png
    9. aplus_03_card4_spirals_toolkit.png
"""

from __future__ import annotations

import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
import pymupdf
from PIL import Image
import weasyprint


ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "output/aplus"
TEMP_PDF = OUT_DIR / "_aplus_bundle.pdf"
TEMP_HTML = OUT_DIR / "_aplus_bundle.html"

EXPORTS = [
    (0, "aplus_01_hero_banner.png", (1940, 1200)),
    (1, "aplus_02_spread_anatomy.png", (1940, 1200)),
    (2, "aplus_03_chapters_overview.png", (1940, 1200)),
    (3, "aplus_04_why_teens_read_it.png", (1940, 1200)),
    (4, "aplus_05_gift_ready_closer.png", (1940, 1200)),
    (5, "aplus_03_card1_school_hallway.png", (600, 600)),
    (6, "aplus_03_card2_group_chats.png", (600, 600)),
    (7, "aplus_03_card3_family_phones_bodies.png", (600, 600)),
    (8, "aplus_03_card4_spirals_toolkit.png", (600, 600)),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    assets = {
        "cover_front_only": (ROOT / "output/previews/cover_front_only.png").resolve().as_uri(),
        "cover_back_spot": (ROOT / "assets/illustrations/cover_back_spot.png").resolve().as_uri(),
        "spread_law15": (ROOT / "output/previews/spread_p44_p45_law15_phantom_wave.png").resolve().as_uri(),
        "ch01_opener": (ROOT / "assets/illustrations/ch01_opener.png").resolve().as_uri(),
        "ch02_opener": (ROOT / "assets/illustrations/ch02_opener.png").resolve().as_uri(),
        "ch05_opener": (ROOT / "assets/illustrations/ch05_opener.png").resolve().as_uri(),
        "ch07_opener": (ROOT / "assets/illustrations/ch07_opener.png").resolve().as_uri(),
        "ch07_spot06": (ROOT / "assets/illustrations/ch07_spot06.png").resolve().as_uri(),
        "ch07_spot07": (ROOT / "assets/illustrations/ch07_spot07.png").resolve().as_uri(),
        "p10_bingo": (ROOT / "output/previews/p10_field_bingo.png").resolve().as_uri(),
        "p26_lab": (ROOT / "output/previews/p26_ch01_reset_lab.png").resolve().as_uri(),
        "p135_index": (ROOT / "output/previews/p135_crisis_index.png").resolve().as_uri(),
    }

    env = Environment(loader=FileSystemLoader(str(ROOT / "templates")), autoescape=True)
    tmpl = env.get_template("aplus.html.j2")
    html_str = tmpl.render(assets=assets)
    TEMP_HTML.write_text(html_str, encoding="utf-8")

    weasyprint.HTML(string=html_str, base_url=str(ROOT / "templates")).write_pdf(str(TEMP_PDF))

    doc = pymupdf.open(str(TEMP_PDF))
    assert len(doc) == len(EXPORTS), f"Expected {len(EXPORTS)} A+ pages, got {len(doc)}"

    print("\n=== Amazon KDP A+ Content Export Report ===")
    all_ok = True
    for idx, fname, (exp_w, exp_h) in EXPORTS:
        page = doc.load_page(idx)
        # Render at 192 DPI (exact 2x of 96 CSS px/in)
        pix = page.get_pixmap(dpi=192, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        if img.size != (exp_w, exp_h):
            img = img.resize((exp_w, exp_h), Image.Resampling.LANCZOS)

        out_path = OUT_DIR / fname
        img.save(out_path, format="PNG", optimize=True)
        size_kb = out_path.stat().st_size / 1024.0
        # If PNG ever approaches Amazon's 2 MB cap, also warn or export clean high-quality JPG
        status = "OK" if size_kb < 1950 else "WARN (>1.95MB)"
        if size_kb >= 2000:
            all_ok = False
        print(f"  [{status}] {fname:<42} {img.size[0]}x{img.size[1]} px | {size_kb:6.1f} KB")

    # Clean up temporary intermediate render files
    TEMP_PDF.unlink(missing_ok=True)
    TEMP_HTML.unlink(missing_ok=True)

    print(f"\nAll Amazon KDP A+ assets saved to: {OUT_DIR.relative_to(ROOT)}/\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
