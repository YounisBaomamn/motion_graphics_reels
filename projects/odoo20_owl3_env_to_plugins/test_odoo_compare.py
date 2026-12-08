from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 38)

im = Image.new('RGB', (800, 400), (28, 22, 35))
draw = ImageDraw.Draw(im)

# Method A: Draw separate words from right to left manually
# Right margin: 750
right_edge = 750
ar_part = get_display(arabic_reshaper.reshape("تحديث تقني في"))
ar_bbox = font_subtitle.getbbox(ar_part)
ar_w = ar_bbox[2] - ar_bbox[0]

# Draw Arabic part
ar_x = right_edge - ar_w
draw.text((ar_x, 60), ar_part, font=font_subtitle, fill=(232, 177, 0))

# Next to the left of "في": Draw "Odoo"
odoo_bbox = font_subtitle.getbbox("Odoo")
odoo_w = odoo_bbox[2] - odoo_bbox[0]
odoo_x = ar_x - 12 - odoo_w
draw.text((odoo_x, 60), "Odoo", font=font_subtitle, fill=(232, 177, 0))

# Next to the left of "Odoo": Draw "20"
num_bbox = font_subtitle.getbbox("20")
num_w = num_bbox[2] - num_bbox[0]
num_x = odoo_x - 10 - num_w
draw.text((num_x, 60), "20", font=font_subtitle, fill=(232, 177, 0))

# Method B: What was there before (for comparison)
old_str = get_display(arabic_reshaper.reshape("تحديث تقني في Odoo 20"))
old_w = font_subtitle.getbbox(old_str)[2]
draw.text((right_edge - old_w, 160), old_str, font=font_subtitle, fill=(255, 100, 100))

# Label descriptions
draw.text((50, 65), "NEW (Correct):", font=font_subtitle, fill=(16, 185, 129))
draw.text((50, 165), "OLD (Before):", font=font_subtitle, fill=(255, 100, 100))

im.save(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_odoo_compare.png')
print("Comparison saved successfully")
