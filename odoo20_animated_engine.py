# -*- coding: utf-8 -*-
"""
High-End Tech Motion Graphics Engine: Full Dynamic Staggered Animation & SFX
Tailored for Eng. Younis | Topic: New Features of Odoo 20
Aesthetic: @sabbah.mkt (OpenMontage Style)
Features:
- Staggered, progressive animations for every single element across all 5 scenes
- Spring / overshoot physics (ease_out_back) and micro-interactions
- Refined typography with generous, breathing line-heights and zero collisions
- Multi-track synchronized SFX (Pop, Whoosh, Click, Ding) locked to visual cues
- Ducked Lo-Fi background ambience
- 100% Arabic rendering via IBM Plex Sans Arabic Bold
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
TEMP_DIR = BASE_DIR / "projects" / "odoo20_animated_temp"
TEMP_DIR.mkdir(parents=True, exist_ok=True)

FFMPEG_PATH = "ffmpeg"

def shape_ar(text: str) -> str:
    if not text or not HAS_ARABIC:
        return text
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

# --- Animation & Easing Utilities ---
def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))

def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - math.pow(1.0 - x, 3)

def ease_out_quart(x: float) -> float:
    x = clamp01(x)
    return 1.0 - math.pow(1.0 - x, 4)

def smooth_spring(x: float, c1: float = 0.8) -> float:
    """Silky-smooth, gentle deceleration spring (luxury Apple/Sabbah style, no harsh snap)."""
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def ease_out_back(x: float, c1: float = 0.9) -> float:
    """Dampened gentle spring overshoot."""
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def ease_out_quad(x: float) -> float:
    x = clamp01(x)
    return 1.0 - (1.0 - x) * (1.0 - x)

def float_offset(t: float, amp: float = 4.0, freq: float = 1.4, phase: float = 0.0) -> float:
    return math.sin((t * freq + phase) * 2.0 * math.pi) * amp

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

class DynamicSabbahEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Typography: Load verified Arabic fonts
        ibm_path = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        self.font_hero = ImageFont.truetype(ibm_path, 66)
        self.font_title = ImageFont.truetype(ibm_path, 52)
        self.font_card_title = ImageFont.truetype(ibm_path, 44)
        self.font_badge = ImageFont.truetype(ibm_path, 30)
        self.font_pill = ImageFont.truetype(ibm_path, 28)
        self.font_sub = ImageFont.truetype(ibm_path, 26)
        self.font_code = ImageFont.truetype(ibm_path, 26)
        self.font_sticker = ImageFont.truetype(ibm_path, 32)
        self.font_source = ImageFont.truetype(ibm_path, 20)
        
        # Load grid background
        bg_path = IMAGES_DIR / "grid_bg.jpg"
        self.bg_image = Image.open(bg_path).convert("RGBA")

    # --- Reusable Drawing Primitives ---
    def draw_yellow_highlight(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, 
                              cx: int, cy: int, scale: float = 1.0, alpha: float = 1.0, padding=(26, 10)):
        if scale <= 0.01:
            return
        shaped = shape_ar(text)
        bbox = draw.textbbox((0, 0), shaped, font=font)
        ink_w = bbox[2] - bbox[0]
        ink_h = bbox[3] - bbox[1]
        
        box_w = int((ink_w + padding[0] * 2) * scale)
        box_h = int((ink_h + padding[1] * 2) * scale)
        bx0 = cx - box_w // 2
        by0 = cy - box_h // 2
        
        draw.rounded_rectangle(
            [bx0, by0, bx0 + box_w, by0 + box_h],
            radius=int(14 * scale),
            fill=(254, 240, 138)
        )
        
        # 100% mathematically centered text ink inside yellow pill
        tx = cx - (bbox[0] + bbox[2]) // 2
        ty = cy - (bbox[1] + bbox[3]) // 2
        draw.text((tx, ty), shaped, font=font, fill=(17, 24, 39))

    def draw_plain_title(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, cx: int, cy: int, offset_y: float = 0.0):
        shaped = shape_ar(text)
        bbox = draw.textbbox((0, 0), shaped, font=font)
        tx = cx - (bbox[0] + bbox[2]) // 2
        ty = int(cy - (bbox[1] + bbox[3]) // 2 + offset_y)
        draw.text((tx, ty), shaped, font=font, fill=(17, 24, 39))

    def draw_instagram_icon(self, draw: ImageDraw.Draw, x: int, y: int, size: int = 34, color=(225, 48, 108)):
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

    def draw_mac_window(self, draw: ImageDraw.Draw, x: int, y: int, w: int, h: int, title: str, scale: float = 1.0):
        if scale <= 0.01:
            return
        # Calculate scaled dimensions around top center
        cur_w = int(w * scale)
        cur_h = int(h * scale)
        cur_x = x + (w - cur_w) // 2
        cur_y = y
        
        # Drop Shadow
        draw.rounded_rectangle([cur_x + 6, cur_y + 12, cur_x + cur_w + 6, cur_y + cur_h + 12], radius=24, fill=(209, 213, 219))
        # Window Body
        draw.rounded_rectangle([cur_x, cur_y, cur_x + cur_w, cur_y + cur_h], radius=24, fill=(17, 24, 39), outline=(55, 65, 81), width=2)
        # Header bar
        header_h = int(60 * scale)
        if header_h > 10:
            draw.rounded_rectangle([cur_x, cur_y, cur_x + cur_w, cur_y + header_h], radius=24, fill=(31, 41, 55))
            draw.rectangle([cur_x, cur_y + 24, cur_x + cur_w, cur_y + header_h], fill=(31, 41, 55))
            # Traffic lights
            draw.ellipse([cur_x + 24, cur_y + 22, cur_x + 40, cur_y + 38], fill=(239, 68, 68))
            draw.ellipse([cur_x + 48, cur_y + 22, cur_x + 64, cur_y + 38], fill=(245, 158, 11))
            draw.ellipse([cur_x + 72, cur_y + 22, cur_x + 88, cur_y + 38], fill=(34, 197, 94))
            # Title
            if scale > 0.8:
                draw.text((cur_x + 110, cur_y + 16), title, font=self.font_pill, fill=(156, 163, 175))

    def draw_tilted_sticker(self, im: Image.Image, text: str, cx: int, cy: int, 
                            angle: float = -6.0, scale: float = 1.0, bg_color=(254, 240, 138)):
        if scale <= 0.05:
            return
        sw, sh = 360, 84
        cur_sw = int(sw * scale)
        cur_sh = int(sh * scale)
        stk = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stk)
        sdraw.rounded_rectangle([4, 4, sw - 4, sh - 4], radius=18, fill=bg_color, outline=(234, 179, 8), width=3)
        st = shape_ar(text)
        tb = sdraw.textbbox((0, 0), st, font=self.font_sticker)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        sdraw.text(((sw - tw) // 2, (sh - th) // 2 - 4), st, font=self.font_sticker, fill=(17, 24, 39))
        
        if scale < 0.98 or scale > 1.02:
            stk = stk.resize((cur_sw, cur_sh), Image.BICUBIC)
            
        rot = stk.rotate(angle, resample=Image.BICUBIC, expand=True)
        im.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)

    # --- Scene 1: Odoo 20 Overview Diagram (Sequential Node & Card Stagger) ---
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # 1. Staggered Headline (Spacing refined: 310 and 435, buttery smooth glide)
        p_t1 = clamp01(rel_t / 0.50)
        dy1 = (1.0 - ease_out_cubic(p_t1)) * -30
        self.draw_plain_title(draw, "ما الجديد في", self.font_hero, 540, 310, offset_y=dy1)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.50)
        scale_t2 = smooth_spring(p_t2, c1=0.8)
        self.draw_yellow_highlight(draw, "Odoo 20 ؟", self.font_hero, 540, 435, scale=scale_t2)
        
        # 2. Central Odoo 20 Node & Branching Setup
        cx, cy = 540, 1030
        p_logo = clamp01((rel_t - 0.45) / 0.55)
        scale_logo = smooth_spring(p_logo, c1=0.8)
        
        # Float micro-interaction
        fy = float_offset(rel_t, amp=3.0, freq=1.0, phase=0.0) if rel_t > 0.95 else 0.0
        cur_cy = cy + fy
        
        sq_size = int(210 * scale_logo)
        half_sq = sq_size // 2
        
        # 3. 4 Branching Cards definitions (Aligned to voiceover: Perf @ 1.8s, UI @ 3.6s, AI @ 4.6s)
        nodes = [
            ("أسرع 3 أضعاف", "ORM 3x", (230, 246, 246), (0, 160, 157), cx + 280, cy - 230, 1.80, 0.2),   # Odoo Teal (Voice: الأداء)
            ("واجهات تفاعلية", "OWL UI", (252, 246, 236), (217, 119, 6), cx + 280, cy + 230, 3.60, 0.4),  # Odoo Amber (Voice: الواجهات)
            ("ذكاء اصطناعي", "AI CORE", (244, 239, 243), (113, 75, 103), cx - 280, cy - 230, 4.60, 0.6), # Odoo Purple (Voice: الذكاء الاصطناعي)
            ("أداء فائق معزز", "PERF 2.0", (243, 235, 242), (90, 59, 82), cx - 280, cy + 230, 5.30, 0.8), # Odoo Deep Plum
        ]
        
        # Draw Connectors (Strictly from outside the squircle, no dots inside!)
        if scale_logo > 0.3:
            for title, tag, tag_bg, tag_fg, nx, ny, t_start, phase in nodes:
                if rel_t < t_start - 0.25:
                    continue
                p_line = clamp01((rel_t - (t_start - 0.25)) / 0.50)
                
                n_fy = float_offset(rel_t, amp=3.0, freq=1.1, phase=phase) if rel_t >= t_start else 0.0
                cur_ny = ny + n_fy
                
                dx, dy = nx - cx, cur_ny - cur_cy
                dist = math.hypot(dx, dy)
                if dist > 10:
                    ux, uy = dx / dist, dy / dist
                    start_d = half_sq + 14
                    end_d = (dist - 135) * p_line
                    
                    if end_d > start_d:
                        curr = start_d
                        seg, gap = 12, 8
                        while curr < end_d:
                            p_a = (cx + ux * curr, cur_cy + uy * curr)
                            nxt = min(curr + seg, end_d)
                            p_b = (cx + ux * nxt, cur_cy + uy * nxt)
                            draw.line([p_a, p_b], fill=(209, 213, 219), width=3)
                            curr += seg + gap
                            
                        # Terminal anchor dot
                        dot_x, dot_y = cx + ux * start_d, cur_cy + uy * start_d
                        draw.ellipse([dot_x - 4, dot_y - 4, dot_x + 4, dot_y + 4], fill=(113, 75, 103))

        # Draw Orbit Ring around Central Node
        if scale_logo > 0.5:
            orbit_r = int(145 * scale_logo)
            steps = 48
            for s in range(steps):
                if s % 2 == 0:
                    a1 = (s / steps) * 2 * math.pi
                    a2 = ((s + 0.8) / steps) * 2 * math.pi
                    draw.line([(cx + orbit_r * math.cos(a1), cur_cy + orbit_r * math.sin(a1)),
                               (cx + orbit_r * math.cos(a2), cur_cy + orbit_r * math.sin(a2))], fill=(229, 231, 235), width=2)

        # Draw High-End Central Odoo 20 Squircle
        if sq_size > 15:
            # Drop shadow
            draw.rounded_rectangle([cx - half_sq + 6, cur_cy - half_sq + 12, cx + half_sq + 6, cur_cy + half_sq + 12], radius=int(50 * scale_logo), fill=(209, 213, 219))
            # Main Body
            draw.rounded_rectangle([cx - half_sq, cur_cy - half_sq, cx + half_sq, cur_cy + half_sq], radius=int(50 * scale_logo), fill=(113, 75, 103), outline=(255, 255, 255), width=3)
            
            if scale_logo > 0.75:
                # "Odoo" brand text
                odoo_txt = "Odoo"
                obb = draw.textbbox((0, 0), odoo_txt, font=self.font_title)
                ow = obb[2] - obb[0]
                draw.text((cx - ow // 2, cur_cy - 42), odoo_txt, font=self.font_title, fill=(255, 255, 255))
                
                # Golden "20" Pill (Mathematically 100% ink centered)
                pw, ph = 86, 36
                py = cur_cy + 24
                rx0, ry0, rx1, ry1 = cx - pw//2, py, cx + pw//2, py + ph
                draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=18, fill=(254, 240, 138))
                v_txt = "20"
                vbb = draw.textbbox((0, 0), v_txt, font=self.font_pill)
                rcx = (rx0 + rx1) // 2
                rcy = (ry0 + ry1) // 2
                draw.text((rcx - (vbb[0] + vbb[2]) // 2, rcy - (vbb[1] + vbb[3]) // 2), v_txt, font=self.font_pill, fill=(113, 75, 103))
        
        # 4. Draw the 4 Staggered Branching Cards
        for title, tag, tag_bg, tag_fg, nx, ny, t_start, phase in nodes:
            if rel_t < t_start:
                continue
                
            p_node = clamp01((rel_t - t_start) / 0.55)
            scale_node = smooth_spring(p_node, c1=0.7)
            
            n_fy = float_offset(rel_t, amp=3.0, freq=1.1, phase=phase) if p_node >= 1.0 else 0.0
            cur_ny = ny + n_fy
            
            cw = int(260 * scale_node)
            ch = int(122 * scale_node)
            if cw > 15 and ch > 15:
                # Shadow & Body
                draw.rounded_rectangle([nx - cw//2 + 4, cur_ny - ch//2 + 8, nx + cw//2 + 4, cur_ny + ch//2 + 8], radius=24, fill=(209, 213, 219))
                draw.rounded_rectangle([nx - cw//2, cur_ny - ch//2, nx + cw//2, cur_ny + ch//2], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
                
                if scale_node > 0.75:
                    # Tag Pill
                    tag_w, tag_h = 105, 30
                    tag_y = cur_ny - ch//2 + 14
                    draw.rounded_rectangle([nx - tag_w//2, tag_y, nx + tag_w//2, tag_y + tag_h], radius=15, fill=tag_bg)
                    tb = draw.textbbox((0, 0), tag, font=self.font_source)
                    draw.text((nx - (tb[2] - tb[0]) // 2, tag_y + (tag_h - (tb[3] - tb[1])) // 2 - 2), tag, font=self.font_source, fill=tag_fg)
                    
                    # Arabic title
                    s_lbl = shape_ar(title)
                    l_bb = draw.textbbox((0, 0), s_lbl, font=self.font_pill)
                    draw.text((nx - (l_bb[2] - l_bb[0]) // 2, tag_y + tag_h + 10), s_lbl, font=self.font_pill, fill=(17, 24, 39))

    # --- Scene 2: ORM Performance & Code Terminal (Staggered Code & Popups) ---
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # 1. Headline (Refined spacing & buttery smooth glide)
        p_t1 = clamp01(rel_t / 0.50)
        dy1 = (1.0 - ease_out_cubic(p_t1)) * -30
        self.draw_plain_title(draw, "استعلامات ORM السريعة", self.font_hero, 540, 310, offset_y=dy1)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.50)
        scale_t2 = smooth_spring(p_t2, c1=0.8)
        self.draw_yellow_highlight(draw, "أسرع بـ 3 أضعاف!", self.font_hero, 540, 435, scale=scale_t2)
        
        # 2. Terminal Window Drops in (t=0.5s, smooth glide)
        win_x, win_y, win_w, win_h = 80, 580, 920, 530
        p_win = clamp01((rel_t - 0.50) / 0.60)
        scale_win = smooth_spring(p_win, c1=0.7)
        
        cur_win_y = int(win_y - (1.0 - ease_out_cubic(p_win)) * 45)
        self.draw_mac_window(draw, win_x, cur_win_y, win_w, win_h, "odoo/models/sale_order.py", scale=scale_win)
        
        # 3. Code Lines Stagger (Typewriter / Progressive Appearance - Odoo Palette)
        code_lines = [
            ("# Odoo 20 Optimized Batch Fetch Engine", (156, 163, 175), 0.90),
            ("orders = env['sale.order'].search_fetch(", (0, 160, 157), 1.30),    # Odoo Teal
            ("    domain=[('state', '=', 'sale')],", (192, 132, 252), 1.70),       # Odoo Amethyst
            ("    field_names=['name', 'amount_total'],", (52, 211, 153), 2.10),   # Mint
            ("    limit=1000", (251, 191, 36), 2.50),                              # Amber
            (")", (0, 160, 157), 2.80),                                            # Odoo Teal
            ("# Zero N+1 Queries | Async Caching Active", (52, 211, 153), 3.20),
        ]
        
        code_base_y = cur_win_y + 85
        if scale_win > 0.8:
            for idx, (c_txt, c_col, t_line) in enumerate(code_lines):
                if rel_t >= t_line:
                    p_line = clamp01((rel_t - t_line) / 0.30)
                    draw.text((win_x + 36, code_base_y + idx * 56), c_txt, font=self.font_code, fill=c_col)
                    
        # 4. Tilted Sticker stamps down with smooth dampening (t=2.0s - Aligned to voice: أسرع بثلاثة أضعاف)
        p_stk = clamp01((rel_t - 2.00) / 0.50)
        if p_stk > 0:
            scale_stk = smooth_spring(p_stk, c1=1.2)
            self.draw_tilted_sticker(im, "أسرع 3 أضعاف!", 830, cur_win_y - 20, angle=8.0, scale=scale_stk)

        # 5. Metric Stat Pill slides up from bottom (t=5.8s - Aligned to voice: معالجة البيانات وبدون أي بطء)
        stat_w, stat_h = 780, 110
        stat_x = (1080 - stat_w) // 2
        stat_target_y = 1170
        p_stat = clamp01((rel_t - 5.80) / 0.55)
        if p_stat > 0:
            scale_stat = smooth_spring(p_stat, c1=0.7)
            cur_stat_y = int(stat_target_y + (1.0 - ease_out_cubic(p_stat)) * 40)
            
            draw.rounded_rectangle([stat_x + 4, cur_stat_y + 8, stat_x + stat_w + 4, cur_stat_y + stat_h + 8], radius=24, fill=(209, 213, 219))
            draw.rounded_rectangle([stat_x, cur_stat_y, stat_x + stat_w, cur_stat_y + stat_h], radius=24, fill=(255, 255, 255), outline=(0, 160, 157), width=2)
            
            stat_msg = shape_ar("زمن الاستعلام: انخفاض بنسبة 65%")
            st_bb = draw.textbbox((0, 0), stat_msg, font=self.font_badge)
            draw.text((stat_x + (stat_w - (st_bb[2] - st_bb[0])) // 2, cur_stat_y + 36), stat_msg, font=self.font_badge, fill=(0, 160, 157))

    # --- Scene 3: OWL UI & Kanban (Columns Stagger & Interaction - 100% Odoo Palette) ---
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # 1. Headline (Refined spacing & smooth glide)
        p_t1 = clamp01(rel_t / 0.50)
        dy1 = (1.0 - ease_out_cubic(p_t1)) * -30
        self.draw_plain_title(draw, "واجهة مستخدم عصرية", self.font_hero, 540, 310, offset_y=dy1)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.50)
        scale_t2 = smooth_spring(p_t2, c1=0.8)
        self.draw_yellow_highlight(draw, "بمكونات OWL تفاعلية", self.font_hero, 540, 435, scale=scale_t2)
        
        # 2. Browser Window Drops in (t=0.5s, smooth glide)
        win_x, win_y, win_w, win_h = 80, 580, 920, 530
        p_win = clamp01((rel_t - 0.50) / 0.60)
        scale_win = smooth_spring(p_win, c1=0.7)
        cur_win_y = int(win_y - (1.0 - ease_out_cubic(p_win)) * 45)
        self.draw_mac_window(draw, win_x, cur_win_y, win_w, win_h, "erp.company.com/web#action=crm", scale=scale_win)
        
        # 3. Kanban Columns Stagger (Aligned to voiceover)
        card_w = 260
        cols = [
            ("جديد", win_x + 35, (113, 75, 103), 1.30),     # Odoo Purple
            ("مؤهل", win_x + 330, (234, 163, 35), 2.30),    # Odoo Amber
            ("معتمد", win_x + 625, (0, 160, 157), 3.30)     # Odoo Teal
        ]
        
        if scale_win > 0.8:
            for c_title, cx, col_accent, t_col in cols:
                if rel_t < t_col:
                    continue
                p_col = clamp01((rel_t - t_col) / 0.55)
                dy_col = int((1.0 - ease_out_cubic(p_col)) * 40)
                cur_cy = cur_win_y + dy_col
                
                # Column Header
                draw.rounded_rectangle([cx, cur_cy + 80, cx + card_w, cur_cy + 120], radius=12, fill=(31, 41, 55))
                draw.rounded_rectangle([cx + 12, cur_cy + 92, cx + 22, cur_cy + 108], radius=3, fill=col_accent)
                s_ct = shape_ar(c_title)
                draw.text((cx + 34, cur_cy + 86), s_ct, font=self.font_code, fill=(243, 244, 246))
                
                # Mini interactive cards inside column
                for k in range(2):
                    ky = cur_cy + 135 + k * 160
                    draw.rounded_rectangle([cx, ky, cx + card_w, ky + 140], radius=16, fill=(255, 255, 255))
                    draw.rounded_rectangle([cx + 16, ky + 18, cx + 120, ky + 34], radius=6, fill=(229, 231, 235))
                    draw.rounded_rectangle([cx + 16, ky + 48, cx + 220, ky + 60], radius=4, fill=(243, 244, 246))
                    draw.rounded_rectangle([cx + 16, ky + 72, cx + 180, ky + 84], radius=4, fill=(243, 244, 246))
                    draw.rounded_rectangle([cx + 16, ky + 102, cx + 90, ky + 122], radius=8, fill=col_accent)

        # 4. Tilted Sticker stamps down (t=4.2s - Aligned to voice: تنقلاً فورياً وسلساً)
        p_stk = clamp01((rel_t - 4.20) / 0.50)
        if p_stk > 0:
            scale_stk = smooth_spring(p_stk, c1=1.2)
            self.draw_tilted_sticker(im, "Instant UI • تنقل فوري", 820, cur_win_y - 20, angle=6.0, scale=scale_stk, bg_color=(254, 240, 138))

        # 5. Metric Stat Pill slides up (t=6.8s - Aligned to voice: دون الحاجة لإعادة تحميل الصفحة)
        stat_w, stat_h = 780, 110
        stat_x = (1080 - stat_w) // 2
        stat_target_y = 1170
        p_stat = clamp01((rel_t - 6.80) / 0.55)
        if p_stat > 0:
            cur_stat_y = int(stat_target_y + (1.0 - ease_out_cubic(p_stat)) * 40)
            draw.rounded_rectangle([stat_x + 4, cur_stat_y + 8, stat_x + stat_w + 4, cur_stat_y + stat_h + 8], radius=24, fill=(209, 213, 219))
            draw.rounded_rectangle([stat_x, cur_stat_y, stat_x + stat_w, cur_stat_y + stat_h], radius=24, fill=(255, 255, 255), outline=(0, 160, 157), width=2)
            stat_msg = shape_ar("تنقل فوري بدون إعادة تحميل الصفحة")
            st_bb = draw.textbbox((0, 0), stat_msg, font=self.font_badge)
            draw.text((stat_x + (stat_w - (st_bb[2] - st_bb[0])) // 2, cur_stat_y + 36), stat_msg, font=self.font_badge, fill=(0, 160, 157))

    # --- Scene 4: AI & Automation Pipeline (Sequential Cards Slide-up from Bottom - 100% Odoo Palette) ---
    def render_scene_4(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # 1. Headline (Refined spacing & smooth glide)
        p_t1 = clamp01(rel_t / 0.50)
        dy1 = (1.0 - ease_out_cubic(p_t1)) * -30
        self.draw_plain_title(draw, "أتمتة ذكية متكاملة", self.font_hero, 540, 310, offset_y=dy1)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.50)
        scale_t2 = smooth_spring(p_t2, c1=0.8)
        self.draw_yellow_highlight(draw, "للعمليات والمحاسبة", self.font_hero, 540, 435, scale=scale_t2)
        
        # 2. 3-step pipeline flow sliding up from below one by one (Aligned to voiceover)
        # Card 1 @ 1.80s (من استلام الفواتير) | Card 2 @ 3.80s (وقراءتها بالذكاء الاصطناعي) | Card 3 @ 5.80s (حتى الاعتماد)
        steps = [
            ("1. استلام الفاتورة", "صورة الفاتورة / PDF", (113, 75, 103), 1.80),      # Odoo Purple
            ("2. استخراج ذكي (AI)", "مطابقة القيود والضرائب", (143, 93, 130), 3.80),  # Odoo Amethyst
            ("3. اعتماد فوري", "قيد محاسبي مسجل آلياً", (0, 160, 157), 5.80)          # Odoo Teal
        ]
        
        pipe_w = 860
        pipe_x = (1080 - pipe_w) // 2
        start_y = 590
        card_h = 152
        
        for idx, (s_title, s_sub, s_color, t_entry) in enumerate(steps):
            if rel_t < t_entry:
                continue
                
            p_card = clamp01((rel_t - t_entry) / 0.60)
            # Silky smooth slide up animation: travel 55px gently
            dy_card = int((1.0 - ease_out_cubic(p_card)) * 55)
            target_sy = start_y + idx * 180
            sy = target_sy + dy_card
            
            # Card Shadow
            draw.rounded_rectangle([pipe_x + 4, sy + 8, pipe_x + pipe_w + 4, sy + card_h + 8], radius=24, fill=(209, 213, 219))
            # Card Body
            draw.rounded_rectangle([pipe_x, sy, pipe_x + pipe_w, sy + card_h], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            
            # Right Accent Bar (RTL style - Odoo Brand Color)
            draw.rounded_rectangle([pipe_x + pipe_w - 20, sy + 20, pipe_x + pipe_w - 12, sy + card_h - 20], radius=4, fill=s_color)
            
            # Right-aligned text starting from the right side!
            text_right_margin = pipe_x + pipe_w - 48
            
            # Title at sy + 22
            st = shape_ar(s_title)
            bb_t = draw.textbbox((0, 0), st, font=self.font_card_title)
            w_t = bb_t[2] - bb_t[0]
            draw.text((text_right_margin - w_t, sy + 22), st, font=self.font_card_title, fill=(17, 24, 39))
            
            # Subtitle at sy + 94 (clear 30px separation, no collision!)
            ss = shape_ar(s_sub)
            bb_s = draw.textbbox((0, 0), ss, font=self.font_sub)
            w_s = bb_s[2] - bb_s[0]
            draw.text((text_right_margin - w_s, sy + 94), ss, font=self.font_sub, fill=(107, 114, 128))
            
            # Animated Checkmark badge on Left (centered vertically in card, smooth spring)
            p_chk = clamp01((rel_t - (t_entry + 0.25)) / 0.45)
            if p_chk > 0:
                scale_chk = smooth_spring(p_chk, c1=1.0)
                chk_cx = pipe_x + 55
                chk_cy = sy + card_h // 2
                chk_r = int(25 * scale_chk)
                draw.ellipse([chk_cx - chk_r, chk_cy - chk_r, chk_cx + chk_r, chk_cy + chk_r], fill=s_color)
                
                if scale_chk > 0.8:
                    # Centered Vector Checkmark
                    p1 = (chk_cx - 8, chk_cy)
                    p2 = (chk_cx - 2, chk_cy + 6)
                    p3 = (chk_cx + 8, chk_cy - 6)
                    draw.line([p1, p2], fill=(255, 255, 255), width=4)
                    draw.line([p2, p3], fill=(255, 255, 255), width=4)
            
            # Animated Down arrow between steps (smooth glide)
            if idx < len(steps) - 1:
                t_arrow = t_entry + 0.35
                if rel_t >= t_arrow:
                    p_arr = clamp01((rel_t - t_arrow) / 0.35)
                    ay = target_sy + card_h + 3
                    arr_dy = int((1.0 - ease_out_cubic(p_arr)) * -10)
                    draw.polygon([(540, ay + 16 + arr_dy), (528, ay + 5 + arr_dy), (552, ay + 5 + arr_dy)], fill=(156, 163, 175))
                    arr_dy = int((1.0 - ease_out_cubic(p_arr)) * -12)
                    draw.polygon([(540, ay + 16 + arr_dy), (528, ay + 5 + arr_dy), (552, ay + 5 + arr_dy)], fill=(156, 163, 175))

        # 3. Tilted Sticker stamps in (t=7.8s - Aligned to voice: بدون تدخل يدوي)
        p_stk = clamp01((rel_t - 7.80) / 0.35)
        if p_stk > 0:
            scale_stk = ease_out_back(p_stk, c1=2.5)
            self.draw_tilted_sticker(im, "أتمتة بدون تدخل يدوي!", 800, 560, angle=7.0, scale=scale_stk, bg_color=(254, 240, 138))

    # --- Scene 5: VIP Callout & CTA (Badge & CTA Button - 100% Odoo Palette) ---
    def render_scene_5(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # 1. Headline (Refined spacing: 310 and 435 & smooth glide)
        p_t1 = clamp01(rel_t / 0.50)
        dy1 = (1.0 - ease_out_cubic(p_t1)) * -30
        self.draw_plain_title(draw, "هل شركتك جاهزة", self.font_hero, 540, 310, offset_y=dy1)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.50)
        scale_t2 = smooth_spring(p_t2, c1=0.8)
        self.draw_yellow_highlight(draw, "للترقية إلى Odoo 20 ؟", self.font_hero, 540, 435, scale=scale_t2)
        
        # 2. Compact VIP Card drops in from top (t=0.6s, smooth glide)
        card_w, card_h = 880, 400
        card_x = (1080 - card_w) // 2
        card_target_y = 640
        
        p_card = clamp01((rel_t - 0.60) / 0.60)
        card_dy = int((1.0 - ease_out_cubic(p_card)) * 50)
        card_y = card_target_y + card_dy
        
        # Shadow & Card Body
        draw.rounded_rectangle([card_x + 6, card_y + 12, card_x + card_w + 6, card_y + card_h + 12], radius=36, fill=(209, 213, 219))
        draw.rounded_rectangle([card_x, card_y, card_x + card_w, card_y + card_h], radius=36, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
        
        # 3. Odoo 20 signature squircle badge pops in (t=1.0s)
        p_badge = clamp01((rel_t - 1.00) / 0.55)
        if p_badge > 0:
            scale_badge = smooth_spring(p_badge, c1=0.8)
            sq_w = int(160 * scale_badge)
            sq_h = int(130 * scale_badge)
            bcx, bcy = 540, card_y + 120
            
            # Drop shadow
            draw.rounded_rectangle([bcx - sq_w//2 + 4, bcy - sq_h//2 + 6, bcx + sq_w//2 + 4, bcy + sq_h//2 + 6], radius=int(28 * scale_badge), fill=(209, 213, 219))
            # Squircle Body
            draw.rounded_rectangle([bcx - sq_w//2, bcy - sq_h//2, bcx + sq_w//2, bcy + sq_h//2], radius=int(28 * scale_badge), fill=(113, 75, 103), outline=(255, 255, 255), width=2)
            
            if scale_badge > 0.8:
                # "Odoo" branding text
                odoo_txt = "Odoo"
                obb = draw.textbbox((0, 0), odoo_txt, font=self.font_title)
                draw.text((bcx - (obb[2] - obb[0]) // 2, bcy - sq_h//2 + 16), odoo_txt, font=self.font_title, fill=(255, 255, 255))
                
                # Golden "20" Pill (Mathematically 100% ink centered)
                pw, ph = 80, 34
                py = bcy + 18
                rx0, ry0, rx1, ry1 = bcx - pw//2, py, bcx + pw//2, py + ph
                draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=17, fill=(254, 240, 138))
                v_txt = "20"
                vbb = draw.textbbox((0, 0), v_txt, font=self.font_pill)
                rcx = (rx0 + rx1) // 2
                rcy = (ry0 + ry1) // 2
                draw.text((rcx - (vbb[0] + vbb[2]) // 2, rcy - (vbb[1] + vbb[3]) // 2), v_txt, font=self.font_pill, fill=(113, 75, 103))
        
        # 4. Tilted Sticker stamps down (t=1.8s)
        p_stk = clamp01((rel_t - 1.80) / 0.50)
        if p_stk > 0:
            scale_stk = smooth_spring(p_stk, c1=1.2)
            self.draw_tilted_sticker(im, "ابدأ الترقية الآن", 840, card_y - 20, angle=6.0, scale=scale_stk, bg_color=(254, 240, 138))

        # 5. CTA Follow Button Pill (Odoo Teal - Official Action Button Color!)
        btn_w, btn_h = 680, 96
        btn_x = (1080 - btn_w) // 2
        btn_target_y = card_y + 245
        p_btn = clamp01((rel_t - 2.40) / 0.55)
        if p_btn > 0:
            scale_btn = smooth_spring(p_btn, c1=0.8)
            cur_bw = int(btn_w * scale_btn)
            cur_bh = int(btn_h * scale_btn)
            cur_bx = 540 - cur_bw // 2
            cur_by = btn_target_y + (btn_h - cur_bh) // 2
            
            # Official Odoo Teal Button!
            draw.rounded_rectangle([cur_bx, cur_by, cur_bx + cur_bw, cur_by + cur_bh], radius=24, fill=(0, 160, 157))
            if scale_btn > 0.8:
                btn_txt = shape_ar("تابعنا للمزيد من أسرار أودو")
                b_bb = draw.textbbox((0, 0), btn_txt, font=self.font_badge)
                draw.text((540 - (b_bb[2] - b_bb[0]) // 2, cur_by + (cur_bh - (b_bb[3] - b_bb[1])) // 2 - 2), btn_txt, font=self.font_badge, fill=(255, 255, 255))

        # 6. Instagram Handle Badge (@younisobed82)
        p_ig = clamp01((rel_t - 3.20) / 0.50)
        if p_ig > 0:
            scale_ig = smooth_spring(p_ig, c1=0.8)
            ig_w, ig_h = int(440 * scale_ig), int(78 * scale_ig)
            ig_x = 540 - ig_w // 2
            ig_y = card_y + card_h + 35 + int((1.0 - scale_ig) * 15)
            
            draw.rounded_rectangle([ig_x + 4, ig_y + 6, ig_x + ig_w + 4, ig_y + ig_h + 6], radius=24, fill=(209, 213, 219))
            draw.rounded_rectangle([ig_x, ig_y, ig_x + ig_w, ig_y + ig_h], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            
            if scale_ig > 0.8:
                icon_size = 34
                ig_text = "@younisobed82"
                font = self.font_badge
                tbb = draw.textbbox((0, 0), ig_text, font=font)
                tw = tbb[2] - tbb[0]
                th = tbb[3] - tbb[1]
                
                spacing = 14
                total_content_w = icon_size + spacing + tw
                start_cx = ig_x + (ig_w - total_content_w) // 2
                
                icon_x = start_cx
                icon_y = ig_y + (ig_h - icon_size) // 2
                self.draw_instagram_icon(draw, icon_x, icon_y, size=icon_size, color=(225, 48, 108))
                
                text_x = icon_x + icon_size + spacing
                text_y = ig_y + (ig_h - th) // 2 - 4
                draw.text((text_x, text_y), ig_text, font=font, fill=(17, 24, 39))

    def render_frame(self, t: float, total_duration: float, scenes: List[Dict[str, Any]]) -> Image.Image:
        # Base canvas: technical grid paper
        im = self.bg_image.copy()
        draw = ImageDraw.Draw(im)
        
        # 1. Top Episodic Ribbon Tag (Removed per user request)
        # tag_text = "ODOO 20 • ARCHITECTURE & ENTERPRISE"
        
        # 2. Progress Line at very top (Odoo Teal brand color)
        progress = min(1.0, max(0.0, t / max(0.1, total_duration)))
        draw.rectangle([0, 0, int(self.width * progress), 14], fill=(0, 160, 157))
        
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
        
        # Render scene specific visuals with full staggered dynamic motion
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
            
        # 4. Footer Source Citation (Removed per user request)
        # footer_text = "SOURCE: ODOO.COM / ODOO 20 ROADMAP (OFFICIAL)"
        
        return im

async def build_odoo20_animated_reel():
    print("🚀 Initializing Odoo 20 High-End Animated Tech Reel Engine...")
    
    # 1. Reuse verified audio clips or define timings
    # Load timings from existing scene WAVs in odoo20_sabbah_temp
    SOURCE_AUDIO_DIR = BASE_DIR / "projects" / "odoo20_sabbah_temp"
    scenes_def = [
        {"idx": 0, "name": "Overview"},
        {"idx": 1, "name": "ORM Performance"},
        {"idx": 2, "name": "OWL UI"},
        {"idx": 3, "name": "AI Automation"},
        {"idx": 4, "name": "VIP CTA"}
    ]
    
    audio_clips = []
    current_time = 0.0
    for sc in scenes_def:
        idx = sc["idx"]
        clip_wav = SOURCE_AUDIO_DIR / f"scene_{idx}.wav"
        if not clip_wav.exists():
            raise FileNotFoundError(f"Missing scene audio: {clip_wav}")
        dur = get_audio_duration(str(clip_wav))
        sc["start"] = current_time
        sc["end"] = current_time + dur + 0.30
        current_time = sc["end"]
        audio_clips.append(str(clip_wav))
        print(f"   ✔ Scene {idx+1} [{sc['name']}]: {sc['start']:.2f}s -> {sc['end']:.2f}s (Dur: {dur:.2f}s)")
        
    total_duration = current_time
    print(f"[*] Total Reel Duration: {total_duration:.2f} seconds.")
    
    # 2. Master Voice Track (Always compile fresh from scene audio clips)
    master_voice_wav = SOURCE_AUDIO_DIR / "master_voice.wav"
    concat_txt = TEMP_DIR / "concat_list.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for c in audio_clips:
            clean_c = c.replace("\\", "/")
            f.write(f"file '{clean_c}'\n")
    subprocess.run([
        FFMPEG_PATH, "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        str(master_voice_wav)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
    # 3. Render High-Performance Video Frames
    print("🎬 Rendering dynamic motion graphics frames with spring physics...")
    engine = DynamicSabbahEngine()
    total_frames = int(total_duration * engine.fps)
    raw_video = TEMP_DIR / "animated_raw_video.mp4"
    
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
    print("✔ Visual frames compiled into smooth animated video.")
    
    # 4. Multi-Track SFX Synchronization & Mixing
    print("🔊 Engineering synchronized sound design (Pop, Whoosh, Click, Ding)...")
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
    
    # Lo-Fi Ambient Ducked BGM
    bgm_file = SFX_DIR / "lofi_ambient.wav"
    if bgm_file.exists():
        bgm_data = load_wav_mono_f32(bgm_file, sr)
        repeats = int(np.ceil(total_len / len(bgm_data)))
        bgm_loop = np.tile(bgm_data, repeats)[:total_len]
        fade_len = int(0.5 * sr)
        bgm_loop[:fade_len] *= np.linspace(0, 1, fade_len)
        bgm_loop[-fade_len:] *= np.linspace(1, 0, fade_len)
        mixed_audio += bgm_loop * 0.08  # ducked ambient
        print("   ✔ Ambient Lo-Fi BGM mixed.")
        
    # Load Rich Context-Aware SFX Library
    whoosh = SFX_DIR / "whoosh.wav"
    paper_slide = SFX_DIR / "paper_slide.wav"
    stamp_thud = SFX_DIR / "stamp_thud.wav"
    warm_chime = SFX_DIR / "warm_chime.wav"
    
    pop_1 = SFX_DIR / "pop_harmonic_1.wav"
    pop_2 = SFX_DIR / "pop_harmonic_2.wav"
    pop_3 = SFX_DIR / "pop_harmonic_3.wav"
    pop_4 = SFX_DIR / "pop_harmonic_4.wav"
    
    click_1 = SFX_DIR / "key_click_1.wav"
    click_2 = SFX_DIR / "key_click_2.wav"
    click_3 = SFX_DIR / "key_click_3.wav"
    
    # Precision SFX events locked to visual context
    s0 = scenes_def[0]["start"]
    s1 = scenes_def[1]["start"]
    s2 = scenes_def[2]["start"]
    s3 = scenes_def[3]["start"]
    s4 = scenes_def[4]["start"]
    
    sfx_events = [
        # Scene 0: Overview (Odoo 20 badge thud + 4 Ascending Haptic Pops aligned to speech)
        (stamp_thud, s0 + 0.45, 0.24),    # Odoo 20 central logo lands
        (pop_1, s0 + 1.80, 0.18),         # Card 1 (ORM 3x - Odoo Teal)
        (pop_2, s0 + 3.60, 0.18),         # Card 2 (OWL UI - Odoo Amber)
        (pop_3, s0 + 4.60, 0.18),         # Card 3 (AI CORE - Odoo Purple)
        (pop_4, s0 + 5.30, 0.18),         # Card 4 (PERF 2.0 - Odoo Plum)
        
        # Scene 1: ORM Terminal (Swoosh, Paper slide, Rhythmic Keyboard Typing, Stamp)
        (whoosh, s1 - 0.15, 0.22),        # Scene Transition
        (paper_slide, s1 + 0.50, 0.18),   # Terminal window slides in
        (click_1, s1 + 1.40, 0.14),       # Keyboard code typing
        (click_2, s1 + 1.90, 0.14),
        (stamp_thud, s1 + 2.00, 0.22),    # Sticker stamp (أسرع 3 أضعاف)
        (click_3, s1 + 2.40, 0.14),
        (click_1, s1 + 2.90, 0.14),
        (click_2, s1 + 4.00, 0.14),
        (paper_slide, s1 + 5.80, 0.18),   # Metric stat pill slides up (بدون أي بطء)
        
        # Scene 2: OWL UI (Swoosh, Paper slide, Column drops, Stamp)
        (whoosh, s2 - 0.15, 0.22),        # Scene Transition
        (paper_slide, s2 + 0.50, 0.18),   # Browser window drops
        (pop_1, s2 + 1.30, 0.16),         # Column 1 (جديد)
        (pop_2, s2 + 2.30, 0.16),         # Column 2 (مؤهل)
        (pop_3, s2 + 3.30, 0.16),         # Column 3 (معتمد)
        (stamp_thud, s2 + 4.20, 0.22),    # Sticker stamp (تنقل فوري)
        (paper_slide, s2 + 6.80, 0.18),   # Stat pill slides up (دون الحاجة لإعادة تحميل الصفحة)
        
        # Scene 3: Pipeline Flow (Velvet slide for each card sliding up)
        (whoosh, s3 - 0.15, 0.22),        # Scene Transition
        (paper_slide, s3 + 1.80, 0.18),   # Step 1 (استلام الفاتورة)
        (paper_slide, s3 + 3.80, 0.18),   # Step 2 (استخراج ذكي)
        (paper_slide, s3 + 5.80, 0.18),   # Step 3 (اعتماد فوري)
        (warm_chime, s3 + 6.10, 0.24),    # Invoice approval checkmark chime
        (stamp_thud, s3 + 7.80, 0.22),    # Sticker stamp (بدون تدخل يدوي)
        
        # Scene 4: VIP CTA
        (whoosh, s4 - 0.15, 0.22),        # Scene Transition
        (paper_slide, s4 + 0.60, 0.18),   # VIP Card drops
        (stamp_thud, s4 + 1.00, 0.24),    # Odoo 20 badge lands
        (stamp_thud, s4 + 1.80, 0.22),    # Sticker stamp
        (pop_1, s4 + 2.60, 0.20),         # CTA button pops up
        (pop_2, s4 + 3.20, 0.16),         # Instagram pill pops up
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
        
    # Mux into final output video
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
    print(f"\n🎉 ALL DONE! Animated Viral Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    asyncio.run(build_odoo20_animated_reel())
