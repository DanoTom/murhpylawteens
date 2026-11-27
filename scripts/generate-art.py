#!/usr/bin/env python3
"""
generate-art.py — Automated Gemini Image Batch Generator for Murphy's Law for Teen Girls
Reads /data/illustrations-manifest.json, attaches character_sheet_ref.png (or cover_front.png
for cover_back_spot) as visual reference, generates every missing illustration via the official
Google Gemini API (google-genai), fits cleanly to exact manifest 300+ DPI print dimensions,
normalizes pure B&W ink (#000000 on #FFFFFF), and saves straight to /assets/illustrations/.

Setup (one time):
  pip install google-genai pillow
  export GEMINI_API_KEY="your-google-ai-studio-key"

Usage:
  python3 scripts/generate-art.py --only ch01_opener          # Generate 1 missing pilot asset
  python3 scripts/generate-art.py --only ch01_opener,ch01_spot02,ch01_spot03
  python3 scripts/generate-art.py                             # Generate ALL remaining missing assets
  python3 scripts/generate-art.py --dry-run                   # Preview queue without calling API
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "data/illustrations-manifest.json"
ASSETS_DIR = ROOT / "assets/illustrations"
CHAR_REF_PATH = ASSETS_DIR / "character_sheet_ref.png"
COVER_REF_PATH = ASSETS_DIR / "cover_front.png"
COVER_CREAM_RGB = (0xFA, 0xF2, 0xE7)  # Exact match to cover_front.png ground

# Map manifest aspect ratios to closest native Gemini Image ratios
ASPECT_MAP = {
    "1:1": "1:1",
    "2:3": "2:3",
    "3:2": "3:2",
    "6:5": "4:3",
    "3:1": "16:9",
}


def build_bw_lut(white_clip: int = 236, black_clip: int = 48, gamma: float = 0.88) -> list[int]:
    span = white_clip - black_clip
    lut: list[int] = []
    for val in range(256):
        if val <= black_clip:
            lut.append(0)
        elif val >= white_clip:
            lut.append(255)
        else:
            norm = (val - black_clip) / span
            lut.append(max(0, min(255, int(round((norm ** (1.0 / gamma)) * 255)))))
    return lut


def build_prompt(asset: dict[str, Any], anchors: dict[str, str]) -> str:
    if asset["color_mode"] == "grayscale_pure_bw":
        prefix = (
            "Match the exact recurring 16-year-old teenage girl character design, face, "
            "solid-black wavy shoulder-length hair with claw clip, plain oversized crewneck "
            "sweatshirt, straight-leg jeans, canvas sneakers, and clean black fineliner ink "
            "line weight from the attached reference sheet. "
            + anchors["interior_bw_prefix"]
        )
        return f"{prefix}\n\nScene: {asset['prompt_body']}"
    else:
        prefix = (
            "Match the exact warm cream paper tone (#FAF2E7), deep navy-charcoal ink linework, "
            "and flat matte risograph-gouache spot colors (coral-vermilion, marigold yellow, "
            "muted sage-teal) from the attached cover illustration reference. "
            + anchors["cover_color_prefix"]
        )
        return f"{prefix}\n\nScene: {asset['prompt_body']}"


def fit_and_normalize(raw_img: Image.Image, asset: dict[str, Any], lut: list[int]) -> Image.Image:
    """Trim excess margin, fit proportionally onto exact manifest aspect ratio at ~375 DPI, and clean ink."""
    tw = int(asset["px_width_300dpi"])
    th = int(asset["px_height_300dpi"])
    cw = int(round(tw * 1.25))
    ch = int(round(th * 1.25))

    im = ImageOps.exif_transpose(raw_img).convert("RGB")
    # Shave 2% outer raw border to discard any stray Gemini edge/corner specks before bbox centering
    sw, sh = max(8, int(im.width * 0.02)), max(8, int(im.height * 0.02))
    im = im.crop((sw, sh, im.width - sw, im.height - sh))

    if asset["color_mode"] == "grayscale_pure_bw":
        gray = im.convert("L")
        inv = ImageOps.invert(gray.point(lambda p: 255 if p >= 236 else p))
        # Remove tiny isolated dust specks (<3px) from bbox detection mask only
        from PIL import ImageFilter
        mask_clean = inv.filter(ImageFilter.MinFilter(3))
        bbox = mask_clean.getbbox() or inv.getbbox()
        if bbox:
            pad_b = 4
            bbox = (max(0, bbox[0]-pad_b), max(0, bbox[1]-pad_b), min(im.width, bbox[2]+pad_b), min(im.height, bbox[3]+pad_b))
            im = im.crop(bbox)
        pad_x = int(cw * 0.06)
        pad_y = int(ch * 0.06)
        fitted = ImageOps.contain(im, (cw - 2 * pad_x, ch - 2 * pad_y), Image.Resampling.LANCZOS)
        canvas = Image.new("L", (cw, ch), 255)
        canvas.paste(fitted.convert("L"), ((cw - fitted.width) // 2, (ch - fitted.height) // 2))
        return canvas.point(lut, mode="L")
    else:
        # Color cover spot: trim against corner tone and center onto exact #FAF2E7 cream ground
        bg_sample = im.getpixel((5, 5))
        diff = ImageChops.difference(im, Image.new("RGB", im.size, bg_sample)).convert("L")
        bbox = diff.point(lambda p: 255 if p > 14 else 0).getbbox()
        if bbox:
            im = im.crop(bbox)
        pad = int(min(cw, ch) * 0.08)
        fitted = ImageOps.contain(im, (cw - 2 * pad, ch - 2 * pad), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (cw, ch), COVER_CREAM_RGB)
        canvas.paste(fitted, ((cw - fitted.width) // 2, (ch - fitted.height) // 2))
        return canvas


def extract_image_from_response(response: Any) -> Image.Image | None:
    """Pull the first PIL image returned by google-genai GenerateContentResponse."""
    candidates = getattr(response, "candidates", None) or []
    for cand in candidates:
        content = getattr(cand, "content", None)
        parts = getattr(content, "parts", None) or []
        for part in parts:
            inline = getattr(part, "inline_data", None)
            if inline and getattr(inline, "data", None):
                return Image.open(io.BytesIO(inline.data))
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Batch-generate book illustrations with Gemini Image API.")
    parser.add_argument("--model", default="gemini-2.5-flash-image", help="Gemini image model ID")
    parser.add_argument("--only", default="", help="Comma-separated manifest IDs (e.g. ch01_opener,ch01_spot02)")
    parser.add_argument("--force", action="store_true", help="Regenerate even if target PNG already exists")
    parser.add_argument("--delay", type=float, default=4.0, help="Seconds to wait between API calls")
    parser.add_argument("--max-retries", type=int, default=3, help="Retries per asset on transient/rate errors")
    parser.add_argument("--dry-run", action="store_true", help="Print generation queue without calling API")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    anchors = manifest["style_anchors"]
    only_set = {s.strip() for s in args.only.split(",") if s.strip()}

    queue: list[dict[str, Any]] = []
    for asset in manifest["illustrations"]:
        if only_set and asset["id"] not in only_set:
            continue
        out_path = ASSETS_DIR / asset["filename"]
        if out_path.exists() and not args.force:
            continue
        queue.append(asset)

    print(f"\n=== Gemini Illustration Batch Queue ({len(queue)} asset(s)) ===")
    for a in queue:
        ref_name = COVER_REF_PATH.name if a["id"] == "cover_back_spot" else CHAR_REF_PATH.name
        print(f"  - {a['filename']:<24} ({a['aspect_ratio']} -> {ASPECT_MAP.get(a['aspect_ratio'], '3:2')}) | ref: {ref_name}")

    if not queue:
        print("All requested illustrations already exist in assets/illustrations/! Nothing to generate.\n")
        return 0

    if args.dry_run:
        print("\n[DRY-RUN] No API calls executed.\n")
        return 0

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("\nERROR: Set GEMINI_API_KEY first:\n  export GEMINI_API_KEY=\"your-key-from-aistudio.google.com\"\n", file=sys.stderr)
        return 2

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print("\nERROR: google-genai SDK not installed. Run:\n  pip install google-genai pillow\n", file=sys.stderr)
        return 2

    if not CHAR_REF_PATH.exists():
        print(f"ERROR: Missing character reference at {CHAR_REF_PATH}", file=sys.stderr)
        return 2

    client = genai.Client(api_key=api_key)
    char_ref_img = Image.open(CHAR_REF_PATH)
    cover_ref_img = Image.open(COVER_REF_PATH) if COVER_REF_PATH.exists() else None
    lut = build_bw_lut()

    succeeded = 0
    failed: list[str] = []

    for idx, asset in enumerate(queue, 1):
        prompt = build_prompt(asset, anchors)
        aspect = ASPECT_MAP.get(asset["aspect_ratio"], "3:2")
        ref_img = cover_ref_img if (asset["id"] == "cover_back_spot" and cover_ref_img is not None) else char_ref_img
        out_path = ASSETS_DIR / asset["filename"]

        print(f"\n[{idx}/{len(queue)}] Generating {asset['filename']} (aspect={aspect}, model={args.model})...")
        img_out: Image.Image | None = None

        for attempt in range(1, args.max_retries + 1):
            try:
                response = client.models.generate_content(
                    model=args.model,
                    contents=[prompt, ref_img],
                    config=types.GenerateContentConfig(
                        response_modalities=["IMAGE"],
                        image_config=types.ImageConfig(aspect_ratio=aspect),
                    ),
                )
                img_out = extract_image_from_response(response)
                if img_out is not None:
                    break
                print(f"  Attempt {attempt}: API returned no image payload; retrying...")
            except Exception as exc:
                wait_s = args.delay * (2 ** (attempt - 1))
                print(f"  Attempt {attempt} failed: {exc}")
                if attempt < args.max_retries:
                    print(f"  Waiting {wait_s:.1f}s before retry...")
                    time.sleep(wait_s)

        if img_out is None:
            print(f"  [FAIL] Could not generate {asset['filename']}")
            failed.append(asset["filename"])
            continue

        cleaned = fit_and_normalize(img_out, asset, lut)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cleaned.save(out_path, format="PNG", dpi=(300, 300), optimize=True)
        print(f"  [OK] Saved {out_path.relative_to(ROOT)} ({cleaned.size[0]}x{cleaned.size[1]}px @ 300 DPI)")
        succeeded += 1

        if idx < len(queue):
            time.sleep(args.delay)

    print(f"\n=== Generation Summary: {succeeded} OK | {len(failed)} FAILED ===")
    if failed:
        print("Failed files:", ", ".join(failed))
        return 1
    print("Next steps:")
    print("  python3 scripts/prep-illustrations.py --strict")
    print("  python3 scripts/build.py --full && python3 scripts/build-cover.py")
    print("  python3 scripts/audit_kdp.py --pdf output/interior-kdp-final.pdf --expected-pages 136 --release\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
