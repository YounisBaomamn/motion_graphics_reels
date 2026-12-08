from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 44)
font_body = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)
font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 34)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 104)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 36)
font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 58)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

owl = Image.open(r'D:\motion_graphics_reels\assets\images\new_owl.png').convert('RGBA')
mw, mh = 260, 260
owl_resized = owl.resize((mw, mh), Image.Resampling.LANCZOS)
im.paste(owl_resized, ((W - mw) // 2, 180), owl_resized)

# Hero Card
card_w = 940
card_h = 360
cx = (W - card_w) // 2
cy = 500
draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=36, fill=(28, 22, 35), outline=(55, 42, 68), width=2)

card_right = cx + card_w - 60

lbl = get_display(arabic_reshaper.reshape('تحديث تقني في Odoo 20'))
lbl_bbox = font_subtitle.getbbox(lbl)
lbl_w = lbl_bbox[2] - lbl_bbox[0]
draw.text((card_right - lbl_w, cy + 45), lbl, font=font_subtitle, fill=(232, 177, 0))

code_txt = 'this.env'
draw.text((cx + 60, cy + 115), code_txt, font=font_code, fill=(255, 255, 255))
draw.line([(cx + 55, cy + 190), (cx + 55 + 500, cy + 190)], fill=(239, 68, 68), width=14)

bx_rm = cx + card_w - 290
by_rm = cy + 125
draw.rounded_rectangle([bx_rm, by_rm, bx_rm + 230, by_rm + 90], radius=20, fill=(239, 68, 68))
rm_bbox = font_badge.getbbox('REMOVED')
rm_w = rm_bbox[2] - rm_bbox[0]
rm_h = rm_bbox[3] - rm_bbox[1]
draw.text((bx_rm + (230 - rm_w) // 2, by_rm + (90 - rm_h) // 2 - 4), 'REMOVED', font=font_badge, fill=(255, 255, 255))

# Bottom text: RTL Right-Aligned
b_text = get_display(arabic_reshaper.reshape('الانتقال من Environment إلى Plugins بالكامل'))
b_bbox = font_subtitle.getbbox(b_text)
b_w = b_bbox[2] - b_bbox[0]
draw.text((card_right - b_w, cy + 270), b_text, font=font_subtitle, fill=(16, 185, 129))

# 3 Lower Cards in Pure RTL:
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
    
    # Circle on the RIGHT side of the card!
    cir_d = 90
    cir_x = c_x + cw - 40 - cir_d
    cir_y = c_y + (ch - cir_d) // 2
    draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=clr)
    
    # Number centered in circle
    draw.text((cir_x + cir_d // 2, cir_y + cir_d // 2 - 2), num, font=font_hero, fill=(255, 255, 255), anchor='mm')
    
    # Texts starting right before the circle and aligned to the right!
    text_right_edge = cir_x - 35
    h1_ar = get_display(arabic_reshaper.reshape(h1))
    h2_ar = get_display(arabic_reshaper.reshape(h2))
    
    h1_bbox = font_title.getbbox(h1_ar)
    h1_w = h1_bbox[2] - h1_bbox[0]
    
    h2_bbox = font_body.getbbox(h2_ar)
    h2_w = h2_bbox[2] - h2_bbox[0]
    
    draw.text((text_right_edge - h1_w, c_y + 36), h1_ar, font=font_title, fill=(255, 255, 255))
    draw.text((text_right_edge - h2_w, c_y + 104), h2_ar, font=font_body, fill=(180, 170, 195))

im.save(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_rtl_layout.png')
print('RTL layout test saved successfully!')
