import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUTPUT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\screenshots")

async def capture_details():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=2,
        )
        page = await context.new_page()
        
        login_url = "https://133443936-20-0-all.runbot300.odoo.com/web/login?redirect=%2Fodoo%3F"
        await page.goto(login_url, wait_until="domcontentloaded", timeout=45000)
        await page.locator('input#login, input[name="login"]').fill("admin")
        await page.locator('input#password, input[name="password"]').fill("admin")
        await page.locator('button.btn-primary[type="submit"]').click()
        await page.wait_for_selector('a.o_app, div.o_apps, nav.o_main_navbar', timeout=30000)
        
        # 1. Enable Margins in Settings if possible
        print("[*] Navigating to Settings...")
        await page.goto("https://133443936-20-0-all.runbot300.odoo.com/odoo/settings?module=sale", wait_until="domcontentloaded")
        await page.wait_for_timeout(4000)
        
        # Check if margin checkbox exists
        margin_cb = page.locator('input#group_margin, input[name="group_margin"]')
        if await margin_cb.count() > 0:
            if not await margin_cb.is_checked():
                print("[*] Enabling Margins in settings...")
                await margin_cb.check()
                save_btn = page.locator('button.o_form_button_save, button:has-text("Save")')
                if await save_btn.count() > 0:
                    await save_btn.first.click()
                    await page.wait_for_timeout(6000)
                    print("[*] Settings saved.")
        await page.screenshot(path=str(OUTPUT_DIR / "06_sales_settings_margins.png"))
        print("[*] Saved 06_sales_settings_margins.png")
        
        # 2. Go to Sales -> New Quotation
        print("[*] Going to Sales -> New...")
        await page.goto("https://133443936-20-0-all.runbot300.odoo.com/odoo/sales", wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)
        
        new_btn = page.locator('button.o_list_button_add, button:has-text("New")')
        await new_btn.first.click()
        await page.wait_for_timeout(3000)
        
        # Fill Partner
        p_inp = page.locator('div[name="partner_id"] input')
        if await p_inp.count() > 0:
            await p_inp.fill("Azure Interior")
            await page.wait_for_timeout(800)
            await page.keyboard.press("Enter")
            await page.wait_for_timeout(800)
            
        # Add Line
        add_l = page.locator('td.o_field_x2many_list_row_add a, a:has-text("Add a product")')
        if await add_l.count() > 0:
            await add_l.first.click()
            await page.wait_for_timeout(1500)
            
            # Fill description ONLY (no product selected!)
            desc = page.locator('textarea[name="name"], div[name="name"] input')
            if await desc.count() > 0:
                await desc.first.fill("استشارات معمارية وتطوير سحابي Odoo 20 (بند مباشر بدون منتج)")
                await page.wait_for_timeout(500)
                
            price = page.locator('div[name="price_unit"] input, input[name="price_unit"]')
            if await price.count() > 0:
                await price.first.fill("4500")
                await page.wait_for_timeout(500)
                
            # Click outside line to trigger compute/save
            await page.locator('h1, div.o_form_sheet').first.click()
            await page.wait_for_timeout(2000)
            
            await page.screenshot(path=str(OUTPUT_DIR / "07_quotation_with_description_line.png"))
            print("[*] Saved 07_quotation_with_description_line.png")
            
        # Confirm quotation to create Sales Order
        conf = page.locator('button[name="action_confirm"]')
        if await conf.count() > 0:
            await conf.click()
            await page.wait_for_timeout(4000)
            await page.screenshot(path=str(OUTPUT_DIR / "08_confirmed_order_full.png"))
            print("[*] Saved 08_confirmed_order_full.png")
            
            # Click Action menu
            act = page.locator('button.o_cp_action_menus, button[aria-label="Actions"]')
            if await act.count() > 0:
                await act.first.click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path=str(OUTPUT_DIR / "09_actions_menu_open.png"))
                print("[*] Saved 09_actions_menu_open.png")
                
        print("\n🎉 Extra detailed screenshots saved!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(capture_details())
