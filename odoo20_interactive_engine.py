# -*- coding: utf-8 -*-
"""
High-End Interactive Motion Graphics Engine: Odoo 20 Sales Features
Tailored for Eng. Younis | True After Effects / Ebtekar Explainer Style
Features:
- ZERO BADGE SPAM: Clean, bold, elegant typography with breathing room
- Dynamic Camera Pan & Zoom across 4K Odoo 20 Screenshots
- Interactive Vector Mouse Pointer (Cursor) with natural easing, click ripples, and sound sync
- Live simulated typing and button state changes
- Studio sound design (voice, click, typing, cash register, chime, whoosh)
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
OUTPUT_DIR = BASE_DIR / "output"
PROJECT_DIR = BASE_DIR / "projects" / "odoo20_sales_reel"
SCREENSHOTS_DIR = PROJECT_DIR / "screenshots"

FFMPEG_PATH = "ffmpeg"

def shape_ar(text: str) -> str:
    if not text or not HAS_ARABIC:
        return text
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))

def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - math.pow(1.0 - x, 3)

def ease_in_out_cubic(x: float) -> float:
    x = clamp01(x)
    if x < 0.5:
        return 4.0 * x * x * x
    else:
        return 1.0 - math.pow(-2.0 * x + 2.0, 3) / 2.0

def smooth_spring(x: float, c1: float = 0.8) -> float:
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def float_offset(t: float, amp: float = 3.0, freq: float = 1.2, phase: float = 0.0) -> float:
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

class InteractiveOdooReelEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Typography
        ibm_path = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        self.font_hero = ImageFont.truetype(ibm_path, 64)
        self.font_title = ImageFont.truetype(ibm_path, 48)
        self.font_card = ImageFont.truetype(ibm_path, 38)
        self.font_sub = ImageFont.truetype(ibm_path, 28)
        self.font_body = ImageFont.truetype(ibm_path, 24)
        self.font_small = ImageFont.truetype(ibm_path, 20)
        
        # Background: Luxury Studio Gradient (Dark Plum to Midnight Violet)
        self.bg_image = self._create_luxury_studio_bg()
        
        # Load 4K Odoo Screenshots
        self.im_dash = Image.open(SCREENSHOTS_DIR / "01_dashboard.png").convert("RGBA")
        self.im_list = Image.open(SCREENSHOTS_DIR / "02_sales_orders_list.png").convert("RGBA")
        self.im_so = Image.open(SCREENSHOTS_DIR / "03_sales_order_form.png").convert("RGBA")
        self.im_new_so = Image.open(SCREENSHOTS_DIR / "05_new_quotation.png").convert("RGBA")

    def _create_luxury_studio_bg(self) -> Image.Image:
        w, h = self.width, self.height
        im = Image.new("RGBA", (w, h), (18, 12, 22, 255))
        draw = ImageDraw.Draw(im)
        
        top_c = np.array([32, 18, 34], dtype=float)
        bot_c = np.array([14, 8, 16], dtype=float)
        for y in range(h):
            r = y / h
            c = (top_c * (1.0 - r) + bot_c * r).astype(int)
            draw.line([(0, y), (w, y)], fill=tuple(c) + (255,))
            
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        # Subtle ambient radial accents
        gdraw.ellipse([160, 80, 920, 840], fill=(113, 75, 103, 30))
        gdraw.ellipse([100, 1100, 980, 1850], fill=(0, 160, 157, 20))
        glow = glow.filter(ImageFilter.GaussianBlur(130))
        
        return Image.alpha_composite(im, glow)

    # --- Vector Cursor & Effects ---
    def draw_cursor(self, draw: ImageDraw.Draw, x: int, y: int, scale: float = 1.0, is_clicked: bool = False):
        s = scale * (0.85 if is_clicked else 1.0)
        pts = [
            (x, y),
            (x, int(y + 36 * s)),
            (x + int(10 * s), int(y + 26 * s)),
            (x + int(18 * s), int(y + 44 * s)),
            (x + int(26 * s), int(y + 40 * s)),
            (x + int(18 * s), int(y + 22 * s)),
            (x + int(30 * s), int(y + 22 * s)),
        ]
        shadow_pts = [(px + 4, py + 5) for px, py in pts]
        draw.polygon(shadow_pts, fill=(0, 0, 0, 110))
        draw.polygon(pts, fill=(24, 24, 28), outline=(255, 255, 255), width=max(2, int(3 * s)))

    def draw_ripple(self, draw: ImageDraw.Draw, x: int, y: int, radius: float, alpha: float):
        if radius <= 0 or alpha <= 0.01:
            return
        r = int(radius)
        c = (250, 204, 21, int(255 * alpha))
        draw.ellipse([x - r, y - r, x + r, y + r], outline=(250, 204, 21), width=4)

    def draw_header(self, draw: ImageDraw.Draw, tag: str, line1: str, line2_gold: str, rel_t: float):
        # 1. Subtle top tag (No bulky badge, just clean text with dot)
        cx = 540
        st_tag = shape_ar(f"• {tag} •")
        tb_tag = draw.textbbox((0, 0), st_tag, font=self.font_small)
        draw.text((cx - (tb_tag[0] + tb_tag[2])//2, 130), st_tag, font=self.font_small, fill=(180, 160, 185))
        
        # 2. Main Title Line 1 (White Bold)
        p1 = clamp01(rel_t / 0.40)
        dy1 = (1.0 - ease_out_cubic(p1)) * -25
        st1 = shape_ar(line1)
        tb1 = draw.textbbox((0, 0), st1, font=self.font_hero)
        draw.text((cx - (tb1[0] + tb1[2])//2, 190 + dy1), st1, font=self.font_hero, fill=(255, 255, 255))
        
        # 3. Highlighted Line 2 (Glowing Gold/Yellow, clean typography with soft drop shadow)
        p2 = clamp01((rel_t - 0.18) / 0.40)
        if p2 > 0.05:
            dy2 = (1.0 - ease_out_cubic(p2)) * -20
            st2 = shape_ar(line2_gold)
            tb2 = draw.textbbox((0, 0), st2, font=self.font_hero)
            tx = cx - (tb2[0] + tb2[2])//2
            ty = 285 + dy2
            # Drop shadow
            draw.text((tx + 3, ty + 3), st2, font=self.font_hero, fill=(0, 0, 0))
            draw.text((tx, ty), st2, font=self.font_hero, fill=(250, 204, 21))

    def render_dynamic_device(self, im: Image.Image, screenshot_4k: Image.Image, 
                               crop_box_4k: Tuple[int, int, int, int], 
                               dest_rect: Tuple[int, int, int, int], 
                               title: str = "Odoo 20 • Sales Enterprise"):
        """Crops a region from 4K screenshot and frames it inside a sleek floating tablet/mac window."""
        dx, dy, dw, dh = dest_rect
        bar_h = 48
        screen_h = dh - bar_h
        
        # Crop from 4K
        cropped = screenshot_4k.crop(crop_box_4k)
        resized = cropped.resize((dw, screen_h), Image.LANCZOS)
        
        # Device frame
        dev = Image.new("RGBA", (dw + 30, dh + 30), (0, 0, 0, 0))
        ddraw = ImageDraw.Draw(dev)
        
        # Drop shadow
        ddraw.rounded_rectangle([15, 18, dw + 15, dh + 18], radius=24, fill=(0, 0, 0, 160))
        # Frame
        ddraw.rounded_rectangle([10, 10, dw + 10, dh + 10], radius=24, fill=(35, 22, 38), outline=(90, 60, 95), width=3)
        # Title bar
        ddraw.rounded_rectangle([10, 10, dw + 10, 10 + bar_h], radius=24, fill=(45, 28, 48))
        ddraw.rectangle([10, 10 + bar_h - 12, dw + 10, 10 + bar_h], fill=(45, 28, 48))
        # Mac dots
        ddraw.ellipse([24, 24, 36, 36], fill=(239, 68, 68))
        ddraw.ellipse([42, 24, 54, 36], fill=(245, 158, 11))
        ddraw.ellipse([60, 24, 72, 36], fill=(34, 197, 94))
        ddraw.text((86, 20), title, font=self.font_small, fill=(180, 160, 185))
        
        # Paste screen
        dev.paste(resized, (10, 10 + bar_h))
        im.alpha_composite(dev, (dx - 10, dy - 10))

    # =========================================================================
    # SCENE 0: Hook - The Odoo 20 Sales Revolution (0.0s -> 8.96s)
    # =========================================================================
    def render_scene_0(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "ODOO 20 SALES", "ثورة المبيعات في", "Odoo 20 وصلت! 🚀", rel_t)
        
        # Device Frame showing Odoo 20 Dashboard with Cursor Moving to Sales Icon
        mon_rect = (60, 420, 960, 780)
        
        # In Scene 0: Before 3.5s show Dashboard, after 3.5s show Sales Orders list!
        if rel_t < 3.5:
            # Full 4K dashboard crop around top apps (x: 400 to 3400, y: 100 to 1800)
            self.render_dynamic_device(im, self.im_dash, (400, 100, 3440, 1800), mon_rect, title="Odoo 20 • Home Apps")
            
            # Cursor glides towards Sales icon and clicks at t = 2.8s
            # Sales icon in 4K is around x=1000, y=500. On the 960x732 screen: mon_x + 180, mon_y + 160
            p_mouse = clamp01(rel_t / 2.6)
            cur_x = int(mon_rect[0] + 800 - (800 - 220) * ease_in_out_cubic(p_mouse))
            cur_y = int(mon_rect[1] + 600 - (600 - 180) * ease_in_out_cubic(p_mouse))
            
            is_click = 2.7 <= rel_t <= 3.2
            if is_click:
                rip_r = (rel_t - 2.7) * 90
                self.draw_ripple(draw, cur_x, cur_y, rip_r, 1.0 - (rel_t - 2.7) / 0.5)
            self.draw_cursor(draw, cur_x, cur_y, scale=1.2, is_clicked=is_click)
        else:
            # Sales List View opens smoothly!
            self.render_dynamic_device(im, self.im_list, (300, 100, 3500, 1750), mon_rect, title="Odoo 20 • Sales Orders")
            # Cursor hovers over first order
            cur_x = mon_rect[0] + 320
            cur_y = mon_rect[1] + 280
            self.draw_cursor(draw, cur_x, cur_y, scale=1.1, is_clicked=False)
            
        # 3 Clean Minimalist Key Value Bullets (Bottom Half)
        bullets = [
            ("قفل الفوترة بدون تجميد أوامر البيع", 4.2),
            ("عروض أسعار فورية بالوصف بدون كود منتج", 5.4),
            ("هوامش تفاعلية واحتساب العمولات كاش", 6.6),
        ]
        by0 = 1260
        for idx, (b_text, t_start) in enumerate(bullets):
            if rel_t >= t_start:
                p_b = clamp01((rel_t - t_start) / 0.35)
                dy = (1.0 - ease_out_cubic(p_b)) * -15
                st = shape_ar(b_text)
                tb = draw.textbbox((0, 0), st, font=self.font_sub)
                
                # Glowing Checkmark Icon
                cy_line = int(by0 + idx * 85 + dy)
                draw.ellipse([80, cy_line + 6, 106, cy_line + 32], fill=(250, 204, 21))
                draw.text((125, cy_line), st, font=self.font_sub, fill=(255, 255, 255))

        # Bottom Subtitle
        if rel_t > 7.4:
            st_foot = shape_ar("✨ ميزات كنا نبرمجها مخصصة.. أصبحت مدمجة بقلب النظام!")
            tb_foot = draw.textbbox((0, 0), st_foot, font=self.font_sub)
            draw.text((540 - (tb_foot[0] + tb_foot[2])//2, 1560), st_foot, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 1: Mark as Fully Invoiced / Lock Invoicing (8.96s -> 19.05s)
    # =========================================================================
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "FINANCIAL GOVERNANCE", "الفوترة انقفلت؟", "البيع مستمر! 🔒", rel_t)
        
        mon_rect = (60, 420, 960, 820)
        
        # Camera zoom & pan across 4K Sales Order
        # First 4.5 seconds: Camera focuses on Top Action Bar (Buttons: Create Invoice, Actions)
        # After 4.5 seconds: Camera pans down to the Order Lines table
        if rel_t < 4.5:
            # 4K crop focusing on Action Bar
            crop_area = (450, 140, 2600, 1300)
            self.render_dynamic_device(im, self.im_so, crop_area, mon_rect, title="Odoo 20 • S00042 (Invoicing Actions)")
            
            # Cursor moves to Action button and clicks at t = 2.4s
            p_m = clamp01(rel_t / 2.2)
            cur_x = int(mon_rect[0] + 600 - (600 - 240) * ease_in_out_cubic(p_m))
            cur_y = int(mon_rect[1] + 450 - (450 - 130) * ease_in_out_cubic(p_m))
            
            is_click = 2.3 <= rel_t <= 2.8
            if is_click:
                self.draw_ripple(draw, cur_x, cur_y, (rel_t - 2.3) * 90, 1.0 - (rel_t - 2.3)/0.5)
            self.draw_cursor(draw, cur_x, cur_y, scale=1.2, is_clicked=is_click)
            
            # Padlock status pops at t = 2.8s
            if rel_t > 2.8:
                p_l = clamp01((rel_t - 2.8) / 0.40)
                sl = smooth_spring(p_l, c1=0.8)
                lw, lh = int(580 * sl), int(76 * sl)
                lx, ly = 540 - lw // 2, mon_rect[1] + 200
                draw.rounded_rectangle([lx + 4, ly + 6, lx + lw + 4, ly + lh + 6], radius=20, fill=(0, 0, 0, 160))
                draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=20, fill=(220, 38, 38), outline=(254, 202, 202), width=3)
                if sl > 0.7:
                    st_l = shape_ar("🔒 قفل الفوترة (Mark Fully Invoiced)")
                    tb_l = draw.textbbox((0, 0), st_l, font=self.font_card)
                    draw.text((540 - (tb_l[0] + tb_l[2])//2, ly + 18), st_l, font=self.font_card, fill=(255, 255, 255))
        else:
            # Pan down to the Order Lines table (showing quantities and descriptions)
            crop_area = (450, 700, 3100, 1650)
            self.render_dynamic_device(im, self.im_so, crop_area, mon_rect, title="Odoo 20 • Order Lines (Editable)")
            
            # Cursor hovering over line quantity
            cur_x = mon_rect[0] + 520
            cur_y = mon_rect[1] + 190
            self.draw_cursor(draw, cur_x, cur_y, scale=1.1, is_clicked=False)
            
            # Green highlight outline showing line is 100% editable
            draw.rounded_rectangle([mon_rect[0] + 30, mon_rect[1] + 130, mon_rect[0] + mon_rect[2] - 30, mon_rect[1] + 260], radius=16, outline=(34, 197, 94), width=4)
            
        # Explanatory Notes (Clean text, No Badges!)
        st_e1 = shape_ar("✔ وقّف إنشاء الفواتير واحمِ حساباتك من الفوترة المكررة")
        tb_e1 = draw.textbbox((0, 0), st_e1, font=self.font_sub)
        draw.text((540 - (tb_e1[0] + tb_e1[2])//2, 1310), st_e1, font=self.font_sub, fill=(255, 255, 255))
        
        st_e2 = shape_ar("✔ عدّل بنودك وكمياتك بحرية تامة دون الحاجة لفك تجميد أمر البيع")
        tb_e2 = draw.textbbox((0, 0), st_e2, font=self.font_sub)
        draw.text((540 - (tb_e2[0] + tb_e2[2])//2, 1380), st_e2, font=self.font_sub, fill=(250, 204, 21))
        
        if rel_t > 7.0:
            st_e3 = shape_ar("🛡️ حوكمة مالية صارمة دون تعطيل إدارة المستودعات والعمليات")
            tb_e3 = draw.textbbox((0, 0), st_e3, font=self.font_body)
            draw.text((540 - (tb_e3[0] + tb_e3[2])//2, 1490), st_e3, font=self.font_body, fill=(209, 213, 219))

    # =========================================================================
    # SCENE 2: Description-Only Sales Lines & Templates (19.05s -> 30.70s)
    # =========================================================================
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "FAST QUOTATIONS", "عروض أسعار فورية:", "بدون كود منتج! ⚡", rel_t)
        
        mon_rect = (60, 420, 960, 780)
        # 4K crop focusing on quotation order line input
        crop_area = (450, 650, 3100, 1600)
        self.render_dynamic_device(im, self.im_new_so, crop_area, mon_rect, title="Odoo 20 • New Quotation Line")
        
        # Cursor & Typewriter Simulation
        # Cursor clicks "Add a product" / Description at t = 1.5s
        p_c = clamp01(rel_t / 1.5)
        cur_x = int(mon_rect[0] + 700 - (700 - 320) * ease_in_out_cubic(p_c))
        cur_y = int(mon_rect[1] + 400 - (400 - 180) * ease_in_out_cubic(p_c))
        
        is_click = 1.4 <= rel_t <= 1.8
        if is_click:
            self.draw_ripple(draw, cur_x, cur_y, (rel_t - 1.4) * 80, 1.0 - (rel_t - 1.4)/0.4)
        self.draw_cursor(draw, cur_x, cur_y, scale=1.15, is_clicked=is_click)
        
        # Simulated typing text into description field
        full_text = "استشارات معمارية وتطوير سحابي فوري"
        if rel_t > 1.8:
            type_p = clamp01((rel_t - 1.8) / 3.0)
            chars_count = int(len(full_text) * type_p)
            typed_so_far = full_text[:chars_count]
            
            # Overlay typed text box directly on line
            tx_box = (mon_rect[0] + 50, mon_rect[1] + 160, mon_rect[0] + 620, mon_rect[1] + 215)
            draw.rectangle(tx_box, fill=(255, 255, 255), outline=(250, 204, 21), width=2)
            st_typed = shape_ar(typed_so_far)
            draw.text((tx_box[0] + 15, tx_box[1] + 12), st_typed, font=self.font_body, fill=(18, 12, 22))
            # Blinking cursor bar
            if int(rel_t * 3) % 2 == 0:
                tb_t = draw.textbbox((0, 0), st_typed, font=self.font_body)
                draw.line([(tx_box[0] + 20 + (tb_t[2] - tb_t[0]), tx_box[1] + 10), (tx_box[0] + 20 + (tb_t[2] - tb_t[0]), tx_box[1] + 42)], fill=(250, 204, 21), width=3)

        # 3 Value Highlights Below
        h_items = [
            ("⚡ كود المنتج غير مطلوب: اكتب الوصف والخدمة مباشرة", 5.0),
            ("📑 حفظ أي قسم كقالب مستقل بضغطة زر (Modular Templates)", 6.5),
            ("🖼️ إظهار صور المنتجات بالطباعة والـ Portal تلقائياً", 8.0),
        ]
        hy0 = 1260
        for idx, (h_text, t_start) in enumerate(h_items):
            if rel_t >= t_start:
                p_h = clamp01((rel_t - t_start) / 0.35)
                dy = (1.0 - ease_out_cubic(p_h)) * -15
                st = shape_ar(h_text)
                draw.text((100, int(hy0 + idx * 75 + dy)), st, font=self.font_sub, fill=(250, 204, 21) if idx == 0 else (255, 255, 255))

        if rel_t > 9.5:
            st_f = shape_ar("⏱️ اختصار أكثر من 60% من وقت تجهيز وإرسال عروض الأسعار")
            tb_f = draw.textbbox((0, 0), st_f, font=self.font_sub)
            draw.text((540 - (tb_f[0] + tb_f[2])//2, 1540), st_f, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 3: Dynamic Margins & Paid Commissions (30.70s -> 43.67s)
    # =========================================================================
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "PRICING & COMMISSIONS", "التسعير والعمولات:", "اربح بالملّي.. والعمولة كاش! 💰", rel_t)
        
        # 1. Interactive Margin Calculator Card (Top Half)
        p_c1 = clamp01(rel_t / 0.40)
        c1_w, c1_h = 960, 360
        c1_x, c1_y = 60, 420
        draw.rounded_rectangle([c1_x + 4, c1_y + 8, c1_x + c1_w + 4, c1_y + c1_h + 8], radius=24, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([c1_x, c1_y, c1_x + c1_w, c1_y + c1_h], radius=24, fill=(35, 22, 38), outline=(113, 75, 103), width=2)
        
        # Dynamic slider progression: 15% -> 35%
        p_slide = clamp01((rel_t - 1.2) / 3.0)
        margin_pct = int(15 + p_slide * 20)
        price_calc = int(500 / (1.0 - margin_pct / 100.0))
        
        st_t1 = shape_ar("📊 تعديل هامش الربح التفاعلي (Interactive Margin)")
        draw.text((c1_x + 40, c1_y + 30), st_t1, font=self.font_title, fill=(250, 204, 21))
        
        # Track
        sx, sy, sw, sh = c1_x + 40, c1_y + 130, c1_w - 80, 22
        draw.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=11, fill=(55, 35, 60))
        act_w = int(sw * (margin_pct / 40.0))
        draw.rounded_rectangle([sx, sy, sx + act_w, sy + sh], radius=11, fill=(250, 204, 21))
        # Knob
        draw.ellipse([sx + act_w - 18, sy - 9, sx + act_w + 22, sy + 31], fill=(255, 255, 255), outline=(250, 204, 21), width=4)
        
        # Cursor dragging the knob
        if rel_t < 4.2:
            self.draw_cursor(draw, sx + act_w + 8, sy + 15, scale=1.1, is_clicked=True)
            
        # Values
        draw.text((c1_x + 40, c1_y + 195), shape_ar("التكلفة: 500 $"), font=self.font_sub, fill=(209, 213, 219))
        draw.text((c1_x + 310, c1_y + 195), shape_ar(f"الهامش: {margin_pct}%"), font=self.font_title, fill=(250, 204, 21))
        draw.text((c1_x + 580, c1_y + 195), shape_ar(f"السعر الآلي: {price_calc} $ ⚡"), font=self.font_title, fill=(16, 185, 129))
        draw.text((c1_x + 40, c1_y + 285), shape_ar("✔ يتحدث سعر البيع لحظياً بمجرد إدخال نسبة أو قيمة الهامش"), font=self.font_body, fill=(209, 213, 219))

        # 2. Cash Paid Commissions Box (Bottom Half)
        p_c2 = clamp01((rel_t - 4.5) / 0.40)
        if p_c2 > 0.05:
            c2_w, c2_h = 960, 480
            c2_x, c2_y = 60, 830
            draw.rounded_rectangle([c2_x + 4, c2_y + 8, c2_x + c2_w + 4, c2_y + c2_h + 8], radius=24, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([c2_x, c2_y, c2_x + c2_w, c2_y + c2_h], radius=24, fill=(24, 16, 26), outline=(0, 160, 157), width=2)
            
            draw.text((c2_x + 40, c2_y + 30), shape_ar("💵 احتساب العمولات على المحصل كاش (Paid Amount)"), font=self.font_title, fill=(255, 255, 255))
            
            # Dual Boxes
            box_w = (c2_w - 110) // 2
            # Box 1: On Paper
            bx1 = c2_x + 40
            draw.rounded_rectangle([bx1, c2_y + 110, bx1 + box_w, c2_y + 330], radius=18, fill=(45, 28, 48))
            draw.text((bx1 + 24, c2_y + 130), shape_ar("فاتورة مؤكدة (على الورق)"), font=self.font_body, fill=(180, 160, 185))
            draw.text((bx1 + 24, c2_y + 175), "50,000 $", font=self.font_title, fill=(255, 255, 255))
            draw.text((bx1 + 24, c2_y + 245), shape_ar("العمولة: 0 $ (معلقة) ⏳"), font=self.font_sub, fill=(239, 68, 68))
            
            # Box 2: Paid Cash
            bx2 = bx1 + box_w + 30
            draw.rounded_rectangle([bx2, c2_y + 110, bx2 + box_w, c2_y + 330], radius=18, fill=(6, 78, 59), outline=(16, 185, 129), width=2)
            draw.text((bx2 + 24, c2_y + 130), shape_ar("تحصيل نقدي بالبنك فعلياً"), font=self.font_body, fill=(167, 243, 208))
            draw.text((bx2 + 24, c2_y + 175), "25,000 $", font=self.font_title, fill=(250, 204, 21))
            draw.text((bx2 + 24, c2_y + 245), shape_ar("صرف العمولة: 1,250 $ 💰"), font=self.font_sub, fill=(16, 185, 129))

            draw.text((c2_x + 40, c2_y + 375), shape_ar("✔ ربط مكافآت فريق المبيعات بالتدفقات النقدية الداخلة فعلياً"), font=self.font_sub, fill=(229, 231, 235))
            draw.text((c2_x + 40, c2_y + 420), shape_ar("🛡️ حماية السيولة النقدية ومنع الصرف على الديون المعلقة"), font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 4: Impact on Companies & Developers (43.67s -> 53.81s)
    # =========================================================================
    def render_scene_4(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "SYSTEM IMPACT", "الفارق الحقيقي:", "للشركات والمطورين ⚡", rel_t)
        
        # Dual Section Cards
        # 1. Companies (Top)
        c1_w, c1_h = 960, 420
        c1_x, c1_y = 60, 420
        draw.rounded_rectangle([c1_x + 4, c1_y + 8, c1_x + c1_w + 4, c1_y + c1_h + 8], radius=24, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([c1_x, c1_y, c1_x + c1_w, c1_y + c1_h], radius=24, fill=(35, 22, 38), outline=(16, 185, 129), width=2)
        
        draw.text((c1_x + 40, c1_y + 30), shape_ar("📈 قيمة كبرى لأصحاب الشركات والمدراء"), font=self.font_title, fill=(250, 204, 21))
        comp_items = [
            "تسريع إغلاق الصفقات وإصدار العروض بدون تأخير تسجيل المنتجات",
            "حماية السيولة بربط مكافآت المبيعات بالمبالغ المحصلة كاش",
            "حوكمة مالية صارمة بقفل الفوترة دون تعطيل مستودعات التسليم"
        ]
        for idx, it in enumerate(comp_items):
            iy = c1_y + 115 + idx * 85
            draw.ellipse([c1_x + 40, iy + 6, c1_x + 62, iy + 28], fill=(16, 185, 129))
            draw.text((c1_x + 80, iy), shape_ar(it), font=self.font_sub, fill=(255, 255, 255))

        # 2. Developers (Bottom)
        if rel_t > 3.2:
            c2_w, c2_h = 960, 420
            c2_x, c2_y = 60, 890
            draw.rounded_rectangle([c2_x + 4, c2_y + 8, c2_x + c2_w + 4, c2_y + c2_h + 8], radius=24, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([c2_x, c2_y, c2_x + c2_w, c2_y + c2_h], radius=24, fill=(24, 16, 26), outline=(0, 160, 157), width=2)
            
            draw.text((c2_x + 40, c2_y + 30), shape_ar("💻 للمطورين ومهندسي أنظمة أودو"), font=self.font_title, fill=(0, 160, 157))
            dev_items = [
                "ترقيم أسطر أصيل ومدمج بأوامر البيع (Native Line Numbers)",
                "تقليل الكود المخصص (Custom Modules) بنسبة تزيد عن 40%",
                "معمارية حديثة ومستقرة متوافقة 100% مع Odoo 20"
            ]
            for idx, it in enumerate(dev_items):
                iy = c2_y + 115 + idx * 85
                draw.ellipse([c2_x + 40, iy + 6, c2_x + 62, iy + 28], fill=(0, 160, 157))
                draw.text((c2_x + 80, iy), shape_ar(it), font=self.font_sub, fill=(255, 255, 255))

        if rel_t > 6.8:
            st_f = shape_ar("🚀 كود مخصص أقل.. واستقرار وتشغيل أسرع!")
            tb_f = draw.textbbox((0, 0), st_f, font=self.font_title)
            draw.text((540 - (tb_f[0] + tb_f[2])//2, 1400), st_f, font=self.font_title, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 5: VIP Callout & Action (53.81s -> 65.17s)
    # =========================================================================
    def render_scene_5(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "READY FOR ODOO 20", "جاهز تطور نظامك إلى", "Odoo 20 ؟ 🤝", rel_t)
        
        # VIP Business Card
        c_w, c_h = 960, 800
        c_x, c_y = 60, 440
        draw.rounded_rectangle([c_x + 6, c_y + 10, c_x + c_w + 6, c_y + c_h + 10], radius=32, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([c_x, c_y, c_x + c_w, c_y + c_h], radius=32, fill=(35, 22, 38), outline=(113, 75, 103), width=3)
        
        # Header Banner
        draw.rounded_rectangle([c_x, c_y, c_x + c_w, c_y + 140], radius=32, fill=(113, 75, 103))
        draw.rectangle([c_x, c_y + 60, c_x + c_w, c_y + 140], fill=(113, 75, 103))
        st_brand = shape_ar("ENG. YOUNIS | مستشار وخبير أودو إنتربرايز")
        draw.text((c_x + 40, c_y + 48), st_brand, font=self.font_title, fill=(255, 255, 255))
        
        st_desc = shape_ar("استشارات معمارية، ترقية أنظمة، وتطوير أودو 20 للمؤسسات والشركات")
        draw.text((c_x + 40, c_y + 180), st_desc, font=self.font_sub, fill=(229, 231, 235))
        
        # Pillars
        pillars = [
            "ترقية آمنة لبيئة أعمالك إلى Odoo 20",
            "ضبط وحوكمة دورة المبيعات والفوترة والتحصيل",
            "أتمتة العمليات وتقليل الاعتماد على الكود المخصص",
        ]
        for p_idx, p_text in enumerate(pillars):
            py = c_y + 250 + p_idx * 80
            draw.ellipse([c_x + 40, py + 8, c_x + 60, py + 28], fill=(250, 204, 21))
            draw.text((c_x + 75, py + 2), shape_ar(p_text), font=self.font_sub, fill=(255, 255, 255))

        # CTA 1: Contact Button
        b1_w, b1_h = c_w - 80, 84
        b1_x, b1_y = c_x + 40, c_y + 520
        draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=22, fill=(113, 75, 103), outline=(250, 204, 21), width=2)
        st_b1 = shape_ar("📩 تواصل معنا للاستشارات والتطوير")
        tb_b1 = draw.textbbox((0, 0), st_b1, font=self.font_title)
        draw.text((c_x + c_w//2 - (tb_b1[0] + tb_b1[2])//2, b1_y + 20), st_b1, font=self.font_title, fill=(255, 255, 255))

        # CTA 2: Comments
        b2_w, b2_h = c_w - 80, 80
        b2_x, b2_y = c_x + 40, c_y + 630
        draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=22, fill=(250, 204, 21))
        st_b2 = shape_ar("💬 شاركنا رأيك بالميزات في التعليقات")
        tb_b2 = draw.textbbox((0, 0), st_b2, font=self.font_title)
        draw.text((c_x + c_w//2 - (tb_b2[0] + tb_b2[2])//2, b2_y + 18), st_b2, font=self.font_title, fill=(18, 12, 22))

        if rel_t > 7.0:
            st_f = shape_ar("Odoo 20 Roadmap • Enterprise Ready ⭐")
            tb_f = draw.textbbox((0, 0), st_f, font=self.font_sub)
            draw.text((540 - (tb_f[0] + tb_f[2])//2, 1340), st_f, font=self.font_sub, fill=(0, 160, 157))

    # =========================================================================
    # MASTER RENDER DISPATCHER
    # =========================================================================
    def render_frame(self, t: float, total_duration: float, scenes: List[Dict[str, Any]]) -> Image.Image:
        im = self.bg_image.copy()
        draw = ImageDraw.Draw(im)
        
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

async def build_interactive_reel():
    print("🚀 Initializing Interactive After-Effects Style Odoo 20 Sales Reel...")
    final_output = OUTPUT_DIR / "odoo20_interactive_sales_reel.mp4"
    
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
        sc["end"] = current_time + dur + 0.25
        sc["dur"] = dur
        current_time = sc["end"]
        print(f"   ✔ Scene {idx} [{sc['name']}]: {sc['start']:.2f}s -> {sc['end']:.2f}s (Dur: {dur:.2f}s)")
        
    total_duration = current_time
    print(f"[*] Total Reel Duration: {total_duration:.2f} seconds.")
    
    master_voice_wav = PROJECT_DIR / "master_voice.wav"
    
    print("🎬 Rendering dynamic visual frames with animated camera & mouse interactions...")
    engine = InteractiveOdooReelEngine()
    total_frames = int(total_duration * engine.fps)
    raw_video = PROJECT_DIR / "raw_interactive_video.mp4"
    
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
    print("✔ Visual frames compiled into smooth interactive video stream.")
    
    # Sound Design (Synchronized clicks, typing, ding, chimes, whooshes)
    print("🔊 Engineering synchronized audio design (Click, Typing, Cash Register, Chime)...")
    sr = 44100
    voice_track = load_wav_mono_f32(master_voice_wav, sr)
    total_len = len(voice_track)
    mixed_audio = voice_track.copy()
    
    # Lo-Fi Ambient
    bgm_file = SFX_DIR / "lofi_ambient.wav"
    if bgm_file.exists():
        bgm_data = load_wav_mono_f32(bgm_file, sr)
        repeats = int(np.ceil(total_len / len(bgm_data)))
        bgm_loop = np.tile(bgm_data, repeats)[:total_len]
        fade_len = int(0.5 * sr)
        bgm_loop[:fade_len] *= np.linspace(0, 1, fade_len)
        bgm_loop[-fade_len:] *= np.linspace(1, 0, fade_len)
        mixed_audio += bgm_loop * 0.08
        
    whoosh = SFX_DIR / "whoosh.wav"
    paper_slide = SFX_DIR / "paper_slide.wav"
    stamp_thud = SFX_DIR / "stamp_thud.wav"
    warm_chime = SFX_DIR / "warm_chime.wav"
    ding = SFX_DIR / "ding.wav"
    click = SFX_DIR / "click.wav"
    key_click = SFX_DIR / "mech_key_1.wav"
    
    s0 = scenes_def[0]["start"]
    s1 = scenes_def[1]["start"]
    s2 = scenes_def[2]["start"]
    s3 = scenes_def[3]["start"]
    s4 = scenes_def[4]["start"]
    s5 = scenes_def[5]["start"]
    
    sfx_events = [
        # Scene 0
        (paper_slide, s0 + 0.40, 0.18),
        (click, s0 + 2.75, 0.25),          # Mouse click on Sales Icon!
        (whoosh, s0 + 3.50, 0.20),         # Sales Orders list opens!
        (warm_chime, s0 + 4.20, 0.16),
        (warm_chime, s0 + 5.40, 0.16),
        (warm_chime, s0 + 6.60, 0.16),
        
        # Scene 1
        (whoosh, s1 - 0.15, 0.22),
        (paper_slide, s1 + 0.40, 0.18),
        (click, s1 + 2.45, 0.26),          # Mouse click on Lock Invoicing!
        (stamp_thud, s1 + 2.80, 0.24),     # Lock status stamps on screen!
        (whoosh, s1 + 4.50, 0.18),         # Camera pans to lines!
        (click, s1 + 5.20, 0.20),          # Click on line quantity
        
        # Scene 2
        (whoosh, s2 - 0.15, 0.22),
        (paper_slide, s2 + 0.40, 0.18),
        (click, s2 + 1.50, 0.25),          # Click Add a line
        (key_click, s2 + 2.00, 0.18),      # Typing keys!
        (key_click, s2 + 2.50, 0.18),
        (key_click, s2 + 3.00, 0.18),
        (key_click, s2 + 3.50, 0.18),
        (warm_chime, s2 + 5.00, 0.20),
        
        # Scene 3
        (whoosh, s3 - 0.15, 0.22),
        (paper_slide, s3 + 0.40, 0.18),
        (click, s3 + 1.20, 0.20),          # Click Margin slider
        (paper_slide, s3 + 4.50, 0.18),
        (ding, s3 + 6.00, 0.26),           # Cash register / payment received!
        (warm_chime, s3 + 7.50, 0.22),
        
        # Scene 4
        (whoosh, s4 - 0.15, 0.22),
        (paper_slide, s4 + 0.40, 0.18),
        (paper_slide, s4 + 3.20, 0.18),
        (stamp_thud, s4 + 6.80, 0.20),
        
        # Scene 5
        (whoosh, s5 - 0.15, 0.22),
        (paper_slide, s5 + 0.40, 0.18),
        (warm_chime, s5 + 3.50, 0.22),
        (warm_chime, s5 + 7.00, 0.24),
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
        
    final_soundtrack = PROJECT_DIR / "final_interactive_soundtrack.wav"
    int_pcm = (mixed_audio * 32767.0).astype(np.int16)
    with wave.open(str(final_soundtrack), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(int_pcm.tobytes())
        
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
    print(f"\n🎉 SUCCESS! Interactive Odoo 20 Sales Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    asyncio.run(build_interactive_reel())
