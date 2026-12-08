# -*- coding: utf-8 -*-
"""
Production Engine for Reel: OWL 2 -> OWL 3: this.env Removed (From Environment to Plugins)
Based on LinkedIn Post by Kunjan Patel & Infographic references.
Produced for Eng. Younis (D:\\motion_graphics_reels)
Zero-Glitch, Clean Arabic Typography with Custom Geometry Icons.
"""

import os
import sys
import re
import math
import wave
import json
import asyncio
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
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
SFX_DIR = ASSETS_DIR / "sfx"
IMAGES_DIR = ASSETS_DIR / "images"
OUTPUT_DIR = BASE_DIR / "output"
PROJECT_DIR = BASE_DIR / "projects" / "odoo20_owl3_env_to_plugins"
TEMP_DIR = PROJECT_DIR / "render_temp"

PROJECT_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FFMPEG_PATH = "ffmpeg"

def clean_text_for_arabic(text: str) -> str:
    """Removes emojis and symbols that cause empty square glyphs in Arabic fonts."""
    # Remove surrogate pairs, emojis, dingbats, and special symbols
    cleaned = re.sub(r'[\U00010000-\U0010ffff\u2600-\u26ff\u2700-\u27bf\u2300-\u23ff\u2b50-\u2b55\u200d\ufe0f]', '', text)
    return cleaned.strip()

def shape_ar(text: str) -> str:
    if not text or not HAS_ARABIC:
        return text
    try:
        clean = clean_text_for_arabic(text)
        return get_display(arabic_reshaper.reshape(clean))
    except Exception:
        return text

def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))

def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - math.pow(1.0 - x, 3)

def ease_out_quart(x: float) -> float:
    x = clamp01(x)
    return 1.0 - math.pow(1.0 - x, 4)

def smooth_spring(x: float, c1: float = 0.8) -> float:
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def ease_out_back(x: float, c1: float = 1.70158) -> float:
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

# Colors Palette (Tailored from Infographic)
COLOR_BG_DARK = (15, 12, 19)
COLOR_CARD_DARK = (28, 22, 35)
COLOR_CARD_BORDER = (55, 42, 68)
COLOR_PURPLE = (113, 75, 103)         # Odoo Signature Purple
COLOR_PURPLE_LIGHT = (168, 118, 155)
COLOR_AMBER = (232, 177, 0)           # Warning / Highlight Gold
COLOR_EMERALD = (16, 185, 129)        # Success / New Architecture Green
COLOR_RED = (239, 68, 68)             # Deprecated / Removed Red
COLOR_TEXT_PRIMARY = (255, 255, 255)
COLOR_TEXT_MUTED = (180, 170, 195)
COLOR_CODE_BG = (22, 18, 28)

VO_SCRIPTS = [
    {
        "id": "scene_0",
        "title": "Hook: this.env Removed",
        "text": "في أودو عشرين وإطار أو دبليو إل ثلاثة.. أودو حذفت رسمياً أهم ميزة كان يعتمد عليها المطورين.. ذِس دوت إنف!"
    },
    {
        "id": "scene_1",
        "title": "Old vs New Architecture",
        "text": "زمان في أو دبليو إل تو.. كنا نتشارك البيانات بدالة يوز سَب إنف.. ونقرأها من ذِس دوت إنف. اليوم في أو دبليو إل ثلاثة.. النظام تحول بالكامل إلى البلج إنز!"
    },
    {
        "id": "scene_2",
        "title": "Code Comparison & Replacement Rules",
        "text": "القاعدة واضحة: يوز سَب إنف استبدلت بـ بروفايد بلج إنز.. ويوز إنف استبدلت بالوصول الصريح عبر يوز بلج إن. لا متغيرات خفية بعد اليوم!"
    },
    {
        "id": "scene_3",
        "title": "Architectural Impact & Global Services",
        "text": "هذا مش مجرد تغيير كود.. هذا تحول جذري! خدمات أودو القديمة بتتحول إلى جلوبال بلج إنز.. بنية برمجية محكمة، سريعة، وآمنة تماماً."
    },
    {
        "id": "scene_4",
        "title": "Call To Action & Save Reel",
        "text": "لو شغال على تطوير أو ترحيل موديولات أودو عشرين.. احفظ الريل ده كمرجع أساسي، وشاركه مع زملائك المطورين!"
    }
]

