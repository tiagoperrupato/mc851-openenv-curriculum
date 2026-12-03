"""Capture the GitHub crops shown in the class video, logged out and reproducibly.

Uses Playwright driving the Google Chrome already installed on the machine
(channel="chrome", so no browser download), with a fresh logged-out profile,
dark color scheme, 1400x1000 viewport at 2x pixel density.

Crops:
  - release-v0.9.0.png   : "New Contributors" of OpenEnv v0.9.0, down to Matheus's line
  - release-v0.10.0.png  : "New Contributors" of OpenEnv v0.10.0, down to Tiago's line
  - review-1018.png      : the one-line header of the 18/10 review on #1256
                           ("rycerzes suggested changes on Oct 18"), without the review text
  - review-1022.png      : the same for the 22/10 approval

The review crops stop above the review text: the slides show when each review
happened, not its content.

Output: deliverables/final-video/assets/screenshots/

Usage:
    uv run --no-project --with playwright tools/capture_github.py
"""

from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "deliverables" / "final-video" / "assets" / "screenshots"
REPO = "https://github.com/openenv/OpenEnv"
VIEWPORT = {"width": 1400, "height": 1000}


def save(page: Page, name: str, clip: dict) -> None:
    out = OUT_DIR / name
    page.screenshot(path=str(out), clip=clip, full_page=True)
    print(f"wrote {out.relative_to(ROOT)}")


def capture_release(page: Page, tag: str, login: str) -> None:
    page.goto(f"{REPO}/releases/tag/{tag}", wait_until="networkidle", timeout=120_000)
    heading = page.get_by_role("heading", name="New Contributors").bounding_box()
    line = page.locator(
        "li", has_text=f"{login} made their first contribution"
    ).bounding_box()
    if heading is None or line is None:
        raise RuntimeError(
            f"{tag}: 'New Contributors' or the line of {login} not found"
        )
    top = heading["y"] - 10
    clip = {
        "x": heading["x"] - 10,
        "y": top,
        "width": 820,
        "height": line["y"] + line["height"] + 10 - top,
    }
    save(page, f"release-{tag}.png", clip)


def capture_reviews(page: Page) -> None:
    page.goto(f"{REPO}/pull/1256", wait_until="networkidle", timeout=120_000)
    page.wait_for_timeout(1_500)
    for event, name in (
        ("suggested changes", "review-1018.png"),
        ("approved these changes", "review-1022.png"),
    ):
        header = page.locator("div.flex-auto", has_text=f"rycerzes {event}").first
        box = header.bounding_box()
        date = header.locator("a", has_text="on Oct").first.bounding_box()
        if box is None or date is None:
            raise RuntimeError(f"#1256: the event 'rycerzes {event}' was not found")
        # One line: the event icon, "rycerzes <event> on <date>". The review
        # text, below this line, stays out of the crop.
        left = box["x"] - 45
        clip = {
            "x": left,
            "y": box["y"] - 12,
            "width": date["x"] + date["width"] + 12 - left,
            "height": box["height"] + 24,
        }
        save(page, name, clip)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(
            viewport=VIEWPORT,
            device_scale_factor=2,
            color_scheme="dark",
            locale="en-US",
        )
        try:
            page = context.new_page()
            capture_release(page, "v0.9.0", "Matheus-F-Scatolin")
            capture_release(page, "v0.10.0", "tiagoperrupato")
            capture_reviews(page)
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    main()
