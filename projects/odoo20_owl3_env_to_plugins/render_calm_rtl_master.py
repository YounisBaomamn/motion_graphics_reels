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
VOICE_DIR = PROJECT_DIR / "voice_calm_rtl"
OUTPUT_DIR = Path(r"D:\motion_graphics_reels\output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_DIR = PROJECT_DIR / "verify_frames_calm_rtl"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")

VOICE_MASTERED = VOICE_DIR / "younis_calm_mastered.wav"
WORDS_JSON = VOICE_DIR / "words.json"
CLIPS_JSON = VOICE_DIR / "sentence_clips.json"
FINAL_VIDEO = OUTPUT_DIR / "younis_odoo20_owl3_calm_rtl.mp4"

# Safe Fonts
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

def is_english(text: str) -> bool:
    return bool(re.search(r'[a-zA-Z]', text))

def clean_ar(text: str) -> str:
    cleaned = re.sub(r'[\U00010000-\U0010ffff\u2600-\u26ff\u2700-\u27bf\u2300-\u23ff\u2b50-\u2b55\ufe0f]', '', text)
    return cleaned.strip()

def ar(text: str) -> str:
    if not text:
        return ""
    c = clean_ar(text)
    return get_display(arabic_reshaper.reshape(c))

# Easing functions
def ease_out_back(x, c1=1.70158):
    c3 = c1 + 1.0
    x = max(0.0, min(1.0, x))
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def ease_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - math.pow(1.0 - x, 3)

def ease_in_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - math.pow(-2 * x + 2, 3) / 2

# Vector Doodles & Shapes
def draw_sparkle(draw, cx, cy, size, color):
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

def draw_asterisk(draw, cx, cy, radius, color):
    for angle in [0, 45, 90, 135]:
        rad = math.radians(angle)
        dx = math.cos(rad) * radius
        dy = math.sin(rad) * radius
        draw.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=color, width=max(2, int(radius * 0.22)))

def draw_checkmark(draw, cx, cy, size, color, width=3):
    pts = [
        (cx - size * 0.45, cy),
        (cx - size * 0.1, cy + size * 0.38),
        (cx + size * 0.5, cy - size * 0.38)
    ]
    draw.line(pts, fill=color, width=width, joint="curve")

def draw_cursor(draw, x, y, clicking=False, click_t=0.0):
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
        r1 = int(18 + click_t * 26)
        r2 = int(28 + click_t * 36)
        draw.ellipse([x - r1, y - r1, x + r1, y + r1], outline=(22, 163, 74, int(220 * (1.0 - click_t))), width=3)
        draw.ellipse([x - r2, y - r2, x + r2, y + r2], outline=(22, 163, 74, int(120 * (1.0 - click_t))), width=2)
        
    shadow_poly = [(px + 4, py + 5) for px, py in poly]
    draw.polygon(shadow_poly, fill=(0, 0, 0, 40))
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)]:
        draw.polygon([(px + dx, py + dy) for px, py in poly], fill=(255, 255, 255))
    draw.polygon(poly, fill=(24, 26, 30))

# Load words alignment & clips
with open(WORDS_JSON, "r", encoding="utf-8") as f:
    WORDS = json.load(f)

with open(CLIPS_JSON, "r", encoding="utf-8") as f:
    CLIPS = json.load(f)

TOTAL_DURATION = 38.0
TOTAL_FRAMES = int(TOTAL_DURATION * FPS)

# Group words into subtitle phrases (3-4 words max) strictly respecting sentence boundaries
SUBTITLE_GROUPS = []
cur_group = []
cur_start = None
cur_end = None
cur_sentence = None

for w in WORDS:
    if cur_sentence is not None and w["sentence_id"] != cur_sentence:
        # Close group on sentence change
        if cur_group:
            SUBTITLE_GROUPS.append({
                "words": cur_group,
                "start": cur_start,
                "end": cur_end + 0.35
            })
            cur_group = []
    
    if not cur_group:
        cur_start = w["start"]
        cur_sentence = w["sentence_id"]
        
    cur_group.append(w)
    cur_end = w["end"]
    
    if len(cur_group) >= 4 or any(p in w["word"] for p in [".", "!", "،", "؟"]):
        SUBTITLE_GROUPS.append({
            "words": cur_group,
            "start": cur_start,
            "end": cur_end + 0.35
        })
        cur_group = []

