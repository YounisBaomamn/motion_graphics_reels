from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from pathlib import Path

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

def draw_rounded_rect(draw, bbox, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=outline, width=width)

W, H = 1080, 1920
im = Image.new("RGB", (W, H), (15, 12, 22))
draw = ImageDraw.Draw(im)

owl_p = Path(r"D:\motion_graphics_reels\assets\images\new_owl.png")
owl_img = Image.open(str(owl_p)).convert("RGBA") if owl_p.exists() else None

font_hero = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 58)
font_subtitle = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 32)
font_bullet = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
font_author_name = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 36)
font_author_role = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 25)
font_btn = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 28)

cw = 920
ch = 1140
cx = (W - cw) // 2
cy = 340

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

# Summary Bullets (Neat, clean, perfectly bounded)
bullets = [
    ("وداعاً لمتغير this.env والدوال القديمة", (239, 68, 68)),
    ("أهلاً بنظام Plugins الصريح والمباشر", (52, 211, 153)),
    ("كود منظم بالكامل و Type-Safe للمستقبل", (147, 51, 234))
]

bullet_y = cy + 440
b_gap = 90
for text, clr in bullets:
    # Pill box for each bullet to look like a premium feature badge
    bw = cw - 120
    bh = 70
    bx = cx + 60
    draw_rounded_rect(draw, (bx, bullet_y, bx + bw, bullet_y + bh), radius=20, fill=(35, 28, 45), outline=(55, 45, 70), width=1)
    
    # Left accent indicator
    draw_rounded_rect(draw, (bx + 8, bullet_y + 12, bx + 16, bullet_y + bh - 12), radius=4, fill=clr)
    
    # Text Centered inside pill
    sh_b = shape_ar(text)
    draw.text((W // 2, bullet_y + bh // 2), sh_b, font=font_bullet, fill=(245, 245, 250), anchor="mm")
    bullet_y += b_gap

# Author Profile Card
ac_w = cw - 100
ac_h = 240
ac_x = cx + 50
ac_y = cy + 780
draw_rounded_rect(draw, (ac_x, ac_y, ac_x + ac_w, ac_y + ac_h), radius=28, fill=(32, 25, 42), outline=(70, 55, 90), width=2)

# Author Name Centered
draw.text((W // 2, ac_y + 45), shape_ar("المهندس يونس | Younis"), font=font_author_name, fill=(255, 255, 255), anchor="mm")
# Author Role Centered
draw.text((W // 2, ac_y + 95), shape_ar("خبير ومطور Odoo معتمد"), font=font_author_role, fill=(216, 180, 254), anchor="mm")

# Follow Button Centered
btn_w = 400
btn_h = 62
btn_x = (W - btn_w) // 2
btn_y = ac_y + 145
draw_rounded_rect(draw, (btn_x, btn_y, btn_x + btn_w, btn_y + btn_h), radius=20, fill=(34, 197, 94))
draw.text((btn_x + btn_w // 2, btn_y + btn_h // 2), shape_ar("متابعة للمزيد"), font=font_btn, fill=(10, 30, 20), anchor="mm")

out_test = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames\test_scene4_redesign.png"
im.save(out_test)
print("Saved redesigned Scene 4:", out_test)
