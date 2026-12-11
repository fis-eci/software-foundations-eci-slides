# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Educational presentation slides for the Escuela Colombiana de Ingeniería (ECI). Each slide is a **standalone, self-contained HTML file** — a shared design system in `design-system/` is inlined into every slide by the build. No package manager. Open any slide `.html` file directly in a browser to view it. `build_presentations.py` (Python 3, standard library only) syncs the design system and merges each deck folder into a single-file presentation.

Author: Andersson David Sánchez Méndez (Monitor MYSD & DOPO).

Companion repository: [fis-eci/software-foundations-eci](https://github.com/fis-eci/software-foundations-eci) holds the full learning-unit material; each unit page there links to its deck here.

## Repository Structure

Ten slide decks, each in its own folder, with one built presentation per deck in the repo root:

- `CVS - MYSD & DOPO/` — 17 slides on Version Control Systems (Git/GitHub) → `CVS-presentation.html`
- `Pruebas Unitarias - DOPO/` — 9 slides on Unit Testing in Java (JUnit + BlueJ) → `PruebasUnitarias-presentation.html`
- `Oracle SQL Developer - MYSD/` — 11 slides on Oracle SQL environments (server vs. local) → `OracleSQL-presentation.html`
- `PostgreSQL VSC - MYSD/` — 12 slides on PostgreSQL in VS Code → `SQL-PostgreVSC-presentation.html`
- `Analisis Software Eclipse - DOPO/` — 15 slides on software analysis in Eclipse → `Analisis-Eclipse-presentation.html`
- `Analisis Software VSC - DOPO/` — 12 slides on software analysis in VS Code → `Analisis-VSC-presentation.html`
- `Diseno Astah - MYSD/` — 18 slides, Unit 5 design with Astah (Empresa comercializadora) → `DisenoMYSD-presentation.html`
- `Diseno Astah - DOPO/` — 23 slides, Unit 5 design with Astah (Batalla N) → `DisenoDOPO-presentation.html`
- `Historia Java - DOPO/` — 19 slides, Unit 6 Java history, ecosystem and JDK installation → `HistoriaJava-presentation.html`
- `POO - DOPO/` — 26 slides, Unit 7 object-oriented paradigm: pillars, relations, SOLID, design patterns → `POO-presentation.html`

`diagrams/` holds the UML diagrams of Units 5 and 7: `specs.py` declares every diagram with explicit coordinates (the layout students reproduce in Astah), `uml.py` renders them. The build runs it first and inlines `diagrams/out/<name>.frag.svg` wherever a slide has `<!--eci:svg:<name>--><!--/eci:svg:<name>-->`. The light standalone copies (`out/<name>.svg`, `out/en/<name>.svg`) are what the wiki shows, served from this repository's GitHub Pages site.

**English notation.** Diagrams and code use English identifiers by default; prose stays in Spanish. `diagrams/i18n/notation-en.json` is the single dictionary (phrases > identifiers > words of camelCase/snake_case names; quoted text, comments and strings are never translated), applied by `diagrams/notation.py`. `specs.py` writes `out/` (Spanish) and `out/en/` (English); the build inlines both (`.nt-en`/`.nt-es`) and writes a per-slide code map into `<script id="eci-nt">`; `eci-slides.js` swaps them with the footer button **Notación** or the `N` key (`#static-qa-nt-es` forces Spanish for QA). Code identifiers inside slide titles go in `<span class="nt">`. The wiki loads the SVGs and the dictionary from this site (`_includes/eci-notation.html`).

**Changing a diagram:** edit `diagrams/specs.py` (and the Spanish `.asta` in the wiki), add any new Spanish identifier to the dictionary, then run `python tools/sync.py` (diagrams, build, wiki check, `-EN.asta` copies via `tools/astah/astah_notation.py` and the Astah API). Rich-text notes cannot be relabelled, so the tool recreates them as plain notes at the same position, colour and anchor; anything it cannot recreate is left in a `.pending.json` for an agent with the Astah MCP server (see `.claude/skills/sync-diagrams/SKILL.md`).

`index.html` is the GitHub Pages landing page linking to every deck.

## Building

```bash
python build_presentations.py          # sync design system into every slide + build decks
python build_presentations.py --sync   # only sync the design system into the slides
```

Decks are declared in the `DECKS` list (folder, slide `count`, output file, title, `short` footer label, `theme`, `courses`). When adding or removing a slide, update that deck's `count` and the slide counts in `README.md` and `index.html`, then rebuild. The built `*-presentation.html` files embed each slide in its own iframe and add the presenter (transitions, `G` overview grid, swipe, immersive fullscreen) — regenerate them instead of editing them by hand.

## Design System

`design-system/` is the single source of truth for every slide:

- `eci-slides.css` — tokens, per-deck palettes (`body[data-deck]`), components, motion
- `eci-slides.js` — entrance choreography, 3D point sphere (`<canvas id="orb">`), card tilt, layout audit
- `eci-logo.svg` / `eci-emblem.svg` — official Escuela Colombiana de Ingeniería logo (Wikimedia Commons, CC BY-SA 4.0), recolorable via `currentColor`

The build inlines them into each slide between marker comments, so slides stay standalone:

- `<!--eci:head--><!--/eci:head-->` in `<head>`: fonts, Font Awesome, CSS, JS
- `<!--eci:frame--><!--/eci:frame-->` right after `<body>`: ambient background, ECI brand bar, footer (author, course, deck, page number, progress)
- `<!--eci:logo--><!--/eci:logo-->`: full ECI logo (covers and closings); `index.html` also uses `<!--eci:emblem-->`

Never edit content between markers — edit `design-system/` and rerun the build.

## HTML Slide Architecture

Every slide follows the same skeleton:

```html
<body class="slide" data-deck="cvs">            <!-- add "cover" for title/closing slides -->
<!--eci:frame--><!--/eci:frame-->
<div class="top-meta"><span class="chip on"><i class="fas fa-book-reader"></i>S1 · Teoría</span></div>
<main class="stage">
  <div class="head"><span class="kicker rv">S1: Teoría</span>
    <h1 class="h1" data-split>Título con <span class="grad">acento</span></h1></div>
  ...components...
</main>
```

- **Fixed canvas**: `1280×720px`; `.stage` sits between the 68px top bar and the 46px footer
- **Typography**: Inter (text) + JetBrains Mono (code, ligatures disabled so `<=` stays `<=`)
- **Components** (see the CSS for the full list): `.card` (+ `k1/k2/k3/kok/kwarn/kbad/kr`, `top-c`, `hl`, `tight`), `.ic`, `.list`, `.steps`/`.step`, `.flow`, `.code` + `.code-bar` + `pre` with `.k .t .s .f .n .c .a .g .p` highlight spans, `.note` (+ `tip/warn/bad/pause`), `.tag`, `.table`, `.link`, `.video`, `.dlg` (connection dialog mock), `.mini`, analysis tool colors `.t-sonar .t-pmd .t-jacoco .t-pit`, `.diagram` (click-to-zoom UML), active-learning `.pause-chip` (`repro`/`contrast`) and `.solution` (veiled until clicked; `data-veil` sets the prompt)
- **Motion**: `.rv`, `.rv-x`, `.rv-z` reveal in DOM order; `data-stagger` tags children; `data-split` animates headline words. `#static` in the URL (or `data-static` on the iframe) disables motion
- **Slide-specific CSS** goes in a small `<style>` after the `eci:head` marker. Classes used on `<a>` elements need a `.slide` prefix for `color` (`.slide a { color: inherit }`)
- **Language**: `lang="es"` (Spanish content throughout)

### Per-Deck Design Themes

| Deck | `data-deck` | Background | Primary accent | Secondary accent | Tertiary |
|---|---|---|---|---|---|
| CVS | `cvs` | `#05070d` | `#58a6ff` (blue) | `#2ea44f` (green) | `#a371f7` (violet) |
| Oracle SQL | `oracle` | `#050820` (navy) | `#00d4ff` (cyan) | `#ff6b35` (orange) | `#00ff88` (green) |
| PostgreSQL VSC | `postgres` | `#040814` (deep navy) | `#4fc3f7` (cyan) | `#00e58a` (green) | `#ff6b35` (orange) |
| Pruebas Unitarias | `junit` | `#031128` (Java blue) | `#f89820` (orange) | `#4caf50` (green) | `#4f8ff7` (blue) |
| Análisis Eclipse | `eclipse` | `#05070d` | `#f89820` (orange) | `#58a6ff` (blue) | `#2ea44f` (green) |
| Análisis VS Code | `vscode` | `#05070d` | `#2f9bff` (VS Code blue) | `#4fc3f7` (cyan) | `#2ea44f` (green) |
| Diseño MYSD | `dmysd` | `#04090f` | `#2dd4bf` (teal) | `#60a5fa` (blue) | `#f59e0b` (amber) |
| Diseño DOPO | `ddopo` | `#07060f` | `#a78bfa` (violet) | `#f472b6` (pink) | `#34d399` (green) |
| Historia Java | `java` | `#0b0807` (espresso) | `#f89820` (Java orange) | `#5b9bd5` (Java blue) | `#e0b27a` (cream) |
| POO | `poo` | `#050b0a` | `#34d399` (emerald) | `#818cf8` (indigo) | `#fbbf24` (amber) |

ECI institutional red `#e63323` is used for the brand and the progress bar on every deck.

## Working on Slides

- To add a new slide, copy the nearest existing slide in the same deck and edit the content inside `<main>`.
- Absolute pixel values are intentional; the fixed 1280×720 canvas makes positioning predictable.
- Verify layout by opening `N-slide.html#static-qa`: the design-system JS appends a hidden `<pre id="qa-report">` listing elements that spill into the footer, overflow the canvas, are clipped, or spill out of their container (an empty list `[]` means clean).
- External images should use stable CDNs (YouTube thumbnails: `https://i.ytimg.com/vi/<id>/hqdefault.jpg`) or data URIs.
- Keep shared styling in `design-system/`; do not add external `.css` files to slides.
