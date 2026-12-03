# Design system: light editorial

Implemented in `render/theme.css` (tokens, type) and `render/charts.js` (marks). Canvas is 1200×675 CSS px, exported at 2x = **2400×1350 PNG** (16:9, X/LinkedIn friendly).

## Anatomy (top to bottom)
1. **Kicker**: `REGION · TOPIC`, 17px, 600 weight, caps, 0.14em tracking, `--kicker`.
2. **Headline = the claim**: 39px Inter Bold, `--ink`. Ends in an **accent phrase** in Instrument Serif Italic at 1.2×, `--kicker` (e.g. *in 2000.*, *rose twice as fast*, *not 58.5%*). Must fit on one line; shorten rather than wrap.
3. **Subtitle**: exactly what is measured, units and transform. 21px, `--muted`.
4. **Chart**: fills the remaining space.
5. **Takeaways** (optional): 1–3 short sentences, 16px semibold, `--kicker`.
6. **Footnote**: line 1 `Source: …, date range.`; line 2 method, derived definitions and rules. 13.5px `--muted`.
7. **Handle** bottom right: `@samjrule`.

## Tokens
| Token | Hex | Use |
|---|---|---|
| `--bg` | `#F6F4EF` | Warm off-white canvas |
| `--ink` | `#1E3448` | Headline, notes |
| `--muted` | `#5E7385` | Subtitle, ticks, footnote, leader lines |
| `--kicker` | `#3A7CC0` | Kicker, accent phrase, takeaways |
| `--grid` | `#E1E4E6` | Solid hairline gridlines (never dashed) |
| `--zero` | `#9AA8B4` | Zero/reference line and baseline |
| `--shade` | `rgba(58,124,192,.13)` | Regime bands |

**Series palette, fixed order** (validated: lightness, chroma, CVD ΔE ≥ 8, normal-vision ΔE ≥ 15, contrast ≥ 3:1 on `--bg`):

| Slot | Name | Hex | Role |
|---|---|---|---|
| 1 | `coral` | `#E2583A` | **Hero series**: thick (4px), pill end label |
| 2 | `blue` | `#3A7CC0` | Comparison series: thin (2px), plain end label |
| 3 | `amber` | `#A87A18` | Third series |
| 4 | `violet` | `#7A5CC4` | Fourth series. More than this means small multiples instead |

Re-run the validator if the palette changes:
`python <dataviz-skill>/scripts/validate_palette.py "#E2583A,#3A7CC0,#A87A18,#7A5CC4" --mode light --surface "#F6F4EF"`

## Rules
- **One y-axis, always.** Different units mean rebasing to an index, splitting into stacked panels, or two charts.
- **Direct labels, no legend.** End label = `Name ±value` in the series colour; the hero gets a pill. Labels are nudged apart automatically.
- Annotations: plain text in `--ink`, 1px `--muted` leader line to the exact point. Name the episode and give both numbers.
- Never put a number on every point. At most 2–3 annotations.
- Ticks: signed format for % change (`+50`, `−25`). Unit label (`%`) above the top tick.
- The interactive HTML gets a crosshair and tooltip. The PNG (`static`) hides them.

## Layout types
| Type | Status | Reference |
|---|---|---|
| `line`: lines + end pills + bands + notes | ✅ `MI.line` | Singapore chips |
| Comparison table: Yes/No pills, delta values, "N of 5" score row | ⏳ Phase 1b | Real-yield analogues |
| Stacked panels: shared x, separate y, bands across both | ⏳ Phase 1b | BTC dominance ex-stables |
| Map backdrop: state shapes behind a line chart | ⏳ Phase 1b | PJM power bills |

A story can draw a bespoke layout by adding `stories/<slug>/chart.js` that sets `window.STORY_DRAW = (el, chart, opts) => {…}` using `MI.frame`, `MI.endLabels`, `MI.notes`, `MI.hover`.
