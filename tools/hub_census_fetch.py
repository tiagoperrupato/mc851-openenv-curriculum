# /// script
# requires-python = ">=3.10"
# ///
"""Fetch every Hugging Face Space tagged `openenv` and freeze it under data/hub-census/.

Produces two files named after today's date:
  - <date>-openenv-spaces.json           (runtime, sdk, createdAt, author)
  - <date>-openenv-spaces-carddata.json  (same rows plus README cardData, e.g. license)

The 2026-09-14 snapshot used in deliverable 1 is already committed; only re-run
this to take a new snapshot (never overwrite a snapshot that slides cite).

Usage:
    uv run tools/hub_census_fetch.py
"""

import datetime as dt
import json
import re
import urllib.request
from pathlib import Path

API = "https://huggingface.co/api/spaces?filter=openenv&limit=1000"
BASE_EXPAND = ["runtime", "sdk", "createdAt", "author"]
OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "hub-census"


def fetch_all(expand: list[str]) -> list[dict]:
    url = API + "".join(f"&expand[]={field}" for field in expand)
    rows: list[dict] = []
    while url:
        request = urllib.request.Request(url, headers={"User-Agent": "mc851-openenv-census"})
        with urllib.request.urlopen(request, timeout=120) as response:
            rows += json.load(response)
            link = response.headers.get("Link", "") or ""
            match = re.search(r'<([^>]+)>;\s*rel="next"', link)
            url = match.group(1) if match else None
    return rows


def main() -> None:
    today = dt.date.today().isoformat()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        f"{today}-openenv-spaces.json": BASE_EXPAND,
        f"{today}-openenv-spaces-carddata.json": BASE_EXPAND + ["cardData"],
    }
    for name, expand in targets.items():
        path = OUT_DIR / name
        if path.exists():
            raise SystemExit(f"{path} already exists; refusing to overwrite a frozen snapshot")
        rows = fetch_all(expand)
        path.write_text(json.dumps(rows))
        print(f"{path.relative_to(OUT_DIR.parents[1])}: {len(rows)} spaces")


if __name__ == "__main__":
    main()
