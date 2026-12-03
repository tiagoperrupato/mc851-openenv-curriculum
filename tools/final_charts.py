"""Write the data of the class video's "staircase" chart from the reference runs.

For each reference run, the share of training groups on each task level in the
first and in the last 100 training steps (log.jsonl, `step` events,
`groups[].tier`), and for each method the mean of those shares over its seeds.
A curriculum run that follows the success it measures moves up the levels; a
uniform run stays near 10% on each of the ten levels.

Output: data/final-results/charts.json (written to a temporary name, then renamed).
Standard library only.

Usage:
    python3 -I tools/final_charts.py
"""

from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "rfc-013" / "trial" / "runs" / "reference"
OUT = ROOT / "data" / "final-results" / "charts.json"
WINDOW = 100
LEVELS = 10


def level_shares(steps: list[dict]) -> dict:
    """Groups per level in `steps`, as counts and as shares of all groups."""
    counts = Counter(group["tier"] for step in steps for group in step["groups"])
    total = sum(counts.values())
    return {
        "steps": [steps[0]["step"], steps[-1]["step"]],
        "groups": total,
        "counts": [counts[level] for level in range(LEVELS)],
        "shares": [counts[level] / total for level in range(LEVELS)],
    }


def read_run(run: Path) -> dict:
    with (run / "log.jsonl").open(encoding="utf-8") as f:
        events = [json.loads(line) for line in f if line.strip()]
    steps = [e for e in events if e.get("event") == "step"]
    return {
        "run": run.name,
        "method": run.name.split("-")[-2],
        "seed": int(run.name.rsplit("-s", 1)[1]),
        "first": level_shares(steps[:WINDOW]),
        "last": level_shares(steps[-WINDOW:]),
    }


def mean_shares(runs: list[dict], window: str) -> list[float]:
    return [
        sum(r[window]["shares"][level] for r in runs) / len(runs)
        for level in range(LEVELS)
    ]


def main() -> None:
    runs = [read_run(run) for run in sorted(RUNS.iterdir()) if run.is_dir()]
    methods = {}
    for method in sorted({r["method"] for r in runs}):
        mine = [r for r in runs if r["method"] == method]
        methods[method] = {
            "seeds": [r["seed"] for r in mine],
            "first": mean_shares(mine, "first"),
            "last": mean_shares(mine, "last"),
        }
    data = {
        "what": (
            "Share of training groups per task level (0 to 9) in the first and the last "
            f"{WINDOW} training steps of each reference run, and the mean over seeds per method."
        ),
        "source": "rfc-013/trial/runs/reference/*/log.jsonl (step events, groups[].tier)",
        "window_steps": WINDOW,
        "methods": methods,
        "runs": runs,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, OUT)
    for method, m in methods.items():
        first = " ".join(f"{100 * s:4.1f}" for s in m["first"])
        last = " ".join(f"{100 * s:4.1f}" for s in m["last"])
        print(f"{method:10} first {first}\n{'':10} last  {last}")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
