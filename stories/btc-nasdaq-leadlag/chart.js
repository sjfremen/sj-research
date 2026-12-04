/* Rolling lead/lag correlations with a grey "no relationship" noise band, plus a side panel of
 * per-year bars of the same-day correlation.
 * chart.series (3 lines with end values), chart.noise (± band), chart.panel {title, sub, rows: [{year, corr}], all, domain} */
window.STORY_DRAW = (el, chart, opts) => {
  const f = MI.frame(el, chart);
  const { g, x, y, w, h } = f;

  // Noise band: where a true zero correlation lands 95% of the time
  g.insert("rect", ":first-child").attr("x", 0).attr("width", w).attr("y", y(chart.noise))
    .attr("height", y(-chart.noise) - y(chart.noise)).attr("rx", 3).attr("fill", "var(--grid)").attr("opacity", 0.9);
  g.append("text").attr("class", "band-label").attr("x", w - 8).attr("text-anchor", "end").attr("y", y(-chart.noise) + 18)
    .text("Grey band: noise, no real link");

  MI.drawSeries(f, chart);
  MI.notes(f, chart.notes);
  MI.endLabels(f, chart.series);

  // Side panel
  const P = chart.panel;
  if (P) {
    const X0 = w + 78, PW = chart.marginRight - 90;
    const head = 84, foot = 34, rowH = Math.min(25, (h - head - foot) / P.rows.length);
    const PH = head + P.rows.length * rowH + foot;
    const pg = g.append("g");
    pg.append("rect").attr("x", X0).attr("y", 0).attr("width", PW).attr("height", PH).attr("rx", 10)
      .attr("fill", "#fff").attr("stroke", "var(--grid)");
    pg.append("text").attr("class", "note note-strong").attr("x", X0 + 16).attr("y", 26).style("font-size", "14.5px").text(P.title);
    (P.sub || []).forEach((s, i) =>
      pg.append("text").attr("class", "small-label").attr("x", X0 + 16).attr("y", 46 + i * 15).text(s));

    const bx0 = X0 + 64, bx1 = X0 + PW - 52;
    const bx = d3.scaleLinear().domain(P.domain || [-0.2, 0.6]).range([bx0, bx1]);
    const top = head;
    pg.append("line").attr("class", "zeroline").attr("x1", bx(0)).attr("x2", bx(0)).attr("y1", top - 6).attr("y2", top + P.rows.length * rowH);
    P.rows.forEach((r, i) => {
      const yy = top + i * rowH, mid = yy + rowH / 2, last = i === P.rows.length - 1;
      pg.append("text").attr("class", "small-label").attr("x", X0 + 16).attr("y", mid).attr("dy", "0.34em")
        .text(r.year + (last && P.partial ? "*" : ""));
      const a = bx(Math.min(0, r.corr)), b = bx(Math.max(0, r.corr));
      pg.append("rect").attr("x", a).attr("y", mid - 7).attr("width", Math.max(1.5, b - a)).attr("height", 14).attr("rx", 3)
        .attr("fill", MI.color("plum")).attr("fill-opacity", last ? 1 : 0.6);
      pg.append("text").attr("class", "small-label").attr("x", r.corr >= 0 ? b + 6 : bx(0) + 6).attr("y", mid).attr("dy", "0.34em")
        .style("fill", last ? "var(--ink)" : null).text((r.corr < 0 ? "−" : "") + Math.abs(r.corr).toFixed(2));
    });
    pg.append("text").attr("class", "small-label").attr("x", X0 + 16).attr("y", PH - 13)
      .text(`All years: ${P.all.toFixed(2)}`);
  }

  if (!opts.static) MI.hover(el, f, chart.series, chart);
};
