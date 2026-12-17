# SVG Patterns for Marp Presentations

All visuals in `marp` are **100% self-contained inline `<svg>` elements**. Never reference external `.png`/`.jpg`/`.svg` files.

## Mandatory Rules

1. **Explicit `viewBox`**: Always specify `viewBox="0 0 W H"`, `width="100%"`, and `style="max-height: ...px;"`.
2. **Zero blank lines inside `<svg>...</svg>`**: CommonMark terminates an HTML block at the first blank line. Never leave empty lines inside an `<svg>`.
3. **Unique `<defs>` IDs per frame**: All slides share one DOM in `html` export. Suffix every `<marker>`, `<linearGradient>`, or `<radialGradient>` ID with the frame index (e.g., `arrow-f04`, `glow-f01`).
4. **System sans-serif fonts**: Use `font-family="Inter, Segoe UI, Arial, sans-serif"`.
5. **Zero spatial jitter in progressive builds**: Keep identical coordinates across all frames of a scene. Toggle visibility only via `<g opacity="1">` vs `<g opacity="0.14">` (or `0.10`).

---

## Pattern 1: Progressive-Build Architecture Diagram

```xml
<svg viewBox="0 0 540 320" width="100%" style="max-height: 360px;" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arrow-f04" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#4F46E5"/>
    </marker>
  </defs>
  <g opacity="{step1_op}">
    <rect x="30" y="120" width="130" height="56" rx="8" fill="#EEF2FF" stroke="#4F46E5" stroke-width="2"/>
    <text x="95" y="152" font-family="Inter, sans-serif" font-size="13" font-weight="800" fill="#312E81" text-anchor="middle">Input Block</text>
  </g>
  <g opacity="{step2_op}">
    <line x1="160" y1="148" x2="215" y2="148" stroke="#4F46E5" stroke-width="2.2" marker-end="url(#arrow-f04)"/>
    <rect x="220" y="120" width="140" height="56" rx="8" fill="#ECFEFF" stroke="#0891B2" stroke-width="2"/>
    <text x="290" y="152" font-family="Inter, sans-serif" font-size="13" font-weight="800" fill="#155E75" text-anchor="middle">Core Transform</text>
  </g>
</svg>
```

---

## Pattern 2: Real Data Bar / Ablation Chart (From `metrics.json` / CSV)

Compute bar heights proportionally in the Python builder from actual measured values — **never hardcode or invent numbers**.

```python
def svg_bar_chart(items: list[tuple[str, float, str]], unit: str, fid: str) -> str:
    # items = [("Baseline", 0.72, "#94A3B8"), ("Proposed", 0.89, "#4F46E5")]
    max_val = max(v for _, v, _ in items) * 1.15 or 1.0
    base_y, chart_h = 200, 145
    bars = []
    for i, (label, val, color) in enumerate(items):
        x = 65 + i * 115
        h = round((val / max_val) * chart_h, 1)
        y = round(base_y - h, 1)
        bars.append(
            f'<rect x="{x}" y="{y}" width="54" height="{h}" rx="4" fill="{color}"/>'
            f'<text x="{x+27}" y="{y-7}" font-size="11" font-weight="800" fill="#0F172A" text-anchor="middle">{val:.3f}{unit}</text>'
            f'<text x="{x+27}" y="{base_y+18}" font-size="11" font-weight="700" fill="#475569" text-anchor="middle">{label}</text>'
        )
    w = max(320, 90 + len(items) * 115)
    return (
        f'<svg viewBox="0 0 {w} 240" width="100%" style="max-height: 290px;" xmlns="http://www.w3.org/2000/svg">'
        f'<line x1="35" y1="{base_y}" x2="{w-25}" y2="{base_y}" stroke="#64748B" stroke-width="1.8"/>'
        + "".join(bars)
        + "</svg>"
    )
```

---

## Pattern 3: Heatmap / Matrix Grid

Use a crisp `<g stroke="#FFFFFF" stroke-width="1">` grid with centered numeric labels for attention weights, confusion matrices, or ablation grids. Keep text contrast high (`#FFFFFF` on dark cells, `#1E1B4B` on light cells).
