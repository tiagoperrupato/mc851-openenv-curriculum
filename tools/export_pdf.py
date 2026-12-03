"""Export a reveal.js deck to PDF (one 1920x1080 page per slide).

Opens <deck>?print-pdf in the local Google Chrome through Playwright, waits
for reveal.js, the fonts and every hand-drawn diagram, and writes
<deck folder>/export/slides.pdf (gitignored).

Usage:
    uv run --no-project --with playwright tools/export_pdf.py [deck.html]

Without an argument it exports deliverables/overview-video/slides.html.
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DECK = ROOT / "deliverables" / "overview-video" / "slides.html"


def main() -> None:
    deck = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_DECK
    out = deck.parent / "export" / "slides.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(
            deck.as_uri() + "?print-pdf", wait_until="networkidle", timeout=120_000
        )
        page.wait_for_function("window.Reveal && Reveal.isReady()", timeout=60_000)
        page.evaluate("document.fonts.ready")
        # Deck.render runs after Reveal is ready; wait until every diagram exists.
        page.wait_for_function(
            "[...document.querySelectorAll('[data-sketch]')].every(el => el.querySelector('svg'))",
            timeout=60_000,
        )
        page.wait_for_timeout(1_500)
        page.pdf(path=str(out), width="1920px", height="1080px", print_background=True)
        browser.close()
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
