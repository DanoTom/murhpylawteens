#!/usr/bin/env python3
"""
build-tiktok-carousels.py — Automated 3-Slide BookTok Carousel Generator (1080 x 1920 px)
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Reads data/tiktok-posts.json (30 curated posts across 30 unique interior pages) and generates:
  - output/tiktok/post_01..post_30/{01_hook.jpg, 02_cover.jpg, 03_inside.jpg}  (90 images, 1080x1920)
  - output/tiktok/batch_contact_sheet_01_10.jpg, _11_20.jpg, _21_30.jpg       (full visual QA sheets)
  - output/tiktok/tiktok-schedule-30-posts.csv                                (ready for Excel/Sheets/schedulers)
  - output/tiktok/TIKTOK-CAPTIONS-AND-PLAN.md                                 (complete copy-paste + scheduling playbook)
"""

from __future__ import annotations

import argparse
import csv
import json
import textwrap
from pathlib import Path
from typing import Any

import pymupdf
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data/tiktok-posts.json"
OUT_ROOT = ROOT / "output/tiktok"
BGS_DIR = ROOT / "assets/tiktok_bgs"
FONTS_DIR = ROOT / "assets/fonts"
INTERIOR_PDF = ROOT / "output/interior-kdp-final.pdf"
COVER_PDF = ROOT / "output/cover-kdp-wrap.pdf"

W, H = 1080, 1920


def load_font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / filename), size=size)


