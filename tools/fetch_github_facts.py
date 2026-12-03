# /// script
# requires-python = ">=3.10"
# ///
"""Freeze basic GitHub facts for OpenEnv (upstream) and the candidates we compared.

Writes data/github/<date>-repos.json with stars, forks, license (SPDX),
created_at, pushed_at, default branch and archived flag for each repository,
plus the latest upstream release tag.

Uses the unauthenticated GitHub REST API (60 requests/hour is plenty). If
GITHUB_TOKEN is set in your shell it is sent to raise the limit; it is never
written anywhere.

Usage:
    uv run tools/fetch_github_facts.py
"""

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

UPSTREAM = "huggingface/OpenEnv"
CANDIDATES = [
    "earendil-works/pi",
    "OpenHands/OpenHands",
    "OpenHands/software-agent-sdk",
    "Edge0-AI/Edge0",
    "browser-use/browser-use",
]
OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "github"


def get(path: str) -> dict | list:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "mc851-openenv-facts"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def repo_facts(full_name: str) -> dict:
    data = get(f"repos/{full_name}")
    return {
        "requested": full_name,
        "full_name": data["full_name"],
        "html_url": data["html_url"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "open_issues_and_prs": data["open_issues_count"],
        "license_spdx": (data.get("license") or {}).get("spdx_id"),
        "language": data.get("language"),
        "created_at": data["created_at"],
        "pushed_at": data["pushed_at"],
        "default_branch": data["default_branch"],
        "archived": data["archived"],
    }


def main() -> None:
    now = dt.datetime.now(dt.timezone.utc)
    upstream = repo_facts(UPSTREAM)
    releases = get(f"repos/{UPSTREAM}/releases?per_page=1")
    upstream["latest_release"] = (
        {"tag": releases[0]["tag_name"], "published_at": releases[0]["published_at"]} if releases else None
    )
    result = {
        "fetched_at": now.isoformat(timespec="seconds"),
        "upstream": upstream,
        "candidates": [repo_facts(name) for name in CANDIDATES],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{now.date().isoformat()}-repos.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(f"wrote {out.relative_to(OUT_DIR.parents[1])}")
    for repo in [upstream, *result["candidates"]]:
        print(f"  {repo['full_name']:<32} stars={repo['stars']:>7} license={repo['license_spdx']} lang={repo['language']}")


if __name__ == "__main__":
    main()
