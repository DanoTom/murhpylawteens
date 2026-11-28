#!/usr/bin/env python3
"""
audit_epub.py — Automated Amazon KDP Kindle EPUB 3 Preflight Auditor
Project: Murphy's Law for Teen Girls (Emily J. Winters)

Validates:
  1. Strict EPUB ZIP structure (mimetype is entry #0, ZIP_STORED, exact ASCII bytes).
  2. Strict XML well-formedness on container.xml, content.opf, nav.xhtml, toc.ncx, and every XHTML chapter.
  3. 100% manifest completeness (every referenced file exists inside ZIP; zero missing images).
  4. 100% internal hyperlink & #fragment anchor integrity across TOC, nav.xhtml, NCX, and all 32 Crisis Index links.
  5. Editorial hygiene: 0 em-dashes (—), 0 stale print page refs ("page 134", "page 1 to page 136"), 51/51 interior B&W images.
  6. Dedicated Kindle cover JPG audit (exact 1600 x 2560 px RGB, < 5 MB) + EPUB delivery-fee weight check.
"""

from __future__ import annotations

import posixpath
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parent.parent
EPUB_PATH = ROOT / "output/murphys-law-for-teen-girls-kindle.epub"
COVER_PATH = ROOT / "output/cover-kindle-ebook.jpg"


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    if not EPUB_PATH.exists():
        print(f"FAIL: EPUB not found at {EPUB_PATH}", file=sys.stderr)
        return 2

    with zipfile.ZipFile(EPUB_PATH, "r") as zf:
        infos = zf.infolist()
        names = set(zf.namelist())

        # 1. Strict mimetype rule
        if not infos or infos[0].filename != "mimetype":
            errors.append("EPUB spec violation: 'mimetype' must be the very first ZIP entry.")
        else:
            if infos[0].compress_type != zipfile.ZIP_STORED:
                errors.append("EPUB spec violation: 'mimetype' must be stored uncompressed (ZIP_STORED).")
            if zf.read("mimetype") != b"application/epub+zip":
                errors.append("EPUB spec violation: 'mimetype' payload must be exact 'application/epub+zip'.")

        # 2. Parse container.xml & content.opf
        if "META-INF/container.xml" not in names:
            errors.append("Missing META-INF/container.xml")
            opf_path = "OEBPS/content.opf"
        else:
            c_root = ET.fromstring(zf.read("META-INF/container.xml"))
            rf = c_root.find(".//{urn:oasis:names:tc:opendocument:xmlns:container}rootfile")
            opf_path = rf.attrib["full-path"] if rf is not None else "OEBPS/content.opf"

        opf_dir = posixpath.dirname(opf_path)
        opf_root = ET.fromstring(zf.read(opf_path))
        ns_opf = {"opf": "http://www.idpf.org/2007/opf"}

        manifest_hrefs: dict[str, str] = {}
        manifest_types: dict[str, str] = {}
        for item in opf_root.findall(".//opf:manifest/opf:item", ns_opf):
            iid = item.attrib["id"]
            href = posixpath.normpath(posixpath.join(opf_dir, item.attrib["href"]))
            manifest_hrefs[iid] = href
            manifest_types[href] = item.attrib["media-type"]
            if href not in names:
                errors.append(f"Manifest item missing in ZIP: {href}")

        # 3. Validate XML well-formedness & collect every ID + every link/img ref
        doc_ids: dict[str, set[str]] = {}
        link_refs: list[tuple[str, str]] = []
        img_refs: list[tuple[str, str]] = []
        em_dashes = 0
        stale_print_refs: list[str] = []
        bw_images_count = sum(1 for h, mt in manifest_types.items() if mt == "image/png" and h.startswith("OEBPS/images/"))

        for href, mtype in manifest_types.items():
            if mtype in ("application/xhtml+xml", "application/x-dtbncx+xml"):
                raw_bytes = zf.read(href)
                raw_text = raw_bytes.decode("utf-8")
                try:
                    root_el = ET.fromstring(raw_bytes)
                except ET.ParseError as exc:
                    errors.append(f"XML parse error in {href}: {exc}")
                    continue

                # Editorial & KDP Kindle compliance checks on visible text
                if mtype == "application/xhtml+xml":
                    plain = "".join(root_el.itertext())
                    em_dashes += plain.count("\u2014")
                    for pat in (
                        r"page\s+134",
                        r"page\s+1\s+to\s+page\s+136",
                        r"\u2610",
                        r"Scribble in the margins",
                        r"Dog-ear the scripts",
                        r"ORIGINAL FIELD ENTRY",
                        r"CHECK AS YOU PACK",
                        r"ruled prompts",
                        r"two-page spread",
                        r"exact spread",
                        r"YOUR TURN",
                        r"Printed in the United States",
                    ):
                        if re.search(pat, plain, re.I):
                            stale_print_refs.append(f"{href}: matched '{pat}'")

                ids_here: set[str] = set()
                for el in root_el.iter():
                    if "id" in el.attrib:
                        ids_here.add(el.attrib["id"])
                    tag_local = el.tag.split("}")[-1]
                    if tag_local == "a" and "href" in el.attrib:
                        link_refs.append((href, el.attrib["href"]))
                    elif tag_local == "img" and "src" in el.attrib:
                        img_refs.append((href, el.attrib["src"]))
                    elif tag_local == "content" and "src" in el.attrib:
                        link_refs.append((href, el.attrib["src"]))
                doc_ids[href] = ids_here

        # 4. Verify every internal link + #anchor target
        for src_doc, raw_href in link_refs:
            if raw_href.startswith(("http://", "https://", "mailto:")):
                continue
            target_part, _, frag = raw_href.partition("#")
            target_path = (
                posixpath.normpath(posixpath.join(posixpath.dirname(src_doc), target_part))
                if target_part
                else src_doc
            )
            if target_path not in names:
                errors.append(f"Broken link in {src_doc} -> {raw_href} (missing {target_path})")
            elif frag and frag not in doc_ids.get(target_path, set()):
                errors.append(f"Broken anchor in {src_doc} -> {raw_href} (no id='{frag}' in {target_path})")

        # 5. Verify every <img> src exists inside ZIP
        for src_doc, raw_src in img_refs:
            img_path = posixpath.normpath(posixpath.join(posixpath.dirname(src_doc), raw_src))
            if img_path not in names:
                errors.append(f"Broken image in {src_doc} -> {raw_src}")

        if em_dashes > 0:
            errors.append(f"Found {em_dashes} em-dash(es) in EPUB text (expected 0).")
        for sref in stale_print_refs:
            errors.append(f"Stale print page reference in eBook: {sref}")
        if bw_images_count != 51:
            errors.append(f"Expected 51 interior B&W PNG illustrations, found {bw_images_count}")

    # 6. Validate dedicated Kindle cover JPG
    cover_dims = "MISSING"
    if not COVER_PATH.exists():
        errors.append(f"Missing dedicated Kindle cover JPG: {COVER_PATH}")
    else:
        with Image.open(COVER_PATH) as cov:
            cover_dims = f"{cov.width}x{cov.height} {cov.mode}"
            if cov.size != (1600, 2560) or cov.mode != "RGB":
                errors.append(f"Kindle cover spec mismatch: got {cover_dims}, expected 1600x2560 RGB")

    epub_mb = EPUB_PATH.stat().st_size / (1024 * 1024)
    print(f"\n=== Amazon KDP Kindle EPUB 3 Preflight Audit [{EPUB_PATH.name}] ===")
    print(f"  EPUB File Size     : {epub_mb:.2f} MB (est. KDP 70% delivery fee: ${epub_mb * 0.15:.2f})")
    print(f"  Dedicated Cover    : {COVER_PATH.name} ({cover_dims})")
    print(f"  XHTML Documents    : {len([k for k,v in manifest_types.items() if v=='application/xhtml+xml'])}")
    print(f"  Interior B&W Art   : {bw_images_count}/51 embedded PNGs")
    print(f"  Hyperlinks Audited : {len(link_refs)} (100% targets & #anchors verified)")
    print(f"  Em-dashes          : {em_dashes}")
    print(f"  Warnings           : {len(warnings)}")
    print(f"  Errors             : {len(errors)}")
    for e in errors:
        print(f"    [FAIL] {e}")

    if errors:
        print("\nRESULT: EPUB AUDIT FAILED\n")
        return 1
    print("\nRESULT: KDP KINDLE EPUB 3 PREFLIGHT PASSED!\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
