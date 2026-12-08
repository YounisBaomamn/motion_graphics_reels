from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from pathlib import Path

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

def draw_rounded_rect(draw, bbox, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=outline, width=width)

def draw_instagram_icon(draw: ImageDraw.Draw, x: int, y: int, size: int = 40, color=(225, 48, 108)):
    r = int(size * 0.28)
    w = max(2, int(size * 0.08))
    draw.rounded_rectangle([x, y, x + size, y + size], radius=r, outline=color, width=w)
    cx, cy = x + size // 2, y + size // 2
    lens_r = int(size * 0.24)
    draw.ellipse([cx - lens_r, cy - lens_r, cx + lens_r, cy + lens_r], outline=color, width=w)
    dot_r = max(2, int(size * 0.06))
    dot_x = x + int(size * 0.74)
    dot_y = y + int(size * 0.26)
    draw.ellipse([dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r], fill=color)

W, H = 1080, 1920
im = Image.new("RGB", (W, H), (15, 12, 22))
draw = ImageDraw.Draw(im)

owl_p = Path(r"D:\motion_graphics_reels\assets\images\new_owl.png")
owl_img = Image.open(str(owl_p)).convert("RGBA") if owl_p.exists() else None

font_hero = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 58)
font_subtitle = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 32)
font_bullet = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
font_ig = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 38)
font_cta_follow = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 28)

cw = 920
ch = 1080
cx = (W - cw) // 2
cy = 360

# Outer Card
draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=36, fill=(24, 20, 32), outline=(147, 51, 234), width=3)

# Mascot
if owl_img:
    mw = 180
    mh = int(mw * (owl_img.height / owl_img.width))
    resized = owl_img.resize((mw, mh), Image.Resampling.LANCZOS)
    im.paste(resized, (cx + (cw - mw) // 2, cy + 50), resized)

# Title Centered
t1 = shape_ar("جاهز لتطوير Odoo 20؟")
draw.text((W // 2, cy + 270), t1, font=font_hero, fill=(255, 255, 255), anchor="mm")

# Subtitle Centered
t2 = shape_ar("احفظ هذا الدليل التقني كمرجع لك ولتيمك")
draw.text((W // 2, cy + 345), t2, font=font_subtitle, fill=(245, 158, 11), anchor="mm")

# Summary Bullets
bullets = [
    ("وداعاً لمتغير this.env والدوال القديمة", (239, 68, 68)),
    ("أهلاً بنظام Plugins الصريح والمباشر", (52, 211, 153)),
    ("كود منظم بالكامل و Type-Safe للمستقبل", (147, 51, 234))
]

bullet_y = cy + 440
b_gap = 90
for text, clr in bullets:
    bw = cw - 120
    bh = 70
    bx = cx + 60
    draw_rounded_rect(draw, (bx, bullet_y, bx + bw, bullet_y + bh), radius=20, fill=(35, 28, 45), outline=(55, 45, 70), width=1)
    draw_rounded_rect(draw, (bx + 8, bullet_y + 14, bx + 16, bullet_y + bh - 14), radius=4, fill=clr)
    sh_b = shape_ar(text)
    draw.text((W // 2, bullet_y + bh // 2), sh_b, font=font_bullet, fill=(245, 245, 250), anchor="mm")
    bullet_y += b_gap

# NEW: Instagram Account Box (Rich card with icon, handle, and follow button)
ig_card_w = cw - 120
ig_card_h = 210
ig_card_x = cx + 60
ig_card_y = cy + 770

# Card background with subtle neon pink/purple gradient look
draw_rounded_rect(draw, (ig_card_x, ig_card_y, ig_card_x + ig_card_w, ig_card_y + ig_card_h), 
                  radius=28, fill=(32, 22, 42), outline=(225, 48, 108), width=2)

# Instagram pill inside
ig_text = "@younisobed82"
tbb = font_ig.getbbox(ig_text)
tw = tbb[2] - tbb[0]

icon_sz = 52
gap = 18
total_ig_w = icon_sz + gap + tw
start_ig_x = (W - total_ig_w) // 2
icon_y = ig_card_y + 36

# Draw glowing icon + handle
draw_instagram_icon(draw, start_ig_x, icon_y, size=icon_sz, color=(225, 48, 108))
draw.text((start_ig_x + icon_sz + gap, icon_y + icon_sz // 2), ig_text, font=font_ig, fill=(255, 255, 255), anchor="lm")

# Action pill button: "تابعني على انستقرام للمزيد"
sub_btn_w = 440
sub_btn_h = 56
sub_btn_x = (W - sub_btn_w) // 2
sub_btn_y = ig_card_y + 120
draw_rounded_rect(draw, (sub_btn_x, sub_btn_y, sub_btn_x + sub_btn_w, sub_btn_y + sub_btn_h),
                  radius=18, fill=(225, 48, 108))
draw.text((W // 2, sub_btn_y + sub_btn_h // 2), shape_ar("تابع الحساب للمزيد من الشروحات"), font=font_cta_follow, fill=(255, 255, 255), anchor="mm")

out_test = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames\test_scene4_instagram_v2.png"
im.save(out_test)
print("Saved Instagram v2:", out_test)
