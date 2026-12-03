"""Check a reveal.js deck before it is presented, recorded or exported.

Opens the deck from disk in the local Google Chrome through Playwright
(headless, 1920x1080) and fails when:

- the page throws, logs a console error or fails to load a resource;
- on a slide with all its fragments shown, an element passes the right or
  bottom edge of the 1920x1080 frame;
- an element other than the footnote ends below the top of the footnote;
- an external link (a[href^="http"]) does not open in a new tab.

It saves one PNG per slide as <deck folder>/export/slide-NN.png (gitignored),
for a look at every slide.

Usage:
    uv run --no-project --with playwright tools/check_deck.py deliverables/<deck>/slides.html
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MAX_PROBLEMS_PER_SLIDE = 6

SHOW_SLIDE_JS = """
(i) => {
  const section = Reveal.getSlides()[i];
  const { h, v } = Reveal.getIndices(section);
  Reveal.slide(h, v);
  while (Reveal.nextFragment()) {}
}
"""

MEASURE_JS = """
() => {
  const section = Reveal.getCurrentSlide();
  const frame = section.getBoundingClientRect();
  const scale = frame.width / 1920;
  const footnote = section.querySelector(':scope > .footnote');
  const limit = footnote ? footnote.getBoundingClientRect().top : frame.bottom;
  const problems = [];
  for (const el of section.querySelectorAll('*')) {
    if (footnote && footnote.contains(el)) continue;
    if (el.closest('aside.notes')) continue;
    const style = getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const cls = typeof el.className === 'string' && el.className.trim()
      ? '.' + el.className.trim().split(/\\s+/).join('.') : '';
    const what = `${el.tagName.toLowerCase()}${cls} "${(el.textContent || '').trim().slice(0, 40)}"`;
    const px = (d) => Math.round(d / scale);
    if (r.right > frame.right + 1) problems.push(`${px(r.right - frame.right)} px past the right edge: ${what}`);
    if (r.bottom > frame.bottom + 1) problems.push(`${px(r.bottom - frame.bottom)} px past the bottom edge: ${what}`);
    else if (r.bottom > limit + 1) problems.push(`${px(r.bottom - limit)} px below the footnote's top: ${what}`);
  }
  return problems;
}
"""

LINKS_JS = """
() => [...document.querySelectorAll('a[href^="http"]')]
  .filter(a => a.getAttribute('target') !== '_blank')
  .map(a => a.getAttribute('href'))
"""


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    deck = Path(sys.argv[1]).resolve()
    out_dir = deck.parent / "export"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("slide-*.png"):
        old.unlink()

    load_errors: list[str] = []

    def on_console(msg) -> None:
        if msg.type == "error":
            load_errors.append(f"console error: {msg.text}")

    failures = 0
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("pageerror", lambda exc: load_errors.append(f"page error: {exc}"))
        page.on("console", on_console)
        page.on(
            "requestfailed",
            lambda req: load_errors.append(f"failed to load: {req.url}"),
        )
        page.goto(deck.as_uri(), wait_until="networkidle", timeout=120_000)
        page.wait_for_function("window.Reveal && Reveal.isReady()", timeout=60_000)
        page.evaluate("document.fonts.ready")
        page.wait_for_function(
            "[...document.querySelectorAll('[data-sketch]')].every(el => el.querySelector('svg'))",
            timeout=60_000,
        )

        total = page.evaluate("Reveal.getSlides().length")
        for i in range(total):
            page.evaluate(SHOW_SLIDE_JS, i)
            page.wait_for_timeout(700)
            png = out_dir / f"slide-{i + 1:02d}.png"
            page.screenshot(path=str(png))
            problems = page.evaluate(MEASURE_JS)
            if problems:
                failures += 1
                print(f"slide {i + 1}: FAIL")
                for line in problems[:MAX_PROBLEMS_PER_SLIDE]:
                    print(f"  {line}")
                if len(problems) > MAX_PROBLEMS_PER_SLIDE:
                    print(f"  ... and {len(problems) - MAX_PROBLEMS_PER_SLIDE} more")
            else:
                print(f"slide {i + 1}: ok")

        bad_links = page.evaluate(LINKS_JS)
        browser.close()

    for href in bad_links:
        print(f'link without target="_blank": {href}')
    for line in load_errors:
        print(line)
    print(
        f"{total} slides, {failures} with layout problems, {len(bad_links)} links without a new tab, "
        f"{len(load_errors)} load errors; PNGs in {out_dir.relative_to(ROOT)}"
    )
    if failures or bad_links or load_errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
