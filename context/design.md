# Design system: v3 "Pastel editorial"

**Intent (Sam, 3 Dec 2026):** our own mix of three influences, not a copy of any of them.
- **Datawrapper:** restraint, hairline grid, legend inside the sentence.
- **Exponential View:** a serif headline (but Newsreader, not their condensed serif) over a sans subtitle, mono for the small print, soft colour washes.
- **The earlier dark references:** headline as a claim, one highlighted value.

Pastel colours. Simple, clean titles and subtext. Nothing flashy; smooth lines.

Implemented in `render/theme.css` (tokens, type), `render/templates/chart.html` (anatomy) and `render/charts.js` (marks). Canvas is 1200×675 CSS px, exported at 2x = **2400×1350 PNG**.

## Anatomy (top to bottom)
1. **Kicker** (optional): `TOPIC · SCOPE`. IBM Plex Mono 12px, 500 weight, caps, 0.07em tracking, `--accent`, with a small plum square before it.
2. **Headline = the claim**: Newsreader Medium 33px, `--ink`. `meta.accent` (the punchline) is rendered in the same style as the rest: no italic, no colour. Let the words do the work. Keep it to **one line**: about 80 characters fit. Shorten the wording rather than wrap.
3. **Subtitle**: what is measured, plus units and transform. Inter 16px, `--soft`, one line. **Colour keys go here instead of a legend:** `[[plum:Today]]` renders as a short coloured line swatch followed by the label in bold ink.
4. **Chart**: fills the rest. Smooth (monotone) lines, warm hairline grid.
5. **Takeaways** (optional): 1–2 short sentences, Inter 14px.
6. **Footer**: Plex Mono 11px. Left side: `meta.notes` lines (method, rules, provisional flags), then `Source: …`. Right side: the **SJ logo** (`render/brand/sj-logo.svg`, 24px) + `meta.handle` wordmark in Newsreader (`config.BRAND` = "SJ Research").

Spec fields: `meta.kicker` (list), `headline`, `accent`, `subtitle`, `notes` (list), `source`, `handle`, `facts` (dict, not rendered).

## Tokens
| Token | Hex | Use |
|---|---|---|
| `--bg` | `#FAF8F5` | Warm paper |
| `--ink` | `#23222B` | Headline, labels, tag text |
| `--soft` | `#4A4857` | Subtitle, annotation body |
| `--muted` | `#77748A` | Ticks, footer |
| `--faint` | `#B4B0BD` | Leader lines, separators |
| `--grid` | `#ECE8E3` | Hairline grid (solid, never dashed) |
| `--zero` | `#A9A49C` | Zero/reference line, baseline |
| `--accent` | `#6A4F96` | Kicker, band labels |
| `--shade` | plum at 11% | Regime bands (or `bands[].color` for a series wash) |
| `--context` | `#CBC6D2` | De-emphasised history, if a chart needs a grey-ish series |

**Series palette, fixed order.** Validated on `#FAF8F5`: lightness, chroma, CVD ΔE ≥ 8, normal-vision ΔE ≥ 15. Contrast is below 3:1, so pastel lines must **always carry a direct label or a subtitle key**.

| Slot | Name | Line | Wash (`--<name>-wash`) | Role |
|---|---|---|---|---|
| 1 | `plum` | `#7B5EA7` | 16% | **Hero / latest**: 2.75px line or larger dot, plus the tag |
| 2 | `teal` | `#2A9FAD` | 16% | Comparison / history: 2px line, dots, stems at 35% |
| 3 | `ochre` | `#C9A045` | 20% | Third series |
| 4 | `rose` | `#D47A9C` | 16% | Fourth. More than four means small multiples |

The old v2 names still work as aliases: `coral`→plum, `blue`→teal, `amber`→ochre, `violet`→rose.

Re-validate if anything changes:
`python <dataviz-skill>/scripts/validate_palette.py "#7B5EA7,#2A9FAD,#C9A045,#D47A9C" --mode light --surface "#FAF8F5"`

## Marks and rules
- **One y-axis, always.** Different units mean rebasing, stacked panels, or two charts.
- **Tag** (`MI.tag`, or `end.pill: true`): one per chart, on the hero value.
  - Shape: 28px tall, radius 7, filled with the series wash, with a 3px solid bar in the hue on the left edge.
  - Text: Inter 14.5px semibold, `--ink`. Never white text on a saturated pill.
- **End labels**: Inter 14px semibold, ink, next to a 4.5px dot in the series colour.
- **Annotations**: Inter 13px. First line semibold ink (the date or event), the rest `--soft`. Leader lines 1px `--faint`. At most 3 per chart.
- **Bands**: rounded, plum wash at 11%. An optional `label` renders in small mono `--accent` at the top left.
- **Ticks**: Inter 12.5px `--muted`, tabular figures. Signed for % change (`+50`, `−25`); `pct` for levels (`−10%`). Use a true minus sign. The unit label and small count rows use mono.
- Every chart states its rule (threshold, window, separation) in `notes`, and flags provisional/live data.
- Interactive HTML gets a hover layer (crosshair or nearest-dot tooltip, white card, 6px radius). The PNG hides it.

## Layout types
| Type | Status | Reference story |
|---|---|---|
| `line`: lines + end labels/tag + bands + notes | ✅ `MI.line` | (none live; `stories/_template`) |
| Dot timeline: events as lollipops from zero, per-year counts row, highlighted latest | removed with `btc-crash-days` (in git history, commit 1518c52) | (none) |
| σ dot scatter: every day as a dot, ±band, outliers coloured, off-scale arrow, side panel | ✅ story-level `chart.js` | `btc-sigma-days` |
| Comparison table: Yes/No pills, deltas, "N of 5" score row | ⏳ | real-yield analogues |
| Stacked panels: shared x, separate y, bands across both | ⏳ | BTC dominance ex-stables |
| Area / stacked area with washes | ⏳ | (EV-style revenue mix) |

A story can draw a bespoke layout via `stories/<slug>/chart.js` setting `window.STORY_DRAW = (el, chart, opts) => {…}`. Build it from `MI.frame`, `MI.endLabels`, `MI.tag`, `MI.notes`, `MI.hover`, `MI.measure`, `MI.color` and `MI.wash`. Set `chart.marginTop` to make room for a row above the plot.
