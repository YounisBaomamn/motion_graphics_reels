from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 58)
font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 44)
font_body = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 32)
font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 34)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 96)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

def shape(t):
    return get_display(arabic_reshaper.reshape(t))

# Title
head_t = shape("خيارات تصميم بطاقة this.env البديلة")
draw.text(((W - font_title.getbbox(head_t)[2]) // 2, 80), head_t, font=font_title, fill=(255, 255, 255))

cw = 960
ch = 340
cx = (W - cw) // 2

# OPTION 1: Clean text like LinkedIn (Gold `this.env` + sleek `Removed` text, no box)
y1 = 180
draw.rounded_rectangle([cx, y1, cx + cw, y1 + ch], radius=32, fill=(28, 22, 35), outline=(55, 42, 68), width=2)
# Tag for Option 1
op1_tag = shape("الخيار 1: خط أنيق ومباشر (نفس لينكدإن - بدون صندوق)")
draw.text((cx + cw - 40 - font_body.getbbox(op1_tag)[2], y1 + 25), op1_tag, font=font_body, fill=(232, 177, 0))

draw.text((cx + 50, y1 + 100), "this.env", font=font_code, fill=(232, 177, 0)) # Gold code
draw.text((cx + 510, y1 + 110), "Removed", font=font_hero, fill=(255, 255, 255)) # Sleek white Removed

b1 = shape("الانتقال من Environment إلى Plugins بالكامل")
b1_w = font_subtitle.getbbox(b1)[2]
draw.text((cx + cw - 50 - b1_w, y1 + 250), b1, font=font_subtitle, fill=(16, 185, 129))


# OPTION 2: Subtle Modern Pill (Glassmorphic Red with border, not a heavy block)
y2 = 580
draw.rounded_rectangle([cx, y2, cx + cw, y2 + ch], radius=32, fill=(28, 22, 35), outline=(55, 42, 68), width=2)
op2_tag = shape("الخيار 2: بادج زجاجي ناعم وأنيق مع خط شطب نحيف")
draw.text((cx + cw - 40 - font_body.getbbox(op2_tag)[2], y2 + 25), op2_tag, font=font_body, fill=(232, 177, 0))

draw.text((cx + 50, y2 + 105), "this.env", font=font_code, fill=(255, 255, 255))
# thin strike line
draw.line([(cx + 45, y2 + 175), (cx + 460, y2 + 175)], fill=(239, 68, 68), width=6)

# Pill: semi-transparent with red outline
px = cx + cw - 320
py = y2 + 120
draw.rounded_rectangle([px, py, px + 260, py + 75], radius=38, fill=(48, 22, 28), outline=(239, 68, 68), width=2)
pill_txt = shape("✕ ملغي تماماً")
pt_w = font_badge.getbbox(pill_txt)[2]
draw.text((px + (260 - pt_w) // 2, py + 16), pill_txt, font=font_badge, fill=(255, 120, 120))

draw.text((cx + cw - 50 - b1_w, y2 + 250), b1, font=font_subtitle, fill=(16, 185, 129))


# OPTION 3: Direct Arabic Title ("حذف this.env نهائياً")
y3 = 980
draw.rounded_rectangle([cx, y3, cx + cw, y3 + ch], radius=32, fill=(28, 22, 35), outline=(55, 42, 68), width=2)
op3_tag = shape("الخيار 3: عربي مباشر (وداعاً لـ this.env)")
draw.text((cx + cw - 40 - font_body.getbbox(op3_tag)[2], y3 + 25), op3_tag, font=font_body, fill=(232, 177, 0))

t3 = shape("وداعاً لـ")
draw.text((cx + cw - 60 - font_hero.getbbox(t3)[2], y3 + 110), t3, font=font_hero, fill=(255, 100, 100))
draw.text((cx + 120, y3 + 105), "this.env", font=font_code, fill=(232, 177, 0))

draw.text((cx + cw - 50 - b1_w, y3 + 250), b1, font=font_subtitle, fill=(16, 185, 129))


# OPTION 4: Clean Badge "DEPRECATED / REMOVED" in purple/slate minimal style
y4 = 1380
draw.rounded_rectangle([cx, y4, cx + cw, y4 + ch], radius=32, fill=(28, 22, 35), outline=(55, 42, 68), width=2)
op4_tag = shape("الخيار 4: استبدال بسهم تحول مباشر (this.env ➔ Plugins)")
draw.text((cx + cw - 40 - font_body.getbbox(op4_tag)[2], y4 + 25), op4_tag, font=font_body, fill=(232, 177, 0))

draw.text((cx + 50, y4 + 110), "this.env", font=font_title, fill=(240, 120, 120))
# arrow
draw.line([(cx + 310, y4 + 140), (cx + 420, y4 + 140)], fill=(180, 170, 195), width=4)
draw.polygon([(cx + 420, y4 + 140), (cx + 400, y4 + 125), (cx + 400, y4 + 155)], fill=(180, 170, 195))

draw.text((cx + 460, y4 + 110), "Plugins", font=font_title, fill=(16, 185, 129))

p4_sub = shape("النظام الجديد المعتمد في Odoo 20")
p4_w = font_body.getbbox(p4_sub)[2]
draw.text((cx + cw - 50 - p4_w, y4 + 250), p4_sub, font=font_body, fill=(180, 170, 195))

out_path = r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\badge_alternatives.png'
im.save(out_path)
print("Saved alternatives to", out_path)
