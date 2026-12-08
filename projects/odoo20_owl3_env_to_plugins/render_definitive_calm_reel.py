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
VOICE_DIR = PROJECT_DIR / "voice_coherent"
OUTPUT_DIR = Path(r"D:\motion_graphics_reels\output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_DIR = PROJECT_DIR / "verify_frames_definitive"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")
ICONS_DIR = Path(r"D:\motion_graphics_reels\assets\icons\png")

VOICE_MASTERED = VOICE_DIR / "younis_coherent_mastered.wav"
WORDS_JSON = VOICE_DIR / "words.json"
SECTIONS_JSON = VOICE_DIR / "sections.json"
FINAL_VIDEO = OUTPUT_DIR / "younis_odoo20_owl3_definitive_calm.mp4"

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

# Icons
ICON_ODOO = Image.open(ICONS_DIR / "odoo.png").convert("RGBA").resize((38, 38), Image.Resampling.LANCZOS)
ICON_JS = Image.open(ICONS_DIR / "javascript.png").convert("RGBA").resize((30, 30), Image.Resampling.LANCZOS)
ICON_TS = Image.open(ICONS_DIR / "typescript.png").convert("RGBA").resize((30, 30), Image.Resampling.LANCZOS)
ICON_SHIELD = Image.open(ICONS_DIR / "shield_check.png").convert("RGBA").resize((36, 36), Image.Resampling.LANCZOS)
ICON_ZAP = Image.open(ICONS_DIR / "zap.png").convert("RGBA").resize((36, 36), Image.Resampling.LANCZOS)
ICON_VERIFIED = Image.open(ICONS_DIR / "check_circle.png").convert("RGBA").resize((28, 28), Image.Resampling.LANCZOS)
ICON_CODE = Image.open(ICONS_DIR / "code.png").convert("RGBA").resize((32, 32), Image.Resampling.LANCZOS)

# Vector Doodles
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

def draw_cross(draw, cx, cy, size, color, width=3):
    draw.line([(cx - size, cy - size), (cx + size, cy + size)], fill=color, width=width)
    draw.line([(cx - size, cy + size), (cx + size, cy - size)], fill=color, width=width)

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

# Window Dimensions & Static Shadow Precomputation
WIN_W, WIN_H = 940, 720
WIN_X = (WIDTH - WIN_W) // 2
WIN_Y = 490

STATIC_SHADOW = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
_sdraw = ImageDraw.Draw(STATIC_SHADOW)
_sdraw.rounded_rectangle(
    [WIN_X, WIN_Y + 16, WIN_X + WIN_W, WIN_Y + WIN_H + 16],
    radius=28,
    fill=(0, 0, 0, 35)
)
STATIC_SHADOW = STATIC_SHADOW.filter(ImageFilter.GaussianBlur(24))

# Load words alignment and sections
with open(WORDS_JSON, "r", encoding="utf-8") as f:
    WORDS = json.load(f)

with open(SECTIONS_JSON, "r", encoding="utf-8") as f:
    SECTIONS = json.load(f)

TOTAL_DURATION = 41.5  # 40.616s speech + ~0.88s tail hold
TOTAL_FRAMES = int(TOTAL_DURATION * FPS)

# Group words into subtitle phrases (3-4 words max) strictly respecting section boundaries
SUBTITLE_GROUPS = []
cur_group = []
cur_section = None

for w in WORDS:
    if cur_section is not None and w["section"] != cur_section:
        if cur_group:
            SUBTITLE_GROUPS.append({
                "words": cur_group,
                "start": cur_group[0]["start"],
                "end": cur_group[-1]["end"] + 0.30
            })
            cur_group = []
            
    cur_section = w["section"]
    cur_group.append(w)
    
    if len(cur_group) >= 3 or w["word"] in ["OWL 3", "this.env", "العامة", "والمحكوم", "تماماً", "Odoo"]:
        SUBTITLE_GROUPS.append({
            "words": cur_group,
            "start": cur_group[0]["start"],
            "end": cur_group[-1]["end"] + 0.30
        })
        cur_group = []

