# Murphy's Law for Teen Girls — Emily J. Winters (Producción KDP EE. UU.)

**Estado actual:** Manuscrito completo (50 Leyes + Part II), maquetación editorial de **136 páginas exactas (`6 × 9 in`)**, auditoría KDP aprobada (`0` errores) y plantilla de portada wraparound (`12.556 × 9.250 in`) **100% terminados**.  
**Lo único pendiente:** producir e insertar las ilustraciones externas en [`assets/illustrations/`](assets/illustrations/) y recompilar los PDFs definitivos.

---

## Qué te queda hacer de tu lado (Guía Rápida en 4 Pasos)

No tenés que tocar código ni remaquetar nada. Cada espacio de ilustración ya está bloqueado a sus pulgadas exactas: al guardar los PNGs con el nombre correcto en `assets/illustrations/`, el libro entero se actualiza solo sin mover un solo salto de página.

### Paso 1 — Hoja de Referencia de Personaje (**Asset 0**) ✅ COMPLETADO
- `assets/illustrations/character_sheet_ref.png` (`2400 × 1600 px`, tinta negra pura `#000000` sobre `#FFFFFF`) ya está instalada y lista como referencia visual automática.

### Paso 2 — Generar las 31 Ilustraciones Faltantes en Automático (`scripts/generate-art.py`)
Ya montamos **`cover_front.png`** (portada real armada), **`intro_opener.png`** (p. 7) y **`ch01_spot01.png`** (p. 13) con consistencia validada a 375 DPI. Para generar automáticamente las **31 ilustraciones restantes** sin renombrar ni copiar prompts a mano:

```bash
pip install google-genai pillow
export GEMINI_API_KEY="tu-api-key-de-aistudio.google.com"

# 1. Completá el piloto con ch01_opener.png (o corré las 31 de una vez omitiendo --only)
python3 scripts/generate-art.py --only ch01_opener
python3 scripts/generate-art.py
```

El script lee `data/illustrations-manifest.json`, adjunta `character_sheet_ref.png` en cada interior (y `cover_front.png` en `cover_back_spot.png`), saltea automáticamente los archivos que ya existen, ajusta la proporción exacta a ~375 DPI, limpia el blanco puro `#FFFFFF` / tinta `#000000` y guarda cada archivo con su nombre exacto en `assets/illustrations/`.

### Paso 3 — Validar y Recompilar los PDFs Finales KDP
```bash
# 1. Verifica >= 300 DPI, blanco #FFFFFF puro y tinta #000000 en los 34 activos
python3 scripts/prep-illustrations.py --strict

# 2. Recompila el interior completo (136 págs.) y la portada wraparound limpia (sin guías)
python3 scripts/build.py --full
python3 scripts/build-cover.py

# 3. Auditoría final estricta para Amazon KDP (falla si falta algún PNG o baja de 300 DPI)
python3 scripts/audit_kdp.py --pdf output/interior-kdp-final.pdf --expected-pages 136 --release
```

### Paso 4 — Subir a Amazon KDP (EE. UU.) + Módulos A+ en Canva
Con los PDFs definitivos (`output/interior-kdp-final.pdf` y `output/cover-kdp-wrap.pdf`), copiá metadatos, descripción HTML y categorías desde [`specs/01-teardown-and-strategy.md`](specs/01-teardown-and-strategy.md), y armamos los **5 módulos de Contenido A+ en Canva** usando las ilustraciones reales.

---

## Checklist Exacta de los 35 Archivos (4/35 Completados)

### Asset 0 — Referencia de Continuidad (NO va impreso en el libro)
- [x] `character_sheet_ref.png` — `2400 × 1600 px` (`3:2`) • Tinta B&N `#000000` sobre `#FFFFFF` ✅

### Tier A — Portada a Color Editorial (1/2)
- [x] `cover_front.png` — `1838 × 2775 px` (`2:3`, 300 DPI) • Color mate sobre `#FAF2E7` ✅ *(montada en portada)*
- [ ] `cover_back_spot.png` — mínimo `600 × 600 px` (rec. `1024 × 1024 px`, `1:1`) • Color mate sobre `#FAF2E7` *(viñeta contraportada)*

### Tier B — Aperturas de Sección y Capítulo B&N (1/9 — mín. `1260 × 1050 px`, `6:5`)
- [x] `intro_opener.png` — p. 7 (Introducción) ✅ *(375 DPI montada en libro)*
- [ ] `ch01_opener.png` — p. 11 (Cap. 1: School, Deadlines & Classroom Disasters)
- [ ] `ch02_opener.png` — p. 27 (Cap. 2: Friendships, Group Chats & Social Static)
- [ ] `ch03_opener.png` — p. 43 (Cap. 3: Crushes, Awkwardness & Hallway Physics)
- [ ] `ch04_opener.png` — p. 59 (Cap. 4: Family, Curfews & Household Drama)
- [ ] `ch05_opener.png` — p. 75 (Cap. 5: Phones, Social Media & Digital Chaos)
- [ ] `ch06_opener.png` — p. 91 (Cap. 6: Bodies, Periods, Outfits & Bad Hair Days)
- [ ] `ch07_opener.png` — p. 107 (Cap. 7: Overthinking, Panic & 2 A.M. Brain Spirals)
- [ ] `toolkit_opener.png` — p. 125 (Part II: The Pocket Emergency Toolkit)

### Tier C — Banner de Bingo y Viñeta de Cierre B&N (0/2)
- [ ] `bingo_header.png` — p. 10 • mínimo `1260 × 420 px` (`3:1`)
- [ ] `closing_vignette.png` — p. 133 • mínimo `1080 × 720 px` (`3:2`)

