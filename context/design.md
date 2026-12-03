# Design system: light editorial v2 ("Datawrapper-plus")

**Intent:** halfway between Datawrapper (calm, near-white, small type, quiet footer, colour keys inside the subtitle) and the dark editorial references (headline as a claim with a serif-italic accent, end pills, rule-based shading). Don't copy the references; keep their best devices and simplify everything else.

Implemented in `render/theme.css` (tokens, type), `render/templates/chart.html` (anatomy) and `render/charts.js` (marks). Canvas is 1200×675 CSS px, exported at 2x = **2400×1350 PNG**.

## Anatomy (top to bottom)
1. **Kicker** (optional): `TOPIC · SCOPE`, 13px, 600 weight, caps, 0.1em tracking, `--kicker`.
2. **Headline = the claim**: 31px Inter Bold, `--ink`. Ends in an **accent phrase** in Instrument Serif Italic at 1.16×, `--kicker` (*in 2000.*, *today's was the worst since 2024.*). Aim for one line; two is acceptable, but never strand one word on line 2.
3. **Subtitle**: what is measured, units and transform, 17px `--muted`, one line where possible. **Colour keys go here instead of a legend:** write `[[coral:Today]]` or `[[blue:volume]]` and it renders as bold coloured text.
4. **Chart**: fills the rest. Thin lines, solid hairline grid.
5. **Takeaways** (optional): 1–2 short sentences, 14px.
6. **Footer** (12px): `meta.notes` lines (method, rules, provisional flags) in `--muted`, then one credit line, `Source: <meta.source> · Chart: <meta.handle>`.

Spec fields: `meta.kicker` (list), `headline`, `accent`, `subtitle`, `notes` (list), `source`, `handle`, `facts` (dict, not rendered).

## Tokens
| Token | Hex | Use |
|---|---|---|
| `--bg` | `#FCFBF8` | Near-white, faintly warm |
| `--ink` | `#1B2A38` | Headline, notes |
| `--muted` | `#6B7785` | Subtitle, ticks, footer |
| `--faint` | `#9AA3AD` | Leader lines, separators, credit labels |
| `--kicker` | `#3A7CC0` | Kicker, accent phrase |
| `--grid` | `#E8EAEC` | Solid hairline gridlines (never dashed) |
| `--zero` | `#8A939C` | Zero/reference line and baseline |
| `--shade` | `rgba(58,124,192,.10)` | Regime bands |

**Series palette, fixed order** (validated on `#FCFBF8`: lightness, chroma, CVD ΔE ≥ 8, normal-vision ΔE ≥ 15, contrast ≥ 3:1):

| Slot | Name | Hex | Role |
|---|---|---|---|
| 1 | `coral` | `#E2583A` | **Hero / latest**: 3px line or larger dot, pill label |
| 2 | `blue` | `#3A7CC0` | Comparison / history: 1.75px line, small dots, stems at 45% opacity |
| 3 | `amber` | `#A87A18` | Third series |
| 4 | `violet` | `#7A5CC4` | Fourth. More than this means small multiples |

Re-validate if anything changes:
`python <dataviz-skill>/scripts/validate_palette.py "#E2583A,#3A7CC0,#A87A18,#7A5CC4" --mode light --surface "#FCFBF8"`

## Rules
- **One y-axis, always.** Different units mean rebasing, stacked panels, or two charts.
- Identity comes from **subtitle colour keys + direct end labels**. No legend box.
- Pills: 28px tall, 5px radius, white bold 15px text. One pill per chart, on the hero/latest value.
- Annotations: 13.5px `--ink`, first line semibold (the date), second line the number. Leader lines 1px `--faint`. At most 3.
- Ticks 13px, signed for % change (`+50`, `−25`) or `pct` for levels (`−10%`). True minus sign.
- Every chart states its rule (threshold, window, separation) in `notes`. Flag provisional/live data.
- Interactive HTML gets a hover layer (crosshair or nearest-dot tooltip). The PNG hides it.

## Layout types
| Type | Status | Reference story |
|---|---|---|
| `line`: lines + end pills + bands + notes | ✅ `MI.line` | `sg-chip-exports` |
| Dot timeline: events as lollipops from zero, per-year counts row, highlighted latest | ✅ story-level `chart.js` (promote to `MI.dots` on second use) | `btc-crash-days` |
| Comparison table: Yes/No pills, deltas, "N of 5" score row | ⏳ | real-yield analogues |
| Stacked panels: shared x, separate y, bands across both | ⏳ | BTC dominance ex-stables |
| Map backdrop: state shapes behind a line chart | ⏳ | PJM power bills |

A story can draw a bespoke layout via `stories/<slug>/chart.js` setting `window.STORY_DRAW = (el, chart, opts) => {…}`, built from `MI.frame`, `MI.endLabels`, `MI.notes`, `MI.hover`, `MI.measure`, `MI.color`. Set `chart.marginTop` to make room for a row above the plot.
