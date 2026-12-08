# -*- coding: utf-8 -*-
"""
High-End Dedicated Motion Graphics Engine: Odoo 20 Lock Invoicing Feature
Tailored for Eng. Younis | Topic: ميزة قفل الفوترة في أودو 20 (Mark as Fully Invoiced)
Aesthetic: Pure Vertical Explainer Motion Graphics, Clean RTL Typography, Zero Badge Spam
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
REEL_DIR = BASE_DIR / "projects" / "odoo20_sales_reel" / "lock_invoicing_reel"
ASSETS_REEL = REEL_DIR / "assets"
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

class LockInvoicingEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Load Typography
        ibm_path = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        self.font_hero = ImageFont.truetype(ibm_path, 66)
        self.font_title = ImageFont.truetype(ibm_path, 48)
        self.font_card = ImageFont.truetype(ibm_path, 38)
        self.font_sub = ImageFont.truetype(ibm_path, 28)
        self.font_body = ImageFont.truetype(ibm_path, 24)
        self.font_small = ImageFont.truetype(ibm_path, 20)
        
        # Background: Luxury Studio Gradient (Dark Aubergine to Deep Midnight)
        self.bg_image = self._create_luxury_bg()
        
        # Load Clean 4K Real Screenshot
        sheet_path = ASSETS_REEL / "odoo_sales_order_sheet.png"
        if sheet_path.exists():
            self.im_sheet = Image.open(sheet_path).convert("RGBA")
        else:
            self.im_sheet = Image.new("RGBA", (1000, 600), (255, 255, 255, 255))

    def _create_luxury_bg(self) -> Image.Image:
        w, h = self.width, self.height
        im = Image.new("RGBA", (w, h), (18, 10, 22, 255))
        draw = ImageDraw.Draw(im)
        
        top_c = np.array([34, 16, 38], dtype=float)
        bot_c = np.array([12, 6, 14], dtype=float)
        for y in range(h):
            r = y / h
            c = (top_c * (1.0 - r) + bot_c * r).astype(int)
            draw.line([(0, y), (w, y)], fill=tuple(c) + (255,))
            
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        gdraw.ellipse([100, 80, 980, 860], fill=(113, 75, 103, 30))
        gdraw.ellipse([80, 1100, 1000, 1860], fill=(0, 160, 157, 20))
        glow = glow.filter(ImageFilter.GaussianBlur(140))
        
        return Image.alpha_composite(im, glow)

    def draw_header(self, draw: ImageDraw.Draw, tag: str, line1: str, line2_gold: str, rel_t: float):
        cx = 540
        # Tag
        st_tag = shape_ar(f"• {tag} •")
        tb_tag = draw.textbbox((0, 0), st_tag, font=self.font_small)
        draw.text((cx - (tb_tag[0] + tb_tag[2])//2, 130), st_tag, font=self.font_small, fill=(180, 160, 185))
        
        # Line 1 (White Bold)
        p1 = clamp01(rel_t / 0.40)
        dy1 = (1.0 - ease_out_cubic(p1)) * -25
        st1 = shape_ar(line1)
        tb1 = draw.textbbox((0, 0), st1, font=self.font_hero)
        draw.text((cx - (tb1[0] + tb1[2])//2, 190 + dy1), st1, font=self.font_hero, fill=(255, 255, 255))
        
        # Line 2 (Gleaming Gold with Soft Shadow)
        p2 = clamp01((rel_t - 0.16) / 0.40)
        if p2 > 0.05:
            dy2 = (1.0 - ease_out_cubic(p2)) * -20
            st2 = shape_ar(line2_gold)
            tb2 = draw.textbbox((0, 0), st2, font=self.font_hero)
            tx = cx - (tb2[0] + tb2[2])//2
            ty = 285 + dy2
            draw.text((tx + 3, ty + 4), st2, font=self.font_hero, fill=(0, 0, 0))
            draw.text((tx, ty), st2, font=self.font_hero, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 0: Hook - The Pain Point of Lock Orders (00:00 -> 11.96s)
    # =========================================================================
    def render_scene_0(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "ODOO SALES EVOLUTION", "في أودو زمان..", "أمر البيع يتجمّد! ❄️", rel_t)
        
        # Visual Centerpiece: The Frozen / Locked Order Card
        p_card = clamp01((rel_t - 0.40) / 0.50)
        s_card = smooth_spring(p_card, c1=0.8)
        cw, ch = 920, int(640 * s_card)
        cx0, cy0 = 540 - cw // 2, 440
        
        draw.rounded_rectangle([cx0 + 6, cy0 + 10, cx0 + cw + 6, cy0 + ch + 10], radius=28, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=28, fill=(35, 22, 38), outline=(239, 68, 68), width=3)
        
        if s_card > 0.7:
            # Header
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + 100], radius=28, fill=(45, 20, 26))
            draw.rectangle([cx0, cy0 + 50, cx0 + cw, cy0 + 100], fill=(45, 20, 26))
            draw.text((cx0 + 40, cy0 + 32), shape_ar("أمر البيع: SO-2025-019 • (الإصدارات السابقة)"), font=self.font_card, fill=(255, 255, 255))
            
            # Lock Status Banner (Red)
            draw.rounded_rectangle([cx0 + 40, cy0 + 130, cx0 + cw - 40, cy0 + 240], radius=20, fill=(220, 38, 38))
            draw.text((cx0 + 60, cy0 + 150), shape_ar("⛔ أمر البيع مقفل بالكامل (Lock Order)"), font=self.font_title, fill=(255, 255, 255))
            draw.text((cx0 + 60, cy0 + 200), shape_ar("تم تجميد تعديل الكميات وإضافة ملاحظات المستودع!"), font=self.font_body, fill=(254, 202, 202))

            # The 3 Frustrations of Old Lock Order
            frustrations = [
                ("تجميد دورة الفوترة تطلّب قفل كل شيء في أمر البيع", 2.8),
                ("أي تعديل في الكميات أو بنود التسليم أصبح مستحيلاً", 4.6),
                ("تعطيل حركة المستودعات وبيروقراطية فك التجميد", 6.4),
            ]
            for idx, (f_text, t_start) in enumerate(frustrations):
                if rel_t >= t_start:
                    p_f = clamp01((rel_t - t_start) / 0.35)
                    dy = (1.0 - ease_out_cubic(p_f)) * -15
                    draw.ellipse([cx0 + 50, cy0 + 290 + idx * 85 + 8, cx0 + 72, cy0 + 290 + idx * 85 + 30], fill=(239, 68, 68))
                    draw.text((cx0 + 90, cy0 + 290 + idx * 85 + dy), shape_ar(f_text), font=self.font_sub, fill=(255, 255, 255))

        # Transition Hook to Odoo 20 (t > 8.5s)
        if rel_t > 8.5:
            p_trans = clamp01((rel_t - 8.5) / 0.40)
            st_tr = shape_ar("🚀 في Odoo 20: المعادلة تغيّرت بالكامل!")
            tb_tr = draw.textbbox((0, 0), st_tr, font=self.font_title)
            tx = 540 - (tb_tr[0] + tb_tr[2])//2
            ty = 1200
            draw.text((tx + 3, ty + 3), st_tr, font=self.font_title, fill=(0, 0, 0))
            draw.text((tx, ty), st_tr, font=self.font_title, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 1: The Solution - Mark as Fully Invoiced (11.96s -> 27.14s)
    # =========================================================================
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "THE ODOO 20 SOLUTION", "قفل الفوترة..", "والبيع مستمر! 🔒", rel_t)
        
        # Vertical Odoo 20 Document Container
        p_c = clamp01(rel_t / 0.45)
        s_c = smooth_spring(p_c, c1=0.8)
        cw, ch = 920, int(860 * s_c)
        cx0, cy0 = 540 - cw // 2, 430
        
        draw.rounded_rectangle([cx0 + 6, cy0 + 10, cx0 + cw + 6, cy0 + ch + 10], radius=28, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=28, fill=(35, 22, 38), outline=(113, 75, 103), width=2)
        
        if s_c > 0.7:
            # Document Header Banner
            draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + 110], radius=28, fill=(48, 28, 52))
            draw.rectangle([cx0, cy0 + 50, cx0 + cw, cy0 + 110], fill=(48, 28, 52))
            draw.text((cx0 + 40, cy0 + 36), shape_ar("Odoo 20 • أمر بيع رقم SO-0042"), font=self.font_card, fill=(255, 255, 255))
            
            # 1. Feature Action: Mark as Fully Invoiced Button & Padlock Stamp
            p_lock = clamp01((rel_t - 1.8) / 0.40)
            if p_lock > 0.05:
                sl = smooth_spring(p_lock, c1=0.8)
                lw, lh = int((cw - 80) * sl), int(130 * sl)
                lx, ly = 540 - lw // 2, cy0 + 140
                draw.rounded_rectangle([lx + 4, ly + 6, lx + lw + 4, ly + lh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=20, fill=(220, 38, 38), outline=(254, 202, 202), width=3)
                if sl > 0.7:
                    draw.text((lx + 30, ly + 24), shape_ar("🔒 ميزة قفل الفوترة (Mark as Fully Invoiced)"), font=self.font_card, fill=(255, 255, 255))
                    draw.text((lx + 30, ly + 78), shape_ar("حجب زر إنشاء الفاتورة وإيقاف الدورة المحاسبية فوراً"), font=self.font_body, fill=(254, 202, 202))

            # 2. Highlighting Order Lines Remaining 100% Editable
            p_lines = clamp01((rel_t - 5.5) / 0.40)
            if p_lines > 0.05:
                sln = smooth_spring(p_lines, c1=0.8)
                lw, lh = int((cw - 80) * sln), int(260 * sln)
                lx, ly = 540 - lw // 2, cy0 + 310
                draw.rounded_rectangle([lx + 4, ly + 6, lx + lw + 4, ly + lh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=20, fill=(24, 16, 26), outline=(16, 185, 129), width=3)
                if sln > 0.7:
                    draw.text((lx + 30, ly + 24), shape_ar("✏️ بنود وكميات البيع متاحة للتعديل بحرية كاملة"), font=self.font_card, fill=(16, 185, 129))
                    # Sample editable row
                    draw.text((lx + 30, ly + 90), shape_ar("بند 1: استشارات معمارية وتطوير سحابي Odoo 20"), font=self.font_sub, fill=(255, 255, 255))
                    draw.text((lx + 30, ly + 145), shape_ar("الكمية: 2 (مفتوحة للتعديل) | السعر: 4,500 $"), font=self.font_body, fill=(250, 204, 21))
                    draw.text((lx + 30, ly + 200), shape_ar("✔ بدون تجميد أمر البيع أو تعطيل المستودعات"), font=self.font_body, fill=(167, 243, 208))

            # 3. Reopen Invoicing Action Button (t > 9.5s)
            p_reopen = clamp01((rel_t - 9.5) / 0.40)
            if p_reopen > 0.05:
                sr = smooth_spring(p_reopen, c1=0.8)
                rw, rh = int((cw - 80) * sr), int(100 * sr)
                rx, ry = 540 - rw // 2, cy0 + 610
                draw.rounded_rectangle([rx + 4, ry + 6, rx + rw + 4, ry + rh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([rx, ry, rx + rw, ry + rh], radius=20, fill=(45, 28, 48), outline=(0, 160, 157), width=2)
                if sr > 0.7:
                    draw.text((rx + 30, ry + 20), shape_ar("⚡ زر إعادة فتح الفوترة (Reopen Invoicing)"), font=self.font_card, fill=(0, 160, 157))
                    draw.text((rx + 30, ry + 62), shape_ar("إعادة إتاحة الفوترة في أي لحظة بنقرة واحدة"), font=self.font_body, fill=(209, 213, 219))

        # Bottom Takeaway
        st_bot = shape_ar("🛡️ حوكمة مالية صارمة.. دون تجميد أمر البيع أو التسليم!")
        tb_bot = draw.textbbox((0, 0), st_bot, font=self.font_sub)
        draw.text((540 - (tb_bot[0] + tb_bot[2])//2, 1370), st_bot, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 2: Business & Operational Impact (27.14s -> 39.37s)
    # =========================================================================
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "BUSINESS & FINANCIAL IMPACT", "حوكمة للحسابات..", "ومرونة للمبيعات! ⚖️", rel_t)
        
        # Dual Balanced Cards
        card_w, card_h = 920, 360
        
        # 1. Accounts Card (Emerald Green)
        c1_x, c1_y = 60, 440
        draw.rounded_rectangle([c1_x + 6, c1_y + 10, c1_x + card_w + 6, c1_y + card_h + 10], radius=26, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([c1_x, c1_y, c1_x + card_w, c1_y + card_h], radius=26, fill=(24, 16, 26), outline=(16, 185, 129), width=3)
        
        draw.text((c1_x + 40, c1_y + 30), shape_ar("🛡️ أمان مالي كامل لفريق المحاسبة والمالية"), font=self.font_title, fill=(16, 185, 129))
        acc_points = [
            "منع أخطاء إنشاء الفواتير المكررة بنسبة 100%",
            "حوكمة دورة حياة الفوترة دون تعقيدات برمجية",
            "مطابقة الدفاتر المحاسبية بدقة متناهية"
        ]
        for idx, pt in enumerate(acc_points):
            iy = c1_y + 115 + idx * 75
            draw.ellipse([c1_x + 40, iy + 6, c1_x + 62, iy + 28], fill=(16, 185, 129))
            draw.text((c1_x + 80, iy), shape_ar(pt), font=self.font_sub, fill=(255, 255, 255))

        # 2. Sales & Warehouse Card (Odoo Purple & Gold)
        if rel_t > 3.5:
            c2_x, c2_y = 60, 850
            draw.rounded_rectangle([c2_x + 6, c2_y + 10, c2_x + card_w + 6, c2_y + card_h + 10], radius=26, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([c2_x, c2_y, c2_x + card_w, c2_y + card_h], radius=26, fill=(35, 22, 38), outline=(250, 204, 21), width=3)
            
            draw.text((c2_x + 40, c2_y + 30), shape_ar("📦 مرونة تامة لفرق المبيعات والمستودعات"), font=self.font_title, fill=(250, 204, 21))
            ops_points = [
                "استمرار تعديل الكميات وبنود التسليم بحرية تامة",
                "إلغاء الحاجة لفك تجميد الأوامر أو طلب صلاحيات معقدة",
                "زر إعادة فتح الفوترة Reopen Invoicing متاح بلحظة"
            ]
            for idx, pt in enumerate(ops_points):
                iy = c2_y + 115 + idx * 75
                draw.ellipse([c2_x + 40, iy + 6, c2_x + 62, iy + 28], fill=(250, 204, 21))
                draw.text((c2_x + 80, iy), shape_ar(pt), font=self.font_sub, fill=(255, 255, 255))

        if rel_t > 7.5:
            st_f = shape_ar("✨ فصل الحوكمة المالية عن العمليات التشغيلية!")
            tb_f = draw.textbbox((0, 0), st_f, font=self.font_title)
            draw.text((540 - (tb_f[0] + tb_f[2])//2, 1310), st_f, font=self.font_title, fill=(0, 160, 157))

    # =========================================================================
    # SCENE 3: Outro & VIP CTA (39.37s -> 48.69s)
    # =========================================================================
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_header(draw, "READY FOR ODOO 20", "جاهز لترقية نظامك؟", "استعد لـ Odoo 20 🤝", rel_t)
        
        # VIP Business Card
        c_w, c_h = 920, 740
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
            py = c_y + 245 + p_idx * 75
            draw.ellipse([c_x + 40, py + 8, c_x + 60, py + 28], fill=(250, 204, 21))
            draw.text((c_x + 75, py + 2), shape_ar(p_text), font=self.font_sub, fill=(255, 255, 255))

        # CTA 1: Contact Button
        b1_w, b1_h = c_w - 80, 84
        b1_x, b1_y = c_x + 40, c_y + 500
        draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=22, fill=(113, 75, 103), outline=(250, 204, 21), width=2)
        st_b1 = shape_ar("📩 تواصل معنا للاستشارات والترقية")
        tb_b1 = draw.textbbox((0, 0), st_b1, font=self.font_title)
        draw.text((c_x + c_w//2 - (tb_b1[0] + tb_b1[2])//2, b1_y + 20), st_b1, font=self.font_title, fill=(255, 255, 255))

        # CTA 2: Comments
        b2_w, b2_h = c_w - 80, 80
        b2_x, b2_y = c_x + 40, c_y + 610
        draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=22, fill=(250, 204, 21))
        st_b2 = shape_ar("💬 شاركنا رأيك بالميزة في التعليقات")
        tb_b2 = draw.textbbox((0, 0), st_b2, font=self.font_title)
        draw.text((c_x + c_w//2 - (tb_b2[0] + tb_b2[2])//2, b2_y + 18), st_b2, font=self.font_title, fill=(18, 12, 22))

        if rel_t > 5.0:
            st_f = shape_ar("Odoo 20 Roadmap • Enterprise Ready ⭐")
            tb_f = draw.textbbox((0, 0), st_f, font=self.font_sub)
            draw.text((540 - (tb_f[0] + tb_f[2])//2, 1260), st_f, font=self.font_sub, fill=(0, 160, 157))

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
        else:
            self.render_scene_3(im, draw, rel_t, dur)
            
        return im

def load_wav_mono_f32(path: Path, target_sr: int = 44100) -> np.ndarray:
    conv_temp = REEL_DIR / f"temp_{path.stem}.wav"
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

async def build_lock_invoicing_video():
    print("🚀 Initializing Dedicated Lock Invoicing Reel Video Build...")
    final_output = OUTPUT_DIR / "odoo20_lock_invoicing_reel.mp4"
    
    with open(REEL_DIR / "timings.json", "r", encoding="utf-8") as f:
        scenes_def = json.load(f)
        
    total_duration = scenes_def[-1]["end"]
    print(f"[*] Total Reel Duration: {total_duration:.2f} seconds.")
    
    master_voice_wav = REEL_DIR / "master_voice.wav"
    
    print("🎬 Rendering clean vertical motion graphics frames...")
    engine = LockInvoicingEngine()
    total_frames = int(total_duration * engine.fps)
    raw_video = REEL_DIR / "raw_lock_invoicing.mp4"
    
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
    print("🔊 Engineering synchronized audio design (Chimes, Thuds, Whooshes)...")
    sr = 44100
    voice_track = load_wav_mono_f32(master_voice_wav, sr)
    total_len = len(voice_track)
    mixed_audio = voice_track.copy()
    
    # Lo-Fi Ambient BGM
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
    click = SFX_DIR / "click.wav"
    
    s0 = scenes_def[0]["start"]
    s1 = scenes_def[1]["start"]
    s2 = scenes_def[2]["start"]
    s3 = scenes_def[3]["start"]
    
    sfx_events = [
        # Scene 0 (Hook)
        (stamp_thud, s0 + 0.40, 0.22),
        (paper_slide, s0 + 2.80, 0.18),
        (paper_slide, s0 + 4.60, 0.18),
        (paper_slide, s0 + 6.40, 0.18),
        (whoosh, s0 + 8.50, 0.24),
        
        # Scene 1 (Feature Solution)
        (whoosh, s1 - 0.15, 0.22),
        (paper_slide, s1 + 0.40, 0.18),
        (click, s1 + 1.80, 0.22),
        (stamp_thud, s1 + 2.00, 0.25),     # Lock stamps
        (warm_chime, s1 + 5.50, 0.22),     # Editable lines chime
        (click, s1 + 9.50, 0.20),          # Reopen button
        
        # Scene 2 (Business Impact)
        (whoosh, s2 - 0.15, 0.22),
        (paper_slide, s2 + 0.40, 0.18),
        (warm_chime, s2 + 2.00, 0.22),
        (paper_slide, s2 + 3.50, 0.18),
        (warm_chime, s2 + 7.50, 0.24),
        
        # Scene 3 (Outro CTA)
        (whoosh, s3 - 0.15, 0.22),
        (paper_slide, s3 + 0.40, 0.18),
        (warm_chime, s3 + 3.50, 0.22),
        (warm_chime, s3 + 5.00, 0.24),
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
        
    final_soundtrack = REEL_DIR / "final_lock_invoicing_soundtrack.wav"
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
    print(f"\n🎉 SUCCESS! Dedicated Lock Invoicing Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    asyncio.run(build_lock_invoicing_video())
