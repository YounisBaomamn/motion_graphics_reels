from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 32)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 110)
font_pill = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 30)
font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 44)
font_body = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)
font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 58)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

# 1. Mascot: New Owl
owl = Image.open(r'D:\motion_graphics_reels\assets\images\new_owl.png').convert('RGBA')
mw, mh = 260, 260
owl_resized = owl.resize((mw, mh), Image.Resampling.LANCZOS)
im.paste(owl_resized, ((W - mw) // 2, 180), owl_resized)

# 2. Main Hero Card
cw = 940
ch = 390
cx = (W - cw) // 2
cy = 500

draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=36, fill=(28, 22, 35), outline=(65, 48, 80), width=2)

# Top Pill: "OWL 2 ➔ OWL 3  •  Odoo 20"
p_top_txt = "OWL 2  ➔  OWL 3   •   Odoo 20"
# Or just "OWL 2 ➔ OWL 3"
p_top_w = font_pill.getbbox(p_top_txt)[2]
p_top_box = ((W - p_top_w - 60) // 2, cy + 35, (W + p_top_w + 60) // 2, cy + 95)
draw.rounded_rectangle(p_top_box, radius=30, fill=(45, 25, 60), outline=(147, 51, 234), width=2)
draw.text(((W - p_top_w) // 2, cy + 47), p_top_txt, font=font_pill, fill=(255, 255, 255))

# Center: "this.env" centered, bold Gold or White, with a clean animated red strikethrough!
code_txt = "this.env"
code_bbox = font_code.getbbox(code_txt)
code_w = code_bbox[2] - code_bbox[0]
code_x = (W - code_w) // 2
code_y = cy + 135

draw.text((code_x, code_y), code_txt, font=font_code, fill=(232, 177, 0)) # Gold like LinkedIn

# Red Strikethrough line centered across this.env
line_y = code_y + 80
draw.line([(code_x - 20, line_y), (code_x + code_w + 20, line_y)], fill=(239, 68, 68), width=8)

# Bottom Pill: "From Environment to Plugins"
p_bot_txt = "From Environment to Plugins"
p_bot_w = font_pill.getbbox(p_bot_txt)[2]
p_bot_box = ((W - p_bot_w - 60) // 2, cy + 295, (W + p_bot_w + 60) // 2, cy + 355)
draw.rounded_rectangle(p_bot_box, radius=30, fill=(35, 25, 45), outline=(180, 140, 220), width=1)
draw.text(((W - p_bot_w) // 2, cy + 307), p_bot_txt, font=font_pill, fill=(220, 200, 240))

# 3. Lower Pillar Cards (1, 2, 3) in RTL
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

out_p = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_final_chosen_design.png"
im.save(out_p)
print(f"Chosen design saved to {out_p}")
