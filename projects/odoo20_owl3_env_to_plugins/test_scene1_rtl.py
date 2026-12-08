from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 58)
font_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 38)
font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 32)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 26)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

def shape(t):
    return get_display(arabic_reshaper.reshape(t))

def draw_badge_rtl(draw, right_x, y, text, bg_color, text_color=(255, 255, 255), dot_color=None):
    bbox = font_badge.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x = 22
    pad_y = 10
    dot_offset = 24 if dot_color else 0
    total_w = tw + pad_x * 2 + dot_offset
    total_h = th + pad_y * 2
    x = right_x - total_w
    draw.rounded_rectangle([x, y, right_x, y + total_h], radius=14, fill=bg_color)
    if dot_color:
        draw.ellipse([right_x - 18 - 8, y + total_h // 2 - 4, right_x - 18, y + total_h // 2 + 4], fill=dot_color)
        draw.text((x + pad_x, y + pad_y - 2), text, font=font_badge, fill=text_color)
    else:
        draw.text((x + pad_x, y + pad_y - 2), text, font=font_badge, fill=text_color)

# 1. Header (RTL Right-Aligned)
hy = 200
h1 = shape("المقارنة التقنية الكبرى")
h1_w = font_hero.getbbox(h1)[2]
draw.text((W - 80 - h1_w, hy), h1, font=font_hero, fill=(255, 255, 255))

h2 = shape("كيف كانت الأمور في OWL 2 وكيف أصبحت في OWL 3؟")
h2_w = font_subtitle.getbbox(h2)[2]
draw.text((W - 80 - h2_w, hy + 85), h2, font=font_subtitle, fill=(180, 170, 195))

# 2. CARD 1: OWL 2
cw = 920
ch = 440
cx = (W - cw) // 2
c1_y = 440
draw.rounded_rectangle([cx, c1_y, cx + cw, c1_y + ch], radius=28, fill=(28, 22, 35), outline=(120, 40, 50), width=2)

# Badge on the right
draw_badge_rtl(draw, cx + cw - 40, c1_y + 35, "OWL 2 — ODOO 17 / 18 / 19", (120, 30, 40), (255, 255, 255), dot_color=(239, 68, 68))

# Title: RTL Right-Aligned (Zero overflow!)
t_c1 = shape("النمط السابق: مشاركة البيئة عبر useSubEnv")
t_c1_w = font_title.getbbox(t_c1)[2]
draw.text((cx + cw - 40 - t_c1_w, c1_y + 98), t_c1, font=font_title, fill=(255, 255, 255))

# Code preview box
draw.rounded_rectangle([cx + 35, c1_y + 165, cx + cw - 35, c1_y + ch - 35], radius=18, fill=(18, 14, 22))
code_lines = [
    ("// Parent Component setup():", (160, 150, 175)),
    ("useSubEnv({ dashboardState: someState });", (255, 180, 180)),
    ("// Child Component:", (160, 150, 175)),
    ("const state = this.env.dashboardState;", (255, 120, 120))
]
for li, (line_code, line_clr) in enumerate(code_lines):
    draw.text((cx + 60, c1_y + 190 + li * 52), line_code, font=font_code, fill=line_clr)

# Migration badge between
ay = 925
m_w = 260
m_h = 56
m_box = ((W - m_w) // 2, ay, (W + m_w) // 2, ay + m_h)
draw.rounded_rectangle(m_box, radius=20, fill=(147, 51, 234))
draw.text(((W - font_subtitle.getbbox("MIGRATION")[2]) // 2, ay + 12), "MIGRATION", font=font_subtitle, fill=(255, 255, 255))

# 3. CARD 2: OWL 3
c2_y = 1030
ch2 = 560
draw.rounded_rectangle([cx, c2_y, cx + cw, c2_y + ch2], radius=28, fill=(28, 22, 35), outline=(30, 120, 80), width=2)

# Badge on the right (NO ARCHITECTURE WORD)
draw_badge_rtl(draw, cx + cw - 40, c2_y + 35, "OWL 3 — ODOO 20", (20, 80, 50), (255, 255, 255), dot_color=(16, 185, 129))

# Title: RTL Right-Aligned (Clean, NO ARCHITECTURE, Zero overflow!)
t_c2 = shape("النمط الجديد: نظام الـ Plugins المتكامل")
t_c2_w = font_title.getbbox(t_c2)[2]
draw.text((cx + cw - 40 - t_c2_w, c2_y + 98), t_c2, font=font_title, fill=(16, 185, 129))

# Code preview box
draw.rounded_rectangle([cx + 35, c2_y + 165, cx + cw - 35, c2_y + ch2 - 35], radius=18, fill=(18, 14, 22))
code_lines2 = [
    ("// 1. Plugin Definition:", (160, 150, 175)),
    ("class DashboardPlugin extends Plugin { state = ... }", (150, 240, 190)),
    ("// 2. Parent Component:", (160, 150, 175)),
    ("providePlugins([DashboardPlugin]);", (100, 220, 255)),
    ("// 3. Child Component (Explicit & Type-Safe):", (160, 150, 175)),
    ("const dashboard = usePlugin(DashboardPlugin);", (232, 177, 0))
]
for li, (line_code, line_clr) in enumerate(code_lines2):
    draw.text((cx + 60, c2_y + 190 + li * 54), line_code, font=font_code, fill=line_clr)

out_p = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_scene1_rtl.png"
im.save(out_p)
print(f"Scene 1 RTL test saved to {out_p}")
