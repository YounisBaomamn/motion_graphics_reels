import os
import sys
import math
import json
import re
import subprocess
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

# --- Configurations & Paths ---
WIDTH, HEIGHT = 1080, 1920
FPS = 30

PROJECT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
VOICE_DIR = PROJECT_DIR / "voice_standard"
OUTPUT_DIR = Path(r"D:\motion_graphics_reels\output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_VERIFY_DIR = PROJECT_DIR / "verify_frames_standard"
FRAMES_VERIFY_DIR.mkdir(parents=True, exist_ok=True)

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")

VOICE_MASTERED = VOICE_DIR / "younis_cloned_mastered.wav"
WORDS_JSON = VOICE_DIR / "words.json"
FINAL_VIDEO = OUTPUT_DIR / "younis_odoo20_owl3_reel.mp4"

# Safe Fonts (IBM Plex Arabic is 100% complete and verified)
FONT_IBM_BOLD = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
FONT_CAIRO = str(FONTS_DIR / "Cairo.ttf")
FONT_ARIAL = "C:/Windows/Fonts/arial.ttf"
FONT_ARIAL_BD = "C:/Windows/Fonts/arialbd.ttf"
FONT_CONSOLAS = "C:/Windows/Fonts/consola.ttf"
FONT_CONSOLAS_BD = "C:/Windows/Fonts/consolab.ttf"

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

def clean_for_arabic(text: str) -> str:
    if not text:
        return ""
    # Strip emojis and dingbats
    cleaned = re.sub(r'[\U00010000-\U0010ffff\u2600-\u26ff\u2700-\u27bf\u2300-\u23ff\u2b50-\u2b55\ufe0f]', '', text)
    return cleaned.strip()

def ar(text: str) -> str:
    if not text:
        return ""
    c = clean_for_arabic(text)
    reshaped = arabic_reshaper.reshape(c)
    return get_display(reshaped)

def ease_out_back(x):
    c1 = 1.70158
    c3 = c1 + 1.0
    x = max(0.0, min(1.0, x))
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def ease_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - math.pow(1.0 - x, 3)

def ease_in_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - math.pow(-2 * x + 2, 3) / 2

# Vector Drawing Utilities
def draw_vector_asterisk(draw, cx, cy, radius, color):
    for angle in [0, 45, 90, 135]:
        rad = math.radians(angle)
        dx = math.cos(rad) * radius
        dy = math.sin(rad) * radius
        draw.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=color, width=max(2, int(radius * 0.22)))

def draw_vector_sparkle(draw, cx, cy, size, color):
    pts = [
        (cx, cy - size),
        (cx + size * 0.28, cy - size * 0.28),
        (cx + size, cy),
        (cx + size * 0.28, cy + size * 0.28),
        (cx, cy + size),
        (cx - size * 0.28, cy + size * 0.28),
        (cx - size, cy),
        (cx - size * 0.28, cy - size * 0.28),
    ]
    draw.polygon(pts, fill=color)

def draw_vector_checkmark(draw, cx, cy, size, color, width=3):
    pts = [
        (cx - size * 0.45, cy),
        (cx - size * 0.1, cy + size * 0.38),
        (cx + size * 0.5, cy - size * 0.38)
    ]
    draw.line(pts, fill=color, width=width, joint="curve")

def draw_vector_warning(draw, cx, cy, size, fill_color, stroke_color):
    pts = [
        (cx, cy - size),
        (cx + size * 0.9, cy + size * 0.75),
        (cx - size * 0.9, cy + size * 0.75)
    ]
    draw.polygon(pts, fill=fill_color, outline=stroke_color)
    draw.line([(cx, cy - size * 0.3), (cx, cy + size * 0.2)], fill=(120, 53, 15), width=3)
    draw.ellipse([cx - 2, cy + size * 0.45, cx + 2, cy + size * 0.55], fill=(120, 53, 15))

