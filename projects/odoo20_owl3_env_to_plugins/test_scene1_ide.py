from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_hero = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 54)
font_card_title = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 36)
font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 30)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 26)
font_tab = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 20)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 27)
font_line_num = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 22)

W, H = 1080, 1920
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

def shape(t):
    return get_display(arabic_reshaper.reshape(t))

def draw_badge_centered(draw, center_x, y, text, bg_color, text_color=(255, 255, 255), dot_color=None):
    bbox = font_badge.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x = 26
    pad_y = 10
    dot_offset = 24 if dot_color else 0
    total_w = tw + pad_x * 2 + dot_offset
    total_h = th + pad_y * 2
    x = center_x - total_w // 2
    draw.rounded_rectangle([x, y, x + total_w, y + total_h], radius=16, fill=bg_color)
    if dot_color:
        draw.ellipse([x + pad_x - 4, y + total_h // 2 - 5, x + pad_x + 6, y + total_h // 2 + 5], fill=dot_color)
        draw.text((x + pad_x + dot_offset, y + pad_y - 2), text, font=font_badge, fill=text_color)
    else:
        draw.text((x + pad_x, y + pad_y - 2), text, font=font_badge, fill=text_color)

def draw_ide_window(draw, x1, y1, x2, y2, filename, code_tokens_lines):
    # Window container
    draw.rounded_rectangle([x1, y1, x2, y2], radius=18, fill=(18, 15, 24), outline=(48, 40, 60), width=2)
    
    # Title bar
    header_h = 44
    draw.rounded_rectangle([x1, y1, x2, y1 + header_h], radius=18, fill=(26, 22, 34))
    draw.rectangle([x1, y1 + header_h - 12, x2, y1 + header_h], fill=(26, 22, 34))
    draw.line([(x1, y1 + header_h), (x2, y1 + header_h)], fill=(48, 40, 60), width=1)
    
    # 3 Mac dots on top left
    dots = [(255, 95, 86), (255, 189, 46), (39, 201, 63)] # red, yellow, green
    dot_x = x1 + 22
    dot_y = y1 + header_h // 2
    for i, clr in enumerate(dots):
        cx = dot_x + i * 20
        draw.ellipse([cx - 5, dot_y - 5, cx + 5, dot_y + 5], fill=clr)
        
    # File tab
    tab_x = dot_x + len(dots) * 20 + 20
    draw.text((tab_x, y1 + 12), filename, font=font_tab, fill=(180, 170, 200))
    
    # Gutter (line numbers column)
    gutter_w = 48
    gutter_right = x1 + gutter_w
    draw.line([(gutter_right, y1 + header_h), (gutter_right, y2)], fill=(35, 28, 45), width=1)
    
    # Code content
    start_y = y1 + header_h + 16
    line_h = 42
    
    for line_idx, tokens in enumerate(code_tokens_lines):
        ly = start_y + line_idx * line_h
        
        # Line number
        ln_str = str(line_idx + 1)
        ln_w = font_line_num.getbbox(ln_str)[2]
        draw.text((gutter_right - 14 - ln_w, ly + 2), ln_str, font=font_line_num, fill=(80, 72, 95))
        
        # Tokens
        cur_x = gutter_right + 18
        for text, color in tokens:
            draw.text((cur_x, ly), text, font=font_code, fill=color)
            cur_x += font_code.getbbox(text)[2]

# Header
hy = 170
h1 = shape("المقارنة التقنية الكبرى")
h1_w = font_hero.getbbox(h1)[2]
draw.text(((W - h1_w) // 2, hy), h1, font=font_hero, fill=(255, 255, 255))

h2 = shape("كيف كانت الأمور في OWL 2 وكيف أصبحت في OWL 3؟")
h2_w = font_subtitle.getbbox(h2)[2]
draw.text(((W - h2_w) // 2, hy + 80), h2, font=font_subtitle, fill=(180, 170, 195))

cw = 940
cx = (W - cw) // 2

# ==================== CARD 1: OWL 2 ====================
c1_y = 380
ch1 = 490
draw.rounded_rectangle([cx, c1_y, cx + cw, c1_y + ch1], radius=28, fill=(28, 22, 35), outline=(120, 40, 50), width=2)

# Centered Badge
draw_badge_centered(draw, W // 2, c1_y + 30, "OWL 2 — ODOO 17 / 18 / 19", (120, 30, 40), (255, 255, 255), dot_color=(239, 68, 68))

# Centered Title
t_c1 = shape("النمط القديم: مشاركة الحالة عبر useSubEnv")
t_w1 = font_card_title.getbbox(t_c1)[2]
draw.text(((W - t_w1) // 2, c1_y + 92), t_c1, font=font_card_title, fill=(255, 255, 255))

# IDE Editor Window for Card 1
code1_tokens = [
    [("// 1. Parent Component setup():", (120, 110, 140))],
    [("useSubEnv", (229, 192, 123)), ("({ ", (220, 220, 220)), ("dashboardState", (150, 200, 255)), (": state });", (220, 220, 220))],
    [("// 2. Child Component:", (120, 110, 140))],
    [("const", (198, 120, 221)), (" state = ", (220, 220, 220)), ("this.env", (239, 68, 68)), (".dashboardState;", (220, 220, 220))],
]

draw_ide_window(draw, cx + 30, c1_y + 160, cx + cw - 30, c1_y + ch1 - 30, "DashboardParent.js", code1_tokens)


# ==================== MIGRATION BADGE ====================
ay = 905
m_w = 260
m_h = 58
draw.rounded_rectangle([(W - m_w) // 2, ay, (W + m_w) // 2, ay + m_h], radius=22, fill=(147, 51, 234), outline=(190, 120, 255), width=2)
m_txt = "MIGRATION"
draw.text(((W - font_subtitle.getbbox(m_txt)[2]) // 2, ay + 12), m_txt, font=font_subtitle, fill=(255, 255, 255))


# ==================== CARD 2: OWL 3 ====================
c2_y = 1000
ch2 = 610
draw.rounded_rectangle([cx, c2_y, cx + cw, c2_y + ch2], radius=28, fill=(28, 22, 35), outline=(30, 120, 80), width=2)

# Centered Badge
draw_badge_centered(draw, W // 2, c2_y + 30, "OWL 3 — ODOO 20", (20, 80, 50), (255, 255, 255), dot_color=(16, 185, 129))

# Centered Title
t_c2 = shape("النمط الحديث: نظام Plugins الصريح")
t_w2 = font_card_title.getbbox(t_c2)[2]
draw.text(((W - t_w2) // 2, c2_y + 92), t_c2, font=font_card_title, fill=(16, 185, 129))

# IDE Editor Window for Card 2
code2_tokens = [
    [("// 1. Plugin Definition:", (120, 110, 140))],
    [("class", (198, 120, 221)), (" DashboardPlugin ", (229, 192, 123)), ("extends", (198, 120, 221)), (" Plugin { ... }", (150, 240, 190))],
    [("// 2. Parent Component:", (120, 110, 140))],
    [("providePlugins", (97, 175, 239)), ("([DashboardPlugin]);", (220, 220, 220))],
    [("// 3. Child Component (Type-Safe):", (120, 110, 140))],
    [("const", (198, 120, 221)), (" dashboard = ", (220, 220, 220)), ("usePlugin", (229, 192, 123)), ("(DashboardPlugin);", (150, 200, 255))],
]

draw_ide_window(draw, cx + 30, c2_y + 160, cx + cw - 30, c2_y + ch2 - 30, "DashboardPlugin.js", code2_tokens)

out_p = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_scene1_ide.png"
im.save(out_p)
print(f"Saved IDE Scene 1 to {out_p}")
