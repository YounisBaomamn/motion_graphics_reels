from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 34)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 104)
font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 58)
font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 44)

W, H = 1080, 700
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

card_w = 940
card_h = 360
cx = (W - card_w) // 2
cy = 80

draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=36, fill=(28, 22, 35), outline=(55, 42, 68), width=2)

# 1. Top Subtitle: Right-to-Left "تحديث تقني في Odoo 20" (Odoo then 20)
right_edge = cx + card_w - 60
ar_part = get_display(arabic_reshaper.reshape("تحديث تقني في"))
ar_bbox = font_subtitle.getbbox(ar_part)
ar_w = ar_bbox[2] - ar_bbox[0]

ar_x = right_edge - ar_w
draw.text((ar_x, cy + 45), ar_part, font=font_subtitle, fill=(232, 177, 0))

odoo_bbox = font_subtitle.getbbox("Odoo")
odoo_w = odoo_bbox[2] - odoo_bbox[0]
odoo_x = ar_x - 12 - odoo_w
draw.text((odoo_x, cy + 45), "Odoo", font=font_subtitle, fill=(232, 177, 0))

num_bbox = font_subtitle.getbbox("20")
num_w = num_bbox[2] - num_bbox[0]
num_x = odoo_x - 10 - num_w
draw.text((num_x, cy + 45), "20", font=font_subtitle, fill=(232, 177, 0))

# 2. Main Title: this.env Removed (Option 1: Clean typography, no ugly red box)
draw.text((cx + 60, cy + 120), "this.env", font=font_code, fill=(232, 177, 0))
draw.text((cx + 560, cy + 130), "Removed", font=font_hero, fill=(255, 255, 255))

# 3. Bottom line: "الانتقال من Environment إلى Plugins بالكامل"
# Let's also verify that in bottom line: "Environment" comes first, then "Plugins"!
# In reading right to left:
# "الانتقال من" -> "Environment" -> "إلى" -> "Plugins" -> "بالكامل"
b_ar1 = get_display(arabic_reshaper.reshape("الانتقال من"))
b_env = "Environment"
b_ar2 = get_display(arabic_reshaper.reshape("إلى"))
b_plug = "Plugins"
b_ar3 = get_display(arabic_reshaper.reshape("بالكامل"))

# Let's calculate total width to right-align cleanly
w_ar1 = font_subtitle.getbbox(b_ar1)[2]
w_env = font_subtitle.getbbox(b_env)[2]
w_ar2 = font_subtitle.getbbox(b_ar2)[2]
w_plug = font_subtitle.getbbox(b_plug)[2]
w_ar3 = font_subtitle.getbbox(b_ar3)[2]
gap = 12

tot_w = w_ar1 + gap + w_env + gap + w_ar2 + gap + w_plug + gap + w_ar3

cur_x = right_edge - w_ar1
draw.text((cur_x, cy + 265), b_ar1, font=font_subtitle, fill=(16, 185, 129))

cur_x -= (gap + w_env)
draw.text((cur_x, cy + 265), b_env, font=font_subtitle, fill=(16, 185, 129))

cur_x -= (gap + w_ar2)
draw.text((cur_x, cy + 265), b_ar2, font=font_subtitle, fill=(16, 185, 129))

cur_x -= (gap + w_plug)
draw.text((cur_x, cy + 265), b_plug, font=font_subtitle, fill=(16, 185, 129))

cur_x -= (gap + w_ar3)
draw.text((cur_x, cy + 265), b_ar3, font=font_subtitle, fill=(16, 185, 129))

im.save(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_clean_hero_preview.png')
print("Clean hero preview saved")
