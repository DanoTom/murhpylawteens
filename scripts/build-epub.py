#!/usr/bin/env python3
"""
build-epub.py — Amazon KDP Reflowable EPUB 3 + Dedicated Kindle Cover Builder
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Single-source-of-truth Kindle eBook compiler:
  - Reads /data/book-meta.json, /data/chapters/ch01.json..ch07.json, /data/chapters/toolkit.json
  - Adapts print-only page references cleanly for eBook (e.g. live hyperlink to Real Support Resources)
  - Optimizes all 51 B&W interior ink illustrations cleanly for Kindle (900px max width, pure B&W
    grayscale PNG, ~15-35 KB each -> keeps total EPUB sleek under ~2 MB to minimize KDP $0.15/MB fee)
  - Exports dedicated 1600 x 2560 px (exact 1.6:1 KDP ideal Kindle ratio) RGB JPEG cover to:
      output/cover-kindle-ebook.jpg
  - Produces dual-compatible EPUB 3.0 + EPUB 2 NCX package at:
      output/murphys-law-for-teen-girls-kindle.epub
"""

from __future__ import annotations

import datetime
import html
import io
import json
import re
import uuid
import zipfile
from pathlib import Path
from typing import Any
from PIL import Image
import pymupdf


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets/illustrations"
OUT_DIR = ROOT / "output"
EPUB_OUT = OUT_DIR / "murphys-law-for-teen-girls-kindle.epub"
KINDLE_COVER_OUT = OUT_DIR / "cover-kindle-ebook.jpg"

BOOK_UUID = "urn:uuid:7c4b9e21-8f34-4a1c-9d6e-2f5a81c04e19"
COVER_CREAM_RGB = (0xFA, 0xF2, 0xE7)


def smarten_text(text: str) -> str:
    """Convert straight ASCII quotes/apostrophes into clean typographic quotes."""
    if not isinstance(text, str):
        return text
    s = re.sub(r'(^|[\s(\[\u2014\u2013])"', "\\1\u201c", text)
    s = s.replace('"', "\u201d")
    s = re.sub(r"(^|[\s(\[\u2014\u2013\u201c])'", "\\1\u2018", s)
    s = s.replace("'", "\u2019")
    return s


def esc(text: str) -> str:
    return html.escape(smarten_text(text), quote=False)


def smarten_obj(obj: Any) -> Any:
    if isinstance(obj, str):
        return smarten_text(obj)
    if isinstance(obj, list):
        return [smarten_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: smarten_obj(v) for k, v in obj.items()}
    return obj


def build_kindle_cover() -> bytes:
    """
    Render crisp 1600 x 2560 px (exact 1.6:1 Amazon KDP ideal Kindle eBook cover)
    directly from vector output/cover-kdp-wrap.pdf front trim, padding top/bottom
    with exact #FAF2E7 warm cream so zero artwork or typography is distorted.
    Returns compressed 1000 x 1600 px JPEG bytes for embedding inside the EPUB.
    """
    wrap_pdf = OUT_DIR / "cover-kdp-wrap.pdf"
    if not wrap_pdf.exists():
        raise FileNotFoundError(f"Missing compiled cover PDF: {wrap_pdf}. Run build-cover.py first.")

    doc = pymupdf.open(str(wrap_pdf))
    page = doc[0]
    # Front trim rectangle: x = 6.431..12.431 in, y = 0.125..9.125 in -> 6.00 x 9.00 in
    clip = pymupdf.Rect(6.431 * 72.0, 0.125 * 72.0, 12.431 * 72.0, 9.125 * 72.0)
    # Render at 300 DPI -> 1800 x 2700 px, then scale cleanly to 1600 x 2400 px
    pix = page.get_pixmap(dpi=300, clip=clip, alpha=False)
    front_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    front_1600 = front_img.resize((1600, 2400), Image.Resampling.LANCZOS)

    # Pad symmetrically by 80px top & bottom on exact #FAF2E7 cream -> exact 1600 x 2560 px (1.6:1)
    canvas = Image.new("RGB", (1600, 2560), COVER_CREAM_RGB)
    canvas.paste(front_1600, (0, 80))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas.save(KINDLE_COVER_OUT, format="JPEG", quality=93, optimize=True, subsampling=0)

    # Leaner 1000 x 1600 px JPEG for internal EPUB embedding (keeps delivery fee minimal)
    epub_cov = canvas.resize((1000, 1600), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    epub_cov.save(buf, format="JPEG", quality=86, optimize=True)
    return buf.getvalue()


def optimize_bw_art_for_kindle(src_path: Path, max_w: int = 900) -> bytes:
    """
    Convert 375 DPI print B&W PNG into sleek, razor-sharp Kindle-ready PNG
    (max_w px wide, clean 4-bit/16-gray quantized palette -> ~12-30 KB each!).
    """
    with Image.open(src_path) as raw:
        im = raw.convert("L")
        if im.width > max_w:
            new_h = int(round(im.height * (max_w / im.width)))
            im = im.resize((max_w, new_h), Image.Resampling.LANCZOS)
        # Quantize smoothly to 16 grayscale shades (preserves crisp anti-aliased ink edges at ~1/3 file size)
        pal = im.convert("P", palette=Image.Palette.ADAPTIVE, colors=16)
        buf = io.BytesIO()
        pal.save(buf, format="PNG", optimize=True)
        return buf.getvalue()


def xhtml_doc(title: str, body_html: str, extra_body_class: str = "") -> str:
    cls_attr = f' class="{extra_body_class}"' if extra_body_class else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en-US" lang="en-US">\n'
        '<head>\n'
        '  <meta charset="UTF-8"/>\n'
        f'  <title>{esc(title)}</title>\n'
        '  <link rel="stylesheet" type="text/css" href="../styles/epub.css"/>\n'
        '</head>\n'
        f'<body{cls_attr}>\n'
        f'{body_html}\n'
        '</body>\n'
        '</html>\n'
    )


