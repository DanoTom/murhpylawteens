#!/usr/bin/env python3
"""
build-tiktok-carousels.py — Automated 3-Slide BookTok Carousel Generator (1080 x 1920 px)
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Implements the high-converting 3-slide organic BookTok/KDP formula:
  Slide 1 (01_hook.png)   : Emotional / relatable hook over authentic aesthetic photo backdrop
  Slide 2 (02_cover.png)  : Realistic 3D paperback cover mockup (from vector KDP cover PDF) as the natural fix
  Slide 3 (03_inside.png) : Razor-sharp actual interior page from output/interior-kdp-final.pdf

All layouts respect strict TikTok 9:16 UI safe zones:
  - Top bar safe margin    : >= 200 px
  - Bottom caption margin  : <= 1510 px
  - Right icon-rail margin : main text <= 840 px centered/slightly-left so likes/bookmarks never overlap

Outputs:
  output/tiktok/post_01/01_hook.png, 02_cover.png, 03_inside.png ...
  output/tiktok/TIKTOK-CAPTIONS-AND-PLAN.md
  output/tiktok/pilot_contact_sheet.png
"""

from __future__ import annotations

import argparse
import json
import textwrap
from pathlib import Path
from typing import Any

import pymupdf
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_ROOT = ROOT / "output/tiktok"
BGS_DIR = ROOT / "assets/tiktok_bgs"
FONTS_DIR = ROOT / "assets/fonts"
INTERIOR_PDF = ROOT / "output/interior-kdp-final.pdf"
COVER_PDF = ROOT / "output/cover-kdp-wrap.pdf"

W, H = 1080, 1920


def load_font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONTS_DIR / filename
    return ImageFont.truetype(str(path), size=size)


def cover_crop(img: Image.Image, target_w: int = W, target_h: int = H) -> Image.Image:
    """Scale and center-crop image cleanly to fill exact target dimensions."""
    src_ratio = img.width / img.height
    tgt_ratio = target_w / target_h
    if src_ratio > tgt_ratio:
        new_h = target_h
        new_w = int(round(new_h * src_ratio))
    else:
        new_w = target_w
        new_h = int(round(new_w / src_ratio))
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def apply_vertical_scrim(
    base: Image.Image,
    top_alpha: int = 110,
    mid_alpha: int = 135,
    bot_alpha: int = 120,
    tint: tuple[int, int, int] = (14, 16, 26),
) -> Image.Image:
    """Apply smooth vertical darkening gradient scrim so white/cream TikTok text pops cleanly."""
    strip = Image.new("RGBA", (1, H), (0, 0, 0, 0))
    px = strip.load()
    r, g, b = tint
    for y in range(H):
        t = y / (H - 1)
        if t < 0.5:
            a = int(top_alpha + (mid_alpha - top_alpha) * (t / 0.5))
        else:
            a = int(mid_alpha + (bot_alpha - mid_alpha) * ((t - 0.5) / 0.5))
        px[0, y] = (r, g, b, a)
    overlay = strip.resize((W, H), Image.Resampling.NEAREST)
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    """Balanced word wrapper that keeps line lengths visually even and prevents 1-word orphans."""
    words = text.split()
    if not words:
        return []

    def greedy(limit: int) -> list[str]:
        out: list[str] = []
        cur = ""
        for w in words:
            trial = f"{cur} {w}".strip()
            bbox = draw.textbbox((0, 0), trial, font=font)
            if (bbox[2] - bbox[0]) <= limit or not cur:
                cur = trial
            else:
                out.append(cur)
                cur = w
        if cur:
            out.append(cur)
        return out

    base_lines = greedy(max_w)
    if len(base_lines) <= 1:
        return base_lines

    # Shrink limit gradually while preserving exact same line count to balance line widths cleanly
    target_n = len(base_lines)
    best = base_lines
    best_spread = max(draw.textbbox((0, 0), l, font=font)[2] for l in best) - min(
        draw.textbbox((0, 0), l, font=font)[2] for l in best
    )
    for pct in range(95, 62, -3):
        cand = greedy(int(max_w * pct / 100))
        if len(cand) == target_n:
            widths = [draw.textbbox((0, 0), l, font=font)[2] - draw.textbbox((0, 0), l, font=font)[0] for l in cand]
            spread = max(widths) - min(widths)
            # Prefer no 1-word last line
            last_words = len(cand[-1].split())
            best_last_words = len(best[-1].split())
            if (last_words > 1 and best_last_words == 1) or (
                (last_words > 1) == (best_last_words > 1) and spread < best_spread
            ):
                best = cand
                best_spread = spread
    return best


