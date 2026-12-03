"""Capture the screenshots used on the slides, reproducibly.

Uses Playwright driving the Google Chrome already installed on the machine
(channel="chrome", so no browser download), with a fresh logged-out profile,
dark color scheme, 1600x1000 viewport at 2x pixel density.

Screens:
  - echo-playground.png : the echo_env Space web Playground after Reset and a
                          `list_tools` Step (panel crop, raw JSON response visible)
  - hub-org-header.png  : header of the OpenEnv organization page on the Hub
  - hub-org-card.png    : its organization card (description + badges)

Output: deliverables/overview-video/assets/screenshots/

Usage:
    uv run --no-project --with playwright tools/capture_screenshots.py

Note: typing JSON into the Playground's "Arguments" box fails for MCP
environments (the value reaches CallToolAction as a string, not a dict), so the
Step shown here uses the argument-free `list_tools` action.
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "deliverables" / "overview-video" / "assets" / "screenshots"
PLAYGROUND_URL = "https://openenv-echo-env.hf.space/web/"
HUB_ORG_URL = "https://huggingface.co/openenv"
VIEWPORT = {"width": 1600, "height": 1000}


def wait_for_status(page, text: str) -> None:
    """Gradio renders the Status box as a textarea, so match on its value."""
    page.wait_for_function(
        "text => [...document.querySelectorAll('textarea')].some(t => t.value.includes(text))",
        arg=text,
        timeout=60_000,
    )


def capture_playground(context) -> None:
    page = context.new_page()
    page.goto(PLAYGROUND_URL, wait_until="networkidle", timeout=120_000)
    page.get_by_role("button", name="Reset").click()
    wait_for_status(page, "Environment reset successfully.")
    page.get_by_placeholder("Enter type...").fill("list_tools")
    page.get_by_role("button", name="Step", exact=True).click()
    wait_for_status(page, "Step complete.")
    page.wait_for_timeout(1_000)
    out = OUT_DIR / "echo-playground.png"
    # Crop to the Playground panel (form, status and raw JSON response).
    page.screenshot(path=str(out), clip={"x": 580, "y": 20, "width": 960, "height": 600})
    print(f"wrote {out.relative_to(ROOT)}")
    page.close()


def capture_hub_org(context) -> None:
    page = context.new_page()
    page.goto(HUB_ORG_URL, wait_until="networkidle", timeout=120_000)
    page.wait_for_timeout(1_500)
    # Two crops that leave out the team-member avatars (photos of individual
    # people): the slides are about the organization, not its members.
    crops = {
        "hub-org-header.png": {"x": 30, "y": 90, "width": 1000, "height": 130},
        "hub-org-card.png": {"x": 506, "y": 256, "width": 1046, "height": 224},
    }
    for name, clip in crops.items():
        out = OUT_DIR / name
        page.screenshot(path=str(out), clip=clip)
        print(f"wrote {out.relative_to(ROOT)}")
    page.close()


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
            capture_playground(context)
            capture_hub_org(context)
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    main()
