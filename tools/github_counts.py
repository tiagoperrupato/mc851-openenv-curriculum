# /// script
# requires-python = ">=3.10"
# ///
"""Freeze issue/PR/label counts for upstream OpenEnv (for part 2 slides).

Writes data/github/<date>-counts.json using the GitHub search API
(unauthenticated: 10 requests/minute, so the script paces itself; set
GITHUB_TOKEN in your shell to go faster; it is never written anywhere).

Also records the GitHub profile "company" field of the top non-merge commit
authors, so affiliation claims on slides can be checked.

Usage:
    uv run tools/github_counts.py
"""

import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

REPO = "huggingface/OpenEnv"
OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "github"
QUERIES = {
    "prs_total": f"repo:{REPO} is:pr",
    "prs_merged": f"repo:{REPO} is:pr is:merged",
    "prs_closed_unmerged": f"repo:{REPO} is:pr is:closed is:unmerged",
    "prs_open": f"repo:{REPO} is:pr is:open",
    "issues_total": f"repo:{REPO} is:issue",
    "issues_open": f"repo:{REPO} is:issue is:open",
    "label_cla_signed": f'repo:{REPO} label:"CLA Signed"',
    "label_codex": f"repo:{REPO} label:codex",
    "good_first_issue_open": f'repo:{REPO} is:issue is:open label:"good first issue"',
}
TOP_AUTHORS = ["burtenshaw", "sergiopaniego"]


def get(url: str) -> dict:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "mc851-openenv-counts"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as response:
        return json.load(response)


def main() -> None:
    pause = 0.5 if os.environ.get("GITHUB_TOKEN") else 7
    counts = {}
    for key, query in QUERIES.items():
        data = get("https://api.github.com/search/issues?per_page=1&q=" + urllib.parse.quote(query))
        counts[key] = {"query": query, "total_count": data["total_count"]}
        print(f"  {key:<24} {data['total_count']:>6}  ({query})")
        time.sleep(pause)

    authors = {}
    for login in TOP_AUTHORS:
        user = get(f"https://api.github.com/users/{login}")
        authors[login] = {"name": user.get("name"), "company": user.get("company"), "html_url": user.get("html_url")}
        print(f"  {login:<24} company={user.get('company')!r} name={user.get('name')!r}")

    now = dt.datetime.now(dt.timezone.utc)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{now.date().isoformat()}-counts.json"
    out.write_text(json.dumps({"fetched_at": now.isoformat(timespec="seconds"), "repo": REPO, "counts": counts, "top_authors": authors}, indent=2) + "\n")
    print(f"wrote {out.relative_to(OUT_DIR.parents[1])}")


if __name__ == "__main__":
    main()
