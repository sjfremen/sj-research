/* Macro Insights chart library (D3 v7).
 *
 * MI.line(el, chart, opts) draws a time-series line chart from a declarative spec.
 * The building blocks (MI.frame, MI.endLabels, MI.notes, MI.hover, MI.color) are
 * exported so a story's own chart.js can compose bespoke layouts (window.STORY_DRAW).
 *
 * Spec (chart):
 *   type: "line"
 *   y: { unit: "%", ticks: [..], domain: [min, max], format: "signed" | "plain" | "pct", ref: 0 }
 *   x: { ticks: [iso,..], format: "year" | "monthyear", domain: [iso, iso] }
 *   series: [{ id, label, color: "plum"|"teal"|"ochre"|"rose"|"context"|hex, width: 2,
 *              data: [[iso, value], ..], end: { text, pill: bool } }]   (pill = soft wash tag)
 *   bands: [{ start: iso, end: iso, label? }]
 *   marginLeft / marginRight / marginTop: optional fixed margins (align stacked panels)
 *   notes: [{ at: [iso, y], pos: [iso, y], text: [lines], anchor: "start"|"middle"|"end",
 *             valign: "top"|"bottom" }]
 */
(function () {
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  // v3 pastel palette; v2 names alias onto it so older specs still render.
  const ALIAS = { coral: "plum", blue: "teal", amber: "ochre", violet: "rose", kicker: "accent" };
  const NAMED = ["plum", "teal", "ochre", "rose", "context", "ink", "soft", "muted", "accent"];
  const named = (c) => ALIAS[c] || c;
  const color = (c) => (NAMED.includes(named(c)) ? css(`--${named(c)}`) : c);
  // Soft fill of a series hue (tags, bands, areas).
  const wash = (c, a = 0.16) => {
    const n = named(c);
    if (["plum", "teal", "ochre", "rose"].includes(n)) return css(`--${n}-wash`);
    const k = d3.color(color(c)); k.opacity = a; return k.formatRgb();
  };
  // Parse "YYYY-MM-DD" as a LOCAL date (new Date(iso) is UTC and shifts Jan 1 to Dec 31 west of GMT).
  const parse = (d) => {
    if (d instanceof Date) return d;
    const [y, m, day] = String(d).slice(0, 10).split("-").map(Number);
    return new Date(y, (m || 1) - 1, day || 1);
  };
  const MINUS = "−";

  function fmt(kind) {
    if (kind === "signed") return (v) => (v > 0 ? "+" : v < 0 ? MINUS : "") + Math.abs(v);
    if (kind === "pct") return (v) => (v < 0 ? MINUS : "") + Math.abs(v) + "%";
    return (v) => (v < 0 ? MINUS : "") + Math.abs(v);
  }

  function measure(svg, text, cls) {
    const t = svg.append("text").attr("class", cls).text(text);
    const w = t.node().getComputedTextLength();
    t.remove();
    return w;
  }

  /* Axes, grid, bands. Returns { svg, g, x, y, w, h, m }. */
  function frame(el, chart) {
    const W = el.clientWidth, H = el.clientHeight;
    const svg = d3.select(el).append("svg").attr("width", W).attr("height", H);
    const series = chart.series || [];
    const endW = d3.max(series, (s) => (s.end ? measure(svg, s.end.text, s.end.pill ? "tag-text" : "end-label") + (s.end.pill ? 22 : 0) : 0)) || 0;
    const yf = fmt(chart.y.format);
    const tickW = d3.max(chart.y.ticks, (t) => measure(svg, yf(t), "tick-label")) || 30;
    const m = { top: chart.marginTop ?? (chart.y.unit ? 22 : 8), right: chart.marginRight ?? endW + 26, bottom: 30, left: chart.marginLeft ?? tickW + 14 };
    const w = W - m.left - m.right, h = H - m.top - m.bottom;

    const allDates = series.flatMap((s) => s.data.map((d) => parse(d[0])));
    const xDomain = chart.x && chart.x.domain ? chart.x.domain.map(parse) : d3.extent(allDates);
    const x = d3.scaleTime().domain(xDomain).range([0, w]);
    const y = d3.scaleLinear().domain(chart.y.domain).range([h, 0]);
    const g = svg.append("g").attr("transform", `translate(${m.left},${m.top})`);

    // Regime bands
    (chart.bands || []).forEach((b) => {
      const x0 = x(parse(b.start)), x1 = Math.max(x(parse(b.end)), x0 + 4);
      g.append("rect").attr("class", "band").attr("x", x0).attr("y", 0).attr("width", x1 - x0).attr("height", h)
        .attr("rx", 3).style("fill", b.color ? wash(b.color, 0.10) : null);
      if (b.label) g.append("text").attr("class", "band-label").attr("x", x0 + 6).attr("y", 14).text(b.label);
    });

    // Horizontal grid + y labels
    chart.y.ticks.forEach((t) => {
      const isRef = chart.y.ref !== undefined && t === chart.y.ref;
      g.append("line").attr("class", isRef ? "zeroline" : "gridline")
        .attr("x1", 0).attr("x2", w).attr("y1", y(t)).attr("y2", y(t));
      g.append("text").attr("class", "tick-label").attr("x", -10).attr("y", y(t)).attr("dy", "0.34em")
        .attr("text-anchor", "end").text(yf(t));
    });
    if (chart.y.ref !== undefined && !chart.y.ticks.includes(chart.y.ref)) {
      g.append("line").attr("class", "zeroline").attr("x1", 0).attr("x2", w).attr("y1", y(chart.y.ref)).attr("y2", y(chart.y.ref));
    }
    if (chart.y.unit) {
      g.append("text").attr("class", "unit-label").attr("x", -10).attr("y", y(chart.y.ticks[chart.y.ticks.length - 1]) - 18)
        .attr("text-anchor", "end").text(chart.y.unit);
    }
    // Baseline + x labels
    g.append("line").attr("class", "baseline").attr("x1", 0).attr("x2", w).attr("y1", h).attr("y2", h);
    const xTicks = chart.x && chart.x.ticks ? chart.x.ticks.map(parse) : x.ticks(6);
    const xf = chart.x && chart.x.format === "monthyear" ? d3.timeFormat("%b %Y") : d3.timeFormat("%Y");
    xTicks.forEach((t) => {
      g.append("text").attr("class", "tick-label").attr("x", x(t)).attr("y", h + 21).attr("text-anchor", "middle").text(xf(t));
    });
    return { svg, g, x, y, w, h, m };
  }

  function drawSeries(f, chart) {
    // Thin comparison series first, hero (thickest) on top.
    const ordered = [...chart.series].sort((a, b) => (a.width || 2) - (b.width || 2));
    ordered.forEach((s) => {
      const line = d3.line().defined((d) => d[1] !== null).x((d) => f.x(parse(d[0]))).y((d) => f.y(d[1])).curve(d3.curveMonotoneX);
      f.g.append("path").attr("class", "series").attr("d", line(s.data))
        .attr("stroke", color(s.color)).attr("stroke-width", s.width || 2);
    });
  }

  /* End dots + direct labels, nudged apart vertically so they never collide. */
  function endLabels(f, series) {
    const items = series.filter((s) => s.end).map((s) => {
      const last = s.data.filter((d) => d[1] !== null).slice(-1)[0];
      return { s, px: f.x(parse(last[0])), py: f.y(last[1]), ly: f.y(last[1]) };
    }).sort((a, b) => a.py - b.py);
    const GAP = 30;
    for (let i = 1; i < items.length; i++) {
      if (items[i].ly - items[i - 1].ly < GAP) items[i].ly = items[i - 1].ly + GAP;
    }
    items.forEach(({ s, px, py, ly }) => {
      const c = color(s.color);
      f.g.append("circle").attr("class", "end-dot").attr("cx", px).attr("cy", py).attr("r", 4.5).attr("fill", c);
      const lx = px + 12;
      if (s.end.pill) tag(f, lx - 2, ly, s.end.text, s.color);
      else f.g.append("text").attr("class", "end-label").attr("x", lx).attr("y", ly).attr("dy", "0.35em").text(s.end.text);
    });
  }

  /* The one highlighted value per chart: a soft wash tag with a hue edge, ink text.
   * (x, yMid) is the tag's left edge and vertical centre. Returns its width. */
  function tag(f, x0, yMid, text, c) {
    const tw = measure(f.svg, text, "tag-text"), w = tw + 20;
    const g = f.g.append("g").attr("class", "tag");
    g.append("rect").attr("x", x0).attr("y", yMid - 14).attr("width", w).attr("height", 28).attr("rx", 7).attr("fill", "var(--bg)");
    g.append("rect").attr("x", x0).attr("y", yMid - 14).attr("width", w).attr("height", 28).attr("rx", 7).attr("fill", wash(c));
    g.append("rect").attr("x", x0).attr("y", yMid - 14).attr("width", 3).attr("height", 28).attr("rx", 1.5).attr("fill", color(c));
    g.append("text").attr("class", "tag-text").attr("x", x0 + 11).attr("y", yMid).attr("dy", "0.35em").text(text);
    return w;
  }

  /* Annotations: multi-line text block at `pos`, thin leader line from `at`. */
  function notes(f, list) {
    (list || []).forEach((n) => {
      const LH = 19;
      const px = f.x(parse(n.pos[0])), py = f.y(n.pos[1]);
      const lines = Array.isArray(n.text) ? n.text : [n.text];
      const top = n.valign === "bottom" ? py - (lines.length - 1) * LH : py;
      if (n.at) {
        const ax = f.x(parse(n.at[0])), ay = f.y(n.at[1]);
        const ly = n.valign === "bottom" ? py + 6 : top - 15;
        f.g.append("line").attr("class", "note-line").attr("x1", ax).attr("y1", ay).attr("x2", px).attr("y2", ly);
      }
      const t = f.g.append("text").attr("class", "note").attr("text-anchor", n.anchor || "start");
      lines.forEach((l, i) => t.append("tspan").attr("x", px).attr("y", top + i * LH)
        .attr("class", i === 0 && lines.length > 1 ? "note-strong" : null).text(l));
    });
  }

  /* Crosshair + tooltip (skipped in static/PNG mode). */
  function hover(el, f, series, chart) {
    const tip = d3.select(el).append("div").attr("class", "tooltip");
    const vline = f.g.append("line").attr("class", "hover-line").attr("y1", 0).attr("y2", f.h).style("display", "none");
    const yf = chart.y.format === "signed" || chart.y.format === "pct"
      ? (v) => (v > 0 ? "+" : v < 0 ? MINUS : "") + Math.abs(v).toFixed(1) + (chart.y.unit === "%" ? "%" : "")
      : (v) => v.toFixed(1);
    const bis = d3.bisector((d) => parse(d[0])).center;
    f.g.append("rect").attr("class", "hover-rect").attr("width", f.w).attr("height", f.h).attr("fill", "transparent")
      .on("mousemove", (ev) => {
        const [mx] = d3.pointer(ev);
        const t = f.x.invert(mx);
        const rows = series.map((s) => ({ s, d: s.data[bis(s.data, t)] }));
        const xs = f.x(parse(rows[0].d[0]));
        vline.style("display", null).attr("x1", xs).attr("x2", xs);
        tip.style("display", "block")
          .style("left", `${f.m.left + xs + 14}px`).style("top", `${f.m.top + 10}px`)
          .html(`<div class="t-date">${d3.timeFormat("%b %Y")(parse(rows[0].d[0]))}</div>` +
            rows.map((r) => `<div><span class="swatch" style="background:${color(r.s.color)}"></span>${r.s.label}: <b>${r.d[1] === null ? "n/a" : yf(r.d[1])}</b></div>`).join(""));
      })
      .on("mouseleave", () => { vline.style("display", "none"); tip.style("display", "none"); });
  }

  function line(el, chart, opts = {}) {
    const f = frame(el, chart);
    drawSeries(f, chart);
    notes(f, chart.notes);
    endLabels(f, chart.series);
    if (!opts.static) hover(el, f, chart.series, chart);
    return f;
  }

  window.MI = { line, frame, drawSeries, endLabels, notes, hover, tag, color, wash, fmt, parse, measure };
})();
