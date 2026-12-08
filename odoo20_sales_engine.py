# -*- coding: utf-8 -*-
"""
High-End Tech Motion Graphics Engine: Odoo 20 Sales Features
Tailored for Eng. Younis | Topic: ميزات تطبيق المبيعات في أودو 20
Aesthetic: @sabbah.mkt (OpenMontage Minimalist Tech Luxury)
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

BASE_DIR = Path(r"D:\motion_graphics_reels")
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
SFX_DIR = ASSETS_DIR / "sfx"
IMAGES_DIR = ASSETS_DIR / "images"
OUTPUT_DIR = BASE_DIR / "output"
PROJECT_DIR = BASE_DIR / "projects" / "odoo20_sales_reel"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PROJECT_DIR.mkdir(parents=True, exist_ok=True)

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

def smooth_spring(x: float, c1: float = 0.8) -> float:
    """Silky-smooth, luxury deceleration spring (OpenMontage style)."""
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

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

class Odoo20SalesReelEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Typography: Load verified Arabic fonts
        ibm_path = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        self.font_hero = ImageFont.truetype(ibm_path, 64)
        self.font_title = ImageFont.truetype(ibm_path, 50)
        self.font_card_title = ImageFont.truetype(ibm_path, 42)
        self.font_badge = ImageFont.truetype(ibm_path, 28)
        self.font_pill = ImageFont.truetype(ibm_path, 26)
        self.font_sub = ImageFont.truetype(ibm_path, 24)
        self.font_code = ImageFont.truetype(ibm_path, 24)
        self.font_sticker = ImageFont.truetype(ibm_path, 30)
        self.font_small = ImageFont.truetype(ibm_path, 20)
        
        # Load grid background
        bg_path = IMAGES_DIR / "grid_bg.jpg"
        if bg_path.exists():
            self.bg_image = Image.open(bg_path).convert("RGBA")
        else:
            self.bg_image = Image.new("RGBA", (self.width, self.height), (248, 249, 250, 255))

    # --- Reusable Drawing Helpers ---
    def draw_yellow_highlight(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, 
                              cx: int, cy: int, scale: float = 1.0, padding=(26, 10)):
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
        
        tx = cx - (bbox[0] + bbox[2]) // 2
        ty = cy - (bbox[1] + bbox[3]) // 2
        draw.text((tx, ty), shaped, font=font, fill=(17, 24, 39))

    def draw_plain_title(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, cx: int, cy: int, offset_y: float = 0.0):
        shaped = shape_ar(text)
        bbox = draw.textbbox((0, 0), shaped, font=font)
        tx = cx - (bbox[0] + bbox[2]) // 2
        ty = int(cy - (bbox[1] + bbox[3]) // 2 + offset_y)
        draw.text((tx, ty), shaped, font=font, fill=(17, 24, 39))

    def draw_top_pill(self, draw: ImageDraw.Draw, category: str = "ODOO 20 • SALES REVOLUTION"):
        cx, cy = 540, 150
        pw, ph = 460, 56
        draw.rounded_rectangle([cx - pw//2, cy - ph//2, cx + pw//2, cy + ph//2], radius=28, fill=(243, 244, 246), outline=(209, 213, 219), width=2)
        # Dot
        draw.ellipse([cx - pw//2 + 22, cy - 6, cx - pw//2 + 34, cy + 6], fill=(113, 75, 103)) # Odoo Purple
        shaped = shape_ar(category)
        tb = draw.textbbox((0, 0), shaped, font=self.font_pill)
        draw.text((cx - (tb[0] + tb[2])//2 + 10, cy - (tb[1] + tb[3])//2), shaped, font=self.font_pill, fill=(75, 85, 99))

    def draw_tilted_sticker(self, im: Image.Image, text: str, cx: int, cy: int, 
                            angle: float = -5.0, scale: float = 1.0, bg_color=(254, 240, 138)):
        if scale <= 0.05:
            return
        sw, sh = 400, 80
        cur_sw = int(sw * scale)
        cur_sh = int(sh * scale)
        stk = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stk)
        sdraw.rounded_rectangle([4, 4, sw - 4, sh - 4], radius=16, fill=bg_color, outline=(234, 179, 8), width=3)
        st = shape_ar(text)
        tb = sdraw.textbbox((0, 0), st, font=self.font_sticker)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        sdraw.text(((sw - tw) // 2, (sh - th) // 2 - 4), st, font=self.font_sticker, fill=(17, 24, 39))
        
        if scale < 0.98 or scale > 1.02:
            stk = stk.resize((cur_sw, cur_sh), Image.BICUBIC)
            
        rot = stk.rotate(angle, resample=Image.BICUBIC, expand=True)
        im.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)

    def draw_mac_window_shell(self, draw: ImageDraw.Draw, x: int, y: int, w: int, h: int, title: str, scale: float = 1.0):
        if scale <= 0.01:
            return
        cur_w = int(w * scale)
        cur_h = int(h * scale)
        cur_x = x + (w - cur_w) // 2
        cur_y = y
        
        # Shadow
        draw.rounded_rectangle([cur_x + 6, cur_y + 12, cur_x + cur_w + 6, cur_y + cur_h + 12], radius=24, fill=(215, 219, 226))
        # Window body
        draw.rounded_rectangle([cur_x, cur_y, cur_x + cur_w, cur_y + cur_h], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
        # Header bar
        header_h = int(64 * scale)
        if header_h > 12:
            draw.rounded_rectangle([cur_x, cur_y, cur_x + cur_w, cur_y + header_h], radius=24, fill=(243, 244, 246))
            draw.rectangle([cur_x, cur_y + 24, cur_x + cur_w, cur_y + header_h], fill=(243, 244, 246))
            draw.line([cur_x, cur_y + header_h, cur_x + cur_w, cur_y + header_h], fill=(229, 231, 235), width=2)
            # Mac dots
            draw.ellipse([cur_x + 24, cur_y + 24, cur_x + 40, cur_y + 40], fill=(239, 68, 68))
            draw.ellipse([cur_x + 48, cur_y + 24, cur_x + 64, cur_y + 40], fill=(245, 158, 11))
            draw.ellipse([cur_x + 72, cur_y + 24, cur_x + 88, cur_y + 40], fill=(34, 197, 94))
            if scale > 0.8:
                draw.text((cur_x + 110, cur_y + 20), title, font=self.font_pill, fill=(107, 114, 128))

    # =========================================================================
    # SCENE 0: Hook - The Odoo 20 Sales Revolution (0 -> ~8.9s)
    # =========================================================================
    def render_scene_0(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # 1. Headline
        p_t1 = clamp01(rel_t / 0.50)
        dy1 = (1.0 - ease_out_cubic(p_t1)) * -30
        self.draw_plain_title(draw, "ثورة المبيعات في", self.font_hero, 540, 300, offset_y=dy1)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.50)
        scale_t2 = smooth_spring(p_t2, c1=0.8)
        self.draw_yellow_highlight(draw, "Odoo 20 🚀", self.font_hero, 540, 420, scale=scale_t2)
        
        # 2. Central Squircle Node
        cx, cy = 540, 990
        p_logo = clamp01((rel_t - 0.40) / 0.55)
        scale_logo = smooth_spring(p_logo, c1=0.8)
        
        fy = float_offset(rel_t, amp=3.5, freq=1.2, phase=0.0) if rel_t > 0.9 else 0.0
        cur_cy = int(cy + fy)
        
        # 4 Branching Feature Cards
        nodes = [
            ("قفل الفوترة", "INVOICE LOCK", (244, 239, 243), (113, 75, 103), cx - 290, cy - 240, 1.40), # Top-Left
            ("عروض بدون منتج", "NO PRODUCT", (230, 246, 246), (0, 160, 157), cx + 290, cy - 240, 2.60),  # Top-Right
            ("هوامش تفاعلية", "DYNAMIC MARGIN", (254, 243, 199), (180, 83, 9), cx - 290, cy + 240, 3.80), # Bot-Left
            ("عمولات بالتحصيل", "PAID COMMISSION", (236, 253, 245), (16, 185, 129), cx + 290, cy + 240, 4.80), # Bot-Right
        ]
        
        # Draw Connectors
        if scale_logo > 0.4:
            for title, tag, tag_bg, tag_fg, nx, ny, t_start in nodes:
                if rel_t < t_start - 0.20:
                    continue
                p_l = clamp01((rel_t - (t_start - 0.20)) / 0.40)
                # Draw subtle connecting line
                draw.line([cx, cur_cy, int(cx + (nx - cx) * p_l), int(cur_cy + (ny - cur_cy) * p_l)], fill=(209, 213, 219), width=3)
                
        # Draw Central Logo Squircle
        if scale_logo > 0.05:
            box_s = int(220 * scale_logo)
            draw.rounded_rectangle([cx - box_s//2 + 6, cur_cy - box_s//2 + 10, cx + box_s//2 + 6, cur_cy + box_s//2 + 10], radius=36, fill=(229, 231, 235))
            draw.rounded_rectangle([cx - box_s//2, cur_cy - box_s//2, cx + box_s//2, cur_cy + box_s//2], radius=36, fill=(113, 75, 103), outline=(90, 59, 82), width=3)
            # Text inside
            st1 = shape_ar("Odoo 20")
            st2 = shape_ar("SALES")
            tb1 = draw.textbbox((0, 0), st1, font=self.font_title)
            tb2 = draw.textbbox((0, 0), st2, font=self.font_badge)
            draw.text((cx - (tb1[0] + tb1[2])//2, cur_cy - 42), st1, font=self.font_title, fill=(255, 255, 255))
            draw.text((cx - (tb2[0] + tb2[2])//2, cur_cy + 18), st2, font=self.font_badge, fill=(254, 240, 138))
            
        # Draw Branching Cards
        for title, tag, tag_bg, tag_fg, nx, ny, t_start in nodes:
            if rel_t < t_start:
                continue
            p_n = clamp01((rel_t - t_start) / 0.45)
            s_n = smooth_spring(p_n, c1=0.8)
            cw, ch = int(250 * s_n), int(140 * s_n)
            cx0, cy0 = nx - cw//2, ny - ch//2
            draw.rounded_rectangle([cx0 + 4, cy0 + 8, cx0 + cw + 4, cy0 + ch + 8], radius=20, fill=(229, 231, 235))
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=20, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            if s_n > 0.7:
                # Tag pill
                tw, th = 160, 32
                draw.rounded_rectangle([nx - tw//2, cy0 + 18, nx + tw//2, cy0 + 18 + th], radius=16, fill=tag_bg)
                draw.text((nx - 60, cy0 + 22), tag, font=self.font_small, fill=tag_fg)
                # Title
                st = shape_ar(title)
                tb = draw.textbbox((0, 0), st, font=self.font_sub)
                draw.text((nx - (tb[0] + tb[2])//2, cy0 + 72), st, font=self.font_sub, fill=(17, 24, 39))

        # Bottom Tilted Sticker
        if rel_t > 5.5:
            p_stk = clamp01((rel_t - 5.5) / 0.40)
            self.draw_tilted_sticker(im, "ميزات كنا نبرمجها.. مدمجة الآن! ⚡", 540, 1560, angle=-4.0, scale=smooth_spring(p_stk, c1=0.9))

    # =========================================================================
    # SCENE 1: Mark as Fully Invoiced / Lock Invoicing (8.9s -> 19.0s)
    # =========================================================================
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        # 1. Headline
        p_t1 = clamp01(rel_t / 0.45)
        self.draw_plain_title(draw, "الفوترة انقفلت؟", self.font_hero, 540, 300, offset_y=(1.0 - ease_out_cubic(p_t1)) * -30)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.45)
        self.draw_yellow_highlight(draw, "البيع مستمر! 🔒", self.font_hero, 540, 420, scale=smooth_spring(p_t2, c1=0.8))
        
        # 2. Sales Order Mac Window
        p_win = clamp01((rel_t - 0.40) / 0.50)
        s_win = smooth_spring(p_win, c1=0.8)
        win_x, win_y, win_w, win_h = 90, 560, 900, 820
        self.draw_mac_window_shell(draw, win_x, win_y, win_w, win_h, "odoo-erp.internal/sales/SO-2026-042", scale=s_win)
        
        if s_win > 0.7:
            # Sales Order Header Info
            draw.text((win_x + 40, win_y + 90), "SO-2026-042", font=self.font_card_title, fill=(17, 24, 39))
            draw.text((win_x + 40, win_y + 145), shape_ar("العميل: شركة الريادة للتقنية"), font=self.font_sub, fill=(107, 114, 128))
            
            # Action Buttons Row
            # Button 1: Close Invoicing (Mark Fully Invoiced)
            p_b1 = clamp01((rel_t - 1.6) / 0.40)
            if p_b1 > 0.05:
                sb1 = smooth_spring(p_b1, c1=0.8)
                bw, bh = int(360 * sb1), int(64 * sb1)
                bx, by = win_x + 40, win_y + 200
                draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=16, fill=(254, 242, 242), outline=(239, 68, 68), width=2)
                if sb1 > 0.7:
                    draw.text((bx + 24, by + 16), shape_ar("🔒 قفل الفوترة (Mark Fully Invoiced)"), font=self.font_pill, fill=(185, 28, 28))
                    
            # Button 2: Create Invoice (Blocked/Disabled with lock)
            p_b2 = clamp01((rel_t - 3.0) / 0.40)
            if p_b2 > 0.05:
                sb2 = smooth_spring(p_b2, c1=0.8)
                bw, bh = int(280 * sb2), int(64 * sb2)
                bx, by = win_x + 420, win_y + 200
                draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=16, fill=(243, 244, 246), outline=(209, 213, 219), width=2)
                if sb2 > 0.7:
                    draw.text((bx + 20, by + 16), shape_ar("⛔ إنشاء الفاتورة (مقفلة)"), font=self.font_pill, fill=(156, 163, 175))

            # Order Lines Table
            p_tbl = clamp01((rel_t - 4.2) / 0.40)
            if p_tbl > 0.1:
                # Table header
                ty = win_y + 300
                draw.rounded_rectangle([win_x + 30, ty, win_x + win_w - 30, ty + 50], radius=12, fill=(249, 250, 251))
                draw.text((win_x + 60, ty + 12), shape_ar("البند / الوصف"), font=self.font_sub, fill=(107, 114, 128))
                draw.text((win_x + 520, ty + 12), shape_ar("الكمية"), font=self.font_sub, fill=(107, 114, 128))
                draw.text((win_x + 680, ty + 12), shape_ar("السعر"), font=self.font_sub, fill=(107, 114, 128))
                
                # Line 1 (Editable)
                l1_y = ty + 65
                draw.rounded_rectangle([win_x + 30, l1_y, win_x + win_w - 30, l1_y + 70], radius=14, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
                draw.text((win_x + 60, l1_y + 18), shape_ar("تطوير واجهات وتكامل أنظمة"), font=self.font_sub, fill=(17, 24, 39))
                draw.text((win_x + 530, l1_y + 18), "1", font=self.font_sub, fill=(17, 24, 39))
                draw.text((win_x + 670, l1_y + 18), "$ 4,500", font=self.font_sub, fill=(16, 185, 129))
                
                # Line 2 (Editable)
                l2_y = l1_y + 85
                draw.rounded_rectangle([win_x + 30, l2_y, win_x + win_w - 30, l2_y + 70], radius=14, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
                draw.text((win_x + 60, l2_y + 18), shape_ar("استشارات حوكمة وأمان سحابي"), font=self.font_sub, fill=(17, 24, 39))
                draw.text((win_x + 530, l2_y + 18), "2", font=self.font_sub, fill=(17, 24, 39))
                draw.text((win_x + 670, l2_y + 18), "$ 2,000", font=self.font_sub, fill=(16, 185, 129))

                # Green indicator: "تعديل الكميات والبنود متاح بحرية"
                p_ind = clamp01((rel_t - 5.8) / 0.40)
                if p_ind > 0.1:
                    iy = l2_y + 90
                    draw.rounded_rectangle([win_x + 40, iy, win_x + win_w - 40, iy + 60], radius=16, fill=(236, 253, 245), outline=(52, 211, 153), width=2)
                    draw.text((win_x + 70, iy + 14), shape_ar("✔ تعديل البنود متاح دون الحاجة لفك تجميد أمر البيع"), font=self.font_pill, fill=(6, 95, 70))

        # Bottom Tilted Sticker
        if rel_t > 6.8:
            p_stk = clamp01((rel_t - 6.8) / 0.40)
            self.draw_tilted_sticker(im, "حوكمة مالية مرنة بدون تعطيل العمليات 🛡️", 540, 1540, angle=3.0, scale=smooth_spring(p_stk, c1=0.9))

    # =========================================================================
    # SCENE 2: Modular Quotations & No Product Needed (19.0s -> 30.7s)
    # =========================================================================
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        p_t1 = clamp01(rel_t / 0.45)
        self.draw_plain_title(draw, "عروض أسعار ذكية:", self.font_hero, 540, 300, offset_y=(1.0 - ease_out_cubic(p_t1)) * -30)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.45)
        self.draw_yellow_highlight(draw, "بدون تسجيل كود منتج! ⚡", self.font_hero, 540, 420, scale=smooth_spring(p_t2, c1=0.8))
        
        # Sales Quotation Builder Card
        p_card = clamp01((rel_t - 0.40) / 0.50)
        s_card = smooth_spring(p_card, c1=0.8)
        win_x, win_y, win_w, win_h = 90, 560, 900, 830
        self.draw_mac_window_shell(draw, win_x, win_y, win_w, win_h, "odoo-erp.internal/sales/quotations/new", scale=s_card)
        
        if s_card > 0.7:
            # 1. New Dropdown with Templates
            p_drp = clamp01((rel_t - 1.2) / 0.40)
            if p_drp > 0.1:
                s_drp = smooth_spring(p_drp, c1=0.8)
                dx, dy, dw, dh = win_x + 40, win_y + 90, int(380 * s_drp), int(64 * s_drp)
                draw.rounded_rectangle([dx, dy, dx + dw, dy + dh], radius=16, fill=(113, 75, 103)) # Odoo Purple
                if s_drp > 0.7:
                    draw.text((dx + 24, dy + 16), shape_ar("✨ اختيار القالب (New Dropdown) ▾"), font=self.font_pill, fill=(255, 255, 255))
                    
            # 2. Description-Only Line Card (Highlighted in Yellow/Amber)
            p_line = clamp01((rel_t - 2.8) / 0.45)
            if p_line > 0.1:
                s_line = smooth_spring(p_line, c1=0.8)
                lx, ly, lw, lh = win_x + 40, win_y + 190, win_w - 80, int(220 * s_line)
                draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=20, fill=(254, 252, 232), outline=(250, 204, 21), width=2)
                if s_line > 0.7:
                    # Tag
                    draw.rounded_rectangle([lx + 24, ly + 20, lx + 280, ly + 58], radius=12, fill=(254, 240, 138))
                    draw.text((lx + 38, ly + 26), shape_ar("⚡ بند بيع بالوصف فقط"), font=self.font_sub, fill=(133, 77, 14))
                    
                    # Fields
                    draw.text((lx + 24, ly + 80), shape_ar("الوصف: صيانة طارئة لخوادم البيانات والاستضافة"), font=self.font_sub, fill=(17, 24, 39))
                    draw.text((lx + 24, ly + 125), shape_ar("كود المنتج: [غير مطلوب - خدمة مباشرة]"), font=self.font_sub, fill=(107, 114, 128))
                    
                    # Qty and Price
                    draw.text((lx + 24, ly + 168), shape_ar("الكمية: 1 ساعة"), font=self.font_sub, fill=(17, 24, 39))
                    draw.text((lx + 420, ly + 168), shape_ar("السعر: 1,800 ريال"), font=self.font_sub, fill=(16, 185, 129))

            # 3. Product Images Toggle Pill
            p_img = clamp01((rel_t - 5.5) / 0.40)
            if p_img > 0.1:
                s_img = smooth_spring(p_img, c1=0.8)
                ix, iy, iw, ih = win_x + 40, win_y + 450, win_w - 80, int(90 * s_img)
                draw.rounded_rectangle([ix, iy, ix + iw, iy + ih], radius=18, fill=(240, 253, 250), outline=(45, 212, 191), width=2)
                if s_img > 0.7:
                    draw.text((ix + 30, iy + 28), shape_ar("🖼️ إظهار صور المنتجات بالطباعة والـ Portal تلقائياً"), font=self.font_pill, fill=(15, 118, 110))
                    # Switch pill [ON]
                    draw.rounded_rectangle([ix + iw - 120, iy + 24, ix + iw - 30, iy + 66], radius=16, fill=(16, 185, 129))
                    draw.text((ix + iw - 95, iy + 28), "ON", font=self.font_pill, fill=(255, 255, 255))

            # 4. Save as Template Action
            p_act = clamp01((rel_t - 7.5) / 0.40)
            if p_act > 0.1:
                s_act = smooth_spring(p_act, c1=0.8)
                ax, ay, aw, ah = win_x + 40, win_y + 570, win_w - 80, int(90 * s_act)
                draw.rounded_rectangle([ax, ay, ax + aw, ay + ah], radius=18, fill=(245, 243, 255), outline=(196, 181, 253), width=2)
                if s_act > 0.7:
                    draw.text((ax + 30, ay + 28), shape_ar("📑 حفظ أي قسم كقالب مستقل بضغطة زر (Modular Sections)"), font=self.font_pill, fill=(109, 40, 217))

        if rel_t > 8.5:
            p_stk = clamp01((rel_t - 8.5) / 0.40)
            self.draw_tilted_sticker(im, "تسريع تجهيز عروض الأسعار 60% ⏱️", 540, 1540, angle=-4.0, scale=smooth_spring(p_stk, c1=0.9))

    # =========================================================================
    # SCENE 3: Dynamic Margins & Paid Amount Commissions (30.7s -> 43.6s)
    # =========================================================================
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        p_t1 = clamp01(rel_t / 0.45)
        self.draw_plain_title(draw, "التسعير والعمولات:", self.font_hero, 540, 300, offset_y=(1.0 - ease_out_cubic(p_t1)) * -30)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.45)
        self.draw_yellow_highlight(draw, "اربح بالملّي.. والعمولة كاش! 💰", self.font_hero, 540, 420, scale=smooth_spring(p_t2, c1=0.8))
        
        # Dual Interactive Cards (Margin Card + Commission Card)
        # Card 1: Interactive Margin Slider
        p_c1 = clamp01((rel_t - 0.40) / 0.50)
        if p_c1 > 0.05:
            s_c1 = smooth_spring(p_c1, c1=0.8)
            cx0, cy0, cw, ch = 90, 560, 900, int(360 * s_c1)
            draw.rounded_rectangle([cx0 + 4, cy0 + 8, cx0 + cw + 4, cy0 + ch + 8], radius=24, fill=(229, 231, 235))
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            if s_c1 > 0.7:
                draw.text((cx0 + 40, cy0 + 30), shape_ar("📊 تعديل هامش الربح التفاعلي (Interactive Margins)"), font=self.font_card_title, fill=(17, 24, 39))
                draw.text((cx0 + 40, cy0 + 95), shape_ar("التكلفة (Cost): 500 $"), font=self.font_sub, fill=(107, 114, 128))
                
                # Dynamic Slider Bar
                # slider moves from 15% to 40% as rel_t progresses from 1.5 to 4.5
                slider_p = clamp01((rel_t - 1.5) / 3.0)
                margin_val = int(15 + slider_p * 25)
                unit_price = int(500 / (1.0 - (margin_val / 100.0)))
                
                # Slider track
                sx, sy, sw, sh = cx0 + 40, cy0 + 160, cw - 80, 24
                draw.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=12, fill=(243, 244, 246))
                # Active track
                fill_w = int(sw * (margin_val / 50.0))
                draw.rounded_rectangle([sx, sy, sx + fill_w, sy + sh], radius=12, fill=(245, 158, 11))
                # Knob
                draw.ellipse([sx + fill_w - 18, sy - 8, sx + fill_w + 22, sy + 32], fill=(217, 119, 6), outline=(255, 255, 255), width=3)
                
                # Values readout
                draw.text((cx0 + 40, cy0 + 220), shape_ar(f"هامش الربح: {margin_val}%"), font=self.font_pill, fill=(217, 119, 6))
                draw.text((cx0 + 480, cy0 + 220), shape_ar(f"سعر البيع الآلي: {unit_price} $ ⚡"), font=self.font_pill, fill=(16, 185, 129))
                draw.text((cx0 + 40, cy0 + 285), shape_ar("✔ يتحدث سعر البيع لحظياً بمجرد إدخال نسبة أو قيمة الهامش"), font=self.font_small, fill=(107, 114, 128))

        # Card 2: Cash Paid Commissions (4.5s -> end)
        p_c2 = clamp01((rel_t - 4.5) / 0.50)
        if p_c2 > 0.05:
            s_c2 = smooth_spring(p_c2, c1=0.8)
            cx0, cy0, cw, ch = 90, 960, 900, int(420 * s_c2)
            draw.rounded_rectangle([cx0 + 4, cy0 + 8, cx0 + cw + 4, cy0 + ch + 8], radius=24, fill=(229, 231, 235))
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            if s_c2 > 0.7:
                draw.text((cx0 + 40, cy0 + 30), shape_ar("💵 احتساب العمولات على المحصل الفعلي"), font=self.font_card_title, fill=(17, 24, 39))
                draw.text((cx0 + 40, cy0 + 90), shape_ar("Commissions Based on Real Paid Amount"), font=self.font_sub, fill=(107, 114, 128))
                
                # Comparison boxes
                # Box 1: Invoiced (Not Paid) -> 0 Commission
                bw = (cw - 110) // 2
                bx1 = cx0 + 40
                draw.rounded_rectangle([bx1, cy0 + 150, bx1 + bw, cy0 + 310], radius=18, fill=(243, 244, 246))
                draw.text((bx1 + 24, cy0 + 175), shape_ar("فاتورة مؤكدة (آجلة)"), font=self.font_sub, fill=(107, 114, 128))
                draw.text((bx1 + 24, cy0 + 215), "50,000 $", font=self.font_card_title, fill=(17, 24, 39))
                draw.text((bx1 + 24, cy0 + 265), shape_ar("العمولة: 0 $ (معلقة) ⏳"), font=self.font_pill, fill=(239, 68, 68))
                
                # Box 2: Cash Paid -> Commission Disbursed!
                bx2 = bx1 + bw + 30
                draw.rounded_rectangle([bx2, cy0 + 150, bx2 + bw, cy0 + 310], radius=18, fill=(236, 253, 245), outline=(16, 185, 129), width=2)
                draw.text((bx2 + 24, cy0 + 175), shape_ar("تحصيل نقدي فعلي"), font=self.font_sub, fill=(5, 150, 105))
                draw.text((bx2 + 24, cy0 + 215), "25,000 $", font=self.font_card_title, fill=(16, 185, 129))
                draw.text((bx2 + 24, cy0 + 265), shape_ar("العمولة: 1,250 $ (جاهزة) 💰"), font=self.font_pill, fill=(5, 150, 105))

                draw.text((cx0 + 40, cy0 + 350), shape_ar("✔ ربط مكافآت فريق المبيعات بالسيولة الداخلة فعلياً"), font=self.font_sub, fill=(17, 24, 39))

        if rel_t > 9.5:
            p_stk = clamp01((rel_t - 9.5) / 0.40)
            self.draw_tilted_sticker(im, "حماية السيولة النقدية أولاً 🛡️", 540, 1540, angle=-4.0, scale=smooth_spring(p_stk, c1=0.9))

    # =========================================================================
    # SCENE 4: Impact on Companies & Developers (43.6s -> 53.8s)
    # =========================================================================
    def render_scene_4(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        p_t1 = clamp01(rel_t / 0.45)
        self.draw_plain_title(draw, "الفارق الجوهري:", self.font_hero, 540, 300, offset_y=(1.0 - ease_out_cubic(p_t1)) * -30)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.45)
        self.draw_yellow_highlight(draw, "للشركات والمطورين ⚡", self.font_hero, 540, 420, scale=smooth_spring(p_t2, c1=0.8))
        
        # Two High-End Cards (Top: Companies, Bottom: Developers)
        # Card 1: Companies (Enterprise Governance & Cash Flow)
        p_c1 = clamp01((rel_t - 0.40) / 0.50)
        if p_c1 > 0.05:
            s_c1 = smooth_spring(p_c1, c1=0.8)
            cx0, cy0, cw, ch = 90, 560, 900, int(380 * s_c1)
            draw.rounded_rectangle([cx0 + 4, cy0 + 8, cx0 + cw + 4, cy0 + ch + 8], radius=24, fill=(229, 231, 235))
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            if s_c1 > 0.7:
                # Badge
                draw.rounded_rectangle([cx0 + 40, cy0 + 30, cx0 + 260, cy0 + 78], radius=14, fill=(240, 253, 244))
                draw.text((cx0 + 56, cy0 + 38), shape_ar("📈 لأصحاب الشركات"), font=self.font_pill, fill=(22, 101, 52))
                
                items = [
                    "تسريع إغلاق الصفقات عبر بنود البيع الحرة وقوالب الأقسام",
                    "حماية التدفقات النقدية والسيولة بربط العمولات بالتحصيل",
                    "حوكمة مالية صارمة بقفل الفوترة دون إيقاف حركة المستودعات"
                ]
                for idx, it in enumerate(items):
                    iy = cy0 + 115 + idx * 75
                    draw.ellipse([cx0 + 44, iy + 8, cx0 + 64, iy + 28], fill=(34, 197, 94))
                    draw.text((cx0 + 80, iy + 4), shape_ar(it), font=self.font_sub, fill=(17, 24, 39))

        # Card 2: Developers (Line Numbers & Clean Architecture)
        p_c2 = clamp01((rel_t - 3.8) / 0.50)
        if p_c2 > 0.05:
            s_c2 = smooth_spring(p_c2, c1=0.8)
            cx0, cy0, cw, ch = 90, 980, 900, int(380 * s_c2)
            draw.rounded_rectangle([cx0 + 4, cy0 + 8, cx0 + cw + 4, cy0 + ch + 8], radius=24, fill=(229, 231, 235))
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=24, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            if s_c2 > 0.7:
                # Badge
                draw.rounded_rectangle([cx0 + 40, cy0 + 30, cx0 + 240, cy0 + 78], radius=14, fill=(245, 243, 255))
                draw.text((cx0 + 56, cy0 + 38), shape_ar("💻 للمطورين التقنيين"), font=self.font_pill, fill=(109, 40, 217))
                
                dev_items = [
                    "ترقيم أسطر أصيل ومدمج بأوامر البيع (Line Numbers)",
                    "تقليل الكود المخصص (Custom Modules) بنسبة تزيد عن 40%",
                    "معمارية حديثة جاهزة للترقية والتوافق الكامل مع Odoo 20"
                ]
                for idx, it in enumerate(dev_items):
                    iy = cy0 + 115 + idx * 75
                    draw.ellipse([cx0 + 44, iy + 8, cx0 + 64, iy + 28], fill=(124, 58, 237))
                    draw.text((cx0 + 80, iy + 4), shape_ar(it), font=self.font_sub, fill=(17, 24, 39))

        if rel_t > 7.0:
            p_stk = clamp01((rel_t - 7.0) / 0.40)
            self.draw_tilted_sticker(im, "استقرار أعلى.. وكود مخصص أقل 🚀", 540, 1540, angle=-4.0, scale=smooth_spring(p_stk, c1=0.9))

    # =========================================================================
    # SCENE 5: VIP Callout & Action (53.8s -> 65.1s)
    # =========================================================================
    def render_scene_5(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        p_t1 = clamp01(rel_t / 0.45)
        self.draw_plain_title(draw, "جاهز تطور نظامك إلى", self.font_hero, 540, 300, offset_y=(1.0 - ease_out_cubic(p_t1)) * -30)
        
        p_t2 = clamp01((rel_t - 0.20) / 0.45)
        self.draw_yellow_highlight(draw, "Odoo 20 ؟ 🤝", self.font_hero, 540, 420, scale=smooth_spring(p_t2, c1=0.8))
        
        # VIP Profile / Contact Card
        p_card = clamp01((rel_t - 0.40) / 0.50)
        if p_card > 0.05:
            s_c = smooth_spring(p_card, c1=0.8)
            cx0, cy0, cw, ch = 90, 570, 900, int(760 * s_c)
            draw.rounded_rectangle([cx0 + 6, cy0 + 12, cx0 + cw + 6, cy0 + ch + 12], radius=28, fill=(229, 231, 235))
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=28, fill=(255, 255, 255), outline=(229, 231, 235), width=2)
            if s_c > 0.7:
                # Top Header Banner
                draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + 130], radius=28, fill=(113, 75, 103)) # Odoo Purple
                draw.rectangle([cx0, cy0 + 50, cx0 + cw, cy0 + 130], fill=(113, 75, 103))
                draw.text((cx0 + 40, cy0 + 45), shape_ar("ENG. YOUNIS | أودو إنتربرايز"), font=self.font_card_title, fill=(255, 255, 255))
                
                # Subtitle
                draw.text((cx0 + 40, cy0 + 170), shape_ar("استشارات معمارية وتطوير أنظمة Odoo للمؤسسات"), font=self.font_sub, fill=(107, 114, 128))
                
                # Value Pills Row
                pills = ["ترقية إلى Odoo 20", "حوكمة المبيعات والمالية", "تطوير مخصص احترافي"]
                for p_idx, p_text in enumerate(pills):
                    py = cy0 + 240 + p_idx * 75
                    draw.rounded_rectangle([cx0 + 40, py, cx0 + cw - 40, py + 56], radius=16, fill=(249, 250, 251), outline=(229, 231, 235), width=2)
                    draw.text((cx0 + 70, py + 12), shape_ar(f"⭐ {p_text}"), font=self.font_pill, fill=(17, 24, 39))

                # CTA Action Button 1 (DM / Contact)
                p_b1 = clamp01((rel_t - 3.5) / 0.40)
                if p_b1 > 0.05:
                    sb1 = smooth_spring(p_b1, c1=0.8)
                    bw, bh = int((cw - 80) * sb1), int(80 * sb1)
                    bx, by = cx0 + 40, cy0 + 500
                    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=(113, 75, 103))
                    if sb1 > 0.7:
                        draw.text((bx + 160, by + 22), shape_ar("📩 تواصل معنا للاستشارات والتطوير"), font=self.font_card_title, fill=(255, 255, 255))

                # CTA Action Button 2 (Comments)
                p_b2 = clamp01((rel_t - 5.5) / 0.40)
                if p_b2 > 0.05:
                    sb2 = smooth_spring(p_b2, c1=0.8)
                    bw, bh = int((cw - 80) * sb2), int(76 * sb2)
                    bx, by = cx0 + 40, cy0 + 610
                    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=(254, 240, 138), outline=(234, 179, 8), width=2)
                    if sb2 > 0.7:
                        draw.text((bx + 180, by + 18), shape_ar("💬 شاركنا رأيك بالميزات في التعليقات"), font=self.font_card_title, fill=(17, 24, 39))

        if rel_t > 7.5:
            p_stk = clamp01((rel_t - 7.5) / 0.40)
            self.draw_tilted_sticker(im, "Odoo 20 Roadmap • 2026 ⭐", 540, 1540, angle=-4.0, scale=smooth_spring(p_stk, c1=0.9))

    # =========================================================================
    # MASTER RENDER DISPATCHER
    # =========================================================================
    def render_frame(self, t: float, total_duration: float, scenes: List[Dict[str, Any]]) -> Image.Image:
        im = self.bg_image.copy()
        draw = ImageDraw.Draw(im)
        
        # 1. Persistent Top Category Pill
        self.draw_top_pill(draw, "ODOO 20 • SALES REVOLUTION")
        
        # 2. Determine Current Scene
        scene_idx = 0
        current_scene = scenes[0]
        for sc in scenes:
            if sc["start"] <= t <= sc["end"]:
                scene_idx = sc["idx"]
                current_scene = sc
                break
            elif t > sc["end"]:
                scene_idx = sc["idx"]
                current_scene = sc
                
        rel_t = max(0.0, t - current_scene["start"])
        dur = current_scene["end"] - current_scene["start"]
        
        if scene_idx == 0:
            self.render_scene_0(im, draw, rel_t, dur)
        elif scene_idx == 1:
            self.render_scene_1(im, draw, rel_t, dur)
        elif scene_idx == 2:
            self.render_scene_2(im, draw, rel_t, dur)
        elif scene_idx == 3:
            self.render_scene_3(im, draw, rel_t, dur)
        elif scene_idx == 4:
            self.render_scene_4(im, draw, rel_t, dur)
        else:
            self.render_scene_5(im, draw, rel_t, dur)
            
        return im


def load_wav_mono_f32(path: Path, target_sr: int = 44100) -> np.ndarray:
    conv_temp = PROJECT_DIR / f"temp_{path.stem}.wav"
    subprocess.run([
        FFMPEG_PATH, "-y", "-i", str(path),
        "-ar", str(target_sr), "-ac", "1",
        str(conv_temp)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(str(conv_temp), "rb") as wf:
        data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if conv_temp.exists():
        conv_temp.unlink(missing_ok=True)
    return data

async def build_odoo20_sales_reel():
    print("🚀 Initializing Odoo 20 Sales Reel Production...")
    final_output = OUTPUT_DIR / "odoo20_sales_features_reel.mp4"
    
    # 1. Define Scene Sequence & Load Timings
    scenes_def = [
        {"idx": 0, "name": "Hook"},
        {"idx": 1, "name": "Lock Invoicing"},
        {"idx": 2, "name": "Modular Quotations"},
        {"idx": 3, "name": "Margins & Commissions"},
        {"idx": 4, "name": "Impact & Architecture"},
        {"idx": 5, "name": "Outro CTA"}
    ]
    
    current_time = 0.0
    for sc in scenes_def:
        idx = sc["idx"]
        clip_wav = PROJECT_DIR / f"scene_{idx}.wav"
        if not clip_wav.exists():
            raise FileNotFoundError(f"Missing scene audio: {clip_wav}")
        dur = get_audio_duration(str(clip_wav))
        sc["start"] = current_time
        sc["end"] = current_time + dur + 0.25 # breathing buffer
        sc["dur"] = dur
        current_time = sc["end"]
        print(f"   ✔ Scene {idx} [{sc['name']}]: {sc['start']:.2f}s -> {sc['end']:.2f}s (Dur: {dur:.2f}s)")
        
    total_duration = current_time
    print(f"[*] Total Reel Duration: {total_duration:.2f} seconds.")
    
    # 2. Master Voice Track
    master_voice_wav = PROJECT_DIR / "master_voice.wav"
    if not master_voice_wav.exists():
        concat_txt = PROJECT_DIR / "concat_list.txt"
        with open(concat_txt, "w", encoding="utf-8") as f:
            for sc in scenes_def:
                clean_p = str(PROJECT_DIR / f"scene_{sc['idx']}.wav").replace("\\", "/")
                f.write(f"file '{clean_p}'\n")
        subprocess.run([
            FFMPEG_PATH, "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_txt),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            str(master_voice_wav)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✔ Master Voice Track confirmed.")
    
    # 3. Render Video Frames
    print("🎬 Rendering dynamic visual frames with OpenMontage spring physics...")
    engine = Odoo20SalesReelEngine()
    total_frames = int(total_duration * engine.fps)
    raw_video = PROJECT_DIR / "raw_video.mp4"
    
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
        if f_idx % (engine.fps * 5) == 0:
            print(f"   Rendered {f_idx}/{total_frames} frames ({int(f_idx/total_frames*100)}%)...")
            
    proc.stdin.close()
    proc.wait()
    print("✔ Visual frames compiled into smooth video stream.")
    
    # 4. Multi-Track Audio Mixing (Voice + SFX + BGM)
    print("🔊 Engineering synchronized sound design (Pop, Whoosh, Click, Ding)...")
    sr = 44100
    voice_track = load_wav_mono_f32(master_voice_wav, sr)
    total_len = len(voice_track)
    mixed_audio = voice_track.copy()
    
    # Ducked Lo-Fi BGM
    bgm_file = SFX_DIR / "lofi_ambient.wav"
    if bgm_file.exists():
        bgm_data = load_wav_mono_f32(bgm_file, sr)
        repeats = int(np.ceil(total_len / len(bgm_data)))
        bgm_loop = np.tile(bgm_data, repeats)[:total_len]
        fade_len = int(0.5 * sr)
        bgm_loop[:fade_len] *= np.linspace(0, 1, fade_len)
        bgm_loop[-fade_len:] *= np.linspace(1, 0, fade_len)
        mixed_audio += bgm_loop * 0.08
        print("   ✔ Ambient Lo-Fi BGM ducked and mixed.")
        
    # SFX Files
    whoosh = SFX_DIR / "whoosh.wav"
    paper_slide = SFX_DIR / "paper_slide.wav"
    stamp_thud = SFX_DIR / "stamp_thud.wav"
    warm_chime = SFX_DIR / "warm_chime.wav"
    ding = SFX_DIR / "ding.wav"
    pop_1 = SFX_DIR / "pop_harmonic_1.wav"
    pop_2 = SFX_DIR / "pop_harmonic_2.wav"
    pop_3 = SFX_DIR / "pop_harmonic_3.wav"
    pop_4 = SFX_DIR / "pop_harmonic_4.wav"
    card_slide_1 = SFX_DIR / "card_slide_1.wav"
    card_slide_2 = SFX_DIR / "card_slide_2.wav"
    click = SFX_DIR / "click.wav"
    
    s0 = scenes_def[0]["start"]
    s1 = scenes_def[1]["start"]
    s2 = scenes_def[2]["start"]
    s3 = scenes_def[3]["start"]
    s4 = scenes_def[4]["start"]
    s5 = scenes_def[5]["start"]
    
    sfx_events = [
        # Scene 0 (Hook)
        (stamp_thud, s0 + 0.40, 0.22),
        (pop_1, s0 + 1.40, 0.16),
        (pop_2, s0 + 2.60, 0.16),
        (pop_3, s0 + 3.80, 0.16),
        (pop_4, s0 + 4.80, 0.16),
        (stamp_thud, s0 + 5.50, 0.20),
        
        # Scene 1 (Lock Invoicing)
        (whoosh, s1 - 0.15, 0.22),
        (paper_slide, s1 + 0.40, 0.18),
        (click, s1 + 1.60, 0.18),
        (card_slide_1, s1 + 4.20, 0.16),
        (warm_chime, s1 + 5.80, 0.22),
        (stamp_thud, s1 + 6.80, 0.20),
        
        # Scene 2 (Modular Quotations)
        (whoosh, s2 - 0.15, 0.22),
        (paper_slide, s2 + 0.40, 0.18),
        (pop_1, s2 + 1.20, 0.16),
        (card_slide_1, s2 + 2.80, 0.16),
        (click, s2 + 5.50, 0.18),
        (paper_slide, s2 + 7.50, 0.18),
        (stamp_thud, s2 + 8.50, 0.20),
        
        # Scene 3 (Margins & Commissions)
        (whoosh, s3 - 0.15, 0.22),
        (paper_slide, s3 + 0.40, 0.18),
        (card_slide_1, s3 + 1.80, 0.16),
        (card_slide_2, s3 + 2.80, 0.16),
        (paper_slide, s3 + 4.50, 0.18),
        (ding, s3 + 5.50, 0.22),
        (warm_chime, s3 + 7.00, 0.22),
        (stamp_thud, s3 + 9.50, 0.20),
        
        # Scene 4 (Impact & Architecture)
        (whoosh, s4 - 0.15, 0.22),
        (card_slide_1, s4 + 0.40, 0.18),
        (card_slide_2, s4 + 3.80, 0.18),
        (stamp_thud, s4 + 7.00, 0.20),
        
        # Scene 5 (Outro CTA)
        (whoosh, s5 - 0.15, 0.22),
        (paper_slide, s5 + 0.40, 0.18),
        (pop_1, s5 + 3.50, 0.18),
        (pop_2, s5 + 5.50, 0.18),
        (warm_chime, s5 + 7.50, 0.24),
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
        
    final_soundtrack = PROJECT_DIR / "final_soundtrack.wav"
    int_pcm = (mixed_audio * 32767.0).astype(np.int16)
    with wave.open(str(final_soundtrack), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(int_pcm.tobytes())
        
    # 5. Final Mux
    print(f"🎬 Muxing final video with master soundtrack -> {final_output.name}...")
    final_mux_cmd = [
        FFMPEG_PATH, "-y",
        "-i", str(raw_video),
        "-i", str(final_soundtrack),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(final_output)
    ]
    subprocess.run(final_mux_cmd, capture_output=True)
    print(f"\n🎉 SUCCESS! Final Animated Odoo 20 Sales Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    asyncio.run(build_odoo20_sales_reel())