class Owl3MigrationReelEngine:
    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 30):
        self.W = width
        self.H = height
        self.fps = fps
        self._load_fonts()
        self._load_images()

    def _load_fonts(self):
        def f(name: str, sz: int):
            p = FONTS_DIR / name
            if p.exists():
                try:
                    return ImageFont.truetype(str(p), sz)
                except Exception:
                    pass
            return ImageFont.load_default()

        self.font_hero = f("IBMPlexSansArabic-Bold.ttf", 68)
        self.font_title = f("IBMPlexSansArabic-Bold.ttf", 50)
        self.font_subtitle = f("IBMPlexSansArabic-Bold.ttf", 36)
        self.font_body = f("IBMPlexSansArabic-Bold.ttf", 30)
        self.font_code_bold = f("IBMPlexSansArabic-Bold.ttf", 34)
        self.font_code = f("IBMPlexSansArabic-Bold.ttf", 28)
        self.font_badge = f("IBMPlexSansArabic-Bold.ttf", 26)
        self.font_tiny = f("IBMPlexSansArabic-Bold.ttf", 24)

    def _load_images(self):
        owl_p = IMAGES_DIR / "new_owl.png"
        self.owl_img = None
        if owl_p.exists():
            try:
                self.owl_img = Image.open(str(owl_p)).convert("RGBA")
            except Exception:
                pass
                
        # Load official tech & motion icons
        self.icons = {}
        icons_dir = ASSETS_DIR / "icons" / "png"
        if icons_dir.exists():
            for ico_f in icons_dir.glob("*.png"):
                try:
                    self.icons[ico_f.stem] = Image.open(str(ico_f)).convert("RGBA")
                except Exception:
                    pass

    def paste_icon(self, im: Image.Image, name: str, x: int, y: int, size: int = 32, alpha: float = 1.0):
        if hasattr(self, "icons") and name in self.icons and self.icons[name]:
            ico = self.icons[name].resize((size, size), Image.Resampling.LANCZOS)
            if alpha < 1.0:
                ico = ico.copy()
                r, g, b, a = ico.split()
                a = a.point(lambda p: int(p * alpha))
                ico = Image.merge("RGBA", (r, g, b, a))
            im.paste(ico, (x, y), ico)

    def draw_rounded_rect(self, draw: ImageDraw.Draw, box: Tuple[int, int, int, int], radius: int, fill: Tuple, outline: Tuple = None, width: int = 1):
        x1, y1, x2, y2 = box
        if x2 <= x1 or y2 <= y1:
            return
        draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)

    def draw_dot(self, draw: ImageDraw.Draw, cx: int, cy: int, r: int, color: Tuple):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)

    def draw_instagram_icon(self, draw: ImageDraw.Draw, x: int, y: int, size: int = 40, color=(225, 48, 108)):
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

    def draw_arrow(self, draw: ImageDraw.Draw, x1: int, y: int, x2: int, color: Tuple, width: int = 4):
        draw.line([(x1, y), (x2, y)], fill=color, width=width)
        head_size = 12
        draw.polygon([(x2, y), (x2 - head_size, y - head_size), (x2 - head_size, y + head_size)], fill=color)

    def draw_badge(self, draw: ImageDraw.Draw, x: int, y: int, text: str, bg_color: Tuple, text_color: Tuple = (255, 255, 255), dot_color: Tuple = None):
        display_t = shape_ar(text)
        bbox = self.font_badge.getbbox(display_t)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pad_x = 24
        pad_y = 12
        dot_offset = 24 if dot_color else 0
        box = (x - pad_x, y - pad_y, x + tw + pad_x + dot_offset, y + th + pad_y)
        self.draw_rounded_rect(draw, box, radius=16, fill=bg_color)
        if dot_color:
            self.draw_dot(draw, x + 8, y + th // 2, 6, dot_color)
            draw.text((x + dot_offset, y - 2), display_t, font=self.font_badge, fill=text_color)
        else:
            draw.text((x, y - 2), display_t, font=self.font_badge, fill=text_color)

    def draw_badge_rtl(self, draw: ImageDraw.Draw, right_x: int, y: int, text: str, bg_color: Tuple, text_color: Tuple = (255, 255, 255), dot_color: Tuple = None):
        bbox = self.font_badge.getbbox(text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pad_x = 22
        pad_y = 10
        dot_offset = 24 if dot_color else 0
        total_w = tw + pad_x * 2 + dot_offset
        total_h = th + pad_y * 2
        x = right_x - total_w
        self.draw_rounded_rect(draw, (x, y, right_x, y + total_h), radius=14, fill=bg_color)
        if dot_color:
            self.draw_dot(draw, right_x - 18, y + total_h // 2, 5, dot_color)
            draw.text((x + pad_x, y + pad_y - 2), text, font=self.font_badge, fill=text_color)
        else:
            draw.text((x + pad_x, y + pad_y - 2), text, font=self.font_badge, fill=text_color)

    def draw_badge_centered(self, draw: ImageDraw.Draw, center_x: int, center_y: int, text: str, bg_color: Tuple, text_color: Tuple = (255, 255, 255), dot_color: Tuple = None):
        bbox = self.font_badge.getbbox(text)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        
        pad_x = 24
        pad_y = 12
        dot_d = 10 if dot_color else 0
        dot_gap = 12 if dot_color else 0
        
        total_content_w = dot_d + dot_gap + tw
        pill_w = total_content_w + pad_x * 2
        pill_h = th + pad_y * 2 + 4
        
        x1 = center_x - pill_w // 2
        y1 = center_y - pill_h // 2
        x2 = x1 + pill_w
        y2 = y1 + pill_h
        
        self.draw_rounded_rect(draw, (x1, y1, x2, y2), radius=pill_h // 2, fill=bg_color)
        
        if dot_color:
            dot_cx = x1 + pad_x + dot_d // 2
            self.draw_dot(draw, dot_cx, center_y, 5, dot_color)
            text_cx = x1 + pad_x + dot_d + dot_gap + tw // 2
        else:
            text_cx = center_x
            
        draw.text((text_cx, center_y), text, font=self.font_badge, fill=text_color, anchor="mm")

    def draw_ide_window(self, draw: ImageDraw.Draw, x1: int, y1: int, x2: int, y2: int, filename: str, code_tokens_lines: List[List[Tuple[str, Tuple]]], im: Optional[Image.Image] = None, icon_name: Optional[str] = None):
        # Window container
        self.draw_rounded_rect(draw, (x1, y1, x2, y2), radius=18, fill=(18, 15, 24), outline=(48, 40, 60), width=2)
        
        # Title bar
        header_h = 44
        self.draw_rounded_rect(draw, (x1, y1, x2, y1 + header_h), radius=18, fill=(26, 22, 34))
        draw.rectangle([x1, y1 + header_h - 12, x2, y1 + header_h], fill=(26, 22, 34))
        draw.line([(x1, y1 + header_h), (x2, y1 + header_h)], fill=(48, 40, 60), width=1)
        
        # 3 Mac dots on top left
        dots = [(255, 95, 86), (255, 189, 46), (39, 201, 63)] # red, yellow, green
        dot_x = x1 + 22
        dot_y = y1 + header_h // 2
        for i, clr in enumerate(dots):
            cx = dot_x + i * 20
            self.draw_dot(draw, cx, dot_y, 5, clr)
            
        # File tab
        tab_x = dot_x + len(dots) * 20 + 16
        if im is not None and icon_name:
            self.paste_icon(im, icon_name, tab_x, y1 + 11, size=22)
            tab_x += 28
        font_tab = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 20)
        draw.text((tab_x, y1 + 12), filename, font=font_tab, fill=(180, 170, 200))
        
        # Gutter (line numbers column)
        gutter_w = 48
        gutter_right = x1 + gutter_w
        draw.line([(gutter_right, y1 + header_h), (gutter_right, y2)], fill=(35, 28, 45), width=1)
        
        # Code content
        start_y = y1 + header_h + 16
        line_h = 42
        font_line_num = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 22)
        font_code_ide = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 27)
        
        for line_idx, tokens in enumerate(code_tokens_lines):
            ly = start_y + line_idx * line_h
            
            # Line number
            ln_str = str(line_idx + 1)
            ln_w = font_line_num.getbbox(ln_str)[2]
            draw.text((gutter_right - 14 - ln_w, ly + 2), ln_str, font=font_line_num, fill=(80, 72, 95))
            
            # Tokens
            cur_x = gutter_right + 18
            for text, color in tokens:
                draw.text((cur_x, ly), text, font=font_code_ide, fill=color)
                cur_x += font_code_ide.getbbox(text)[2]

    def render_base_background(self, im: Image.Image, draw: ImageDraw.Draw, t: float):
        draw.rectangle([0, 0, self.W, self.H], fill=COLOR_BG_DARK)

# ------------------ SCENE 0: HOOK ------------------
    def render_scene_0(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.render_base_background(im, draw, rel_t)
        
        # Mascot animation: drops from top
        if self.owl_img:
            m_prog = smooth_spring(clamp01(rel_t / 0.8))
            my = int(-220 + m_prog * 400)
            mascot_w = 260
            mascot_h = 260
            resized_mascot = self.owl_img.resize((mascot_w, mascot_h), Image.Resampling.LANCZOS)
            mx = (self.W - mascot_w) // 2
            im.paste(resized_mascot, (mx, my), resized_mascot)
            
        # Hero Card: Smooth scale-up from center (0.2s to 0.9s)
        card_w = 940
        card_h = 390
        cx_mid = self.W // 2
        cy_mid = 500 + card_h // 2  # 695
        
        c_prog = ease_out_cubic(clamp01((rel_t - 0.2) / 0.7))
        if c_prog > 0:
            cur_w = int(card_w * c_prog)
            cur_h = int(card_h * c_prog)
            cx1 = cx_mid - cur_w // 2
            cy1 = cy_mid - cur_h // 2
            cx2 = cx1 + cur_w
            cy2 = cy1 + cur_h
            
            self.draw_rounded_rect(draw, (cx1, cy1, cx2, cy2), radius=int(36 * c_prog), fill=COLOR_CARD_DARK, outline=(65, 48, 80), width=2)
            
            # 1. Top Pill: OWL 2 ➔ OWL 3 • Odoo 20
            # Pill expands from 1.0s to 1.5s
            t1 = "OWL 2"
            t2 = "OWL 3   •   Odoo 20"
            font_pill_p = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
            w1 = font_pill_p.getbbox(t1)[2]
            w2 = font_pill_p.getbbox(t2)[2]
            arr_w = 48
            gap = 22
            content_w = w1 + gap + arr_w + gap + w2 + 36
            full_pill_w = content_w + 64
            top_pill_h = 58
            top_pill_y = 500 + 35
            
            if rel_t >= 1.0:
                pill1_prog = ease_out_cubic(clamp01((rel_t - 1.0) / 0.5))
                cur_pill_w = int(full_pill_w * pill1_prog)
                top_pill_x = cx_mid - cur_pill_w // 2
                
                self.draw_rounded_rect(draw, (top_pill_x, top_pill_y, top_pill_x + cur_pill_w, top_pill_y + top_pill_h), 
                                       radius=29, fill=(45, 25, 60), outline=(147, 51, 234), width=2)
                
                # Text and arrow ONLY appear when pill is 100% fully drawn (rel_t >= 1.5s)
                if rel_t >= 1.5:
                    content_prog = ease_out_cubic(clamp01((rel_t - 1.5) / 0.5))
                    alpha = int(255 * content_prog)
                    text_clr = (alpha, alpha, alpha)
                    arr_clr = (int(210 * content_prog), int(170 * content_prog), int(255 * content_prog))
                    
                    # Text t1
                    draw.text((cx_mid - content_w // 2 + w1 // 2, top_pill_y + top_pill_h // 2), t1, font=font_pill_p, fill=text_clr, anchor="mm")
                    
                    # Bold thick arrow
                    ax1 = cx_mid - content_w // 2 + w1 + gap
                    ay = top_pill_y + top_pill_h // 2
                    ax2 = ax1 + arr_w
                    arrow_w = 6
                    draw.line([(ax1, ay), (ax2 - 8, ay)], fill=arr_clr, width=arrow_w)
                    head_sz = 11
                    draw.polygon([(ax2, ay), (ax2 - head_sz, ay - head_sz), (ax2 - head_sz, ay + head_sz)], fill=arr_clr)
                    
                    # Text t2
                    t2_cx = ax2 + gap + w2 // 2
                    draw.text((t2_cx, top_pill_y + top_pill_h // 2), t2, font=font_pill_p, fill=text_clr, anchor="mm")
                    self.paste_icon(im, "odoo", int(t2_cx + w2 // 2 + 12), top_pill_y + (top_pill_h - 30) // 2, size=30, alpha=content_prog)
                    
            # 2. Cinematic Typewriter Effect for "this.env" (rel_t >= 2.3s to 3.6s)
            full_code = "this.env"
            if rel_t >= 2.3:
                font_code_big = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 110)
                full_code_w = font_code_big.getbbox(full_code)[2]
                start_code_x = cx_mid - full_code_w // 2
                code_y = 500 + 195
                
                type_prog = clamp01((rel_t - 2.3) / 1.2)
                chars_to_show = max(1, int(len(full_code) * type_prog))
                typed_code = full_code[:chars_to_show]
                
                # Draw typed text with rock-solid Left-Middle anchor (zero wobble)
                draw.text((start_code_x, code_y), typed_code, font=font_code_big, fill=COLOR_AMBER, anchor="lm")
                
                # Blinking cursor while typing
                if type_prog < 1.0:
                    cur_bbox = font_code_big.getbbox(typed_code)
                    cur_w = cur_bbox[2] - cur_bbox[0]
                    cursor_x = start_code_x + cur_w + 6
                    if int(rel_t * 8) % 2 == 0:
                        draw.line([(cursor_x, code_y - 40), (cursor_x, code_y + 40)], fill=(255, 220, 100), width=6)
                        
                # 3. Bold Red Strikethrough Line (rel_t >= 3.8s to 4.5s)
                if rel_t >= 3.8:
                    del_prog = ease_out_cubic(clamp01((rel_t - 3.8) / 0.6))
                    line_y = code_y + 4
                    cur_lw = int((full_code_w + 50) * del_prog)
                    start_lx = cx_mid - (full_code_w + 50) // 2
                    draw.line([(start_lx, line_y), (start_lx + cur_lw, line_y)], fill=COLOR_RED, width=14)
                    
            # 4. Bottom Pill: "From Environment to Plugins" (rel_t >= 4.7s to 5.8s)
            p_bot_txt = "From Environment to Plugins"
            font_pill_p = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
            p_bot_w = font_pill_p.getbbox(p_bot_txt)[2]
            full_bot_w = p_bot_w + 64
            bot_pill_h = 58
            bot_pill_y = 500 + 295
            
            if rel_t >= 4.7:
                pill2_prog = ease_out_cubic(clamp01((rel_t - 4.7) / 0.5))
                cur_bot_w = int(full_bot_w * pill2_prog)
                bot_pill_x = cx_mid - cur_bot_w // 2
                
                self.draw_rounded_rect(draw, (bot_pill_x, bot_pill_y, bot_pill_x + cur_bot_w, bot_pill_y + bot_pill_h), 
                                       radius=29, fill=(35, 25, 45), outline=(180, 140, 220), width=1)
                
                # Content fades in AFTER pill is 100% drawn (rel_t >= 5.2s)
                if rel_t >= 5.2:
                    bot_content_prog = ease_out_cubic(clamp01((rel_t - 5.2) / 0.5))
                    b_alpha = int(220 * bot_content_prog)
                    b_clr = (b_alpha, int(200 * bot_content_prog), int(240 * bot_content_prog))
                    draw.text((cx_mid, bot_pill_y + bot_pill_h // 2), p_bot_txt, font=font_pill_p, fill=b_clr, anchor="mm")
                    
        # Lower 3 Cards (Paced harmoniously: 6.2s, 7.7s, 9.2s)
        cards_y = 960
        cards = [
            ("1", "بدون بيانات خفية", "وداعا لتمرير البيانات العشوائي عبر الشجرة", COLOR_PURPLE, 6.2),
            ("2", "نظام Plugins", "كل ميزة بملف Plugin مستقل ومحكم", COLOR_EMERALD, 7.7),
            ("3", "نظيف و Type-Safe", "كود منظم وسهل الاختبار والصيانة للمستقبل", COLOR_AMBER, 9.2),
        ]
        
        cw = 940
        ch = 180
        gap = 45
        
        for i, (num, h1, h2, clr, c_start) in enumerate(cards):
            c_prog = smooth_spring(clamp01((rel_t - c_start) / 0.7))
            if c_prog > 0:
                c_x = (self.W - cw) // 2
                c_y = int(cards_y + i * (ch + gap) + (1 - c_prog) * 60)
                
                self.draw_rounded_rect(draw, (c_x, c_y, c_x + cw, c_y + ch), radius=28, fill=COLOR_CARD_DARK, outline=COLOR_CARD_BORDER, width=2)
                
                # Circle on the RIGHT side of the card (RTL)
                cir_d = 90
                cir_x = c_x + cw - 40 - cir_d
                cir_y = c_y + (ch - cir_d) // 2
                draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=clr)
                
                # Mathematical exact center inside circle (anchor='mm')
                center_cx = cir_x + cir_d // 2
                center_cy = cir_y + cir_d // 2
                draw.text((center_cx, center_cy), num, font=self.font_hero, fill=(255, 255, 255), anchor="mm")
                
                # Texts aligned to the right (RTL)
                text_right_edge = cir_x - 35
                h1_ar = shape_ar(h1)
                h2_ar = shape_ar(h2)
                
                h1_w = self.font_title.getbbox(h1_ar)[2] - self.font_title.getbbox(h1_ar)[0]
                h2_w = self.font_body.getbbox(h2_ar)[2] - self.font_body.getbbox(h2_ar)[0]
                
                draw.text((text_right_edge - h1_w, c_y + 36), h1_ar, font=self.font_title, fill=COLOR_TEXT_PRIMARY)
                draw.text((text_right_edge - h2_w, c_y + 104), h2_ar, font=self.font_body, fill=COLOR_TEXT_MUTED)

    # ------------------ SCENE 1: OLD VS NEW ARCHITECTURE ------------------
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.render_base_background(im, draw, rel_t)
        
        # Header Scene 1 (Centered)
        h_prog = ease_out_quart(clamp01(rel_t / 0.6))
        hy = int(170 + (1 - h_prog) * 40)
        h1 = shape_ar("المقارنة التقنية الكبرى")
        h1_w = self.font_hero.getbbox(h1)[2]
        draw.text(((self.W - h1_w) // 2, hy), h1, font=self.font_hero, fill=COLOR_TEXT_PRIMARY)
        
        h2 = shape_ar("كيف كانت الأمور في OWL 2 وكيف أصبحت في OWL 3؟")
        h2_w = self.font_subtitle.getbbox(h2)[2]
        draw.text(((self.W - h2_w) // 2, hy + 80), h2, font=self.font_subtitle, fill=COLOR_TEXT_MUTED)
        
        cw = 940
        cx = (self.W - cw) // 2
        
        # CARD 1: OWL 2 (Old Way - Red accent)
        c1_prog = smooth_spring(clamp01((rel_t - 0.6) / 0.8))
        if c1_prog > 0:
            c1_y = int(380 + (1 - c1_prog) * 80)
            ch1 = 490
            
            self.draw_rounded_rect(draw, (cx, c1_y, cx + cw, c1_y + ch1), radius=28, fill=COLOR_CARD_DARK, outline=(120, 40, 50), width=2)
            
            # Badge Centered (Middle-Middle anchor, exact geometry)
            self.draw_badge_centered(draw, self.W // 2, c1_y + 48, "OWL 2 — ODOO 17 / 18 / 19", (120, 30, 40), (255, 255, 255), dot_color=COLOR_RED)
            
            # Title Centered (Middle-Middle anchor)
            t_c1 = shape_ar("النمط القديم: مشاركة الحالة عبر useSubEnv")
            font_c_title = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 36)
            draw.text((self.W // 2, c1_y + 110), t_c1, font=font_c_title, fill=COLOR_TEXT_PRIMARY, anchor="mm")
            
            # Code preview IDE window
            code1_tokens = [
                [("// 1. Parent Component setup():", (120, 110, 140))],
                [("useSubEnv", (229, 192, 123)), ("({ ", (220, 220, 220)), ("dashboardState", (150, 200, 255)), (": state });", (220, 220, 220))],
                [("// 2. Child Component:", (120, 110, 140))],
                [("const", (198, 120, 221)), (" state = ", (220, 220, 220)), ("this.env", (239, 68, 68)), (".dashboardState;", (220, 220, 220))],
            ]
            self.draw_ide_window(draw, cx + 30, c1_y + 160, cx + cw - 30, c1_y + ch1 - 30, "DashboardParent.js", code1_tokens, im=im, icon_name="javascript")
                
        # Migration Badge: Juicy Scale-Up Spring + Glowing Pulse
        if rel_t >= 2.8:
            m_prog = ease_out_back(clamp01((rel_t - 2.8) / 0.45))
            m_cy = 935
            base_w = 280
            base_h = 58
            cur_mw = int(base_w * m_prog)
            cur_mh = int(base_h * m_prog)
            x1 = (self.W - cur_mw) // 2
            y1 = m_cy - cur_mh // 2
            x2 = x1 + cur_mw
            y2 = y1 + cur_mh
            
            # Glowing halo outline
            if m_prog >= 0.7:
                pad = int(6 * m_prog)
                self.draw_rounded_rect(draw, (x1 - pad, y1 - pad, x2 + pad, y2 + pad),
                                       radius=(cur_mh + pad * 2) // 2, fill=None, outline=(147, 51, 234), width=2)
                                       
            self.draw_rounded_rect(draw, (x1, y1, x2, y2), radius=cur_mh // 2, fill=(147, 51, 234), outline=(216, 180, 254), width=3)
            
            if m_prog >= 0.5:
                font_m = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
                draw.text((self.W // 2, m_cy), "MIGRATION", font=font_m, fill=(255, 255, 255), anchor="mm")
            
        # CARD 2: OWL 3 (New Way - Emerald accent + Success Visual Feedback)
        c2_prog = smooth_spring(clamp01((rel_t - 3.8) / 0.8))
        if c2_prog > 0:
            c2_y = int(1000 + (1 - c2_prog) * 80)
            ch2 = 610
            
            # Outer soft success glow border
            if c2_prog >= 0.8:
                self.draw_rounded_rect(draw, (cx - 4, c2_y - 4, cx + cw + 4, c2_y + ch2 + 4), radius=32, fill=None, outline=(34, 197, 94), width=2)
                
            self.draw_rounded_rect(draw, (cx, c2_y, cx + cw, c2_y + ch2), radius=28, fill=COLOR_CARD_DARK, outline=(34, 197, 94), width=3)
            
            # Badge Centered (Middle-Middle anchor, exact geometry)
            self.draw_badge_centered(draw, self.W // 2, c2_y + 48, "OWL 3 — ODOO 20", (16, 80, 45), (255, 255, 255), dot_color=COLOR_EMERALD)
            
            # Title Centered (Middle-Middle anchor)
            t_c2 = shape_ar("النمط الحديث: نظام Plugins الصريح")
            font_c_title = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 36)
            draw.text((self.W // 2, c2_y + 110), t_c2, font=font_c_title, fill=COLOR_EMERALD, anchor="mm")
            
            # Code preview IDE window
            code2_tokens = [
                [("// 1. Plugin Definition:", (120, 110, 140))],
                [("class", (198, 120, 221)), (" DashboardPlugin ", (229, 192, 123)), ("extends", (198, 120, 221)), (" Plugin { ... }", (150, 240, 190))],
                [("// 2. Parent Component:", (120, 110, 140))],
                [("providePlugins", (97, 175, 239)), ("([DashboardPlugin]);", (220, 220, 220))],
                [("// 3. Child Component (Type-Safe):", (120, 110, 140))],
                [("const", (198, 120, 221)), (" dashboard = ", (220, 220, 220)), ("usePlugin", (229, 192, 123)), ("(DashboardPlugin);", (150, 200, 255))],
            ]
            self.draw_ide_window(draw, cx + 30, c2_y + 160, cx + cw - 30, c2_y + ch2 - 30, "DashboardPlugin.js", code2_tokens, im=im, icon_name="typescript")
            
            # Verified Clean / Success Indicator in top right of IDE window (rel_t >= 4.4s)
            if rel_t >= 4.4:
                v_prog = ease_out_cubic(clamp01((rel_t - 4.4) / 0.4))
                v_w = 180
                v_h = 32
                vx2 = cx + cw - 45
                vx1 = vx2 - int(v_w * v_prog)
                vy1 = c2_y + 172
                vy2 = vy1 + v_h
                if v_prog > 0.3:
                    self.draw_rounded_rect(draw, (vx1, vy1, vx2, vy2), radius=16, fill=(16, 65, 38), outline=(34, 197, 94), width=1)
                    font_v = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 16)
                    draw.text(((vx1 + vx2) // 2, (vy1 + vy2) // 2), "✓ Type-Safe & Clean", font=font_v, fill=(200, 255, 220), anchor="mm")

    # ------------------ SCENE 2: CODE REPLACEMENT RULES ------------------
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.render_base_background(im, draw, rel_t)
        
        # Header Scene 2 (RTL Right-Aligned)
        h_prog = ease_out_quart(clamp01(rel_t / 0.6))
        hy = int(220 + (1 - h_prog) * 40)
        h1 = shape_ar("قواعد الاستبدال في كودك")
        h1_w = self.font_hero.getbbox(h1)[2]
        draw.text((self.W - 80 - h1_w, hy), h1, font=self.font_hero, fill=COLOR_TEXT_PRIMARY)
        
        h2 = shape_ar("احفظ هذه الدوال الأربع عند ترحيل موديولاتك")
        h2_w = self.font_subtitle.getbbox(h2)[2]
        draw.text((self.W - 80 - h2_w, hy + 90), h2, font=self.font_subtitle, fill=COLOR_TEXT_MUTED)
        
        rules = [
            ("this.env", "REMOVED", "لا وجود لمتغير env السحري بعد الآن", COLOR_RED, 0.6),
            ("useSubEnv()", "providePlugins()", "استبدال تزويد البيئة بالبلج إنز المعرفة", COLOR_PURPLE_LIGHT, 3.2),
            ("useEnv()", "usePlugin()", "الوصول المباشر والصريح لمثيلات البلج إن", COLOR_EMERALD, 5.8),
            ("Services", "Global Plugins", "ترحيل الخدمات العامة إلى Global Plugins", COLOR_AMBER, 8.4),
        ]
        
        start_y = 470
        for i, (old_t, new_t, desc, clr, c_start) in enumerate(rules):
            delta_t = rel_t - c_start
            if delta_t < 0:
                continue
                
            cw = 920
            ch = 220
            cx = (self.W - cw) // 2
            
            # 1. Card Container: Springs into view empty (delta_t: 0.0s to 0.45s)
            card_prog = smooth_spring(clamp01(delta_t / 0.45))
            cy = int(start_y + i * 255 + (1 - card_prog) * 70)
            
            self.draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=26, fill=COLOR_CARD_DARK, outline=COLOR_CARD_BORDER, width=2)
            
            # Calculate snug widths for pills and center the entire group horizontally
            old_bbox = self.font_code_bold.getbbox(old_t)
            old_txt_w = old_bbox[2] - old_bbox[0]
            old_pill_w = max(150, old_txt_w + 50)
            pill_h = 58
            pill_y = cy + 34
            
            new_bbox = self.font_code_bold.getbbox(new_t)
            new_txt_w = new_bbox[2] - new_bbox[0]
            new_pill_w = max(160, new_txt_w + 50)
            
            arrow_w = 48
            gap = 22
            total_pills_w = old_pill_w + gap + arrow_w + gap + new_pill_w
            
            # Center the whole group (old pill + arrow + new pill) in the card
            group_x = (self.W - total_pills_w) // 2
            old_x1 = group_x
            arrow_x1 = old_x1 + old_pill_w + gap
            arrow_x2 = arrow_x1 + arrow_w
            new_x1 = arrow_x2 + gap
            
            # 2. Old Tag: Pops into view (delta_t >= 0.4s to 0.8s)
            if delta_t >= 0.4:
                old_prog = ease_out_back(clamp01((delta_t - 0.4) / 0.35))
                cur_ow = int(old_pill_w * old_prog)
                cur_oh = int(pill_h * old_prog)
                
                ox = old_x1 + (old_pill_w - cur_ow) // 2
                oy = pill_y + (pill_h - cur_oh) // 2
                
                self.draw_rounded_rect(draw, (ox, oy, ox + cur_ow, oy + cur_oh), radius=16, fill=(45, 30, 40), outline=(80, 50, 70), width=1)
                
                if old_prog >= 0.5:
                    draw.text((old_x1 + old_pill_w // 2, pill_y + pill_h // 2), old_t, font=self.font_code_bold, fill=(240, 150, 150), anchor="mm")
                    
            # 3. Animated Arrow: Draws from left to right (delta_t >= 0.8s to 1.2s)
            if delta_t >= 0.8:
                arr_prog = ease_out_cubic(clamp01((delta_t - 0.8) / 0.35))
                cur_ax2 = arrow_x1 + int(arrow_w * arr_prog)
                ay = pill_y + pill_h // 2
                
                draw.line([(arrow_x1, ay), (cur_ax2, ay)], fill=COLOR_TEXT_MUTED, width=4)
                if arr_prog >= 0.6:
                    head_prog = (arr_prog - 0.6) / 0.4
                    sz = int(10 * head_prog)
                    draw.polygon([(cur_ax2, ay), (cur_ax2 - sz, ay - sz), (cur_ax2 - sz, ay + sz)], fill=COLOR_TEXT_MUTED)
                    
            # 4. New Tag: Pops into view snugly (delta_t >= 1.2s to 1.6s)
            if delta_t >= 1.2:
                new_prog = ease_out_back(clamp01((delta_t - 1.2) / 0.35))
                cur_nw = int(new_pill_w * new_prog)
                cur_nh = int(pill_h * new_prog)
                
                nx = new_x1 + (new_pill_w - cur_nw) // 2
                ny = pill_y + (pill_h - cur_nh) // 2
                
                new_text_fill = (0, 0, 0) if clr in (COLOR_AMBER, COLOR_EMERALD) else (255, 255, 255)
                self.draw_rounded_rect(draw, (nx, ny, nx + cur_nw, ny + cur_nh), radius=16, fill=clr)
                
                if new_prog >= 0.5:
                    draw.text((new_x1 + new_pill_w // 2, pill_y + pill_h // 2), new_t, font=self.font_code_bold, fill=new_text_fill, anchor="mm")
                    
            # 5. Explanatory Text: Fades in below, centered in the card (delta_t >= 1.6s to 2.1s)
            if delta_t >= 1.6:
                desc_prog = ease_out_cubic(clamp01((delta_t - 1.6) / 0.4))
                desc_ar = shape_ar(f"• {desc}")
                
                alpha = int(255 * desc_prog)
                txt_clr = (alpha, alpha, alpha)
                text_y = int(cy + 145 + (1 - desc_prog) * 12)
                draw.text((self.W // 2, text_y), desc_ar, font=self.font_subtitle, fill=txt_clr, anchor="mm")

    # ------------------ SCENE 3: ARCHITECTURAL DEEP DIVE ------------------
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.render_base_background(im, draw, rel_t)
        
        # Header Scene 3 (RTL Right-Aligned)
        h_prog = ease_out_quart(clamp01(rel_t / 0.6))
        hy = int(220 + (1 - h_prog) * 40)
        h1 = shape_ar("الأثر التقني في Odoo 20")
        h1_w = self.font_hero.getbbox(h1)[2]
        draw.text((self.W - 80 - h1_w, hy), h1, font=self.font_hero, fill=COLOR_TEXT_PRIMARY)
        
        h2 = shape_ar("لماذا هذا التحول ضروري لمستقبل النظام؟")
        h2_w = self.font_subtitle.getbbox(h2)[2]
        draw.text((self.W - 80 - h2_w, hy + 90), h2, font=self.font_subtitle, fill=COLOR_AMBER)
        
        pillars = [
            ("Modular & Isolated", "عزل تام للاعتماديات بدون تداخل المكونات أو تسريب البيانات.", COLOR_PURPLE, COLOR_EMERALD),
            ("Type-Safe & Predictable", "تتبع صريح لكل كائن وحالته مع توافقية ممتازة مع الفحص البرمجي.", COLOR_EMERALD, COLOR_EMERALD),
            ("Zero Global State Chaos", "وداعا لفوضى الكائنات العامة وتسهيل صيانة واختبار الكود.", (59, 130, 246), (96, 165, 250)),
            ("Global Services Reimagined", "خدمات النظام الأساسية أصبحت Plugins تضمن كفاءة وسرعة فائقة.", COLOR_AMBER, (251, 191, 36))
        ]
        
        font_num = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 42)
        font_c_title = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 34)
        font_c_desc = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 25)
        
        cw = 940
        ch = 200
        gap = 35
        start_y = 470
        cx = (self.W - cw) // 2
        
        pillar_icons = ["layers", "shield_check", "zap", "rocket"]
        for i, (p_title, p_desc, cir_clr, title_clr) in enumerate(pillars):
            p_start = 0.5 + i * 1.8
            p_prog = smooth_spring(clamp01((rel_t - p_start) / 0.75))
            if p_prog > 0:
                cy = int(start_y + i * (ch + gap) + (1 - p_prog) * 70)
                
                self.draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=26, fill=COLOR_CARD_DARK, outline=COLOR_CARD_BORDER, width=2)
                
                # Tech Icon Box on LEFT side (Subtle SaaS Accent)
                ico_box_w = 64
                ico_box_h = 64
                ico_box_x = cx + 30
                ico_box_y = cy + (ch - ico_box_h) // 2
                self.draw_rounded_rect(draw, (ico_box_x, ico_box_y, ico_box_x + ico_box_w, ico_box_y + ico_box_h), 
                                       radius=16, fill=(28, 22, 38), outline=cir_clr, width=1)
                self.paste_icon(im, pillar_icons[i], ico_box_x + 14, ico_box_y + 14, size=36)
                
                # Number Circle on RIGHT side (Consistent RTL layout)
                cir_d = 76
                cir_x = cx + cw - 35 - cir_d
                cir_y = cy + (ch - cir_d) // 2
                draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=cir_clr)
                draw.text((cir_x + cir_d // 2, cir_y + cir_d // 2), str(i + 1), font=font_num, fill=(255, 255, 255), anchor="mm")
                
                # Texts aligned to the right, just to the left of circle
                text_right = cir_x - 28
                
                # Title
                t_w = font_c_title.getbbox(p_title)[2]
                draw.text((text_right - t_w, cy + 42), p_title, font=font_c_title, fill=title_clr)
                
                # Description
                sh_desc = shape_ar(p_desc)
                d_w = font_c_desc.getbbox(sh_desc)[2]
                draw.text((text_right - d_w, cy + 112), sh_desc, font=font_c_desc, fill=(240, 240, 245))

    # ------------------ SCENE 4: CTA & PROFILE ------------------
    def render_scene_4(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.render_base_background(im, draw, rel_t)
        
        # Big Center Hero Card
        card_prog = smooth_spring(clamp01(rel_t / 0.8))
        cw = 920
        ch = 1140
        cx = (self.W - cw) // 2
        cy = int(340 + (1 - card_prog) * 90)
        
        self.draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=36, fill=(24, 20, 32), outline=COLOR_PURPLE, width=3)
        
        # Mascot top inside card
        if self.owl_img and rel_t >= 0.3:
            m_prog = smooth_spring(clamp01((rel_t - 0.3) / 0.6))
            mw = int(180 * m_prog)
            if mw > 20:
                mh = int(mw * (self.owl_img.height / self.owl_img.width))
                resized = self.owl_img.resize((mw, mh), Image.Resampling.LANCZOS)
                im.paste(resized, (cx + (cw - mw) // 2, cy + 50 + (180 - mh) // 2), resized)
            
        # Title Centered
        if rel_t >= 0.6:
            font_hero_cta = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 58)
            t1 = shape_ar("جاهز لتطوير Odoo 20؟")
            draw.text((self.W // 2, cy + 270), t1, font=font_hero_cta, fill=COLOR_TEXT_PRIMARY, anchor="mm")
            
            # Subtitle Centered
            font_sub_cta = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 32)
            t2 = shape_ar("احفظ هذا الدليل التقني كمرجع لك ولتيمك")
            draw.text((self.W // 2, cy + 345), t2, font=font_sub_cta, fill=COLOR_AMBER, anchor="mm")
            
        # Summary Feature Badges (Animated step by step)
        bullets = [
            ("وداعا لمتغير this.env والدوال القديمة", COLOR_RED, 1.2),
            ("أهلا بنظام Plugins الصريح والمباشر", COLOR_EMERALD, 2.0),
            ("كود منظم بالكامل و Type-Safe للمستقبل", COLOR_PURPLE, 2.8)
        ]
        
        font_bullet = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
        bullet_y = cy + 440
        b_gap = 90
        bw = cw - 120
        bh = 70
        bx = cx + 60
        
        for text, clr, b_start in bullets:
            if rel_t >= b_start:
                b_prog = smooth_spring(clamp01((rel_t - b_start) / 0.5))
                cur_bw = int(bw * b_prog)
                cur_bx = cx + 60 + (bw - cur_bw) // 2
                
                self.draw_rounded_rect(draw, (cur_bx, bullet_y, cur_bx + cur_bw, bullet_y + bh), radius=20, fill=(35, 28, 45), outline=(55, 45, 70), width=1)
                
                if b_prog >= 0.6:
                    # Color indicator tag on left
                    self.draw_rounded_rect(draw, (cur_bx + 10, bullet_y + 14, cur_bx + 18, bullet_y + bh - 14), radius=4, fill=clr)
                    sh_b = shape_ar(text)
                    draw.text((self.W // 2, bullet_y + bh // 2), sh_b, font=font_bullet, fill=(245, 245, 250), anchor="mm")
            bullet_y += b_gap
            
        # Instagram Account Card (Replaces the old profile box, springs in at rel_t >= 3.6s)
        if rel_t >= 3.6:
            ig_prog = smooth_spring(clamp01((rel_t - 3.6) / 0.7))
            ig_card_w = cw - 120
            ig_card_h = 210
            ig_card_x = cx + 60
            ig_card_y = int(cy + 770 + (1 - ig_prog) * 50)
            
            # Instagram card body with neon pink/purple outline
            self.draw_rounded_rect(draw, (ig_card_x, ig_card_y, ig_card_x + ig_card_w, ig_card_y + ig_card_h),
                                   radius=28, fill=(32, 22, 42), outline=(225, 48, 108), width=2)
            
            if ig_prog >= 0.5:
                # Instagram icon + handle centered
                ig_text = "@younisobed82"
                font_ig_handle = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 38)
                tbb = font_ig_handle.getbbox(ig_text)
                tw = tbb[2] - tbb[0]
                
                icon_sz = 52
                gap = 18
                total_ig_w = icon_sz + gap + tw
                start_ig_x = (self.W - total_ig_w) // 2
                icon_y = ig_card_y + 36
                
                self.draw_instagram_icon(draw, start_ig_x, icon_y, size=icon_sz, color=(225, 48, 108))
                draw.text((start_ig_x + icon_sz + gap, icon_y + icon_sz // 2), ig_text, font=font_ig_handle, fill=(255, 255, 255), anchor="lm")
                
                # Action pill button: "تابع الحساب للمزيد من الشروحات"
                if rel_t >= 4.2:
                    sub_prog = ease_out_back(clamp01((rel_t - 4.2) / 0.4))
                    base_btn_w = 440
                    base_btn_h = 56
                    cur_btn_w = int(base_btn_w * sub_prog)
                    cur_btn_h = int(base_btn_h * sub_prog)
                    sub_btn_x = (self.W - cur_btn_w) // 2
                    sub_btn_y = ig_card_y + 120 + (base_btn_h - cur_btn_h) // 2
                    
                    self.draw_rounded_rect(draw, (sub_btn_x, sub_btn_y, sub_btn_x + cur_btn_w, sub_btn_y + cur_btn_h),
                                           radius=18, fill=(225, 48, 108))
                    if sub_prog >= 0.5:
                        font_cta_follow = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 28)
                        draw.text((self.W // 2, ig_card_y + 120 + base_btn_h // 2), shape_ar("تابع الحساب للمزيد من الشروحات"), font=font_cta_follow, fill=(255, 255, 255), anchor="mm")

    def render_frame(self, t: float, total_duration: float, scenes: List[Dict[str, Any]]) -> Image.Image:
        active_scene = scenes[0]
        rel_t = t
        for sc in scenes:
            if sc["start"] <= t <= sc["end"]:
                active_scene = sc
                rel_t = t - sc["start"]
                break
                
        im = Image.new("RGB", (self.W, self.H), COLOR_BG_DARK)
        draw = ImageDraw.Draw(im)
        
        sc_id = active_scene["id"]
        dur = active_scene["dur"]
        
        if sc_id == "scene_0":
            self.render_scene_0(im, draw, rel_t, dur)
        elif sc_id == "scene_1":
            self.render_scene_1(im, draw, rel_t, dur)
        elif sc_id == "scene_2":
            self.render_scene_2(im, draw, rel_t, dur)
        elif sc_id == "scene_3":
            self.render_scene_3(im, draw, rel_t, dur)
        elif sc_id == "scene_4":
            self.render_scene_4(im, draw, rel_t, dur)
            
        # Top Progress Bar
        bar_w = int(self.W * (t / total_duration))
        draw.rectangle([0, 0, bar_w, 10], fill=COLOR_PURPLE_LIGHT)
        draw.rectangle([max(0, bar_w - 60), 0, bar_w, 10], fill=COLOR_AMBER)
        
        return im


# Audio Helper Functions
def load_wav_mono_f32(path: Path, target_sr: int = 44100) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
        
    if sampwidth == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sampwidth == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width: {sampwidth}")
        
    if n_channels > 1:
        data = data.reshape(-1, n_channels).mean(axis=1)
        
    if framerate != target_sr:
        new_len = int(len(data) * target_sr / framerate)
        data = np.interp(np.linspace(0, len(data), new_len, endpoint=False), np.arange(len(data)), data)
        
    return data.astype(np.float32)


async def generate_voiceover_edge(text: str, out_wav: Path, voice: str = "ar-SA-HamedNeural", rate: str = "+4%"):
    mp3_path = out_wav.with_suffix(".mp3")
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(mp3_path))
    
    cmd = [
        FFMPEG_PATH, "-y",
        "-i", str(mp3_path),
        "-ar", "44100", "-ac", "1",
        str(out_wav)
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    if mp3_path.exists():
        mp3_path.unlink()


def get_wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


async def build_full_reel():
    print("=" * 60)
    print("🚀 PRODUCING MOTION GRAPHICS REEL: ODOO 20 OWL 3 MIGRATION (V2 CLEAN)")
    print("=" * 60)
    
    # Step 1: Voiceover Generation per Scene
    scenes_def = []
    current_time = 0.0
    
    print("\n🎙️ Generating Studio Voiceover clips via Edge TTS (ar-SA-HamedNeural)...")
    for item in VO_SCRIPTS:
        sc_id = item["id"]
        wav_path = TEMP_DIR / f"{sc_id}_voice.wav"
        print(f"   -> Synthesizing: {item['title']}...")
        await generate_voiceover_edge(item["text"], wav_path)
        
        dur = get_wav_duration(wav_path) + 0.35
        scenes_def.append({
            "id": sc_id,
            "title": item["title"],
            "wav": wav_path,
            "start": current_time,
            "dur": dur,
            "end": current_time + dur
        })
        current_time += dur
        
    total_duration = current_time
    print(f"\n✅ Total Reel Duration: {total_duration:.2f} seconds ({len(scenes_def)} scenes)")
    
    # Concatenate Scene Audio
    master_voice_wav = TEMP_DIR / "master_voiceover.wav"
    concat_list = TEMP_DIR / "concat_audio.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for sc in scenes_def:
            f.write(f"file '{sc['wav'].name}'\n")
            
    concat_cmd = [
        FFMPEG_PATH, "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-ar", "44100", "-ac", "1",
        str(master_voice_wav)
    ]
    subprocess.run(concat_cmd, cwd=str(TEMP_DIR), capture_output=True, check=True)
    
    # Step 2: Render Frames to Raw Video Track via FFMPEG Pipe
    print("\n🎬 Rendering Frames to Video Pipe (1080x1920 @ 30 FPS)...")
    raw_video = TEMP_DIR / "raw_visual_track.mp4"
    engine = Owl3MigrationReelEngine()
    total_frames = int(total_duration * engine.fps)
    
    pipe_cmd = [
        FFMPEG_PATH, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{engine.W}x{engine.H}",
        "-pix_fmt", "rgb24",
        "-r", str(engine.fps),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(raw_video)
    ]
    
    proc = subprocess.Popen(pipe_cmd, stdin=subprocess.PIPE)
    for frame_idx in range(total_frames):
        t = frame_idx / engine.fps
        frame_img = engine.render_frame(t, total_duration, scenes_def)
        proc.stdin.write(frame_img.tobytes())
        if frame_idx % 90 == 0:
            print(f"   Frame {frame_idx}/{total_frames} ({frame_idx / total_frames * 100:.1f}%) rendered...")
            
    proc.stdin.close()
    proc.wait()
    print("✅ Visual track rendering completed!")
    
    # Step 3: Sound Design & Mixing (Lo-Fi BGM + SFX)
    print("\n🎧 Designing Multi-Track Audio & Synchronized SFX...")
    sr = 44100
    voice_track = load_wav_mono_f32(master_voice_wav, sr)
    total_samples = len(voice_track)
    mixed_audio = voice_track.copy()
    
    # Ducked Lo-Fi BGM
    bgm_file = SFX_DIR / "lofi_ambient.wav"
    if bgm_file.exists():
        bgm_data = load_wav_mono_f32(bgm_file, sr)
        repeats = int(np.ceil(total_samples / len(bgm_data)))
        bgm_loop = np.tile(bgm_data, repeats)[:total_samples]
        fade_len = int(0.5 * sr)
        bgm_loop[:fade_len] *= np.linspace(0, 1, fade_len)
        bgm_loop[-fade_len:] *= np.linspace(1, 0, fade_len)
        mixed_audio += bgm_loop * 0.09
        print("   ✔ Ambient Lo-Fi BGM layered.")
        
    # SFX Setup (Upgraded with new cinematic, stereo and tech sound design)
    whoosh = SFX_DIR / "whoosh.wav"
    whip_whoosh_stereo = SFX_DIR / "whip_whoosh_stereo.wav"
    cinematic_sub_boom = SFX_DIR / "cinematic_sub_boom.wav"
    cinematic_impact = SFX_DIR / "cinematic_impact.wav"
    glitch_digital = SFX_DIR / "glitch_digital.wav"
    tech_hud_ping = SFX_DIR / "tech_hud_ping.wav"
    cinematic_riser = SFX_DIR / "cinematic_riser.wav"
    
    paper_slide = SFX_DIR / "paper_slide.wav"
    stamp_thud = SFX_DIR / "stamp_thud.wav"
    slash_strike = SFX_DIR / "slash_strike.wav"
    warm_chime = SFX_DIR / "warm_chime.wav"
    pop_1 = SFX_DIR / "pop_harmonic_1.wav"
    pop_2 = SFX_DIR / "pop_harmonic_2.wav"
    pop_3 = SFX_DIR / "pop_harmonic_3.wav"
    click_1 = SFX_DIR / "key_click_1.wav"
    click_2 = SFX_DIR / "key_click_2.wav"
    
    k1 = SFX_DIR / "mech_key_1.wav"
    k2 = SFX_DIR / "mech_key_2.wav"
    k3 = SFX_DIR / "mech_key_3.wav"
    k4 = SFX_DIR / "mech_key_4.wav"
    
    cs1 = SFX_DIR / "card_slide_1.wav"
    cs2 = SFX_DIR / "card_slide_2.wav"
    cs3 = SFX_DIR / "card_slide_3.wav"
    
    code_bug_warning = SFX_DIR / "code_bug_warning.wav"
    migration_bounce = SFX_DIR / "migration_bounce.wav"
    code_success_chime = SFX_DIR / "code_success_chime.wav"
    
    s0 = scenes_def[0]["start"]
    s1 = scenes_def[1]["start"]
    s2 = scenes_def[2]["start"]
    s3 = scenes_def[3]["start"]
    s4 = scenes_def[4]["start"]
    
    sfx_events = [
        # Scene 0: Smooth orchestration with dedicated synced SFX
        (cinematic_sub_boom, s0 + 0.05, 0.45),
        (whip_whoosh_stereo, s0 + 0.25, 0.22),
        (paper_slide, s0 + 0.80, 0.16),
        (whoosh, s0 + 1.00, 0.16),
        (pop_1, s0 + 1.50, 0.18),
        
        # Real Mechanical Keyboard typing for 'this.env' (8 letters, 1 per character)
        (k1, s0 + 2.30, 0.24),
        (k2, s0 + 2.45, 0.24),
        (k3, s0 + 2.60, 0.22),
        (k1, s0 + 2.75, 0.24),
        (k4, s0 + 2.90, 0.26),
        (k2, s0 + 3.05, 0.24),
        (k3, s0 + 3.20, 0.24),
        (k1, s0 + 3.35, 0.26),
        
        # Digital Glitch + Sharp Slash Strike + Cinematic Impact for the red cancellation
        (glitch_digital, s0 + 3.75, 0.35),
        (slash_strike, s0 + 3.80, 0.32),
        (cinematic_impact, s0 + 3.82, 0.28),
        
        # Bottom Pill expand + content fade
        (paper_slide, s0 + 4.70, 0.16),
        (tech_hud_ping, s0 + 5.20, 0.28),
        
        # 3 Distinct Upward Card Slides (No repetitive pops!)
        (cs1, s0 + 6.20, 0.32),
        (cs2, s0 + 7.70, 0.32),
        (cs3, s0 + 9.20, 0.32),
        
        # Scene 1: Transition + OWL 2 card (Bug/Warning) + MIGRATION (Bounce) + OWL 3 card (Success Chime)
        (whip_whoosh_stereo, s1 - 0.12, 0.30),
        (paper_slide, s1 + 0.60, 0.18),
        (code_bug_warning, s1 + 1.30, 0.35),
        (migration_bounce, s1 + 2.80, 0.32),
        (paper_slide, s1 + 3.80, 0.18),
        (tech_hud_ping, s1 + 4.30, 0.26),
        (code_success_chime, s1 + 4.40, 0.38),
        
        # Scene 2: 4 replacement rules (5-step synchronized audio)
        (whip_whoosh_stereo, s2 - 0.12, 0.26),
        
        # Card 1 (0.6s)
        (cs1, s2 + 0.60, 0.24),
        (k1, s2 + 1.00, 0.18),
        (whoosh, s2 + 1.40, 0.12),
        (slash_strike, s2 + 1.80, 0.26),
        
        # Card 2 (3.2s)
        (cs2, s2 + 3.20, 0.24),
        (k2, s2 + 3.60, 0.18),
        (whoosh, s2 + 4.00, 0.12),
        (tech_hud_ping, s2 + 4.40, 0.26),
        
        # Card 3 (5.8s)
        (cs3, s2 + 5.80, 0.24),
        (k3, s2 + 6.20, 0.18),
        (whoosh, s2 + 6.60, 0.12),
        (code_success_chime, s2 + 7.00, 0.28),
        
        # Card 4 (8.4s)
        (cs1, s2 + 8.40, 0.24),
        (k1, s2 + 8.80, 0.18),
        (whoosh, s2 + 9.20, 0.12),
        (warm_chime, s2 + 9.60, 0.24),
        
        # Scene 3: 4 pillars
        (whip_whoosh_stereo, s3 - 0.12, 0.28),
        (cs1, s3 + 0.50, 0.22),
        (tech_hud_ping, s3 + 0.60, 0.24),
        (cs2, s3 + 2.30, 0.22),
        (cs3, s3 + 4.10, 0.22),
        (warm_chime, s3 + 5.90, 0.26),
        
        # Scene 4: CTA
        (whip_whoosh_stereo, s4 - 0.12, 0.28),
        (stamp_thud, s4 + 0.50, 0.24),
        (pop_1, s4 + 1.20, 0.20),
        (warm_chime, s4 + 1.80, 0.22),
    ]
    
    for sfx_path, t_sec, vol in sfx_events:
        if sfx_path.exists():
            s_data = load_wav_mono_f32(sfx_path, sr) * vol
            s_start = int(t_sec * sr)
            s_end = min(total_samples, s_start + len(s_data))
            chunk = s_end - s_start
            if chunk > 0:
                mixed_audio[s_start:s_end] += s_data[:chunk]
                
    max_v = np.max(np.abs(mixed_audio))
    if max_v > 0.95:
        mixed_audio = mixed_audio / max_v * 0.95
        
    final_soundtrack_wav = TEMP_DIR / "final_soundtrack.wav"
    int_pcm = (mixed_audio * 32767.0).astype(np.int16)
    with wave.open(str(final_soundtrack_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(int_pcm.tobytes())
        
    # Step 4: Final Multiplexing to Output MP4
    final_video_output = OUTPUT_DIR / "odoo20_owl3_env_to_plugins_reel.mp4"
    final_mux_cmd = [
        FFMPEG_PATH, "-y",
        "-i", str(raw_video),
        "-i", str(final_soundtrack_wav),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(final_video_output)
    ]
    subprocess.run(final_mux_cmd, capture_output=True, check=True)
    print(f"\n🎉 FULL PRODUCTION COMPLETE! Final Reel saved to:\n{final_video_output}")
    return final_video_output

if __name__ == "__main__":
    asyncio.run(build_full_reel())
