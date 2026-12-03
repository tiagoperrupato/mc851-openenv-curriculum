/* ==========================================================================
   OpenEnv overview deck: part 2 script (slide 12)
   --------------------------------------------------------------------------
   Draws the Hub census column chart with Deck.columnChart. The data is
   INLINED on purpose: the deck is opened straight from disk during the
   recording, and Chrome blocks fetch() on file:// pages, so reading
   data/hub-census/2026-09-14-summary.json at runtime would leave slide 12
   blank. Regenerate the array below if that snapshot is ever refreshed.

   Source: data/hub-census/2026-09-14-summary.json (created_per_day_chart_window),
   frozen 2026-09-14. Peak: 1073 Spaces on 2026-04-08.
   Hackathon Round 1: 2026-03-25 to 2026-04-08.
   ========================================================================== */

(function () {
  "use strict";

  // [date, Spaces created that day], 2026-03-01 to 2026-04-30.
  const CREATED_PER_DAY = [
    ["2026-03-01", 0],
    ["2026-03-02", 0],
    ["2026-03-03", 0],
    ["2026-03-04", 2],
    ["2026-03-05", 0],
    ["2026-03-06", 1],
    ["2026-03-07", 33],
    ["2026-03-08", 67],
    ["2026-03-09", 1],
    ["2026-03-10", 1],
    ["2026-03-11", 0],
    ["2026-03-12", 1],
    ["2026-03-13", 6],
    ["2026-03-14", 0],
    ["2026-03-15", 0],
    ["2026-03-16", 1],
    ["2026-03-17", 2],
    ["2026-03-18", 1],
    ["2026-03-19", 1],
    ["2026-03-20", 1],
    ["2026-03-21", 5],
    ["2026-03-22", 8],
    ["2026-03-23", 8],
    ["2026-03-24", 20],
    ["2026-03-25", 27],
    ["2026-03-26", 58],
    ["2026-03-27", 66],
    ["2026-03-28", 128],
    ["2026-03-29", 122],
    ["2026-03-30", 112],
    ["2026-03-31", 83],
    ["2026-04-01", 88],
    ["2026-04-02", 93],
    ["2026-04-03", 154],
    ["2026-04-04", 210],
    ["2026-04-05", 226],
    ["2026-04-06", 245],
    ["2026-04-07", 491],
    ["2026-04-08", 1073],
    ["2026-04-09", 67],
    ["2026-04-10", 88],
    ["2026-04-11", 207],
    ["2026-04-12", 332],
    ["2026-04-13", 4],
    ["2026-04-14", 4],
    ["2026-04-15", 0],
    ["2026-04-16", 0],
    ["2026-04-17", 3],
    ["2026-04-18", 1],
    ["2026-04-19", 4],
    ["2026-04-20", 5],
    ["2026-04-21", 11],
    ["2026-04-22", 21],
    ["2026-04-23", 20],
    ["2026-04-24", 33],
    ["2026-04-25", 205],
    ["2026-04-26", 149],
    ["2026-04-27", 2],
    ["2026-04-28", 0],
    ["2026-04-29", 5],
    ["2026-04-30", 0],
  ];

  const ROUND1_FROM = "2026-03-25";
  const ROUND1_TO = "2026-04-08";
  const PEAK = "2026-04-08";
  const PEAK_COUNT = 1073;

  function render() {
    const el = document.getElementById("p2-census-chart");
    if (!el) throw new Error("slide 12: #p2-census-chart is missing");

    const days = CREATED_PER_DAY.map(([date, count]) => ({ label: date, value: count }));
    const indexOf = (date) => days.findIndex((d) => d.label === date);

    Deck.columnChart(el, days, {
      width: 1140,
      height: 640,
      highlight: (d) => d.label === PEAK,
      band: { from: indexOf(ROUND1_FROM), to: indexOf(ROUND1_TO), label: "Round 1 do hackathon na Índia" },
      annotate: [{ index: indexOf(PEAK), text: PEAK_COUNT.toLocaleString("pt-BR") + " em um dia" }],
      tickEvery: 7,
      // "2026-04-08" -> "08/04"
      tickFormat: (d) => d.label.slice(8, 10) + "/" + d.label.slice(5, 7),
    });
  }

  document.fonts.ready.then(render);
})();