def draw_vector_cursor(draw, x, y, clicking=False, click_t=0.0):
    scale = 1.6
    pts = [
        (0, 0),
        (0, int(22 * scale)),
        (int(5.5 * scale), int(17 * scale)),
        (int(10.5 * scale), int(26 * scale)),
        (int(14 * scale), int(24 * scale)),
        (int(9 * scale), int(15 * scale)),
        (int(16 * scale), int(15 * scale))
    ]
    poly = [(x + px, y + py) for px, py in pts]
    
    if clicking:
        r1 = int(18 + click_t * 24)
        r2 = int(28 + click_t * 32)
        draw.ellipse([x - r1, y - r1, x + r1, y + r1], outline=(200, 75, 49, int(220 * (1.0 - click_t))), width=3)
        draw.ellipse([x - r2, y - r2, x + r2, y + r2], outline=(200, 75, 49, int(120 * (1.0 - click_t))), width=2)
        
    shadow_poly = [(px + 4, py + 5) for px, py in poly]
    draw.polygon(shadow_poly, fill=(0, 0, 0, 40))
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)]:
        draw.polygon([(px + dx, py + dy) for px, py in poly], fill=(255, 255, 255))
    draw.polygon(poly, fill=(24, 26, 30))

# Load words alignment
with open(WORDS_JSON, "r", encoding="utf-8") as f:
    WORDS = json.load(f)

TOTAL_DURATION = 35.8
TOTAL_FRAMES = int(TOTAL_DURATION * FPS)

# Group words into subtitle phrases
SUBTITLE_GROUPS = []
cur_group = []
cur_start = None
cur_end = None

for w in WORDS:
    if not cur_group:
        cur_start = w["start"]
    cur_group.append(w)
    cur_end = w["end"]
    if len(cur_group) >= 4 or any(p in w["word"] for p in [".", "!", "،", "؟"]):
        SUBTITLE_GROUPS.append({
            "words": cur_group,
            "start": cur_start,
            "end": cur_end + 0.3
        })
        cur_group = []

if cur_group:
    SUBTITLE_GROUPS.append({
        "words": cur_group,
        "start": cur_start,
        "end": cur_end + 0.3
    })

