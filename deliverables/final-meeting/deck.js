/* ==========================================================================
   OpenEnv overview deck: helpers
   --------------------------------------------------------------------------
   Deck.cube(el)               isometric wireframe cube with ember glow (cover)
   Deck.sketch(el, spec)       hand-drawn diagram (rough.js, fixed seed)
   Deck.columnChart(el, data, options)   SVG column chart in the deck palette
   Deck.render(root)           renders every [data-cube] and [data-sketch]
   Deck.diagrams               named sketch specs used by the slides

   rough.js (the library Excalidraw uses) must be loaded before this file:
   https://cdn.jsdelivr.net/npm/roughjs@4.6.6/bundled/rough.js

   Diagram labels are slide text, so they are in Portuguese; everything else
   here is English.
   ========================================================================== */

(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  const PALETTE = {
    blue: { fill: "#a8d0f8", ink: "#3f7fd6" },
    violet: { fill: "#c8c0f8", ink: "#6c56d0" },
    orange: { fill: "#f8d8a8", ink: "#d9861a" },
    mint: { fill: "#c8f8e8", ink: "#3aa55a" },
    yellow: { fill: "#fff1b8", ink: "#c89b00" },
    red: { fill: "#ffd0c2", ink: "#e0400f" },
    paper: { fill: "#fbfaf6", ink: "#1e1e1e" },
    none: { fill: "none", ink: "#1e1e1e" },
  };

  const INK = "#1e1e1e";
  const FONT_HAND = "Kalam, 'Comic Neue', cursive";
  const FONT_MONO = "'IBM Plex Mono', ui-monospace, monospace";

  function svgEl(tag, attrs, parent) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [key, value] of Object.entries(attrs || {})) {
      if (value !== undefined && value !== null) node.setAttribute(key, value);
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  function ensureSvg(el, viewBox) {
    if (el instanceof SVGSVGElement) {
      el.setAttribute("viewBox", viewBox.join(" "));
      return el;
    }
    el.innerHTML = "";
    return svgEl("svg", { viewBox: viewBox.join(" "), role: "img" }, el);
  }

  /* Multi-line text: lines split on "\n", vertically centered on (x, y). */
  function text(parent, x, y, content, opts) {
    const o = Object.assign(
      { size: 30, color: INK, font: FONT_HAND, anchor: "middle", weight: 400, halo: null, lineHeight: 1.18 },
      opts || {}
    );
    const lines = String(content).split("\n");
    const node = svgEl(
      "text",
      {
        x,
        y,
        "text-anchor": o.anchor,
        "font-family": o.font,
        "font-size": o.size,
        "font-weight": o.weight,
        fill: o.color,
      },
      parent
    );
    if (o.halo) {
      node.setAttribute("stroke", o.halo);
      node.setAttribute("stroke-width", 10);
      node.setAttribute("stroke-linejoin", "round");
      node.setAttribute("paint-order", "stroke");
    }
    const first = -((lines.length - 1) / 2) * o.lineHeight;
    lines.forEach((line, i) => {
      const span = svgEl("tspan", { x, dy: `${i === 0 ? first + 0.35 : o.lineHeight}em` }, node);
      span.textContent = line;
    });
    return node;
  }

  function roundedRectPath(x, y, w, h, r) {
    const rr = Math.min(r, w / 2, h / 2);
    return [
      `M ${x + rr} ${y}`,
      `L ${x + w - rr} ${y}`,
      `Q ${x + w} ${y} ${x + w} ${y + rr}`,
      `L ${x + w} ${y + h - rr}`,
      `Q ${x + w} ${y + h} ${x + w - rr} ${y + h}`,
      `L ${x + rr} ${y + h}`,
      `Q ${x} ${y + h} ${x} ${y + h - rr}`,
      `L ${x} ${y + rr}`,
      `Q ${x} ${y} ${x + rr} ${y}`,
      "Z",
    ].join(" ");
  }

  /* Point where the ray from the node center towards (tx, ty) leaves the node. */
  function borderPoint(node, tx, ty, gap) {
    const cx = node.x + node.w / 2;
    const cy = node.y + node.h / 2;
    const dx = tx - cx;
    const dy = ty - cy;
    if (dx === 0 && dy === 0) return { x: cx, y: cy };
    const halfW = node.w / 2 + gap;
    const halfH = node.h / 2 + gap;
    const scale = 1 / Math.max(Math.abs(dx) / halfW, Math.abs(dy) / halfH);
    return { x: cx + dx * scale, y: cy + dy * scale };
  }

  function center(node) {
    return { x: node.x + node.w / 2, y: node.y + node.h / 2 };
  }

  /* ------------------------------------------------------------------------
     sketch(el, spec)
     spec = {
       viewBox: [0, 0, w, h], seed: 7, roughness: 1.1,
       groups: [{ x, y, w, h, label, color, dashed }],
       nodes:  [{ id, x, y, w, h, label, code, color, shape: "rect"|"ellipse", size }],
       edges:  [{ from, to, label, color, bend, dashed, both, labelOffset, labelAt }],
       notes:  [{ x, y, text, size, color, anchor, font: "hand"|"mono" }]
     }
     ------------------------------------------------------------------------ */
  function sketch(el, spec) {
    if (!window.rough) throw new Error("rough.js must be loaded before deck.js is used");
    const svg = ensureSvg(el, spec.viewBox);
    svg.classList.add("sketch");
    const rc = window.rough.svg(svg);
    let seed = spec.seed || 7;
    const base = { roughness: spec.roughness ?? 1.1, bowing: 1, strokeWidth: 2.6, preserveVertices: true };
    const next = () => (seed = (seed * 16807) % 2147483647) || 1;

    const byId = {};

    (spec.groups || []).forEach((g) => {
      const colors = PALETTE[g.color || "none"];
      const node = rc.path(roundedRectPath(g.x, g.y, g.w, g.h, 26), {
        ...base,
        seed: next(),
        stroke: colors.ink,
        strokeWidth: 2.2,
        strokeLineDash: g.dashed === false ? undefined : [14, 10],
        fill: g.fill ? colors.fill : undefined,
        fillStyle: "solid",
      });
      if (g.fill) node.setAttribute("opacity", "0.9");
      svg.appendChild(node);
      if (g.label) {
        text(svg, g.x + 28, g.y + 34, g.label, { anchor: "start", size: g.size || 28, color: colors.ink, weight: 700 });
      }
    });

    (spec.nodes || []).forEach((n) => {
      byId[n.id] = n;
      const colors = PALETTE[n.color || "paper"];
      const opts = { ...base, seed: next(), stroke: colors.ink, fill: colors.fill, fillStyle: "solid" };
      const shape =
        n.shape === "ellipse"
          ? rc.ellipse(n.x + n.w / 2, n.y + n.h / 2, n.w, n.h, opts)
          : rc.path(roundedRectPath(n.x, n.y, n.w, n.h, 18), opts);
      svg.appendChild(shape);
      const c = center(n);
      if (n.code) {
        text(svg, c.x, c.y - (n.size || 32) * 0.45, n.label, { size: n.size || 32, color: colors.ink === INK ? INK : "#1e1e1e", weight: 700 });
        text(svg, c.x, c.y + (n.size || 32) * 0.72, n.code, { size: n.codeSize || 20, font: FONT_MONO, color: "#3a3a3a" });
      } else {
        text(svg, c.x, c.y, n.label, { size: n.size || 32, color: INK, weight: 700 });
      }
    });

    (spec.edges || []).forEach((e) => {
      const a = byId[e.from];
      const b = byId[e.to];
      if (!a || !b) throw new Error(`sketch edge ${e.from} -> ${e.to}: unknown node`);
      const ink = (PALETTE[e.color] || PALETTE.paper).ink;
      const ca = center(a);
      const cb = center(b);
      const bend = e.bend || 0;

      // Control point: midpoint pushed along the normal by `bend` * distance.
      const mx = (ca.x + cb.x) / 2;
      const my = (ca.y + cb.y) / 2;
      const len = Math.hypot(cb.x - ca.x, cb.y - ca.y) || 1;
      const nx = -(cb.y - ca.y) / len;
      const ny = (cb.x - ca.x) / len;
      const ctrl = { x: mx + nx * bend * len, y: my + ny * bend * len };

      const start = borderPoint(a, ctrl.x, ctrl.y, 12);
      const end = borderPoint(b, ctrl.x, ctrl.y, 14);
      const pathOpts = {
        ...base,
        seed: next(),
        stroke: ink,
        strokeWidth: 2.6,
        strokeLineDash: e.dashed ? [12, 10] : undefined,
      };
      svg.appendChild(rc.path(`M ${start.x} ${start.y} Q ${ctrl.x} ${ctrl.y} ${end.x} ${end.y}`, pathOpts));

      const head = (tip, from) => {
        const angle = Math.atan2(tip.y - from.y, tip.x - from.x);
        [0.45, -0.45].forEach((spread) => {
          const hx = tip.x - 22 * Math.cos(angle + spread);
          const hy = tip.y - 22 * Math.sin(angle + spread);
          svg.appendChild(rc.line(tip.x, tip.y, hx, hy, { ...base, seed: next(), stroke: ink, strokeWidth: 2.6 }));
        });
      };
      head(end, ctrl);
      if (e.both) head(start, ctrl);

      if (e.label) {
        const t = e.labelAt ?? 0.5;
        const px = (1 - t) * (1 - t) * start.x + 2 * (1 - t) * t * ctrl.x + t * t * end.x;
        const py = (1 - t) * (1 - t) * start.y + 2 * (1 - t) * t * ctrl.y + t * t * end.y;
        const off = e.labelOffset ?? (bend >= 0 ? 30 : -30);
        text(svg, px + nx * off, py + ny * off, e.label, {
          size: e.size || 26,
          color: ink,
          weight: 700,
          halo: "#fbfaf6",
          font: e.mono ? FONT_MONO : FONT_HAND,
        });
      }
    });

    (spec.notes || []).forEach((note) => {
      text(svg, note.x, note.y, note.text, {
        size: note.size || 24,
        color: note.color || "#555",
        anchor: note.anchor || "middle",
        font: note.font === "mono" ? FONT_MONO : FONT_HAND,
        weight: note.weight || 400,
      });
    });

    return svg;
  }

  /* ------------------------------------------------------------------------
     cube(el, { size }): our own isometric wireframe cube (not the OpenEnv logo)
     ------------------------------------------------------------------------ */
  function cube(el, options) {
    const size = (options && options.size) || 220;
    const svg = ensureSvg(el, [-300, -300, 600, 600]);
    svg.setAttribute("aria-hidden", "true");

    const defs = svgEl("defs", {}, svg);
    // userSpaceOnUse: an objectBoundingBox filter would hide perfectly vertical
    // lines (their bounding box has zero width).
    const glowId = `cube-glow-${Math.random().toString(36).slice(2, 8)}`;
    const coreId = `cube-core-${Math.random().toString(36).slice(2, 8)}`;
    const glow = svgEl("filter", { id: glowId, filterUnits: "userSpaceOnUse", x: -300, y: -300, width: 600, height: 600 }, defs);
    svgEl("feGaussianBlur", { stdDeviation: "7", result: "blur" }, glow);
    const merge = svgEl("feMerge", {}, glow);
    svgEl("feMergeNode", { in: "blur" }, merge);
    svgEl("feMergeNode", { in: "SourceGraphic" }, merge);
    const core = svgEl("radialGradient", { id: coreId }, defs);
    svgEl("stop", { offset: "0%", "stop-color": "#ffb08a", "stop-opacity": "1" }, core);
    svgEl("stop", { offset: "35%", "stop-color": "#ff4a11", "stop-opacity": "0.9" }, core);
    svgEl("stop", { offset: "100%", "stop-color": "#ff4a11", "stop-opacity": "0" }, core);

    // Isometric hexagon silhouette; the near corner and the hidden far corner
    // both project onto the center (0, 0).
    const s = size;
    const h = s * 0.5774; // tan(30deg)
    const P = {
      top: [0, -2 * h],
      ur: [s, -h],
      lr: [s, h],
      bottom: [0, 2 * h],
      ll: [-s, h],
      ul: [-s, -h],
      c: [0, 0],
    };
    const line = (p, q, attrs, parent) =>
      svgEl("line", { x1: p[0], y1: p[1], x2: q[0], y2: q[1], "stroke-linecap": "round", ...attrs }, parent || svg);

    svgEl("circle", { cx: 0, cy: 0, r: s * 0.62, fill: `url(#${coreId})`, opacity: 0.55 }, svg);

    // hidden edges from the far corner (dashed, dim)
    const hidden = { stroke: "#ff7a45", "stroke-width": 2.5, "stroke-opacity": 0.4, "stroke-dasharray": "10 12" };
    [P.top, P.ll, P.lr].forEach((q) => line(P.c, q, hidden));

    // visible edges (glowing)
    const front = { stroke: "#ff4a11", "stroke-width": 5 };
    const g = svgEl("g", { filter: `url(#${glowId})` }, svg);
    [
      [P.top, P.ur], [P.ur, P.lr], [P.lr, P.bottom], [P.bottom, P.ll], [P.ll, P.ul], [P.ul, P.top],
      [P.c, P.ul], [P.c, P.ur], [P.c, P.bottom],
    ].forEach(([p, q]) => line(p, q, front, g));

    // vertices
    Object.values(P).forEach(([x, y]) => {
      svgEl("circle", { cx: x, cy: y, r: 7, fill: "#ffd3bf", filter: `url(#${glowId})` }, svg);
    });

    // floating agent dot inside the box
    svgEl("circle", { cx: -s * 0.42, cy: h * 0.55, r: 15, fill: "#fff1ea", filter: `url(#${glowId})` }, svg);
    return svg;
  }

  /* ------------------------------------------------------------------------
     columnChart(el, data, options)
     data    = [{ label: "2026-04-08", value: 1073 }, ...]
     options = {
       width: 1400, height: 520,
       highlight: [indexes] | (d, i) => boolean,
       band: { from: index, to: index, label: "Round 1" },
       annotate: [{ index, text }],
       tickEvery: 7, tickFormat: (d, i) => string, valueFormat: (v) => string,
       yTicks: 4
     }
     ------------------------------------------------------------------------ */
  function columnChart(el, data, options) {
    const o = Object.assign(
      {
        width: 1400,
        height: 520,
        highlight: [],
        band: null,
        annotate: [],
        tickEvery: 1,
        tickFormat: (d) => d.label,
        valueFormat: (v) => v.toLocaleString("pt-BR"),
        yTicks: 4,
      },
      options || {}
    );
    const m = { top: 70, right: 20, bottom: 60, left: 90 };
    const svg = ensureSvg(el, [0, 0, o.width, o.height]);
    el.classList && el.classList.add("chart");
    const innerW = o.width - m.left - m.right;
    const innerH = o.height - m.top - m.bottom;
    const max = Math.max(...data.map((d) => d.value)) || 1;
    const niceMax = Math.ceil(max / Math.pow(10, Math.floor(Math.log10(max)))) * Math.pow(10, Math.floor(Math.log10(max)));
    const step = innerW / data.length;
    const barW = Math.max(2, step * 0.72);
    const y = (v) => m.top + innerH - (v / niceMax) * innerH;
    const isHi = typeof o.highlight === "function" ? o.highlight : (d, i) => o.highlight.includes(i);

    if (o.band) {
      const x0 = m.left + o.band.from * step;
      const x1 = m.left + (o.band.to + 1) * step;
      svgEl("rect", { x: x0, y: m.top - 10, width: x1 - x0, height: innerH + 10, fill: "rgba(255,74,17,0.08)", stroke: "rgba(255,74,17,0.35)", "stroke-dasharray": "6 6" }, svg);
      if (o.band.label) {
        text(svg, (x0 + x1) / 2, m.top - 30, o.band.label, { font: FONT_MONO, size: 20, color: "#ff7a45" });
      }
    }

    for (let t = 0; t <= o.yTicks; t++) {
      const v = (niceMax / o.yTicks) * t;
      svgEl("line", { x1: m.left, x2: o.width - m.right, y1: y(v), y2: y(v), stroke: "#262b37", "stroke-width": 1 }, svg);
      text(svg, m.left - 16, y(v), o.valueFormat(Math.round(v)), { font: FONT_MONO, size: 18, color: "#6b7383", anchor: "end" });
    }

    data.forEach((d, i) => {
      const hi = isHi(d, i);
      const x = m.left + i * step + (step - barW) / 2;
      svgEl("rect", { x, y: y(d.value), width: barW, height: m.top + innerH - y(d.value), rx: Math.min(4, barW / 3), fill: hi ? "#ff4a11" : "#4a5163" }, svg);
      if (i % o.tickEvery === 0) {
        text(svg, m.left + i * step + step / 2, o.height - m.bottom + 30, o.tickFormat(d, i), { font: FONT_MONO, size: 18, color: "#6b7383" });
      }
    });

    o.annotate.forEach((a) => {
      const d = data[a.index];
      if (!d) return;
      const cx = m.left + a.index * step + step / 2;
      const top = y(d.value);
      svgEl("line", { x1: cx, x2: cx, y1: top - 8, y2: top - 36, stroke: "#ff7a45", "stroke-width": 2 }, svg);
      text(svg, cx, top - 56, a.text, { font: FONT_MONO, size: 22, color: "#f3f4f6", anchor: a.anchor || "middle" });
    });

    return svg;
  }

  /* ------------------------------------------------------------------------
     Named diagrams used by the slides (labels in Portuguese)
     ------------------------------------------------------------------------ */
  const diagrams = {
    // Slide 3: the reinforcement learning loop, with the trainer outside it.
    rlLoop: {
      viewBox: [0, 0, 1100, 720],
      seed: 11,
      nodes: [
        { id: "agent", x: 50, y: 200, w: 300, h: 150, label: "Agente\n(LLM)", color: "blue", size: 42 },
        { id: "env", x: 750, y: 200, w: 300, h: 150, label: "Ambiente", color: "orange", size: 42 },
        { id: "trainer", x: 400, y: 560, w: 300, h: 120, label: "Treinador", color: "violet", size: 38 },
      ],
      edges: [
        { from: "agent", to: "env", label: "ação", color: "blue", bend: -0.24, size: 34 },
        { from: "env", to: "agent", label: "observação + recompensa", color: "orange", bend: -0.2, size: 30, labelOffset: -36 },
        { from: "env", to: "trainer", label: "episódios", color: "violet", bend: -0.22, dashed: true, size: 28 },
        { from: "trainer", to: "agent", label: "ajusta o modelo", color: "violet", bend: -0.22, dashed: true, size: 28 },
      ],
      notes: [{ x: 550, y: 40, text: "um episódio = várias voltas deste ciclo", size: 28, color: "#6b6b6b" }],
    },

    // Slide 6: client, WebSocket session, isolated container, Hub.
    architecture: {
      viewBox: [0, 0, 1180, 720],
      seed: 23,
      groups: [
        { x: 20, y: 40, w: 390, h: 520, label: "quem treina", color: "violet" },
        { x: 560, y: 40, w: 600, h: 520, label: "Contêiner Docker (isolado)", color: "orange", dashed: false },
      ],
      nodes: [
        { id: "agent", x: 60, y: 110, w: 310, h: 130, label: "Agente (LLM)", code: "chama ferramentas", color: "blue", size: 34 },
        { id: "client", x: 60, y: 350, w: 310, h: 150, label: "EnvClient", code: "reset() · step() · state()", color: "violet", size: 36, codeSize: 19 },
        { id: "server", x: 600, y: 110, w: 230, h: 390, label: "Servidor\nFastAPI", code: "\n\nsessão por\nWebSocket", color: "mint", size: 34, codeSize: 20 },
        { id: "env", x: 870, y: 110, w: 250, h: 390, label: "Environment", code: "\n\nreset · step\nstate\n\nrecompensa\ncalculada aqui", color: "orange", size: 32, codeSize: 20 },
        { id: "hub", x: 740, y: 620, w: 380, h: 80, label: "Space no Hugging Face", color: "yellow", size: 28 },
      ],
      edges: [
        { from: "agent", to: "server", label: "ferramentas (MCP)", color: "blue", bend: 0, size: 26, labelOffset: -26 },
        { from: "client", to: "server", label: "WebSocket", color: "violet", bend: 0, both: true, size: 28, labelOffset: -26 },
        { from: "server", to: "env", color: "mint", bend: 0, both: true },
        { from: "env", to: "hub", label: "publicado como", color: "yellow", bend: 0, dashed: true, size: 22, labelOffset: 90 },
      ],
      notes: [{ x: 215, y: 610, text: "o agente nunca chama reset()", size: 28, color: "#e0400f", weight: 700 }],
    },
  };

  function render(root) {
    const scope = root || document;
    scope.querySelectorAll("[data-cube]").forEach((el) => cube(el, { size: Number(el.dataset.cube) || 220 }));
    scope.querySelectorAll("[data-sketch]").forEach((el) => {
      const spec = diagrams[el.dataset.sketch];
      if (!spec) throw new Error(`unknown sketch "${el.dataset.sketch}"`);
      sketch(el, spec);
    });
  }

  window.Deck = { cube, sketch, columnChart, render, diagrams, palette: PALETTE };
})();
