# 02 — Editorial Art Direction Bible & Master Illustration Prompts

**Project:** *Murphy's Law for Teen Girls* — Emily J. Winters  
**Art Direction Philosophy:** Anti-"Generic AI Slop" • Modern Indie Graphic Memoir & Pure Editorial Ink  
**Print Compliance:** 300 DPI Minimum • Pure `#000000` Ink on Pure `#FFFFFF` White (Interior B&W) • Zero Code-Drawn Illustrations • Prompt Hygiene (IP-Clean & Strictly Affirmative Positives)

---

## 1. Visual Style Bible (Locked Aesthetic Standard)

### 1.1 Why Generic AI Art Fails on KDP (and What We Eliminate)
Competitor `B0GWHHP5NQ` (Veda Sharp) displays every telltale flaw of uncurated AI illustration:
- **Muddy gray airbrushing & plastic 3D shading** that prints blotchy on KDP's uncoated 55 lb paper.
- **Inconsistent faces and line weights** across every page (stick figures beside anime heads beside faceless ovals).
- **Garbled text baked inside raster art** (`"DIDN'T DIDN'T"`, `"You teo!"`, `"the the"`, recycled `"GGRROOWWLL!"`, melted hallway signage).
- **Childish middle-grade cartoon clichés** that alienate 13–17-year-old readers.

### 1.2 The Emily J. Winters Editorial Ink Aesthetic
Our visual identity draws from **contemporary independent literary graphic memoirs and witty editorial spot cartoons** — built on restrained pen economy, subtle deadpan body language, and crisp black-and-white visual wit:

1. **Linework Technique (Interior B&W — 51 Book Assets + Asset 0 Reference Sheet):**
   - **Medium:** Hand-drawn technical fineliner and dip-pen black ink (confident medium outer contours equivalent to Micron 05/08; crisp delicate inner detail lines equivalent to Micron 02/03 for clothing folds, fingers, notebooks, backpacks).
   - **Line Character:** Slightly organic, warm hand-inked line feel — never sterile corporate vector clip art, never messy chicken-scratch sketching.
   - **Contrast Architecture:** **Pure `#000000` black ink on pure `#FFFFFF` white background.** Visual weight and depth come strictly from **selective solid-black ink spotting** (solid black hair mass with crisp white highlight strokes, dark sneakers, phone bezel, backpack, clean ground shadow marks) and **sparse directional ink hatching** only where structural emphasis helps.
   - **KDP B&W Press Discipline:** Every interior PNG is normalized via `/scripts/prep-illustrations.py` so paper whites snap cleanly to pure `#FFFFFF` (eliminating the ~3–5% gray print veil) and dark strokes lock cleanly to crisp `#000000` black.

2. **Strict Wordless Artwork Policy (Mandatory Across All 54 Assets):**
   - Every cover and interior illustration is designed to be **100% visually self-explanatory without a single letter, word, or digit inside the image**.
   - Phone screens, laptop displays, name tags, arrow signs, and notebooks appear as clean blank surfaces or simple geometric icons (e.g., blank chat bubble, three dots `•••`, horizontal empty battery bar outline).
   - All titles, subtitles, bingo squares, labels, captions, and text-message scripts are typeset in **crisp vector HTML/CSS typography** inside our layout engine.

3. **Recurring Protagonist Continuity Sheet ("Asset 0"):**
   To guarantee visual consistency across all 53 book illustrations, **`character_sheet_ref.png`** (Asset 0 — generated first and NOT printed inside the book) locks our recurring 16-year-old protagonist:
   - **Hair:** Medium shoulder-length slightly wavy dark hair rendered as a crisp solid-black ink mass with 2–3 clean white curving highlight strokes, styled casually half-up with a simple claw clip or tucked behind one ear.
   - **Face & Expression:** Minimalist editorial features — expressive curved eyebrows, crisp small dot-and-lid eyes, understated deadpan, sheepish, or calm wry expressions. Visual humor relies on **posture, eyebrows, and timing**.
   - **Proportions & Wardrobe:** Realistic slender-average teenage proportions (~6.5 heads tall), relaxed oversized crewneck sweatshirt or plain open cardigan, straight-leg jeans, classic low-top canvas sneakers, optional plain canvas backpack or tote bag.

