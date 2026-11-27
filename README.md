# Murphy's Law for Teen Girls — Emily J. Winters (KDP Release Ready)

**Estado actual:** **100% COMPLETADO Y AUDITADO PARA AMAZON KDP (`--release PASSED`).**
- **Interior KDP:** [`output/interior-kdp-final.pdf`](output/interior-kdp-final.pdf) — **136 páginas exactas** (`6.00 × 9.00 in`, No Bleed, 55 lb White Paper, 50 Leyes + 7 Reset Labs + Part II Toolkit, `32/32` ilustraciones B&N reales a 375 DPI con fondo `#FFFFFF` puro, `10/10` fuentes TrueType embebidas, `0` errores, `0` warnings).
- **Portada Wraparound KDP:** [`output/cover-kdp-wrap.pdf`](output/cover-kdp-wrap.pdf) — **`12.556 × 9.250 in`** (lomo `0.306 in`, sangrado `0.125 in`, `cover_front.png` + `cover_back_spot.png` reales a 300+ DPI, zona de código de barras `2.00 × 1.20 in` despejada).
- **Siguiente paso opcional:** Armar los **5 módulos de Contenido A+ en Canva** siguiendo el guion de [`specs/01-teardown-and-strategy.md`](specs/01-teardown-and-strategy.md) (Sección 6) y subir a Amazon KDP.

---

## Subida a Amazon KDP (EE. UU.) — Resumen de Configuración

1. **Archivo Interior:** `output/interior-kdp-final.pdf`
   - Trim size: **`6 × 9 in`** • Bleed: **No Bleed** • Interior: **Black & White interior with White Paper** (136 págs.)
2. **Archivo Portada:** `output/cover-kdp-wrap.pdf`
   - Cover finish: **Matte** • KDP agrega automáticamente el código de barras en la zona despejada inferior derecha de la contraportada.
3. **Metadatos, Keywords, Categorías y Descripción HTML:** copiar y pegar directo desde [`specs/01-teardown-and-strategy.md`](specs/01-teardown-and-strategy.md):
   - **Title:** `Murphy's Law for Teen Girls`
   - **Subtitle:** `An Illustrated Field Guide to 50 Real-Life Plot Twists, Zero-Cringe Scripts, and Practical Brain Resets for Overthinking, Confidence, and Everyday Chaos`
   - **Pricing:** Lanzamiento **$13.99 USD** → estado estable **$14.99 USD**.

---

## Comandos de Recompilación (si querés regenerar o ajustar cualquier imagen)

```bash
# Regenerar una ilustración puntual (opcional, con tu GEMINI_API_KEY en memoria)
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

## Checklist Completa de los 35 Activos Visuales (35/35 Completados)

### Asset 0 — Referencia de Continuidad (NO va impreso)
- [x] `character_sheet_ref.png` — `2400 × 1600 px` (`3:2`, 300 DPI)

### Tier A — Portada a Color Editorial (2/2)
- [x] `cover_front.png` — `1838 × 2775 px` (`2:3`, 300 DPI)
- [x] `cover_back_spot.png` — `750 × 750 px` (`1:1`, 375 DPI)

### Tier B — Aperturas de Sección y Capítulo B&N (9/9 — `1575 × 1312 px`, 375 DPI)
- [x] `intro_opener.png` (p. 7)
- [x] `ch01_opener.png` (p. 11)
- [x] `ch02_opener.png` (p. 27)
- [x] `ch03_opener.png` (p. 43)
- [x] `ch04_opener.png` (p. 59)
- [x] `ch05_opener.png` (p. 75)
- [x] `ch06_opener.png` (p. 91)
- [x] `ch07_opener.png` (p. 107)
- [x] `toolkit_opener.png` (p. 125)

### Tier C — Banner de Bingo y Viñeta de Cierre B&N (2/2 — 375 DPI)
- [x] `bingo_header.png` (p. 10 — `1575 × 525 px`)
- [x] `closing_vignette.png` (p. 133 — `1350 × 900 px`)

### Tier D — Spots Interiores de Leyes B&N (21/21 — `1350 × 900 px`, 375 DPI)
- [x] `ch01_spot01.png` (p. 13) • [x] `ch01_spot02.png` (p. 19) • [x] `ch01_spot03.png` (p. 23)
- [x] `ch02_spot01.png` (p. 29) • [x] `ch02_spot02.png` (p. 35) • [x] `ch02_spot03.png` (p. 39)
- [x] `ch03_spot01.png` (p. 45) • [x] `ch03_spot02.png` (p. 51) • [x] `ch03_spot03.png` (p. 55)
- [x] `ch04_spot01.png` (p. 61) • [x] `ch04_spot02.png` (p. 67) • [x] `ch04_spot03.png` (p. 71)
- [x] `ch05_spot01.png` (p. 77) • [x] `ch05_spot02.png` (p. 83) • [x] `ch05_spot03.png` (p. 87)
- [x] `ch06_spot01.png` (p. 93) • [x] `ch06_spot02.png` (p. 99) • [x] `ch06_spot03.png` (p. 103)
- [x] `ch07_spot01.png` (p. 109) • [x] `ch07_spot02.png` (p. 115) • [x] `ch07_spot03.png` (p. 121)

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
