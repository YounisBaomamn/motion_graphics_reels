import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUTPUT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\screenshots")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

async def capture_all():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=2,
        )
        page = await context.new_page()
        
        login_url = "https://133443936-20-0-all.runbot300.odoo.com/web/login?redirect=%2Fodoo%3F"
        print(f"[*] Navigating to login: {login_url}...")
        await page.goto(login_url, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(2000)
        
        print("[*] Filling login credentials...")
        await page.locator('input#login, input[name="login"]').fill("admin")
        await page.locator('input#password, input[name="password"]').fill("admin")
        await page.locator('button.btn-primary[type="submit"]').click()
        
        # Wait for Odoo home menu / apps
        print("[*] Waiting for dashboard apps to appear...")
        await page.wait_for_selector('a.o_app, div.o_apps, nav.o_main_navbar', timeout=30000)
        await page.wait_for_timeout(3000)
        await page.screenshot(path=str(OUTPUT_DIR / "01_dashboard.png"))
        print("[*] Saved 01_dashboard.png")
        
        # Click on Sales App
        print("[*] Finding Sales app icon...")
        sales_app = page.locator('a.o_app:has-text("Sales"), a[data-menu-xmlid="sale.sale_menu_root"]')
        if await sales_app.count() == 0:
            sales_app = page.locator('a.o_app:has-text("المبيعات")')
            
        if await sales_app.count() > 0:
            print("[*] Clicking Sales app...")
            await sales_app.first.click()
        else:
            print("[*] Clicking first available app or typing in command palette...")
            await page.keyboard.press("Control+k")
            await page.wait_for_timeout(1000)
            await page.keyboard.type("Sales")
            await page.wait_for_timeout(1000)
            await page.keyboard.press("Enter")
            
        await page.wait_for_timeout(5000)
        await page.screenshot(path=str(OUTPUT_DIR / "02_sales_orders_list.png"))
        print("[*] Saved 02_sales_orders_list.png")
        
        # Check rows in table
        rows = page.locator('tr.o_data_row')
        rc = await rows.count()
        print(f"[*] Found {rc} rows in sales list.")
        if rc > 0:
            print("[*] Clicking on first Sales Order...")
            await rows.first.click()
            await page.wait_for_timeout(4000)
            await page.screenshot(path=str(OUTPUT_DIR / "03_sales_order_form.png"))
            print("[*] Saved 03_sales_order_form.png")
            
            # Action button
            action_btn = page.locator('button.o_cp_action_menus, button[aria-label="Actions"]')
            if await action_btn.count() > 0:
                await action_btn.first.click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path=str(OUTPUT_DIR / "04_sales_order_actions.png"))
                print("[*] Saved 04_sales_order_actions.png")
                await page.keyboard.press("Escape")
                
        # Now click "New" to create a Quotation
        print("[*] Clicking 'New' button...")
        new_btn = page.locator('button.o_list_button_add, button:has-text("New")')
        if await new_btn.count() > 0:
            await new_btn.first.click()
            await page.wait_for_timeout(4000)
            await page.screenshot(path=str(OUTPUT_DIR / "05_new_quotation.png"))
            print("[*] Saved 05_new_quotation.png")
            
            # Check Partner selector
            partner_input = page.locator('div[name="partner_id"] input')
            if await partner_input.count() > 0:
                await partner_input.first.fill("Deco Addict")
                await page.wait_for_timeout(1000)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(1000)
                
            # Click "Add a product"
            add_prod = page.locator('td.o_field_x2many_list_row_add a, a:has-text("Add a product")')
            if await add_prod.count() > 0:
                print("[*] Adding a line...")
                await add_prod.first.click()
                await page.wait_for_timeout(2000)
                
                # Fill description
                desc = page.locator('textarea[name="name"], div[name="name"] input')
                if await desc.count() > 0:
                    await desc.first.fill("خدمات استشارية معمارية وتطوير سحابي (بند بيع بالوصف فقط)")
                    await page.wait_for_timeout(1000)
                    
                price = page.locator('div[name="price_unit"] input, input[name="price_unit"]')
                if await price.count() > 0:
                    await price.first.fill("3500")
                    await page.wait_for_timeout(1000)
                    
                await page.screenshot(path=str(OUTPUT_DIR / "06_description_line_active.png"))
                print("[*] Saved 06_description_line_active.png")
                
            # Click Confirm
            confirm_btn = page.locator('button[name="action_confirm"]')
            if await confirm_btn.count() > 0:
                print("[*] Confirming Sales Order...")
                await confirm_btn.click()
                await page.wait_for_timeout(4000)
                await page.screenshot(path=str(OUTPUT_DIR / "07_confirmed_so.png"))
                print("[*] Saved 07_confirmed_so.png")
                
                # Open Actions to check "Mark as Fully Invoiced" or "Close Invoicing"
                action_btn = page.locator('button.o_cp_action_menus, button[aria-label="Actions"]')
                if await action_btn.count() > 0:
                    await action_btn.first.click()
                    await page.wait_for_timeout(1000)
                    await page.screenshot(path=str(OUTPUT_DIR / "08_so_action_menu.png"))
                    print("[*] Saved 08_so_action_menu.png")
                    
        print("\n🎉 ALL SCREENSHOTS CAPTURED!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(capture_all())