4. **Cover Art Direction (Full-Color Modern YA — 2 Assets):**
   - **Palette (Restrained 3-Spot Matte Risograph / Flat Editorial Gouache on Warm Cream):**
     - Ground: **Warm Editorial Cream (`#FAF5EC`)** — stands out cleanly against Amazon's `#FFFFFF` search background and evokes tactile modern bookstore editions.
     - Linework & Deep Ink: **Deep Editorial Ink Navy-Charcoal (`#1B1F3B`)**.
     - Accent 1: **Editorial Coral-Vermilion (`#E85D4A`)**.
     - Accent 2: **Warm Marigold (`#F2B84B`)**.
     - Accent 3: **Muted Sage-Teal (`#3D9A8B`)**.
   - **Cover Negative Space Discipline:** Upper **42%** and lower **8%** of `cover_front.png` remain completely open, solid warm cream (`#FAF5EC`) space so vector typography (`Murphy's Law for Teen Girls`, full official subtitle, and `Emily J. Winters`) sits with spotless bookstore balance.

---

## 2. Technical Print Specs & Automated Prep Pipeline (`/scripts/prep-illustrations.py`)

Every generated image placed in `/assets/illustrations/` is validated and prepared via `python3 scripts/prep-illustrations.py`:

| Asset Tier | Print Size (in) | Min Pixels @ 300 DPI | Recommended Gen Size | Aspect Ratio | Color Space & Format | Background |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **`character_sheet_ref`** *(Asset 0 — Ref Only)* | `8.00 × 5.33 in` | `2400 × 1600 px` | `2400 × 1600 px` | `3:2` | Grayscale Pure B&W PNG | Pure `#FFFFFF` White |
| **`cover_front`** *(×1)* | `6.125 × 9.25 in` | `1838 × 2775 px` | `2048 × 3072 px` | `2:3` | 8-bit sRGB PNG (CMYK-safe gamut) | Solid `#FAF5EC` Warm Cream |
| **`cover_back_spot`** *(×1)* | `2.00 × 2.00 in` | `600 × 600 px` | `1024 × 1024 px` | `1:1` | 8-bit sRGB PNG | Solid `#FAF5EC` Warm Cream |
| **`chapter_opener`** *(×9)* | `4.20 × 3.50 in` | `1260 × 1050 px` | `1536 × 1280 px` | `6:5` | Grayscale Pure B&W PNG | Pure `#FFFFFF` White |
| **`editorial_banner`** *(×1)* | `4.20 × 1.40 in` | `1260 × 420 px` | `1800 × 600 px` | `3:1` | Grayscale Pure B&W PNG | Pure `#FFFFFF` White |
| **`law_spot`** *(×41 — 40 Laws + Closing)* | `3.60 × 2.40 in` | `1080 × 720 px` | `1536 × 1024 px` | `3:2` | Grayscale Pure B&W PNG | Pure `#FFFFFF` White |

### What `/scripts/prep-illustrations.py` Enforces Automatically
1. **300 DPI Resolution Gate:** Verifies actual pixel width/height against each manifest asset's exact `print_width_in × 300` and `print_height_in × 300` requirement; flags undersized images immediately.
2. **Pure White `#FFFFFF` Background Clip (Interior B&W):** Converts interior artwork cleanly to 8-bit Grayscale (`L`) and clips near-white pixels (`≥ 238`) directly to `255` (`#FFFFFF`), guaranteeing **0% K background ink** on KDP presses (zero faint gray rectangular print boxes).
3. **Pure Black `#000000` Ink Contrast Curve:** Deepens dark ink strokes (`≤ 45` → `0` `#000000`) while smoothly preserving crisp anti-aliased edges between `46` and `237` so lines print razor-sharp at 300 DPI without jagged stair-stepping.
4. **Border Purity Audit & DPI Tagging:** Verifies outer border pixels are `≥ 99.5%` pure `#FFFFFF` and writes exact `dpi=(300, 300)` PNG `pHYs` metadata.

