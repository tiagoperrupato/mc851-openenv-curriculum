"""Draw the two mean-success charts of slide 3 of the final meeting deck.

For each method of the reference experiment, the success on the main test
levels (2 to 9) averaged over the five seeds, once against generated tokens and
once against training episodes (64 per step). Each run is evaluated at its own
token counts and steps, so every run is first interpolated linearly onto a
common grid; the mean is taken on that grid. The episode chart stops at step
700, the last step every run reached. The shaded band is the window each
measure averages over; the number above each chart is the measure itself
(mean curriculum-minus-uniform difference over seeds), read from the analysis.

Input: rfc-013/notes/reference-results/reference.json (written by
`python -m analysis.reference` from the run logs).
Output: the block between the BEGIN/END markers in
deliverables/final-meeting/slides.html, rewritten in place (written to a
temporary name, then renamed).
Standard library only.

Usage:
    python3 -I tools/meeting_curves.py [--data PATH] [--deck PATH]
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "rfc-013" / "notes" / "reference-results" / "reference.json"
DECK = ROOT / "deliverables" / "final-meeting" / "slides.html"
BEGIN = "<!-- BEGIN mean curves: python3 -I tools/meeting_curves.py -->"
END = "<!-- END mean curves -->"

EPISODES_PER_STEP = 64
TOKEN_GRID = [i * 125_000 for i in range(41)]  # 0 to 5.0 M
STEP_GRID = list(range(0, 701, 25))  # 0 to step 700
TOKEN_WINDOW = (4_000_000, 5_000_000)
STEP_WINDOW = (100, 700)

# Plot geometry, in SVG units.
W, H = 800, 640
LEFT, RIGHT, TOP, BOTTOM = 86, 668, 24, 566
Y_MIN, Y_MAX = 0.40, 0.90
LABELS = {"uniform": "uniforme", "curriculum": "currículo"}


def interpolate(xs: list[float], ys: list[float], x: float) -> float:
    """Linear interpolation of the points (xs, ys), xs increasing, at x."""
    for i in range(1, len(xs)):
        if x <= xs[i]:
            x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
            return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError(f"{x} is past the last evaluation ({xs[-1]})")


def mean_curve(runs: list[dict], key: str, grid: list[int]) -> list[float]:
    """Mean over `runs` of main-level success at each grid value of `key`."""
    curves = []
    for run in runs:
        evals = sorted(run["evaluations"], key=lambda e: e[key])
        xs = [e[key] for e in evals]
        ys = [e["scopes"]["main"]["success"] for e in evals]
        curves.append([interpolate(xs, ys, x) for x in grid])
    return [sum(c[i] for c in curves) / len(curves) for i in range(len(grid))]


def points(value: float) -> str:
    """A difference in percentage points, Brazilian style: +8,2."""
    return f"{value:+.1f}".replace(".", ",")


def svg(
    curves: dict[str, list[float]],
    grid: list[float],
    window: tuple[float, float],
    ticks: list[tuple[float, str]],
    x_title: str,
    label: str,
) -> str:
    x_max = grid[-1]

    def sx(x: float) -> float:
        return LEFT + (RIGHT - LEFT) * x / x_max

    def sy(y: float) -> float:
        return BOTTOM - (BOTTOM - TOP) * (y - Y_MIN) / (Y_MAX - Y_MIN)

    out = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{label}">',
        f'<rect class="band" x="{sx(window[0]):.1f}" y="{TOP}" '
        f'width="{sx(window[1]) - sx(window[0]):.1f}" height="{BOTTOM - TOP}"/>',
        f'<text class="band-t" x="{(sx(window[0]) + sx(window[1])) / 2:.1f}" '
        f'y="{BOTTOM - 16}">janela medida</text>',
    ]
    for pct in range(40, 91, 10):
        y = sy(pct / 100)
        out.append(
            f'<line class="grid" x1="{LEFT}" x2="{RIGHT}" y1="{y:.1f}" y2="{y:.1f}"/>'
        )
        out.append(f'<text class="yt" x="{LEFT - 14}" y="{y + 8:.1f}">{pct}%</text>')
    out.append(
        f'<line class="axis" x1="{LEFT}" x2="{RIGHT}" y1="{BOTTOM}" y2="{BOTTOM}"/>'
    )
    for x, text in ticks:
        out.append(f'<text class="xt" x="{sx(x):.1f}" y="{BOTTOM + 34}">{text}</text>')
    out.append(
        f'<text class="xtitle" x="{(LEFT + RIGHT) / 2}" y="{H - 4}">{x_title}</text>'
    )

    ends = {}
    for method in ("uniform", "curriculum"):
        ys = curves[method]
        path = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(grid, ys))
        out.append(f'<polyline class="{method}" points="{path}"/>')
        ends[method] = sy(ys[-1])
    if ends["uniform"] - ends["curriculum"] < 32:  # keep the end labels apart
        mid = (ends["uniform"] + ends["curriculum"]) / 2
        ends["uniform"], ends["curriculum"] = mid + 16, mid - 16
    for method, y in ends.items():
        out.append(
            f'<text class="end {method}-t" x="{RIGHT + 12}" y="{y + 8:.1f}">'
            f"{LABELS[method]}</text>"
        )
    out.append("</svg>")
    return "\n".join(out)


def block(data: dict) -> str:
    runs = {m: [r for r in data["runs"] if r["method"] == m] for m in LABELS}
    diff = data["comparisons"]["main"]
    token_curves = {m: mean_curve(rs, "tokens", TOKEN_GRID) for m, rs in runs.items()}
    step_curves = {m: mean_curve(rs, "step", STEP_GRID) for m, rs in runs.items()}
    episode_grid = [s * EPISODES_PER_STEP for s in STEP_GRID]
    episode_window = (
        STEP_WINDOW[0] * EPISODES_PER_STEP,
        STEP_WINDOW[1] * EPISODES_PER_STEP,
    )
    charts = [
        (
            "Mesmos tokens",
            diff["per_token"]["mean"],
            svg(
                token_curves,
                TOKEN_GRID,
                TOKEN_WINDOW,
                [(i * 1_000_000, str(i)) for i in range(6)],
                "tokens gerados (milhões)",
                "Acerto médio das 5 sementes contra tokens gerados",
            ),
        ),
        (
            "Mesmos episódios",
            diff["per_episode"]["mean"],
            svg(
                step_curves,
                episode_grid,
                episode_window,
                [(i * 10_000, str(i * 10)) for i in range(5)],
                "episódios de treino (mil)",
                "Acerto médio das 5 sementes contra episódios de treino",
            ),
        ),
    ]
    html = ['<div class="m-curves">']
    for title, value, chart in charts:
        html.append(
            '<figure class="m-curve">'
            f'<figcaption><h4>{title}</h4><span class="num ember">{points(value)}</span>'
            '<span class="unit">pontos</span></figcaption>'
            f"\n{chart}\n</figure>"
        )
    html.append("</div>")
    return "\n".join(html)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--deck", type=Path, default=DECK)
    args = parser.parse_args()
    data = json.loads(args.data.read_text(encoding="utf-8"))
    deck = args.deck.read_text(encoding="utf-8")
    head, rest = deck.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{BEGIN}\n{block(data)}\n{END}{tail}"
    tmp = args.deck.with_name(args.deck.name + ".tmp")
    tmp.write_text(new, encoding="utf-8")
    os.replace(tmp, args.deck)
    print(f"wrote {args.deck}")


if __name__ == "__main__":
    main()
