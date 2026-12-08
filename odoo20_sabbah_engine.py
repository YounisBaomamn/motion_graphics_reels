# -*- coding: utf-8 -*-
"""
High-End Tech Motion Graphics Reels Engine (Sabbah / Viral Tech Style)
Designed for Eng. Younis | Topic: New Features of Odoo 20
Features:
- Technical grid paper background (authentic @sabbah.mkt aesthetic)
- Episodic header pill (ODOO 20 • ARCHITECTURE & ENTERPRISE)
- Dynamic titles with yellow marker highlight (<mark> effect)
- Interactive visual mockups:
  * Scene 1: Odoo 20 central node + 4 branching floating cards with dashed connectors
  * Scene 2: macOS Code Terminal with syntax-highlighted Python + tilted sticker + metric pill
  * Scene 3: macOS Browser window showing OWL Kanban cards + tilted sticker + metric pill
  * Scene 4: 3-step AI & Automation pipeline flow with icons & checkmarks
  * Scene 5: VIP Callout Card with Odoo 20 Branding & CTA button
- Multi-track SFX (Whoosh, Pop, Ding, Click) + Soft Ducked Lo-Fi Ambient BGM
- 100% Arabic text fidelity via IBM Plex Sans Arabic Bold
"""

import os
import sys
import math
import wave
import json
import asyncio
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Tuple
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_ARABIC = True
except ImportError:
    HAS_ARABIC = False

import edge_tts

BASE_DIR = Path(r"D:\motion_graphics_reels")
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
SFX_DIR = BASE_DIR / "assets" / "sfx"
IMAGES_DIR = ASSETS_DIR / "images"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "projects" / "odoo20_sabbah_temp"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

FFMPEG_PATH = "ffmpeg"

def shape_ar(text: str) -> str:
    if not text or not HAS_ARABIC:
        return text
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