---

## 3. Prompt Hygiene: IP-Clean Positive Style Anchors & Strict Negative Prompts

> **Rule of Prompt Hygiene:** Positive style anchors and scene prompts describe **exclusively what IS visible** using pure stylistic language (zero living artist names, zero real publisher trademarks, zero "pink-elephant" prohibition lists). All exclusions live strictly inside the dedicated `negative` parameters below.

### 3.1 Interior B&W Ink — Positive Master Style Prefix
> `Modern independent literary graphic-memoir ink illustration on a pure solid #FFFFFF white background, dry editorial spot-cartoon sensibility. Crisp hand-drawn black fineliner ink linework (#000000) with confident medium outer contours, delicate inner detail lines, and selective solid-black ink spotting for strong contrast on hair, shoes, and small accents. Recurring protagonist: relatable 16-year-old teenage girl with wavy shoulder-length solid-black hair with clean white highlight lines, casual claw clip, minimalist expressive dot-and-lid eyes, dry understated expression, relaxed oversized crewneck sweatshirt, straight-leg jeans, and low-top canvas sneakers. Floating unframed vignette surrounded by generous clean open white space, crisp high-contrast black ink on pure white paper, blank uncluttered surfaces.`

### 3.2 Interior B&W Ink — Strict Negative Prompt
> `color, gray wash, gray background, off-white paper tint, gradients, watercolor, soft shading, airbrush, halftone dots, 3D render, glossy lighting, plastic skin, anime eyes, chibi, overly cute cartoon, childish clip art, panel borders, rectangular frame, speech bubble text, text, letters, numbers, words, labels, signage, watermark, signature, emojis, floating hearts, lightning bolts, tie-dye, cluttered background, realistic photography`

### 3.3 Cover Full-Color Editorial — Positive Master Style Prefix
> `Modern contemporary YA trade-book editorial cover illustration with an independent graphic-memoir aesthetic. Crisp hand-drawn deep navy-charcoal ink linework (#1B1F3B) paired with flat matte risograph-gouache spot colors strictly limited to warm coral-vermilion (#E85D4A), marigold yellow (#F2B84B), and muted sage-teal (#3D9A8B) on a clean solid warm cream paper background (#FAF5EC). Relatable 16-year-old girl with wavy shoulder-length dark ink hair with claw clip, wry calm half-smirk, minimalist editorial eyes, relaxed striped crewneck sweater, straight-leg jeans, and classic low-top canvas sneakers. Sophisticated ages 13–17 bookstore tone, generous clean warm cream negative space, flat matte tonal elegance.`

### 3.4 Cover Full-Color Editorial — Strict Negative Prompt
> `text, letters, numbers, digits, words, book title, author name, watermark, signage, labels, speech bubbles, tie-dye, school hallway background, lockers, melted posters, emojis, floating hearts, lightning bolts, glossy 3D render, neon rainbow palette, childish middle-grade cartoon, busy cluttered background, drop shadows, photorealistic lighting`

---

## 4. Asset 0 — Master Character Continuity Sheet (Reference Only, Not Printed)