if cur_group:
    SUBTITLE_GROUPS.append({
        "words": cur_group,
        "start": cur_start,
        "end": cur_end + 0.35
    })

print(f"Total Subtitle Groups: {len(SUBTITLE_GROUPS)}")

def render_frame_by_time(t: float) -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (247, 244, 238, 255))
    draw = ImageDraw.Draw(img)

    # 1. Architectural Dot-Grid (Slow graceful horizontal drift)
    drift_x = int((t * 3.5) % 48)
    for gx in range(-48 + drift_x, WIDTH + 48, 48):
        for gy in range(40, HEIGHT, 48):
            draw.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(222, 216, 206, 255))

    # Ambient Floating Elements
    f1 = math.sin(t * 2.2) * 7.0
    f2 = math.cos(t * 1.8) * 7.0
    draw_sparkle(draw, 140, int(190 + f1), 16, (200, 75, 49, 140))
    draw_asterisk(draw, WIDTH - 140, int(210 + f2), 20, (245, 158, 11, 140))
    draw_sparkle(draw, 120, int(1510 + f2), 14, (22, 163, 74, 140))
    draw_asterisk(draw, WIDTH - 130, int(1530 + f1), 18, (200, 75, 49, 140))

    # 2. Dynamic Headline Transitions (Strictly RTL Layout)
    # Scene 1 (Hook): 0.0s - 9.6s
    # Scene 2 (Problem): 9.6s - 19.8s
    # Scene 3 (Solution): 19.8s - 31.6s
    # Scene 4 (CTA): 31.6s - 38.0s
    
    if t < 9.6:
        prog = min(1.0, t / 0.5)
        offset_y = int((1.0 - ease_out_back(prog)) * -40)
        
        # Main Hook
        draw.text((WIDTH // 2, 265 + offset_y), ar("أودو حذفت أهم ميزة رسمياً"), font=get_font(FONT_IBM_BOLD, 68), fill=(30, 35, 42), anchor="mm")
        
        # Sub-headline with English term ordered RTL:
        # [في Odoo 20!] (Left)  <-  [this.env] (Middle)  <-  [وداعاً لـ] (Right)
        f_sub = get_font(FONT_IBM_BOLD, 62)
        f_sub_en = get_font(FONT_CONSOLAS_BD, 58)
        
        txt_r = ar("وداعاً لـ")
        txt_m = "this.env"
        txt_l = ar("في Odoo 20!")
        
        w_r = f_sub.getbbox(txt_r)[2] - f_sub.getbbox(txt_r)[0]
        w_m = f_sub_en.getbbox(txt_m)[2] - f_sub_en.getbbox(txt_m)[0]
        w_l = f_sub.getbbox(txt_l)[2] - f_sub.getbbox(txt_l)[0]
        
        gap = 18
        total_sub_w = w_r + w_m + w_l + 2 * gap
        right_edge = (WIDTH // 2) + total_sub_w // 2
        
        # Draw right part
        draw.text((right_edge - w_r, 355 + offset_y), txt_r, font=f_sub, fill=(200, 75, 49), anchor="lm")
        # Draw middle part (English)
        draw.text((right_edge - w_r - gap - w_m, 355 + offset_y), txt_m, font=f_sub_en, fill=(220, 38, 38), anchor="lm")
        # Draw left part
        draw.text((right_edge - w_r - gap - w_m - gap - w_l, 355 + offset_y), txt_l, font=f_sub, fill=(200, 75, 49), anchor="lm")

    elif t < 19.8:
        rel_t = t - 9.6
        prog = min(1.0, rel_t / 0.4)
        offset_y = int((1.0 - ease_out_back(prog)) * -40)
        draw.text((WIDTH // 2, 265 + offset_y), ar("ليه هذا التحول الجذري؟"), font=get_font(FONT_IBM_BOLD, 68), fill=(30, 35, 42), anchor="mm")
        draw.text((WIDTH // 2, 355 + offset_y), ar("فوضى وتداخل في الـ State العامة"), font=get_font(FONT_IBM_BOLD, 60), fill=(220, 38, 38), anchor="mm")

    elif t < 31.6:
        rel_t = t - 19.8
        prog = min(1.0, rel_t / 0.4)
        offset_y = int((1.0 - ease_out_back(prog)) * -40)
        draw.text((WIDTH // 2, 265 + offset_y), ar("الحل الحديث في إطار OWL 3"), font=get_font(FONT_IBM_BOLD, 68), fill=(30, 35, 42), anchor="mm")
        draw.text((WIDTH // 2, 355 + offset_y), ar("نظام Plugins الصريح والمحكوم"), font=get_font(FONT_IBM_BOLD, 62), fill=(22, 163, 74), anchor="mm")

    else:
        rel_t = t - 31.6
        prog = min(1.0, rel_t / 0.4)
        offset_y = int((1.0 - ease_out_back(prog)) * -40)
        draw.text((WIDTH // 2, 265 + offset_y), ar("جاهز لتطوير Odoo 20؟"), font=get_font(FONT_IBM_BOLD, 68), fill=(30, 35, 42), anchor="mm")
        draw.text((WIDTH // 2, 355 + offset_y), ar("احفظ المرجع وشاركه مع فريقك"), font=get_font(FONT_IBM_BOLD, 62), fill=(200, 75, 49), anchor="mm")

    # 3. Hero Central Floating macOS Window
    win_w, win_h = 940, 720
    win_x = (WIDTH - win_w) // 2
    win_y = 490

    t_win = ease_out_back(min(1.0, t / 0.6))
    cur_win_w = int(win_w * (0.94 + 0.06 * t_win))
    cur_win_h = int(win_h * (0.94 + 0.06 * t_win))
    cur_win_x = (WIDTH - cur_win_w) // 2
    cur_win_y = int(win_y + (1.0 - t_win) * 50)

    # Elevation Soft Shadow
    shadow = Image.new("RGBA", (cur_win_w + 80, cur_win_h + 80), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([40, 40, 40 + cur_win_w, 40 + cur_win_h], radius=34, fill=(40, 30, 20, int(38 * t_win)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(shadow, (cur_win_x - 40, cur_win_y - 20))

    # Window Container
    draw.rounded_rectangle([cur_win_x, cur_win_y, cur_win_x + cur_win_w, cur_win_y + cur_win_h], radius=28, fill=(255, 255, 255), outline=(228, 222, 214), width=2)

    # Window Title Bar & Tabs
    titlebar_h = 66
    draw.rounded_rectangle([cur_win_x, cur_win_y, cur_win_x + cur_win_w, cur_win_y + titlebar_h + 10], radius=28, fill=(250, 248, 245))
    draw.rectangle([cur_win_x, cur_win_y + titlebar_h, cur_win_x + cur_win_w, cur_win_y + titlebar_h + 1], fill=(232, 226, 218))

    # macOS window controls
    draw.ellipse([cur_win_x + 32, cur_win_y + 27, cur_win_x + 46, cur_win_y + 41], fill=(255, 95, 86))
    draw.ellipse([cur_win_x + 56, cur_win_y + 27, cur_win_x + 70, cur_win_y + 41], fill=(255, 189, 46))
    draw.ellipse([cur_win_x + 80, cur_win_y + 27, cur_win_x + 94, cur_win_y + 41], fill=(39, 201, 63))

    # Active Tab
    tab_title = "Dashboard.js — OWL 2" if t < 19.8 else "DashboardPlugin.js — OWL 3"
    draw.text((cur_win_x + cur_win_w // 2, cur_win_y + 33), tab_title, font=get_font(FONT_ARIAL_BD, 22), fill=(110, 115, 125), anchor="mm")

    content_y = cur_win_y + 90

    # 4. Animated Scene Content Inside Window
    if t < 9.6:
        # Scene 1: Legacy Code + Red Strikethrough + Animated Stamp
        card_box = [cur_win_x + 40, content_y, cur_win_x + cur_win_w - 40, content_y + 280]
        draw.rounded_rectangle(card_box, radius=18, fill=(248, 246, 242), outline=(235, 230, 222), width=1)
        
        draw.text((cur_win_x + 70, content_y + 35), "// OWL 2 Component (Odoo 17 / 18 / 19)", font=get_font(FONT_CONSOLAS_BD, 26), fill=(120, 125, 135))
        draw.text((cur_win_x + 70, content_y + 85), "export class Dashboard extends Component {", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))
        draw.text((cur_win_x + 105, content_y + 135), "setup() {", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))
        
        line_box = [cur_win_x + 90, content_y + 175, cur_win_x + cur_win_w - 90, content_y + 225]
        draw.rounded_rectangle(line_box, radius=8, fill=(254, 242, 242) if t >= 3.8 else (240, 238, 234))
        draw.text((cur_win_x + 145, content_y + 200), "const state = this.env.dashboardState;", font=get_font(FONT_CONSOLAS_BD, 29), fill=(195, 45, 45), anchor="lm")
        draw.text((cur_win_x + 105, content_y + 250), "}", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))

        # Strikethrough (t >= 4.0s when saying "أودو حذفت رسمياً")
        if t >= 4.0:
            st = min(1.0, (t - 4.0) / 0.4)
            sw = int(600 * ease_out_cubic(st))
            draw.line([(cur_win_x + 135, content_y + 200), (cur_win_x + 135 + sw, content_y + 200)], fill=(220, 38, 38), width=5)

        # Removed Banner (Spring in at t >= 4.5s)
        if t >= 4.5:
            st_prog = ease_out_back(min(1.0, (t - 4.5) / 0.5))
            bw, bh = int(820 * st_prog), int(170 * st_prog)
            bx = cur_win_x + (cur_win_w - bw) // 2
            by = content_y + 330
            draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=(254, 242, 242), outline=(252, 165, 165), width=2)
            
            draw.text((cur_win_x + cur_win_w // 2, by + 50), "[REMOVED IN ODOO 20]", font=get_font(FONT_ARIAL_BD, 34), fill=(220, 38, 38), anchor="mm")
            draw.text((cur_win_x + cur_win_w // 2, by + 115), ar("لا وجود لمتغير this.env السحري بعد الآن"), font=get_font(FONT_IBM_BOLD, 28), fill=(153, 27, 27), anchor="mm")

    elif t < 19.8:
        # Scene 2: Problem - useSubEnv & State Chaos
        card_box = [cur_win_x + 40, content_y, cur_win_x + cur_win_w - 40, content_y + 285]
        draw.rounded_rectangle(card_box, radius=18, fill=(248, 246, 242), outline=(235, 230, 222), width=1)
        
        draw.text((cur_win_x + 70, content_y + 35), "// Legacy Pattern: useSubEnv State Sharing", font=get_font(FONT_CONSOLAS_BD, 26), fill=(140, 145, 155))
        draw.text((cur_win_x + 70, content_y + 85), "// 1. Parent Component:", font=get_font(FONT_CONSOLAS, 25), fill=(80, 85, 95))
        draw.text((cur_win_x + 105, content_y + 130), "useSubEnv({ dashboardState: state });", font=get_font(FONT_CONSOLAS_BD, 28), fill=(180, 83, 9))
        draw.text((cur_win_x + 70, content_y + 185), "// 2. Child Component (Implicit & Untyped):", font=get_font(FONT_CONSOLAS, 25), fill=(80, 85, 95))
        draw.text((cur_win_x + 105, content_y + 230), "const state = this.env.dashboardState;", font=get_font(FONT_CONSOLAS_BD, 28), fill=(195, 45, 45))

        # Warning Card (Strict RTL)
        prob_y = content_y + 320
        draw.rounded_rectangle([cur_win_x + 40, prob_y, cur_win_x + cur_win_w - 40, prob_y + 180], radius=18, fill=(255, 251, 235), outline=(253, 230, 138), width=2)
        
        # Right aligned title
        draw.text((cur_win_x + cur_win_w - 75, prob_y + 50), ar("مشاكل النمط القديم:"), font=get_font(FONT_IBM_BOLD, 30), fill=(180, 83, 9), anchor="rm")
        draw.text((cur_win_x + cur_win_w - 75, prob_y + 100), ar("• تسريب البيانات عبر شجرة المكونات وتصادم الـ State"), font=get_font(FONT_IBM_BOLD, 27), fill=(120, 53, 15), anchor="rm")
        draw.text((cur_win_x + cur_win_w - 75, prob_y + 145), ar("• غياب الـ Type-Safe وصعوبة تتبع وفحص الكود"), font=get_font(FONT_IBM_BOLD, 27), fill=(120, 53, 15), anchor="rm")

    elif t < 31.6:
        # Scene 3: Solution - Plugins Architecture + Interactive Click
        card_box = [cur_win_x + 40, content_y, cur_win_x + cur_win_w - 40, content_y + 240]
        draw.rounded_rectangle(card_box, radius=18, fill=(246, 250, 247), outline=(209, 231, 214), width=1)
        
        draw.text((cur_win_x + 70, content_y + 30), "// Modern OWL 3 Plugin Architecture", font=get_font(FONT_CONSOLAS_BD, 26), fill=(21, 128, 61))
        draw.text((cur_win_x + 70, content_y + 75), "class DashboardPlugin extends Plugin { ... }", font=get_font(FONT_CONSOLAS, 27), fill=(35, 40, 48))
        draw.text((cur_win_x + 70, content_y + 125), "// Explicitly Provided at Parent:", font=get_font(FONT_CONSOLAS, 25), fill=(80, 85, 95))
        draw.text((cur_win_x + 105, content_y + 170), "providePlugins([DashboardPlugin]);", font=get_font(FONT_CONSOLAS_BD, 28), fill=(21, 128, 61))

        # Interactive Button
        btn_y = content_y + 270
        btn_w, btn_h = 520, 76
        
        # Click happens at t = 27.2s (during s4_action: "بضغطة واحدة، تستدعي usePlugin")
        is_clicking = (27.1 <= t <= 27.5)
        btn_scale = 0.94 if is_clicking else 1.0
        bw = int(btn_w * btn_scale)
        bh = int(btn_h * btn_scale)
        bx = cur_win_x + (cur_win_w - bw) // 2
        by = btn_y + (btn_h - bh) // 2

        btn_fill = (22, 163, 74) if not is_clicking else (18, 130, 60)
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=btn_fill)
        draw.text((bx + bw // 2, by + bh // 2), ar("⚡ تفعيل واستدعاء Plugin"), font=get_font(FONT_IBM_BOLD, int(28 * btn_scale)), fill=(255, 255, 255), anchor="mm")

        # Result Card Springs in at t >= 27.6s
        if t >= 27.6:
            rc_prog = ease_out_back(min(1.0, (t - 27.6) / 0.5))
            rc_w, rc_h = int(820 * rc_prog), int(175 * rc_prog)
            rc_x = cur_win_x + (cur_win_w - rc_w) // 2
            rc_y = content_y + 375
            
            draw.rounded_rectangle([rc_x, rc_y, rc_x + rc_w, rc_y + rc_h], radius=20, fill=(240, 253, 244), outline=(134, 239, 172), width=2)
            draw.text((cur_win_x + cur_win_w // 2, rc_y + 50), "const dashboard = usePlugin(DashboardPlugin);", font=get_font(FONT_CONSOLAS_BD, 29), fill=(21, 128, 61), anchor="mm")
            draw.text((cur_win_x + cur_win_w // 2, rc_y + 118), ar("عزل تام للاعتماديات  •  Type-Safe 100%  •  سرعة فائقة"), font=get_font(FONT_IBM_BOLD, 26), fill=(22, 101, 52), anchor="mm")

        # Cursor animation (25.5s to 29.5s)
        if 25.5 <= t <= 29.5:
            if t < 27.1:
                prog = ease_in_out_cubic((t - 25.5) / 1.6)
                cur_x = int(cur_win_x + cur_win_w - 70 + prog * (bx + bw // 2 - (cur_win_x + cur_win_w - 70)))
                cur_y = int(content_y + 500 + prog * (by + bh // 2 - (content_y + 500)))
                draw_cursor(draw, cur_x, cur_y, clicking=False)
            elif t <= 27.5:
                click_t = (t - 27.1) / 0.4
                draw_cursor(draw, bx + bw // 2, by + bh // 2, clicking=True, click_t=click_t)
            else:
                draw_cursor(draw, bx + bw // 2 + 15, by + bh // 2 + 25, clicking=False)

    else:
        # Scene 4: CTA & Profile (t >= 31.6s)
        cta_box_y = content_y + 20
        draw.rounded_rectangle([cur_win_x + 40, cta_box_y, cur_win_x + cur_win_w - 40, cta_box_y + 265], radius=20, fill=(248, 246, 242), outline=(235, 230, 222), width=1)
        
        draw.text((cur_win_x + cur_win_w - 75, cta_box_y + 50), ar("ملخص الترحيل إلى Odoo 20:"), font=get_font(FONT_IBM_BOLD, 30), fill=(30, 35, 42), anchor="rm")
        
        # Checkmark on the RIGHT, text flowing to the left
        draw_checkmark(draw, cur_win_x + cur_win_w - 70, cta_box_y + 105, 14, (220, 38, 38), width=3)
        draw.text((cur_win_x + cur_win_w - 95, cta_box_y + 105), ar("إيقاف الاعتماد على this.env و useSubEnv"), font=get_font(FONT_IBM_BOLD, 26), fill=(185, 28, 28), anchor="rm")

        draw_checkmark(draw, cur_win_x + cur_win_w - 70, cta_box_y + 160, 14, (22, 163, 74), width=3)
        draw.text((cur_win_x + cur_win_w - 95, cta_box_y + 160), ar("استخدام usePlugin و providePlugins الصريحة"), font=get_font(FONT_IBM_BOLD, 26), fill=(21, 128, 61), anchor="rm")

        draw_checkmark(draw, cur_win_x + cur_win_w - 70, cta_box_y + 215, 14, (35, 40, 48), width=3)
        draw.text((cur_win_x + cur_win_w - 95, cta_box_y + 215), ar("كود منظم، Type-Safe، ومحمي من تداخل الـ State"), font=get_font(FONT_IBM_BOLD, 26), fill=(35, 40, 48), anchor="rm")

        # Instagram Profile Box
        ig_y = cta_box_y + 305
        draw.rounded_rectangle([cur_win_x + 40, ig_y, cur_win_x + cur_win_w - 40, ig_y + 185], radius=20, fill=(255, 255, 255), outline=(228, 222, 214), width=2)
        
        draw.text((cur_win_x + cur_win_w // 2, ig_y + 50), "@younisobed82", font=get_font(FONT_IBM_BOLD, 40), fill=(225, 48, 108), anchor="mm")
        
        fb_w, fb_h = 460, 68
        pulse = 1.0 + 0.03 * math.sin(t * 5.0)
        pw, ph = int(fb_w * pulse), int(fb_h * pulse)
        px = cur_win_x + (cur_win_w - pw) // 2
        py = ig_y + 95 + (fb_h - ph) // 2
        
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=18, fill=(20, 24, 32))
        draw.text((cur_win_x + cur_win_w // 2, py + ph // 2), ar("متابعة للمزيد من شروحات أودو"), font=get_font(FONT_IBM_BOLD, int(26 * pulse)), fill=(255, 255, 255), anchor="mm")

    # 5. Kinetic Lower-Third Subtitles (STRICT RTL WORD ORDER)
    active_group = None
    for g in SUBTITLE_GROUPS:
        if g["start"] <= t <= g["end"]:
            active_group = g
            break

    if active_group:
        words = active_group["words"]
        font_sub = get_font(FONT_IBM_BOLD, 42)
        font_sub_en = get_font(FONT_ARIAL_BD, 40)
        
        tokens = []
        total_w = 0
        gap = 18
        
        for w in words:
            word_str = w["word"]
            if is_english(word_str):
                wt = word_str
                f_use = font_sub_en
            else:
                wt = ar(word_str)
                f_use = font_sub
                
            bbox = f_use.getbbox(wt)
            tw = bbox[2] - bbox[0]
            tokens.append({
                "raw": w,
                "text": wt,
                "w": tw,
                "font": f_use,
                "is_active": (w["start"] <= t <= w["end"] + 0.08)
            })
            total_w += tw
        total_w += gap * (len(tokens) - 1)

        # STRICT RTL PLACEMENT:
        # The entire phrase is centered around WIDTH // 2
        # Word 0 starts at the RIGHT edge and words advance to the LEFT!
        center_x = WIDTH // 2
        right_edge = center_x + total_w // 2
        sub_y = 1630
        
        cur_right = right_edge
        for tok in tokens:
            tok_left = cur_right - tok["w"]
            
            if tok["is_active"]:
                pad_x = 14
                pad_y = 8
                hl_box = [tok_left - pad_x, sub_y - 30 - pad_y, cur_right + pad_x, sub_y + 16 + pad_y]
                draw.rounded_rectangle(hl_box, radius=10, fill=(187, 247, 216)) # Mint pastel
                draw.text((tok_left, sub_y - 8), tok["text"], font=tok["font"], fill=(20, 30, 25), anchor="lm")
            else:
                draw.text((tok_left, sub_y - 8), tok["text"], font=tok["font"], fill=(60, 65, 75), anchor="lm")
                
            cur_right -= tok["w"] + gap

    return img

def export_test_frames():
    test_times = [
        ("test_master_sc1_hook.png", 3.2),
        ("test_master_sc1_removed.png", 5.8),
        ("test_master_sc2_problem.png", 13.0),
        ("test_master_sc3_click.png", 27.3),
        ("test_master_sc3_result.png", 29.5),
        ("test_master_sc4_cta.png", 34.5)
    ]
    print("Exporting calm RTL test frames...")
    for filename, t in test_times:
        img = render_frame_by_time(t)
        out_p = FRAMES_DIR / filename
        img.save(out_p)
        print(f"Saved: {out_p}")

def render_full_video():
    mixed_audio = PROJECT_DIR / "mixed_calm_rtl_audio.wav"

    print("\n--- Audio Mixing ---")
    bgm_path = SFX_DIR / "lofi_ambient.wav"
    pop_sfx = SFX_DIR / "pop.wav"
    reject_sfx = SFX_DIR / "reject_cancel.wav"
    slide_sfx = SFX_DIR / "paper_slide.wav"
    click_sfx = SFX_DIR / "click.wav"
    chime_sfx = SFX_DIR / "code_success_chime.wav"

    # Exact Foley timing:
    # pop at t=0.35s
    # reject at t=4.0s
    # slide at t=9.6s
    # click at t=27.2s
    # chime at t=27.6s
    audio_filter = (
        "[1:a]volume=0.063,aloop=loop=-1:size=2e+09[bgm];"
        "[2:a]volume=0.12,adelay=350|350[s_pop];"
        "[3:a]volume=0.16,adelay=4000|4000[s_rej];"
        "[4:a]volume=0.12,adelay=9600|9600[s_sld];"
        "[5:a]volume=0.20,adelay=27200|27200[s_clk];"
        "[6:a]volume=0.16,adelay=27600|27600[s_chm];"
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
    subprocess.run(audio_cmd, check=True)
    print(f"Master calm RTL audio generated: {mixed_audio}")

    print("\n--- Streaming to FFmpeg ---")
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
    print(f"\nFinal calm RTL reel exported: {FINAL_VIDEO}")

if __name__ == "__main__":
    export_test_frames()
    render_full_video()
