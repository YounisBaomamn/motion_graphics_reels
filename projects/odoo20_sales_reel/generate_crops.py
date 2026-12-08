from PIL import Image
from pathlib import Path

DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_sales_reel\screenshots")
CROPS_DIR = DIR / "crops"
CROPS_DIR.mkdir(parents=True, exist_ok=True)

# 03_sales_order_form.png is 3840 x 2160
so_img = Image.open(DIR / "03_sales_order_form.png")
w, h = so_img.size

# 1. Main Sheet Card (Center area containing the actual document)
# Usually between x=600 to 3240, y=140 to 1900
sheet = so_img.crop((400, 140, 3440, 1920))
sheet.save(CROPS_DIR / "odoo_sales_order_sheet.png")

# 2. Action & Status Bar
# Top bar of the sheet: buttons on the left, status bar on the right
action_bar = so_img.crop((400, 140, 3440, 340))
action_bar.save(CROPS_DIR / "odoo_action_and_status_bar.png")

# 3. Order Lines Table
# Lines table is usually around y=700 to 1400
lines_table = so_img.crop((500, 720, 3340, 1420))
lines_table.save(CROPS_DIR / "odoo_order_lines_table.png")

# 4. Sales Orders List View (02_sales_orders_list.png)
list_img = Image.open(DIR / "02_sales_orders_list.png")
list_crop = list_img.crop((200, 140, 3640, 1600))
list_crop.save(CROPS_DIR / "odoo_sales_orders_list_crop.png")

print("✔ All high-res cropped components generated in screenshots/crops/!")