def render_img(art_id: str, assets_meta: dict[str, Any], variant: str = "spot") -> str:
    info = assets_meta[art_id]
    fname = info["filename"]
    alt = html.escape(info["scene_summary"], quote=True)
    return f'<div class="art-wrap art-wrap--{variant}"><img src="../images/{fname}" alt="{alt}"/></div>'


def main() -> int:
    meta = smarten_obj(json.loads((DATA_DIR / "book-meta.json").read_text(encoding="utf-8")))
    manifest_data = json.loads((DATA_DIR / "illustrations-manifest.json").read_text(encoding="utf-8"))
    assets_meta = {a["id"]: a for a in manifest_data["illustrations"]}

    chapters = [
        smarten_obj(json.loads((DATA_DIR / f"chapters/ch{i:02d}.json").read_text(encoding="utf-8")))
        for i in range(1, 8)
    ]
    toolkit = smarten_obj(json.loads((DATA_DIR / "chapters/toolkit.json").read_text(encoding="utf-8")))

    # Map law target_id ("law01".."law50") -> exact XHTML filename ("ch01.xhtml#law01")
    law_href_map: dict[str, str] = {}
    for ch in chapters:
        ch_file = f"{ch['id']}.xhtml"
        for law in ch["laws"]:
            lid = f"law{law['number']:02d}"
            law_href_map[lid] = f"{ch_file}#{lid}"

    # 1. Build dedicated Kindle Cover JPG + embedded bytes
    epub_cover_bytes = build_kindle_cover()

    # Track all embedded B&W images used in EPUB
    used_art_ids: list[str] = []

    def use_art(art_id: str, variant: str = "spot") -> str:
        if art_id not in used_art_ids:
            used_art_ids.append(art_id)
        return render_img(art_id, assets_meta, variant=variant)

    # 2. Build XHTML Documents
    xhtml_files: list[tuple[str, str, str]] = []  # (filename, title, xhtml_content)

    # 2a. Cover Page
    cover_body = (
        '<div class="cover-page">'
        '<img src="../images/cover.jpg" alt="Murphy&#x2019;s Law for Teen Girls by Emily J. Winters"/>'
        '</div>'
    )
    xhtml_files.append(("cover.xhtml", "Cover", xhtml_doc("Cover", cover_body, "cover-page")))

    # 2b. Title & Copyright Page
    disclaimer_ebook = meta["copyright"]["disclaimer"].replace(
        "listed on page 134.",
        'listed in the <a href="backmatter.xhtml#resources">Real Support Resources</a> section at the back of this guide.',
    )
    cp_lines = "".join(f"<p>{esc(ln)}</p>" for ln in meta["copyright"]["lines"])
    cp_notes = "".join(
        f"<div>{esc(n.replace('Printed in the United States of America', 'Published in the United States of America'))}</div>"
        for n in meta["copyright"]["production_notes"]
    )
    title_body = (
        '<section epub:type="titlepage" class="title-block">\n'
        '  <div class="eyebrow">AN ILLUSTRATED FIELD GUIDE</div>\n'
        f'  <h1 class="book-title">{esc(meta["title"])}</h1>\n'
        '  <hr class="title-rule"/>\n'
        f'  <p class="book-subtitle">{esc(meta["subtitle"])}</p>\n'
        f'  <div class="book-author">{esc(meta["author"])}</div>\n'
        f'  <div class="book-imprint">{esc(meta["imprint"])}</div>\n'
        '</section>'
    )
    xhtml_files.append(("title.xhtml", "Title Page", xhtml_doc("Title Page", title_body)))

    copyright_body = (
        '<section epub:type="copyright-page" class="copyright-block">\n'
        f'  <div class="copyright-title">{esc(meta["title"])}</div>\n'
        f'  <p><em>{esc(meta["subtitle"])}</em></p>\n'
        f'  {cp_lines}\n'
        f'  <p>{disclaimer_ebook}</p>\n'
        '  <div class="copyright-meta">\n'
        f'    <div>Digital Kindle Edition &#x00B7; {meta["copyright_year"]}</div>\n'
        f'    {cp_notes}\n'
        '  </div>\n'
        '</section>'
    )
    xhtml_files.append(("copyright.xhtml", "Copyright", xhtml_doc("Copyright", copyright_body)))

    # 2c. Dedication & Epigraph
    ded_body = (
        '<section epub:type="dedication" class="dedication-block">\n'
        f'  <p class="dedication-text">{esc(meta["dedication"]["text"])}</p>\n'
        '  <div class="epigraph-box">\n'
        f'    <p class="epigraph-quote">&#x201C;{esc(meta["dedication"]["epigraph"])}&#x201D;</p>\n'
        f'    <div class="epigraph-credit">{esc(meta["dedication"]["epigraph_credit"])}</div>\n'
        '  </div>\n'
        '</section>'
    )
    xhtml_files.append(("dedication.xhtml", "Dedication", xhtml_doc("Dedication", ded_body)))

    # 2d. In-Book Table of Contents (HTML TOC for Kindle Go-To Menu)
    toc_map = {
        "intro": "intro.xhtml#intro",
        "bingo": "bingo.xhtml#bingo",
        "ch01": "ch01.xhtml#ch01",
        "ch02": "ch02.xhtml#ch02",
        "ch03": "ch03.xhtml#ch03",
        "ch04": "ch04.xhtml#ch04",
        "ch05": "ch05.xhtml#ch05",
        "ch06": "ch06.xhtml#ch06",
        "ch07": "ch07.xhtml#ch07",
        "toolkit": "toolkit.xhtml#toolkit",
    }
    toc_items_html = []
    for item in meta["toc_entries"]:
        href = toc_map[item["target_id"]]
        sub_span = f'<span class="toc-sub">({esc(item["subtitle"])})</span>' if item.get("subtitle") else ""
        toc_items_html.append(
            f'  <li><span class="toc-label">{esc(item["label"])}</span>'
            f'<a class="toc-link" href="{href}">{esc(item["title"])}</a>{sub_span}</li>'
        )
    toc_items_html.append(
        '  <li><span class="toc-label">Quick Reference</span>'
        '<a class="toc-link" href="backmatter.xhtml#crisis-index">Quick-Find Crisis Index (Tap Any Crisis)</a></li>'
    )
    toc_items_html.append(
        '  <li><span class="toc-label">Honest Support</span>'
        '<a class="toc-link" href="backmatter.xhtml#resources">US Teen Support Resources (24/7)</a></li>'
    )
    toc_body = (
        '<section id="toc" epub:type="toc">\n'
        '  <div class="section-kicker">FIELD MAP</div>\n'
        '  <h1 class="section-heading">Contents</h1>\n'
        '  <ul class="toc-list">\n'
        + "\n".join(toc_items_html)
        + "\n  </ul>\n</section>"
    )
    xhtml_files.append(("toc.xhtml", "Contents", xhtml_doc("Contents", toc_body)))

    # 2e. Introduction & How to Use This Book
    intro = meta["introduction"]
    htu = meta["how_to_use"]
    htu_lead = htu["lead"].replace("from page 1 to page 136 ", "")
    intro_p1 = "".join(f"<p>{esc(p)}</p>" for p in intro["page1_paragraphs"])
    intro_p2 = "".join(f"<p>{esc(p)}</p>" for p in intro["page2_paragraphs"])
    htu_cards_list = []
    for part in htu["anatomy"]:
        tag = part["tag"].replace("OR YOUR TURN", "OR QUICK REFLECTION")
        txt = (
            part["text"]
            .replace(
                "Every law gets a dedicated two-page spread. On the left, we name the exact everyday plot twist",
                "Every law opens with a quick real-world snapshot naming the exact everyday plot twist",
            )
            .replace(
                "plus short ruled prompts so you can save the comebacks that fit your voice.",
                "plus quick reflections so you can pick the comebacks that fit your voice.",
            )
        )
        htu_cards_list.append(
            f'<div class="tk-card"><div class="tk-card-when">{esc(tag)}</div><p style="margin:0;">{esc(txt)}</p></div>'
        )
    htu_cards = "".join(htu_cards_list)
    pledge_li = "".join(f"<li>{esc(x)}</li>" for x in htu["pledge_items"])
    intro_body = (
        f'<section id="intro" epub:type="introduction">\n'
        f'  <div class="chapter-opener">\n'
        f'    <div class="chapter-kicker">{esc(intro["kicker"])}</div>\n'
        f'    <h1 class="chapter-title">{esc(intro["title"])}</h1>\n'
        f'    {use_art(intro["illustration_id"], "opener")}\n'
        f'  </div>\n'
        f'  {intro_p1}\n'
        f'  <h2 style="margin-top:1.3em;margin-bottom:0.6em;">{esc(intro["page2_heading"])}</h2>\n'
        f'  {intro_p2}\n'
        f'  <div style="page-break-before:always;break-before:page;">\n'
        f'    <div class="section-kicker">{esc(htu["kicker"])}</div>\n'
        f'    <h2 class="section-heading">{esc(htu["title"])}</h2>\n'
        f'    <p>{esc(htu_lead)}</p>\n'
        f'    {htu_cards}\n'
        f'    <div class="script-card">\n'
        f'      <span class="card-label">{esc(htu["pledge_title"])}</span>\n'
        f'      <ul class="bullet-list" style="margin-bottom:0;">{pledge_li}</ul>\n'
        f'    </div>\n'
        f'  </div>\n'
        f'</section>'
    )
    xhtml_files.append(("intro.xhtml", intro["title"], xhtml_doc(intro["title"], intro_body)))

    # 2f. Field Bingo (Kindle-native Mental Scoreboard — zero fillable checkboxes)
    bingo = meta["bingo"]
    bingo_sub_ebook = "Count how many of these sixteen everyday plot twists you have personally survived. Four or more officially qualifies you as a senior researcher."
    bingo_items = "".join(
        f'<li><span class="reset-num">{idx:02d}.</span> {esc(sq)}</li>'
        for idx, sq in enumerate(bingo["squares"], 1)
    )
    score_rows = "".join(
        f'<p style="margin:0 0 0.35em 0;"><strong>{esc(r["range"])}:</strong> {esc(r["label"])}</p>'
        for r in bingo["score_key"]
    )
    bingo_body = (
        f'<section id="bingo">\n'
        f'  <div class="section-kicker">{esc(bingo["kicker"])}</div>\n'
        f'  <h1 class="section-heading">{esc(bingo["title"])}</h1>\n'
        f'  <p>{esc(bingo_sub_ebook)}</p>\n'
        f'  {use_art(bingo["illustration_id"], "banner")}\n'
        f'  <ul class="bingo-list">{bingo_items}</ul>\n'
        f'  <div class="score-box">{score_rows}</div>\n'
        f'</section>'
    )
    xhtml_files.append(("bingo.xhtml", bingo["title"], xhtml_doc(bingo["title"], bingo_body)))

    def adapt_prompt_for_ebook(text: str) -> str:
        """Convert print write-in phrasing into natural Kindle reflection phrasing."""
        replacements = [
            ("Write one thing that will still be completely fine", "Think of one thing that will still be completely fine"),
            ("List two qualities you actually feel good around", "Notice two qualities you actually feel good around"),
            ("Write two cool or ordinary things your body lets you experience", "Think of two cool or ordinary things your body lets you experience"),
            ("List two quick offline things you can jump straight into", "Pick two quick offline things you can jump straight into"),
            ("Write one calm sentence in your own words you can borrow", "Pick one calm sentence in your own words you can borrow"),
            ("Draft one warm, zero-guilt sentence you can save", "Pick one warm, zero-guilt sentence you can save"),
            ("Pick or write one breezy line that sounds naturally like you", "Pick one breezy line that sounds naturally like you"),
            ("Write one honest, calm sentence you could share", "Think of one honest, calm sentence you could share"),
            ("Jot down two trusted people whose numbers you want locked in your head (write just initials here if you prefer privacy):", "Pick two trusted people whose phone numbers you want memorized before your battery hits 4%."),
            ("Add anything unique to your routine", "Think of anything unique to your routine you should pack"),
            ("Dump one looping worry here right now and tell your brain you\u2019ll review it after breakfast:", "Next time a worry loops at 2 a.m., park it in your phone Notes app or a bedside notepad and review it after breakfast."),
        ]
        out = text
        for old, new in replacements:
            out = out.replace(old, new)
        return out.rstrip(":") + ("." if out.endswith(":") else "")

    # 2g. Chapters 01–07 (Opener + Laws + Reset Lab)
    for ch in chapters:
        parts = [
            f'<section id="{ch["id"]}" epub:type="chapter">',
            '  <div class="chapter-opener">',
            f'    <div class="chapter-kicker">{esc(ch["kicker"])}</div>',
            f'    <h1 class="chapter-title">{esc(ch["title"])}</h1>',
            f'    <div class="chapter-subtitle">{esc(ch["subtitle"])}</div>',
            f'    {use_art(ch["opener_illustration_id"], "opener")}',
            '  </div>',
            f'  <div class="chapter-hook">{esc(ch["opener_hook"])}</div>',
        ]

        for law in ch["laws"]:
            lid = f"law{law['number']:02d}"
            scene_html = "".join(f"<p>{esc(p)}</p>" for p in law["scene"])

            # Visual Anchor: Illustration OR Comparative Card
            anchor = law["recto_anchor"]
            if anchor["type"] == "illustration":
                anchor_html = use_art(anchor["illustration_id"], "spot")
            else:
                cols_html = []
                for col in anchor["columns"]:
                    lis = "".join(f"<li>{esc(it)}</li>" for it in col["items"])
                    cols_html.append(
                        f'<div class="reality-col">'
                        f'<div class="reality-colhead">{esc(col["heading"])}</div>'
                        f'<ul class="reality-list">{lis}</ul>'
                        f'</div>'
                    )
                anchor_html = (
                    f'<div class="reality-card">'
                    f'<div class="reality-card-title">{esc(anchor["title"])}</div>'
                    + "".join(cols_html)
                    + '</div>'
                )

            # 3-Step Plot-Twist Reset
            steps_html = []
            for s_idx, step in enumerate(law["reset_steps"], 1):
                steps_html.append(
                    f'<p class="reset-step"><span class="reset-num">{s_idx:02d}.</span>'
                    f'<span class="reset-title">{esc(step["title"])}</span> {esc(step["detail"])}</p>'
                )

            # Bottom Block: Script OR Kindle-Native Quick Reflection
            bb = law["bottom_block"]
            if bb["type"] == "script":
                lines_html = "".join(f'<p class="script-line">{esc(ln)}</p>' for ln in bb["lines"])
                bottom_html = (
                    f'<div class="script-card">'
                    f'<span class="card-label">{esc(bb["label"])}</span>'
                    f'{lines_html}'
                    f'</div>'
                )
            else:
                refl_label = bb["label"].replace("YOUR TURN", "QUICK REFLECTION")
                refl_text = adapt_prompt_for_ebook(bb["prompt_text"])
                bottom_html = (
                    f'<div class="prompt-card">'
                    f'<span class="card-label">{esc(refl_label)}</span>'
                    f'<p class="prompt-text" style="margin-bottom:0;">{esc(refl_text)}</p>'
                    f'</div>'
                )

            parts.append(
                f'  <article id="{lid}" class="law-section">\n'
                f'    <div class="law-meta"><span class="law-badge">{esc(law["badge"])}</span><span>{esc(law["category"])}</span></div>\n'
                f'    <h2 class="law-headline">{esc(law["headline"])}</h2>\n'
                f'    {scene_html}\n'
                f'    <aside class="brain-check">\n'
                f'      <div class="brain-check-head">THE BRAIN CHECK &#x00B7; {esc(law["brain_check"]["concept"])}</div>\n'
                f'      <p class="brain-check-body">{esc(law["brain_check"]["body"])}</p>\n'
                f'    </aside>\n'
                f'    {anchor_html}\n'
                f'    <div class="reset-block">\n'
                f'      <div class="reset-kicker">THE PLOT-TWIST RESET</div>\n'
                f'      {"".join(steps_html)}\n'
                f'    </div>\n'
                f'    {bottom_html}\n'
                f'  </article>'
            )

        # Chapter Reset Lab (Kindle-native Quick Reference — zero fillable checkboxes or write-in lines)
        lab = ch["reset_lab"]
        lab_check_title = lab["checklist_title"].replace(" (CHECK AS YOU PACK)", "")
        triage_html = "".join(
            f'<div class="triage-item"><span class="triage-crisis">&#x2022;&#x00A0; {esc(row["crisis"])}</span>'
            f'<span>{esc(row["move"])}</span></div>'
            for row in lab["checklist"]
        )
        desk_html = "".join(f"<li>{esc(item)}</li>" for item in lab["desk_resets"])
        lab_prompt_sub = adapt_prompt_for_ebook(lab["prompt_subtitle"])
        parts.append(
            f'  <section class="lab-section">\n'
            f'    <div class="section-kicker">{esc(lab["kicker"])}</div>\n'
            f'    <h2 class="section-heading">{esc(lab["title"])}</h2>\n'
            f'    <p>{esc(lab["intro"])}</p>\n'
            f'    <div class="lab-subhead">{esc(lab_check_title)}</div>\n'
            f'    {triage_html}\n'
            f'    <div class="lab-subhead">{esc(lab["desk_resets_title"])}</div>\n'
            f'    <ul class="bullet-list">{desk_html}</ul>\n'
            f'    <div class="prompt-card">\n'
            f'      <span class="card-label">{esc(lab["prompt_title"])}</span>\n'
            f'      <p class="prompt-text" style="margin-bottom:0;">{esc(lab_prompt_sub)}</p>\n'
            f'    </div>\n'
            f'  </section>\n'
            f'</section>'
        )

        ch_title = f"{ch['kicker']}: {ch['title']}"
        xhtml_files.append((f"{ch['id']}.xhtml", ch_title, xhtml_doc(ch_title, "\n".join(parts))))

    # 2h. Part II: Pocket Emergency Toolkit (Opener + 8 Physical Resets + 18 Scripts + 3-Part Personal Reset Method)
    pr = toolkit["physical_resets"]
    pr_items = pr["page1_items"] + pr["page2_items"]
    pr_html = "".join(
        f'<div class="tk-card">'
        f'<div class="tk-card-title">{esc(it["num"])}. {esc(it["name"])}</div>'
        f'<div class="tk-card-when">USE WHEN: {esc(it["when"])}</div>'
        f'<p style="margin:0;">{esc(it["how"])}</p>'
        f'</div>'
        for it in pr_items
    )

    sb = toolkit["script_bank"]
    sb_groups = sb["page1_groups"] + sb["page2_groups"]
    sb_html = "".join(
        f'<div class="script-bank-group">'
        f'<div class="script-bank-cat">{esc(g["category"])}</div>'
        + "".join(f'<p class="script-line">{esc(ln)}</p>' for ln in g["scripts"])
        + '</div>'
        for g in sb_groups
    )

    # Kindle-native replacement for print write-in pages (zero blank journal templates -> 100% KDP eBook compliant)
    personal_framework_html = (
        '<div class="tk-card">'
        '<div class="tk-card-title">01. Name Your Recurring Plot Twist</div>'
        '<p style="margin:0;">Whenever bad timing hits twice in the same way (like forgetting chargers before away games or freezing during oral quizzes), give it an official Law number in your own head. Naming a pattern shrinks panic immediately because it stops feeling personal.</p>'
        '</div>'
        '<div class="tk-card">'
        '<div class="tk-card-title">02. Pair It With One 60-Second Reset</div>'
        '<p style="margin:0;">Decide in advance which single physical or practical reset from Toolkit 01 fits that situation best, so you never have to invent a plan while adrenaline is peaking.</p>'
        '</div>'
        '<div class="tk-card">'
        '<div class="tk-card-title">03. Keep One Go-To Line in Your Phone Notes</div>'
        '<p style="margin:0;">Save your favorite scripts from this guide (or tweak two words so they sound effortlessly like you) inside a pinned Note on your phone so your calmest voice is always one tap away.</p>'
        '</div>'
    )

    tk_body = (
        f'<section id="toolkit" epub:type="part">\n'
        f'  <div class="chapter-opener">\n'
        f'    <div class="chapter-kicker">{esc(toolkit["kicker"])}</div>\n'
        f'    <h1 class="chapter-title">{esc(toolkit["title"])}</h1>\n'
        f'    <div class="chapter-subtitle">{esc(toolkit["subtitle"])}</div>\n'
        f'    {use_art(toolkit["opener_illustration_id"], "opener")}\n'
        f'  </div>\n'
        f'  <div class="chapter-hook">{esc(toolkit["opener_hook"])}</div>\n'
        f'  <section id="physical-resets" class="lab-section">\n'
        f'    <div class="section-kicker">{esc(pr["kicker"])}</div>\n'
        f'    <h2 class="section-heading">{esc(pr["title"])}</h2>\n'
        f'    <p>{esc(pr["intro"])}</p>\n'
        f'    {pr_html}\n'
        f'  </section>\n'
        f'  <section id="script-bank" class="lab-section">\n'
        f'    <div class="section-kicker">{esc(sb["kicker"])}</div>\n'
        f'    <h2 class="section-heading">{esc(sb["title"])}</h2>\n'
        f'    <p>{esc(sb["intro"])}</p>\n'
        f'    {sb_html}\n'
        f'  </section>\n'
        f'  <section id="personal-reset-method" class="lab-section">\n'
        f'    <div class="section-kicker">TOOLKIT 03 &#x00B7; BEYOND THE 50 LAWS</div>\n'
        f'    <h2 class="section-heading">How to Build Your Own Murphy&#x2019;s Law Resets</h2>\n'
        f'    <p>Fifty laws are just the beginning. Whenever life throws a brand-new plot twist your way, run this quick three-part formula to turn chaos into your next steady habit.</p>\n'
        f'    {personal_framework_html}\n'
        f'  </section>\n'
        f'</section>'
    )
    xhtml_files.append(("toolkit.xhtml", toolkit["title"], xhtml_doc(toolkit["title"], tk_body)))

    # 2i. Back Matter (Closing Letter + US Support Resources + Live Hyperlinked Crisis Index + About Author)
    cl = toolkit["closing_letter"]
    cl_all = [
        p.replace(
            "Keep this field guide somewhere easy to grab: on your nightstand, tossed inside your backpack, or loaned out to a friend having a domino-effect week. Scribble in the margins. Dog-ear the scripts you actually use. Add your own ridiculous laws when new ones strike.",
            "Keep this field guide somewhere easy to grab on your Kindle or phone whenever a domino-effect week hits. Highlight the scripts you actually use. Bookmark the resets you return to most.",
        )
        for p in (cl["page1_paragraphs"] + cl["page2_paragraphs"])
    ]
    cl_paras = "".join(f"<p>{esc(p)}</p>" for p in cl_all)
    sr = toolkit["support_resources"]
    sr_items = "".join(
        f'<div class="resource-item">'
        f'<div class="resource-name">{esc(r["name"])}</div>'
        f'<div class="resource-contact">{esc(r["contact"])}</div>'
        f'<p style="margin:0;">{esc(r["detail"])}</p>'
        f'</div>'
        for r in sr["resources"]
    )
    ci = toolkit["crisis_index"]
    ci_items = []
    for entry in ci["entries"]:
        href = law_href_map[entry["target_id"]]
        law_num = entry["target_id"].replace("law", "Law ")
        ci_items.append(
            f'<li><a href="{href}">{esc(entry["crisis"])}</a>'
            f'<span class="crisis-arrow">&#x2192; {law_num}</span></li>'
        )
    aa = toolkit["about_author"]
    aa_paras = "".join(f"<p>{esc(p)}</p>" for p in aa["paragraphs"])

    bm_body = (
        f'<section id="closing-note">\n'
        f'  <div class="section-kicker">{esc(cl["kicker"])}</div>\n'
        f'  <h1 class="section-heading">{esc(cl["title"])}</h1>\n'
        f'  {cl_paras}\n'
        f'  <div class="signoff-block">\n'
        f'    <div>{esc(cl["signoff"])}</div>\n'
        f'    <div class="signoff-name">{esc(cl["signature"])}</div>\n'
        f'  </div>\n'
        f'  {use_art(cl["illustration_id"], "spot")}\n'
        f'</section>\n'
        f'<section id="resources" class="lab-section">\n'
        f'  <div class="section-kicker">{esc(sr["kicker"])}</div>\n'
        f'  <h2 class="section-heading">{esc(sr["title"])}</h2>\n'
        f'  <p>{esc(sr["intro"])}</p>\n'
        f'  {sr_items}\n'
        f'  <p><strong>{esc(sr["note"])}</strong></p>\n'
        f'</section>\n'
        f'<section id="crisis-index" class="lab-section">\n'
        f'  <div class="section-kicker">{esc(ci["kicker"])}</div>\n'
        f'  <h2 class="section-heading">{esc(ci["title"])}</h2>\n'
        f'  <p>Jump straight to the exact Law for whatever plot twist is happening right now. Tap any entry below:</p>\n'
        f'  <ul class="crisis-list">\n'
        + "\n".join(ci_items)
        + '\n  </ul>\n'
        f'</section>\n'
        f'<section id="about-author" class="lab-section">\n'
        f'  <div class="section-kicker">{esc(aa["kicker"])}</div>\n'
        f'  <h2 class="section-heading">{esc(aa["name"])}</h2>\n'
        f'  {aa_paras}\n'
        f'  <div class="copyright-meta">\n'
        f'    <div><strong>{esc(aa["colophon_title"])}</strong></div>\n'
        f'    <div>Reflowable EPUB 3 Edition &#x00B7; 50 Real-Life Laws &#x00B7; 51 Original Ink Illustrations</div>\n'
        f'    <div>Northstar Field Editions &#x00B7; United States.</div>\n'
        f'  </div>\n'
        f'</section>'
    )
    xhtml_files.append(("backmatter.xhtml", "Closing Note & Resources", xhtml_doc("Closing Note & Resources", bm_body)))

    # 3. Build EPUB 3 Navigation Document (nav.xhtml) + EPUB 2 NCX (toc.ncx)
    nav_entries = [
        ("text/cover.xhtml", "Cover"),
        ("text/title.xhtml", "Title Page"),
        ("text/toc.xhtml", "Contents"),
        ("text/intro.xhtml#intro", "Introduction: Welcome to Murphy's Universe"),
        ("text/bingo.xhtml#bingo", "The Official Murphy's Law Field Bingo"),
    ]
    for ch in chapters:
        nav_entries.append((f"text/{ch['id']}.xhtml#{ch['id']}", f"{ch['kicker']}: {ch['title']}"))
    nav_entries.extend([
        ("text/toolkit.xhtml#toolkit", "Part II: The Pocket Emergency Toolkit"),
        ("text/toolkit.xhtml#physical-resets", "The 60-Second Physical Reset Menu"),
        ("text/toolkit.xhtml#script-bank", "The Master Emergency Text & Comeback Bank"),
        ("text/toolkit.xhtml#personal-reset-method", "How to Build Your Own Murphy's Law Resets"),
        ("text/backmatter.xhtml#closing-note", "Closing Note: You Don't Need a Perfect Tuesday"),
        ("text/backmatter.xhtml#resources", "Real Support Resources (United States)"),
        ("text/backmatter.xhtml#crisis-index", "Quick-Find Crisis Index"),
        ("text/backmatter.xhtml#about-author", "About the Author"),
    ])

    nav_ol = "\n".join(f'      <li><a href="{href}">{esc(label)}</a></li>' for href, label in nav_entries)
    nav_xhtml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en-US" lang="en-US">\n'
        '<head>\n'
        '  <meta charset="UTF-8"/>\n'
        '  <title>Navigation</title>\n'
        '  <link rel="stylesheet" type="text/css" href="styles/epub.css"/>\n'
        '</head>\n'
        '<body>\n'
        '  <nav epub:type="toc" id="toc">\n'
        '    <h1>Table of Contents</h1>\n'
        '    <ol>\n'
        f'{nav_ol}\n'
        '    </ol>\n'
        '  </nav>\n'
        '  <nav epub:type="landmarks" id="landmarks" hidden="">\n'
        '    <h2>Guide</h2>\n'
        '    <ol>\n'
        '      <li><a epub:type="cover" href="text/cover.xhtml">Cover</a></li>\n'
        '      <li><a epub:type="toc" href="text/toc.xhtml">Table of Contents</a></li>\n'
        '      <li><a epub:type="bodymatter" href="text/intro.xhtml#intro">Start Reading</a></li>\n'
        '    </ol>\n'
        '  </nav>\n'
        '</body>\n'
        '</html>\n'
    )

    ncx_points = []
    for play_idx, (href, label) in enumerate(nav_entries, 1):
        ncx_points.append(
            f'    <navPoint id="navPoint-{play_idx}" playOrder="{play_idx}">\n'
            f'      <navLabel><text>{esc(label)}</text></navLabel>\n'
            f'      <content src="{href}"/>\n'
            f'    </navPoint>'
        )
    toc_ncx = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">\n'
        '  <head>\n'
        f'    <meta name="dtb:uid" content="{BOOK_UUID}"/>\n'
        '    <meta name="dtb:depth" content="1"/>\n'
        '    <meta name="dtb:totalPageCount" content="0"/>\n'
        '    <meta name="dtb:maxPageNumber" content="0"/>\n'
        '  </head>\n'
        f'  <docTitle><text>{esc(meta["title"])}</text></docTitle>\n'
        '  <navMap>\n'
        + "\n".join(ncx_points)
        + '\n  </navMap>\n</ncx>\n'
    )

    # 4. Optimize all 51 B&W interior PNGs into memory
    image_blobs: list[tuple[str, str, str, bytes]] = [
        ("cover-image", "images/cover.jpg", "image/jpeg", epub_cover_bytes)
    ]
    for art_id in used_art_ids:
        fname = assets_meta[art_id]["filename"]
        src_path = ASSETS_DIR / fname
        if not src_path.exists():
            raise FileNotFoundError(f"Missing live illustration: {src_path}")
        max_w = 1000 if assets_meta[art_id]["tier"] in ("chapter_opener", "editorial_banner") else 860
        png_bytes = optimize_bw_art_for_kindle(src_path, max_w=max_w)
        image_blobs.append((f"img-{art_id}", f"images/{fname}", "image/png", png_bytes))

    # 5. Build content.opf (EPUB 3.0 Package Document)
    modified_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest_items = [
        '    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '    <item id="css" href="styles/epub.css" media-type="text/css"/>',
    ]
    spine_items = []
    for fname, _, _ in xhtml_files:
        item_id = "doc-" + fname.replace(".xhtml", "")
        manifest_items.append(f'    <item id="{item_id}" href="text/{fname}" media-type="application/xhtml+xml"/>')
        linear_attr = ' linear="no"' if fname == "cover.xhtml" else ""
        spine_items.append(f'    <itemref idref="{item_id}"{linear_attr}/>')

    for img_id, href, mtype, _ in image_blobs:
        props = ' properties="cover-image"' if img_id == "cover-image" else ""
        manifest_items.append(f'    <item id="{img_id}" href="{href}" media-type="{mtype}"{props}/>')

    content_opf = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id" xml:lang="en-US">\n'
        '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'    <dc:identifier id="pub-id">{BOOK_UUID}</dc:identifier>\n'
        f'    <dc:title>{esc(meta["title"])}: {esc(meta["subtitle"])}</dc:title>\n'
        f'    <dc:creator id="creator">{esc(meta["author"])}</dc:creator>\n'
        '    <meta refines="#creator" property="role" scheme="marc:relators">aut</meta>\n'
        '    <dc:language>en-US</dc:language>\n'
        f'    <dc:publisher>{esc(meta["imprint"])}</dc:publisher>\n'
        f'    <dc:rights>Copyright {meta["copyright_year"]} by {esc(meta["author"])}</dc:rights>\n'
        f'    <meta property="dcterms:modified">{modified_iso}</meta>\n'
        '    <meta name="cover" content="cover-image"/>\n'
        '  </metadata>\n'
        '  <manifest>\n'
        + "\n".join(manifest_items)
        + '\n  </manifest>\n'
        '  <spine toc="ncx">\n'
        + "\n".join(spine_items)
        + '\n  </spine>\n'
        '  <guide>\n'
        '    <reference type="cover" title="Cover" href="text/cover.xhtml"/>\n'
        '    <reference type="toc" title="Table of Contents" href="text/toc.xhtml"/>\n'
        '    <reference type="text" title="Start Reading" href="text/intro.xhtml#intro"/>\n'
        '  </guide>\n'
        '</package>\n'
    )

    container_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '  <rootfiles>\n'
        '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>\n'
        '  </rootfiles>\n'
        '</container>\n'
    )

    # 6. Assemble valid EPUB 3 ZIP (mimetype MUST be first & stored uncompressed!)
    css_bytes = (ROOT / "styles/epub.css").read_bytes()
    with zipfile.ZipFile(EPUB_OUT, "w") as zf:
        zf.writestr("mimetype", b"application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.opf", content_opf.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/nav.xhtml", nav_xhtml.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/toc.ncx", toc_ncx.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/styles/epub.css", css_bytes, compress_type=zipfile.ZIP_DEFLATED)

        for fname, _, content in xhtml_files:
            zf.writestr(f"OEBPS/text/{fname}", content.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)

        for _, href, _, blob in image_blobs:
            zf.writestr(f"OEBPS/{href}", blob, compress_type=zipfile.ZIP_DEFLATED)

    epub_mb = EPUB_OUT.stat().st_size / (1024 * 1024)
    cover_kb = KINDLE_COVER_OUT.stat().st_size / 1024
    est_fee = epub_mb * 0.15
    print("\n=== Kindle EPUB 3 Build Complete ===")
    print(f"  EPUB Output    : {EPUB_OUT.relative_to(ROOT)} ({epub_mb:.2f} MB | est. KDP 70% delivery fee: ${est_fee:.2f})")
    print(f"  Kindle Cover   : {KINDLE_COVER_OUT.relative_to(ROOT)} (1600 x 2560 px RGB JPG, {cover_kb:.1f} KB)")
    print(f"  XHTML Sections : {len(xhtml_files)} | Embedded B&W Art: {len(used_art_ids)}/51 + Cover JPG\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
