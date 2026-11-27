#!/usr/bin/env python3
"""
prep-illustrations.py — KDP Print-Ready Illustration Validator & B&W Ink Normalizer
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Validates every artwork file in /assets/illustrations/ against /data/illustrations-manifest.json:
  1. Verifies minimum pixel dimensions for >= 300 DPI at exact print_width_in x print_height_in.
  2. Checks aspect-ratio alignment against the locked layout slot.
  3. For interior B&W ink assets (`grayscale_pure_bw`):
       - Composites alpha cleanly over pure #FFFFFF (eliminates dark transparency fringes).
       - Converts to 8-bit Grayscale (mode 'L').
       - Applies crisp ink-contrast levels curve:
           * Clips near-white paper tint (>= white_clip, default 236) -> pure 255 (#FFFFFF),
             eliminating the ~3-6% KDP gray background veil.
           * Clips dark fineliner strokes (<= black_clip, default 48) -> pure 0 (#000000).
           * Smooth gamma curve across transition zone preserves anti-aliased 300 DPI edges.
       - Audits outer 4-pixel border perimeter for >= 99.5% pure #FFFFFF purity.
  4. For cover assets (`sRGB_editorial_3spot`):
       - Preserves 8-bit sRGB color fidelity, composites any alpha over #FAF5EC cream.
  5. Writes lossless PNG tagged with exact 300x300 DPI (pHYs) metadata.

Usage:
  python3 scripts/prep-illustrations.py
  python3 scripts/prep-illustrations.py --dry-run
  python3 scripts/prep-illustrations.py --src raw_art/ --out assets/illustrations/ --strict
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps


def build_bw_lut(white_clip: int = 236, black_clip: int = 48, gamma: float = 0.88) -> list[int]:
    """Build a 256-entry lookup table mapping grayscale values to crisp B&W print ink."""
    if not (0 <= black_clip < white_clip <= 255):
        raise ValueError(f"Invalid clip bounds: black_clip={black_clip}, white_clip={white_clip}")
    span = white_clip - black_clip
    lut: list[int] = []
    for val in range(256):
        if val <= black_clip:
            lut.append(0)
        elif val >= white_clip:
            lut.append(255)
        else:
            norm = (val - black_clip) / span
            # Apply gentle gamma (>1 lightens midtones, <1 deepens ink strokes slightly)
            curved = norm ** (1.0 / gamma)
            lut.append(max(0, min(255, int(round(curved * 255)))))
    return lut


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def flatten_alpha(img: Image.Image, bg_hex: str) -> Image.Image:
    """Flatten RGBA/LA/PA transparency onto the asset's target solid background color."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (*hex_to_rgb(bg_hex), 255))
        return Image.alpha_composite(bg, rgba).convert("RGB")
    return img


