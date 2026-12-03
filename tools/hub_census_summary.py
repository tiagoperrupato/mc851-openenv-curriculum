# /// script
# requires-python = ">=3.10"
# ///
"""Summarize a frozen Hub census snapshot into a small JSON the slides can use.

Reads  data/hub-census/<date>-openenv-spaces.json          (runtime, sdk, createdAt, author)
       data/hub-census/<date>-openenv-spaces-carddata.json (cardData, joined by Space id)
Writes data/hub-census/<date>-summary.json with:
  - total, owners, stages (and the "broken" share), sdk
  - creations per month and per day (Mar-Apr 2026 window for the chart)
  - share created inside hackathon Round 1 (2026-03-25 .. 2026-04-08)
  - license distribution from README metadata (cardData.license)
  - status of the official `openenv/` organization

Usage:
    uv run tools/hub_census_summary.py            # uses the 2026-09-14 snapshot
    uv run tools/hub_census_summary.py 2026-09-20 # another snapshot date
"""

import collections
import datetime as dt
import json
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "hub-census"
DEFAULT_SNAPSHOT = "2026-09-14"
ROUND1 = (dt.date(2026, 3, 25), dt.date(2026, 4, 8))
CHART_WINDOW = (dt.date(2026, 3, 1), dt.date(2026, 4, 30))
BROKEN_STAGES = {"RUNTIME_ERROR", "BUILD_ERROR", "CONFIG_ERROR"}


def pct(part: int, whole: int) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def main() -> None:
    snapshot = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SNAPSHOT
    rows = json.loads((DATA_DIR / f"{snapshot}-openenv-spaces.json").read_text())
    cards = {
        row["id"]: row.get("cardData")
        for row in json.loads((DATA_DIR / f"{snapshot}-openenv-spaces-carddata.json").read_text())
    }
    for row in rows:
        row["cardData"] = cards.get(row["id"])
    total = len(rows)

    stages = collections.Counter((row.get("runtime") or {}).get("stage") or "UNKNOWN" for row in rows)
    broken = sum(count for stage, count in stages.items() if stage in BROKEN_STAGES)

    created = [dt.date.fromisoformat(row["createdAt"][:10]) for row in rows if row.get("createdAt")]
    per_month = collections.Counter(day.strftime("%Y-%m") for day in created)
    per_day = collections.Counter(created)
    in_round1 = sum(1 for day in created if ROUND1[0] <= day <= ROUND1[1])

    window_days = []
    day = CHART_WINDOW[0]
    while day <= CHART_WINDOW[1]:
        window_days.append({"date": day.isoformat(), "count": per_day.get(day, 0)})
        day += dt.timedelta(days=1)
    peak_day, peak_count = max(per_day.items(), key=lambda item: item[1])

    licenses = collections.Counter(
        str((row.get("cardData") or {}).get("license") or "none").lower() for row in rows
    )
    official = [row for row in rows if row["id"].startswith("openenv/")]

    summary = {
        "snapshot": snapshot,
        "source": "https://huggingface.co/api/spaces?filter=openenv (expand runtime, sdk, createdAt, author, cardData)",
        "total": total,
        "owners": len({row["id"].split("/")[0] for row in rows}),
        "stages": dict(stages.most_common()),
        "stage_share_pct": {stage: pct(count, total) for stage, count in stages.most_common()},
        "broken": {"stages": sorted(BROKEN_STAGES), "count": broken, "pct": pct(broken, total)},
        "sdk": dict(collections.Counter(row.get("sdk") for row in rows).most_common()),
        "created_per_month": dict(sorted(per_month.items())),
        "mar_apr_2026": {
            "count": per_month.get("2026-03", 0) + per_month.get("2026-04", 0),
            "pct": pct(per_month.get("2026-03", 0) + per_month.get("2026-04", 0), total),
        },
        "round1": {
            "window": [ROUND1[0].isoformat(), ROUND1[1].isoformat()],
            "count": in_round1,
            "pct": pct(in_round1, total),
        },
        "peak_day": {"date": peak_day.isoformat(), "count": peak_count},
        "created_per_day_chart_window": window_days,
        "licenses_from_card_metadata": dict(licenses.most_common()),
        "no_license_in_metadata": {"count": licenses.get("none", 0), "pct": pct(licenses.get("none", 0), total)},
        "official_openenv_org": {
            "count": len(official),
            "running": sorted(
                row["id"] for row in official if (row.get("runtime") or {}).get("stage") == "RUNNING"
            ),
        },
    }

    out = DATA_DIR / f"{snapshot}-summary.json"
    out.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"wrote {out.relative_to(DATA_DIR.parents[1])}")
    for key in ("total", "owners", "broken", "mar_apr_2026", "round1", "peak_day", "no_license_in_metadata"):
        print(f"  {key}: {summary[key]}")
    print(f"  stages: {summary['stages']}")


if __name__ == "__main__":
    main()
