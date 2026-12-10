/* Stacked panels sharing one time axis, each a full MI line chart with its own y-scale (no dual axis).
 * chart.panels: [{ title, sub, y, x, series, bands, marginLeft, marginRight }]
 * Panel heights split the card in proportion to chart.weights (default equal). */
window.STORY_DRAW = (el, chart, opts) => {
  const panels = chart.panels;
  const weights = chart.weights || panels.map(() => 1);
  const HEAD = 34, GAP = 26;
  const total = el.clientHeight - panels.length * HEAD - (panels.length - 1) * GAP;
  const sum = weights.reduce((a, b) => a + b, 0);

  panels.forEach((p, i) => {
    const head = d3.select(el).append("div")
      .style("height", `${HEAD}px`).style("display", "flex").style("align-items", "baseline").style("gap", "12px")
      .style("margin-top", i ? `${GAP}px` : "0").style("padding-left", `${p.marginLeft || 0}px`);
    head.append("span").style("font-weight", 600).style("font-size", "17px").style("color", "var(--ink)").text(p.title);
    if (p.sub) head.append("span").style("font-family", '"Plex Mono", ui-monospace, monospace')
      .style("font-size", "12px").style("color", "var(--muted)").text(p.sub);

    const box = d3.select(el).append("div").style("position", "relative")
      .style("height", `${Math.floor(total * weights[i] / sum)}px`).node();
    const f = MI.frame(box, p);
    MI.drawSeries(f, p);
    MI.notes(f, p.notes);
    MI.endLabels(f, p.series);
    if (!opts.static) MI.hover(box, f, p.series, p);
  });
};
