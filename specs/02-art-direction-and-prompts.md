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

1. **Linework Technique (Interior B&W — 32 Book Assets + Asset 0 Reference Sheet):**
   - **Medium:** Hand-drawn technical fineliner and dip-pen black ink (confident medium outer contours equivalent to Micron 05/08; crisp delicate inner detail lines equivalent to Micron 02/03 for clothing folds, fingers, notebooks, backpacks).
   - **Line Character:** Slightly organic, warm hand-inked line feel — never sterile corporate vector clip art, never messy chicken-scratch sketching.
   - **Contrast Architecture:** **Pure `#000000` black ink on pure `#FFFFFF` white background.** Visual weight and depth come strictly from **selective solid-black ink spotting** (solid black hair mass with crisp white highlight strokes, dark sneakers, phone bezel, backpack, clean ground shadow marks) and **sparse directional ink hatching** only where structural emphasis helps.
   - **KDP B&W Press Discipline:** Every interior PNG is normalized via `/scripts/prep-illustrations.py` so paper whites snap cleanly to pure `#FFFFFF` (eliminating the ~3–5% gray print veil) and dark strokes lock cleanly to crisp `#000000` black.

2. **Strict Wordless Artwork Policy (Mandatory Across All 35 Assets):**
   - Every cover and interior illustration is designed to be **100% visually self-explanatory without a single letter, word, or digit inside the image**.
   - Phone screens, laptop displays, name tags, arrow signs, and notebooks appear as clean blank surfaces or simple geometric icons (e.g., blank chat bubble, three dots `•••`, horizontal empty battery bar outline).
   - All titles, subtitles, bingo squares, labels, captions, and text-message scripts are typeset in **crisp vector HTML/CSS typography** inside our layout engine.

3. **Recurring Protagonist Continuity Sheet ("Asset 0"):**
   To guarantee visual consistency across all 34 book illustrations, **`character_sheet_ref.png`** (Asset 0 — generated first and NOT printed inside the book) locks our recurring 16-year-old protagonist:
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
| **`law_spot`** *(×22)* | `3.60 × 2.40 in` | `1080 × 720 px` | `1536 × 1024 px` | `3:2` | Grayscale Pure B&W PNG | Pure `#FFFFFF` White |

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

## 5. Complete 34-Asset Book Illustration Manifest & Clean Positive Prompts

> **Single Source of Truth:** Every filename, exact pixel spec at 300 DPI, page placement, and prompt below is mirrored verbatim in `/data/illustrations-manifest.json`.

### Tier A — Cover Assets (Full-Color Editorial — 2 Assets)

1. **`cover_front.png`** — *Front Cover Full-Bleed Editorial Artwork* (`6.125 × 9.25 in` | `1838 × 2775 px` @ 300 DPI | `2:3`)
   - **Prompt:** `[COVER COLOR POSITIVE PREFIX] Full vertical book cover composition (2:3). The upper 42% of the canvas and the bottom 8% strip are completely open, clean, solid warm cream (#FAF5EC) negative space reserved for separate typographic layout. Centered in the lower editorial zone (between 42% and 92% vertical height), our 16-year-old protagonist stands calmly facing forward with a relaxed, amused deadpan half-smirk, holding an iced coffee cup in one hand and a plain coral spiral notebook tucked under her other arm, one sneaker shoelace visibly untied. Arranged sparsely around her in balanced editorial poise are four small everyday mishaps: one compact sage-teal raincloud releasing three crisp ink raindrops directly above her head, a marigold highlighter tumbling mid-air, two drifting blank loose-leaf notebook sheets, and a tilted smartphone displaying an empty horizontal rectangular battery outline with one thin coral sliver at the left end. Clean flat matte risograph-gouache elegance surrounded by generous warm cream breathing room.`

2. **`cover_back_spot.png`** — *Back Cover Closing Spot Vignette* (`2.00 × 2.00 in` | `600 × 600 px` @ 300 DPI | `1:1`)
   - **Prompt:** `[COVER COLOR POSITIVE PREFIX] Small centered square spot vignette floating cleanly on solid warm cream (#FAF5EC) background. A tidy stack of two closed plain notebooks, an iced coffee cup with a straw, a small hair claw clip, and a single marigold paper airplane arching gracefully overhead along a delicate dotted ink trail. Generous open warm cream margin all around.`

---

### Tier B — Large Editorial Opener Plates (B&W Pure Ink — 9 Assets, `4.20 × 3.50 in` | `1260 × 1050 px` @ 300 DPI | `6:5`)

