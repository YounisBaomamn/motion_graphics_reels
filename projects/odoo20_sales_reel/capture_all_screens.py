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
        await page.goto(login_url, wait_until="networkidle", timeout=45000)
        
        print("[*] Filling login credentials...")
        await page.locator('input#login, input[name="login"]').fill("admin")
        await page.locator('input#password, input[name="password"]').fill("admin")
        await page.locator('button.btn-primary[type="submit"]').click()
        
        # Wait for Odoo backend to load
        print("[*] Waiting for Odoo backend interface...")
        await page.wait_for_timeout(8000)
        print(f"[*] Landed at: {page.url} ({await page.title()})")
        await page.screenshot(path=str(OUTPUT_DIR / "01_dashboard.png"))
        
        # Navigate to Sales App
        sales_url = "https://133443936-20-0-all.runbot300.odoo.com/odoo/sales"
        print(f"[*] Navigating to Sales: {sales_url}...")
        await page.goto(sales_url, wait_until="networkidle", timeout=45000)
        await page.wait_for_timeout(5000)
        await page.screenshot(path=str(OUTPUT_DIR / "02_sales_orders_list.png"))
        print("[*] Saved 02_sales_orders_list.png")
        
        # Open an existing Sales Order (or first row)
        row = page.locator('tr.o_data_row')
        if await row.count() > 0:
            print("[*] Clicking on first Sales Order...")
            await row.first.click()
            await page.wait_for_timeout(4000)
            await page.screenshot(path=str(OUTPUT_DIR / "03_sales_order_form.png"))
            print("[*] Saved 03_sales_order_form.png")
            
            # Check Action menu
            action_btn = page.locator('button.o_cp_action_menus, button[aria-label="Actions"]')
            if await action_btn.count() > 0:
                await action_btn.first.click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path=str(OUTPUT_DIR / "04_sales_order_actions.png"))
                print("[*] Saved 04_sales_order_actions.png")
                # Close menu
                await page.keyboard.press("Escape")
                
        # Now click "New" to create a quotation
        print("[*] Navigating to create New Quotation...")
        await page.goto("https://133443936-20-0-all.runbot300.odoo.com/odoo/sales/new", wait_until="networkidle", timeout=45000)
        await page.wait_for_timeout(4000)
        await page.screenshot(path=str(OUTPUT_DIR / "05_new_quotation_empty.png"))
        print("[*] Saved 05_new_quotation_empty.png")
        
        # Add a section / line
        # Check if customer selector exists
        partner_input = page.locator('div[name="partner_id"] input')
        if await partner_input.count() > 0:
            await partner_input.fill("Deco Addict")
            await page.wait_for_timeout(1000)
            await page.keyboard.press("Enter")
            await page.wait_for_timeout(1000)
            
        # Add a line: "Add a product" or "Add a section"
        add_product_btn = page.locator('td.o_field_x2many_list_row_add a, a:has-text("Add a product")')
        if await add_product_btn.count() > 0:
            print("[*] Clicking Add a product...")
            await add_product_btn.first.click()
            await page.wait_for_timeout(2000)
            
            # Fill in description only!
            desc_input = page.locator('textarea[name="name"], div[name="name"] input, input[placeholder="Type a description"]')
            if await desc_input.count() > 0:
                await desc_input.first.fill("استشارات فنية وتطوير سحابي عاجل (بدون كود منتج)")
                await page.wait_for_timeout(1000)
                
            # Fill price_unit
            price_input = page.locator('div[name="price_unit"] input, input[name="price_unit"]')
            if await price_input.count() > 0:
                await price_input.first.fill("2500")
                await page.wait_for_timeout(1000)
                
            await page.screenshot(path=str(OUTPUT_DIR / "06_description_only_line.png"))
            print("[*] Saved 06_description_only_line.png")
            
        # Let's save the quote
        save_btn = page.locator('button.o_form_button_save')
        if await save_btn.count() > 0:
            await save_btn.click()
            await page.wait_for_timeout(3000)
            
        # Confirm Quotation to make it Sales Order
        confirm_btn = page.locator('button[name="action_confirm"]')
        if await confirm_btn.count() > 0:
            print("[*] Confirming quotation...")
            await confirm_btn.click()
            await page.wait_for_timeout(4000)
            await page.screenshot(path=str(OUTPUT_DIR / "07_confirmed_sales_order.png"))
            print("[*] Saved 07_confirmed_sales_order.png")
            
            # Look for "Mark as Fully Invoiced" or "Lock" in buttons or Action menu
            action_btn = page.locator('button.o_cp_action_menus, button[aria-label="Actions"]')
            if await action_btn.count() > 0:
                await action_btn.first.click()
                await page.wait_for_timeout(1000)
                await page.screenshot(path=str(OUTPUT_DIR / "08_confirmed_actions_menu.png"))
                print("[*] Saved 08_confirmed_actions_menu.png")
                
        print("\n🎉 Screenshots capture completed successfully!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(capture_all())
