from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 58)
font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 44)
font_body = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 36)
font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 34)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

# 1. Mascot: centered at top with no box
owl = Image.open(r'D:\motion_graphics_reels\assets\images\owl_final_clean.png').convert('RGBA')
mw = 280
mh = int(mw * (owl.height / owl.width))
owl_resized = owl.resize((mw, mh), Image.Resampling.LANCZOS)
mx = (W - mw) // 2
my = 180
im.paste(owl_resized, (mx, my), owl_resized)

# 2. Main Hero Box
card_w = 940
card_h = 360
cx = (W - card_w) // 2
cy = 500

draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=36, fill=(28, 22, 35), outline=(55, 42, 68), width=2)

# Top subtitle in card
lbl = get_display(arabic_reshaper.reshape('تحديث تقني في Odoo 20'))
draw.text((cx + 60, cy + 45), lbl, font=font_subtitle, fill=(232, 177, 0))

# Code text: this.env
code_txt = 'this.env'
draw.text((cx + 60, cy + 115), code_txt, font=ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 104), fill=(255, 255, 255))

# Strikethrough line
draw.line([(cx + 55, cy + 190), (cx + 55 + 500, cy + 190)], fill=(239, 68, 68), width=14)

# REMOVED Badge: perfectly sized & positioned
bx = cx + card_w - 290
by = cy + 125
draw.rounded_rectangle([bx, by, bx + 230, by + 90], radius=20, fill=(239, 68, 68))
rm_bbox = font_badge.getbbox('REMOVED')
rm_w = rm_bbox[2] - rm_bbox[0]
rm_h = rm_bbox[3] - rm_bbox[1]
draw.text((bx + (230 - rm_w) // 2, by + (90 - rm_h) // 2 - 4), 'REMOVED', font=font_badge, fill=(255, 255, 255))

# Bottom highlight text
b_text = get_display(arabic_reshaper.reshape('الانتقال من Environment إلى Plugins بالكامل'))
draw.text((cx + 60, cy + 270), b_text, font=font_subtitle, fill=(16, 185, 129))

# 3. Lower Cards: 3 items with spacious padding & perfectly centered numbers
cards_y = 960
cards = [
    ('1', 'بدون بيانات خفية', 'وداعا لتمرير البيانات العشوائي عبر الشجرة', (113, 75, 103)),
    ('2', 'نظام Plugins', 'كل ميزة بملف Plugin مستقل ومحكم', (16, 185, 129)),
    ('3', 'Type-Safe ونظيف', 'كود منظم وسهل الاختبار والصيانة للمستقبل', (232, 177, 0)),
]

cw = 940
ch = 180
gap = 45

for i, (num, h1, h2, clr) in enumerate(cards):
    c_x = (W - cw) // 2
    c_y = cards_y + i * (ch + gap)
    draw.rounded_rectangle([c_x, c_y, c_x + cw, c_y + ch], radius=28, fill=(28, 22, 35), outline=(55, 42, 68), width=2)
    
    # Circle
    cir_d = 90
    cir_x = c_x + 40
    cir_y = c_y + (ch - cir_d) // 2
    draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=clr)
    
    # Center number in circle
    n_bb = font_hero.getbbox(num)
    nw = n_bb[2] - n_bb[0]
    nh = n_bb[3] - n_bb[1]
    draw.text((cir_x + (cir_d - nw) // 2, cir_y + (cir_d - nh) // 2 - 6), num, font=font_hero, fill=(255, 255, 255))
    
    # Text lines with clear breathing room
    tx = cir_x + cir_d + 35
    h1_ar = get_display(arabic_reshaper.reshape(h1))
    h2_ar = get_display(arabic_reshaper.reshape(h2))
    draw.text((tx, c_y + 36), h1_ar, font=font_title, fill=(255, 255, 255))
    draw.text((tx, c_y + 104), h2_ar, font=font_body, fill=(180, 170, 195))

im.save(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_redesign_s0.png')
print('Redesign test saved successfully!')
