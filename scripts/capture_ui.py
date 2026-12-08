"""
Capture clean high-resolution UI screenshots of any URL (website, Odoo, YouTube)
directly into remotion_studio/public/images/ for 3D showcase scenes.
"""

import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT_DIR = Path(r"D:\motion_graphics_reels\remotion_studio\public\images")


def capture_url(url: str, filename: str = "ui_capture.png", width: int = 1440, height: int = 900, wait_ms: int = 2000):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / filename

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
        page.goto(url, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(wait_ms)
        page.screenshot(path=str(out_path), full_page=False)
        browser.close()

    print(f"Captured {url} -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Capture UI screenshot for Remotion")
    parser.add_argument("url", help="Target URL to capture")
    parser.add_argument("--out", default="ui_capture.png", help="Output filename inside public/images/")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    args = parser.parse_args()
    capture_url(args.url, filename=args.out, width=args.width, height=args.height)
