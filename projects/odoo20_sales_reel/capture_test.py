import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUTPUT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\screenshots")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

async def capture():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Create high-DPI context for crystal clear screenshots
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=2, # 2x Retina quality
            locale="ar-SA" # Or en-US depending on preference
        )
        page = await context.new_page()
        
        url = "https://133443936-20-0-all.runbot300.odoo.com/odoo"
        print(f"[*] Navigating to {url}...")
        try:
            await page.goto(url, wait_until="networkidle", timeout=45000)
        except Exception as e:
            print(f"[!] Navigation warning: {e}")
            
        await page.wait_for_timeout(3000)
        
        # Check current URL and title
        print(f"[*] Page Title: {await page.title()}")
        print(f"[*] Current URL: {page.url}")
        
        # Take login page screenshot
        await page.screenshot(path=str(OUTPUT_DIR / "00_login_page.png"))
        print("[*] Saved 00_login_page.png")
        
        # Check if login form exists
        login_input = page.locator('input#login, input[name="login"]')
        if await login_input.count() > 0:
            print("[*] Logging in as admin...")
            await login_input.fill("admin")
            await page.locator('input#password, input[name="password"]').fill("admin")
            await page.locator('button[type="submit"]').click()
            await page.wait_for_timeout(5000)
            
        print(f"[*] After login URL: {page.url}")
        print(f"[*] After login Title: {await page.title()}")
        await page.screenshot(path=str(OUTPUT_DIR / "01_home_dashboard.png"))
        print("[*] Saved 01_home_dashboard.png")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(capture())
