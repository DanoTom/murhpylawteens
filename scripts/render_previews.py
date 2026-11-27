#!/usr/bin/env python3
"""
render_previews.py — Export Crisp Single-Page & Facing-Spread PNG Previews
Uses PyMuPDF (pymupdf) + Pillow to render realistic editorial proofing spreads (Verso | Recto)
with subtle center gutter fold and clean presentation mat.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw
import pymupdf


def render_page_image(doc: pymupdf.Document, page_idx: int, dpi: int = 180) -> Image.Image:
    page = doc.load_page(page_idx)
    pix = page.get_pixmap(dpi=dpi, alpha=False)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def compose_spread(left_img: Image.Image, right_img: Image.Image, pad: int = 44) -> Image.Image:
    w, h = left_img.size
    canvas = Image.new("RGB", (w * 2 + pad * 2, h + pad * 2), (236, 234, 230))
    canvas.paste(left_img, (pad, pad))
    canvas.paste(right_img, (pad + w, pad))

    draw = ImageDraw.Draw(canvas)
    # Subtle outer page frame
    draw.rectangle([pad - 1, pad - 1, pad + w * 2, pad + h], outline=(185, 182, 178), width=2)
    # Subtle center spine crease shadow
    spine_x = pad + w
    for offset, shade in [(-4, 240), (-3, 232), (-2, 220), (-1, 200), (0, 175), (1, 200), (2, 220), (3, 232), (4, 240)]:
        draw.line([(spine_x + offset, pad), (spine_x + offset, pad + h)], fill=(shade, shade, shade), width=1)
    return canvas


def main() -> int:
    parser = argparse.ArgumentParser(description="Render PDF page and spread PNG previews.")
    parser.add_argument("--pdf", default="output/interior-prototype.pdf", help="Input PDF path")
    parser.add_argument("--out-dir", default="output/previews", help="Output PNG directory")
    parser.add_argument("--dpi", type=int, default=180, help="Preview render DPI")
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(str(pdf_path))
    total = len(doc)

    # Render key standalone recto/single pages + spreads
    singles = [
        (3, "p03_title_page.png"),
        (5, "p05_toc.png"),
        (7, "p07_intro_opener.png"),
        (10, "p10_field_bingo.png"),
        (11, "p11_ch01_opener.png"),
        (26, "p26_ch01_reset_lab.png"),
    ]
    if total >= 136:
        singles.extend([
            (125, "p125_toolkit_opener.png"),
            (134, "p134_support_resources.png"),
            (135, "p135_crisis_index.png"),
            (136, "p136_about_author.png"),
        ])

    for pno, fname in singles:
        if pno <= total:
            img = render_page_image(doc, pno - 1, dpi=args.dpi)
            pad = 36
            mat = Image.new("RGB", (img.width + pad * 2, img.height + pad * 2), (236, 234, 230))
            mat.paste(img, (pad, pad))
            ImageDraw.Draw(mat).rectangle(
                [pad - 1, pad - 1, pad + img.width, pad + img.height],
                outline=(185, 182, 178),
                width=2,
            )
            mat.save(out_dir / fname, optimize=True)
            print(f"  saved single : {out_dir / fname}")

    spreads = [
        (10, 11, "spread_p10_p11_bingo_and_ch01_opener.png"),
        (12, 13, "spread_p12_p13_law01_illustrated.png"),
        (14, 15, "spread_p14_p15_law02_card.png"),
        (18, 19, "spread_p18_p19_law04_illustrated.png"),
        (24, 25, "spread_p24_p25_law07_card.png"),
    ]
    if total >= 136:
        spreads.extend([
            (44, 45, "spread_p44_p45_law15_phantom_wave.png"),
            (76, 77, "spread_p76_p77_law29_double_tap.png"),
            (108, 109, "spread_p108_p109_law43_2am_replay.png"),
            (126, 127, "spread_p126_p127_physical_reset_menu.png"),
            (128, 129, "spread_p128_p129_master_script_bank.png"),
            (130, 131, "spread_p130_p131_write_your_own.png"),
            (132, 133, "spread_p132_p133_closing_letter.png"),
            (134, 135, "spread_p134_p135_resources_and_index.png"),
        ])
    for left_p, right_p, fname in spreads:
        if right_p <= total:
            l_img = render_page_image(doc, left_p - 1, dpi=args.dpi)
            r_img = render_page_image(doc, right_p - 1, dpi=args.dpi)
            spread = compose_spread(l_img, r_img)
            spread.save(out_dir / fname, optimize=True)
            print(f"  saved spread : {out_dir / fname}")

    print(f"\nRendered previews for {total}-page PDF -> {out_dir}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
