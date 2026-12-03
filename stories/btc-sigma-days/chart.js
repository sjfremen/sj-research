/* Every day as a dot on a σ scale, a soft ±band, days beyond the band coloured (down plum, up teal),
 * off-scale days clamped to the axis with a marker, and the latest day as an ochre dot with its values.
 * chart.points: [{date, z, ret, sd, kind: "down"|"up"|"in"}], chart.band, chart.labels, chart.tag */
window.STORY_DRAW = (el, chart, opts) => {
  const f = MI.frame(el, chart);
  const { g, x, y, w, h } = f;
  const [lo, hi] = chart.y.domain;
  const clamp = (v) => Math.max(lo, Math.min(hi, v));
  const P = chart.points.map((p) => ({ ...p, t: MI.parse(p.date) }));
  const fill = { down: MI.color("plum"), up: MI.color("teal"), in: MI.color("context") };

  // ±band (drawn under everything, but above the grid)
  g.insert("rect", ":first-child").attr("x", 0).attr("width", w)
    .attr("y", y(chart.band)).attr("height", y(-chart.band) - y(chart.band)).attr("fill", MI.wash("plum")).attr("opacity", 0.35);
  [chart.band, -chart.band].forEach((b) => {
    g.append("text").attr("class", "band-label").attr("x", w + 6).attr("y", y(b)).attr("dy", "0.34em")
      .text((b > 0 ? "+" : "−") + Math.abs(b) + "σ");
  });

  // Side panel: median forward return after a shock day vs after any day
  let panelBottom = -Infinity;
  if (chart.after) {
    const A = chart.after, X0 = w + 64, PW = chart.marginRight - 76, c1 = X0 + PW - 104, c2 = X0 + PW - 18;
    const fp = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(1) + "%";
    const top = 0, rowH = 62, head = 74, PH = head + A.rows.length * rowH + 30;
    panelBottom = top + PH;
    const pg = g.append("g");
    pg.append("rect").attr("x", X0).attr("y", top).attr("width", PW).attr("height", PH).attr("rx", 10)
      .attr("fill", "#fff").attr("stroke", "var(--grid)");
    pg.append("text").attr("class", "note note-strong").attr("x", X0 + 16).attr("y", top + 26).style("font-size", "14.5px").text(A.title);
    pg.append("text").attr("class", "small-label").attr("x", X0 + 16).attr("y", top + 45).text("Median return over the next");
    [["After", c1, "var(--accent)"], ["Any day", c2, "var(--muted)"]].forEach(([t, cx, col]) =>
      pg.append("text").attr("class", "small-label").attr("x", cx).attr("y", top + head - 8).attr("text-anchor", "end").style("fill", col).text(t));
    A.rows.forEach((r, i) => {
      const yy = top + head + i * rowH;
      pg.append("line").attr("class", "gridline").attr("x1", X0 + 16).attr("x2", X0 + PW - 14).attr("y1", yy).attr("y2", yy);
      pg.append("text").attr("class", "note").attr("x", X0 + 16).attr("y", yy + 28).text(`${r.days} days`);
      [[r.shock_median, r.shock_up, c1, true], [r.all_median, r.all_up, c2, false]].forEach(([m, u, cx, hero]) => {
        pg.append("text").attr("class", "tag-text").attr("x", cx).attr("y", yy + 28).attr("text-anchor", "end")
          .style("font-weight", hero ? 600 : 500).style("fill", hero ? "var(--ink)" : "var(--soft)").text(fp(m));
        pg.append("text").attr("class", "small-label").attr("x", cx).attr("y", yy + 46).attr("text-anchor", "end").text(`${u}% up`);
      });
    });
    pg.append("text").attr("class", "small-label").attr("x", X0 + 16).attr("y", top + PH - 12)
      .text(`n = ${A.n} shock days`);
  }

  // Dots: ordinary days first and faint, outliers on top
  const order = { in: 0, up: 1, down: 2 };
  [...P].sort((a, b) => order[a.kind] - order[b.kind]).forEach((p) => {
    const out = p.kind !== "in";
    g.append("circle").attr("cx", x(p.t)).attr("cy", y(clamp(p.z))).attr("r", out ? 3.4 : 1.7)
      .attr("fill", fill[p.kind]).attr("fill-opacity", out ? 0.95 : 0.55)
      .attr("stroke", out ? "var(--bg)" : "none").attr("stroke-width", 1);
  });

  // Labels (off-scale ones get a small arrow at the axis edge)
  (chart.labels || []).forEach((l) => {
    const p = P.find((q) => q.date === l.date);
    const cx = x(p.t), cy = y(clamp(p.z));
    if (l.offscale) {
      g.append("path").attr("d", `M${cx - 5},${cy - 9}L${cx + 5},${cy - 9}L${cx},${cy - 2}Z`).attr("fill", fill.down);
    }
    const t = g.append("text").attr("class", "note");
    const y0 = cy - (l.text.length - 1) * 17 - 4;
    l.text.forEach((s, i) => t.append("tspan").attr("x", cx + 10).attr("y", y0 + i * 17)
      .attr("class", i === 0 ? "note-strong" : null).text(s));
  });

  // Ring the day the tag's note refers to ("biggest since …")
  if (chart.ring) {
    const p = P.find((q) => q.date === chart.ring);
    g.append("circle").attr("cx", x(p.t)).attr("cy", y(clamp(p.z))).attr("r", 7.5)
      .attr("fill", "none").attr("stroke", fill.down).attr("stroke-width", 1.25);
  }

  // Latest day: its own colour (ochre) and a bare value label just below it, no box or leader.
  if (chart.tag) {
    const p = P.find((q) => q.date === chart.tag.date);
    const px = x(p.t), py = y(clamp(p.z));
    g.append("circle").attr("cx", px).attr("cy", py).attr("r", 5.5).attr("fill", MI.color("ochre"))
      .attr("stroke", "var(--bg)").attr("stroke-width", 2);
    const lbl = g.append("text").attr("class", "note").attr("text-anchor", "end")
      .style("paint-order", "stroke").style("stroke", "var(--bg)").style("stroke-width", 4).style("stroke-linejoin", "round");
    // Right of the dot (in the margin, below the side panel) when there's room; otherwise just below it.
    const right = py > panelBottom + 12;
    lbl.attr("text-anchor", right ? "start" : "end").append("tspan").attr("class", "note-strong")
      .attr("x", right ? px + 12 : px + 6).attr("y", right ? py : py + 26).attr("dy", right ? "0.34em" : null).text(chart.tag.text);
  }

  if (opts.static) return;
  const tip = d3.select(el).append("div").attr("class", "tooltip");
  const del = d3.Delaunay.from(P, (p) => x(p.t), (p) => y(clamp(p.z)));
  const fmtR = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(1) + "%";
  g.append("rect").attr("class", "hover-rect").attr("width", w).attr("height", h).attr("fill", "transparent")
    .on("mousemove", (ev) => {
      const [mx, my] = d3.pointer(ev);
      const p = P[del.find(mx, my)];
      if (Math.hypot(x(p.t) - mx, y(clamp(p.z)) - my) > 18) { tip.style("display", "none"); return; }
      tip.style("display", "block").style("left", `${f.m.left + x(p.t) + 12}px`).style("top", `${f.m.top + y(clamp(p.z)) - 12}px`)
        .html(`<div class="t-date">${d3.timeFormat("%-d %b %Y")(p.t)}</div><b>${MI.fmt("signed")(p.z.toFixed(1))}σ</b> · ${fmtR(p.ret)}` +
          `<div style="color:var(--muted)">1σ = ${p.sd.toFixed(1)}% a day</div>`);
    })
    .on("mouseleave", () => tip.style("display", "none"));
};