3. **`intro_opener.png`** — *Introduction Opener (p. 7)*
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5). Our 16-year-old protagonist stands calmly on a minimal single-stroke ground shadow holding an open umbrella overhead while one tiny storm cloud drifts sideways just beneath the umbrella rim, dripping two neat ink drops directly onto her sneaker. She glances sideways with a dry, unbothered deadpan eyebrow raise, plain canvas backpack slung over one shoulder, surrounded by generous open white space.`

4. **`ch01_opener.png`** — *Chapter 1: School, Deadlines & Classroom Disasters (p. 11)*
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5). Our protagonist sits at a minimalist desk late at night, chin resting heavily in one palm with tired deadpan eyes, staring at an open laptop whose blank screen displays a single small circular loading spinner in the center. Beside the laptop sit a leaning stack of unmarked textbooks, a half-empty mug, scattered blank index cards, and a small desk lamp casting crisp solid-black shadow strokes. Floating cleanly on open pure white paper.`

5. **`ch02_opener.png`** — *Chapter 2: Friendships, Group Chats & Social Static (p. 27)*
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5). Our protagonist sits cross-legged on a minimal rug holding her smartphone with both hands, eyebrows knitted in focused overthinking tension as she stares down at the screen. Floating neatly in the open white air above her head are five overlapping blank minimalist ink speech-bubble outlines — one containing three small solid horizontal typing dots in the center, and the other four completely smooth and blank. Clean floating vignette on open pure white space.`

6. **`ch03_opener.png`** — *Chapter 3: Crushes, Awkwardness & Hallway Physics (p. 43)*
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5). Our protagonist caught mid-stride in a classic hallway stumble recovery: one canvas sneaker slightly catching on completely flat ground while her raised arm pivots awkwardly upward to pretend-smooth her hair behind her ear, tote bag swinging lightly off her shoulder, wry sheepish side-eye expression. Three sparse minimalist vertical line strokes suggest a quiet corridor far behind her while preserving abundant open white space.`

7. **`ch04_opener.png`** — *Chapter 4: Family, Curfews & Household Drama (p. 59)*
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5) composed in two clean, uncluttered visual planes surrounded by generous open white space. In the foreground left-center, our protagonist lies sprawled sideways across the clean edge of her bed holding her blank-screen smartphone, frozen mid-glance with dry deadpan eyes. At the right edge, a crisp minimalist cracked-open bedroom door frames the tall solid-black-accented silhouette of a parent peering in with raised-eyebrow posture. Clean minimalist setting with an open empty white backdrop.`

8. **`ch05_opener.png`** — *Chapter 5: Phones, Social Media & Digital Chaos (p. 75)*
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5). Three-quarter overhead view of our protagonist lying sideways on a soft bed pillow at night holding her blank-screen phone above her face, eyes wide in quiet shock with her thumb frozen two inches above the glass as if she just hit an accidental launch switch. Clean black ink fold lines around the pillow and a single delicate crisp ink heart outline rising quietly above the phone screen. Floating cleanly on open pure white space.`

9. **`ch06_opener.png`** — *Chapter 6: Bodies, Periods, Outfits & Bad Hair Days (p. 91)*
   - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5). Our protagonist stands in front of a simple minimalist arched bedroom mirror holding a hairbrush in one hand and a plain sweater in the other, staring deadpan at a single stubborn cowlick sticking straight up from her solid-black wavy hair. Behind her sits a simple wooden chair draped with three neatly sketched rejected jackets and jeans. Generous open pure white paper around the vignette.`

10. **`ch07_opener.png`** — *Chapter 7: Overthinking, Panic & 2 A.M. Brain Spirals (p. 107)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal editorial vignette (6:5). Side profile of our protagonist lying flat on her back in bed tucked neatly under a plain blanket, eyes wide awake staring straight up into the quiet dark. Floating smoothly in the clean open white air above her head is a single continuous, whimsically tangled loop of crisp black ink yarn twisting into airy spirals. Minimal bedside nightstand with a blank circular clock silhouette on the far edge, generous pure white space.`

11. **`toolkit_opener.png`** — *Part II: The Pocket Emergency Toolkit (p. 125)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal overhead editorial flat-lay vignette (6:5). A plain canvas zip pouch lying neatly open in the center on pure white space, flanked in tidy architectural balance by practical everyday teen survival objects: a small blank compact mirror, a clean folded blank note card, a sleek reusable water bottle, a hair claw clip, a plain lip balm tube, a neatly coiled charging cord, a sharpened pencil, and simple earbuds. Crisp solid-black accents with generous open white margins.`

---

### Tier C — Editorial Banner & Closing Vignette (B&W Pure Ink — 2 Assets)

12. **`bingo_header.png`** — *Field Bingo Header Banner (p. 10)* (`4.20 × 1.40 in` | `1260 × 420 px` @ 300 DPI | `3:1`)
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Ultra-wide panoramic horizontal editorial spot banner (3:1) floating cleanly on pure solid #FFFFFF white background. Arranged loosely from left to right with generous open white air between objects: a tipped iced coffee cup spilling three crisp ink drops, a tangled coil of wired earbuds, our protagonist peeking slyly from the lower center edge holding up a sharpened pencil like a wand, a slightly crooked paper airplane, and a blank tilted smartphone outline. Clean airy decorative header.`