### Tier D — Spots Interiores de Leyes B&N (1/21 — mín. `1080 × 720 px`, `3:2`)
- [x] `ch01_spot01.png` — p. 13 (Law 01: Impresora atascada) ✅ *(375 DPI montada en libro)*
- [ ] `ch01_spot02.png` — p. 19 (Law 04: Gruñido en examen silencioso)
- [ ] `ch01_spot03.png` — p. 23 (Law 06: Página no estudiada en el libro)
- [ ] `ch02_spot01.png` — p. 29 (Law 08: Chat mudo con planta rodadora)
- [ ] `ch02_spot02.png` — p. 35 (Law 11: Decir no con paz y celular boca abajo)
- [ ] `ch02_spot03.png` — p. 39 (Law 13: Caminando por el borde de la vereda)
- [ ] `ch03_spot01.png` — p. 45 (Law 15: Saludo fantasma abortado al pelo)
- [ ] `ch03_spot02.png` — p. 51 (Law 18: Etiqueta de nombre con alitas saliendo del oído)
- [ ] `ch03_spot03.png` — p. 55 (Law 20: Cartel de flechas opuestas / señales mixtas)
- [ ] `ch04_spot01.png` — p. 61 (Law 22: Escritorio de tarea hecha + sombra en la puerta)
- [ ] `ch04_spot02.png` — p. 67 (Law 25: Dos plantas distintas prosperando juntas)
- [ ] `ch04_spot03.png` — p. 71 (Law 27: Composta Zen tomando agua en cena familiar)
- [ ] `ch05_spot01.png` — p. 77 (Law 29: Pulgar retrocediendo tras like accidental)
- [ ] `ch05_spot02.png` — p. 83 (Law 32: Juicio mental por "Leído")
- [ ] `ch05_spot03.png` — p. 87 (Law 34: Soltando el teléfono boca abajo sobre almohadas)
- [ ] `ch06_spot01.png` — p. 93 (Law 36: Atándose el buzo negro a la cintura con calma)
- [ ] `ch06_spot02.png` — p. 99 (Law 39: Pelo de comercial en pijama un sábado en casa)
- [ ] `ch06_spot03.png` — p. 103 (Law 41: Trío de rescate: alfiler, colita, manga)
- [ ] `ch07_spot01.png` — p. 109 (Law 43: Proyector retro sobre la cama a las 2 a.m.)
- [ ] `ch07_spot02.png` — p. 115 (Law 46: Cuaderno en blanco con 5 lápices alineados)
- [ ] `ch07_spot03.png` — p. 121 (Law 49: Montaña gigante vs. piedrita real)

---

## Mapa del Repositorio (Qué es cada carpeta)

| Carpeta / Archivo | Contenido |
| :--- | :--- |
| [`specs/`](specs/) | Los 3 documentos maestros: estrategia KDP (`01`), biblia visual y todos los prompts (`02`), arquitectura de 136 págs. (`03`). |
| [`data/`](data/) | Manuscrito completo en JSON (`book-meta.json`, `chapters/ch01.json`–`ch07.json`, `chapters/toolkit.json`) y `illustrations-manifest.json`. |
| [`assets/illustrations/`](assets/illustrations/) | **AQUÍ van tus 34 PNGs finales** (más `character_sheet_ref.png` si querés versionarlo). |
| [`assets/fonts/`](assets/fonts/) | Las 14 fuentes TrueType open-source (SIL OFL) listas para compilar offline. |
| [`templates/`](templates/) & [`styles/`](styles/) | Motor HTML/CSS Paged Media para el interior (`book.html.j2`) y portada wraparound (`cover.html.j2`). |
| [`scripts/`](scripts/) | `prep-illustrations.py`, `build.py`, `build-cover.py`, `audit_kdp.py`, `render_previews.py`. |
| [`output/`](output/) | PDFs compilados actualmente con placeholders (`interior-kdp-final.pdf`, `cover-kdp-wrap.pdf`) y vistas previas PNG en [`output/previews/`](output/previews/). |

### Vistas Previas Rápidas en GitHub
- **Portada Wraparound KDP (con guías de corte, lomo y barcode):** [`output/previews/cover_kdp_wrap_guides.png`](output/previews/cover_kdp_wrap_guides.png)
- **Índice de 1 sola página (p. 5):** [`output/previews/p05_toc.png`](output/previews/p05_toc.png)
- **Bingo + Apertura Cap. 1 (pp. 10–11):** [`output/previews/spread_p10_p11_bingo_and_ch01_opener.png`](output/previews/spread_p10_p11_bingo_and_ch01_opener.png)
- **Ejemplo Doble Página Ilustrada — Ley 01 (pp. 12–13):** [`output/previews/spread_p12_p13_law01_illustrated.png`](output/previews/spread_p12_p13_law01_illustrated.png)
- **Ejemplo Doble Página Tarjeta — Ley 02 (pp. 14–15):** [`output/previews/spread_p14_p15_law02_card.png`](output/previews/spread_p14_p15_law02_card.png)
- **Menú de Resets Físicos (pp. 126–127):** [`output/previews/spread_p126_p127_physical_reset_menu.png`](output/previews/spread_p126_p127_physical_reset_menu.png)
- **Recursos EE. UU. + Índice Rápido de Crisis (pp. 134–135):** [`output/previews/spread_p134_p135_resources_and_index.png`](output/previews/spread_p134_p135_resources_and_index.png)