0. **`character_sheet_ref.png`** — *Master Protagonist Turnaround & Expression Reference* (`2400 × 1600 px` | `3:2` | Grayscale Pure B&W)
   - **Purpose:** Generate and approve this sheet **first**, then supply it as the *character reference image (`--cref` / reference input)* when producing all 34 book illustrations.
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Clean landscape character turnaround reference sheet (3:2) floating neatly on pure solid #FFFFFF white background. Left and center zones display three aligned full-body standing views of our recurring 16-year-old protagonist wearing her plain oversized crewneck sweatshirt, straight-leg jeans, low-top canvas sneakers, and wavy shoulder-length solid-black hair pinned half-up with a small claw clip: front view standing relaxed with hands in pockets, three-quarter view with a plain canvas backpack slung on one shoulder, and clean side-profile view. Right zone displays three crisp bust-up expression studies stacked vertically with identical line weight: top — dry unimpressed deadpan stare with one flat eyebrow; middle — awkward sheepish side-eye glance; bottom — calm, amused wry half-smile. Generous open white spacing between figures, completely clean unmarked white margins.`

---

## 5. Complete 53-Asset Book Illustration Manifest & Clean Positive Prompts

> **Single Source of Truth:** Every filename, exact pixel spec at 300 DPI, page placement, and prompt below is mirrored verbatim in `/data/illustrations-manifest.json` (`53` book assets = `2` cover color + `51` interior B&W; `40/50 = 80%` of Laws illustrated).

### Tier A — Cover Assets (Full-Color Editorial — 2 Assets)

1. **`cover_front.png`** — *Front Cover Full-Bleed Editorial Artwork* (`6.125 × 9.25 in` | `1838 × 2775 px` @ 300 DPI | `2:3`)
   - **Prompt:** `[COVER COLOR POSITIVE PREFIX] Full vertical book cover composition (2:3). The upper 42% of the canvas and the bottom 8% strip are completely open, clean, solid warm cream (#FAF5EC) negative space reserved for separate typographic layout. Centered in the lower editorial zone (between 42% and 92% vertical height), our 16-year-old protagonist stands calmly facing forward with a relaxed, amused deadpan half-smirk, holding an iced coffee cup in one hand and a plain coral spiral notebook tucked under her other arm, one sneaker shoelace visibly untied. Arranged sparsely around her in balanced editorial poise are four small everyday mishaps: one compact sage-teal raincloud releasing three crisp ink raindrops directly above her head, a marigold highlighter tumbling mid-air, two drifting blank loose-leaf notebook sheets, and a tilted smartphone displaying an empty horizontal rectangular battery outline with one thin coral sliver at the left end. Clean flat matte risograph-gouache elegance surrounded by generous warm cream breathing room.`

2. **`cover_back_spot.png`** — *Back Cover Closing Spot Vignette* (`2.00 × 2.00 in` | `600 × 600 px` @ 300 DPI | `1:1`)
   - **Prompt:** `[COVER COLOR POSITIVE PREFIX] Small centered square spot vignette floating cleanly on solid warm cream (#FAF5EC) background. A tidy stack of two closed plain notebooks, an iced coffee cup with a straw, a small hair claw clip, and a single marigold paper airplane arching gracefully overhead along a delicate dotted ink trail. Generous open warm cream margin all around.`

---

### Tier B — Large Editorial Opener Plates (B&W Pure Ink — 9 Assets, `4.20 × 3.50 in` | `1260 × 1050 px` @ 300 DPI | `6:5`)

3. **`intro_opener.png`** — *Introduction Opener (p. 7)*
4. **`ch01_opener.png`** — *Chapter 1: School, Deadlines & Classroom Disasters (p. 11)*
5. **`ch02_opener.png`** — *Chapter 2: Friendships, Group Chats & Social Static (p. 27)*
6. **`ch03_opener.png`** — *Chapter 3: Crushes, Awkwardness & Hallway Physics (p. 43)*
7. **`ch04_opener.png`** — *Chapter 4: Family, Curfews & Household Drama (p. 59)*
8. **`ch05_opener.png`** — *Chapter 5: Phones, Social Media & Digital Chaos (p. 75)*
9. **`ch06_opener.png`** — *Chapter 6: Bodies, Periods, Outfits & Bad Hair Days (p. 91)*
10. **`ch07_opener.png`** — *Chapter 7: Overthinking, Panic & 2 A.M. Brain Spirals (p. 107)*
11. **`toolkit_opener.png`** — *Part II: The Pocket Emergency Toolkit (p. 125)*