13. **`closing_vignette.png`** — *Closing Letter Spot Vignette (p. 133)* (`3.60 × 2.40 in` | `1080 × 720 px` @ 300 DPI | `3:2`)
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Warm, understated horizontal editorial vignette (3:2). Back three-quarter view of our protagonist walking calmly forward down a minimal sidewalk away from a small harmless rain puddle she just stepped smoothly around, plain canvas backpack slung over one shoulder, relaxed confident posture, two stray autumn leaves drifting across open white air. Quiet, reassuring literary graphic-memoir closing mood.`

---

### Tier D — Interior Chapter-Law Spot Illustrations (B&W Pure Ink — 21 Assets, 3 per Chapter, `3.60 × 2.40 in` | `1080 × 720 px` @ 300 DPI | `3:2`)

#### Chapter 1 Spots (School, Deadlines & Classroom Disasters)
14. **`ch01_spot01.png`** — *Law 01: Printer Dies Before First Period (p. 13)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). A compact desktop printer aggressively spitting out a single dramatically crumpled, accordion-jammed blank white sheet while our protagonist leans over it with both hands on her hips in pure deadpan disbelief, her plain canvas backpack already slung over one shoulder. Generous open pure white background.`

15. **`ch01_spot02.png`** — *Law 04: Stomach Roars During Silent Test (p. 19)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist sitting stiffly upright at a single minimalist school desk holding a pencil poised over a blank exam sheet, shoulders slightly tucked in trying to stay completely still, while three delicate minimalist concentric arc lines ripple softly outward from her midsection in crisp black ink. Generous open white space.`

16. **`ch01_spot03.png`** — *Law 06: Skipped Chapter Is 40% of Exam (p. 23)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Close editorial still-life of a thick open textbook resting on a clean desk surface: ten tidy blank sticky tabs stick neatly out of the well-worn left half, while one completely untouched blank page on the right half gleams dramatically with three crisp minimalist ink star-twinkles as a pencil hovers frozen above it.`

#### Chapter 2 Spots (Friendships, Group Chats & Social Static)
17. **`ch02_spot01.png`** — *Law 08: Group Chat Goes Quiet After Your Text (p. 29)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist sitting casually in a simple bedroom chair holding a warm mug, glancing sideways with dry skepticism at her blank-screen smartphone lying face-up on a small side table — as one tiny minimalist ink tumbleweed rolls quietly across the tabletop right beside the phone.`

18. **`ch02_spot02.png`** — *Law 11: Saying No Without Guilt (p. 35)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist standing with calm, grounded posture beside a small table, gently setting her smartphone face-down next to a closed plain notebook and a steaming teacup, wearing a peaceful, unbothered slight half-smile of quiet self-respect. Crisp editorial minimalism on open pure white paper.`

19. **`ch02_spot03.png`** — *Law 13: Curb Walker / Third Wheel on Sidewalk (p. 39)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Side-angle minimalist street scene: two friends walk half a step ahead side-by-side chatting cheerfully along a narrow sidewalk strip, while our protagonist walks right behind them calmly balancing one sneaker along the curb edge with hands tucked comfortably into her sweatshirt pockets and an amused deadpan expression.`

#### Chapter 3 Spots (Crushes, Awkwardness & Hallway Physics)
20. **`ch03_spot01.png`** — *Law 15: The Phantom Wave (p. 45)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2) capturing one crisp, iconic single visual beat. Our protagonist stands mid-stride on open white space caught right in the classic phantom-wave recovery: her right arm is raised high as her waving fingers smoothly abort straight into casually tucking a strand of her solid-black wavy hair behind her ear, while her eyes dart sharply sideways with dry, sheepish deadpan realization. Clean floating silhouette on pure white paper.`

21. **`ch03_spot02.png`** — *Law 18: Forgetting a Name 1.4 Seconds Later (p. 51)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist smiling politely and nodding with attentive posture toward an off-frame conversation partner while, in the clean open white space beside her opposite ear, a tiny blank unmarked rectangular paper name tag sprouts two delicate minimalist ink wings and drifts gently away into thin air.`

22. **`ch03_spot03.png`** — *Law 20: Mixed Signals Are a Clear Signal (p. 55)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Minimalist editorial metaphor: beside a quirky wooden signpost holding two blank empty wooden arrow boards pointing in opposite contradicting directions, our protagonist gives one calm shrug and walks steadily forward along a clean clear path away from the post.`