def render_frame_by_time(t: float) -> Image.Image:
    f = int(t * FPS)
    img = Image.new("RGBA", (WIDTH, HEIGHT), (247, 244, 238, 255)) # Warm cream
    draw = ImageDraw.Draw(img)

    # 1. Subtle Architectural Dot-Grid
    dot_color = (220, 214, 204, 255)
    for gx in range(40, WIDTH, 48):
        for gy in range(40, HEIGHT, 48):
            draw.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=dot_color)

    float_y = math.sin(t * 3.5) * 5.0

    # 2. Headline & Section Management
    if t < 8.4:
        sc_t = min(1.0, t / 0.5)
        offset_y = int((1.0 - ease_out_back(sc_t)) * -40)
        h1 = ar("أودو حذفت أهم ميزة رسميا")
        h2 = ar("وداعا لـ this.env في Odoo 20!")
        draw.text((WIDTH // 2, 275 + offset_y), h1, font=get_font(FONT_IBM_BOLD, 70), fill=(30, 35, 42), anchor="mm")
        draw.text((WIDTH // 2, 365 + offset_y), h2, font=get_font(FONT_IBM_BOLD, 64), fill=(200, 75, 49), anchor="mm")
        draw_vector_asterisk(draw, WIDTH // 2 + 420, int(270 + float_y), 22, (200, 75, 49))
        draw_vector_sparkle(draw, WIDTH // 2 - 420, int(365 - float_y), 16, (245, 158, 11))

    elif t < 17.0:
        rel_t = t - 8.4
        sc_t = min(1.0, rel_t / 0.4)
        offset_y = int((1.0 - ease_out_back(sc_t)) * -40)
        h1 = ar("ليه هذا التحول الجذري؟")
        h2 = ar("فوضى الحالة وتسريب البيانات")
        draw.text((WIDTH // 2, 275 + offset_y), h1, font=get_font(FONT_IBM_BOLD, 70), fill=(30, 35, 42), anchor="mm")
        draw.text((WIDTH // 2, 365 + offset_y), h2, font=get_font(FONT_IBM_BOLD, 64), fill=(220, 38, 38), anchor="mm")
        draw_vector_asterisk(draw, WIDTH // 2 + 390, int(270 + float_y), 22, (220, 38, 38))

    elif t < 28.2:
        rel_t = t - 17.0
        sc_t = min(1.0, rel_t / 0.4)
        offset_y = int((1.0 - ease_out_back(sc_t)) * -40)
        h1 = ar("الحل الحديث في إطار OWL 3")
        h2 = ar("نظام Plugins الصريح والمحكوم")
        draw.text((WIDTH // 2, 275 + offset_y), h1, font=get_font(FONT_IBM_BOLD, 70), fill=(30, 35, 42), anchor="mm")
        draw.text((WIDTH // 2, 365 + offset_y), h2, font=get_font(FONT_IBM_BOLD, 64), fill=(22, 163, 74), anchor="mm")
        draw_vector_sparkle(draw, WIDTH // 2 + 430, int(270 + float_y), 18, (22, 163, 74))

    else:
        rel_t = t - 28.2
        sc_t = min(1.0, rel_t / 0.4)
        offset_y = int((1.0 - ease_out_back(sc_t)) * -40)
        h1 = ar("جاهز لتطوير Odoo 20؟")
        h2 = ar("احفظ المرجع وشاركه مع فريقك")
        draw.text((WIDTH // 2, 275 + offset_y), h1, font=get_font(FONT_IBM_BOLD, 70), fill=(30, 35, 42), anchor="mm")
        draw.text((WIDTH // 2, 365 + offset_y), h2, font=get_font(FONT_IBM_BOLD, 62), fill=(200, 75, 49), anchor="mm")
        draw_vector_sparkle(draw, WIDTH // 2 - 420, int(365 - float_y), 18, (245, 158, 11))

    # 3. Central Hero Floating macOS Window (940px x 700px)
    win_w, win_h = 940, 700
    win_x = (WIDTH - win_w) // 2
    win_y = 500

    t_win = ease_out_back(min(1.0, t / 0.6))
    cur_win_w = int(win_w * (0.92 + 0.08 * t_win))
    cur_win_h = int(win_h * (0.92 + 0.08 * t_win))
    cur_win_x = (WIDTH - cur_win_w) // 2
    cur_win_y = int(win_y + (1.0 - t_win) * 60)

    # Window Drop Shadow
    shadow = Image.new("RGBA", (cur_win_w + 80, cur_win_h + 80), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([40, 40, 40 + cur_win_w, 40 + cur_win_h], radius=32, fill=(40, 30, 20, int(35 * t_win)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(25))
    img.alpha_composite(shadow, (cur_win_x - 40, cur_win_y - 20))

    # Window Body
    draw.rounded_rectangle([cur_win_x, cur_win_y, cur_win_x + cur_win_w, cur_win_y + cur_win_h], radius=28, fill=(255, 255, 255), outline=(228, 222, 214), width=2)

    # Window Title Bar
    titlebar_h = 64
    draw.rounded_rectangle([cur_win_x, cur_win_y, cur_win_x + cur_win_w, cur_win_y + titlebar_h + 10], radius=28, fill=(250, 248, 245))
    draw.rectangle([cur_win_x, cur_win_y + titlebar_h, cur_win_x + cur_win_w, cur_win_y + titlebar_h + 1], fill=(232, 226, 218))

    # 3 macOS Window Controls
    draw.ellipse([cur_win_x + 32, cur_win_y + 26, cur_win_x + 46, cur_win_y + 40], fill=(255, 95, 86))
    draw.ellipse([cur_win_x + 56, cur_win_y + 26, cur_win_x + 70, cur_win_y + 40], fill=(255, 189, 46))
    draw.ellipse([cur_win_x + 80, cur_win_y + 26, cur_win_x + 94, cur_win_y + 40], fill=(39, 201, 63))
    
    # Title Bar Text
    win_title = "odoo20_owl3_migration.js — VS Code"
    draw.text((cur_win_x + cur_win_w // 2, cur_win_y + 33), win_title, font=get_font(FONT_ARIAL, 22), fill=(130, 133, 140), anchor="mm")

    # Content Inside Window by Scene
    content_y = cur_win_y + 90

    if t < 8.4:
        # Scene 1: Legacy Code + Cancel Strike
        draw.rounded_rectangle([cur_win_x + 40, content_y, cur_win_x + cur_win_w - 40, content_y + 280], radius=18, fill=(248, 246, 242), outline=(235, 230, 222), width=1)
        
        draw.text((cur_win_x + 70, content_y + 35), "// OWL 2 (Odoo 17 / 18 / 19)", font=get_font(FONT_CONSOLAS_BD, 26), fill=(120, 125, 135))
        draw.text((cur_win_x + 70, content_y + 85), "export class Dashboard extends Component {", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))
        draw.text((cur_win_x + 105, content_y + 135), "setup() {", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))
        draw.text((cur_win_x + 145, content_y + 185), "const state = this.env.dashboardState;", font=get_font(FONT_CONSOLAS_BD, 29), fill=(195, 45, 45))
        draw.text((cur_win_x + 105, content_y + 235), "}", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))

        # Strikethrough line on this.env at t >= 3.8s
        if t >= 3.8:
            strike_prog = min(1.0, (t - 3.8) / 0.4)
            sw = int(580 * ease_out_cubic(strike_prog))
            draw.line([(cur_win_x + 140, content_y + 200), (cur_win_x + 140 + sw, content_y + 200)], fill=(220, 38, 38), width=5)

        # Removed Warning Banner (Spring in at t >= 4.2s)
        if t >= 4.2:
            wb_prog = ease_out_back(min(1.0, (t - 4.2) / 0.5))
            wb_w, wb_h = int(820 * wb_prog), int(160 * wb_prog)
            wb_x = cur_win_x + (cur_win_w - wb_w) // 2
            wb_y = content_y + 320
            draw.rounded_rectangle([wb_x, wb_y, wb_x + wb_w, wb_y + wb_h], radius=20, fill=(254, 242, 242), outline=(252, 165, 165), width=2)
            
            draw.text((cur_win_x + cur_win_w // 2, wb_y + 50), "[REMOVED IN ODOO 20]", font=get_font(FONT_ARIAL_BD, 34), fill=(220, 38, 38), anchor="mm")
            draw.text((cur_win_x + cur_win_w // 2, wb_y + 110), ar("لا وجود لمتغير env السحري بعد الآن في المكونات"), font=get_font(FONT_IBM_BOLD, 28), fill=(153, 27, 27), anchor="mm")

    elif t < 17.0:
        # Scene 2: Problem - useSubEnv & Global State Chaos
        draw.rounded_rectangle([cur_win_x + 40, content_y, cur_win_x + cur_win_w - 40, content_y + 285], radius=18, fill=(248, 246, 242), outline=(235, 230, 222), width=1)
        
        draw.text((cur_win_x + 70, content_y + 35), "// Legacy Pattern: useSubEnv State Sharing", font=get_font(FONT_CONSOLAS_BD, 26), fill=(140, 145, 155))
        draw.text((cur_win_x + 70, content_y + 85), "// 1. Parent Component:", font=get_font(FONT_CONSOLAS, 25), fill=(80, 85, 95))
        draw.text((cur_win_x + 105, content_y + 130), "useSubEnv({ dashboardState: state });", font=get_font(FONT_CONSOLAS_BD, 28), fill=(180, 83, 9))
        draw.text((cur_win_x + 70, content_y + 185), "// 2. Child Component (Implicit & Untyped):", font=get_font(FONT_CONSOLAS, 25), fill=(80, 85, 95))
        draw.text((cur_win_x + 105, content_y + 230), "const state = this.env.dashboardState;", font=get_font(FONT_CONSOLAS_BD, 28), fill=(195, 45, 45))

        # Problems Box (Pure IBM Plex Arabic for 100% clean rendering)
        prob_y = content_y + 320
        draw.rounded_rectangle([cur_win_x + 40, prob_y, cur_win_x + cur_win_w - 40, prob_y + 180], radius=18, fill=(255, 251, 235), outline=(253, 230, 138), width=2)
        
        # Warning icon
        draw_vector_warning(draw, cur_win_x + cur_win_w - 70, prob_y + 50, 16, (254, 243, 199), (217, 119, 6))
        draw.text((cur_win_x + cur_win_w - 105, prob_y + 50), ar("مشاكل النمط القديم:"), font=get_font(FONT_IBM_BOLD, 30), fill=(180, 83, 9), anchor="rm")
        
        draw.text((cur_win_x + cur_win_w - 75, prob_y + 100), ar("• تسريب البيانات عبر شجرة المكونات بالكامل"), font=get_font(FONT_IBM_BOLD, 27), fill=(120, 53, 15), anchor="rm")
        draw.text((cur_win_x + cur_win_w - 75, prob_y + 144), ar("• غياب الفحص البرمجي وصعوبة تتبع الأخطاء"), font=get_font(FONT_IBM_BOLD, 27), fill=(120, 53, 15), anchor="rm")

    elif t < 28.2:
        # Scene 3: Solution - Plugins Architecture & Interactive Click
        draw.rounded_rectangle([cur_win_x + 40, content_y, cur_win_x + cur_win_w - 40, content_y + 240], radius=18, fill=(246, 250, 247), outline=(209, 231, 214), width=1)
        
        draw.text((cur_win_x + 70, content_y + 30), "// Modern OWL 3 Plugin Architecture", font=get_font(FONT_CONSOLAS_BD, 26), fill=(21, 128, 61))
        draw.text((cur_win_x + 70, content_y + 75), "class DashboardPlugin extends Plugin { ... }", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))
        draw.text((cur_win_x + 70, content_y + 125), "// Explicitly Provided at Parent:", font=get_font(FONT_CONSOLAS, 25), fill=(80, 85, 95))
        draw.text((cur_win_x + 105, content_y + 170), "providePlugins([DashboardPlugin]);", font=get_font(FONT_CONSOLAS_BD, 28), fill=(21, 128, 61))

        # Interactive Button
        btn_y = content_y + 270
        btn_w, btn_h = 500, 76
        
        is_clicking = (22.2 <= t <= 22.6)
        btn_scale = 0.94 if is_clicking else 1.0
        bw = int(btn_w * btn_scale)
        bh = int(btn_h * btn_scale)
        bx = cur_win_x + (cur_win_w - bw) // 2
        by = btn_y + (btn_h - bh) // 2

        btn_fill = (22, 163, 74) if not is_clicking else (18, 130, 60)
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=btn_fill)
        draw.text((bx + bw // 2, by + bh // 2), ar("تفعيل واستدعاء Plugin"), font=get_font(FONT_IBM_BOLD, int(28 * btn_scale)), fill=(255, 255, 255), anchor="mm")

        # Result Card Springs in at t >= 22.8s
        if t >= 22.8:
            rc_prog = ease_out_back(min(1.0, (t - 22.8) / 0.5))
            rc_w, rc_h = int(820 * rc_prog), int(170 * rc_prog)
            rc_x = cur_win_x + (cur_win_w - rc_w) // 2
            rc_y = content_y + 375
            
            draw.rounded_rectangle([rc_x, rc_y, rc_x + rc_w, rc_y + rc_h], radius=20, fill=(240, 253, 244), outline=(134, 239, 172), width=2)
            draw.text((cur_win_x + cur_win_w // 2, rc_y + 48), "const dashboard = usePlugin(DashboardPlugin);", font=get_font(FONT_CONSOLAS_BD, 29), fill=(21, 128, 61), anchor="mm")
            draw.text((cur_win_x + cur_win_w // 2, rc_y + 115), ar("عزل تام للاعتماديات  •  Type-Safe 100%  •  سرعة فائقة"), font=get_font(FONT_IBM_BOLD, 26), fill=(22, 101, 52), anchor="mm")

        # Cursor gliding to button
        if 21.0 <= t <= 24.5:
            if t < 22.2:
                prog = ease_in_out_cubic((t - 21.0) / 1.2)
                cur_x = int(cur_win_x + cur_win_w - 80 + prog * (bx + bw // 2 - (cur_win_x + cur_win_w - 80)))
                cur_y = int(content_y + 500 + prog * (by + bh // 2 - (content_y + 500)))
                draw_vector_cursor(draw, cur_x, cur_y, clicking=False)
            elif t <= 22.6:
                click_t = (t - 22.2) / 0.4
                draw_vector_cursor(draw, bx + bw // 2, by + bh // 2, clicking=True, click_t=click_t)
            else:
                draw_vector_cursor(draw, bx + bw // 2 + 15, by + bh // 2 + 25, clicking=False)

    else:
        # Scene 4: CTA & Profile (t >= 28.2s)
        cta_box_y = content_y + 20
        draw.rounded_rectangle([cur_win_x + 40, cta_box_y, cur_win_x + cur_win_w - 40, cta_box_y + 255], radius=20, fill=(248, 246, 242), outline=(235, 230, 222), width=1)
        
        draw.text((cur_win_x + cur_win_w - 75, cta_box_y + 50), ar("ملخص الترحيل إلى Odoo 20:"), font=get_font(FONT_IBM_BOLD, 30), fill=(30, 35, 42), anchor="rm")
        
        # Clean list items using IBM Bold
        draw_vector_checkmark(draw, cur_win_x + cur_win_w - 70, cta_box_y + 105, 14, (220, 38, 38), width=3)
        draw.text((cur_win_x + cur_win_w - 95, cta_box_y + 105), ar("إيقاف الاعتماد على this.env و useSubEnv"), font=get_font(FONT_IBM_BOLD, 26), fill=(185, 28, 28), anchor="rm")

        draw_vector_checkmark(draw, cur_win_x + cur_win_w - 70, cta_box_y + 155, 14, (22, 163, 74), width=3)
        draw.text((cur_win_x + cur_win_w - 95, cta_box_y + 155), ar("استخدام usePlugin و providePlugins الصريحة"), font=get_font(FONT_IBM_BOLD, 26), fill=(21, 128, 61), anchor="rm")

        draw_vector_checkmark(draw, cur_win_x + cur_win_w - 70, cta_box_y + 205, 14, (35, 40, 48), width=3)
        draw.text((cur_win_x + cur_win_w - 95, cta_box_y + 205), ar("كود منظم، Type-Safe، ومحمي من تداخل البيانات"), font=get_font(FONT_IBM_BOLD, 26), fill=(35, 40, 48), anchor="rm")

        # Instagram Profile Box
        ig_y = cta_box_y + 295
        draw.rounded_rectangle([cur_win_x + 40, ig_y, cur_win_x + cur_win_w - 40, ig_y + 185], radius=20, fill=(255, 255, 255), outline=(228, 222, 214), width=2)
        
        draw.text((cur_win_x + cur_win_w // 2, ig_y + 50), "@younisobed82", font=get_font(FONT_IBM_BOLD, 40), fill=(225, 48, 108), anchor="mm")
        
        # Follow button
        fb_w, fb_h = 460, 68
        fb_x = cur_win_x + (cur_win_w - fb_w) // 2
        fb_y = ig_y + 95
        draw.rounded_rectangle([fb_x, fb_y, fb_x + fb_w, fb_y + fb_h], radius=18, fill=(20, 24, 32))
        draw.text((cur_win_x + cur_win_w // 2, fb_y + fb_h // 2), ar("متابعة للمزيد من شروحات أودو"), font=get_font(FONT_IBM_BOLD, 26), fill=(255, 255, 255), anchor="mm")

    # 4. Kinetic Lower-Third Subtitles (y: 1630)
    active_group = None
    for g in SUBTITLE_GROUPS:
        if g["start"] <= t <= g["end"]:
            active_group = g
            break

    if active_group:
        words = active_group["words"]
        font_sub = get_font(FONT_IBM_BOLD, 38)
        
        tokens = []
        total_w = 0
        gap = 16
        for w in words:
            wt = ar(w["word"])
            bbox = font_sub.getbbox(wt)
            tw = bbox[2] - bbox[0]
            tokens.append({"raw": w, "text": wt, "w": tw, "is_active": (w["start"] <= t <= w["end"] + 0.05)})
            total_w += tw
        total_w += gap * (len(tokens) - 1)

        start_x = (WIDTH - total_w) // 2
        cur_x = start_x
        sub_y = 1630

        for tok in tokens:
            if tok["is_active"]:
                pad_x = 12
                pad_y = 6
                hl_box = [cur_x - pad_x, sub_y - 28 - pad_y, cur_x + tok["w"] + pad_x, sub_y + 18 + pad_y]
                draw.rounded_rectangle(hl_box, radius=8, fill=(187, 247, 216)) # Mint pastel
                draw.text((cur_x, sub_y - 8), tok["text"], font=font_sub, fill=(20, 30, 25), anchor="lm")
            else:
                draw.text((cur_x, sub_y - 8), tok["text"], font=font_sub, fill=(50, 55, 65), anchor="lm")
            cur_x += tok["w"] + gap

    return img

def export_test_frames():
    test_times = [
        ("test_standard_sc1_hook.png", 3.2),
        ("test_standard_sc1_removed.png", 5.5),
        ("test_standard_sc2_problem.png", 12.0),
        ("test_standard_sc3_click.png", 22.4),
        ("test_standard_sc3_result.png", 25.0),
        ("test_standard_sc4_cta.png", 31.0)
    ]
    print("Exporting updated test frames for verification...")
    for filename, t in test_times:
        img = render_frame_by_time(t)
        out_p = FRAMES_VERIFY_DIR / filename
        img.save(out_p)
        print(f"Saved: {out_p}")

def render_full_video():
    mixed_audio = PROJECT_DIR / "mixed_standard_audio.wav"

    print("\n--- Phase 1: Mixing Mastered Voice, Lo-Fi Bed & Micro-Foley ---")
    bgm_path = SFX_DIR / "lofi_ambient.wav"
    pop_sfx = SFX_DIR / "pop.wav"
    reject_sfx = SFX_DIR / "reject_cancel.wav"
    slide_sfx = SFX_DIR / "paper_slide.wav"
    click_sfx = SFX_DIR / "click.wav"
    chime_sfx = SFX_DIR / "code_success_chime.wav"

    audio_filter = (
        "[1:a]volume=0.063,aloop=loop=-1:size=2e+09[bgm];"
        "[2:a]volume=0.12,adelay=350|350[s_pop];"
        "[3:a]volume=0.16,adelay=3800|3800[s_rej];"
        "[4:a]volume=0.12,adelay=8500|8500[s_sld];"
        "[5:a]volume=0.20,adelay=22300|22300[s_clk];"
        "[6:a]volume=0.16,adelay=22800|22800[s_chm];"
        "[0:a][bgm][s_pop][s_rej][s_sld][s_clk][s_chm]amix=inputs=7:duration=first:dropout_transition=2[a_mix]"
    )

    audio_cmd = [
        "ffmpeg", "-y",
        "-i", str(VOICE_MASTERED),
        "-i", str(bgm_path),
        "-i", str(pop_sfx),
        "-i", str(reject_sfx),
        "-i", str(slide_sfx),
        "-i", str(click_sfx),
        "-i", str(chime_sfx),
        "-filter_complex", audio_filter,
        "-map", "[a_mix]",
        "-c:a", "pcm_s16le",
        "-ar", "44100",
        str(mixed_audio)
    ]
    print("Mixing audio...")
    subprocess.run(audio_cmd, check=True)
    print(f"Master audio track generated: {mixed_audio}")

    print("\n--- Phase 2: Streaming Frames directly to FFmpeg x264 ---")
    ffmpeg_video_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgba",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(mixed_audio),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "veryfast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "256k",
        "-shortest",
        str(FINAL_VIDEO)
    ]

    pipe = subprocess.Popen(ffmpeg_video_cmd, stdin=subprocess.PIPE)
    total_frames = int(TOTAL_DURATION * FPS)
    print(f"Rendering {total_frames} frames at 30 FPS...")

    for f_idx in range(total_frames):
        t = f_idx / FPS
        frame_img = render_frame_by_time(t)
        raw_bytes = frame_img.tobytes()
        pipe.stdin.write(raw_bytes)
        if f_idx % 90 == 0 or f_idx == total_frames - 1:
            print(f"   Progress: Frame {f_idx}/{total_frames} ({t:.1f}s / {TOTAL_DURATION:.1f}s)")

    pipe.stdin.close()
    pipe.wait()
    print(f"\nFinal studio reel exported successfully: {FINAL_VIDEO}")

if __name__ == "__main__":
    export_test_frames()
    render_full_video()