if cur_group:
    SUBTITLE_GROUPS.append({
        "words": cur_group,
        "start": cur_group[0]["start"],
        "end": cur_group[-1]["end"] + 0.30
    })

print(f"Total Subtitle Groups: {len(SUBTITLE_GROUPS)} across {TOTAL_DURATION}s")

def render_frame_by_time(t: float) -> Image.Image:
    # 1. Background: Warm cream (#F7F4EE)
    img = Image.new("RGBA", (WIDTH, HEIGHT), (247, 244, 238, 255))
    draw = ImageDraw.Draw(img)

    # 2. Architectural Dot Grid with smooth horizontal drift
    dot_spacing = 46
    dot_offset_x = (t * 7.5) % dot_spacing
    dot_color = (218, 212, 202, 160)
    for y in range(0, HEIGHT, dot_spacing):
        for x in range(int(-dot_spacing + dot_offset_x), WIDTH + dot_spacing, dot_spacing):
            draw.ellipse([x - 1, y - 1, x + 1, y + 1], fill=dot_color)

    # 3. Corner Accent Doodles
    sp_t = (math.sin(t * 2.8) + 1.0) / 1.5
    sp_size = 14 + int(sp_t * 6)
    draw_sparkle(draw, 140, 200, sp_size, (217, 119, 87, 210))
    draw_asterisk(draw, 940, 220, 18, (217, 160, 90, 210))
    draw_sparkle(draw, 120, 1520, 13, (16, 185, 129, 180))
    draw_asterisk(draw, 950, 1540, 17, (217, 119, 87, 180))

    # Scene boundaries based on sections.json:
    # Scene 1 (Hook & Strike): 0.0s - 10.25s
    # Scene 2 (Problem): 10.25s - 20.50s
    # Scene 3 (Solution & Action): 20.50s - 33.05s
    # Scene 4 (CTA): 33.05s - 41.5s

    # Top Hook Headline (Pure English "Odoo", RTL order)
    if t < 10.25:
        # Hook Headline
        # Line 1: Odoo حذفت رسمياً أهم ميزة
        # Line 2: وداعاً لـ this.env في Odoo 20!
        h_font = get_font(FONT_IBM_BOLD, 68)
        
        line1_text = ar("حذفت رسمياً أهم ميزة")
        w_ar1 = draw.textlength(line1_text, font=h_font)
        w_odoo = draw.textlength("Odoo", font=h_font)
        gap = 18
        total_w1 = w_ar1 + gap + w_odoo
        start_x1 = (WIDTH - total_w1) // 2
        
        draw.text((start_x1, 260), "Odoo", font=h_font, fill=(30, 35, 42))
        draw.text((start_x1 + w_odoo + gap, 260), line1_text, font=h_font, fill=(30, 35, 42))

        # Line 2: "وداعاً لـ this.env في Odoo 20!"
        h2_font = get_font(FONT_IBM_BOLD, 64)
        t_wadaa = ar("وداعاً لـ")
        t_env = "this.env"
        t_fi = ar("في")
        t_odoo20 = "Odoo 20!"
        
        w_wadaa = draw.textlength(t_wadaa, font=h2_font)
        w_env = draw.textlength(t_env, font=h2_font)
        w_fi = draw.textlength(t_fi, font=h2_font)
        w_o20 = draw.textlength(t_odoo20, font=h2_font)
        total_w2 = w_wadaa + gap + w_env + gap + w_fi + gap + w_o20
        start_x2 = (WIDTH - total_w2) // 2
        
        draw.text((start_x2, 345), t_odoo20, font=h2_font, fill=(200, 75, 49))
        draw.text((start_x2 + w_o20 + gap, 345), t_fi, font=h2_font, fill=(200, 75, 49))
        draw.text((start_x2 + w_o20 + gap + w_fi + gap, 345), t_env, font=h2_font, fill=(200, 75, 49))
        draw.text((start_x2 + w_o20 + gap + w_fi + gap + w_env + gap, 345), t_wadaa, font=h2_font, fill=(200, 75, 49))

    elif t < 20.50:
        # Scene 2 Headline: "المشكلة في المعمارية السابقة" / "فوضى وتداخل في الـ State العامة"
        h_font = get_font(FONT_IBM_BOLD, 66)
        l1 = ar("المشكلة في المعمارية السابقة")
        l2 = ar("فوضى وتداخل في الـ State العامة")
        draw.text((WIDTH // 2, 260), l1, font=h_font, fill=(30, 35, 42), anchor="mt")
        draw.text((WIDTH // 2, 345), l2, font=h_font, fill=(200, 75, 49), anchor="mt")

    elif t < 33.05:
        # Scene 3 Headline: "الحل الحديث في إطار OWL 3" / "نظام Plugins الصريح والمحكوم"
        h_font = get_font(FONT_IBM_BOLD, 66)
        t_hal = ar("الحل الحديث في إطار")
        t_owl = "OWL 3"
        w_hal = draw.textlength(t_hal, font=h_font)
        w_owl = draw.textlength(t_owl, font=h_font)
        tot_w = w_hal + 18 + w_owl
        st_x = (WIDTH - tot_w) // 2
        draw.text((st_x, 260), t_owl, font=h_font, fill=(30, 35, 42))
        draw.text((st_x + w_owl + 18, 260), t_hal, font=h_font, fill=(30, 35, 42))

        # Line 2: "نظام Plugins الصريح والمحكوم"
        t_nizam = ar("نظام")
        t_plug = "Plugins"
        t_sareeh = ar("الصريح والمحكوم")
        w_niz = draw.textlength(t_nizam, font=h_font)
        w_plu = draw.textlength(t_plug, font=h_font)
        w_sar = draw.textlength(t_sareeh, font=h_font)
        tot_w2 = w_niz + 16 + w_plu + 16 + w_sar
        st_x2 = (WIDTH - tot_w2) // 2
        draw.text((st_x2, 345), t_sareeh, font=h_font, fill=(22, 163, 74))
        draw.text((st_x2 + w_sar + 16, 345), t_plug, font=h_font, fill=(22, 163, 74))
        draw.text((st_x2 + w_sar + 16 + w_plu + 16, 345), t_nizam, font=h_font, fill=(22, 163, 74))

    else:
        # Scene 4 Headline (CTA): "جاهز لتطوير Odoo 20؟" / "احفظ المرجع وشاركه مع فريقك"
        h_font = get_font(FONT_IBM_BOLD, 66)
        t_jahiz = ar("جاهز لتطوير")
        t_o20 = "Odoo 20؟"
        w_j = draw.textlength(t_jahiz, font=h_font)
        w_o = draw.textlength(t_o20, font=h_font)
        tot = w_j + 18 + w_o
        sx = (WIDTH - tot) // 2
        draw.text((sx, 260), t_o20, font=h_font, fill=(30, 35, 42))
        draw.text((sx + w_o + 18, 260), t_jahiz, font=h_font, fill=(30, 35, 42))
        draw.text((WIDTH // 2, 345), ar("احفظ المرجع وشاركه مع فريقك"), font=h_font, fill=(200, 75, 49), anchor="mt")

    # 4. Central Hero macOS Window
    win_scale = ease_out_back(min(1.0, t / 0.55)) if t < 0.6 else 1.0
    cur_win_w = int(WIN_W * win_scale)
    cur_win_h = int(WIN_H * win_scale)
    cur_win_x = WIN_X + (WIN_W - cur_win_w) // 2
    cur_win_y = WIN_Y + (WIN_H - cur_win_h) // 2

    # Drop Shadow (Fast cached for t >= 0.6s)
    if t >= 0.6:
        img.paste(STATIC_SHADOW, (0, 0), STATIC_SHADOW)
    else:
        shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        sdraw.rounded_rectangle(
            [cur_win_x, cur_win_y + 16, cur_win_x + cur_win_w, cur_win_y + cur_win_h + 16],
            radius=28,
            fill=(0, 0, 0, 35)
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(24))
        img.paste(shadow, (0, 0), shadow)
    draw = ImageDraw.Draw(img)

    # Window Body
    draw.rounded_rectangle(
        [cur_win_x, cur_win_y, cur_win_x + cur_win_w, cur_win_y + cur_win_h],
        radius=28,
        fill=(255, 255, 255, 255),
        outline=(228, 222, 214, 255),
        width=2
    )

    # Window Top Bar
    draw.ellipse([cur_win_x + 28, cur_win_y + 26, cur_win_x + 42, cur_win_y + 40], fill=(239, 68, 68))
    draw.ellipse([cur_win_x + 48, cur_win_y + 26, cur_win_x + 62, cur_win_y + 40], fill=(245, 158, 11))
    draw.ellipse([cur_win_x + 68, cur_win_y + 26, cur_win_x + 82, cur_win_y + 40], fill=(16, 185, 129))
    draw.line([(cur_win_x, cur_win_y + 66), (cur_win_x + cur_win_w, cur_win_y + 66)], fill=(238, 234, 228), width=1)

    # Odoo logo at top right of window
    img.paste(ICON_ODOO, (cur_win_x + cur_win_w - 68, cur_win_y + 16), ICON_ODOO)

    # Window active file tab
    if t < 20.50:
        img.paste(ICON_JS, (cur_win_x + 280, cur_win_y + 20), ICON_JS)
        draw.text((cur_win_x + 318, cur_win_y + 24), "Dashboard.js — OWL 2", font=get_font(FONT_ARIAL_BD, 21), fill=(70, 75, 85))
    elif t < 33.05:
        img.paste(ICON_TS, (cur_win_x + 280, cur_win_y + 20), ICON_TS)
        draw.text((cur_win_x + 318, cur_win_y + 24), "DashboardPlugin.ts — OWL 3", font=get_font(FONT_ARIAL_BD, 21), fill=(70, 75, 85))
    else:
        img.paste(ICON_TS, (cur_win_x + 280, cur_win_y + 20), ICON_TS)
        draw.text((cur_win_x + 318, cur_win_y + 24), "MigrationGuide.ts — Odoo 20", font=get_font(FONT_ARIAL_BD, 21), fill=(70, 75, 85))

    # --- Scene 1 & 2: Legacy this.env & Problem ---
    if t < 20.50:
        box_x1 = cur_win_x + 34
        box_y1 = cur_win_y + 90
        box_x2 = cur_win_x + cur_win_w - 34
        box_y2 = cur_win_y + 380
        draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2], radius=16, fill=(250, 249, 247), outline=(232, 226, 218), width=1)

        c_font = get_font(FONT_CONSOLAS, 23)
        c_font_bd = get_font(FONT_CONSOLAS_BD, 23)

        draw.text((box_x1 + 28, box_y1 + 28), "// OWL 2 Component (Odoo 17 / 18 / 19)", font=c_font, fill=(108, 117, 125))
        draw.text((box_x1 + 28, box_y1 + 72), "export class Dashboard extends Component {", font=c_font, fill=(24, 26, 30))
        draw.text((box_x1 + 60, box_y1 + 116), "setup() {", font=c_font, fill=(24, 26, 30))

        draw.rounded_rectangle([box_x1 + 48, box_y1 + 154, box_x2 - 48, box_y1 + 202], radius=8, fill=(243, 241, 238))
        draw.text((box_x1 + 100, box_y1 + 168), "const state = this.env.dashboardState;", font=c_font_bd, fill=(185, 28, 28))
        draw.text((box_x1 + 60, box_y1 + 224), "}", font=c_font, fill=(24, 26, 30))

        # Red strike line through this.env at t >= 8.48s (when he says "وهي this.env")
        if t >= 8.48:
            strike_p = min(1.0, (t - 8.48) / 0.40)
            x_st = box_x1 + 90
            x_en = box_x1 + 90 + int((box_x2 - box_x1 - 180) * strike_p)
            draw.line([(x_st, box_y1 + 178), (x_en, box_y1 + 178)], fill=(220, 38, 38), width=4)

        card_y = cur_win_y + 420
        if t >= 8.48 and t < 10.25:
            draw.rounded_rectangle([box_x1 + 20, card_y, box_x2 - 20, card_y + 140], radius=16, fill=(254, 242, 242), outline=(252, 165, 165), width=2)
            draw.text((cur_win_x + cur_win_w // 2, card_y + 40), "[REMOVED IN ODOO 20]", font=get_font(FONT_ARIAL_BD, 28), fill=(220, 38, 38), anchor="mm")
            draw.text((cur_win_x + cur_win_w // 2, card_y + 95), ar("لا وجود لمتغير this.env السحري بعد الآن"), font=get_font(FONT_IBM_BOLD, 26), fill=(153, 27, 27), anchor="mm")
        
        elif t >= 10.25:
            draw.rounded_rectangle([box_x1 + 20, card_y, box_x2 - 20, card_y + 240], radius=16, fill=(255, 251, 235), outline=(252, 211, 77), width=2)
            draw.text((cur_win_x + cur_win_w // 2, card_y + 36), ar("لماذا تم إلغاء this.env؟"), font=get_font(FONT_IBM_BOLD, 28), fill=(180, 83, 9), anchor="mm")
            
            p_items = [
                "فوضى الـ Global State: أي موديول يقدر يعدل بدون تتبع",
                "غياب الـ Type-Safe: أخطاء برمجية خفية أثناء التشغيل",
                "صعوبة الترحيل والصيانة في المشاريع الكبيرة"
            ]
            for p_i, item_t in enumerate(p_items):
                iy = card_y + 85 + p_i * 48
                draw_cross(draw, box_x2 - 50, iy, 8, (220, 38, 38), width=3)
                draw.text((box_x2 - 75, iy), ar(item_t), font=get_font(FONT_IBM_BOLD, 23), fill=(60, 65, 75), anchor="rm")

    # --- Scene 3: OWL 3 Plugin Solution & Action (20.50s - 33.05s) ---
    elif t < 33.05:
        box_x1 = cur_win_x + 34
        box_y1 = cur_win_y + 90
        box_x2 = cur_win_x + cur_win_w - 34
        box_y2 = cur_win_y + 300
        draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2], radius=16, fill=(240, 253, 244), outline=(187, 247, 208), width=1)

        c_font = get_font(FONT_CONSOLAS, 23)
        c_font_bd = get_font(FONT_CONSOLAS_BD, 23)

        draw.text((box_x1 + 28, box_y1 + 24), "// Modern OWL 3 Plugin Architecture", font=c_font, fill=(22, 101, 52))
        draw.text((box_x1 + 28, box_y1 + 68), "class DashboardPlugin extends Plugin { ... }", font=c_font, fill=(24, 26, 30))
        draw.text((box_x1 + 28, box_y1 + 112), "// Explicitly Provided at Parent:", font=c_font, fill=(108, 117, 125))
        draw.text((box_x1 + 60, box_y1 + 154), "providePlugins([DashboardPlugin]);", font=c_font_bd, fill=(22, 101, 52))

        # Button: "تفعيل واستدعاء Plugin"
        btn_y = cur_win_y + 330
        btn_w, btn_h = 460, 64
        btn_x = cur_win_x + (cur_win_w - btn_w) // 2

        # Click at t = 28.7s (when he says "usePlugin" in action section)
        clicking = (28.7 <= t <= 29.3)
        click_t = (t - 28.7) / 0.6 if clicking else 0.0
        btn_scale = 0.94 if clicking else 1.0

        b_w = int(btn_w * btn_scale)
        b_h = int(btn_h * btn_scale)
        b_x = btn_x + (btn_w - b_w) // 2
        b_y = btn_y + (btn_h - b_h) // 2

        draw.rounded_rectangle([b_x, b_y, b_x + b_w, b_y + b_h], radius=18, fill=(22, 163, 74))
        draw.text((cur_win_x + cur_win_w // 2, btn_y + btn_h // 2), ar("تفعيل واستدعاء Plugin"), font=get_font(FONT_IBM_BOLD, 24), fill=(255, 255, 255), anchor="mm")

        # Result box pops up at t >= 29.3s
        if t >= 29.3:
            res_scale = ease_out_back(min(1.0, (t - 29.3) / 0.35))
            res_w = int((WIN_W - 120) * res_scale)
            res_h = int(150 * res_scale)
            res_x = cur_win_x + (cur_win_w - res_w) // 2
            res_y = cur_win_y + 420

            draw.rounded_rectangle([res_x, res_y, res_x + res_w, res_y + res_h], radius=16, fill=(240, 253, 244), outline=(134, 239, 172), width=2)
            
            img.paste(ICON_SHIELD, (res_x + 36, res_y + 26), ICON_SHIELD)
            draw.text((res_x + 85, res_y + 44), "const dashboard = usePlugin(DashboardPlugin);", font=c_font_bd, fill=(22, 101, 52), anchor="lm")
            img.paste(ICON_ZAP, (res_x + res_w - 72, res_y + 26), ICON_ZAP)

            feats = ar("عزل تام للاعتماديات  •  Type-Safe 100%  •  سرعة فائقة")
            draw.text((cur_win_x + cur_win_w // 2, res_y + 105), feats, font=get_font(FONT_IBM_BOLD, 22), fill=(22, 101, 52), anchor="mm")

        # Cursor animation (moves to button from 27.2s to 28.7s, clicks, moves away)
        if 27.0 <= t <= 31.5:
            if t < 28.7:
                cur_p = ease_in_out_cubic((t - 27.0) / 1.7)
                cx = int(cur_win_x + 180 + (btn_x + btn_w // 2 - cur_win_x - 180) * cur_p)
                cy = int(cur_win_y + 540 + (btn_y + btn_h // 2 - cur_win_y - 540) * cur_p)
            elif t <= 29.4:
                cx = btn_x + btn_w // 2
                cy = btn_y + btn_h // 2
            else:
                cur_p = ease_out_cubic(min(1.0, (t - 29.4) / 1.5))
                cx = int(btn_x + btn_w // 2 + 160 * cur_p)
                cy = int(btn_y + btn_h // 2 + 120 * cur_p)
            draw_cursor(draw, cx, cy, clicking=clicking, click_t=click_t)

    # --- Scene 4: Sleek Verified Developer CTA (33.05s - 41.5s) ---
    else:
        # Top card: Clean migration checklist
        box_x1 = cur_win_x + 34
        box_y1 = cur_win_y + 90
        box_x2 = cur_win_x + cur_win_w - 34
        box_y2 = cur_win_y + 360
        draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2], radius=16, fill=(250, 249, 247), outline=(232, 226, 218), width=1)

        draw.text((box_x2 - 36, box_y1 + 36), ar(":Odoo 20 ملخص الترحيل إلى"), font=get_font(FONT_IBM_BOLD, 28), fill=(24, 26, 30), anchor="rm")
        
        c_items = [
            ("إيقاف الاعتماد على this.env و useSubEnv", (220, 38, 38)),
            ("استخدام providePlugins و usePlugin الصريحة", (22, 163, 74)),
            ("كود منظم، Type-Safe، ومحمي من تداخل الـ State", (24, 26, 30))
        ]
        for c_i, (item_t, col) in enumerate(c_items):
            iy = box_y1 + 95 + c_i * 48
            draw_checkmark(draw, box_x2 - 50, iy, 20, col, width=3)
            draw.text((box_x2 - 80, iy), ar(item_t), font=get_font(FONT_IBM_BOLD, 23), fill=col, anchor="rm")

        # Bottom section: Sleek Verified Developer Profile Card
        prof_y = cur_win_y + 395
        prof_h = 280
        draw.rounded_rectangle([box_x1, prof_y, box_x2, prof_y + prof_h], radius=20, fill=(255, 255, 255), outline=(228, 222, 214), width=1)

        # Developer Avatar: Sleek dark circle with code icon and verified check
        avatar_cx = cur_win_x + cur_win_w // 2
        avatar_cy = prof_y + 60
        draw.ellipse([avatar_cx - 42, avatar_cy - 42, avatar_cx + 42, avatar_cy + 42], fill=(24, 26, 30))
        
        img.paste(ICON_CODE, (avatar_cx - 16, avatar_cy - 16), ICON_CODE)
        img.paste(ICON_VERIFIED, (avatar_cx + 18, avatar_cy + 16), ICON_VERIFIED)

        draw.text((avatar_cx, prof_y + 125), "@younisobed82", font=get_font(FONT_IBM_BOLD, 36), fill=(225, 48, 108), anchor="mm")
        draw.text((avatar_cx, prof_y + 165), ar("استشاري ومطور أنظمة Odoo و AI"), font=get_font(FONT_IBM_BOLD, 22), fill=(100, 116, 139), anchor="mm")

        # Sleek Follow Button (with Odoo in English)
        btn_w, btn_h = 420, 56
        btn_x = cur_win_x + (cur_win_w - btn_w) // 2
        btn_y = prof_y + 200

        pulse = 1.0 + 0.02 * math.sin((t - 38.5) * 5.0)
        p_w = int(btn_w * pulse)
        p_h = int(btn_h * pulse)
        p_x = btn_x + (btn_w - p_w) // 2
        p_y = btn_y + (btn_h - p_h) // 2

        draw.rounded_rectangle([p_x, p_y, p_x + p_w, p_y + p_h], radius=16, fill=(24, 26, 30))
        b_ar = ar("متابعة للمزيد من شروحات")
        w_bar = draw.textlength(b_ar, font=get_font(FONT_IBM_BOLD, 22))
        w_bodo = draw.textlength("Odoo", font=get_font(FONT_IBM_BOLD, 22))
        st_bx = p_x + (p_w - (w_bar + 12 + w_bodo)) // 2
        draw.text((st_bx, p_y + p_h // 2), "Odoo", font=get_font(FONT_IBM_BOLD, 22), fill=(255, 255, 255), anchor="lm")
        draw.text((st_bx + w_bodo + 12, p_y + p_h // 2), b_ar, font=get_font(FONT_IBM_BOLD, 22), fill=(255, 255, 255), anchor="lm")

    # 5. Kinetic Lower-Third Subtitles (STRICT RTL ORDER & English "Odoo")
    sub_y = 1630
    active_group = None
    for g in SUBTITLE_GROUPS:
        if g["start"] <= t <= g["end"]:
            active_group = g
            break

    if active_group:
        g_words = active_group["words"]
        gap = 18

        tokens = []
        for w_item in g_words:
            w_str = w_item["word"]
            if is_english(w_str):
                f = get_font(FONT_CONSOLAS_BD, 42)
                t_render = w_str
            else:
                f = get_font(FONT_IBM_BOLD, 46)
                t_render = ar(w_str)
            
            w_px = draw.textlength(t_render, font=f)
            tokens.append({
                "raw": w_str,
                "text": t_render,
                "is_eng": is_english(w_str),
                "font": f,
                "w": w_px,
                "start": w_item["start"],
                "end": w_item["end"]
            })

        total_phrase_w = sum(tok["w"] for tok in tokens) + gap * (len(tokens) - 1)
        phrase_right = (WIDTH + total_phrase_w) // 2

        cur_right = phrase_right
        for tok in tokens:
            tok_left = cur_right - tok["w"]
            is_active = (tok["start"] <= t <= tok["end"] + 0.12)

            if is_active:
                pad_x = 14
                pad_y = 8
                draw.rounded_rectangle(
                    [tok_left - pad_x, sub_y - pad_y - 20, tok_left + tok["w"] + pad_x, sub_y + pad_y + 18],
                    radius=12,
                    fill=(187, 247, 216)
                )
                if tok["is_eng"]:
                    draw.text((tok_left, sub_y - 4), tok["text"], font=tok["font"], fill=(15, 23, 42), anchor="lm")
                else:
                    draw.text((tok_left, sub_y - 8), tok["text"], font=tok["font"], fill=(15, 23, 42), anchor="lm")
            else:
                if tok["is_eng"]:
                    pad_x = 10
                    draw.rounded_rectangle(
                        [tok_left - pad_x, sub_y - 18, tok_left + tok["w"] + pad_x, sub_y + 16],
                        radius=8,
                        fill=(238, 234, 228)
                    )
                    draw.text((tok_left, sub_y - 4), tok["text"], font=tok["font"], fill=(30, 41, 59), anchor="lm")
                else:
                    draw.text((tok_left, sub_y - 8), tok["text"], font=tok["font"], fill=(60, 65, 75), anchor="lm")
                
            cur_right -= tok["w"] + gap

    return img

def export_test_frames():
    test_times = [
        ("test_def_sc1_hook.png", 2.5),
        ("test_def_sc1_strike.png", 10.2),
        ("test_def_sc2_problem.png", 16.5),
        ("test_def_sc3_plugins.png", 26.5),
        ("test_def_sc3_click.png", 33.5),
        ("test_def_sc3_result.png", 35.5),
        ("test_def_sc4_cta.png", 41.5)
    ]
    print("Exporting definitive calm test frames...")
    for filename, t in test_times:
        img = render_frame_by_time(t)
        out_p = FRAMES_DIR / filename
        img.save(out_p)
        print(f"Saved: {out_p}")

def render_full_video():
    mixed_audio = PROJECT_DIR / "mixed_definitive_audio.wav"

    print("\n--- Audio Mixing via AudioProductionEngine (AudioMixer) ---")
    scripts_dir = str(Path(r"D:\motion_graphics_reels\scripts"))
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from audio_engine import AudioMixer, SFXCue

    bgm_path = SFX_DIR / "lofi_ambient.wav"
    sfx_cues = [
        SFXCue(SFX_DIR / "pop.wav", delay_ms=350, volume=0.12),
        SFXCue(SFX_DIR / "reject_cancel.wav", delay_ms=8500, volume=0.16),
        SFXCue(SFX_DIR / "paper_slide.wav", delay_ms=10250, volume=0.12),
        SFXCue(SFX_DIR / "tech_hud_ping.wav", delay_ms=20500, volume=0.14),
        SFXCue(SFX_DIR / "click.wav", delay_ms=28700, volume=0.20),
        SFXCue(SFX_DIR / "code_success_chime.wav", delay_ms=29300, volume=0.16),
    ]

    AudioMixer.mix(
        voice_path=VOICE_MASTERED,
        output_path=mixed_audio,
        bgm_path=bgm_path,
        sfx_cues=sfx_cues,
        voice_volume=1.0,
        bgm_volume=0.063,
        enable_ducking=True,
        master_fade_in_s=0.0,
        master_fade_out_s=0.35,
        normalize_final=True,
        target_lufs=-14.0,
        true_peak_db=-1.5,
    )
    print(f"Master definitive audio generated: {mixed_audio}")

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
    print(f"\nFinal definitive calm reel exported: {FINAL_VIDEO}")

if __name__ == "__main__":
    export_test_frames()
    render_full_video()
