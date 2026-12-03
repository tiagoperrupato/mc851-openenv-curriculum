/* ==========================================================================
   Final class video: part 1 script (slides 2 and 6)
   --------------------------------------------------------------------------
   Loaded after deck.js and before Reveal.initialize.

   - p1Loop (slide 2): the rlLoop sketch of deck.js without its note "um
     episódio = várias voltas deste ciclo". In the task of this video an
     episode is one question and one answer, so the note would contradict
     slide 3. deck.js stays an unchanged copy; the sketch is registered here.
   - The curve of slide 6: the chance that a group of 8 answers teaches
     something, 1 - p^8 - (1 - p)^8, for p the chance of one right answer.
     Plain SVG, drawn once at load.
   ========================================================================== */

(function () {
  "use strict";

  const loop = JSON.parse(JSON.stringify(Deck.diagrams.rlLoop));
  delete loop.notes;
  loop.viewBox = [0, 110, 1100, 610];
  Object.assign(Deck.diagrams, { p1Loop: loop });

  const NS = "http://www.w3.org/2000/svg";
  const G = 8;
  const teach = (p) => 1 - Math.pow(p, G) - Math.pow(1 - p, G);

  function el(name, attrs, parent, text) {
    const node = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    if (text !== undefined) node.textContent = text;
    parent.appendChild(node);
    return node;
  }

  function drawCurve(box) {
    const W = 860;
    const H = 520;
    const m = { top: 40, right: 30, bottom: 96, left: 96 };
    const iw = W - m.left - m.right;
    const ih = H - m.top - m.bottom;
    const x = (p) => m.left + p * iw;
    const y = (v) => m.top + (1 - v) * ih;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Curva 1 − p⁸ − (1 − p)⁸" }, box);
    const mono = "IBM Plex Mono, monospace";

    // The two ends, where a group teaches with a chance below one half:
    // p below the root of teach(p) = 0.5 (about 0.083) and its mirror.
    let lo = 0;
    let hi = 0.5;
    for (let i = 0; i < 40; i++) {
      const mid = (lo + hi) / 2;
      if (teach(mid) < 0.5) lo = mid;
      else hi = mid;
    }
    const waste = lo;
    for (const [a, b] of [[0, waste], [1 - waste, 1]]) {
      el("rect", { x: x(a), y: m.top, width: x(b) - x(a), height: ih, fill: "rgba(255,74,17,0.14)" }, svg);
    }
    el("text", { x: x(waste / 2), y: m.top - 12, "text-anchor": "middle", fill: "#ff7a45", "font-size": 20, "font-family": mono }, svg, "desperdício");
    el("text", { x: x(1 - waste / 2), y: m.top - 12, "text-anchor": "middle", fill: "#ff7a45", "font-size": 20, "font-family": mono }, svg, "desperdício");

    // Axes and ticks.
    el("line", { x1: m.left, y1: y(0), x2: x(1), y2: y(0), stroke: "#363c4a", "stroke-width": 2 }, svg);
    el("line", { x1: m.left, y1: y(0), x2: m.left, y2: y(1), stroke: "#363c4a", "stroke-width": 2 }, svg);
    for (const [v, label] of [[0, "0%"], [0.5, "50%"], [1, "100%"]]) {
      el("line", { x1: m.left, y1: y(v), x2: x(1), y2: y(v), stroke: "#262b37", "stroke-width": 1, "stroke-dasharray": "4 6" }, svg);
      el("text", { x: m.left - 14, y: y(v) + 7, "text-anchor": "end", fill: "#a3abb9", "font-size": 20, "font-family": mono }, svg, label);
    }
    for (const [p, label] of [[0, "0"], [0.5, "½"], [1, "1"]]) {
      el("text", { x: x(p), y: y(0) + 32, "text-anchor": "middle", fill: "#a3abb9", "font-size": 22, "font-family": mono }, svg, label);
    }
    el("text", { x: x(0), y: y(0) + 62, "text-anchor": "start", fill: "#6b7383", "font-size": 18, "font-family": mono }, svg, "nunca acerta");
    el("text", { x: x(1), y: y(0) + 62, "text-anchor": "end", fill: "#6b7383", "font-size": 18, "font-family": mono }, svg, "sempre acerta");
    el("text", { x: x(0.5), y: y(0) + 88, "text-anchor": "middle", fill: "#f3f4f6", "font-size": 22, "font-family": mono }, svg, "chance de acertar uma resposta (p)");
    const yl = el("text", { x: 26, y: m.top + ih / 2, "text-anchor": "middle", fill: "#f3f4f6", "font-size": 22, "font-family": mono }, svg, "chance de o grupo ensinar");
    yl.setAttribute("transform", `rotate(-90 26 ${m.top + ih / 2})`);

    // The curve.
    const points = [];
    for (let i = 0; i <= 200; i++) {
      const p = i / 200;
      points.push(`${x(p).toFixed(1)},${y(teach(p)).toFixed(1)}`);
    }
    el("polyline", { points: points.join(" "), fill: "none", stroke: "#ff4a11", "stroke-width": 5, "stroke-linejoin": "round" }, svg);
    el("text", { x: x(0.5), y: y(teach(0.5)) + 44, "text-anchor": "middle", fill: "#5fd08a", "font-size": 24, "font-family": mono }, svg, "onde ensinar");
  }

  document.querySelectorAll("[data-p1-curve]").forEach(drawCurve);
})();
