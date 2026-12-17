---
name: marp
description: >-
  Builds airy, mathematically rigorous, visually driven Marp presentations
  grounded in the current project (research experiments, codebases, or open
  technical topics). Uses 100% native inline SVG diagrams and data charts,
  intra-slide progressive builds without page-to-page transitions, portable
  exports (HTML, PDF, solid PPTX, editable PPTX), and mandatory visual
  inspection. Trigger on requests to create slides, presentations, decks, or
  Marp exports from a project or technical topic.
metadata:
  category: research
---

# MARP

## Overview

Automates the creation of publication-grade **Marp** presentations tailored to the active workspace. Every deck enforces **one focal concept per slide**, **low text density** (≤ 40 words of prose per slide), **100 % native inline SVG** diagrams and real-data charts, and **intra-slide progressive builds** (highlighting/dimming elements in place with **zero page-to-page transitions**) so the presentation behaves identically in HTML, PDF, solid PPTX, and editable PPTX.

---

## Dependencies

* **`uv`**: Required to run `scripts/marp_deck.py` via `uv run` (ensure `uv` is installed on `PATH`).
* **Contextual integration (optional)**: When executed inside a research project, automatically recognizes `DESIGN.md` (from `experiment-planner`) and `IMPLEMENTATION.md`, `results/`, `reports/summary.md` (from `experiment-reporter`).

---

## Quick Start

```bash
SKILL_DIR="<path-to-this-skill-dir>"  # directory containing this SKILL.md

# 1. Check local export capabilities (node/npx, Chrome/Brave, LibreOffice, pdftoppm)
uv run "$SKILL_DIR/scripts/marp_deck.py" check-env --output /tmp/marp_env.json

# 2. Validate generated Marp Markdown before exporting
uv run "$SKILL_DIR/scripts/marp_deck.py" validate-md --input deck.md --output /tmp/marp_val.json

# 3. Export requested formats
uv run "$SKILL_DIR/scripts/marp_deck.py" export \
  --input deck.md --out-dir ./slides --name deck \
  --formats html,pdf,pptx-solid,pptx-editable --output /tmp/marp_exp.json
```

---

## Interactive Workflow (5 Phases)

Follow these five phases strictly in order. Never skip Phase 2 or Phase 3.

### Phase 1 — Workspace Auto-Detection