def cover_crop(img: Image.Image, target_w: int = W, target_h: int = H) -> Image.Image:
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
    """Balanced word wrapper keeping line widths even and preventing 1-word orphan last lines."""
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

    target_n = len(base_lines)
    best = base_lines
    widths0 = [draw.textbbox((0, 0), l, font=font)[2] - draw.textbbox((0, 0), l, font=font)[0] for l in best]
    best_spread = max(widths0) - min(widths0)

    for pct in range(96, 62, -3):
        cand = greedy(int(max_w * pct / 100))
        if len(cand) == target_n:
            widths = [draw.textbbox((0, 0), l, font=font)[2] - draw.textbbox((0, 0), l, font=font)[0] for l in cand]
            spread = max(widths) - min(widths)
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
    pad_x: int = 24,
    pad_y: int = 13,
    line_gap: int = 9,
    radius: int = 18,
) -> int:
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
        d.rounded_rectangle([x0 + 2, y0 + 5, x1 + 2, y1 + 5], radius=radius, fill=(10, 12, 22, 55))
        d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=pill_bg)
        d.text((center_x, (y0 + y1) // 2 - 2), line, font=font, fill=text_fill, anchor="mm")
        y = y1 + line_gap
    img.alpha_composite(layer)
    return y


def extract_front_cover_hi_res() -> Image.Image:
    doc = pymupdf.open(str(COVER_PDF))
    page = doc[0]
    clip = pymupdf.Rect(6.431 * 72.0, 0.125 * 72.0, 12.431 * 72.0, 9.125 * 72.0)
    pix = page.get_pixmap(dpi=240, clip=clip, alpha=False)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def build_realistic_book_mockup(front_cover: Image.Image, book_w: int = 565, angle: float = -1.4) -> Image.Image:
    book_h = int(round(book_w * 1.5))
    cov = front_cover.resize((book_w, book_h), Image.Resampling.LANCZOS).convert("RGBA")

    sheen = Image.new("RGBA", (book_w, book_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    for x in range(28):
        if x < 6:
            a = int(52 * (1 - x / 6))
            sd.line([(x, 0), (x, book_h)], fill=(18, 20, 32, a))
        elif 13 <= x <= 16:
            sd.line([(x, 0), (x, book_h)], fill=(18, 20, 32, 34))
        elif 17 <= x <= 20:
            sd.line([(x, 0), (x, book_h)], fill=(255, 255, 255, 38))
    sd.rectangle([0, 0, book_w - 1, book_h - 1], outline=(30, 30, 38, 45), width=1)
    cov = Image.alpha_composite(cov, sheen)

    edge_r, edge_b, pad = 14, 9, 86
    cw = book_w + edge_r + pad * 2
    ch = book_h + edge_b + pad * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    shadow1 = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(shadow1).rounded_rectangle(
        [pad + 18, pad + 26, pad + book_w + edge_r + 18, pad + book_h + edge_b + 26],
        radius=8,
        fill=(18, 16, 14, 118),
    )
    shadow1 = shadow1.filter(ImageFilter.GaussianBlur(radius=24))
    canvas.alpha_composite(shadow1)

    shadow2 = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(shadow2).rounded_rectangle(
        [pad + 6, pad + 10, pad + book_w + edge_r + 6, pad + book_h + edge_b + 10],
        radius=4,
        fill=(22, 18, 15, 95),
    )
    shadow2 = shadow2.filter(ImageFilter.GaussianBlur(radius=8))
    canvas.alpha_composite(shadow2)

    pages_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pages_layer)
    pd.polygon(
        [
            (pad + book_w, pad + 5),
            (pad + book_w + edge_r, pad + 12),
            (pad + book_w + edge_r, pad + book_h + edge_b - 2),
            (pad + book_w, pad + book_h),
        ],
        fill=(244, 240, 232, 255),
    )
    for dx in range(3, edge_r, 3):
        pd.line(
            [(pad + book_w + dx, pad + 7 + dx // 2), (pad + book_w + dx, pad + book_h + dx // 2)],
            fill=(206, 200, 190, 175),
            width=1,
        )
    pd.polygon(
        [
            (pad + 5, pad + book_h),
            (pad + book_w, pad + book_h),
            (pad + book_w + edge_r, pad + book_h + edge_b - 2),
            (pad + 12, pad + book_h + edge_b - 2),
        ],
        fill=(228, 222, 212, 255),
    )
    pd.line([(pad + book_w, pad + 5), (pad + book_w, pad + book_h)], fill=(180, 174, 166, 210), width=1)
    canvas.alpha_composite(pages_layer)
    canvas.alpha_composite(cov, (pad, pad))

    if abs(angle) > 0.05:
        canvas = canvas.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    return canvas


def extract_interior_page_card(pdf_doc: pymupdf.Document, page_number: int, card_w: int = 760) -> Image.Image:
    page = pdf_doc[page_number - 1]
    r = page.rect
    clip = pymupdf.Rect(r.x0 + 18, r.y0 + 16, r.x1 - 18, r.y1 - 24)
    pix = page.get_pixmap(dpi=240, clip=clip, alpha=False)
    pg_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    card_h = int(round(card_w * (pg_img.height / pg_img.width)))
    pg_resized = pg_img.resize((card_w, card_h), Image.Resampling.LANCZOS).convert("RGBA")

    gutter = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gutter)
    for x in range(38):
        a = int(34 * ((1 - x / 38) ** 2))
        gd.line([(x, 0), (x, card_h)], fill=(40, 34, 28, a))
    gd.rectangle([0, 0, card_w - 1, card_h - 1], fill=(252, 248, 240, 26), outline=(190, 184, 174, 160), width=2)
    pg_resized = Image.alpha_composite(pg_resized, gutter)

    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card_w, card_h], radius=14, fill=255)
    pg_rounded = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    pg_rounded.paste(pg_resized, (0, 0), mask)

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


def render_slide_1(post: dict[str, Any], bg_cache: dict[str, Image.Image]) -> Image.Image:
    bg = bg_cache[post["slide1_bg"]]
    scrim_top, scrim_mid, scrim_bot = post.get("slide1_scrim", [100, 145, 110])
    canvas = apply_vertical_scrim(bg, scrim_top, scrim_mid, scrim_bot).convert("RGBA")

    f_eyebrow = load_font("PlusJakartaSans-600-normal.ttf", 28)
    # Auto-adjust slightly if hook is longer so it stays punchy in 3-4 balanced lines
    hook_len = len(post["hook_text"])
    clean_sz = 54 if hook_len <= 102 else 49
    pill_sz = 46 if hook_len <= 102 else 42
    f_hook = load_font("PlusJakartaSans-700-normal.ttf", clean_sz if post["slide1_style"] == "clean" else pill_sz)
    f_swipe = load_font("PlusJakartaSans-600-normal.ttf", 28)

    cx = 520
    draw_probe = ImageDraw.Draw(canvas)
    lines = wrap_lines(draw_probe, post["hook_text"], f_hook, max_w=795 if post["slide1_style"] == "clean" else 745)

    if post["slide1_style"] == "pill":
        ascent, descent = f_hook.getmetrics()
        step_h = ascent + descent + 35
        block_h = len(lines) * step_h
        start_y = 850 - block_h // 2
        if post.get("hook_tag"):
            tag = post["hook_tag"]
            tb = draw_probe.textbbox((0, 0), tag, font=f_eyebrow)
            tw = tb[2] - tb[0]
            tag_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            td = ImageDraw.Draw(tag_layer)
            td.rounded_rectangle(
                [cx - tw // 2 - 22, start_y - 78, cx + tw // 2 + 22, start_y - 24],
                radius=26,
                fill=(18, 22, 36, 178),
            )
            td.text((cx, start_y - 52), tag, font=f_eyebrow, fill=(250, 245, 236, 248), anchor="mm")
            canvas.alpha_composite(tag_layer)
        draw_native_tiktok_pills(canvas, lines, center_x=cx, start_y=start_y, font=f_hook)
    else:
        line_h = int(clean_sz * 1.32)
        block_h = len(lines) * line_h
        start_y = 855 - block_h // 2
        if post.get("hook_tag"):
            tag = post["hook_tag"]
            tb = draw_probe.textbbox((0, 0), tag, font=f_eyebrow)
            tw = tb[2] - tb[0]
            tag_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            td = ImageDraw.Draw(tag_layer)
            td.rounded_rectangle(
                [cx - tw // 2 - 24, start_y - 96, cx + tw // 2 + 24, start_y - 40],
                radius=28,
                fill=(255, 255, 255, 42),
                outline=(255, 255, 255, 118),
                width=2,
            )
            td.text((cx, start_y - 69), tag, font=f_eyebrow, fill=(255, 252, 245, 248), anchor="mm")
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

    draw_text_with_shadow(
        canvas,
        (cx, 1435),
        "swipe  →",
        font=f_swipe,
        fill=(255, 252, 245, 228),
        shadow_alpha=180,
        shadow_offset=(0, 3),
        shadow_blur=8,
        anchor="mm",
    )
    return canvas.convert("RGB")


def render_slide_2(post: dict[str, Any], bg_cache: dict[str, Image.Image], front_cover: Image.Image) -> Image.Image:
    bg = bg_cache[post["slide2_bg"]].filter(ImageFilter.GaussianBlur(radius=2.2))
    bg = ImageEnhance.Brightness(bg).enhance(0.92)
    canvas = apply_vertical_scrim(bg, top_alpha=145, mid_alpha=45, bot_alpha=115).convert("RGBA")

    cx = 520
    # Guarantee clean 2-line fit cleanly above the physical book mockup
    rec_sz = 40
    f_rec = load_font("PlusJakartaSans-700-normal.ttf", rec_sz)
    probe = ImageDraw.Draw(canvas)
    rec_lines = wrap_lines(probe, post["cover_text"], f_rec, max_w=825)
    while len(rec_lines) > 2 and rec_sz > 33:
        rec_sz -= 2
        f_rec = load_font("PlusJakartaSans-700-normal.ttf", rec_sz)
        rec_lines = wrap_lines(probe, post["cover_text"], f_rec, max_w=835)

    f_sub = load_font("PlusJakartaSans-600-normal.ttf", 27)

    if post.get("slide2_pill", False):
        draw_native_tiktok_pills(
            canvas,
            rec_lines,
            center_x=cx,
            start_y=236 if len(rec_lines) == 2 else 264,
            font=f_rec,
            pill_bg=(252, 249, 244, 244),
            text_fill=(24, 28, 46, 255),
            pad_x=22,
            pad_y=11,
            line_gap=8,
            radius=16,
        )
    else:
        y_base = 266 if len(rec_lines) == 2 else 290
        for idx, line in enumerate(rec_lines):
            draw_text_with_shadow(
                canvas,
                (cx, y_base + idx * int(rec_sz * 1.32)),
                line,
                font=f_rec,
                fill=(255, 255, 255, 255),
                shadow_alpha=210,
                shadow_offset=(0, 4),
                shadow_blur=12,
                anchor="mm",
            )

    mockup = build_realistic_book_mockup(front_cover, book_w=565, angle=post.get("cover_angle", -1.3))
    mx = cx - mockup.width // 2
    my = 918 - mockup.height // 2
    canvas.alpha_composite(mockup, (mx, my))

    cta = f"swipe to read page {post['inside_page']} inside  →"
    draw_text_with_shadow(
        canvas,
        (cx, 1450),
        cta,
        font=f_sub,
        fill=(255, 252, 245, 235),
        shadow_alpha=200,
        shadow_offset=(0, 3),
        shadow_blur=9,
        anchor="mm",
    )
    return canvas.convert("RGB")


def render_slide_3(post: dict[str, Any], bg_cache: dict[str, Image.Image], pdf_doc: pymupdf.Document) -> Image.Image:
    bg = bg_cache[post["slide2_bg"]].filter(ImageFilter.GaussianBlur(radius=16))
    bg = ImageEnhance.Brightness(bg).enhance(0.76)
    canvas = apply_vertical_scrim(bg, top_alpha=145, mid_alpha=105, bot_alpha=155).convert("RGBA")

    cx = 520
    f_mono = load_font("IBMPlexMono-500-normal.ttf", 24)
    f_foot = load_font("PlusJakartaSans-600-normal.ttf", 26)

    # Auto-fit Slide 3 single-line callout cleanly inside 830px safe width
    head_sz = 33
    f_head = load_font("PlusJakartaSans-700-normal.ttf", head_sz)
    probe = ImageDraw.Draw(canvas)
    while (probe.textbbox((0, 0), post["inside_callout"], font=f_head)[2] > 830) and head_sz > 25:
        head_sz -= 1
        f_head = load_font("PlusJakartaSans-700-normal.ttf", head_sz)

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

    page_card = extract_interior_page_card(pdf_doc, post["inside_page"], card_w=760)
    if page_card.height > 1190:
        scale = 1190 / page_card.height
        page_card = page_card.resize(
            (int(round(page_card.width * scale)), int(round(page_card.height * scale))),
            Image.Resampling.LANCZOS,
        )
    px = cx - page_card.width // 2
    py = 865 - page_card.height // 2
    canvas.alpha_composite(page_card, (px, py))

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


def build_contact_sheet(posts: list[dict[str, Any]], out_path: Path) -> None:
    thumb_w, thumb_h = 250, 444
    pad_x, pad_y = 20, 22
    label_w = 240
    header_h = 54
    rows = len(posts)
    sheet_w = label_w + pad_x * 4 + thumb_w * 3
    sheet_h = header_h + pad_y * (rows + 1) + thumb_h * rows
    sheet = Image.new("RGB", (sheet_w, sheet_h), (244, 241, 236))
    draw = ImageDraw.Draw(sheet)

    f_hdr = load_font("PlusJakartaSans-700-normal.ttf", 21)
    f_lbl = load_font("PlusJakartaSans-700-normal.ttf", 19)
    f_sub = load_font("PlusJakartaSans-500-normal.ttf", 15)

    for c_idx, col_name in enumerate(["SLIDE 1 · HOOK", "SLIDE 2 · PORTADA", "SLIDE 3 · INTERIOR REAL"]):
        cx = label_w + pad_x + c_idx * (thumb_w + pad_x) + thumb_w // 2
        draw.text((cx, 27), col_name, font=f_hdr, fill=(28, 32, 48), anchor="mm")

    for r_idx, post in enumerate(posts):
        y = header_h + pad_y + r_idx * (thumb_h + pad_y)
        draw.text((20, y + 34), f"{post['id'].upper()} (Día {post['day']})", font=f_lbl, fill=(28, 32, 48))
        draw.text((20, y + 64), f"{post['law_badge']} · p. {post['inside_page']} · {post['slot']}", font=f_sub, fill=(140, 82, 58))
        for wi, wl in enumerate(textwrap.wrap(post["angle"], width=23)):
            draw.text((20, y + 94 + wi * 21), wl, font=f_sub, fill=(75, 78, 90))

        post_dir = OUT_ROOT / post["id"]
        for c_idx, fname in enumerate(["01_hook.jpg", "02_cover.jpg", "03_inside.jpg"]):
            x = label_w + pad_x + c_idx * (thumb_w + pad_x)
            im = Image.open(post_dir / fname).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            draw.rectangle([x - 2, y - 2, x + thumb_w + 1, y + thumb_h + 1], outline=(40, 44, 58), width=2)
            sheet.paste(im, (x, y))

    sheet.save(out_path, format="JPEG", quality=90, optimize=True)


def write_csv_schedule(posts: list[dict[str, Any]], out_csv: Path) -> None:
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Post_ID",
            "Day_at_3_per_day",
            "Suggested_Time_EST",
            "Audience_Angle",
            "Law_and_Page",
            "Slide_1_File",
            "Slide_2_File",
            "Slide_3_File",
            "Full_Caption_Single_Line_API_Safe",
            "Music_Tip_in_TikTok",
        ])
        for p in posts:
            full_cap = f"{p['caption']} {p['hashtags']}".strip()
            writer.writerow([
                p["id"],
                f"Day {p['day']}",
                p["slot"],
                p["angle"],
                f"{p['law_badge']} (p. {p['inside_page']})",
                f"output/tiktok/{p['id']}/01_hook.jpg",
                f"output/tiktok/{p['id']}/02_cover.jpg",
                f"output/tiktok/{p['id']}/03_inside.jpg",
                full_cap,
                p["sound_tip"],
            ])


def write_plan_markdown(posts: list[dict[str, Any]], out_md: Path) -> None:
    lines = [
        "# Pack Completo TikTok (30 Carruseles × 3 Diapositivas = 90 Imágenes) — *Murphy's Law for Teen Girls*",
        "",
        "**Formato:** `1080 × 1920 px` JPG de alta nitidez (9:16 nativo de TikTok, respetando zonas seguras).",
        "**Cobertura:** **30 páginas reales distintas** del libro (19 ángulo Adolescente/Humor/Amistad + 11 ángulo Mamá/Padres/Regalo), sin repetir jamás la Diapositiva 3.",
        "**Planilla programable:** `output/tiktok/tiktok-schedule-30-posts.csv` (con captions en una sola línea, 100% compatibles con TikTok Studio, Buffer y Metricool).",
        "",
        "---",
        "",
        "## 1. Calentamiento de Cuenta Nueva (48 Horas Antes del Día 1)",
        "1. Creá una cuenta temática en inglés (ej. `@honestteenguides` o `@bigsisterbookclub`).",
        "2. Bio simple en inglés (sin link): `Honest book finds for teen girls (13–17) & their moms · zero cringe`",
        "3. **Cero publicaciones durante las primeras 48 horas.** Configurá el idioma de contenido en **English** e interactuá 15–20 min/día solo con videos en inglés de `#booktok`, `#teengirladvice`, `#teenanxiety`, `#momsofteens`, `#giftideasforteengirls`.",
        "",
        "## 2. Cómo Programar los 30 Carruseles Gratis (Sin Hacerlo Día a Día)",
        "- **Opción A (Más simple y 100% nativa — TikTok Studio Web):** Entrá desde tu PC a `tiktok.com/tiktokstudio` → **Cargar → Fotos** → arrastrá las 3 imágenes de `post_XX/` en orden (`01_hook.jpg`, `02_cover.jpg`, `03_inside.jpg`) → elegí música suave → pegá el caption del CSV → activá **Programar** (permite programar hasta 30 días adelante gratis).",
        "- **Opción B (Calendario visual + edición posterior — Metricool o Buffer plan gratuito):** Conectás tu cuenta de TikTok, creás post de tipo **Carrusel de fotos**, subís las 3 fotos JPG y activás **Autopublicar**. *(Dato comprobado: programar por la API oficial de TikTok NO penaliza el alcance.)*",
        "",
        "---",
        "",
        "## 3. Los 30 Carruseles Listos (Día 1 a Día 10 · 3 Posts/Día)",
        "",
    ]
    for p in posts:
        full_cap = f"{p['caption']} {p['hashtags']}".strip()
        lines.extend([
            f"### {p['id'].upper()} — Día {p['day']} ({p['slot']}) · {p['angle']} · {p['law_badge']} (pág. {p['inside_page']})",
            f"- **Imágenes:** `output/tiktok/{p['id']}/` (`01_hook.jpg` → `02_cover.jpg` → `03_inside.jpg`)",
            f"- **Música sugerida:** {p['sound_tip']}",
            "- **Caption + Hashtags (copiar y pegar):**",
            "```text",
            full_cap,
            "```",
            "",
        ])
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build 30 3-slide BookTok carousels for Murphy's Law for Teen Girls.")
    parser.add_argument("--only", help="Generate only a single post ID (e.g. post_07)")
    args = parser.parse_args()

    all_posts: list[dict[str, Any]] = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    posts = [p for p in all_posts if not args.only or p["id"] == args.only]
    if not posts:
        raise SystemExit(f"No post found matching --only {args.only}")

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    front_cover = extract_front_cover_hi_res()
    pdf_doc = pymupdf.open(str(INTERIOR_PDF))

    # Pre-crop all 10 backdrops once for ultra-fast batch rendering
    bg_cache: dict[str, Image.Image] = {}
    for p in posts:
        for key in ("slide1_bg", "slide2_bg"):
            fname = p[key]
            if fname not in bg_cache:
                bg_cache[fname] = cover_crop(Image.open(BGS_DIR / fname).convert("RGB"))

    for post in posts:
        pdir = OUT_ROOT / post["id"]
        pdir.mkdir(parents=True, exist_ok=True)
        s1 = render_slide_1(post, bg_cache)
        s2 = render_slide_2(post, bg_cache, front_cover)
        s3 = render_slide_3(post, bg_cache, pdf_doc)
        s1.save(pdir / "01_hook.jpg", format="JPEG", quality=93, subsampling=0, optimize=True)
        s2.save(pdir / "02_cover.jpg", format="JPEG", quality=93, subsampling=0, optimize=True)
        s3.save(pdir / "03_inside.jpg", format="JPEG", quality=93, subsampling=0, optimize=True)
        print(f"  [OK] {post['id']} (Day {post['day']:02d} {post['slot']}) -> 3 slides | {post['law_badge']} p.{post['inside_page']}", flush=True)

    if not args.only:
        # Build 3 crisp 10-post contact sheets (30 posts total)
        for idx, (start, end) in enumerate([(0, 10), (10, 20), (20, 30)], 1):
            chunk = posts[start:end]
            if chunk:
                sheet_p = OUT_ROOT / f"batch_contact_sheet_{start+1:02d}_{min(end, len(posts)):02d}.jpg"
                build_contact_sheet(chunk, sheet_p)
                print(f"  [SHEET] {sheet_p.relative_to(ROOT)}", flush=True)

        write_csv_schedule(posts, OUT_ROOT / "tiktok-schedule-30-posts.csv")
        write_plan_markdown(posts, OUT_ROOT / "TIKTOK-CAPTIONS-AND-PLAN.md")
        # Remove old pilot-only sheet if present to avoid confusion
        old_pilot = OUT_ROOT / "pilot_contact_sheet.jpg"
        if old_pilot.exists():
            old_pilot.unlink()
        print(f"\n=== Complete: {len(posts)} carousels ({len(posts)*3} images) + CSV schedule + Markdown plan ===", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
