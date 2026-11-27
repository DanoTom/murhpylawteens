# 03 — Book Architecture, Pagination Map & Editorial Design System

**Project:** *Murphy's Law for Teen Girls* — Emily J. Winters  
**Format:** `6.00 × 9.00 in` Trade Paperback (KDP B&W Interior, No Bleed, 55 lb White Paper)  
**Locked Page Count:** **136 Pages** (Recto/Verso Parity Strictly Enforced — Zero Accidental Blanks)  
**Build Engine:** Structured JSON → Jinja2 Templates → HTML5 + CSS Paged Media Level 3 → **WeasyPrint PDF/X-Friendly Print Engine**  
**Strict Production Rule:** **ZERO code-drawn illustrations, characters, scenes, or complex SVGs.** All artwork comes exclusively from `/assets/illustrations/*.png` at ≥ 300 DPI.

---

## 1. KDP Physical Geometry & Print Specifications

| Specification | Value | KDP Requirement / Editorial Rationale |
| :--- | :--- | :--- |
| **Trim Size** | `6.00 × 9.00 in` (`432 × 648 pt`) | Standard US trade YA/gift format; fits backpacks & nightstands without looking like a school workbook. |
| **Bleed Mode** | **No Bleed** | Zero edge-to-edge ink risk; prevents white-sliver trim variance on KDP Print-on-Demand. |
| **Paper Stock** | **55 lb White Paper** (B&W Interior) | Maximizes contrast for pure `#000000` editorial ink art and crisp writing rules. |
| **Total Page Count** | **136 Pages** (68 leaves) | +28% richer than Veda Sharp (106 pp.), above niche median (124 pp.), zero filler. |
| **Spine Width (Cover Calc)** | `0.306 in` (`136 × 0.002252 in`) | Standard KDP White Paper formula; allows clean spine text (`MURPHY'S LAW FOR TEEN GIRLS — WINTERS`). |
| **Full Paperback Wrap Cover** | `12.556 × 9.250 in` (`3767 × 2775 px` @ 300 DPI) | `0.125 bleed + 6.00 back + 0.306 spine + 6.00 front + 0.125 bleed`. |
| **Inside Margin (Gutter)** | **`0.750 in`** | Double KDP's `0.375 in` minimum (24–150 pp.) so open spreads lie flat and read effortlessly. |
| **Outside Margin** | **`0.625 in`** | Generous thumb margin (2.5× KDP's `0.25 in` minimum). |
| **Top Margin** | **`0.700 in`** | Includes running header baseline at `0.42 in` from trim edge. |
| **Bottom Margin** | **`0.720 in`** | Includes page folio baseline at `0.44 in` from trim edge. |
| **Live Type Area** | **`4.625 × 7.580 in`** | Classic editorial measure (~60–66 characters/line at `10.25pt` body — optimal Bringhurst readability). |

---

## 2. Master Page-by-Page Pagination Map (Pages 1–136)

*Notation: `(R)` = Recto / Odd Right-Hand Page • `(L)` = Verso / Even Left-Hand Page. Every major section opener and Chapter Opener lands strictly on an **Odd Recto Page** (`pp. 1, 3, 5, 7, 11, 27, 43, 59, 75, 91, 107, 125`), and every one of the 50 Laws is a true **Facing Double-Page Spread `(L + R)`** visible simultaneously when open.*

### 2.1 Front Matter, Introduction & Interactive Check-In (Pages 1–10)
*Engineered specifically so Amazon's ~10% Look Inside preview (pp. 1–14) showcases Title Page, 1-Page TOC, Introduction, Field Bingo, Chapter 1 Opener, AND Law 01's complete spread.*

| Page | Side | Section / Content | Named `@page` | Illustration Asset |
| :-: | :-: | :--- | :--- | :--- |
| **1** | R | Half-Title Page (*Murphy's Law for Teen Girls* — minimal editorial rule) | `front-blank` | — |
| **2** | L | Bookplate (*"This Field Guide Belongs To ____ / Emergency Chaos Log"*) | `front-blank` | — |
| **3** | R | Full Title Page (Eyebrow + Display Title + Subtitle + Emily J. Winters + Imprint) | `front-blank` | — |
| **4** | L | Copyright & Publishing Colophon (Clean US trade standard, ISBN placeholder, credits) | `front-blank` | — |
| **5** | R | **Table of Contents** (All 7 Chapters + Toolkit cleanly on **1 single airy page**, dynamic CSS `target-counter()`) | `front-blank` | — |
| **6** | L | Dedication & Epigraph (Quiet editorial breathing room before Intro) | `front-blank` | — |
| **7** | R | **Introduction: Welcome to Murphy's Universe** *(Recto Opener)* | `opener` | `intro_opener.png` |
| **8** | L | **Introduction (cont.):** The Brain Science of Why Everything Feels 10× Worse at 15 | `body` | — |
| **9** | R | **How to Use This Field Guide** (4-Part Spread Anatomy + Anti-Toxic-Positivity Pledge) | `body` | — |
| **10** | L | **The Official Murphy's Law Field Bingo** (Crisp 4×4 HTML/CSS Vector Grid + Header Art) | `special` | `bingo_header.png` |

### 2.2 The 7 Thematic Chapters — 50 Facing-Spread Laws + 7 Reset Labs (Pages 11–124)

#### Chapter 1: School, Deadlines & Classroom Disasters (pp. 11–26 — 16 Pages)
| Pages | Parity | Content | Illustration Asset |
| :-: | :-: | :--- | :--- |
| **11** | R | **Chapter 1 Opener:** *School, Deadlines & Classroom Disasters — The Wi-Fi Only Dies at 11:58 P.M.* | `ch01_opener.png` |
| **12–13** | L + R | **Law 01:** The Printer Only Runs Out of Ink Five Minutes Before First Period | `ch01_spot01.png` (p. 13) |
| **14–15** | L + R | **Law 02:** The Teacher Only Calls on You the Exact Second You Stop Listening | *(Typographic Reality Card)* |
| **16–17** | L + R | **Law 03:** In Every Group Project, One Person Does 80% of the Work (and It's Usually You) | *(Typographic Script Focus)* |
| **18–19** | L + R | **Law 04:** Your Stomach Will Wait for the Dead Silence of a Standardized Test to Roar | `ch01_spot02.png` (p. 19) |
| **20–21** | L + R | **Law 05:** The Slide Deck That Worked Perfectly at Home Will Freeze in Front of 28 People | `ch01_spot04.png` (p. 21) |
| **22–23** | L + R | **Law 06:** The One Concept You Skipped Studying Will Be Worth 40% of the Exam | `ch01_spot03.png` (p. 23) |
| **24–25** | L + R | **Law 07:** You Will Accidentally Call a Teacher "Mom" at Least Once Before Graduation | `ch01_spot05.png` (p. 25) |
| **26** | L | **Chapter 1 Reset Lab:** *The Classroom Disaster Triage Card* (Interactive Checklist & 10-Sec Scripts) | — |

#### Chapter 2: Friendships, Group Chats & Social Static (pp. 27–42 — 16 Pages)
| Pages | Parity | Content | Illustration Asset |
| :-: | :-: | :--- | :--- |
| **27** | R | **Chapter 2 Opener:** *Friendships, Group Chats & Social Static — The Screenshot Sent to the Wrong Chat* | `ch02_opener.png` |
| **28–29** | L + R | **Law 08:** A Group Chat That Goes Quiet Right After Your Message Wasn't Plotting Against You | `ch02_spot01.png` (p. 29) |
| **30–31** | L + R | **Law 09:** The Screenshot You Meant for Your Best Friend Hovers One Millimeter from Its Subject | `ch02_spot04.png` (p. 31) |
| **32–33** | L + R | **Law 10:** Finding Out Your Friends Hung Out Without You Hits Like a Plot Betrayal | *(DBT Fact-Check Card)* |
| **34–35** | L + R | **Law 11:** The Moment You Finally Say No, Someone Acts Like You're Being "Dramatic" | `ch02_spot02.png` (p. 35) |
| **36–37** | L + R | **Law 12:** Outgrowing a Childhood Best Friend Happens Quietly, Until One Weekend Makes It Loud | `ch02_spot05.png` (p. 37) |
| **38–39** | L + R | **Law 13:** Being the Third Wheel on a Sidewalk Automatically Turns You Into the Curb Walker | `ch02_spot03.png` (p. 39) |
| **40–41** | L + R | **Law 14:** Trying to Fix Everyone Else's Drama Always Makes You the Villain by Friday | `ch02_spot06.png` (p. 41) |
| **42** | L | **Chapter 2 Reset Lab:** *The Group Chat & Friendship Boundary Matrix* | — |

#### Chapter 3: Crushes, Awkwardness & Hallway Physics (pp. 43–58 — 16 Pages)
| Pages | Parity | Content | Illustration Asset |
| :-: | :-: | :--- | :--- |
| **43** | R | **Chapter 3 Opener:** *Crushes, Awkwardness & Hallway Physics — The Phantom Wave & Other Gravity Failures* | `ch03_opener.png` |
| **44–45** | L + R | **Law 15:** You Will Enthusiastically Wave Back at Someone Waving at the Person Behind You | `ch03_spot01.png` (p. 45) |
| **46–47** | L + R | **Law 16:** Gravity Doubles in Strength the Exact Second Your Crush Enters Your Field of Vision | `ch03_spot04.png` (p. 47) |
| **48–49** | L + R | **Law 17:** You Will Reply "You Too!" When the Waiter Says "Enjoy Your Meal" | `ch03_spot05.png` (p. 49) |
| **50–51** | L + R | **Law 18:** Forgetting Someone's Name Happens 1.4 Seconds After They Say It | `ch03_spot02.png` (p. 51) |
| **52–53** | L + R | **Law 19:** The More You Rehearse a "Casual" Text, the More It Reads Like a Business Email | *(Before/After Text Card)* |
| **54–55** | L + R | **Law 20:** Mixed Signals Are Almost Always a Clear Signal You Just Don't Like | `ch03_spot03.png` (p. 55) |
| **56–57** | L + R | **Law 21:** Laughing at a Joke You Didn't Hear Guarantees It Was Actually a Serious Question | `ch03_spot06.png` (p. 57) |
| **58** | L | **Chapter 3 Reset Lab:** *The 10-Second Awkwardness Recovery Card* | — |

#### Chapter 4: Family, Curfews & Household Drama (pp. 59–74 — 16 Pages)
| Pages | Parity | Content | Illustration Asset |
| :-: | :-: | :--- | :--- |
| **59** | R | **Chapter 4 Opener:** *Family, Curfews & Household Drama — Mom Walks In the Exact Second You Sit Down* | `ch04_opener.png` |
| **60–61** | L + R | **Law 22:** A Parent Only Walks Into Your Room During the Exact Four Minutes You Aren't Studying | `ch04_spot01.png` (p. 61) |
| **62–63** | L + R | **Law 23:** The One Night Everyone Else's Curfew Is Midnight, Yours Is 9:30 P.M. | *(DEAR MAN Pitch Card)* |
| **64–65** | L + R | **Law 24:** Dinner-Table Questions About Your Future Always Arrive When Your Mouth Is Full | `ch04_spot04.png` (p. 65) |
| **66–67** | L + R | **Law 25:** Being Compared to a Sibling or Cousin Erases Every Good Thing You Just Did | `ch04_spot02.png` (p. 67) |
| **68–69** | L + R | **Law 26:** When You Finally Want to Vent Without Advice, Your Parent Switches Into Lecture Mode | *(Vent vs. Advice Card)* |
| **70–71** | L + R | **Law 27:** Holiday Gatherings Come With Unsolicited Commentary on Your Grades, Face, or Dating Life | `ch04_spot03.png` (p. 71) |
| **72–73** | L + R | **Law 28:** An Argument Starting Over a Dirty Dish in the Sink Is Never Actually About the Dish | `ch04_spot05.png` (p. 73) |
| **74** | L | **Chapter 4 Reset Lab:** *The Parent-Translation Phrasebook* | — |

#### Chapter 5: Phones, Social Media & Digital Chaos (pp. 75–90 — 16 Pages)
| Pages | Parity | Content | Illustration Asset |
| :-: | :-: | :--- | :--- |
| **75** | R | **Chapter 5 Opener:** *Phones, Social Media & Digital Chaos — The Accidental 3 A.M. Like from 2023* | `ch05_opener.png` |
| **76–77** | L + R | **Law 29:** Your Thumb Will Double-Tap a Three-Year-Old Photo While Deep-Scrolling Someone's Profile | `ch05_spot01.png` (p. 77) |
| **78–79** | L + R | **Law 30:** Your Phone Holds at 4% for Two Hours, Then Dies the Second You Need a Ride | `ch05_spot04.png` (p. 79) |
| **80–81** | L + R | **Law 31:** Opening the Front-Facing Camera by Accident Never Catches Your Good Angle | `ch05_spot05.png` (p. 81) |
| **82–83** | L + R | **Law 32:** Being Left on "Read" Turns Five Minutes Into a Full Courtroom Trial Inside Your Head | `ch05_spot02.png` (p. 83) |
| **84–85** | L + R | **Law 33:** The Algorithm Serves a "Perfect Morning Routine" on the Exact Day You Can Barely Get Up | *(Algorithm Reality Check)* |
| **86–87** | L + R | **Law 34:** Posting Something You Loved Triggers an Immediate Urge to Delete Everything | `ch05_spot03.png` (p. 87) |
| **88–89** | L + R | **Law 35:** The Three Typing Dots Will Appear, Disappear, and Vanish Forever | `ch05_spot06.png` (p. 89) |
| **90** | L | **Chapter 5 Reset Lab:** *The Digital Spiral Circuit Breaker* | — |

#### Chapter 6: Bodies, Periods, Outfits & Bad Hair Days (pp. 91–106 — 16 Pages)
| Pages | Parity | Content | Illustration Asset |
| :-: | :-: | :--- | :--- |
| **91** | R | **Chapter 6 Opener:** *Bodies, Periods, Outfits & Bad Hair Days — White Jeans Guarantee a Plot Twist* | `ch06_opener.png` |
| **92–93** | L + R | **Law 36:** Your Period Will Arrive Two Days Early Exclusively When You Wear Light-Colored Pants | `ch06_spot01.png` (p. 93) |
| **94–95** | L + R | **Law 37:** A Massive Pimple Spawns in the Exact Center of Your Forehead Before Picture Day | `ch06_spot04.png` (p. 95) |
| **96–97** | L + R | **Law 38:** The Outfit That Felt Iconic in Your Mirror Will Betray You by Second Period | `ch06_spot05.png` (p. 97) |
| **98–99** | L + R | **Law 39:** Your Hair Looks Like a Shampoo Commercial Exclusively When You Never Leave Home | `ch06_spot02.png` (p. 99) |
| **100–101** | L + R | **Law 40:** Spinach, Mascara, or an Untucked Tag Survives Six Hours Before Anyone Tells You | *(5-Second Kindness Rule)* |
| **102–103** | L + R | **Law 41:** A Wardrobe Malfunction Always Happens Maximum Distance from Your Locker | `ch06_spot03.png` (p. 103) |
| **104–105** | L + R | **Law 42:** Checking Your Reflection in Every Glass Door Only Makes You Feel Worse | *(Body-Neutrality Check)* |
| **106** | L | **Chapter 6 Reset Lab:** *The Locker & Backpack Emergency Kit Checklist* | — |

#### Chapter 7: Overthinking, Panic & 2 A.M. Brain Spirals (pp. 107–124 — 18 Pages)
| Pages | Parity | Content | Illustration Asset |
| :-: | :-: | :--- | :--- |
| **107** | R | **Chapter 7 Opener:** *Overthinking, Panic & 2 A.M. Brain Spirals — Your Brain Remembers 2021 at Midnight* | `ch07_opener.png` |
| **108–109** | L + R | **Law 43:** The Second Your Head Hits the Pillow, Your Brain Replays Something from Seventh Grade | `ch07_spot01.png` (p. 109) |
| **110–111** | L + R | **Law 44:** Telling Yourself "Just Calm Down" Only Makes Your Heart Beat Twice as Fast | `ch07_spot04.png` (p. 111) |
| **112–113** | L + R | **Law 45:** One Minor Mistake on Monday Morning Convinces You the Entire Week Is Ruined | *(Four-Quarter Day Card)* |
| **114–115** | L + R | **Law 46:** Procrastination Gets Worse the More You Care About Doing Something Well | `ch07_spot02.png` (p. 115) |
| **116–117** | L + R | **Law 47:** You Will Cry Over a Dropped Fork After Holding It Together Through Three Real Crises | `ch07_spot05.png` (p. 117) |
| **118–119** | L + R | **Law 48:** Everyone Else Looks Like They Received a Life Manual You Never Got | `ch07_spot06.png` (p. 119) |
| **120–121** | L + R | **Law 49:** The Disaster You Rehearsed for Three Days Will Take Ninety Seconds in Real Life | `ch07_spot03.png` (p. 121) |
| **122–123** | L + R | **Law 50:** Bad Days Never Show Up One Thing at a Time; They Stack Like Falling Dominoes | `ch07_spot07.png` (p. 123) |
| **124** | L | **Chapter 7 Reset Lab:** *The 2 A.M. Brain Dump & Reality Anchor* | — |

### 2.3 Back Matter — The Pocket Emergency Toolkit & Index (Pages 125–136 — 12 Pages)

| Page | Side | Section / Content | Named `@page` | Illustration Asset |
| :-: | :-: | :--- | :--- | :--- |
| **125** | R | **Part II Opener: The Pocket Emergency Toolkit** *(Recto Opener)* | `opener` | `toolkit_opener.png` |
| **126–127** | L + R | **The 60-Second Physical Reset Menu** (8 real somatic/DBT nervous-system resets) | `body` | — |
| **128–129** | L + R | **The Master Emergency Text & Comeback Bank** (18 real copy-paste scripts by scenario) | `body` | — |
| **130–131** | L + R | **Write Your Own Murphy's Laws (Laws #51–#54)** (Stylish ruled journal templates) | `special` | — |
| **132–133** | L + R | **Closing Letter from Emily J. Winters** (*"You Don't Need a Perfect Tuesday"*) | `body` | `closing_vignette.png` (p. 133) |
| **134** | L | **Real Support Resources (US Teen Helplines)** (988, Crisis Text Line 741741, Love Is Respect) | `body` | — |
| **135** | R | **Quick-Find Crisis Index** (Find the exact Law & page by active emergency) | `body` | — |
| **136** | L | **About the Author & Edition Colophon** (Emily J. Winters bio + clean final verso) | `front-blank` | — |

**Total Audited Page Count:** `10 + 16 + 16 + 16 + 16 + 16 + 16 + 18 + 12 = 136 Pages` ✅

---

## 3. Editorial Typography & Design System Tokens

### 3.1 Font Pairing (100% Free Commercial Open-Source — SIL Open Font License 1.1)
All `.ttf`/`.otf` font files are bundled locally inside `/assets/fonts/` during Phase 2 so PDF compilation is 100% offline-deterministic and every glyph embeds cleanly inside the KDP PDF.

| Role | Google Font Family | Weights Bundled | Print Spec | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **Display & Law Headlines** | **`Fraunces`** *(Optical Size 72 / Soft 50)* | SemiBold 600, Bold 700, Bold Italic 700i | Chapter Titles: `26pt/30pt`; Law Titles: `17pt/21pt` (`-0.015em`) | Expressive modern editorial serif with confident dark stroke contrast — effortlessly replaces spindly `Nixie One` and screams modern Barnes & Noble YA. |
| **Long-Form Body Copy** | **`Source Serif 4`** | Regular 400, Italic 400i, SemiBold 600 | Body: `10.25pt/15.2pt` (`1.48` line-height) | Adobe's premier print-book serif: generous x-height, zero fragile hairlines on KDP laser presses, silky reading rhythm. |
| **UI Structure & Running Heads** | **`Plus Jakarta Sans`** | Medium 500, SemiBold 600, Bold 700 | Subheads: `8.5pt` uppercase `+0.10em`; Running Heads: `7.5pt`; Folios: `8.5pt` | Crisp geometric-humanist sans contrast that organizes resets, boxes, and tables cleanly without looking clinical. |
| **Field Guide Metadata & Scripts** | **`IBM Plex Mono`** | Regular 400, Medium 500, Italic 400i | Law Tag (`LAW 01`): `8pt` `+0.12em`; Scripts: `9.25pt/13.5pt` | Gives authentic *illustrated field guide / editorial notebook* texture and visually separates word-for-word scripts from narrative prose without cringe handwriting fonts. |

### 3.2 Pure B&W Print Ink & Rule Palette (Anti-Muddy-KDP Standard)
On KDP B&W print-on-demand, mid-gray background fills (`#888888`–`#CCCCCC`) dither into grainy dots. Our interior palette uses **crisp black line structure and pure white space**:

```css
:root {
  /* Core Print Inks (KDP B&W Safe) */
  --ink-black: #000000;        /* Primary text, display headlines, borders, pure ink art */
  --ink-secondary: #2B2B2B;    /* Running headers, metadata labels, step numbers */
  --ink-muted: #555555;        /* Dotted writing rules, subtle divider hairlines */
  --paper-white: #FFFFFF;      /* 0% ink background */
  --tint-whisper: #F4F4F4;     /* Ultra-light tint ONLY for Emergency Script cards (~4% K) */

  /* Editorial Hairline Weights */
  --rule-hairline: 0.5pt solid #000000;
  --rule-medium: 1.0pt solid #000000;
  --rule-heavy: 2.25pt solid #000000;
  --rule-dotted: 0.75pt dotted #555555;

  /* 4pt Editorial Baseline Rhythm */
  --space-1: 4pt;
  --space-2: 8pt;
  --space-3: 12pt;
  --space-4: 16pt;
  --space-5: 20pt;
  --space-6: 24pt;
}
```

### 3.3 Typographic Hygiene Rules (Directly Fixing Veda Sharp's Errors)
- **Hyphenation:** `hyphens: auto; hyphenate-limit-chars: 7 3 3; hyphenate-limit-lines: 2;` — eliminates ugly breaks like `decison-mak- / ing` or `self-con- / scious`.
- **Widows & Orphans:** `widows: 3; orphans: 3;` globally; `break-after: avoid;` on all headings and kickers.
- **No Unintended Justification Rivers:** Narrative prose uses `text-align: left;` (clean editorial rag — superior for modern YA non-fiction at `4.625 in` measure and eliminates awkward stretched spaces!) OR subtle balanced hyphenated rag; never sloppy unhyphenated Word full-justify.
- **Running Headers & Folios:**
  - **Verso (`@page :left`):** Top-left `MURPHY'S LAW FOR TEEN GIRLS` (`7.5pt Plus Jakarta Sans`, `+0.10em`, `#2B2B2B`) • Bottom-left page number (`8.5pt Plus Jakarta Sans Medium`).
  - **Recto (`@page :right`):** Top-right live dynamic Chapter Title via CSS `string-set: chapter-title content();` • Bottom-right page number.
  - **Suppressed Cleanly** (`content: none;`) on `@page front-blank`, `@page opener`, and `@page special` (Bingo/Journal spreads).

---

## 4. Modular Component Library (Zero Code-Drawn Graphics)

Every component uses **pure typography, CSS borders, rules, and external high-res PNG slots** — strictly obeying the Zero-Code-Illustrations rule:

1. **`.chapter-opener`** *(Recto Page — Forced `break-before: right;`)*
   - Top monospace kicker (`CHAPTER 01`), hairline horizontal rule, bold `Fraunces` 26pt Chapter Title, italic subtitle, centered **locked `4.20 × 3.50 in` `.art-slot--opener`**, and tight 55-word opening hook framed by thin top/bottom rules.
2. **`.law-spread`** *(Strict 2-Page Facing Unit: `.law-verso` + `.law-recto`)*
   - **`.law-verso` (Left Page):**
     - Top bar: Solid black pill/tag (`LAW 01` in white `IBM Plex Mono` on `#000000` — or crisp double-bordered tag) + category tag (`SCHOOL & DEADLINES`).
     - `Fraunces` 17pt Bold Law Statement.
     - 2–3 tight paragraphs of *The Real-Life Scene* (`Source Serif 4`, ~120 words).
     - **`.brain-check-box`**: Left `2.25pt solid #000000` accent rule, `Plus Jakarta Sans` uppercase kicker (`THE BRAIN CHECK · SPOTLIGHT EFFECT`), ~85 words of clear behavioral science.
   - **`.law-recto` (Right Page):**
     - **Top Visual Anchor Zone (`2.40 in` height budget):**
       - *On the 40 illustrated spreads (80% of Laws):* Locked `3.60 × 2.40 in` **`.art-slot--spot`** centering the external B&W ink PNG.
       - *On the 10 high-value comparative spreads:* A crisp, spacious **Typographic Anchor Card** (`.reality-card` — e.g., *"WHAT YOUR BRAIN SAYS vs. WHAT ACTUALLY HAPPENED"* two-column comparison table, OR *"BEFORE / AFTER TEXT"* comparison card, OR *"THE 10-SECOND FACT CHECK"* box) — giving rhythmic spread-to-spread visual variety without repetitive walls of text!
     - **`.reset-block` (`THE PLOT-TWIST RESET`):** 3 numbered steps (`01`, `02`, `03` set in bold `IBM Plex Mono` in a clean left gutter column with tight actionable prose on the right).
     - **`.script-card` (`SAY THIS` / `TEXT THIS` / `YOUR TURN`):** Clean bordered card (`0.75pt solid #000000`, subtle `#F4F4F4` tint, crisp monospace label tab on top border) containing either a ready-to-use zero-cringe spoken/text script OR 2–3 dotted writing lines (`border-bottom: 0.75pt dotted #555555; height: 20pt;`) for tactile interaction.
3. **`.reset-lab`** *(Final Verso Page of Each Chapter)*
   - Structured 1-page interactive survival cheat-sheet / checklist / translation table using crisp checkboxes (`☐` Unicode typographic square, zero SVG!), ruled writing lines, and clean two-column tables.
4. **`.bingo-page`** *(Page 10)*
   - Centered `4.20 × 1.40 in` **`.art-slot--banner`** (`bingo_header.png`) perched seamlessly above a crisp CSS Grid **4×4 typographic Bingo card** (`16` proofread, distinct, zero-typo squares with small top-right typographic check-boxes) + clean bottom scoring key.

---

## 5. Compilation Pipeline & Placeholder-to-Final-Art Architecture

### 5.1 Why WeasyPrint (Primary Print Compiler) + PyMuPDF (Visual QA & Preflight)
We selected **WeasyPrint** over raw headless Chromium/Playwright for PDF production (while keeping our HTML/CSS clean and standard) for 4 decisive print-production reasons:
1. **Native CSS Paged Media Level 3:** First-class support for `@page :left`, `@page :right`, named pages (`page: opener;`), `break-before: right;` (guaranteed Recto starts), `string-set` running headers, and `target-counter()` live automatic TOC page numbering — none of which Chromium prints natively without fragile JS polyfills.
2. **Exact Print Precision:** Outputs true exact `432 × 648 pt` (`6.00 × 9.00 in`) media/trim boxes, embeds full TTF/OTF font subsets cleanly, and embeds 300 DPI raster PNGs without unexpected browser recompression.
3. **Environment Ready:** Ubuntu 24.04 on this VM already includes `libcairo`, `libpango`, `libharfbuzz`, and `libgdk_pixbuf` (`pip install weasyprint jinja2 pymupdf pypdf` installs in seconds during Phase 2).
4. **EPUB 3 / Kindle Forward-Compatibility:** Because every word of the manuscript lives in clean semantic JSON (`/data/chapters/ch01.json` .. `ch07.json`), a secondary Jinja2 template exports clean reflowable EPUB 3 HTML from the exact same source data with zero manual reformatting!

### 5.2 Deterministic Directory & Build Flow

```text
murhpylawteens/
├── specs/                           # Phase 1 locked editorial & technical blueprints
│   ├── 01-teardown-and-strategy.md
│   ├── 02-art-direction-and-prompts.md
│   └── 03-book-architecture-and-design-system.md
├── data/
│   ├── book-meta.json               # Title, subtitle, author, ISBN, copyright, front/back text
│   ├── illustrations-manifest.json  # Single source of truth for all 53 book art assets (+ Asset 0)
│   └── chapters/
│       ├── ch01.json ... ch07.json  # Structured manuscript JSON (strict word budgets per field)
│       └── toolkit.json             # Part II Emergency Toolkit, 18 scripts, helplines, index
├── assets/
│   ├── fonts/                       # Local SIL OFL TTF/OTF files (Fraunces, Source Serif 4, etc.)
│   └── illustrations/               # Drop external 300 DPI PNGs here (exact manifest filenames)
├── templates/
│   ├── book.html.j2                 # Master print Jinja2 HTML template
│   ├── macros/art_slot.html.j2      # Smart placeholder ↔ real PNG resolver
│   └── cover.html.j2                # Wraparound KDP print cover vector-type compositor
├── styles/
│   ├── tokens.css                   # Fonts, inks, spacing, rules
│   ├── paged.css                    # @page rules, gutters, running heads, folios
│   └── components.css               # Openers, law spreads, boxes, bingo, reset labs
├── scripts/
│   ├── build.py                     # Compiles JSON + templates + CSS → /output/interior.pdf
│   ├── render_previews.py           # Exports facing-spread PNG previews via PyMuPDF for QA
│   ├── prep-illustrations.py        # Validates ≥ 300 DPI, clips interior B&W to #FFFFFF & #000000 ink
│   └── audit_kdp.py                 # Automated KDP preflight auditor (fail-fast CI checks)
└── output/
    ├── interior-prototype.pdf       # Phase 2 Chapter 1 + Front Matter prototype
    ├── interior-kdp-final.pdf       # Phase 3 complete 136-page KDP print-ready PDF
    ├── cover-kdp-wrap.pdf           # Phase 3 full 12.556 × 9.25 in wraparound print cover
    └── previews/                    # Rendered PNG spreads for visual verification
```

### 5.3 Zero-Reflow Placeholder ↔ Final Art Swap Mechanism
To guarantee that replacing placeholders with final external illustrations **NEVER shifts a single line or breaks a single page boundary**:

1. Every illustration slot reads its exact `print_width_in` and `print_height_in` directly from `/data/illustrations-manifest.json`.
2. In `templates/macros/art_slot.html.j2`:
   - **If `/assets/illustrations/<filename>` DOES NOT EXIST (Draft / Prototype Mode):** Renders a locked `.art-placeholder` box with exact fixed CSS dimensions (`width: {{ asset.print_width_in }}in; height: {{ asset.print_height_in }}in; box-sizing: border-box; border: 1pt dashed #555555;`) displaying clean technical metadata inside:
     - Exact filename (`ch01_opener.png`)
     - Required print & pixel spec (`4.20 × 3.50 in · 1260 × 1050 px @ 300 DPI`)
     - One-line scene cue (`Protagonist at midnight desk staring at frozen laptop spinner`)
   - **If `/assets/illustrations/<filename>` EXISTS (Production Mode):** Renders `<img src="../assets/illustrations/{{ asset.filename }}" class="art-img">` inside the **EXACT SAME locked `width × height` container** with `object-fit: contain; display: block; margin: 0 auto;`.
3. Because both states occupy the **identical physical height to the hundredth of an inch**, swapping in all 51 interior illustrations requires **zero CSS tweaking and causes zero pagination drift**.

### 5.4 Manuscript Strict Word-Budget Guardrails (Enforced by `build.py`)
To guarantee every single Law spread fits comfortably on **exactly 2 pages (Verso + Recto)** with luxurious ~28–35% breathing room and zero 3rd-page spillovers:
- **Chapter Opener Hook:** `45–65 words`
- **Law Scene (Verso):** `110–140 words`
- **Brain Check Box (Verso):** `70–95 words`
- **Plot-Twist Reset (Recto, 3 steps):** `70–95 words total` (`~25–30 words/step`)
- **Emergency Script / Micro-Prompt (Recto):** `25–55 words`
- `scripts/build.py` validates every JSON entry against these bounds and logs immediate warnings before PDF rendering!

### 5.5 Automated KDP Preflight Auditor (`scripts/audit_kdp.py`)
Before finalizing Phase 3, `audit_kdp.py` inspects the compiled PDF via `PyMuPDF` (`fitz`) and `pypdf` and blocks release if ANY check fails:
1. **Exact Page Count:** Confirms exact `136` pages (or expected prototype count in Phase 2).
2. **Exact Trim Geometry:** Confirms every single page has MediaBox `432.0 × 648.0 pt` (`6.00 × 9.00 in` ± `0.5 pt`).
3. **Recto Parity Check:** Confirms Introduction (`p. 7`), Chapters 1–7 (`pp. 11, 27, 43, 59, 75, 91, 107`), and Toolkit (`p. 125`) all land on odd Recto pages with zero blank-page insertion errors.
4. **Embedded Image Effective DPI Audit:** Computes actual rendered DPI (`pixel_dim / placed_inch_dim`) for every embedded image in the PDF — **hard fail if ANY image is `< 300 DPI`** or still a placeholder in `--release` mode.
5. **Pure White Background Audit (Interior B&W):** Samples corner/border pixels of every interior PNG to confirm `#FFFFFF` (`≥ 252`) so zero ugly light-gray bounding boxes print on KDP white paper.
6. **Font Embedding Check:** Confirms 100% of PDF fonts are embedded subsets (zero fallback system fonts).
7. **Overflow & Margin Safety Audit:** Inspects text bounding boxes on every page to confirm **zero text glyphs intrude into KDP safe margins** (`0.75 in` gutter, `0.625 in` outside, `0.40 in` top/bottom).
8. **Zero Accidental Blank Pages:** Flags any page with zero text and zero images that is not explicitly whitelisted.
