/* Dot timeline ("lollipops" hanging from zero): one dot per event, per-year counts along the top.
 * chart.events: [{date, value, from, to, hours, label: [lines] | null, highlight}]
 * chart.counts: [{year, n}]
 * Candidate for promotion to MI.dots once a second story needs it. */
window.STORY_DRAW = (el, chart, opts) => {
  const f = MI.frame(el, chart);
  const { g, x, y } = f;
  const blue = MI.color("blue"), coral = MI.color("coral");
  const at = (e) => MI.parse(e.date.slice(0, 10));

  // Year dividers (very light) so the per-year counts read as columns
  chart.counts.forEach((c) => {
    const x0 = x(new Date(c.year, 0, 1));
    if (c.year > chart.counts[0].year) g.append("line").attr("class", "gridline").attr("x1", x0).attr("x2", x0).attr("y1", -30).attr("y2", f.h);
    const xm = x(new Date(c.year, 6, 1));
    g.append("text").attr("class", "small-label").attr("x", xm).attr("y", -14).attr("text-anchor", "middle")
      .style("font-weight", 600).style("fill", c.n >= 10 ? "var(--ink)" : "var(--muted)").text(c.n);
  });

  // Stems + dots (past first, highlight last so it sits on top)
  const evs = [...chart.events].sort((a, b) => a.highlight - b.highlight);
  evs.forEach((e) => {
    const cx = x(at(e)), cy = y(e.value), c = e.highlight ? coral : blue;
    g.append("line").attr("x1", cx).attr("x2", cx).attr("y1", y(0)).attr("y2", cy)
      .attr("stroke", c).attr("stroke-width", e.highlight ? 2 : 1).attr("stroke-opacity", e.highlight ? 1 : 0.45);
    g.append("circle").attr("cx", cx).attr("cy", cy).attr("r", e.highlight ? 6 : 4)
      .attr("fill", c).attr("stroke", "var(--bg)").attr("stroke-width", e.highlight ? 2 : 1);
  });

  // Labels: plain notes for history, pill for the highlighted event
  chart.events.filter((e) => e.label).forEach((e) => {
    const cx = x(at(e)), cy = y(e.value);
    if (e.highlight) {
      const txt = e.label.join(" ");
      const tw = MI.measure(f.svg, txt, "pill-text");
      const px = Math.min(cx - tw / 2 - 9, f.w - tw - 18), py = cy + 14;
      g.append("rect").attr("x", px).attr("y", py).attr("width", tw + 18).attr("height", 28).attr("rx", 5).attr("fill", coral);
      g.append("text").attr("class", "pill-text").attr("x", px + 9).attr("y", py + 14).attr("dy", "0.35em").text(txt);
      return;
    }
    const left = cx > f.w * 0.75;
    const t = g.append("text").attr("class", "note").attr("text-anchor", left ? "end" : "start");
    const y0 = cy + 4 - (e.label.length - 1) * 8.5;
    e.label.forEach((l, i) => t.append("tspan").attr("x", cx + (left ? -10 : 10)).attr("y", y0 + i * 17)
      .attr("class", i === 0 ? "note-strong" : null).text(l));
  });

  if (opts.static) return;
  // Hover: nearest event within 20px
  const tip = d3.select(el).append("div").attr("class", "tooltip");
  const fmtUsd = d3.format("$,.0f");
  g.append("rect").attr("class", "hover-rect").attr("width", f.w).attr("height", f.h).attr("fill", "transparent")
    .on("mousemove", (ev) => {
      const [mx, my] = d3.pointer(ev);
      const best = d3.least(chart.events, (e) => Math.hypot(x(at(e)) - mx, (y(e.value) - my) * 0.3));
      if (!best || Math.abs(x(at(best)) - mx) > 20) { tip.style("display", "none"); return; }
      tip.style("display", "block").style("left", `${f.m.left + x(at(best)) + 12}px`).style("top", `${f.m.top + y(best.value) - 10}px`)
        .html(`<div class="t-date">${best.date} UTC</div><b>${MI.fmt("pct")(best.value)}</b> in ${best.hours}h<br>${fmtUsd(best.from)} → ${fmtUsd(best.to)}`);
    })
    .on("mouseleave", () => tip.style("display", "none"));
};