#### Chapter 4 Spots (Family, Curfews & Household Drama)
23. **`ch04_spot01.png`** — *Law 22: Parent Walks In Only When You Sit Down (p. 61)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Minimalist editorial object scene: a tidy tall stack of finished school binders, an open blank spiral notebook, and three used highlighters rest across a desk, while at the corner edge our protagonist's hand holds a blank-screen smartphone for one brief second beneath a crisp elongated doorway shadow cast across the white floor.`

24. **`ch04_spot02.png`** — *Law 25: Being Compared to a Sibling or Cousin (p. 67)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Wry editorial still-life: two totally distinct potted houseplants thriving side by side along a simple sunny windowsill — one tall upright cactus in a neat classic pot with a small ribbon, and one lively, trailing leafy ivy spilling effortlessly over its own handmade ceramic mug.`

25. **`ch04_spot03.png`** — *Law 27: Unsolicited Holiday Dinner Commentary (p. 71)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist seated neatly at a clean dining table holding her fork lightly in one hand while taking a slow, poised sip from a tall clear water glass with immaculate Zen-like deadpan composure, as two understated gesturing hands enter calmly from the far left margin.`

#### Chapter 5 Spots (Phones, Social Media & Digital Chaos)
26. **`ch05_spot01.png`** — *Law 29: Accidental 3 A.M. Double-Tap (p. 77)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Expressive close-up ink illustration of a hand holding a blank-screen smartphone at night, thumb snapping sharply backward in mid-air as if pulling away from a hot stove while a single small delicate ink heart outline pops upward from the clean glass surface.`

27. **`ch05_spot02.png`** — *Law 32: Left on Read Courtroom Spiral (p. 83)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist sitting at her desk propping her chin on both fists, staring dramatically down at her quiet blank-screen smartphone resting flat in front of her, while a small minimalist ink judge's gavel and tiny balanced courtroom scales float wryly inside a clean airy cloud above her head.`

28. **`ch05_spot03.png`** — *Law 34: Post-Posting Vulnerability Hangover (p. 87)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2) capturing one crisp, iconic single visual beat. Leaning slightly backward beside her bed, our protagonist holds one arm fully stretched at maximum distance as she drops her blank-screen smartphone face-down onto a soft stack of bedroom pillows like a mildly radioactive object, eyebrows raised in dry, amused relief. Clean floating vignette on open pure white space.`

#### Chapter 6 Spots (Bodies, Periods, Outfits & Bad Hair Days)
29. **`ch06_spot01.png`** — *Law 36: White Jeans Period Plot Twist (p. 93)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist casually and stylishly tying her solid-black oversized crewneck sweatshirt neatly around her waist like an effortless everyday styling move, giving a subtle unbothered nod with a confident calm half-smile. Generous open pure white background.`

30. **`ch06_spot02.png`** — *Law 39: Shampoo-Commercial Hair Only at Home (p. 99)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist lounging at home in cozy oversized sweatpants and fuzzy socks while her solid-black wavy hair billows behind her with absurdly magnificent, wind-swept movie-star volume accented by three tiny crisp ink star-glints, staring deadpan straight ahead.`

31. **`ch06_spot03.png`** — *Law 41: Wardrobe Malfunction Far From Locker (p. 103)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Clean minimalist editorial object trio arranged symmetrically on pure white space with wry museum-artifact dignity: one open safety pin, one coiled fabric hair tie, and one neatly folded hoodie sleeve.`

#### Chapter 7 Spots (Overthinking, Panic & 2 A.M. Brain Spirals)
32. **`ch07_spot01.png`** — *Law 43: Replaying 7th Grade at Midnight (p. 109)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist tucked up to her chin in bed blankets looking intensely unamused while a tiny vintage hand-crank film projector floats quietly in the white space above her pillow, casting a crisp clean tilted beam of blank light onto an empty wall.`

33. **`ch07_spot02.png`** — *Law 46: Perfectionism-Paralysis Loop (p. 115)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Our protagonist seated quietly at a desk staring intently down at a completely blank open spiral notebook flanked by five freshly sharpened pencils aligned in obsessive parallel symmetry, one squared-off eraser, and an untouched mug.`

34. **`ch07_spot03.png`** — *Law 49: Rehearsed Disaster vs. 90-Second Reality (p. 121)*
    - **Prompt:** `[INTERIOR B&W POSITIVE PREFIX] Horizontal spot vignette (3:2). Clean unframed left-to-right visual contrast floating on open pure white space: on the left, our tiny protagonist gazes up at a towering, dramatically jagged ink mountain peak; on the right, the same protagonist steps effortlessly over a single smooth tiny pebble in her canvas sneakers with a wry relieved smile.`