Scan the current workspace root (using your harness's file-listing/reading capabilities) to classify the project mode:

1. **Research Mode**: Presence of `DESIGN.md`, `IMPLEMENTATION.md`, `results/`, or `reports/summary.md`. Extract ground-truth hypotheses, conditions, measured metrics (`metrics.json`, `.csv`), and caveats. **Never invent or extrapolate numbers.**
2. **Engineering Mode**: Presence of `README.md`, `src/`, `docs/`, `package.json`, or `pyproject.toml`. Extract system architecture, data flows, key interfaces, and benchmarks.
3. **Open Conceptual Mode**: Empty workspace or user asks for a standalone technical/scientific topic.

### Phase 2 — Calibration Interview (MANDATORY)

Because this skill is generic and reusable across authors and contexts, **never hardcode personal info or output paths**. Ask the user (1–2 compact rounds using your harness's question/prompt capability) to collect:

1. **Author, Affiliation & Language**: Presenter name, optional affiliation/context, and presentation language.
2. **Audience, Duration & Depth**: Target audience, target duration/length, and mathematical/code rigor level.
3. **Visual Theme** (`assets/`):
   * `theme-academic.css` — Light slate canvas (`#F8FAFC`), indigo/cyan/amber accents, dark hero cover/closing.
   * `theme-dark-tech.css` — Dark navy canvas (`#0B1120`), neon cyan/indigo accents.
   * `theme-editorial.css` — Warm ivory canvas (`#FAF9F6`), charcoal/terracotta/teal accents.
4. **Export Formats & Destination**: Which formats to generate (`html`, `pdf`, `pptx-solid`, `pptx-editable`) and the exact output directory + base filename.

### Phase 3 — Storyboard & Progressive-Build Proposal (Approval Gate)

Before generating Markdown, present a structured outline to the user containing:

* **Conceptual slide list**: Title + single takeaway per slide (target ≤ 40 words of body prose per slide).
* **Visual plan**: Which real project metrics/curves will be drawn as native inline SVGs (citing exact source files) and which architecture/math diagrams will be created.
* **Progressive-build map**: Which complex diagrams or comparisons will unfold step-by-step in place (`Paso k/N`, dimming inactive blocks with `.dim` / `<g opacity="0.14">` and highlighting active ones with `.focus-card` / `.focus-cyan` / `.focus-amber`).

**Wait for explicit user approval before proceeding to Phase 4.**

### Phase 4 — Deterministic Generation & Static Validation

1. Write a temporary Python builder script in a **scratch directory outside the project** (e.g., `/tmp/marp_scratch/build_deck.py` or your harness's scratch directory) to emit `<out-dir>/<name>.md`. Using a generator guarantees **zero spatial jitter** across progressive-build frames and **unique `<defs>` IDs** per frame (`f01`, `f02`, …).
2. Read and embed the chosen CSS file from `assets/theme-*.css` inside `<style>...</style>` right after the frontmatter:
   ```yaml
   ---
   marp: true
   theme: default
   size: 16:9
   paginate: true
   math: mathjax
   footer: "<Title> · <Author>"
   ---
   ```
   *(Never add `transition:` in frontmatter or `<!-- _transition: ... -->` directives.)*
3. Follow `references/svg_patterns.md` for all diagrams and data charts.
4. Run `validate-md` via `uv run`:
   ```bash
   uv run "$SKILL_DIR/scripts/marp_deck.py" \
     validate-md --input <deck.md> --output <scratch>/validate.json
   ```
   Fix all reported errors until exit code is `0`.

### Phase 5 — Export, Mandatory Visual Inspection & Delivery

1. Run `check-env` and `export` via `uv run` for the user's requested formats.
2. If `pdf` was exported (or temporarily export `pdf` to scratch if only `html`/`pptx` was requested), run `render-preview` into `<scratch>/preview/` (`--dpi 120`).
3. **Mandatory Visual Inspection**: Inspect the rendered PNGs visually using your harness's image-reading capability (inspecting every conceptual scene and consecutive progressive-build frames) to verify:
   * Zero raw LaTeX/MathJax strings (`$`, `\frac`, etc.).
   * Zero text clipping, overflow, footer overlap, or SVG label collisions.
   * Exact spatial alignment across consecutive `Paso k/N` frames.
   If any defect appears, fix the scratch builder script, regenerate, re-export, and re-inspect the affected PNGs.
4. Run `verify-outputs` via `uv run` to confirm exact frame counts, `0` `data-transition=` attributes in HTML, and valid PPTX XML structures.
5. Deliver clickable `file://` links to the clean deliverables (keeping the output directory free of temporary PNGs or builder scripts).

---

## Utility Scripts

All subcommands of `scripts/marp_deck.py` require `--output <json_path>` and write structured JSON reports:

* `check-env --output <json>`: Discovers `node`, `npx`, Chromium/Chrome/Brave (`CHROME_PATH`), `libreoffice`, `pdftoppm`, and `pdfinfo`.
* `validate-md --input <md> --output <json>`: Enforces zero slide transitions, zero blank lines inside `<svg>`, unique `<defs>` IDs, no raw `$...$` inside HTML `<table>`, and no external image links.
* `export --input <md> --out-dir <dir> --name <base> --formats <csv> --output <json>`: Runs Marp CLI (`--bespoke.transition=false --bespoke.progress` for HTML).
* `render-preview --pdf <pdf> --out-dir <dir> [--dpi 120] [--first-page N --last-page M] --output <json>`: Converts PDF pages to PNGs via `pdftoppm`.
* `verify-outputs --out-dir <dir> --name <base> --expected-frames <N> --formats <csv> --output <json>`: Validates HTML sections/`data-transition`, PDF pages, solid PPTX media count, and editable PPTX `<a:t>` text runs.

---

## Error Handling

* **Missing dependencies**: `export` exports all formats whose dependencies are satisfied, skips formats with missing tools (e.g., `libreoffice` for `pptx-editable`), records exact install instructions in the JSON report, and exits with code `1`. Report the successfully exported files AND the exact missing dependency/command to the user.
* **Validation failures**: Never bypass `validate-md` errors; fix the Markdown generator first.

---

## Common Mistakes

1. **Blank lines inside `<svg>...</svg>`**: CommonMark terminates HTML blocks on blank lines, breaking SVG rendering. Keep every `<svg>` block free of empty lines.
2. **Raw `$...$` inside HTML `<table>...</table>`**: Markdown-it does not parse MathJax inside raw HTML tables. Use Markdown pipe tables or HTML `<i>`, `<sup>`, `<sub>` tags.
3. **Missing blank lines inside layout `<div>`s**: Always leave a blank line after `<div ...>` and before `</div>` whenever Markdown or MathJax (`$...$` / `$$...$$`) is inside.
4. **Duplicate SVG `<defs>` IDs across slides**: All slides share one DOM in HTML export; always suffix marker/gradient IDs with the frame index (`f01`, `f02`, …).
5. **Mixing slide-to-slide transitions with progressive builds**: Never use `transition: fade` or `_transition: slide` with progressive frames; page wipes destroy the in-place spotlight effect.
