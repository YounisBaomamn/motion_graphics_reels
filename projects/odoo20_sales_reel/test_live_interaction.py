import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

VIDEO_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\browser_recordings")
VIDEO_DIR.mkdir(parents=True, exist_ok=True)

async def test_live_interaction():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1920, "height": 1080}
        )
        page = await context.new_page()
        
        # 1. Login
        login_url = "https://133443936-20-0-all.runbot300.odoo.com/web/login?redirect=%2Fodoo%3F"
        print("[*] Navigating to login...")
        await page.goto(login_url, wait_until="domcontentloaded", timeout=45000)
        await page.locator('input#login').fill("admin")
        await page.locator('input#password').fill("admin")
        await page.locator('button.btn-primary[type="submit"]').click()
        
        # Wait for home dashboard
        await page.wait_for_selector('a.o_app, div.o_apps', timeout=30000)
        await page.wait_for_timeout(2000)
        
        # 2. Smooth Mouse Move to Sales App
        sales_app = page.locator('a.o_app:has-text("Sales")')
        if await sales_app.count() > 0:
            box = await sales_app.first.bounding_box()
            if box:
                # Move mouse smoothly from center to the icon
                start_x, start_y = 960, 540
                target_x = box["x"] + box["width"] / 2
                target_y = box["y"] + box["height"] / 2
                print(f"[*] Moving mouse to Sales app at ({target_x}, {target_y})...")
                for step in range(30):
                    alpha = step / 30.0
                    cur_x = start_x + (target_x - start_x) * alpha
                    cur_y = start_y + (target_y - start_y) * alpha
                    await page.mouse.move(cur_x, cur_y)
                    await asyncio.sleep(0.02)
                await page.mouse.click(target_x, target_y)
                
        # Wait for sales list
        await page.wait_for_selector('table.o_list_table, tr.o_data_row', timeout=30000)
        await page.wait_for_timeout(2000)
        
        # 3. Smooth Mouse Move to First Order
        first_row = page.locator('tr.o_data_row').first
        box = await first_row.bounding_box()
        if box:
            target_x = box["x"] + box["width"] / 3
            target_y = box["y"] + box["height"] / 2
            print(f"[*] Moving mouse to Order row at ({target_x}, {target_y})...")
            cur_pos = await page.evaluate("() => ({x: window.mouseX || 960, y: window.mouseY || 540})")
            for step in range(25):
                alpha = step / 25.0
                cur_x = cur_pos["x"] + (target_x - cur_pos["x"]) * alpha
                cur_y = cur_pos["y"] + (target_y - cur_pos["y"]) * alpha
                await page.mouse.move(cur_x, cur_y)
                await asyncio.sleep(0.02)
            await page.mouse.click(target_x, target_y)
            
        # Wait for form view
        await page.wait_for_selector('div.o_form_sheet', timeout=30000)
        await page.wait_for_timeout(3000)
        
        # Close to save video
        await context.close()
        await browser.close()
        print("✔ Video recording saved successfully in browser_recordings/!")

if __name__ == "__main__":
    asyncio.run(test_live_interaction())