def ease_out_back(x: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * math.pow(x - 1, 3) + c1 * math.pow(x - 1, 2)

def ease_in_cubic(x: float) -> float:
    return x * x * x

def get_audio_duration(audio_path: str) -> float:
    cmd = [FFMPEG_PATH, "-i", str(audio_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            try:
                parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
                return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
            except Exception:
                pass
    return 5.0

class SabbahStyleReelsEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Load verified Arabic fonts
        ibm_font_path = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        self.font_hero = ImageFont.truetype(ibm_font_path, 66)
        self.font_title = ImageFont.truetype(ibm_font_path, 54)
        self.font_badge = ImageFont.truetype(ibm_font_path, 30)
        self.font_pill = ImageFont.truetype(ibm_font_path, 28)
        self.font_code = ImageFont.truetype(ibm_font_path, 26)
        self.font_sticker = ImageFont.truetype(ibm_font_path, 32)
        self.font_source = ImageFont.truetype(ibm_font_path, 20)
        
        # Load grid background
        bg_path = IMAGES_DIR / "grid_bg.jpg"
        self.bg_image = Image.open(bg_path).convert("RGBA")
        
    def draw_yellow_highlight(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, cx: int, cy: int, padding=(24, 8)):
        shaped = shape_ar(text)
        bbox = draw.textbbox((0, 0), shaped, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x0, y0 = cx - tw // 2, cy - th // 2
        # Pastel canary yellow highlight
        draw.rounded_rectangle([x0 - padding[0], y0 - padding[1] + 4, x0 + tw + padding[0], y0 + th + padding[1] + 4], radius=14, fill=(254, 240, 138))
        draw.text((x0, y0), shaped, font=font, fill=(17, 24, 39))

    def draw_plain_title(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, cx: int, cy: int):
        shaped = shape_ar(text)
        bbox = draw.textbbox((0, 0), shaped, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((cx - tw // 2, cy - th // 2), shaped, font=font, fill=(17, 24, 39))

    def draw_mac_window(self, draw: ImageDraw.Draw, x: int, y: int, w: int, h: int, title: str):
        # Window Shadow
        draw.rounded_rectangle([x + 6, y + 12, x + w + 6, y + h + 12], radius=24, fill=(209, 213, 219))
        # Window Body
        draw.rounded_rectangle([x, y, x + w, y + h], radius=24, fill=(17, 24, 39), outline=(55, 65, 81), width=2)
        # Header bar
        header_h = 60
        draw.rounded_rectangle([x, y, x + w, y + header_h], radius=24, fill=(31, 41, 55))
        draw.rectangle([x, y + 24, x + w, y + header_h], fill=(31, 41, 55))
        # Traffic lights
        draw.ellipse([x + 24, y + 22, x + 40, y + 38], fill=(239, 68, 68))
        draw.ellipse([x + 48, y + 22, x + 64, y + 38], fill=(245, 158, 11))
        draw.ellipse([x + 72, y + 22, x + 88, y + 38], fill=(34, 197, 94))
        # Title
        draw.text((x + 110, y + 16), title, font=self.font_pill, fill=(156, 163, 175))

    def draw_tilted_sticker(self, im: Image.Image, text: str, cx: int, cy: int, angle: float = -6.0, bg_color=(254, 240, 138)):
        sw, sh = 360, 84
        stk = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stk)
        sdraw.rounded_rectangle([4, 4, sw - 4, sh - 4], radius=18, fill=bg_color, outline=(234, 179, 8), width=3)
        st = shape_ar(text)
        tb = sdraw.textbbox((0, 0), st, font=self.font_sticker)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        sdraw.text(((sw - tw) // 2, (sh - th) // 2 - 4), st, font=self.font_sticker, fill=(17, 24, 39))
        rot = stk.rotate(angle, resample=Image.BICUBIC, expand=True)
        im.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)

    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # Scene 1: Odoo 20 Overview Diagram
        # Title
        self.draw_plain_title(draw, "ما الجديد في", self.font_hero, 540, 340)
        self.draw_yellow_highlight(draw, "أودو 20 ؟", self.font_hero, 540, 440)
        
        # Center Node & 4 Branching Cards
        cx, cy = 540, 1020
        eased_pop = ease_out_back(min(1.0, rel_t / 0.4))
        
        nodes = [
            ("ORM أسرع 3x", cx + 280, cy - 240, (59, 130, 246)),
            ("ذكاء اصطناعي", cx - 280, cy - 240, (168, 85, 247)),
            ("واجهات OWL", cx + 280, cy + 240, (234, 179, 8)),
            ("أداء معزز", cx - 280, cy + 240, (34, 197, 94)),
        ]
        
        for label, nx, ny, accent in nodes:
            # Dotted connector
            steps = 15
            for s in range(steps):
                if s % 2 == 0:
                    px = cx + (nx - cx) * (s / steps)
                    py = cy + (ny - cy) * (s / steps)
                    draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(156, 163, 175))
            
            # Branching card with pop-in scale
            cw = int(240 * eased_pop)
            ch = int(160 * eased_pop)
            if cw > 10 and ch > 10:
                # Shadow
                draw.rounded_rectangle([nx - cw//2 + 4, ny - ch//2 + 8, nx + cw//2 + 4, ny + ch//2 + 8], radius=28, fill=(229, 231, 235))
                # Body
                draw.rounded_rectangle([nx - cw//2, ny - ch//2, nx + cw//2, ny + ch//2], radius=28, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
                # Accent indicator
                draw.rounded_rectangle([nx - 36, ny - ch//2 + 16, nx + 36, ny - ch//2 + 24], radius=4, fill=accent)
                # Text
                s_lbl = shape_ar(label)
                l_bb = draw.textbbox((0, 0), s_lbl, font=self.font_pill)
                draw.text((nx - (l_bb[2] - l_bb[0]) // 2, ny + 10), s_lbl, font=self.font_pill, fill=(31, 41, 55))

        # Center Odoo 20 squircle with bounce
        logo_w = int(220 * eased_pop)
        if logo_w > 10:
            draw.rounded_rectangle([cx - logo_w//2 + 6, cy - logo_w//2 + 10, cx + logo_w//2 + 6, cy + logo_w//2 + 10], radius=48, fill=(113, 75, 103, 120))
            draw.rounded_rectangle([cx - logo_w//2, cy - logo_w//2, cx + logo_w//2, cy + logo_w//2], radius=48, fill=(113, 75, 103))
            o_text = "Odoo 20"
            o_bb = draw.textbbox((0, 0), o_text, font=self.font_title)
            draw.text((cx - (o_bb[2] - o_bb[0]) // 2, cy - (o_bb[3] - o_bb[1]) // 2 - 6), o_text, font=self.font_title, fill=(255, 255, 255))

    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # Scene 2: ORM Performance & Code Terminal
        self.draw_plain_title(draw, "استعلامات ORM السريعة", self.font_hero, 540, 340)
        self.draw_yellow_highlight(draw, "أسرع بـ 3 أضعاف!", self.font_hero, 540, 440)
        
        # Terminal Window
        win_x, win_y, win_w, win_h = 80, 580, 920, 530
        self.draw_mac_window(draw, win_x, win_y, win_w, win_h, "odoo/models/sale_order.py")
        
        code_lines = [
            ("# Odoo 20 Optimized Batch Fetch Engine", (156, 163, 175)),
            ("orders = env['sale.order'].search_fetch(", (96, 165, 250)),
            ("    domain=[('state', '=', 'sale')],", (244, 114, 182)),
            ("    field_names=['name', 'amount_total'],", (52, 211, 153)),
            ("    limit=1000", (251, 191, 36)),
            (")", (96, 165, 250)),
            ("# Zero N+1 Queries | Async Caching Active", (52, 211, 153)),
        ]
        code_y = win_y + 85
        for idx, (c_txt, c_col) in enumerate(code_lines):
            draw.text((win_x + 36, code_y + idx * 56), c_txt, font=self.font_code, fill=c_col)
            
        # Metric Stat Pill
        stat_w, stat_h = 780, 110
        stat_x = (1080 - stat_w) // 2
        stat_y = 1170
        draw.rounded_rectangle([stat_x + 4, stat_y + 8, stat_x + stat_w + 4, stat_y + stat_h + 8], radius=24, fill=(209, 213, 219))
        draw.rounded_rectangle([stat_x, stat_y, stat_x + stat_w, stat_y + stat_h], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
        
        stat_msg = shape_ar("زمن الاستعلام: انخفاض بنسبة 65%")
        st_bb = draw.textbbox((0, 0), stat_msg, font=self.font_badge)
        draw.text((stat_x + (stat_w - (st_bb[2] - st_bb[0])) // 2, stat_y + 36), stat_msg, font=self.font_badge, fill=(22, 101, 52))

        # Tilted Sticker
        self.draw_tilted_sticker(im, "أسرع 3 أضعاف!", 830, 560, angle=8.0)

    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # Scene 3: OWL UI Components & Instant Interface
        self.draw_plain_title(draw, "واجهة مستخدم عصرية", self.font_hero, 540, 340)
        self.draw_yellow_highlight(draw, "بمكونات OWL تفاعلية", self.font_hero, 540, 440)
        
        # Browser Mockup Window
        win_x, win_y, win_w, win_h = 80, 580, 920, 530
        self.draw_mac_window(draw, win_x, win_y, win_w, win_h, "erp.company.com/web#action=crm")
        
        # Inner Kanban / Card Columns inside browser
        card_w, card_h = 260, 380
        cols = [
            ("جديد", win_x + 35, (59, 130, 246)),
            ("مؤهل", win_x + 330, (234, 179, 8)),
            ("معتمد", win_x + 625, (34, 197, 94))
        ]
        for c_title, cx, col_accent in cols:
            # Column Header
            draw.rounded_rectangle([cx, win_y + 80, cx + card_w, win_y + 120], radius=12, fill=(31, 41, 55))
            draw.rounded_rectangle([cx + 12, win_y + 92, cx + 22, win_y + 108], radius=3, fill=col_accent)
            s_ct = shape_ar(c_title)
            draw.text((cx + 34, win_y + 86), s_ct, font=self.font_code, fill=(243, 244, 246))
            
            # Mini interactive cards
            for k in range(2):
                ky = win_y + 135 + k * 160
                draw.rounded_rectangle([cx, ky, cx + card_w, ky + 140], radius=16, fill=(255, 255, 255))
                draw.rounded_rectangle([cx + 16, ky + 18, cx + 120, ky + 34], radius=6, fill=(229, 231, 235))
                draw.rounded_rectangle([cx + 16, ky + 48, cx + 220, ky + 60], radius=4, fill=(243, 244, 246))
                draw.rounded_rectangle([cx + 16, ky + 72, cx + 180, ky + 84], radius=4, fill=(243, 244, 246))
                draw.rounded_rectangle([cx + 16, ky + 102, cx + 90, ky + 122], radius=8, fill=col_accent)

        # Metric Stat Pill
        stat_w, stat_h = 780, 110
        stat_x = (1080 - stat_w) // 2
        stat_y = 1170
        draw.rounded_rectangle([stat_x + 4, stat_y + 8, stat_x + stat_w + 4, stat_y + stat_h + 8], radius=24, fill=(209, 213, 219))
        draw.rounded_rectangle([stat_x, stat_y, stat_x + stat_w, stat_y + stat_h], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
        
        stat_msg = shape_ar("تنقل فوري بدون إعادة تحميل الصفحة")
        st_bb = draw.textbbox((0, 0), stat_msg, font=self.font_badge)
        draw.text((stat_x + (stat_w - (st_bb[2] - st_bb[0])) // 2, stat_y + 36), stat_msg, font=self.font_badge, fill=(30, 64, 175))

        # Tilted Sticker
        self.draw_tilted_sticker(im, "Instant UI • تنقل فوري", 820, 560, angle=6.0, bg_color=(191, 219, 254))

    def render_scene_4(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # Scene 4: AI & Accounting Automation Pipeline
        self.draw_plain_title(draw, "أتمتة ذكية متكاملة", self.font_hero, 540, 340)
        self.draw_yellow_highlight(draw, "للعمليات والمحاسبة", self.font_hero, 540, 440)
        
        # 3-step pipeline flow
        steps = [
            ("1. استلام الفاتورة", "PDF / صورة الفاتورة", (59, 130, 246)),
            ("2. استخراج ذكي (AI)", "مطابقة القيود والضرائب", (168, 85, 247)),
            ("3. اعتماد فوري", "قيد محاسبي مسجل آلياً", (34, 197, 94))
        ]
        
        pipe_w = 860
        pipe_x = (1080 - pipe_w) // 2
        start_y = 600
        
        for idx, (s_title, s_sub, s_color) in enumerate(steps):
            sy = start_y + idx * 180
            # Card Shadow
            draw.rounded_rectangle([pipe_x + 4, sy + 8, pipe_x + pipe_w + 4, sy + 155 + 8], radius=24, fill=(209, 213, 219))
            # Card Body
            draw.rounded_rectangle([pipe_x, sy, pipe_x + pipe_w, sy + 155], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            # Left Accent Bar
            draw.rounded_rectangle([pipe_x + 12, sy + 20, pipe_x + 22, sy + 135], radius=4, fill=s_color)
            
            # Texts
            st = shape_ar(s_title)
            ss = shape_ar(s_sub)
            draw.text((pipe_x + 48, sy + 24), st, font=self.font_title, fill=(17, 24, 39))
            draw.text((pipe_x + 48, sy + 92), ss, font=self.font_pill, fill=(107, 114, 128))
            
            # Checkmark badge
            draw.ellipse([pipe_x + pipe_w - 75, sy + 50, pipe_x + pipe_w - 25, sy + 100], fill=s_color)
            draw.text((pipe_x + pipe_w - 60, sy + 58), "✓", font=self.font_badge, fill=(255, 255, 255))
            
            # Down arrow between steps
            if idx < len(steps) - 1:
                ay = sy + 158
                draw.polygon([(540, ay + 18), (528, ay + 6), (552, ay + 6)], fill=(156, 163, 175))

        # Tilted Sticker
        self.draw_tilted_sticker(im, "أتمتة بدون تدخل يدوي!", 800, 560, angle=7.0, bg_color=(254, 240, 138))

    def render_scene_5(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # Scene 5: CTA / Upgrade Readiness
        self.draw_plain_title(draw, "هل شركتك جاهزة", self.font_hero, 540, 340)
        self.draw_yellow_highlight(draw, "للترقية إلى أودو 20 ؟", self.font_hero, 540, 440)
        
        # Center VIP Card
        card_w, card_h = 880, 560
        card_x = (1080 - card_w) // 2
        card_y = 600
        
        # Shadow
        draw.rounded_rectangle([card_x + 6, card_y + 12, card_x + card_w + 6, card_y + card_h + 12], radius=36, fill=(209, 213, 219))
        # Card Body
        draw.rounded_rectangle([card_x, card_y, card_x + card_w, card_y + card_h], radius=36, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
        
        # Header Crown / Odoo Badge
        draw.rounded_rectangle([540 - 70, card_y + 40, 540 + 70, card_y + 180], radius=32, fill=(113, 75, 103))
        draw.text((540 - 45, card_y + 80), "20", font=self.font_hero, fill=(255, 255, 255))
        
        # Main text
        m_txt = shape_ar("مهندس يونس | معمارية النظم وهندسة أودو")
        m_bb = draw.textbbox((0, 0), m_txt, font=self.font_title)
        draw.text((540 - (m_bb[2] - m_bb[0]) // 2, card_y + 220), m_txt, font=self.font_title, fill=(17, 24, 39))
        
        s_txt = shape_ar("استشارات ترقية وتطوير الأنظمة المؤسسية")
        s_bb = draw.textbbox((0, 0), s_txt, font=self.font_pill)
        draw.text((540 - (s_bb[2] - s_bb[0]) // 2, card_y + 300), s_txt, font=self.font_pill, fill=(107, 114, 128))
        
        # CTA Follow Button Pill
        btn_w, btn_h = 620, 96
        btn_x = (1080 - btn_w) // 2
        btn_y = card_y + 390
        draw.rounded_rectangle([btn_x, btn_y, btn_x + btn_w, btn_y + btn_h], radius=24, fill=(37, 99, 235))
        
        btn_txt = shape_ar("تابعنا للمزيد من أسرار أودو 20")
        b_bb = draw.textbbox((0, 0), btn_txt, font=self.font_badge)
        draw.text((540 - (b_bb[2] - b_bb[0]) // 2, btn_y + 30), btn_txt, font=self.font_badge, fill=(255, 255, 255))
        
        # Tilted Sticker
        self.draw_tilted_sticker(im, "ابدأ الترقية الآن", 840, 560, angle=6.0, bg_color=(254, 240, 138))

    def render_frame(self, t: float, total_duration: float, scenes: List[Dict[str, Any]]) -> Image.Image:
        # Base canvas: technical grid paper
        im = self.bg_image.copy()
        draw = ImageDraw.Draw(im)
        
        # 1. Top Episodic Ribbon Tag (Fixed across video)
        tag_text = "ODOO 20 • ARCHITECTURE & ENTERPRISE"
        tb = draw.textbbox((0, 0), tag_text, font=self.font_badge)
        draw.text(((self.width - (tb[2] - tb[0])) // 2, 220), tag_text, font=self.font_badge, fill=(37, 99, 235))
        
        # 2. Progress Line at very top
        progress = min(1.0, max(0.0, t / max(0.1, total_duration)))
        draw.rectangle([0, 0, int(self.width * progress), 14], fill=(37, 99, 235))
        
        # 3. Find Active Scene
        cur_scene = None
        for s in scenes:
            if s["start"] <= t <= s["end"]:
                cur_scene = s
                break
        if not cur_scene and scenes:
            cur_scene = scenes[-1] if t >= scenes[-1]["end"] else scenes[0]
            
        scene_idx = cur_scene.get("idx", 0)
        rel_t = t - cur_scene["start"]
        dur = cur_scene["end"] - cur_scene["start"]
        
        # Render scene specific visuals
        if scene_idx == 0:
            self.render_scene_1(im, draw, rel_t, dur)
        elif scene_idx == 1:
            self.render_scene_2(im, draw, rel_t, dur)
        elif scene_idx == 2:
            self.render_scene_3(im, draw, rel_t, dur)
        elif scene_idx == 3:
            self.render_scene_4(im, draw, rel_t, dur)
        else:
            self.render_scene_5(im, draw, rel_t, dur)
            
        # 4. Footer Source Citation
        footer_text = "SOURCE: ODOO.COM / ODOO 20 ROADMAP (OFFICIAL)"
        fb = draw.textbbox((0, 0), footer_text, font=self.font_source)
        draw.text(((self.width - (fb[2] - fb[0])) // 2, 1800), footer_text, font=self.font_source, fill=(156, 163, 175))
        
        return im

async def build_odoo20_viral_reel():
    print("🚀 Initializing Odoo 20 Viral Tech Reel Engine (Sabbah Style)...")
    
    # 1. Define Scenes with Exact Arabic Narration Script
    scenes_def = [
        {
            "idx": 0,
            "voice_text": "ما الجديد في أودو عشرين؟ قفزة غير مسبوقة في الأداء والذكاء الاصطناعي!",
        },
        {
            "idx": 1,
            "voice_text": "استعلامات الـ ORM أصبحت أسرع بثلاثة أضعاف، مع معالجة البيانات الضخمة بدون أي بطء.",
        },
        {
            "idx": 2,
            "voice_text": "واجهات مستخدم عصرية مبنية بمكونات OWL التفاعلية، لتنقل فوري وسلس.",
        },
        {
            "idx": 3,
            "voice_text": "أتمتة كاملة للعمليات المحاسبية واستخراج ذكي للبيانات بدون أي تدخل يدوي.",
        },
        {
            "idx": 4,
            "voice_text": "هل شركتك جاهزة للترقية إلى Odoo 20؟ تابعنا للمزيد من أسرار أودو!",
        }
    ]
    
    # 2. Synthesize Crystal-Clear Studio Voice Clips with edge-tts
    audio_clips = []
    voice = "ar-SA-HamedNeural"
    current_time = 0.0
    
    print("🎙️ Synthesizing studio voiceovers...")
    for sc in scenes_def:
        idx = sc["idx"]
        clip_wav = TEMP_DIR / f"scene_{idx}.wav"
        clip_mp3 = TEMP_DIR / f"scene_{idx}.mp3"
        
        comm = edge_tts.Communicate(sc["voice_text"], voice, rate="+5%")
        await comm.save(str(clip_mp3))
        
        # Convert to clean WAV 44.1kHz
        subprocess.run([
            FFMPEG_PATH, "-y", "-i", str(clip_mp3),
            "-ar", "44100", "-ac", "1",
            str(clip_wav)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        dur = get_audio_duration(str(clip_wav))
        sc["start"] = current_time
        sc["end"] = current_time + dur + 0.30 # 0.3s breathing buffer
        current_time = sc["end"]
        audio_clips.append(str(clip_wav))
        print(f"   ✔ Scene {idx+1}: {sc['start']:.2f}s -> {sc['end']:.2f}s (Dur: {dur:.2f}s)")
        
    total_duration = current_time
    print(f"[*] Total Duration: {total_duration:.2f} seconds.")
    
    # 3. Concatenate Master Voice
    concat_txt = TEMP_DIR / "concat_list.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for c in audio_clips:
            clean_c = c.replace("\\", "/")
            f.write(f"file '{clean_c}'\n")
            
    master_voice_wav = TEMP_DIR / "master_voice.wav"
    subprocess.run([
        FFMPEG_PATH, "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        str(master_voice_wav)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✔ Master Voice Track ready.")
    
    # 4. Render Video Frames
    print("🎬 Rendering Sabbah-style technical motion graphics frames...")
    engine = SabbahStyleReelsEngine()
    total_frames = int(total_duration * engine.fps)
    raw_video = TEMP_DIR / "raw_video.mp4"
    
    ffmpeg_cmd = [
        FFMPEG_PATH, "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{engine.width}x{engine.height}",
        "-r", str(engine.fps),
        "-i", "-",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "veryfast",
        "-crf", "18",
        str(raw_video)
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    for f_idx in range(total_frames):
        t = f_idx / engine.fps
        img = engine.render_frame(t, total_duration, scenes_def)
        proc.stdin.write(img.convert("RGB").tobytes())
        if f_idx % (engine.fps * 3) == 0:
            print(f"   Rendered {f_idx}/{total_frames} frames ({int(f_idx/total_frames*100)}%)...")
            
    proc.stdin.close()
    proc.wait()
    print("✔ Visual frames compiled into raw video.")
    
    # 5. Multi-Track SFX & Ambient Audio Mixing (via NumPy)
    print("🔊 Engineering multi-track sound design...")
    final_output = OUTPUT_DIR / "odoo20_viral_tech_reel.mp4"
    
    def load_wav_mono_f32(path: Path, sr=44100):
        conv_temp = TEMP_DIR / f"resampled_{path.stem}.wav"
        subprocess.run([
            FFMPEG_PATH, "-y", "-i", str(path),
            "-ar", str(sr), "-ac", "1",
            str(conv_temp)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(str(conv_temp), "rb") as wf:
            data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        return data

    sr = 44100
    voice_track = load_wav_mono_f32(master_voice_wav, sr)
    total_len = len(voice_track)
    mixed_audio = voice_track.copy()
    
    # Ducked Lo-Fi Ambient Background Music
    bgm_file = SFX_DIR / "lofi_ambient.wav"
    if bgm_file.exists():
        bgm_data = load_wav_mono_f32(bgm_file, sr)
        repeats = int(np.ceil(total_len / len(bgm_data)))
        bgm_loop = np.tile(bgm_data, repeats)[:total_len]
        fade_len = int(0.5 * sr)
        bgm_loop[:fade_len] *= np.linspace(0, 1, fade_len)
        bgm_loop[-fade_len:] *= np.linspace(1, 0, fade_len)
        mixed_audio += bgm_loop * 0.08  # -22dB ducked
        print("   ✔ Ambient background music ducked & mixed.")
        
    # SFX events across transitions
    whoosh = SFX_DIR / "whoosh.wav"
    pop = SFX_DIR / "pop.wav"
    ding = SFX_DIR / "ding.wav"
    click = SFX_DIR / "click.wav"
    
    sfx_events = [
        (pop, 0.15, 0.35),
        (whoosh, scenes_def[1]["start"] - 0.15, 0.45),
        (pop, scenes_def[1]["start"] + 0.10, 0.35),
        (ding, scenes_def[1]["start"] + 0.40, 0.35),
        (whoosh, scenes_def[2]["start"] - 0.15, 0.45),
        (pop, scenes_def[2]["start"] + 0.10, 0.35),
        (whoosh, scenes_def[3]["start"] - 0.15, 0.45),
        (ding, scenes_def[3]["start"] + 0.30, 0.35),
        (whoosh, scenes_def[4]["start"] - 0.15, 0.50),
        (click, scenes_def[4]["start"] + 0.20, 0.40)
    ]
    
    for sfx_path, t_sec, vol in sfx_events:
        if sfx_path.exists():
            s_data = load_wav_mono_f32(sfx_path, sr) * vol
            s_start = int(t_sec * sr)
            s_end = min(total_len, s_start + len(s_data))
            chunk = s_end - s_start
            if chunk > 0:
                mixed_audio[s_start:s_end] += s_data[:chunk]
                
    max_v = np.max(np.abs(mixed_audio))
    if max_v > 0.95:
        mixed_audio = mixed_audio / max_v * 0.95
        
    final_soundtrack_wav = TEMP_DIR / "final_mixed_soundtrack.wav"
    int_pcm = (mixed_audio * 32767.0).astype(np.int16)
    with wave.open(str(final_soundtrack_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(int_pcm.tobytes())
        
    # Mux to final mp4
    final_mux_cmd = [
        FFMPEG_PATH, "-y",
        "-i", str(raw_video),
        "-i", str(final_soundtrack_wav),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(final_output)
    ]
    subprocess.run(final_mux_cmd, capture_output=True)
    print(f"\n🎉 ALL DONE! Viral Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    asyncio.run(build_odoo20_viral_reel())
