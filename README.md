# Murphy's Law for Teen Girls — Emily J. Winters (KDP Release Ready)

**Estado actual:** **100% COMPLETADO, PULIDO Y AUDITADO PARA AMAZON KDP (`--release PASSED`).**
- **Interior KDP:** [`output/interior-kdp-final.pdf`](output/interior-kdp-final.pdf) — **136 páginas exactas** (`6.00 × 9.00 in`, No Bleed, 55 lb White Paper, 50 Leyes + 7 Reset Labs + Part II Toolkit, **`51/51` ilustraciones B&N reales a 375 DPI** — **80% de las 50 Leyes ilustradas** + 10 tarjetas comparativas clave — fondo `#FFFFFF` puro, `10/10` fuentes TrueType embebidas, **`0` guiones largos**, `0` errores, `0` warnings).
- **Portada Wraparound KDP:** [`output/cover-kdp-wrap.pdf`](output/cover-kdp-wrap.pdf) — **`12.556 × 9.250 in`** (lomo `0.306 in`, sangrado `0.125 in`, título frontal `44 pt` + subtítulo `10.4 pt` en pirámide balanceada para máxima conversión móvil, `cover_front.png` + `cover_back_spot.png` reales a 300+ DPI, zona de código de barras `2.00 × 1.20 in` despejada).
- **Kindle eBook (EPUB 3 Refluyable):** [`output/murphys-law-for-teen-girls-kindle.epub`](output/murphys-law-for-teen-girls-kindle.epub) (`1.47 MB`, tarifa de entrega KDP ~`$0.22`, `51/51` ilustraciones B&N optimizadas Dark-Mode-safe, `86` enlaces e índice de crisis clickeable 1-tap, `0` guiones largos) + **Portada Kindle dedicada (`1600 × 2560 px`, 1.6:1):** [`output/cover-kindle-ebook.jpg`](output/cover-kindle-ebook.jpg).
- **Contenido A+ Amazon KDP (5 Módulos Listos):** [`output/aplus/`](output/aplus/) — 5 banners editoriales 2× Retina (`1940 × 1200 px`, `< 500 KB` c/u) + 4 tarjetas cuadradas opcionales (`600 × 600 px`) + guía copy-paste de subida y Alt-Text SEO en [`output/aplus/KDP-APLUS-UPLOAD-GUIDE.md`](output/aplus/KDP-APLUS-UPLOAD-GUIDE.md).

---

## Subida a Amazon KDP (EE. UU.) — Resumen de Configuración

1. **Paperback (Tapa Blanda):**
   - **Interior:** `output/interior-kdp-final.pdf` (`6 × 9 in` • No Bleed • Black & White interior with White Paper • 136 págs.)
   - **Portada:** `output/cover-kdp-wrap.pdf` (Cover finish: **Matte** • KDP agrega el código de barras en la zona despejada)
   - **Pricing Paperback:** Lanzamiento agresivo **$11.99 USD** (~$4.56 netos) → escalar a **$12.99 USD** (~$5.16 netos) al superar las primeras 10–15 reseñas.
2. **Kindle eBook (enlazado automáticamente al Paperback usando el MISMO Title, Subtitle y Author):**
   - **Manuscrito:** `output/murphys-law-for-teen-girls-kindle.epub` (`EPUB 3`, refluyable, DRM opcional)
   - **Portada eBook:** `output/cover-kindle-ebook.jpg` (`1600 × 2560 px` RGB JPG)
   - **Pricing Kindle (70% royalty):** Lanzamiento **$4.99 USD** (~$3.34 netos tras ~$0.22 de entrega) → escalar a **$5.99 USD** (~$4.04 netos) • Recomendado: activar **KDP Select** (Kindle Unlimited / Kindle+) durante los primeros 90 días.
3. **Metadatos, Keywords, Categorías y Descripción HTML:** copiar y pegar directo desde [`specs/01-teardown-and-strategy.md`](specs/01-teardown-and-strategy.md):
   - **Title:** `Murphy's Law for Teen Girls`
   - **Subtitle:** `An Illustrated Field Guide to 50 Real-Life Plot Twists, Zero-Cringe Scripts, and Practical Brain Resets for Overthinking, Confidence, and Everyday Chaos`

---

## Comandos de Recompilación (si querés regenerar o ajustar cualquier imagen)

```bash
# Regenerar una ilustración puntual (opcional, con tu GEMINI_API_KEY solo en memoria)
GEMINI_API_KEY="TU_KEY" python3 scripts/generate-art.py --only ch03_spot01 --force

# Validar 300+ DPI, limpiar blanco #FFFFFF puro y tinta #000000
python3 scripts/prep-illustrations.py --include-ref --strict

# Recompilar interior 136 págs., portada wraparound limpia y previsualizaciones PNG
python3 scripts/build.py --full
python3 scripts/build-cover.py
python3 scripts/render_previews.py --pdf output/interior-kdp-final.pdf --out-dir output/previews

# Auditoría final estricta KDP (--release)
python3 scripts/audit_kdp.py --pdf output/interior-kdp-final.pdf --expected-pages 136 --release
```

---

## Checklist Completa de los 54 Activos Visuales (54/54 Completados — 53 en el Libro + Asset 0)

### Asset 0 — Referencia de Continuidad (NO va impreso)
- [x] `character_sheet_ref.png` — `2400 × 1600 px` (`3:2`, 300 DPI)