---

### Tier C — Editorial Banner & Closing Vignette (B&W Pure Ink — 2 Assets)

12. **`bingo_header.png`** — *Field Bingo Header Banner (p. 10)* (`4.20 × 1.40 in` | `1260 × 420 px` @ 300 DPI | `3:1`)
13. **`closing_vignette.png`** — *Closing Letter Spot Vignette (p. 133)* (`3.60 × 2.40 in` | `1080 × 720 px` @ 300 DPI | `3:2`)

---

### Tier D — Interior Chapter-Law Spot Illustrations (B&W Pure Ink — 40 Assets = 80% of 50 Laws, `3.60 × 2.40 in` | `1080 × 720 px` @ 300 DPI | `3:2`)

*Full affirmative prompts for all 40 Law spots (including the 19 newly illustrated Laws and 3 upgraded regeneration prompts for `ch03_spot01`, `ch04_spot01`, and `ch05_spot01`) live authoritatively in `/data/illustrations-manifest.json` (`schema_version 1.2.0`).*

- **Chapter 1 (5 Spots; Cards kept on Laws 02 & 03):** `ch01_spot01.png` (Law 01, p. 13), `ch01_spot02.png` (Law 04, p. 19), `ch01_spot04.png` (Law 05, p. 21), `ch01_spot03.png` (Law 06, p. 23), `ch01_spot05.png` (Law 07, p. 25).
- **Chapter 2 (6 Spots; Card kept on Law 10):** `ch02_spot01.png` (Law 08, p. 29), `ch02_spot04.png` (Law 09, p. 31), `ch02_spot02.png` (Law 11, p. 35), `ch02_spot05.png` (Law 12, p. 37), `ch02_spot03.png` (Law 13, p. 39), `ch02_spot06.png` (Law 14, p. 41).
- **Chapter 3 (6 Spots; Card kept on Law 19):** `ch03_spot01.png` (Law 15, p. 45 — tight bust-up regen), `ch03_spot04.png` (Law 16, p. 47), `ch03_spot05.png` (Law 17, p. 49), `ch03_spot02.png` (Law 18, p. 51), `ch03_spot03.png` (Law 20, p. 55), `ch03_spot06.png` (Law 21, p. 57).
- **Chapter 4 (5 Spots; Cards kept on Laws 23 & 26):** `ch04_spot01.png` (Law 22, p. 61 — pure ink blank-binder regen), `ch04_spot04.png` (Law 24, p. 65), `ch04_spot02.png` (Law 25, p. 67), `ch04_spot03.png` (Law 27, p. 71), `ch04_spot05.png` (Law 28, p. 73).
- **Chapter 5 (6 Spots; Card kept on Law 33):** `ch05_spot01.png` (Law 29, p. 77 — hands-only close-up regen), `ch05_spot04.png` (Law 30, p. 79), `ch05_spot05.png` (Law 31, p. 81), `ch05_spot02.png` (Law 32, p. 83), `ch05_spot03.png` (Law 34, p. 87), `ch05_spot06.png` (Law 35, p. 89).
- **Chapter 6 (5 Spots; Cards kept on Laws 40 & 42):** `ch06_spot01.png` (Law 36, p. 93), `ch06_spot04.png` (Law 37, p. 95), `ch06_spot05.png` (Law 38, p. 97), `ch06_spot02.png` (Law 39, p. 99), `ch06_spot03.png` (Law 41, p. 103).
- **Chapter 7 (7 Spots; Card kept on Law 45):** `ch07_spot01.png` (Law 43, p. 109), `ch07_spot04.png` (Law 44, p. 111), `ch07_spot02.png` (Law 46, p. 115), `ch07_spot05.png` (Law 47, p. 117), `ch07_spot06.png` (Law 48, p. 119), `ch07_spot03.png` (Law 49, p. 121), `ch07_spot07.png` (Law 50, p. 123).
