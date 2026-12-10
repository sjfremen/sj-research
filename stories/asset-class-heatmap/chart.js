/* Heatmap of calendar-year returns: assets as fixed rows, years as columns, plus an annualised
 * column after a gap. Diverging fill: teal gains, rose losses, paper at zero, saturating at ±cap.
 * Optional bottom pane (chart.macro) on the same columns: US inflation and GDP growth, shaded
 * ochre by size (rose if negative) on its own scale, so it reads as context, not as returns.
 * chart.rows (top to bottom): [{k, name, size?, cells: [{v, text}], ann: {v, text}}], chart.years, chart.cap,
 * chart.highlight_year (outlined column), chart.ann_label: [line1, line2],
 * chart.macro: {title, sub, rows: [{name, cells, ann}], cap} */
window.STORY_DRAW = (el, chart, opts) => {
  const W = el.clientWidth, H = el.clientHeight;
  const svg = d3.select(el).append("svg").attr("width", W).attr("height", H);
  const rows = chart.rows, years = chart.years, nC = years.length + 1, M = chart.macro;
  const labW = 262, head = 30, gap = 3, sumGap = 18, paneGap = M ? 46 : 0, mScale = 0.8;
  const nUnits = rows.length + (M ? M.rows.length * mScale : 0);
  const nGaps = rows.length - 1 + (M ? M.rows.length : 0);
  const cw = (W - labW - gap * (nC - 1) - sumGap) / nC;
  const ch = (H - head - paneGap - gap * nGaps - 4) / nUnits, mh = ch * mScale;
  const bg = d3.color(getComputedStyle(document.documentElement).getPropertyValue("--bg").trim());
  const mix = (c, a) => {
    const k = d3.color(MI.color(c));
    return d3.rgb(bg.r + (k.r - bg.r) * a, bg.g + (k.g - bg.g) * a, bg.b + (k.b - bg.b) * a).formatHex();
  };
  const fill = (v, cap, pos) => mix(v >= 0 ? pos : "rose", Math.min(1, Math.abs(v) / cap) * 0.62 + 0.04);
  const colX = (i) => labW + i * (cw + gap) + (i === years.length ? sumGap : 0);
  const g = svg.append("g");
  const fs = Math.max(11, Math.min(13, ch * 0.42));

  // Column headers
  years.forEach((y, i) => g.append("text").attr("class", "small-label").attr("x", colX(i) + cw / 2).attr("y", 18)
    .attr("text-anchor", "middle").style("fill", y === chart.highlight_year ? "var(--ink)" : null)
    .style("font-weight", y === chart.highlight_year ? 600 : null)
    .text(y + (i === years.length - 1 && chart.partial ? "*" : "")));
  chart.ann_label.forEach((s, i) => g.append("text").attr("class", "small-label").attr("x", colX(years.length) + cw / 2)
    .attr("y", 11 + i * 13).attr("text-anchor", "middle").style("fill", i ? null : "var(--ink)").style("font-weight", i ? null : 600).text(s));

  const drawRow = (r, y0, hh, cap, pos, labelCls) => {
    g.append("text").attr("class", labelCls).attr("x", 0).attr("y", y0 + hh / 2).attr("dy", "0.34em")
      .style("fill", "var(--ink)").text(r.name);
    if (r.size) g.append("text").attr("class", "small-label").attr("x", labW - 12).attr("y", y0 + hh / 2).attr("dy", "0.34em")
      .attr("text-anchor", "end").text(r.size);
    [...r.cells, r.ann].forEach((c, ci) => {
      const x0 = colX(ci), big = Math.abs(c.v) >= cap;
      const cell = g.append("g").attr("class", "h-cell")
        .datum({ ...c, name: r.name, year: ci < years.length ? String(years[ci]) : chart.ann_label.join(" ") });
      cell.append("rect").attr("x", x0).attr("y", y0).attr("width", cw).attr("height", hh).attr("rx", 3).attr("fill", fill(c.v, cap, pos));
      cell.append("text").attr("class", "tag-text").attr("x", x0 + cw / 2).attr("y", y0 + hh / 2).attr("dy", "0.34em")
        .attr("text-anchor", "middle").style("font-size", `${hh === ch ? fs : fs - 1}px`).style("font-weight", big ? 700 : 500).text(c.text);
    });
  };

  rows.forEach((r, ri) => drawRow(r, head + ri * (ch + gap), ch, chart.cap, "teal", "note"));
  const assetsBottom = head + rows.length * (ch + gap) - gap;

  // Economy pane
  let bottom = assetsBottom;
  if (M) {
    const top = assetsBottom + paneGap;
    g.append("line").attr("class", "gridline").attr("x1", 0).attr("x2", W).attr("y1", top - paneGap / 2 - 4).attr("y2", top - paneGap / 2 - 4);
    g.append("text").attr("class", "note note-strong").attr("x", 0).attr("y", top - 10).text(M.title);
    g.append("text").attr("class", "small-label").attr("x", labW - 12).attr("y", top - 10).attr("text-anchor", "end").text(M.sub);
    M.rows.forEach((r, ri) => drawRow(r, top + ri * (mh + gap), mh, M.cap, "ochre", "small-label"));
    bottom = top + M.rows.length * (mh + gap) - gap;
  }

  // Outline the current year through both panes
  const hi = years.indexOf(chart.highlight_year);
  if (hi >= 0) g.append("rect").attr("x", colX(hi) - 2.5).attr("y", head - 2.5).attr("width", cw + 5)
    .attr("height", bottom - head + 5).attr("rx", 5).attr("fill", "none")
    .attr("stroke", MI.color("ink")).attr("stroke-width", 1.5);

  if (opts.static) return;
  const tip = d3.select(el).append("div").attr("class", "tooltip");
  g.selectAll(".h-cell").on("mousemove", (ev, d) => {
    const [mx, my] = d3.pointer(ev, el);
    tip.style("display", "block").style("left", `${Math.min(mx + 14, W - 200)}px`).style("top", `${my - 10}px`)
      .html(`<div class="t-date">${d.year}</div><b>${d.name}</b><br>${d.text}`);
  }).on("mouseleave", () => tip.style("display", "none"));
};