### Tier A — Portada a Color Editorial (2/2)
- [x] `cover_front.png` — `1838 × 2775 px` (`2:3`, 300 DPI)
- [x] `cover_back_spot.png` — `750 × 750 px` (`1:1`, 375 DPI)

### Tier B — Aperturas de Sección y Capítulo B&N (9/9 — `1575 × 1312 px`, 375 DPI)
- [x] `intro_opener.png` (p. 7) • [x] `ch01_opener.png` (p. 11) • [x] `ch02_opener.png` (p. 27)
- [x] `ch03_opener.png` (p. 43) • [x] `ch04_opener.png` (p. 59) • [x] `ch05_opener.png` (p. 75)
- [x] `ch06_opener.png` (p. 91) • [x] `ch07_opener.png` (p. 107) • [x] `toolkit_opener.png` (p. 125)

### Tier C — Banner de Bingo y Viñeta de Cierre B&N (2/2 — 375 DPI)
- [x] `bingo_header.png` (p. 10 — `1575 × 525 px`)
- [x] `closing_vignette.png` (p. 133 — `1350 × 900 px`)

### Tier D — Spots Interiores de Leyes B&N (40/40 = 80% de las 50 Leyes — `1350 × 900 px`, 375 DPI)
- **Cap. 1 (5 spots; tarjetas en Leyes 02 y 03):** `ch01_spot01.png` (p. 13) • `ch01_spot02.png` (p. 19) • `ch01_spot04.png` (p. 21) • `ch01_spot03.png` (p. 23) • `ch01_spot05.png` (p. 25)
- **Cap. 2 (6 spots; tarjeta en Ley 10):** `ch02_spot01.png` (p. 29) • `ch02_spot04.png` (p. 31) • `ch02_spot02.png` (p. 35) • `ch02_spot05.png` (p. 37) • `ch02_spot03.png` (p. 39) • `ch02_spot06.png` (p. 41)
- **Cap. 3 (6 spots; tarjeta en Ley 19):** `ch03_spot01.png` (p. 45) • `ch03_spot04.png` (p. 47) • `ch03_spot05.png` (p. 49) • `ch03_spot02.png` (p. 51) • `ch03_spot03.png` (p. 55) • `ch03_spot06.png` (p. 57)
- **Cap. 4 (5 spots; tarjetas en Leyes 23 y 26):** `ch04_spot01.png` (p. 61) • `ch04_spot04.png` (p. 65) • `ch04_spot02.png` (p. 67) • `ch04_spot03.png` (p. 71) • `ch04_spot05.png` (p. 73)
- **Cap. 5 (6 spots; tarjeta en Ley 33):** `ch05_spot01.png` (p. 77) • `ch05_spot04.png` (p. 79) • `ch05_spot05.png` (p. 81) • `ch05_spot02.png` (p. 83) • `ch05_spot03.png` (p. 87) • `ch05_spot06.png` (p. 89)
- **Cap. 6 (5 spots; tarjetas en Leyes 40 y 42):** `ch06_spot01.png` (p. 93) • `ch06_spot04.png` (p. 95) • `ch06_spot05.png` (p. 97) • `ch06_spot02.png` (p. 99) • `ch06_spot03.png` (p. 103)
- **Cap. 7 (7 spots; tarjeta en Ley 45):** `ch07_spot01.png` (p. 109) • `ch07_spot04.png` (p. 111) • `ch07_spot02.png` (p. 115) • `ch07_spot05.png` (p. 117) • `ch07_spot06.png` (p. 119) • `ch07_spot03.png` (p. 121) • `ch07_spot07.png` (p. 123)

---

## Vistas Previas Finales en GitHub
- **Portada Frontal Amazon (`6 × 9 in`):** [`output/previews/cover_front_only.png`](output/previews/cover_front_only.png)
- **Portada Wraparound Completa (con contraportada, lomo y guías):** [`output/previews/cover_kdp_wrap_guides.png`](output/previews/cover_kdp_wrap_guides.png)
- **Introducción (p. 7):** [`output/previews/p07_intro_opener.png`](output/previews/p07_intro_opener.png)
- **Field Bingo + Apertura Cap. 1 (pp. 10–11):** [`output/previews/spread_p10_p11_bingo_and_ch01_opener.png`](output/previews/spread_p10_p11_bingo_and_ch01_opener.png)
- **Ley 01 Ilustrada (pp. 12–13):** [`output/previews/spread_p12_p13_law01_illustrated.png`](output/previews/spread_p12_p13_law01_illustrated.png)
- **Ley 15 — El Saludo Fantasma (pp. 44–45):** [`output/previews/spread_p44_p45_law15_phantom_wave.png`](output/previews/spread_p44_p45_law15_phantom_wave.png)
- **Ley 29 — Like Accidental a las 3 A.M. (pp. 76–77):** [`output/previews/spread_p76_p77_law29_double_tap.png`](output/previews/spread_p76_p77_law29_double_tap.png)
- **Ley 43 — Replay de 7.º Grado a las 2 A.M. (pp. 108–109):** [`output/previews/spread_p108_p109_law43_2am_replay.png`](output/previews/spread_p108_p109_law43_2am_replay.png)
- **Carta de Cierre + Viñeta Final (pp. 132–133):** [`output/previews/spread_p132_p133_closing_letter.png`](output/previews/spread_p132_p133_closing_letter.png)