def draw_text_with_shadow(
    img: Image.Image,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int] = (255, 255, 255, 255),
    shadow_alpha: int = 185,
    shadow_offset: tuple[int, int] = (0, 4),
    shadow_blur: int = 10,
    anchor: str = "mm",
) -> None:
    probe = ImageDraw.Draw(img)
    bx0, by0, bx1, by1 = probe.textbbox(xy, text, font=font, anchor=anchor)
    pad = shadow_blur * 3 + max(abs(shadow_offset[0]), abs(shadow_offset[1])) + 6
    x0 = max(0, bx0 - pad)
    y0 = max(0, by0 - pad)
    x1 = min(img.width, bx1 + pad)
    y1 = min(img.height, by1 + pad)
    patch = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(patch)
    lx, ly = xy[0] - x0, xy[1] - y0
    d.text((lx + shadow_offset[0], ly + shadow_offset[1]), text, font=font, fill=(10, 12, 20, shadow_alpha), anchor=anchor)
    patch = patch.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
    ImageDraw.Draw(patch).text((lx, ly), text, font=font, fill=fill, anchor=anchor)
    img.alpha_composite(patch, (x0, y0))


def draw_native_tiktok_pills(
    img: Image.Image,
    lines: list[str],
    center_x: int,
    start_y: int,
    font: ImageFont.FreeTypeFont,
    pill_bg: tuple[int, int, int, int] = (252, 249, 244, 242),
    text_fill: tuple[int, int, int, int] = (22, 26, 44, 255),
    pad_x: int = 26,
    pad_y: int = 14,
    line_gap: int = 10,
    radius: int = 18,
) -> int:
    """Draw iconic native TikTok rounded white highlight-pill lines."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = start_y
    ascent, descent = font.getmetrics()
    line_h = ascent + descent
    for line in lines:
        bbox = d.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x0 = center_x - tw // 2 - pad_x
        x1 = center_x + tw // 2 + pad_x
        y0 = y
        y1 = y + line_h + pad_y * 2
        # Subtle shadow under pill
        d.rounded_rectangle([x0 + 2, y0 + 5, x1 + 2, y1 + 5], radius=radius, fill=(10, 12, 22, 55))
        d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=pill_bg)
        d.text((center_x, (y0 + y1) // 2 - 2), line, font=font, fill=text_fill, anchor="mm")
        y = y1 + line_gap
    img.alpha_composite(layer)
    return y


def extract_front_cover_hi_res() -> Image.Image:
    """Render razor-sharp 6x9 front cover directly from vector output/cover-kdp-wrap.pdf."""
    doc = pymupdf.open(str(COVER_PDF))
    page = doc[0]
    # Exact front trim: x = 6.431..12.431 in, y = 0.125..9.125 in
    clip = pymupdf.Rect(6.431 * 72.0, 0.125 * 72.0, 12.431 * 72.0, 9.125 * 72.0)
    pix = page.get_pixmap(dpi=240, clip=clip, alpha=False)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def build_realistic_book_mockup(front_cover: Image.Image, book_w: int = 580, angle: float = -1.4) -> Image.Image:
    """
    Composite a tactile physical paperback mockup with:
      - Subtle spine-hinge light & crease along left edge
      - 12px stacked warm off-white page block peeking on right & bottom
      - Realistic layered contact + ambient drop shadows
      - Slight organic tilt angle
    Returns RGBA image cleanly padded for pasting onto a cozy table/bed backdrop.
    """
    book_h = int(round(book_w * 1.5))  # exact 6x9 aspect
    cov = front_cover.resize((book_w, book_h), Image.Resampling.LANCZOS).convert("RGBA")

    # Add realistic paperback spine crease & gentle surface sheen
    sheen = Image.new("RGBA", (book_w, book_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    # Soft left-edge curl darkening + bright crease ridge
    for x in range(28):
        if x < 6:
            a = int(52 * (1 - x / 6))
            sd.line([(x, 0), (x, book_h)], fill=(18, 20, 32, a))
        elif 13 <= x <= 16:
            sd.line([(x, 0), (x, book_h)], fill=(18, 20, 32, 34))
        elif 17 <= x <= 20:
            sd.line([(x, 0), (x, book_h)], fill=(255, 255, 255, 38))
    # Subtle matte paper border hairline
    sd.rectangle([0, 0, book_w - 1, book_h - 1], outline=(30, 30, 38, 45), width=1)
    cov = Image.alpha_composite(cov, sheen)

    # Assemble book + 3D page edge block
    edge_r = 14
    edge_b = 9
    pad = 90
    cw = book_w + edge_r + pad * 2
    ch = book_h + edge_b + pad * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # Multi-layer drop shadow
    shadow1 = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d_s1 = ImageDraw.Draw(shadow1)
    d_s1.rounded_rectangle(
        [pad + 18, pad + 26, pad + book_w + edge_r + 18, pad + book_h + edge_b + 26],
        radius=8,
        fill=(18, 16, 14, 118),
    )
    shadow1 = shadow1.filter(ImageFilter.GaussianBlur(radius=26))
    canvas.alpha_composite(shadow1)

    shadow2 = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d_s2 = ImageDraw.Draw(shadow2)
    d_s2.rounded_rectangle(
        [pad + 6, pad + 10, pad + book_w + edge_r + 6, pad + book_h + edge_b + 10],
        radius=4,
        fill=(22, 18, 15, 95),
    )
    shadow2 = shadow2.filter(ImageFilter.GaussianBlur(radius=8))
    canvas.alpha_composite(shadow2)

    # Stacked pages (right + bottom thickness)
    pages_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pages_layer)
    # Right edge trapezoid
    pd.polygon(
        [
            (pad + book_w, pad + 5),
            (pad + book_w + edge_r, pad + 12),
            (pad + book_w + edge_r, pad + book_h + edge_b - 2),
            (pad + book_w, pad + book_h),
        ],
        fill=(244, 240, 232, 255),
    )
    # Faint horizontal/vertical paper leaf striations on right edge
    for dx in range(3, edge_r, 3):
        pd.line(
            [(pad + book_w + dx, pad + 7 + dx // 2), (pad + book_w + dx, pad + book_h + dx // 2)],
            fill=(206, 200, 190, 175),
            width=1,
        )
    # Bottom edge
    pd.polygon(
        [
            (pad + 5, pad + book_h),
            (pad + book_w, pad + book_h),
            (pad + book_w + edge_r, pad + book_h + edge_b - 2),
            (pad + 12, pad + book_h + edge_b - 2),
        ],
        fill=(228, 222, 212, 255),
    )
    pd.line(
        [(pad + book_w, pad + 5), (pad + book_w, pad + book_h)],
        fill=(180, 174, 166, 210),
        width=1,
    )
    canvas.alpha_composite(pages_layer)

    # Paste front cover on top
    canvas.alpha_composite(cov, (pad, pad))

    if abs(angle) > 0.05:
        canvas = canvas.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    return canvas


def extract_interior_page_card(pdf_doc: pymupdf.Document, page_number: int, card_w: int = 850) -> Image.Image:
    """
    Render an actual interior page at high DPI, trim just slight outer blank margin
    so the real typography + B&W ink art read effortlessly on a 6-inch mobile screen,
    and frame it as a crisp physical book page with soft spine shading and drop shadow.
    """
    page = pdf_doc[page_number - 1]
    # Trim 0.25 in off top/bottom/outer blank paper while retaining clean readable page margins
    r = page.rect  # 432 x 648 pt (6 x 9 in)
    clip = pymupdf.Rect(r.x0 + 18, r.y0 + 16, r.x1 - 18, r.y1 - 24)
    pix = page.get_pixmap(dpi=250, clip=clip, alpha=False)
    pg_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    card_h = int(round(card_w * (pg_img.height / pg_img.width)))
    pg_resized = pg_img.resize((card_w, card_h), Image.Resampling.LANCZOS).convert("RGBA")

    # Warm very subtle paper tone + faint inner-gutter shading on left side (looks like real opened book page!)
    gutter = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gutter)
    for x in range(38):
        a = int(34 * ((1 - x / 38) ** 2))
        gd.line([(x, 0), (x, card_h)], fill=(40, 34, 28, a))
    # Subtle warm paper tint overlay (very faint, preserves razor-sharp black ink)
    gd.rectangle([0, 0, card_w - 1, card_h - 1], fill=(252, 248, 240, 26), outline=(190, 184, 174, 160), width=2)
    pg_resized = Image.alpha_composite(pg_resized, gutter)

    # Rounded corner mask (very subtle 12px paper corner)
    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card_w, card_h], radius=14, fill=255)
    pg_rounded = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    pg_rounded.paste(pg_resized, (0, 0), mask)

    # Drop shadow wrapper
    pad = 44
    out = Image.new("RGBA", (card_w + pad * 2, card_h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [pad + 6, pad + 16, pad + card_w + 6, pad + card_h + 16],
        radius=16,
        fill=(12, 12, 16, 130),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(radius=22))
    out.alpha_composite(sh)
    out.alpha_composite(pg_rounded, (pad, pad))
    return out


def render_slide_1(post: dict[str, Any]) -> Image.Image:
    """Slide 1: Emotional / Relatable Hook on authentic BookTok backdrop."""
    bg = cover_crop(Image.open(BGS_DIR / post["slide1_bg"]).convert("RGB"))
    scrim_top, scrim_mid, scrim_bot = post.get("slide1_scrim", (105, 145, 115))
    canvas = apply_vertical_scrim(bg, scrim_top, scrim_mid, scrim_bot).convert("RGBA")

    f_eyebrow = load_font("PlusJakartaSans-600-normal.ttf", 28)
    f_hook = load_font("PlusJakartaSans-700-normal.ttf", 56 if post["slide1_style"] == "clean" else 48)
    f_swipe = load_font("PlusJakartaSans-600-normal.ttf", 28)

    # Slight left bias (cx=520 instead of 540) to stay effortlessly clear of TikTok's right icon column
    cx = 520
    draw_probe = ImageDraw.Draw(canvas)
    lines = wrap_lines(draw_probe, post["hook_text"], f_hook, max_w=790 if post["slide1_style"] == "clean" else 740)

    if post["slide1_style"] == "pill":
        block_h = len(lines) * 94
        start_y = 845 - block_h // 2
        if post.get("hook_tag"):
            # Subtle translucent dark pill tag above
            tag = post["hook_tag"]
            tb = draw_probe.textbbox((0, 0), tag, font=f_eyebrow)
            tw = tb[2] - tb[0]
            tag_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            td = ImageDraw.Draw(tag_layer)
            td.rounded_rectangle(
                [cx - tw // 2 - 22, start_y - 78, cx + tw // 2 + 22, start_y - 24],
                radius=26,
                fill=(18, 22, 36, 175),
            )
            td.text((cx, start_y - 52), tag, font=f_eyebrow, fill=(250, 245, 236, 245), anchor="mm")
            canvas.alpha_composite(tag_layer)
        draw_native_tiktok_pills(canvas, lines, center_x=cx, start_y=start_y, font=f_hook)
    else:
        line_h = 74
        block_h = len(lines) * line_h
        start_y = 850 - block_h // 2
        if post.get("hook_tag"):
            tag = post["hook_tag"]
            tb = draw_probe.textbbox((0, 0), tag, font=f_eyebrow)
            tw = tb[2] - tb[0]
            tag_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            td = ImageDraw.Draw(tag_layer)
            td.rounded_rectangle(
                [cx - tw // 2 - 24, start_y - 98, cx + tw // 2 + 24, start_y - 42],
                radius=28,
                fill=(255, 255, 255, 42),
                outline=(255, 255, 255, 115),
                width=2,
            )
            td.text((cx, start_y - 71), tag, font=f_eyebrow, fill=(255, 252, 245, 248), anchor="mm")
            canvas.alpha_composite(tag_layer)
        for idx, line in enumerate(lines):
            draw_text_with_shadow(
                canvas,
                (cx, start_y + idx * line_h + 26),
                line,
                font=f_hook,
                fill=(255, 255, 255, 255),
                shadow_alpha=215,
                shadow_offset=(0, 5),
                shadow_blur=14,
                anchor="mm",
            )

    # Clean native swipe cue inside safe zone (y = 1435)
    draw_text_with_shadow(
        canvas,
        (cx, 1435),
        "swipe  →",
        font=f_swipe,
        fill=(255, 252, 245, 225),
        shadow_alpha=180,
        shadow_offset=(0, 3),
        shadow_blur=8,
        anchor="mm",
    )
    return canvas.convert("RGB")


def render_slide_2(post: dict[str, Any], front_cover: Image.Image) -> Image.Image:
    """Slide 2: Realistic physical paperback mockup on cozy backdrop + natural friend recommendation."""
    bg = cover_crop(Image.open(BGS_DIR / post["slide2_bg"]).convert("RGB"))
    # Gentle depth-of-field blur on backdrop so physical book pops crisply
    bg = bg.filter(ImageFilter.GaussianBlur(radius=2.2))
    bg = ImageEnhance.Brightness(bg).enhance(0.92)
    canvas = apply_vertical_scrim(bg, top_alpha=145, mid_alpha=45, bot_alpha=115).convert("RGBA")

    cx = 520
    f_rec = load_font("PlusJakartaSans-700-normal.ttf", 41)
    f_sub = load_font("PlusJakartaSans-600-normal.ttf", 27)

    probe = ImageDraw.Draw(canvas)
    rec_lines = wrap_lines(probe, post["cover_text"], f_rec, max_w=820)

    # Top recommendation copy cleanly placed in safe zone y = 225..395
    if post.get("slide2_pill", False):
        draw_native_tiktok_pills(
            canvas,
            rec_lines,
            center_x=cx,
            start_y=232,
            font=f_rec,
            pill_bg=(252, 249, 244, 244),
            text_fill=(24, 28, 46, 255),
            pad_x=22,
            pad_y=11,
            line_gap=8,
            radius=16,
        )
    else:
        y_base = 262 if len(rec_lines) == 2 else 238
        for idx, line in enumerate(rec_lines):
            draw_text_with_shadow(
                canvas,
                (cx, y_base + idx * 54),
                line,
                font=f_rec,
                fill=(255, 255, 255, 255),
                shadow_alpha=210,
                shadow_offset=(0, 4),
                shadow_blur=12,
                anchor="mm",
            )

    # Physical 3D Paperback Mockup centered at y = 915 (occupies ~435..1395)
    mockup = build_realistic_book_mockup(front_cover, book_w=565, angle=post.get("cover_angle", -1.3))
    mx = cx - mockup.width // 2
    my = 915 - mockup.height // 2
    canvas.alpha_composite(mockup, (mx, my))

    # Subtle swipe-to-inside cue at y = 1445 (well above TikTok caption bar)
    cta = f"swipe to read page {post['inside_page']} inside  →"
    draw_text_with_shadow(
        canvas,
        (cx, 1448),
        cta,
        font=f_sub,
        fill=(255, 252, 245, 235),
        shadow_alpha=200,
        shadow_offset=(0, 3),
        shadow_blur=9,
        anchor="mm",
    )
    return canvas.convert("RGB")


def render_slide_3(post: dict[str, Any], pdf_doc: pymupdf.Document) -> Image.Image:
    """Slide 3: Razor-sharp actual page from interior-kdp-final.pdf + high-retention callout."""
    bg = cover_crop(Image.open(BGS_DIR / post["slide2_bg"]).convert("RGB"))
    bg = bg.filter(ImageFilter.GaussianBlur(radius=16))
    bg = ImageEnhance.Brightness(bg).enhance(0.76)
    canvas = apply_vertical_scrim(bg, top_alpha=145, mid_alpha=105, bot_alpha=155).convert("RGBA")

    cx = 520
    f_mono = load_font("IBMPlexMono-500-normal.ttf", 24)
    f_head = load_font("PlusJakartaSans-700-normal.ttf", 32)
    f_foot = load_font("PlusJakartaSans-600-normal.ttf", 26)

    # Top context badge + retention prompt (y = 195..290)
    meta_txt = f"{post['law_badge']}  ·  PAGE {post['inside_page']}"
    draw_text_with_shadow(
        canvas,
        (cx, 206),
        meta_txt,
        font=f_mono,
        fill=(248, 224, 178, 245),
        shadow_alpha=190,
        shadow_offset=(0, 2),
        shadow_blur=6,
        anchor="mm",
    )
    draw_text_with_shadow(
        canvas,
        (cx, 256),
        post["inside_callout"],
        font=f_head,
        fill=(255, 255, 255, 255),
        shadow_alpha=200,
        shadow_offset=(0, 3),
        shadow_blur=10,
        anchor="mm",
    )

    # Actual Interior Book Page Card (centered in y = 305..1420 -> max height 1110px -> width ~760px)
    page_card = extract_interior_page_card(pdf_doc, post["inside_page"], card_w=760)
    # Constrain height cleanly to <= 1190px (including 88px shadow pad) so bottom sits neatly above y=1440
    if page_card.height > 1190:
        scale = 1190 / page_card.height
        page_card = page_card.resize(
            (int(round(page_card.width * scale)), int(round(page_card.height * scale))),
            Image.Resampling.LANCZOS,
        )
    px = cx - page_card.width // 2
    py = 865 - page_card.height // 2
    canvas.alpha_composite(page_card, (px, py))

    # Subtle bottom title reminder (per Dave & Danny: NO link needed, exact searchable title!)
    draw_text_with_shadow(
        canvas,
        (cx, 1468),
        "Book: Murphy\u2019s Law for Teen Girls  ·  on Amazon",
        font=f_foot,
        fill=(255, 252, 245, 240),
        shadow_alpha=210,
        shadow_offset=(0, 3),
        shadow_blur=9,
        anchor="mm",
    )
    return canvas.convert("RGB")


PILOT_POSTS: list[dict[str, Any]] = [
    {
        "id": "post_01",
        "angle": "Adolescente (Overthinking 2 A.M.)",
        "law_badge": "LAW 43",
        "inside_page": 109,
        "slide1_bg": "bg_2am_bedroom.jpg",
        "slide1_scrim": (75, 110, 85),
        "slide1_style": "clean",
        "hook_tag": "2:04 a.m. brain spiral",
        "hook_text": "Tell me why my brain waits until 2 a.m. to replay something awkward I said in 7th grade...",
        "slide2_bg": "bg_linen_bed.jpg",
        "slide2_pill": True,
        "cover_angle": -1.5,
        "cover_text": "found this book and Law 43 literally called me out",
        "inside_callout": "Read step 02 if your brain never shuts off",
        "caption": "the cognitive shuffle trick in step 02 actually works at 2 a.m. 😭 Bookmark this for tonight. Book: Murphy's Law for Teen Girls by Emily J. Winters (on Amazon).",
        "hashtags": "#booktok #teenanxiety #overthinking #highschoolrelatable #2amthoughts #selfhelpbooks #teengirladvice",
        "sound_tip": "Audio suave lo-fi / piano nostálgico tendencia (volumen al 10–15%).",
    },
    {
        "id": "post_02",
        "angle": "Adolescente (Humor / Vergüenza en pasillo)",
        "law_badge": "LAW 15",
        "inside_page": 45,
        "slide1_bg": "bg_hallway_lockers.jpg",
        "slide1_scrim": (95, 140, 105),
        "slide1_style": "pill",
        "hook_tag": "high school physics",
        "hook_text": "Nothing humbles you faster than waving back at someone waving at the person behind you.",
        "slide2_bg": "bg_cafe_table.jpg",
        "slide2_pill": False,
        "cover_angle": 1.4,
        "cover_text": "this illustrated book explains why it stings (and how to walk it off)",
        "inside_callout": "The script at the bottom is pure gold",
        "caption": "we have ALL done the fake hair-adjustment to hide the wave 💀 send this to your best friend who needs this book. Title: Murphy's Law for Teen Girls.",
        "hashtags": "#booktok #awkwardmoments #highschoollife #relatableteen #teengirls #funnybooks #socialanxiety",
        "sound_tip": "Audio indie pop alegre / acústico suave de BookTok.",
    },
    {
        "id": "post_03",
        "angle": "Adolescente (Desborde emocional / Validación)",
        "law_badge": "LAW 47",
        "inside_page": 117,
        "slide1_bg": "bg_rainy_window.jpg",
        "slide1_scrim": (90, 135, 105),
        "slide1_style": "clean",
        "hook_tag": "honest reminder",
        "hook_text": "POV: You survive an entire chaotic week and then randomly start crying because you dropped a fork.",
        "slide2_bg": "bg_study_desk.jpg",
        "slide2_pill": True,
        "cover_angle": -1.1,
        "cover_text": "opened this expecting cheesy advice and got comforted for real",
        "inside_callout": "It was never actually about the fork",
        "caption": "if you've ever cried over one tiny inconvenience after holding it together all week, read page 117. Book: Murphy's Law for Teen Girls (on Amazon).",
        "hashtags": "#booktok #emotionaloverload #teengirlmentalhealth #overwhelmed #honestadvice #selfcareforteens #readingaesthetic",
        "sound_tip": "Audio cálido indie folk / guitarra suave.",
    },
    {
        "id": "post_04",
        "angle": "Mamá / Ansiedad (Conversión directa)",
        "law_badge": "LAW 44",
        "inside_page": 111,
        "slide1_bg": "bg_study_desk.jpg",
        "slide1_scrim": (110, 155, 115),
        "slide1_style": "pill",
        "hook_tag": "for moms of teen girls",
        "hook_text": "If your teen daughter freezes up with anxiety, stop telling her to 'just calm down.' Try this instead.",
        "slide2_bg": "bg_linen_bed.jpg",
        "slide2_pill": False,
        "cover_angle": 1.2,
        "cover_text": "finally a teen book with real CBT & DBT instead of 'just smile!'",
        "inside_callout": "Real nervous-system resets she'll actually use",
        "caption": "zero toxic positivity, zero cringe lectures—just 50 relatable situations with real CBT/DBT brain resets for ages 13–17. Book: Murphy's Law for Teen Girls by Emily J. Winters.",
        "hashtags": "#momsofteens #parentingteens #teenanxiety #teengirlmom #teenmentalhealth #bookrecommendations #giftideasforteengirls",
        "sound_tip": "Audio cálido y tranquilo de maternidad/BookTok (volumen bajo).",
    },
    {
        "id": "post_05",
        "angle": "Mamá / Comunicación (Conversión directa)",
        "law_badge": "LAW 26",
        "inside_page": 69,
        "slide1_bg": "bg_cafe_table.jpg",
        "slide1_scrim": (110, 155, 115),
        "slide1_style": "clean",
        "hook_tag": "parenting a 13–17 yr old",
        "hook_text": "Why your teen stopped telling you about her day (and the 10-second fix that actually works).",
        "slide2_bg": "bg_rainy_window.jpg",
        "slide2_pill": True,
        "cover_angle": -1.3,
        "cover_text": "every parent of a teenage girl needs to see Law 26 in this book",
        "inside_callout": "Vent Mode vs. Advice Mode changes everything",
        "caption": "half the time teens don't want a five-step lecture—they just need to vent for five minutes without being fixed. Love how this book gives real scripts for both sides. Title: Murphy's Law for Teen Girls.",
        "hashtags": "#momsofteens #raisingteens #parentingtips #teengirls #teencommunication #momtok #booktok",
        "sound_tip": "Audio acústico cálido de fondo (tendencia MomTok).",
    },
    {
        "id": "post_06",
        "angle": "Regalo / Hermana Mayor (Alta intención de compra)",
        "law_badge": "LAW 10",
        "inside_page": 33,
        "slide1_bg": "bg_linen_bed.jpg",
        "slide1_scrim": (115, 160, 120),
        "slide1_style": "pill",
        "hook_tag": "big sister gift idea",
        "hook_text": "The one gift I wish someone handed me before high school (zero cringe, zero cheesy slogans).",
        "slide2_bg": "bg_cafe_table.jpg",
        "slide2_pill": True,
        "cover_angle": 1.6,
        "cover_text": "50 real-life laws, 51 ink illustrations & zero-cringe scripts",
        "inside_callout": "Honest advice for being left out by friends",
        "caption": "if you're shopping for a 13–17 year old daughter, niece, or little sister, skip the generic inspirational quotes and grab this instead. Book: Murphy's Law for Teen Girls (on Amazon).",
        "hashtags": "#giftideasforteengirls #teengirlgifts #highschooladvice #bigsisteradvice #booktok #teenconfidence #amazonbookfinds",
        "sound_tip": "Audio estético BookTok / cozy gifting.",
    },
]


def build_contact_sheet(posts: list[dict[str, Any]], out_path: Path) -> None:
    """Create a crisp 6-row x 3-col visual QA contact sheet showing every slide of every pilot post."""
    thumb_w, thumb_h = 270, 480
    pad_x, pad_y = 22, 26
    label_w = 240
    header_h = 56
    rows = len(posts)
    sheet_w = label_w + pad_x * 4 + thumb_w * 3
    sheet_h = header_h + pad_y * (rows + 1) + thumb_h * rows
    sheet = Image.new("RGB", (sheet_w, sheet_h), (244, 241, 236))
    draw = ImageDraw.Draw(sheet)

    f_hdr = load_font("PlusJakartaSans-700-normal.ttf", 22)
    f_lbl = load_font("PlusJakartaSans-700-normal.ttf", 20)
    f_sub = load_font("PlusJakartaSans-500-normal.ttf", 16)

    for c_idx, col_name in enumerate(["SLIDE 1 · HOOK", "SLIDE 2 · PORTADA", "SLIDE 3 · INTERIOR REAL"]):
        cx = label_w + pad_x + c_idx * (thumb_w + pad_x) + thumb_w // 2
        draw.text((cx, 28), col_name, font=f_hdr, fill=(28, 32, 48), anchor="mm")

    for r_idx, post in enumerate(posts):
        y = header_h + pad_y + r_idx * (thumb_h + pad_y)
        draw.text((22, y + 40), post["id"].upper(), font=f_lbl, fill=(28, 32, 48))
        draw.text((22, y + 72), f"{post['law_badge']} (p. {post['inside_page']})", font=f_sub, fill=(140, 82, 58))
        wrapped = textwrap.wrap(post["angle"], width=22)
        for wi, wl in enumerate(wrapped):
            draw.text((22, y + 104 + wi * 22), wl, font=f_sub, fill=(75, 78, 90))

        post_dir = OUT_ROOT / post["id"]
        for c_idx, fname in enumerate(["01_hook.jpg", "02_cover.jpg", "03_inside.jpg"]):
            x = label_w + pad_x + c_idx * (thumb_w + pad_x)
            im = Image.open(post_dir / fname).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            draw.rectangle([x - 2, y - 2, x + thumb_w + 1, y + thumb_h + 1], outline=(40, 44, 58), width=2)
            sheet.paste(im, (x, y))

    sheet.save(out_path, format="JPEG", quality=92, optimize=True)


def write_plan_markdown(posts: list[dict[str, Any]], out_md: Path) -> None:
    lines = [
        "# Pack Piloto TikTok (6 Carruseles × 3 Diapositivas) — *Murphy's Law for Teen Girls*",
        "",
        "**Formato:** `1080 × 1920 px` (9:16 nativo de TikTok Photo Carousel, respetando zonas seguras de botones y captions).",
        "**Estrategia:** 3 posts ángulo adolescente (guardados + DM shares) + 3 posts ángulo mamá/regalo (conversión directa en Amazon.com), sin necesidad de link en bio.",
        "",
        "---",
        "",
        "## Checklist Obligatorio de Calentamiento (Primeras 48 Horas)",
        "1. Creá una cuenta nueva temática en inglés (ej. `@honestteenguides` o `@bigsisterbookclub`), foto de perfil estética, bio simple en inglés: *\"Honest book finds for teen girls (13–17) & their moms · zero cringe.\"*",
        "2. **NO subas nada durante las primeras 48 horas.**",
        "3. Configurá idioma de la app/contenido en **English** y dedicá 15–20 min/día a buscar y dar like/guardar/comentar brevemente solo en videos en inglés de `#booktok`, `#teengirladvice`, `#teenanxiety`, `#momsofteens` y `#giftideasforteengirls` hasta que tu *Para Ti (FYP)* sea 90%+ en inglés.",
        "4. Día 3: comenzá a subir **1 a 3 carruseles diarios** (mañana / tarde / noche hora Este de EE.UU.), siempre eligiendo un **sonido tendencia suave dentro de la app de TikTok** al volumen 10–15%.",
        "",
        "---",
        "",
        "## Los 6 Carruseles Listos (Carpetas + Captions Copy-Paste)",
        "",
    ]
    for p in posts:
        lines.extend([
            f"### {p['id'].upper()} — {p['angle']} ({p['law_badge']}, pág. {p['inside_page']})",
            f"- **Carpeta de imágenes:** `output/tiktok/{p['id']}/` (`01_hook.jpg` → `02_cover.jpg` → `03_inside.jpg`)",
            f"- **Música sugerida en TikTok:** {p['sound_tip']}",
            "- **Caption + Hashtags (copiar y pegar):**",
            "```text",
            f"{p['caption']}",
            "",
            f"{p['hashtags']}",
            "```",
            "",
        ])
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build 3-slide BookTok carousels for Murphy's Law for Teen Girls.")
    parser.add_argument("--only", help="Generate only a single post ID (e.g. post_01)")
    args = parser.parse_args()

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    posts = [p for p in PILOT_POSTS if not args.only or p["id"] == args.only]
    if not posts:
        raise SystemExit(f"No post found matching --only {args.only}")

    front_cover = extract_front_cover_hi_res()
    pdf_doc = pymupdf.open(str(INTERIOR_PDF))

    for post in posts:
        pdir = OUT_ROOT / post["id"]
        pdir.mkdir(parents=True, exist_ok=True)

        s1 = render_slide_1(post)
        s2 = render_slide_2(post, front_cover)
        s3 = render_slide_3(post, pdf_doc)

        s1.save(pdir / "01_hook.jpg", format="JPEG", quality=94, subsampling=0, optimize=True)
        s2.save(pdir / "02_cover.jpg", format="JPEG", quality=94, subsampling=0, optimize=True)
        s3.save(pdir / "03_inside.jpg", format="JPEG", quality=94, subsampling=0, optimize=True)
        print(f"  [OK] {post['id']} -> 3 slides (1080x1920 JPG) | {post['law_badge']} p.{post['inside_page']}", flush=True)

    if not args.only:
        sheet_path = OUT_ROOT / "pilot_contact_sheet.jpg"
        build_contact_sheet(posts, sheet_path)
        write_plan_markdown(posts, OUT_ROOT / "TIKTOK-CAPTIONS-AND-PLAN.md")
        print(f"\n  Contact sheet : {sheet_path.relative_to(ROOT)}", flush=True)
        print(f"  Upload guide  : {(OUT_ROOT / 'TIKTOK-CAPTIONS-AND-PLAN.md').relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