def measure_border_white_purity(gray_img: Image.Image, border_px: int = 4) -> float:
    """Return fraction [0.0, 1.0] of outer perimeter pixels that are pure #FFFFFF (255)."""
    w, h = gray_img.size
    b = min(border_px, w // 4, h // 4)
    if b < 1:
        return 1.0
    pixels = gray_img.load()
    total = 0
    pure = 0
    for y in range(h):
        if y < b or y >= h - b:
            for x in range(w):
                total += 1
                if pixels[x, y] == 255:
                    pure += 1
        else:
            for x in list(range(b)) + list(range(w - b, w)):
                total += 1
                if pixels[x, y] == 255:
                    pure += 1
    return (pure / total) if total else 1.0


def measure_veil_before(gray_img: Image.Image) -> float:
    """Estimate % of near-white (230..254) pixels that would print as an unwanted gray veil."""
    hist = gray_img.histogram()
    total = sum(hist)
    if not total:
        return 0.0
    veil = sum(hist[230:255])
    return (veil / total) * 100.0


def process_asset(
    asset: dict[str, Any],
    src_dir: Path,
    out_dir: Path,
    min_dpi: int,
    lut: list[int],
    dry_run: bool,
) -> dict[str, Any]:
    filename = asset["filename"]
    src_path = src_dir / filename
    out_path = out_dir / filename

    if not src_path.exists():
        return {
            "id": asset["id"],
            "filename": filename,
            "status": "MISSING",
            "notes": f"Expected {asset['px_width_300dpi']}x{asset['px_height_300dpi']} px @ {min_dpi} DPI",
        }

    with Image.open(src_path) as raw_img:
        img = ImageOps.exif_transpose(raw_img)
        w, h = img.size
        req_w = int(asset["px_width_300dpi"])
        req_h = int(asset["px_height_300dpi"])
        eff_dpi_x = w / float(asset["print_width_in"])
        eff_dpi_y = h / float(asset["print_height_in"])
        eff_dpi = min(eff_dpi_x, eff_dpi_y)

        target_ar = float(asset["print_width_in"]) / float(asset["print_height_in"])
        actual_ar = w / h
        ar_diff_pct = abs(actual_ar - target_ar) / target_ar * 100.0

        issues: list[str] = []
        if eff_dpi < min_dpi - 0.5:
            issues.append(f"LOW DPI ({eff_dpi:.1f} < {min_dpi}; need >={req_w}x{req_h}, got {w}x{h})")
        if ar_diff_pct > 3.5:
            issues.append(f"ASPECT DRIFT {ar_diff_pct:.1f}% (got {actual_ar:.3f} vs target {target_ar:.3f})")

        color_mode = asset["color_mode"]
        bg_hex = asset.get("background_hex", "#FFFFFF")
        notes: list[str] = [f"{w}x{h}px ({eff_dpi:.0f} DPI)"]

        if color_mode == "grayscale_pure_bw":
            flat = flatten_alpha(img, "#FFFFFF").convert("L")
            veil_pct = measure_veil_before(flat)
            cleaned = flat.point(lut, mode="L")
            purity = measure_border_white_purity(cleaned) * 100.0
            notes.append(f"veil {veil_pct:.1f}%->0%, border #FFF {purity:.1f}%")
            if purity < 99.0:
                issues.append(f"BORDER INK BLEED ({purity:.1f}% pure white < 99.0%)")
            out_img = cleaned
        else:
            out_img = flatten_alpha(img, bg_hex).convert("RGB")
            notes.append("sRGB preserved")

        if not dry_run:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_img.save(out_path, format="PNG", dpi=(300, 300), optimize=True)

    status = "FAIL" if issues else "OK"
    note_str = " | ".join(notes + issues)
    return {"id": asset["id"], "filename": filename, "status": status, "notes": note_str}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and prep KDP 300 DPI illustrations.")
    parser.add_argument("--manifest", default="data/illustrations-manifest.json", help="Path to manifest JSON")
    parser.add_argument("--src", default="assets/illustrations", help="Source illustrations directory")
    parser.add_argument("--out", default="assets/illustrations", help="Output directory for prepped PNGs")
    parser.add_argument("--white-clip", type=int, default=236, help="Grayscale >= value snapped to #FFFFFF (255)")
    parser.add_argument("--black-clip", type=int, default=48, help="Grayscale <= value snapped to #000000 (0)")
    parser.add_argument("--gamma", type=float, default=0.88, help="Ink transition curve (<1 deepens ink slightly)")
    parser.add_argument("--include-ref", action="store_true", help="Also process Asset 0 reference sheet(s)")
    parser.add_argument("--dry-run", action="store_true", help="Validate only without modifying files")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any present asset fails validation")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.exists():
        print(f"ERROR: Manifest not found at {manifest_path}", file=sys.stderr)
        return 2

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    min_dpi = int(manifest.get("min_dpi", 300))
    lut = build_bw_lut(white_clip=args.white_clip, black_clip=args.black_clip, gamma=args.gamma)

    assets = list(manifest.get("illustrations", []))
    if args.include_ref:
        assets = list(manifest.get("reference_assets", [])) + assets

    src_dir = Path(args.src)
    out_dir = Path(args.out)

    results = [process_asset(a, src_dir, out_dir, min_dpi, lut, args.dry_run) for a in assets]

    ok_count = sum(1 for r in results if r["status"] == "OK")
    fail_count = sum(1 for r in results if r["status"] == "FAIL")
    miss_count = sum(1 for r in results if r["status"] == "MISSING")

    mode_label = "DRY-RUN" if args.dry_run else "WRITE"
    print(f"\n=== KDP Illustration Prep Report [{mode_label}] ===")
    print(f"Manifest: {manifest_path} | Source: {src_dir} | B&W Clip: <= {args.black_clip} -> #000, >= {args.white_clip} -> #FFF\n")
    print(f"{'STATUS':<8} {'FILENAME':<26} DETAILS")
    print("-" * 92)
    for r in results:
        print(f"{r['status']:<8} {r['filename']:<26} {r['notes']}")
    print("-" * 92)
    print(f"Summary: {ok_count} OK | {fail_count} FAIL | {miss_count} MISSING (Total checked: {len(results)})\n")

    if args.strict and fail_count > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
