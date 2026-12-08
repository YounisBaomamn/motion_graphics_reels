from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 72)
font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 44)
font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 32)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 92)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

def shape(t):
    return get_display(arabic_reshaper.reshape(t))

# Title
t_main = shape("نماذج إعادة تصميم الكارت الرئيسي (اختر الأجمل)")
draw.text(((W - font_title.getbbox(t_main)[2]) // 2, 60), t_main, font=font_title, fill=(255, 255, 255))

cw = 960
ch = 380
cx = (W - cw) // 2

# =========================================================================
# DESIGN 1: Unified Centered Layout (Like original LinkedIn, dark luxury)
# =========================================================================
y1 = 150
draw.rounded_rectangle([cx, y1, cx + cw, y1 + ch], radius=32, fill=(28, 22, 35), outline=(65, 48, 80), width=2)

# Label Tag
tag1 = shape("التصميم 1: متناسق وموزّع بالوسط (نفس روح البوست الأصلي بدون تشتت)")
draw.text((cx + 40, y1 + 25), tag1, font=font_badge, fill=(232, 177, 0))

# Top pill: "OWL 2 ➔ OWL 3  •  Odoo 20"
p1_txt = "OWL 2  ➔  OWL 3  •  Odoo 20"
p1_w = font_badge.getbbox(p1_txt)[2]
p1_box = ((W - p1_w - 50) // 2, y1 + 75, (W + p1_w + 50) // 2, y1 + 125)
draw.rounded_rectangle(p1_box, radius=25, fill=(45, 30, 55), outline=(130, 80, 160), width=1)
draw.text(((W - p1_w) // 2, y1 + 86), p1_txt, font=font_badge, fill=(230, 210, 255))

# Center: "this.env" in White with red line + "ملغي تماماً" next to it
# Let's center both together!
code_w = font_code.getbbox("this.env")[2]
pill_w = 230
pill_h = 68
spacing = 35
total_mid_w = code_w + spacing + pill_w
start_mid_x = (W - total_mid_w) // 2
mid_y = y1 + 160

draw.text((start_mid_x, mid_y), "this.env", font=font_code, fill=(255, 255, 255))
# red line
draw.line([(start_mid_x - 10, mid_y + 65), (start_mid_x + code_w + 10, mid_y + 65)], fill=(239, 68, 68), width=6)

# Pill: "ملغي تماماً"
px = start_mid_x + code_w + spacing
py = mid_y + 12
draw.rounded_rectangle([px, py, px + pill_w, py + pill_h], radius=34, fill=(45, 18, 24), outline=(239, 68, 68), width=2)
# X icon
draw.line([(px + 28, py + 34 - 8), (px + 28 + 16, py + 34 + 8)], fill=(239, 68, 68), width=3)
draw.line([(px + 28, py + 34 + 8), (px + 28 + 16, py + 34 - 8)], fill=(239, 68, 68), width=3)
m_txt = shape("ملغي تماماً")
draw.text((px + 58, py + 14), m_txt, font=font_badge, fill=(255, 140, 140))

# Bottom: "From Environment ➔ Plugins" centered
b_txt = "From Environment ➔ Plugins"
bw = font_subtitle.getbbox(b_txt)[2]
draw.text(((W - bw) // 2, y1 + 295), b_txt, font=font_subtitle, fill=(16, 185, 129))


# =========================================================================
# DESIGN 2: Clean Two-Line Hero (No pills overkill, purely sleek typography)
# =========================================================================
y2 = 580
draw.rounded_rectangle([cx, y2, cx + cw, y2 + ch], radius=32, fill=(28, 22, 35), outline=(65, 48, 80), width=2)

tag2 = shape("التصميم 2: كلاسيكي راقي بخطوط عريضة (this.env Removed في سطر واحد)")
draw.text((cx + 40, y2 + 25), tag2, font=font_badge, fill=(232, 177, 0))

# Top Subtitle: Right-aligned Arabic
top_ar = shape("تحديث تقني في Odoo 20")
# we draw it right-aligned cleanly
draw.text((cx + cw - 50 - font_subtitle.getbbox(top_ar)[2], y2 + 75), top_ar, font=font_subtitle, fill=(232, 177, 0))

# Center: "this.env" in Gold + "Removed" in clean Coral Red with thin strike
c2_txt = "this.env"
c2_w = font_code.getbbox(c2_txt)[2]
rem_txt = "Removed"
rem_w = font_hero.getbbox(rem_txt)[2]
tot_w2 = c2_w + 30 + rem_w
st_x2 = (W - tot_w2) // 2
c2_y = y2 + 150

draw.text((st_x2, c2_y), c2_txt, font=font_code, fill=(255, 255, 255))
draw.line([(st_x2 - 10, c2_y + 65), (st_x2 + c2_w + 10, c2_y + 65)], fill=(239, 68, 68), width=6)

draw.text((st_x2 + c2_w + 30, c2_y + 8), rem_txt, font=font_hero, fill=(239, 68, 68))

# Bottom: Sleek pill
b2_box = ((W - bw - 60) // 2, y2 + 285, (W + bw + 60) // 2, y2 + 345)
draw.rounded_rectangle(b2_box, radius=30, fill=(18, 38, 30), outline=(16, 185, 129), width=2)
draw.text(((W - bw) // 2, y2 + 296), b_txt, font=font_subtitle, fill=(16, 185, 129))


# =========================================================================
# DESIGN 3: Minimalist Modern Card (All Arabic Context with Clean English Terms)
# =========================================================================
y3 = 1010
draw.rounded_rectangle([cx, y3, cx + cw, y3 + ch], radius=32, fill=(28, 22, 35), outline=(65, 48, 80), width=2)

tag3 = shape("التصميم 3: انتقال مباشر واضح (من this.env إلى Plugins)")
draw.text((cx + 40, y3 + 25), tag3, font=font_badge, fill=(232, 177, 0))

# Top line:
t3_sub = shape("في تحديث Odoo 20 القادم")
draw.text(((W - font_subtitle.getbbox(t3_sub)[2]) // 2, y3 + 75), t3_sub, font=font_subtitle, fill=(180, 170, 195))

# Center: this.env (struck out) ➔ Plugins (in Emerald)
row3_y = y3 + 160
c3_1 = "this.env"
c3_1_w = font_code.getbbox(c3_1)[2]
c3_2 = "Plugins"
c3_2_w = font_code.getbbox(c3_2)[2]
arrow_w = 90
gap3 = 30
tot3 = c3_1_w + gap3 + arrow_w + gap3 + c3_2_w
st_x3 = (W - tot3) // 2

# this.env in red-tinted muted white
draw.text((st_x3, row3_y), c3_1, font=font_code, fill=(220, 150, 150))
draw.line([(st_x3 - 8, row3_y + 65), (st_x3 + c3_1_w + 8, row3_y + 65)], fill=(239, 68, 68), width=6)

# Arrow
ax = st_x3 + c3_1_w + gap3
ay = row3_y + 65
draw.line([(ax, ay), (ax + 70, ay)], fill=(16, 185, 129), width=5)
draw.polygon([(ax + 75, ay), (ax + 55, ay - 12), (ax + 55, ay + 12)], fill=(16, 185, 129))

# Plugins in Emerald
draw.text((ax + gap3 + 70, row3_y), c3_2, font=font_code, fill=(16, 185, 129))

# Bottom
b3_txt = shape("الاعتماد الرسمي الجديد في OWL 3")
draw.text(((W - font_subtitle.getbbox(b3_txt)[2]) // 2, y3 + 300), b3_txt, font=font_subtitle, fill=(232, 177, 0))


# =========================================================================
# DESIGN 4: Exact LinkedIn Layout (The viral infographic format)
# =========================================================================
y4 = 1440
draw.rounded_rectangle([cx, y4, cx + cw, y4 + ch], radius=32, fill=(28, 22, 35), outline=(65, 48, 80), width=2)

tag4 = shape("التصميم 4: مطابقة 100% للإنفوجرافيك الأصلي (الأكثر انتشاراً وشهرة)")
draw.text((cx + 40, y4 + 25), tag4, font=font_badge, fill=(232, 177, 0))

# Pill 1: OWL 2 ➔ OWL 3
p4_box = ((W - 380) // 2, y4 + 75, (W + 380) // 2, y4 + 130)
draw.rounded_rectangle(p4_box, radius=28, fill=(45, 25, 60), outline=(147, 51, 234), width=2)
p4_t = "OWL 2  ➔  OWL 3"
draw.text(((W - font_subtitle.getbbox(p4_t)[2]) // 2, y4 + 84), p4_t, font=font_subtitle, fill=(255, 255, 255))

# Center: this.env Removed
tot4 = font_code.getbbox("this.env")[2] + 25 + font_hero.getbbox("Removed")[2]
st4 = (W - tot4) // 2
draw.text((st4, y4 + 155), "this.env", font=font_code, fill=(232, 177, 0)) # Gold
draw.text((st4 + font_code.getbbox("this.env")[2] + 25, y4 + 165), "Removed", font=font_hero, fill=(255, 255, 255)) # White

# Pill 2: From Environment to Plugins
p4_2_w = font_subtitle.getbbox("From Environment to Plugins")[2]
p4_2_box = ((W - p4_2_w - 60) // 2, y4 + 285, (W + p4_2_w + 60) // 2, y4 + 345)
draw.rounded_rectangle(p4_2_box, radius=30, fill=(35, 25, 45), outline=(180, 140, 220), width=1)
draw.text(((W - p4_2_w) // 2, y4 + 296), "From Environment to Plugins", font=font_subtitle, fill=(220, 200, 240))

out_p = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\hero_redesign_options.png"
im.save(out_p)
print(f"Redesign options saved to {out_p}")
