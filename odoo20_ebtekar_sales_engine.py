# -*- coding: utf-8 -*-
"""
High-End Explainer Motion Graphics Engine: Odoo 20 Sales Features
Inspired by 'Ebtekar Media' commercial explainer style
Tailored for Eng. Younis | Incorporating Real Odoo 20 4K Screenshots
Aesthetic: Rich Commercial Tech Explainer, Accessible to Everyone, Authentic Odoo 20 UI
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
CROPS_DIR = PROJECT_DIR / "screenshots" / "crops"
SCREENSHOTS_DIR = PROJECT_DIR / "screenshots"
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

def smooth_spring(x: float, c1: float = 0.8) -> float:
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

class EbtekarOdooSalesEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Load Typography
        ibm_path = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        self.font_hero = ImageFont.truetype(ibm_path, 66)
        self.font_title = ImageFont.truetype(ibm_path, 52)
        self.font_card_title = ImageFont.truetype(ibm_path, 42)
        self.font_badge = ImageFont.truetype(ibm_path, 28)
        self.font_pill = ImageFont.truetype(ibm_path, 26)
        self.font_sub = ImageFont.truetype(ibm_path, 24)
        self.font_sticker = ImageFont.truetype(ibm_path, 30)
        self.font_small = ImageFont.truetype(ibm_path, 20)
        
        # Create Rich Explainer Gradient Background (Deep Odoo Plum to Midnight Violet)
        self.bg_image = self._generate_rich_gradient_bg()
        
        # Load Real Screenshots
        self.img_so_sheet = Image.open(CROPS_DIR / "odoo_sales_order_sheet.png").convert("RGBA")
        self.img_action_bar = Image.open(CROPS_DIR / "odoo_action_and_status_bar.png").convert("RGBA")
        self.img_lines_table = Image.open(CROPS_DIR / "odoo_order_lines_table.png").convert("RGBA")
        self.img_list_view = Image.open(CROPS_DIR / "odoo_sales_orders_list_crop.png").convert("RGBA")
        self.img_dashboard = Image.open(SCREENSHOTS_DIR / "01_dashboard.png").convert("RGBA")

    def _generate_rich_gradient_bg(self) -> Image.Image:
        """Generates a rich, commercial dark plum gradient background with soft ambient lighting."""
        w, h = self.width, self.height
        im = Image.new("RGBA", (w, h), (18, 12, 22, 255))
        draw = ImageDraw.Draw(im)
        
        # Smooth vertical gradient (Dark Plum #241424 to Midnight Violet #110B13)
        top_color = np.array([36, 20, 36], dtype=float)
        bot_color = np.array([16, 10, 18], dtype=float)
        for y in range(h):
            ratio = y / h
            c = (top_color * (1.0 - ratio) + bot_color * ratio).astype(int)
            draw.line([(0, y), (w, y)], fill=tuple(c) + (255,))
            
        # Add subtle ambient radial glow (Odoo Purple & Cyan accents)
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        # Top-center purple ambient
        gdraw.ellipse([200, 100, 880, 780], fill=(113, 75, 103, 35))
        # Bottom-center subtle teal ambient
        gdraw.ellipse([140, 1200, 940, 1800], fill=(0, 160, 157, 25))
        glow = glow.filter(ImageFilter.GaussianBlur(120))
        
        return Image.alpha_composite(im, glow)

    # --- Drawing Primitives ---
    def draw_top_badge(self, draw: ImageDraw.Draw, text: str = "ODOO 20 • SALES SYSTEM"):
        cx, cy = 540, 140
        pw, ph = 480, 56
        draw.rounded_rectangle([cx - pw//2, cy - ph//2, cx + pw//2, cy + ph//2], radius=28, fill=(35, 23, 38), outline=(78, 52, 72), width=2)
        # Glowing Dot
        draw.ellipse([cx - pw//2 + 24, cy - 6, cx - pw//2 + 36, cy + 6], fill=(250, 204, 21))
        st = shape_ar(text)
        tb = draw.textbbox((0, 0), st, font=self.font_pill)
        draw.text((cx - (tb[0] + tb[2])//2 + 10, cy - (tb[1] + tb[3])//2), st, font=self.font_pill, fill=(229, 231, 235))

    def draw_hero_headline(self, draw: ImageDraw.Draw, line1: str, line2_highlight: str, rel_t: float, offset_y: float = 0.0):
        # Line 1 (White bold text)
        p1 = clamp01(rel_t / 0.45)
        dy1 = (1.0 - ease_out_cubic(p1)) * -30
        st1 = shape_ar(line1)
        tb1 = draw.textbbox((0, 0), st1, font=self.font_hero)
        draw.text((540 - (tb1[0] + tb1[2])//2, 280 + dy1 + offset_y), st1, font=self.font_hero, fill=(255, 255, 255))
        
        # Line 2 (Glowing Gold/Yellow Highlight Pill)
        p2 = clamp01((rel_t - 0.20) / 0.45)
        if p2 > 0.05:
            s2 = smooth_spring(p2, c1=0.8)
            st2 = shape_ar(line2_highlight)
            tb2 = draw.textbbox((0, 0), st2, font=self.font_hero)
            tw = tb2[2] - tb2[0]
            th = tb2[3] - tb2[1]
            bw = int((tw + 60) * s2)
            bh = int((th + 24) * s2)
            bx0 = 540 - bw // 2
            by0 = int(405 + offset_y) - bh // 2
            draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=int(18 * s2), fill=(250, 204, 21))
            draw.text((540 - (tb2[0] + tb2[2])//2, int(405 + offset_y) - (tb2[1] + tb2[3])//2), st2, font=self.font_hero, fill=(18, 12, 22))

    def draw_floating_device_frame(self, im: Image.Image, screenshot: Image.Image, cx: int, cy: int, target_w: int, scale: float = 1.0, title: str = "Odoo 20 • Sales Enterprise"):
        if scale <= 0.05:
            return
        # Calculate scaled dimensions
        aspect = screenshot.height / screenshot.width
        fw = int(target_w * scale)
        fh = int(fw * aspect)
        bar_h = int(52 * scale)
        total_h = fh + bar_h
        
        # Device Container
        x0 = cx - fw // 2
        y0 = cy - total_h // 2
        
        dev = Image.new("RGBA", (fw + 40, total_h + 40), (0, 0, 0, 0))
        ddraw = ImageDraw.Draw(dev)
        
        # Luxury Multi-Layer Drop Shadow
        ddraw.rounded_rectangle([20, 26, fw + 20, total_h + 26], radius=24, fill=(0, 0, 0, 140))
        # Frame Body
        ddraw.rounded_rectangle([14, 14, fw + 14, total_h + 14], radius=24, fill=(30, 20, 32), outline=(90, 60, 85), width=3)
        
        # Mac Title bar
        if bar_h > 12:
            ddraw.rounded_rectangle([14, 14, fw + 14, 14 + bar_h], radius=24, fill=(45, 30, 48))
            ddraw.rectangle([14, 14 + bar_h - 14, fw + 14, 14 + bar_h], fill=(45, 30, 48))
            # Mac traffic lights
            ddraw.ellipse([28, 22, 40, 34], fill=(239, 68, 68))
            ddraw.ellipse([46, 22, 58, 34], fill=(245, 158, 11))
            ddraw.ellipse([64, 22, 76, 34], fill=(34, 197, 94))
            if scale > 0.6:
                ddraw.text((94, 20), title, font=self.font_small, fill=(180, 160, 185))
                
        # Resize Screenshot & Paste
        resized_shot = screenshot.resize((fw, fh), Image.LANCZOS)
        dev.paste(resized_shot, (14, 14 + bar_h), resized_shot if resized_shot.mode == "RGBA" else None)
        
        im.alpha_composite(dev, (x0 - 14, y0 - 14))

    def draw_floating_callout(self, draw: ImageDraw.Draw, text: str, cx: int, cy: int, 
                              scale: float = 1.0, bg=(113, 75, 103), fg=(255, 255, 255), border=(250, 204, 21)):
        if scale <= 0.05:
            return
        st = shape_ar(text)
        tb = draw.textbbox((0, 0), st, font=self.font_pill)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        bw = int((tw + 56) * scale)
        bh = int((th + 30) * scale)
        bx0 = cx - bw // 2
        by0 = cy - bh // 2
        
        draw.rounded_rectangle([bx0 + 4, by0 + 8, bx0 + bw + 4, by0 + bh + 8], radius=20, fill=(0, 0, 0, 120))
        draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=20, fill=bg, outline=border, width=2)
        draw.text((cx - (tb[0] + tb[2])//2, cy - (tb[1] + tb[3])//2), st, font=self.font_pill, fill=fg)

    # =========================================================================
    # SCENE 0: Hook - The Odoo 20 Sales Revolution (0 -> 8.96s)
    # =========================================================================
    def render_scene_0(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_top_badge(draw, "ODOO 20 • SALES REVOLUTION")
        self.draw_hero_headline(draw, "ثورة المبيعات في", "Odoo 20 وصلت! 🚀", rel_t)
        
        # 1. Real Odoo 20 Dashboard floating in background
        p_bg = clamp01((rel_t - 0.40) / 0.50)
        s_bg = smooth_spring(p_bg, c1=0.8)
        # Subtle float
        fy = float_offset(rel_t, amp=3.0, freq=1.0) if rel_t > 0.9 else 0.0
        self.draw_floating_device_frame(im, self.img_dashboard, 540, int(960 + fy), target_w=940, scale=s_bg, title="odoo20.runbot.com • Sales Dashboard")
        
        # 2. Glowing Central Odoo 20 Logo Badge popping over it
        p_logo = clamp01((rel_t - 1.20) / 0.50)
        if p_logo > 0.05:
            s_logo = smooth_spring(p_logo, c1=0.8)
            bw, bh = int(380 * s_logo), int(120 * s_logo)
            bx0 = 540 - bw // 2
            by0 = 930 - bh // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 10, bx0 + bw + 6, by0 + bh + 10], radius=28, fill=(0, 0, 0, 150))
            draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=28, fill=(113, 75, 103), outline=(250, 204, 21), width=3)
            if s_logo > 0.7:
                st = shape_ar("Odoo 20 SALES")
                tb = draw.textbbox((0, 0), st, font=self.font_title)
                draw.text((540 - (tb[0] + tb[2])//2, 930 - (tb[1] + tb[3])//2), st, font=self.font_title, fill=(255, 255, 255))

        # 3. Floating 3D Feature Pills emerging sequentially
        pills = [
            ("🔒 قفل الفوترة الذكي", 2.60, 540, 1280),
            ("⚡ عروض أسعار بدون منتج", 3.80, 540, 1370),
            ("💰 هوامش تفاعلية وعمولات كاش", 5.00, 540, 1460),
        ]
        for text, t_start, px, py in pills:
            if rel_t >= t_start:
                p_p = clamp01((rel_t - t_start) / 0.40)
                self.draw_floating_callout(draw, text, px, py, scale=smooth_spring(p_p, c1=0.8), bg=(35, 22, 38), fg=(250, 204, 21), border=(113, 75, 103))

        # Bottom Explainer Tag
        if rel_t > 6.5:
            p_stk = clamp01((rel_t - 6.5) / 0.40)
            self.draw_floating_callout(draw, "✨ ميزات كنا نبرمجها مخصصة.. مدمجة الآن بالنظام!", 540, 1640, scale=smooth_spring(p_stk, c1=0.9), bg=(250, 204, 21), fg=(18, 12, 22), border=(255, 255, 255))

    # =========================================================================
    # SCENE 1: Mark as Fully Invoiced / Lock Invoicing (8.96s -> 19.05s)
    # =========================================================================
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_top_badge(draw, "1. FINANCIAL GOVERNANCE • حوكمة الفوترة")
        self.draw_hero_headline(draw, "الفوترة انقفلت؟", "البيع مستمر! 🔒", rel_t)
        
        # 1. Real Odoo Sales Order Sheet dropping into view
        p_sheet = clamp01(rel_t / 0.50)
        s_sheet = smooth_spring(p_sheet, c1=0.8)
        fy = float_offset(rel_t, amp=3.0, freq=1.0) if rel_t > 0.9 else 0.0
        self.draw_floating_device_frame(im, self.img_so_sheet, 540, int(980 + fy), target_w=950, scale=s_sheet, title="Odoo 20 • S00042 • شركة النماء")
        
        # 2. Zoom Callout on Action Bar with Animated Padlock
        p_lock = clamp01((rel_t - 2.2) / 0.45)
        if p_lock > 0.05:
            s_lock = smooth_spring(p_lock, c1=0.8)
            cx, cy = 540, 780
            # Red Shield / Padlock Pill: "Close Invoicing / Mark Fully Invoiced"
            bw, bh = int(580 * s_lock), int(90 * s_lock)
            bx0, by0 = cx - bw // 2, cy - bh // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + bw + 6, by0 + bh + 8], radius=24, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=24, fill=(220, 38, 38), outline=(254, 202, 202), width=3)
            if s_lock > 0.7:
                st = shape_ar("🔒 قفل الفوترة (Mark Fully Invoiced)")
                tb = draw.textbbox((0, 0), st, font=self.font_card_title)
                draw.text((cx - (tb[0] + tb[2])//2, cy - (tb[1] + tb[3])//2), st, font=self.font_card_title, fill=(255, 255, 255))

        # 3. Green Highlight Callout: "البنود قابلة للتعديل بحرية!"
        p_edit = clamp01((rel_t - 5.0) / 0.45)
        if p_edit > 0.05:
            s_edit = smooth_spring(p_edit, c1=0.8)
            cx, cy = 540, 1340
            bw, bh = int(720 * s_edit), int(90 * s_edit)
            bx0, by0 = cx - bw // 2, cy - bh // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + bw + 6, by0 + bh + 8], radius=24, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=24, fill=(16, 185, 129), outline=(209, 250, 229), width=3)
            if s_edit > 0.7:
                st = shape_ar("✔ تعديل الكميات والبنود متاح دون تجميد البيع")
                tb = draw.textbbox((0, 0), st, font=self.font_pill)
                draw.text((cx - (tb[0] + tb[2])//2, cy - (tb[1] + tb[3])//2), st, font=self.font_pill, fill=(255, 255, 255))

        # Bottom Explainer Note
        if rel_t > 7.2:
            p_note = clamp01((rel_t - 7.2) / 0.40)
            self.draw_floating_callout(draw, "🛡️ حماية الحسابات من الفوترة المكررة دون تعطيل المستودعات", 540, 1580, scale=smooth_spring(p_note, c1=0.9), bg=(35, 22, 38), fg=(250, 204, 21), border=(113, 75, 103))

    # =========================================================================
    # SCENE 2: Modular Quotations & No Product Needed (19.05s -> 30.70s)
    # =========================================================================
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_top_badge(draw, "2. FAST QUOTATIONS • عروض الأسعار الذكية")
        self.draw_hero_headline(draw, "عروض أسعار فورية:", "بدون كود منتج! ⚡", rel_t)
        
        # 1. Real Order Lines Table Screenshot
        p_lines = clamp01(rel_t / 0.50)
        s_lines = smooth_spring(p_lines, c1=0.8)
        fy = float_offset(rel_t, amp=3.0, freq=1.0) if rel_t > 0.9 else 0.0
        self.draw_floating_device_frame(im, self.img_lines_table, 540, int(860 + fy), target_w=960, scale=s_lines, title="Odoo 20 • Order Lines / بنود البيع")
        
        # 2. Dynamic Highlighter Box showing Description-Only Line
        p_box = clamp01((rel_t - 1.8) / 0.45)
        if p_box > 0.05:
            s_box = smooth_spring(p_box, c1=0.8)
            cx, cy = 540, 1180
            bw, bh = int(820 * s_box), int(140 * s_box)
            bx0, by0 = cx - bw // 2, cy - bh // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + bw + 6, by0 + bh + 8], radius=24, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=24, fill=(35, 22, 38), outline=(250, 204, 21), width=3)
            if s_box > 0.7:
                st1 = shape_ar("⚡ بند بيع بالوصف المباشر (خدمات استشارية وعاجلة)")
                st2 = shape_ar("كود المنتج: [غير مطلوب] | السعر: 3,500 $")
                tb1 = draw.textbbox((0, 0), st1, font=self.font_pill)
                tb2 = draw.textbbox((0, 0), st2, font=self.font_sub)
                draw.text((cx - (tb1[0] + tb1[2])//2, cy - 35), st1, font=self.font_pill, fill=(250, 204, 21))
                draw.text((cx - (tb2[0] + tb2[2])//2, cy + 12), st2, font=self.font_sub, fill=(229, 231, 235))

        # 3. Two Side-by-Side Value Callouts (Templates + Images)
        p_t1 = clamp01((rel_t - 4.5) / 0.40)
        if p_t1 > 0.05:
            self.draw_floating_callout(draw, "📑 قوالب أقسام مستقلة (Modular Sections)", 540, 1380, scale=smooth_spring(p_t1, c1=0.8), bg=(113, 75, 103), fg=(255, 255, 255), border=(250, 204, 21))
            
        p_t2 = clamp01((rel_t - 7.0) / 0.40)
        if p_t2 > 0.05:
            self.draw_floating_callout(draw, "🖼️ إظهار صور المنتجات تلقائياً بالطباعة والـ Portal", 540, 1490, scale=smooth_spring(p_t2, c1=0.8), bg=(0, 160, 157), fg=(255, 255, 255), border=(250, 204, 21))

        if rel_t > 9.0:
            p_stk = clamp01((rel_t - 9.0) / 0.40)
            self.draw_floating_callout(draw, "⏱️ وفر 60% من وقت تجهيز وإرسال عروض الأسعار", 540, 1640, scale=smooth_spring(p_stk, c1=0.9), bg=(250, 204, 21), fg=(18, 12, 22), border=(255, 255, 255))

    # =========================================================================
    # SCENE 3: Dynamic Margins & Paid Commissions (30.70s -> 43.67s)
    # =========================================================================
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_top_badge(draw, "3. PRICING & COMMISSIONS • التسعير والعمولات")
        self.draw_hero_headline(draw, "التسعير الذكي:", "اربح بالملّي.. والعمولة كاش! 💰", rel_t)
        
        # 1. Interactive Margin Slider Card (Top Half)
        p_c1 = clamp01(rel_t / 0.50)
        if p_c1 > 0.05:
            s_c1 = smooth_spring(p_c1, c1=0.8)
            cx, cy, cw, ch = 540, 780, 920, int(340 * s_c1)
            bx0, by0 = cx - cw // 2, cy - ch // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + cw + 6, by0 + ch + 8], radius=24, fill=(0, 0, 0, 150))
            draw.rounded_rectangle([bx0, by0, bx0 + cw, by0 + ch], radius=24, fill=(35, 22, 38), outline=(113, 75, 103), width=2)
            if s_c1 > 0.7:
                st_title = shape_ar("📊 هوامش الربح التفاعلية على مستوى السطر")
                draw.text((bx0 + 40, by0 + 30), st_title, font=self.font_card_title, fill=(250, 204, 21))
                
                # Dynamic slider animation: margin slides from 15% to 35%
                p_s = clamp01((rel_t - 1.2) / 3.0)
                margin_val = int(15 + p_s * 20)
                unit_price = int(500 / (1.0 - (margin_val / 100.0)))
                
                # Slider Bar
                sx, sy, sw, sh = bx0 + 40, by0 + 120, cw - 80, 22
                draw.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=11, fill=(55, 35, 60))
                fw = int(sw * (margin_val / 40.0))
                draw.rounded_rectangle([sx, sy, sx + fw, sy + sh], radius=11, fill=(250, 204, 21))
                draw.ellipse([sx + fw - 16, sy - 8, sx + fw + 20, sy + 30], fill=(255, 255, 255), outline=(250, 204, 21), width=4)
                
                # Data values
                draw.text((bx0 + 40, by0 + 175), shape_ar(f"التكلفة: 500 $"), font=self.font_sub, fill=(209, 213, 219))
                draw.text((bx0 + 280, by0 + 175), shape_ar(f"الهامش: {margin_val}%"), font=self.font_card_title, fill=(250, 204, 21))
                draw.text((bx0 + 560, by0 + 175), shape_ar(f"سعر البيع الآلي: {unit_price} $ ⚡"), font=self.font_card_title, fill=(16, 185, 129))
                draw.text((bx0 + 40, by0 + 260), shape_ar("✔ يتحدث سعر البيع لحظياً بمجرد إدخال نسبة أو قيمة الهامش"), font=self.font_small, fill=(209, 213, 219))

        # 2. Cash Paid Commissions Box (Bottom Half)
        p_c2 = clamp01((rel_t - 4.5) / 0.50)
        if p_c2 > 0.05:
            s_c2 = smooth_spring(p_c2, c1=0.8)
            cx, cy, cw, ch = 540, 1220, 920, int(420 * s_c2)
            bx0, by0 = cx - cw // 2, cy - ch // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + cw + 6, by0 + ch + 8], radius=24, fill=(0, 0, 0, 150))
            draw.rounded_rectangle([bx0, by0, bx0 + cw, by0 + ch], radius=24, fill=(25, 18, 28), outline=(0, 160, 157), width=2)
            if s_c2 > 0.7:
                draw.text((bx0 + 40, by0 + 30), shape_ar("💵 احتساب العمولات على المحصل كاش (Paid Amount)"), font=self.font_card_title, fill=(255, 255, 255))
                
                # Dual Visual Boxes: Invoiced vs Paid
                col_w = (cw - 110) // 2
                # Box 1: On Paper
                bx1 = bx0 + 40
                draw.rounded_rectangle([bx1, by0 + 105, bx1 + col_w, by0 + 295], radius=18, fill=(45, 30, 48))
                draw.text((bx1 + 24, by0 + 125), shape_ar("فاتورة مؤكدة (آجلة)"), font=self.font_sub, fill=(180, 160, 185))
                draw.text((bx1 + 24, by0 + 165), "50,000 $", font=self.font_card_title, fill=(255, 255, 255))
                draw.text((bx1 + 24, by0 + 225), shape_ar("العمولة: 0 $ (معلقة) ⏳"), font=self.font_pill, fill=(239, 68, 68))
                
                # Box 2: Real Cash Paid
                bx2 = bx1 + col_w + 30
                draw.rounded_rectangle([bx2, by0 + 105, bx2 + col_w, by0 + 295], radius=18, fill=(6, 78, 59), outline=(16, 185, 129), width=2)
                draw.text((bx2 + 24, by0 + 125), shape_ar("تحصيل نقدي بالبنك"), font=self.font_sub, fill=(167, 243, 208))
                draw.text((bx2 + 24, by0 + 165), "25,000 $", font=self.font_card_title, fill=(250, 204, 21))
                draw.text((bx2 + 24, by0 + 225), shape_ar("العمولة: 1,250 $ (جاهزة) 💰"), font=self.font_pill, fill=(16, 185, 129))

                draw.text((bx0 + 40, by0 + 340), shape_ar("✔ ربط مكافآت فريق المبيعات بالتدفقات النقدية الداخلة فعلياً"), font=self.font_sub, fill=(229, 231, 235))

        if rel_t > 9.5:
            p_stk = clamp01((rel_t - 9.5) / 0.40)
            self.draw_floating_callout(draw, "🛡️ حماية السيولة النقدية وربط الأرباح بالتحصيل الفعلي", 540, 1580, scale=smooth_spring(p_stk, c1=0.9), bg=(250, 204, 21), fg=(18, 12, 22), border=(255, 255, 255))

    # =========================================================================
    # SCENE 4: Impact on Companies & Developers (43.67s -> 53.81s)
    # =========================================================================
    def render_scene_4(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_top_badge(draw, "4. BUSINESS & ARCHITECTURE • الأثر الشامل")
        self.draw_hero_headline(draw, "الفارق الحقيقي:", "للشركات والمطورين ⚡", rel_t)
        
        # 1. Companies Card (Top)
        p_c1 = clamp01(rel_t / 0.50)
        if p_c1 > 0.05:
            s_c1 = smooth_spring(p_c1, c1=0.8)
            cx, cy, cw, ch = 540, 780, 920, int(380 * s_c1)
            bx0, by0 = cx - cw // 2, cy - ch // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + cw + 6, by0 + ch + 8], radius=24, fill=(0, 0, 0, 150))
            draw.rounded_rectangle([bx0, by0, bx0 + cw, by0 + ch], radius=24, fill=(35, 22, 38), outline=(16, 185, 129), width=2)
            if s_c1 > 0.7:
                draw.text((bx0 + 40, by0 + 30), shape_ar("📈 قيمة كبرى لأصحاب الشركات والمدراء"), font=self.font_card_title, fill=(250, 204, 21))
                items = [
                    "تسريع إغلاق الصفقات وإصدار العروض بدون تأخير تسجيل المنتجات",
                    "حماية السيولة بربط مكافآت المبيعات بالمبالغ المحصلة كاش",
                    "حوكمة مالية صارمة بقفل الفوترة دون تعطيل مستودعات التسليم"
                ]
                for idx, it in enumerate(items):
                    iy = by0 + 110 + idx * 75
                    draw.ellipse([bx0 + 40, iy + 6, bx0 + 62, iy + 28], fill=(16, 185, 129))
                    draw.text((bx0 + 80, iy + 2), shape_ar(it), font=self.font_sub, fill=(255, 255, 255))

        # 2. Developers Card (Bottom)
        p_c2 = clamp01((rel_t - 3.5) / 0.50)
        if p_c2 > 0.05:
            s_c2 = smooth_spring(p_c2, c1=0.8)
            cx, cy, cw, ch = 540, 1220, 920, int(380 * s_c2)
            bx0, by0 = cx - cw // 2, cy - ch // 2
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + cw + 6, by0 + ch + 8], radius=24, fill=(0, 0, 0, 150))
            draw.rounded_rectangle([bx0, by0, bx0 + cw, by0 + ch], radius=24, fill=(25, 18, 28), outline=(0, 160, 157), width=2)
            if s_c2 > 0.7:
                draw.text((bx0 + 40, by0 + 30), shape_ar("💻 للمطورين ومهندسي أنظمة أودو"), font=self.font_card_title, fill=(0, 160, 157))
                dev_items = [
                    "ترقيم أسطر أصيل ومدمج بأوامر البيع (Native Line Numbers)",
                    "تقليل الكود المخصص (Custom Modules) بنسبة تزيد عن 40%",
                    "معمارية حديثة ومستقرة متوافقة 100% مع Odoo 20"
                ]
                for idx, it in enumerate(dev_items):
                    iy = by0 + 110 + idx * 75
                    draw.ellipse([bx0 + 40, iy + 6, bx0 + 62, iy + 28], fill=(0, 160, 157))
                    draw.text((bx0 + 80, iy + 2), shape_ar(it), font=self.font_sub, fill=(255, 255, 255))

        if rel_t > 7.0:
            p_stk = clamp01((rel_t - 7.0) / 0.40)
            self.draw_floating_callout(draw, "🚀 كود مخصص أقل.. واستقرار وتشغيل أسرع!", 540, 1580, scale=smooth_spring(p_stk, c1=0.9), bg=(250, 204, 21), fg=(18, 12, 22), border=(255, 255, 255))

    # =========================================================================
    # SCENE 5: VIP Callout & Action (53.81s -> 65.17s)
    # =========================================================================
    def render_scene_5(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_top_badge(draw, "READY FOR ODOO 20 • استعد للترقية")
        self.draw_hero_headline(draw, "جاهز تطور نظامك إلى", "Odoo 20 ؟ 🤝", rel_t)
        
        # VIP Profile Card
        p_c = clamp01(rel_t / 0.50)
        if p_c > 0.05:
            s_c = smooth_spring(p_c, c1=0.8)
            cx, cy, cw, ch = 540, 980, 920, int(780 * s_c)
            bx0, by0 = cx - cw // 2, cy - ch // 2
            draw.rounded_rectangle([bx0 + 8, by0 + 12, bx0 + cw + 8, by0 + ch + 12], radius=32, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([bx0, by0, bx0 + cw, by0 + ch], radius=32, fill=(35, 22, 38), outline=(113, 75, 103), width=3)
            if s_c > 0.7:
                # Top Header Banner
                draw.rounded_rectangle([bx0, by0, bx0 + cw, by0 + 130], radius=32, fill=(113, 75, 103))
                draw.rectangle([bx0, by0 + 60, bx0 + cw, by0 + 130], fill=(113, 75, 103))
                draw.text((bx0 + 40, by0 + 45), shape_ar("ENG. YOUNIS | مستشار وخبير أودو إنتربرايز"), font=self.font_card_title, fill=(255, 255, 255))
                
                # Subtitle
                draw.text((bx0 + 40, by0 + 170), shape_ar("استشارات معمارية، ترقية أنظمة، وتطوير أودو 20 للمؤسسات"), font=self.font_sub, fill=(229, 231, 235))
                
                # Value Pills
                pills = ["ترقية آمنة إلى Odoo 20", "حوكمة دورة المبيعات والفوترة", "أتمتة العمليات وتقليل الكود"]
                for p_idx, p_text in enumerate(pills):
                    py = by0 + 240 + p_idx * 75
                    draw.rounded_rectangle([bx0 + 40, py, bx0 + cw - 40, py + 56], radius=16, fill=(45, 30, 48), outline=(78, 52, 72), width=2)
                    draw.text((bx0 + 70, py + 12), shape_ar(f"⭐ {p_text}"), font=self.font_pill, fill=(250, 204, 21))

                # CTA 1: Contact
                p_b1 = clamp01((rel_t - 3.5) / 0.40)
                if p_b1 > 0.05:
                    sb1 = smooth_spring(p_b1, c1=0.8)
                    bw, bh = int((cw - 80) * sb1), int(80 * sb1)
                    bx, by = bx0 + 40, by0 + 510
                    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=22, fill=(113, 75, 103), outline=(250, 204, 21), width=2)
                    if sb1 > 0.7:
                        draw.text((bx + 160, by + 20), shape_ar("📩 تواصل معنا للاستشارات والترقية"), font=self.font_card_title, fill=(255, 255, 255))

                # CTA 2: Comments
                p_b2 = clamp01((rel_t - 5.5) / 0.40)
                if p_b2 > 0.05:
                    sb2 = smooth_spring(p_b2, c1=0.8)
                    bw, bh = int((cw - 80) * sb2), int(76 * sb2)
                    bx, by = bx0 + 40, by0 + 620
                    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=22, fill=(250, 204, 21))
                    if sb2 > 0.7:
                        draw.text((bx + 180, by + 18), shape_ar("💬 شاركنا رأيك بالميزات في التعليقات"), font=self.font_card_title, fill=(18, 12, 22))

        if rel_t > 7.5:
            p_stk = clamp01((rel_t - 7.5) / 0.40)
            self.draw_floating_callout(draw, "Odoo 20 Roadmap • Enterprise Ready ⭐", 540, 1560, scale=smooth_spring(p_stk, c1=0.9), bg=(0, 160, 157), fg=(255, 255, 255), border=(250, 204, 21))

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

async def build_ebtekar_sales_reel():
    print("🚀 Initializing Ebtekar-Style Odoo 20 Sales Reel Production...")
    final_output = OUTPUT_DIR / "odoo20_ebtekar_sales_features_reel.mp4"
    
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
    
    # Master voice
    master_voice_wav = PROJECT_DIR / "master_voice.wav"
    
    # Render video
    print("🎬 Rendering dynamic visual frames with Ebtekar commercial motion graphics...")
    engine = EbtekarOdooSalesEngine()
    total_frames = int(total_duration * engine.fps)
    raw_video = PROJECT_DIR / "raw_ebtekar_video.mp4"
    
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
    print("🔊 Engineering synchronized sound design (Pop, Whoosh, Click, Ding)...")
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
        (stamp_thud, s0 + 0.40, 0.22),
        (pop_1, s0 + 1.20, 0.20),
        (pop_2, s0 + 2.60, 0.16),
        (pop_3, s0 + 3.80, 0.16),
        (pop_4, s0 + 5.00, 0.16),
        (stamp_thud, s0 + 6.50, 0.20),
        
        (whoosh, s1 - 0.15, 0.22),
        (paper_slide, s1 + 0.40, 0.18),
        (click, s1 + 2.20, 0.22),
        (warm_chime, s1 + 5.00, 0.22),
        (stamp_thud, s1 + 7.20, 0.20),
        
        (whoosh, s2 - 0.15, 0.22),
        (paper_slide, s2 + 0.40, 0.18),
        (pop_1, s2 + 1.80, 0.18),
        (card_slide_1, s2 + 4.50, 0.16),
        (card_slide_2, s2 + 7.00, 0.16),
        (stamp_thud, s2 + 9.00, 0.20),
        
        (whoosh, s3 - 0.15, 0.22),
        (paper_slide, s3 + 0.40, 0.18),
        (card_slide_1, s3 + 1.50, 0.16),
        (card_slide_2, s3 + 3.00, 0.16),
        (paper_slide, s3 + 4.50, 0.18),
        (ding, s3 + 6.00, 0.24),
        (warm_chime, s3 + 7.50, 0.22),
        (stamp_thud, s3 + 9.50, 0.20),
        
        (whoosh, s4 - 0.15, 0.22),
        (card_slide_1, s4 + 0.40, 0.18),
        (card_slide_2, s4 + 3.50, 0.18),
        (stamp_thud, s4 + 7.00, 0.20),
        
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
        
    final_soundtrack = PROJECT_DIR / "final_ebtekar_soundtrack.wav"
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
    print(f"\n🎉 SUCCESS! Ebtekar-Style Odoo 20 Sales Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    asyncio.run(build_ebtekar_sales_reel())
