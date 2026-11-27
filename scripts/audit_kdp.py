#!/usr/bin/env python3
"""
audit_kdp.py — Automated KDP Print-Ready PDF Preflight Auditor
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Checks:
  1. Exact 6.00 x 9.00 in trim geometry (432.0 x 648.0 pt +/- 0.5 pt) on every page.
  2. Expected exact page count (26 in prototype mode; 136 in full release mode).
  3. Recto (odd-page) parity for key openers (Intro p. 7, Ch 1 p. 11, etc.).
  4. Zero accidental blank pages.
  5. 100% embedded fonts (zero unembedded fallback fonts).
  6. Safe-margin / gutter intrusion check across every text block.
  7. Effective >= 300 DPI check on every embedded raster image (and zero placeholders in --release mode).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
import pymupdf


EXPECTED_W_PT = 6.0 * 72.0   # 432.0 pt
EXPECTED_H_PT = 9.0 * 72.0   # 648.0 pt


def main() -> int:
    parser = argparse.ArgumentParser(description="Run KDP print preflight audit on compiled PDF.")
    parser.add_argument("--pdf", default="output/interior-prototype.pdf", help="PDF path to audit")
    parser.add_argument("--expected-pages", type=int, default=26, help="Expected exact page count")
    parser.add_argument("--release", action="store_true", help="Strict release gate (fail if any placeholder remains)")
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        print(f"FAIL: PDF not found: {pdf_path}", file=sys.stderr)
        return 2

    doc = pymupdf.open(str(pdf_path))
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Exact page count
    n_pages = len(doc)
    if n_pages != args.expected_pages:
        errors.append(f"Page count mismatch: expected {args.expected_pages}, got {n_pages}")

    # 2. Per-page geometry, blanks, margin safety, placeholders, em-dashes & image DPI
    placeholder_pages: list[int] = []
    em_dash_pages: list[int] = []
    em_dash_total = 0
    unembedded_fonts: set[str] = set()
    embedded_fonts: set[str] = set()
    embedded_image_count = 0

    for idx in range(n_pages):
        pno = idx + 1
        page = doc.load_page(idx)
        rect = page.rect

        # Geometry check
        if abs(rect.width - EXPECTED_W_PT) > 0.5 or abs(rect.height - EXPECTED_H_PT) > 0.5:
            errors.append(f"p.{pno}: Wrong trim size {rect.width:.1f}x{rect.height:.1f}pt (expected 432x648pt)")

        text = page.get_text("text").strip()
        images = page.get_images(full=True)

        # Em-dash hygiene audit
        em_cnt = text.count("\u2014")
        if em_cnt > 0:
            em_dash_total += em_cnt
            em_dash_pages.append(pno)
            errors.append(f"p.{pno}: Found {em_cnt} em-dash(es) (—) — zero em-dashes required!")

        # Blank page check
        if not text and not images:
            errors.append(f"p.{pno}: Accidental completely blank page detected!")

        # Placeholder check
        if "EXTERNAL ART SLOT" in text:
            placeholder_pages.append(pno)
            if args.release:
                errors.append(f"p.{pno}: Placeholder still present in --release mode!")

        # Font embedding check
        for f in page.get_fonts(full=True):
            fname = f[3] or "unnamed"
            # Subsetted embedded fonts typically carry ABCDEF+ prefix; also check xref/type
            if "+" in fname:
                embedded_fonts.add(fname.split("+", 1)[1])
            else:
                # Some PDFs embed full font without subset tag; inspect font buffer
                try:
                    buf = doc.extract_font(f[0])[3]
                    if buf:
                        embedded_fonts.add(fname)
                    else:
                        unembedded_fonts.add(fname)
                except Exception:
                    unembedded_fonts.add(fname)

        # Margin / safe-area intrusion check (KDP minimum safe area + running head allowance)
        # Verso (even): left outside >= 0.50 in, right gutter >= 0.65 in
        # Recto (odd): left gutter >= 0.65 in, right outside >= 0.50 in
        min_left_pt = (0.68 * 72.0) if (pno % 2 == 1) else (0.55 * 72.0)
        max_right_pt = EXPECTED_W_PT - ((0.55 * 72.0) if (pno % 2 == 1) else (0.68 * 72.0))
        min_top_pt = 0.30 * 72.0
        max_bottom_pt = EXPECTED_H_PT - (0.30 * 72.0)

        for block in page.get_text("blocks"):
            x0, y0, x1, y1, btxt = block[0], block[1], block[2], block[3], block[4].strip()
            if not btxt:
                continue
            if x0 < min_left_pt - 1.5 or x1 > max_right_pt + 1.5:
                warnings.append(f"p.{pno}: Horizontal margin near edge ({x0:.1f}..{x1:.1f}pt) on '{btxt[:30]}'")
            if y0 < min_top_pt or y1 > max_bottom_pt:
                errors.append(f"p.{pno}: Vertical overflow outside safe zone ({y0:.1f}..{y1:.1f}pt) on '{btxt[:35]}'")

        # Embedded image effective DPI audit
        for img_info in page.get_image_info(xrefs=True):
            embedded_image_count += 1
            bbox = img_info["bbox"]
            placed_w_in = (bbox[2] - bbox[0]) / 72.0
            placed_h_in = (bbox[3] - bbox[1]) / 72.0
            px_w = img_info["width"]
            px_h = img_info["height"]
            if placed_w_in > 0 and placed_h_in > 0:
                eff_dpi = min(px_w / placed_w_in, px_h / placed_h_in)
                if eff_dpi < 299.0:
                    errors.append(f"p.{pno}: Embedded image below 300 DPI ({eff_dpi:.1f} DPI, {px_w}x{px_h}px)")

    # 3. Recto parity check for key sections
    key_markers = [
        (7, "Welcome to Murphy's Universe"),
        (10, "Field Bingo"),
        (11, "School, Deadlines & Classroom Disasters"),
        (12, "LAW 01"),
        (13, "THE PLOT-TWIST RESET"),
        (26, "The Classroom Disaster Triage Card"),
    ]
    if args.expected_pages >= 136:
        key_markers.extend([
            (27, "Friendships, Group Chats & Social Static"),
            (42, "The Group Chat & Friendship Boundary Matrix"),
            (43, "Crushes, Awkwardness & Hallway Physics"),
            (58, "The 10-Second Awkwardness Recovery Card"),
            (59, "Family, Curfews & Household Drama"),
            (74, "The Parent-Translation Phrasebook"),
            (75, "Phones, Social Media & Digital Chaos"),
            (90, "The Digital Spiral Circuit Breaker"),
            (91, "Bodies, Periods, Outfits & Bad Hair Days"),
            (106, "The Locker & Backpack Emergency Kit Checklist"),
            (107, "Overthinking, Panic & 2 A.M. Brain Spirals"),
            (122, "LAW 50"),
            (124, "The 2 A.M. Brain Dump & Reality Anchor"),
            (125, "The Pocket Emergency Toolkit"),
            (132, "You Don't Need a Perfect Tuesday"),
            (134, "When It's Bigger Than a Bad Tuesday"),
            (135, "Quick-Find Crisis Index"),
            (136, "Emily J. Winters"),
        ])
    for expected_p, marker in key_markers:
        if expected_p <= n_pages:
            ptxt = " ".join(doc.load_page(expected_p - 1).get_text("text").split()).replace("\u2019", "'")
            if marker not in ptxt:
                errors.append(f"Parity/Pagination drift: expected '{marker}' on p.{expected_p}")

    if unembedded_fonts:
        errors.append(f"Unembedded fonts detected: {sorted(unembedded_fonts)}")

    print(f"\n=== KDP Print Preflight Audit [{pdf_path}] ===")
    print(f"  Pages            : {n_pages} (expected {args.expected_pages})")
    print(f"  Trim Size        : 6.00 x 9.00 in (432 x 648 pt)")
    print(f"  Embedded Fonts   : {len(embedded_fonts)} ({', '.join(sorted(embedded_fonts))})")
    print(f"  Live Images      : {embedded_image_count} | Placeholder Pages: {len(placeholder_pages)} {placeholder_pages}")
    print(f"  Em-dashes        : {em_dash_total} (pages: {em_dash_pages})")
    print(f"  Warnings         : {len(warnings)}")
    for w in warnings:
        print(f"    [WARN] {w}")
    print(f"  Errors           : {len(errors)}")
    for e in errors:
        print(f"    [FAIL] {e}")

    if errors:
        print("\nRESULT: AUDIT FAILED\n")
        return 1
    print("\nRESULT: KDP PREFLIGHT PASSED!\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
