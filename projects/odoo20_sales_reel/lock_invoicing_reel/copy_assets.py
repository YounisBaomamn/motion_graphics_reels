import shutil
from pathlib import Path

SRC_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\screenshots")
DEST_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\lock_invoicing_reel\assets")
DEST_DIR.mkdir(parents=True, exist_ok=True)

files_to_copy = [
    "03_sales_order_form.png",
    "02_sales_orders_list.png",
    "crops/odoo_sales_order_sheet.png",
    "crops/odoo_action_and_status_bar.png",
    "crops/odoo_order_lines_table.png"
]

for rel in files_to_copy:
    src = SRC_DIR / rel
    if src.exists():
        shutil.copy(src, DEST_DIR / src.name)
        print(f"✔ Copied {src.name} to lock_invoicing_reel/assets/")

print("All visual assets organized!")
