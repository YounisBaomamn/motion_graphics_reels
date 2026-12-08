# -*- coding: utf-8 -*-
"""
Mobile-Native Motion Graphics Engine: Odoo 20 Sales Features
Tailored for Eng. Younis | Pure Vertical Explainer Motion Graphics
Aesthetic: Commercial Mobile-First Motion Design (No Desktop Screenshots, No Fake Mouse)
Features:
- 100% Vector-based vertical document cards, gauges, and visual metaphors
- Bold kinetic Arabic typography with luxurious breathing room
- Smooth spring physics and progressive reveal animations
- Synchronized multi-track SFX (Chimes, Thuds, Dings, Whooshes)
- Balanced corporate palette (Odoo Plum, Warm Gold, Emerald Green, Electric Cyan)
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
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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

def float_offset(t: float, amp: float = 3.5, freq: float = 1.2, phase: float = 0.0) -> float:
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

class MobileNativeOdooEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Typography
        ibm_path = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        self.font_hero = ImageFont.truetype(ibm_path, 68)
        self.font_title = ImageFont.truetype(ibm_path, 50)
        self.font_card = ImageFont.truetype(ibm_path, 40)
        self.font_sub = ImageFont.truetype(ibm_path, 30)
        self.font_body = ImageFont.truetype(ibm_path, 25)
        self.font_small = ImageFont.truetype(ibm_path, 20)
        
        # Background: Studio Motion Graphics Atmosphere
        self.bg_image = self._create_commercial_gradient_bg()

    def _create_commercial_gradient_bg(self) -> Image.Image:
        w, h = self.width, self.height
        im = Image.new("RGBA", (w, h), (18, 11, 24, 255))
        draw = ImageDraw.Draw(im)
        
        # Deep rich plum gradient (#261228 to #110714)
        top_c = np.array([38, 18, 40], dtype=float)
        bot_c = np.array([16, 8, 18], dtype=float)
        for y in range(h):
            r = y / h
            c = (top_c * (1.0 - r) + bot_c * r).astype(int)
            draw.line([(0, y), (w, y)], fill=tuple(c) + (255,))
            
        # Soft ambient volumetric light glows
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        gdraw.ellipse([100, 60, 980, 840], fill=(113, 75, 103, 35))
        gdraw.ellipse([80, 1100, 1000, 1860], fill=(0, 160, 157, 22))
        glow = glow.filter(ImageFilter.GaussianBlur(140))
        
        return Image.alpha_composite(im, glow)

    # --- Clean Cinematic Header ---
    def draw_scene_header(self, draw: ImageDraw.Draw, category: str, line1: str, line2_gold: str, rel_t: float):
        cx = 540
        # Category Tag
        st_cat = shape_ar(f"• {category} •")
        tb_cat = draw.textbbox((0, 0), st_cat, font=self.font_small)
        draw.text((cx - (tb_cat[0] + tb_cat[2])//2, 120), st_cat, font=self.font_small, fill=(180, 160, 185))
        
        # Line 1 (White Bold)
        p1 = clamp01(rel_t / 0.40)
        dy1 = (1.0 - ease_out_cubic(p1)) * -25
        st1 = shape_ar(line1)
        tb1 = draw.textbbox((0, 0), st1, font=self.font_hero)
        draw.text((cx - (tb1[0] + tb1[2])//2, 185 + dy1), st1, font=self.font_hero, fill=(255, 255, 255))
        
        # Line 2 (Glowing Gold with Drop Shadow)
        p2 = clamp01((rel_t - 0.16) / 0.40)
        if p2 > 0.05:
            dy2 = (1.0 - ease_out_cubic(p2)) * -20
            st2 = shape_ar(line2_gold)
            tb2 = draw.textbbox((0, 0), st2, font=self.font_hero)
            tx = cx - (tb2[0] + tb2[2])//2
            ty = 280 + dy2
            draw.text((tx + 3, ty + 4), st2, font=self.font_hero, fill=(0, 0, 0))
            draw.text((tx, ty), st2, font=self.font_hero, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 0: Hook - The Odoo 20 Sales Revolution (0.0s -> 8.96s)
    # =========================================================================
    def render_scene_0(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "ODOO 20 SALES", "ثورة المبيعات في", "Odoo 20 وصلت! 🚀", rel_t)
        
        # 1. Big Center Emblem (Odoo 20 Enterprise Logo Card)
        p_emb = clamp01((rel_t - 0.40) / 0.50)
        s_emb = smooth_spring(p_emb, c1=0.8)
        cx, cy = 540, 720
        ew, eh = int(520 * s_emb), int(260 * s_emb)
        bx0, by0 = cx - ew // 2, cy - eh // 2
        
        # Drop shadow & luxury card
        draw.rounded_rectangle([bx0 + 6, by0 + 12, bx0 + ew + 6, by0 + eh + 12], radius=32, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([bx0, by0, bx0 + ew, by0 + eh], radius=32, fill=(113, 75, 103), outline=(250, 204, 21), width=4)
        if s_emb > 0.7:
            st_logo = shape_ar("Odoo 20")
            st_sub = shape_ar("SALES ENTERPRISE")
            tb_logo = draw.textbbox((0, 0), st_logo, font=self.font_hero)
            tb_sub = draw.textbbox((0, 0), st_sub, font=self.font_sub)
            draw.text((cx - (tb_logo[0] + tb_logo[2])//2, cy - 65), st_logo, font=self.font_hero, fill=(255, 255, 255))
            draw.text((cx - (tb_sub[0] + tb_sub[2])//2, cy + 25), st_sub, font=self.font_sub, fill=(250, 204, 21))

        # 2. 3 Clean Sequential Value Cards (Vertically Stacked, Full Width)
        cards = [
            ("🔒 قفل الفوترة بدون تجميد أوامر البيع", "حوكمة مالية متقدمة", (220, 38, 38), 2.2),
            ("⚡ عروض أسعار مباشرة بدون كود منتج", "تسريع إعداد العروض 60%", (217, 119, 6), 3.8),
            ("💰 هوامش تفاعلية واحتساب العمولات كاش", "حماية السيولة النقدية", (16, 185, 129), 5.4),
        ]
        
        card_w, card_h = 920, 120
        for idx, (title, subtitle, accent_c, t_start) in enumerate(cards):
            if rel_t >= t_start:
                p_c = clamp01((rel_t - t_start) / 0.40)
                sc = smooth_spring(p_c, c1=0.8)
                cy_card = 980 + idx * 160
                cw, ch = int(card_w * sc), int(card_h * sc)
                cx0, cy0 = 540 - cw // 2, cy_card - ch // 2
                
                draw.rounded_rectangle([cx0 + 4, cy0 + 8, cx0 + cw + 4, cy0 + ch + 8], radius=24, fill=(0, 0, 0, 150))
                draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=24, fill=(35, 22, 38), outline=accent_c, width=2)
                
                if sc > 0.7:
                    st_t = shape_ar(title)
                    st_s = shape_ar(subtitle)
                    draw.text((cx0 + 40, cy0 + 24), st_t, font=self.font_card, fill=(255, 255, 255))
                    draw.text((cx0 + 40, cy0 + 72), st_s, font=self.font_body, fill=(209, 213, 219))

        # Bottom Takeaway
        if rel_t > 7.0:
            st_foot = shape_ar("✨ ميزات كنا نبرمجها مخصصة.. اليوم مدمجة بالنظام!")
            tb_foot = draw.textbbox((0, 0), st_foot, font=self.font_sub)
            draw.text((540 - (tb_foot[0] + tb_foot[2])//2, 1540), st_foot, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 1: Mark as Fully Invoiced / Lock Invoicing (8.96s -> 19.05s)
    # =========================================================================
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "FINANCIAL GOVERNANCE", "الفوترة انقفلت؟", "البيع مستمر! 🔒", rel_t)
        
        # Vertical Sales Order Document Mockup
        p_doc = clamp01(rel_t / 0.45)
        s_doc = smooth_spring(p_doc, c1=0.8)
        doc_w, doc_h = 920, int(860 * s_doc)
        doc_x, doc_y = 540 - doc_w // 2, 420
        
        draw.rounded_rectangle([doc_x + 6, doc_y + 12, doc_x + doc_w + 6, doc_y + doc_h + 12], radius=28, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([doc_x, doc_y, doc_x + doc_w, doc_y + doc_h], radius=28, fill=(35, 22, 38), outline=(113, 75, 103), width=2)
        
        if s_doc > 0.7:
            # Document Header Banner
            draw.rounded_rectangle([doc_x, doc_y, doc_x + doc_w, doc_y + 100], radius=28, fill=(48, 30, 52))
            draw.rectangle([doc_x, doc_y + 50, doc_x + doc_w, doc_y + 100], fill=(48, 30, 52))
            draw.text((doc_x + 40, doc_y + 30), shape_ar("أمر بيع معتمد • SO-2026-0042"), font=self.font_card, fill=(255, 255, 255))
            
            # Action: Lock Invoicing Badge Descends & Stamps
            p_lock = clamp01((rel_t - 2.0) / 0.40)
            if p_lock > 0.05:
                sl = smooth_spring(p_lock, c1=0.8)
                lw, lh = int(840 * sl), int(120 * sl)
                lx = 540 - lw // 2
                ly = doc_y + 140
                draw.rounded_rectangle([lx + 4, ly + 6, lx + lw + 4, ly + lh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=20, fill=(220, 38, 38), outline=(254, 202, 202), width=3)
                if sl > 0.7:
                    st_l1 = shape_ar("🔒 تم قفل الفوترة (Mark Fully Invoiced)")
                    st_l2 = shape_ar("تم إيقاف إنشاء الفواتير لمنع التكرار والازدواج المالي")
                    draw.text((lx + 30, ly + 20), st_l1, font=self.font_card, fill=(255, 255, 255))
                    draw.text((lx + 30, ly + 70), st_l2, font=self.font_body, fill=(254, 202, 202))

            # Editable Lines Section
            p_lines = clamp01((rel_t - 4.2) / 0.40)
            if p_lines > 0.05:
                sln = smooth_spring(p_lines, c1=0.8)
                lw, lh = int(840 * sln), int(220 * sln)
                lx = 540 - lw // 2
                ly = doc_y + 300
                draw.rounded_rectangle([lx + 4, ly + 6, lx + lw + 4, ly + lh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=20, fill=(24, 16, 26), outline=(16, 185, 129), width=3)
                if sln > 0.7:
                    draw.text((lx + 30, ly + 24), shape_ar("✏️ تعديل البنود متاح بحرية (Editable Lines)"), font=self.font_card, fill=(16, 185, 129))
                    # Sample lines
                    draw.text((lx + 30, ly + 85), shape_ar("بند 1: استشارات معمارية وتطوير سحابي"), font=self.font_sub, fill=(255, 255, 255))
                    draw.text((lx + 30, ly + 140), shape_ar("الكمية: 2 (قابلة للزيادة) | السعر: 4,500 $"), font=self.font_body, fill=(250, 204, 21))

            # Financial Summary
            p_sum = clamp01((rel_t - 6.0) / 0.40)
            if p_sum > 0.05:
                sy = doc_y + 570
                draw.line([(doc_x + 40, sy), (doc_x + doc_w - 40, sy)], fill=(90, 60, 95), width=2)
                draw.text((doc_x + 40, sy + 30), shape_ar("الإجمالي: 9,000 $"), font=self.font_title, fill=(255, 255, 255))
                draw.text((doc_x + 500, sy + 30), shape_ar("حالة الأمر: بيع نشط ⚡"), font=self.font_title, fill=(16, 185, 129))

        # Bottom Takeaway
        st_bot = shape_ar("🛡️ حوكمة مالية صارمة دون تجميد أوامر البيع أو حركة المستودعات")
        tb_bot = draw.textbbox((0, 0), st_bot, font=self.font_sub)
        draw.text((540 - (tb_bot[0] + tb_bot[2])//2, 1400), st_bot, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 2: Description-Only Sales Lines & Templates (19.05s -> 30.70s)
    # =========================================================================
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "FAST QUOTATIONS", "عروض أسعار فورية:", "بدون كود منتج! ⚡", rel_t)
        
        # Vertical Quotation Builder Card
        p_card = clamp01(rel_t / 0.45)
        s_card = smooth_spring(p_card, c1=0.8)
        cw, ch = 920, int(840 * s_card)
        cx0, cy0 = 540 - cw // 2, 420
        
        draw.rounded_rectangle([cx0 + 6, cy0 + 12, cx0 + cw + 6, cy0 + ch + 12], radius=28, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=28, fill=(35, 22, 38), outline=(113, 75, 103), width=2)
        
        if s_card > 0.7:
            # 1. Direct Description-Only Line Input Box
            p_line = clamp01((rel_t - 1.2) / 0.40)
            if p_line > 0.05:
                sl = smooth_spring(p_line, c1=0.8)
                bw, bh = int(840 * sl), int(260 * sl)
                bx = 540 - bw // 2
                by = cy0 + 50
                draw.rounded_rectangle([bx + 4, by + 6, bx + bw + 4, by + bh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=(24, 16, 26), outline=(250, 204, 21), width=3)
                if sl > 0.7:
                    draw.text((bx + 30, by + 24), shape_ar("⚡ بند بيع مباشر بالوصف (Description-Only)"), font=self.font_card, fill=(250, 204, 21))
                    
                    # Simulated Typing
                    full_desc = "صيانة طارئة وتطوير سحابي عاجل"
                    type_p = clamp01((rel_t - 1.8) / 2.5)
                    typed = full_desc[:int(len(full_desc) * type_p)]
                    draw.text((bx + 30, by + 90), shape_ar(f"الوصف: {typed}"), font=self.font_sub, fill=(255, 255, 255))
                    
                    draw.text((bx + 30, by + 150), shape_ar("كود المنتج: [غير مطلوب - خدمة مباشرة]"), font=self.font_body, fill=(180, 160, 185))
                    draw.text((bx + 30, by + 200), shape_ar("السعر: 3,500 $  |  الكمية: 1"), font=self.font_sub, fill=(16, 185, 129))

            # 2. Modular Sections Template Feature
            p_sec = clamp01((rel_t - 4.5) / 0.40)
            if p_sec > 0.05:
                ss = smooth_spring(p_sec, c1=0.8)
                bw, bh = int(840 * ss), int(130 * ss)
                bx = 540 - bw // 2
                by = cy0 + 340
                draw.rounded_rectangle([bx + 4, by + 6, bx + bw + 4, by + bh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=(45, 28, 48), outline=(113, 75, 103), width=2)
                if ss > 0.7:
                    draw.text((bx + 30, by + 22), shape_ar("📑 حفظ كقالب قسم مستقل (Save as Section Template)"), font=self.font_card, fill=(255, 255, 255))
                    draw.text((bx + 30, by + 75), shape_ar("احفظ أي قسم في العرض كقالب واستدعه بضغطة زر واحدة"), font=self.font_body, fill=(209, 213, 219))

            # 3. Product Images Auto-Display
            p_img = clamp01((rel_t - 6.8) / 0.40)
            if p_img > 0.05:
                si = smooth_spring(p_img, c1=0.8)
                bw, bh = int(840 * si), int(130 * si)
                bx = 540 - bw // 2
                by = cy0 + 500
                draw.rounded_rectangle([bx + 4, by + 6, bx + bw + 4, by + bh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=(6, 78, 59), outline=(16, 185, 129), width=2)
                if si > 0.7:
                    draw.text((bx + 30, by + 22), shape_ar("🖼️ إظهار صور المنتجات بالطباعة والـ Portal تلقائياً"), font=self.font_card, fill=(16, 185, 129))
                    draw.text((bx + 30, by + 75), shape_ar("خيار تفعيل رسمي لتفادي أخطاء تشابه أسماء المنتجات"), font=self.font_body, fill=(209, 213, 219))

        # Bottom Takeaway
        st_bot = shape_ar("⏱️ اختصار أكثر من 60% من وقت تجهيز وإرسال عروض الأسعار")
        tb_bot = draw.textbbox((0, 0), st_bot, font=self.font_sub)
        draw.text((540 - (tb_bot[0] + tb_bot[2])//2, 1400), st_bot, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 3: Dynamic Margins & Paid Commissions (30.70s -> 43.67s)
    # =========================================================================
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "PRICING & COMMISSIONS", "التسعير والعمولات:", "اربح بالملّي.. والعمولة كاش! 💰", rel_t)
        
        # 1. Interactive Margin Gauge Slider (Top Half)
        p_c1 = clamp01(rel_t / 0.40)
        c1_w, c1_h = 920, 360
        c1_x, c1_y = 60, 420
        draw.rounded_rectangle([c1_x + 4, c1_y + 8, c1_x + c1_w + 4, c1_y + c1_h + 8], radius=24, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([c1_x, c1_y, c1_x + c1_w, c1_y + c1_h], radius=24, fill=(35, 22, 38), outline=(113, 75, 103), width=2)
        
        p_s = clamp01((rel_t - 1.2) / 3.0)
        margin_val = int(15 + p_s * 20)
        calc_price = int(500 / (1.0 - margin_val / 100.0))
        
        draw.text((c1_x + 40, c1_y + 30), shape_ar("📊 تعديل هامش الربح التفاعلي (Interactive Margin)"), font=self.font_title, fill=(250, 204, 21))
        
        # Slider Track
        sx, sy, sw, sh = c1_x + 40, c1_y + 130, c1_w - 80, 24
        draw.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=12, fill=(55, 35, 60))
        fw = int(sw * (margin_val / 40.0))
        draw.rounded_rectangle([sx, sy, sx + fw, sy + sh], radius=12, fill=(250, 204, 21))
        draw.ellipse([sx + fw - 18, sy - 9, sx + fw + 22, sy + 33], fill=(255, 255, 255), outline=(250, 204, 21), width=4)
        
        draw.text((c1_x + 40, c1_y + 195), shape_ar("التكلفة: 500 $"), font=self.font_sub, fill=(209, 213, 219))
        draw.text((c1_x + 300, c1_y + 195), shape_ar(f"الهامش: {margin_val}%"), font=self.font_title, fill=(250, 204, 21))
        draw.text((c1_x + 560, c1_y + 195), shape_ar(f"السعر الآلي: {calc_price} $ ⚡"), font=self.font_title, fill=(16, 185, 129))
        draw.text((c1_x + 40, c1_y + 285), shape_ar("✔ يتحدث سعر البيع لحظياً بمجرد إدخال نسبة أو قيمة الهامش"), font=self.font_body, fill=(209, 213, 219))

        # 2. Cash Commissions Comparison (Bottom Half)
        p_c2 = clamp01((rel_t - 4.5) / 0.40)
        if p_c2 > 0.05:
            c2_w, c2_h = 920, 480
            c2_x, c2_y = 60, 830
            draw.rounded_rectangle([c2_x + 4, c2_y + 8, c2_x + c2_w + 4, c2_y + c2_h + 8], radius=24, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([c2_x, c2_y, c2_x + c2_w, c2_y + c2_h], radius=24, fill=(24, 16, 26), outline=(0, 160, 157), width=2)
            
            draw.text((c2_x + 40, c2_y + 30), shape_ar("💵 احتساب العمولات على المحصل كاش (Paid Amount)"), font=self.font_title, fill=(255, 255, 255))
            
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
        self.draw_scene_header(draw, "SYSTEM IMPACT", "الفارق الحقيقي:", "للشركات والمطورين ⚡", rel_t)
        
        # Dual Section Cards
        # 1. Companies (Top)
        c1_w, c1_h = 920, 420
        c1_x, c1_y = 80, 420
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
            c2_w, c2_h = 920, 420
            c2_x, c2_y = 80, 890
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
        self.draw_scene_header(draw, "READY FOR ODOO 20", "جاهز تطور نظامك إلى", "Odoo 20 ؟ 🤝", rel_t)
        
        # VIP Business Card
        c_w, c_h = 920, 800
        c_x, c_y = 80, 440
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
        st_b1 = shape_ar("📩 تواصل معنا للاستشارات والترقية")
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

async def build_mobile_motion_reel():
    print("🚀 Initializing Mobile-Native Odoo 20 Sales Reel Production...")
    final_output = OUTPUT_DIR / "odoo20_mobile_sales_reel.mp4"
    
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
    
    print("🎬 Rendering clean vertical motion graphics frames...")
    engine = MobileNativeOdooEngine()
    total_frames = int(total_duration * engine.fps)
    raw_video = PROJECT_DIR / "raw_mobile_video.mp4"
    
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
    
    # Sound Design & Mixing
    print("🔊 Engineering synchronized sound design (Chimes, Thuds, Dings, Whooshes)...")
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
    
    s0 = scenes_def[0]["start"]
    s1 = scenes_def[1]["start"]
    s2 = scenes_def[2]["start"]
    s3 = scenes_def[3]["start"]
    s4 = scenes_def[4]["start"]
    s5 = scenes_def[5]["start"]
    
    sfx_events = [
        (stamp_thud, s0 + 0.40, 0.22),
        (paper_slide, s0 + 2.20, 0.18),
        (paper_slide, s0 + 3.80, 0.18),
        (paper_slide, s0 + 5.40, 0.18),
        (warm_chime, s0 + 7.00, 0.20),
        
        (whoosh, s1 - 0.15, 0.22),
        (paper_slide, s1 + 0.40, 0.18),
        (stamp_thud, s1 + 2.00, 0.24),     # Lock stamps
        (warm_chime, s1 + 4.20, 0.22),     # Editable lines chime
        
        (whoosh, s2 - 0.15, 0.22),
        (paper_slide, s2 + 0.40, 0.18),
        (click, s2 + 1.20, 0.20),
        (paper_slide, s2 + 4.50, 0.18),
        (warm_chime, s2 + 6.80, 0.20),
        
        (whoosh, s3 - 0.15, 0.22),
        (paper_slide, s3 + 0.40, 0.18),
        (click, s3 + 1.20, 0.18),
        (paper_slide, s3 + 4.50, 0.18),
        (ding, s3 + 6.00, 0.26),           # Cash payment ding
        (warm_chime, s3 + 7.50, 0.22),
        
        (whoosh, s4 - 0.15, 0.22),
        (paper_slide, s4 + 0.40, 0.18),
        (paper_slide, s4 + 3.20, 0.18),
        (stamp_thud, s4 + 6.80, 0.20),
        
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
        
    final_soundtrack = PROJECT_DIR / "final_mobile_soundtrack.wav"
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
    print(f"\n🎉 SUCCESS! Mobile-Native Odoo 20 Sales Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    asyncio.run(build_mobile_motion_reel())
