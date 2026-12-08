import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 32)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 96)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 30)
font_pill = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 30)
font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 44)
font_body = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)
font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 58)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

# 1. Owl Mascot
owl = Image.open(r'D:\motion_graphics_reels\assets\images\new_owl.png').convert('RGBA')
mw, mh = 260, 260
owl_resized = owl.resize((mw, mh), Image.Resampling.LANCZOS)
im.paste(owl_resized, ((W - mw) // 2, 180), owl_resized)

# 2. Hero Card
cw = 940
ch = 380
cx = (W - cw) // 2
cy = 500

draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=36, fill=(28, 22, 35), outline=(65, 48, 80), width=2)
card_right = cx + cw - 50

# Top Subtitle: "تحديث تقني في" + Badge [Odoo 20]
ar_txt = get_display(arabic_reshaper.reshape("تحديث تقني في"))
ar_bbox = font_subtitle.getbbox(ar_txt)
ar_w = ar_bbox[2] - ar_bbox[0]

badge_w = 175
badge_h = 48
badge_x = card_right - badge_w
badge_y = cy + 38

draw.rounded_rectangle([badge_x, badge_y, badge_x + badge_w, badge_y + badge_h], radius=14, fill=(45, 35, 15), outline=(232, 177, 0), width=2)
odoo_bbox = font_pill.getbbox("Odoo 20")
ow = odoo_bbox[2] - odoo_bbox[0]
oh = odoo_bbox[3] - odoo_bbox[1]
draw.text((badge_x + (badge_w - ow) // 2, badge_y + (badge_h - oh) // 2 - 2), "Odoo 20", font=font_pill, fill=(232, 177, 0))

draw.text((badge_x - 18 - ar_w, cy + 42), ar_txt, font=font_subtitle, fill=(220, 210, 230))

# Main Title: this.env + Red Strike + Glassmorphic "ملغي تماماً" Pill
code_x = cx + 55
code_y = cy + 120
draw.text((code_x, code_y), "this.env", font=font_code, fill=(255, 255, 255))

code_w = font_code.getbbox("this.env")[2]
line_y = code_y + 70
draw.line([(code_x - 10, line_y), (code_x + code_w + 15, line_y)], fill=(239, 68, 68), width=7)

pill_w = 260
pill_h = 76
pill_x = cx + cw - 50 - pill_w
pill_y = cy + 140

draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=38, fill=(45, 18, 24), outline=(239, 68, 68), width=2)

ix = pill_x + 32
iy = pill_y + pill_h // 2
isize = 10
draw.line([(ix - isize, iy - isize), (ix + isize, iy + isize)], fill=(239, 68, 68), width=3)
draw.line([(ix - isize, iy + isize), (ix + isize, iy - isize)], fill=(239, 68, 68), width=3)

m_txt = get_display(arabic_reshaper.reshape("ملغي تماماً"))
m_bbox = font_badge.getbbox(m_txt)
mw = m_bbox[2] - m_bbox[0]
draw.text((pill_x + 60 + (pill_w - 75 - mw) // 2, pill_y + 17), m_txt, font=font_badge, fill=(255, 140, 140))

# Bottom Row: Clean, centered, luxury pill: "From Environment ➔ Plugins"
bot_y = cy + 270
env_bbox = font_pill.getbbox("From Environment")
ew = env_bbox[2] - env_bbox[0]
plug_bbox = font_pill.getbbox("Plugins")
pw = plug_bbox[2] - plug_bbox[0]

bot_pill_w = ew + 70 + pw + 50
bot_pill_h = 58
bot_pill_x = cx + (cw - bot_pill_w) // 2

draw.rounded_rectangle([bot_pill_x, bot_y, bot_pill_x + bot_pill_w, bot_y + bot_pill_h], radius=29, fill=(18, 38, 30), outline=(16, 185, 129), width=2)

draw.text((bot_pill_x + 25, bot_y + 11), "From Environment", font=font_pill, fill=(200, 240, 225))

arr_x = bot_pill_x + 25 + ew + 15
arr_y = bot_y + bot_pill_h // 2
draw.line([(arr_x, arr_y), (arr_x + 30, arr_y)], fill=(16, 185, 129), width=3)
draw.polygon([(arr_x + 32, arr_y), (arr_x + 22, arr_y - 6), (arr_x + 22, arr_y + 6)], fill=(16, 185, 129))

draw.text((arr_x + 40, bot_y + 11), "Plugins", font=font_pill, fill=(16, 185, 129))

# 3. Lower Pillar Cards (RTL)
cards_y = 960
cards = [
    ("1", "بدون بيانات خفية", "وداعا لتمرير البيانات العشوائي عبر الشجرة", (113, 75, 103)),
    ("2", "نظام Plugins", "كل ميزة بملف Plugin مستقل ومحكم", (16, 185, 129)),
    ("3", "نظيف و Type-Safe", "كود منظم وسهل الاختبار والصيانة للمستقبل", (232, 177, 0)),
]

for i, (num, h1, h2, clr) in enumerate(cards):
    c_x = (W - cw) // 2
    c_y = cards_y + i * (180 + 45)
    draw.rounded_rectangle([c_x, c_y, c_x + cw, c_y + 180], radius=28, fill=(28, 22, 35), outline=(55, 42, 68), width=2)
    
    # Circle on the RIGHT
    cir_d = 90
    cir_x = c_x + cw - 40 - cir_d
    cir_y = c_y + (180 - cir_d) // 2
    draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=clr)
    draw.text((cir_x + cir_d // 2, cir_y + cir_d // 2 - 2), num, font=font_hero, fill=(255, 255, 255), anchor="mm")
    
    # Texts aligned to the right
    text_right_edge = cir_x - 35
    h1_ar = get_display(arabic_reshaper.reshape(h1))
    h2_ar = get_display(arabic_reshaper.reshape(h2))
    
    h1_w = font_title.getbbox(h1_ar)[2]
    h2_w = font_body.getbbox(h2_ar)[2]
    
    draw.text((text_right_edge - h1_w, c_y + 36), h1_ar, font=font_title, fill=(255, 255, 255))
    draw.text((text_right_edge - h2_w, c_y + 104), h2_ar, font=font_body, fill=(180, 170, 195))

out_p = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_full_scene0_luxury.png"
im.save(out_p)
print(f"Full Scene 0 saved to {out_p}")
