# -*- coding: utf-8 -*-
"""
Production Motion Graphics Templates Hub
Adheres strictly to REEL_PRODUCTION_STANDARD.md (Single-Hero, Warm Minimalist, Micro-Foley)
For Eng. Younis - Odoo & AI Motion Graphics Production
"""

import os
import math
from pathlib import Path
from typing import Tuple, List, Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

BASE_DIR = Path(r"D:\motion_graphics_reels")
FONTS_DIR = BASE_DIR / "assets" / "fonts"
ICONS_PNG_DIR = BASE_DIR / "assets" / "icons" / "png"

FONT_IBM = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
FONT_CAIRO = str(FONTS_DIR / "Cairo.ttf")
FONT_TAJAWAL = str(FONTS_DIR / "Tajawal-Bold.ttf")

def shape_ar(text: str) -> str:
    if not text:
        return ""
    try:
        clean = "".join(c for c in text if ord(c) < 0x2000 or (0x0600 <= ord(c) <= 0x06FF) or (0xFB50 <= ord(c) <= 0xFEFF))
        return get_display(arabic_reshaper.reshape(clean))
    except Exception:
        return text

def ease_out_back(x: float, c1: float = 1.70158) -> float:
    x = max(0.0, min(1.0, x))
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - math.pow(1.0 - x, 3)

def ease_in_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4.0 * x * x * x if x < 0.5 else 1.0 - math.pow(-2.0 * x + 2.0, 3) / 2.0

class MotionTemplates:
    def __init__(self, width: int = 1080, height: int = 1920):
        self.w = width
        self.h = height
        
        # Typography hierarchy
        self.font_hero = ImageFont.truetype(FONT_IBM, 70)
        self.font_title = ImageFont.truetype(FONT_IBM, 46)
        self.font_card = ImageFont.truetype(FONT_IBM, 34)
        self.font_sub = ImageFont.truetype(FONT_IBM, 26)
        self.font_small = ImageFont.truetype(FONT_IBM, 20)
        self.font_code = ImageFont.truetype(FONT_CAIRO, 26)
        
        # Color Palette (Standard Warm Minimalist)
        self.c_bg = (247, 244, 238, 255)       # #F7F4EE Warm cream
        self.c_dot = (220, 214, 204, 255)      # #DCD6CC Dot grid
        self.c_text = (30, 35, 42, 255)        # #1E232A Deep slate
        self.c_accent = (200, 75, 49, 255)     # #C84B31 Terracotta
        self.c_green = (16, 185, 129, 255)     # #10B981 Emerald
        self.c_blue = (37, 99, 235, 255)       # #2563EB Tech Blue
        self.c_purple = (113, 75, 103, 255)    # #714B67 Odoo Purple
        self.c_white = (255, 255, 255, 255)
        self.c_border = (228, 222, 214, 255)   # #E4DED6
        
        # Cached background
        self.bg_cache = self._create_dot_grid_bg()

    def _create_dot_grid_bg(self) -> Image.Image:
        bg = Image.new("RGBA", (self.w, self.h), self.c_bg)
        draw = ImageDraw.Draw(bg)
        step = 48
        r = 2
        for x in range(step // 2, self.w, step):
            for y in range(step // 2, self.h, step):
                draw.ellipse([x - r, y - r, x + r, y + r], fill=self.c_dot)
        return bg

    def create_canvas(self) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
        im = self.bg_cache.copy()
        draw = ImageDraw.Draw(im)
        return im, draw

    # -------------------------------------------------------------
    # 1. Hook Headline Renderer (Zero Pill Headers, Negative Space)
    # -------------------------------------------------------------
    def draw_hook_headline(self, draw: ImageDraw.ImageDraw, main_text: str, accent_word: str = "", t: float = 0.0):
        # Upper third placement: y: 280-360
        y_pos = 320
        sparkle_offset = math.sin(t * 3.0) * 5.0
        
        # Vector Asterisk / Sparkle
        self.draw_sparkle(draw, 140, int(y_pos + 10 + sparkle_offset), size=14, color=self.c_accent)
        self.draw_asterisk(draw, 940, int(y_pos - 10 - sparkle_offset), radius=10, color=self.c_accent)
        
        if accent_word and accent_word in main_text:
            parts = main_text.split(accent_word)
            p1 = shape_ar(parts[0])
            acc = shape_ar(accent_word)
            p2 = shape_ar(parts[1]) if len(parts) > 1 else ""
            
            w1 = draw.textlength(p1, font=self.font_hero)
            w_acc = draw.textlength(acc, font=self.font_hero)
            w2 = draw.textlength(p2, font=self.font_hero)
            
            total_w = w1 + w_acc + w2 + 20
            start_x = (self.w - total_w) // 2
            
            # RTL layout rendering
            draw.text((start_x, y_pos), p1, font=self.font_hero, fill=self.c_text)
            draw.text((start_x + w1 + 10, y_pos), acc, font=self.font_hero, fill=self.c_accent)
            if p2:
                draw.text((start_x + w1 + w_acc + 20, y_pos), p2, font=self.font_hero, fill=self.c_text)
        else:
            shaped = shape_ar(main_text)
            tw = draw.textlength(shaped, font=self.font_hero)
            draw.text(((self.w - tw) // 2, y_pos), shaped, font=self.font_hero, fill=self.c_text)

    # -------------------------------------------------------------
    # 2. Template: Hero macOS App Window (Single-Focal Layout)
    # -------------------------------------------------------------
    def draw_hero_mac_window(self, base_im: Image.Image, t_enter: float, 
                             window_title: str,
                             doc_type: str, doc_number: str,
                             btn_text: str,
                             is_clicked: bool = False, click_progress: float = 0.0,
                             result_badge: Optional[Dict[str, str]] = None) -> Image.Image:
        
        progress = ease_out_back(min(1.0, t_enter * 1.5))
        win_w, win_h = 940, 680
        cx, cy = self.w // 2, 880
        
        # Soft Drop Shadow
        shadow = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        y_offset = int((1.0 - progress) * 80)
        curr_y = cy + y_offset
        
        x0, y0 = cx - win_w // 2, curr_y - win_h // 2
        x1, y1 = cx + win_w // 2, curr_y + win_h // 2
        
        sdraw.rounded_rectangle([x0 + 8, y0 + 16, x1 + 8, y1 + 24], radius=28, fill=(0, 0, 0, int(35 * progress)))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=24))
        base_im = Image.alpha_composite(base_im, shadow)
        
        draw = ImageDraw.Draw(base_im)
        # Main Window
        draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=self.c_white, outline=self.c_border, width=2)
        
        # Window Bar
        bar_h = 56
        draw.line([(x0, y0 + bar_h), (x1, y0 + bar_h)], fill=self.c_border, width=1)
        # 3 macOS Controls
        dot_r = 7
        dots = [(x0 + 32, y0 + 28, (255, 95, 86)), (x0 + 54, y0 + 28, (255, 189, 46)), (x0 + 76, y0 + 28, (39, 201, 63))]
        for dx, dy, dc in dots:
            draw.ellipse([dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r], fill=dc)
            
        # Title
        w_title = shape_ar(window_title)
        tw = draw.textlength(w_title, font=self.font_sub)
        draw.text(((self.w - tw) // 2, y0 + 14), w_title, font=self.font_sub, fill=(100, 116, 139))
        
        # Interior: Document Header
        in_y = y0 + bar_h + 36
        draw.text((x0 + 50, in_y), shape_ar(doc_type), font=self.font_title, fill=self.c_text)
        draw.text((x0 + 50, in_y + 60), doc_number, font=self.font_card, fill=(148, 163, 184))
        
        # Status Pill
        pill_w, pill_h = 130, 42
        px1, py0 = x1 - 50, in_y + 10
        px0 = px1 - pill_w
        draw.rounded_rectangle([px0, py0, px1, py0 + pill_h], radius=21, fill=(241, 245, 249))
        st_text = shape_ar("مسودة")
        stw = draw.textlength(st_text, font=self.font_small)
        draw.text((px0 + (pill_w - stw) // 2, py0 + 8), st_text, font=self.font_small, fill=(71, 85, 105))
        
        # Divider
        draw.line([(x0 + 50, in_y + 130), (x1 - 50, in_y + 130)], fill=(241, 245, 249), width=2)
        
        # Action Button
        btn_w, btn_h = 420, 68
        bx0 = cx - btn_w // 2
        by0 = in_y + 180
        
        btn_scale = 0.94 if is_clicked and click_progress < 0.25 else 1.0
        if btn_scale < 1.0:
            bw_sc = int(btn_w * btn_scale)
            bh_sc = int(btn_h * btn_scale)
            bx0 = cx - bw_sc // 2
            by0 = by0 + (btn_h - bh_sc) // 2
            btn_w, btn_h = bw_sc, bh_sc
            
        draw.rounded_rectangle([bx0, by0, bx0 + btn_w, by0 + btn_h], radius=16, fill=self.c_accent)
        bt_text = shape_ar(btn_text)
        btw = draw.textlength(bt_text, font=self.font_card)
        draw.text((bx0 + (btn_w - btw) // 2, by0 + 14), bt_text, font=self.font_card, fill=self.c_white)
        
        # Result Feedback Badge (Spring physics)
        if result_badge and is_clicked:
            res_t = ease_out_back(min(1.0, click_progress * 2.0))
            res_w, res_h = 580, 110
            rx0, ry0 = cx - res_w // 2, in_y + 290 + int((1.0 - res_t) * 40)
            
            # Badge background
            draw.rounded_rectangle([rx0, ry0, rx0 + res_w, ry0 + res_h], radius=20, fill=(240, 253, 244), outline=(187, 247, 208), width=2)
            # Checkmark Icon
            self.draw_checkmark(draw, rx0 + 50, ry0 + 55, size=24, color=self.c_green, width=4)
            # Texts
            t1 = shape_ar(result_badge.get("title", "تم التحليل بنجاح"))
            t2 = shape_ar(result_badge.get("subtitle", "الدقة 99.4% • تم تحديث أودو"))
            draw.text((rx0 + 95, ry0 + 18), t1, font=self.font_card, fill=(20, 83, 45))
            draw.text((rx0 + 95, ry0 + 60), t2, font=self.font_sub, fill=(22, 101, 52))
            
        return base_im

    # -------------------------------------------------------------
    # 3. Vector Cursor & Ripple Physics
    # -------------------------------------------------------------
    def draw_interactive_cursor(self, draw: ImageDraw.ImageDraw, x: int, y: int, clicking: bool = False, click_t: float = 0.0):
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
            a1 = int(220 * max(0.0, 1.0 - click_t))
            a2 = int(120 * max(0.0, 1.0 - click_t))
            draw.ellipse([x - r1, y - r1, x + r1, y + r1], outline=(200, 75, 49, a1), width=3)
            draw.ellipse([x - r2, y - r2, x + r2, y + r2], outline=(200, 75, 49, a2), width=2)
            
        # Drop shadow & fill
        shadow_poly = [(px + 4, py + 5) for px, py in poly]
        draw.polygon(shadow_poly, fill=(0, 0, 0, 40))
        draw.polygon([(px - 1, py) for px, py in poly], fill=self.c_white)
        draw.polygon(poly, fill=(15, 23, 42))

    # -------------------------------------------------------------
    # 4. Kinetic Subtitles (Lower-third y: 1630, Word Highlight Bar)
    # -------------------------------------------------------------
    def draw_kinetic_subtitle(self, draw: ImageDraw.ImageDraw, line_text: str, highlight_word: str = ""):
        y_pos = 1630
        shaped_full = shape_ar(line_text)
        tw = draw.textlength(shaped_full, font=self.font_title)
        start_x = (self.w - tw) // 2
        
        # Word highlight background bar
        if highlight_word and highlight_word in line_text:
            acc_shaped = shape_ar(highlight_word)
            hw = draw.textlength(acc_shaped, font=self.font_title)
            # Find approximate horizontal offset
            bar_pad = 12
            draw.rounded_rectangle([start_x - bar_pad, y_pos + 48, start_x + hw + bar_pad, y_pos + 62], 
                                   radius=4, fill=(187, 247, 208)) # Mint #BBF7D8
            
        draw.text((start_x, y_pos), shaped_full, font=self.font_title, fill=self.c_text)

    # -------------------------------------------------------------
    # Vector Geometry Helpers
    # -------------------------------------------------------------
    def draw_sparkle(self, draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int, color: Tuple[int, int, int, int]):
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

    def draw_asterisk(self, draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: int, color: Tuple[int, int, int, int]):
        for angle in [0, 45, 90, 135]:
            rad = math.radians(angle)
            dx = math.cos(rad) * radius
            dy = math.sin(rad) * radius
            draw.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=color, width=max(2, int(radius * 0.25)))

    def draw_checkmark(self, draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int, color: Tuple[int, int, int, int], width: int = 3):
        pts = [
            (cx - size * 0.45, cy),
            (cx - size * 0.1, cy + size * 0.38),
            (cx + size * 0.5, cy - size * 0.38)
        ]
        draw.line(pts, fill=color, width=width, joint="curve")

    def paste_icon(self, base_im: Image.Image, icon_name: str, x: int, y: int, size: int = 48) -> Image.Image:
        icon_path = ICONS_PNG_DIR / f"{icon_name}.png"
        if icon_path.exists():
            icon = Image.open(icon_path).convert("RGBA")
            icon = icon.resize((size, size), Image.Resampling.LANCZOS)
            base_im.paste(icon, (x, y), icon)
        return base_im

    # -------------------------------------------------------------
    # 5. Template: Modern Code / Terminal Window
    # -------------------------------------------------------------
    def draw_code_terminal(self, base_im: Image.Image, t_enter: float, 
                           file_path: str, code_lines: List[str], 
                           typed_chars: int = 999) -> Image.Image:
        progress = ease_out_back(min(1.0, t_enter * 1.5))
        win_w, win_h = 940, 680
        cx, cy = self.w // 2, 880
        
        # Soft Drop Shadow
        shadow = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        y_offset = int((1.0 - progress) * 80)
        curr_y = cy + y_offset
        x0, y0 = cx - win_w // 2, curr_y - win_h // 2
        x1, y1 = cx + win_w // 2, curr_y + win_h // 2
        
        sdraw.rounded_rectangle([x0 + 8, y0 + 16, x1 + 8, y1 + 24], radius=28, fill=(0, 0, 0, int(45 * progress)))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=24))
        base_im = Image.alpha_composite(base_im, shadow)
        
        draw = ImageDraw.Draw(base_im)
        # Dark Terminal Body (#1E232A Slate)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=(30, 35, 42), outline=(51, 65, 85), width=2)
        
        # Top Bar
        bar_h = 56
        draw.line([(x0, y0 + bar_h), (x1, y0 + bar_h)], fill=(51, 65, 85), width=1)
        dot_r = 7
        dots = [(x0 + 32, y0 + 28, (255, 95, 86)), (x0 + 54, y0 + 28, (255, 189, 46)), (x0 + 76, y0 + 28, (39, 201, 63))]
        for dx, dy, dc in dots:
            draw.ellipse([dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r], fill=dc)
            
        # File Title
        tw = draw.textlength(file_path, font=self.font_code)
        draw.text(((self.w - tw) // 2, y0 + 14), file_path, font=self.font_code, fill=(148, 163, 184))
        
        # Code Lines with line numbers
        curr_char_count = 0
        line_y = y0 + bar_h + 30
        for i, line in enumerate(code_lines):
            # Line number
            ln_str = f"{i+1:2d}"
            draw.text((x0 + 32, line_y), ln_str, font=self.font_code, fill=(71, 85, 105))
            
            # Syntax text typing
            remaining = max(0, typed_chars - curr_char_count)
            text_to_show = line[:remaining]
            
            # Simple keyword coloring
            col = (226, 232, 240)
            if any(k in text_to_show for k in ["def ", "import ", "from ", "class ", "return "]):
                col = (192, 132, 252) # Purple
            elif any(k in text_to_show for k in ["models.Model", "fields.", "api."]):
                col = (56, 189, 248)  # Cyan
            elif "@" in text_to_show:
                col = (250, 204, 21)  # Yellow
                
            draw.text((x0 + 85, line_y), text_to_show, font=self.font_code, fill=col)
            
            # Flashing cursor at end of typing
            if remaining < len(line) and remaining > 0:
                cw = draw.textlength(text_to_show, font=self.font_code)
                draw.rectangle([x0 + 85 + cw + 2, line_y + 4, x0 + 85 + cw + 14, line_y + 32], fill=(200, 75, 49))
                break
                
            curr_char_count += len(line)
            line_y += 42
            if line_y > y1 - 40:
                break
                
        return base_im

    # -------------------------------------------------------------
    # 6. Template: High-Impact KPI & Metrics Gauge
    # -------------------------------------------------------------
    def draw_metric_kpi(self, base_im: Image.Image, t_enter: float,
                        label: str, target_val: float, unit: str = "%",
                        subtext: str = "") -> Image.Image:
        progress = ease_out_cubic(min(1.0, t_enter * 1.4))
        win_w, win_h = 940, 680
        cx, cy = self.w // 2, 880
        
        # Soft Drop Shadow
        shadow = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        x0, y0 = cx - win_w // 2, cy - win_h // 2
        x1, y1 = cx + win_w // 2, cy + win_h // 2
        sdraw.rounded_rectangle([x0 + 8, y0 + 16, x1 + 8, y1 + 24], radius=28, fill=(0, 0, 0, 35))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=24))
        base_im = Image.alpha_composite(base_im, shadow)
        
        draw = ImageDraw.Draw(base_im)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=self.c_white, outline=self.c_border, width=2)
        
        # Top Label
        sh_label = shape_ar(label)
        lw = draw.textlength(sh_label, font=self.font_title)
        draw.text(((self.w - lw) // 2, y0 + 70), sh_label, font=self.font_title, fill=self.c_text)
        
        # Big Metric Value
        curr_val = target_val * progress
        val_str = f"{curr_val:.1f}{unit}" if "." in str(target_val) else f"{int(curr_val)}{unit}"
        vw = draw.textlength(val_str, font=self.font_hero)
        draw.text(((self.w - vw) // 2, y0 + 220), val_str, font=self.font_hero, fill=self.c_accent)
        
        # Animated Progress Track Bar
        bw, bh = 640, 18
        bx0 = cx - bw // 2
        by0 = y0 + 360
        draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=9, fill=(241, 245, 249))
        draw.rounded_rectangle([bx0, by0, bx0 + int(bw * progress), by0 + bh], radius=9, fill=self.c_accent)
        
        # Subtext badge
        if subtext:
            sh_sub = shape_ar(subtext)
            sw = draw.textlength(sh_sub, font=self.font_card)
            draw.text(((self.w - sw) // 2, y0 + 440), sh_sub, font=self.font_card, fill=(100, 116, 139))
            
        return base_im

    # -------------------------------------------------------------
    # 7. Template: Call To Action (Outro with Profile & Follow)
    # -------------------------------------------------------------
    def draw_cta_outro(self, base_im: Image.Image, t_enter: float,
                       handle: str = "@younis_tech",
                       title: str = "تابع للمزيد من حلول الذكاء الاصطناعي وأودو",
                       is_followed: bool = False) -> Image.Image:
        progress = ease_out_back(min(1.0, t_enter * 1.5))
        win_w, win_h = 940, 680
        cx, cy = self.w // 2, 880
        
        shadow = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        x0, y0 = cx - win_w // 2, cy - win_h // 2
        x1, y1 = cx + win_w // 2, cy + win_h // 2
        sdraw.rounded_rectangle([x0 + 8, y0 + 16, x1 + 8, y1 + 24], radius=28, fill=(0, 0, 0, 35))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=24))
        base_im = Image.alpha_composite(base_im, shadow)
        
        draw = ImageDraw.Draw(base_im)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=self.c_white, outline=self.c_border, width=2)
        
        # Avatar Circle
        av_r = 64
        av_y = y0 + 150
        draw.ellipse([cx - av_r, av_y - av_r, cx + av_r, av_y + av_r], fill=(241, 245, 249), outline=self.c_accent, width=4)
        # Inner Sparkle / Icon
        self.draw_sparkle(draw, cx, av_y, size=32, color=self.c_accent)
        
        # Handle
        hw = draw.textlength(handle, font=self.font_title)
        draw.text(((self.w - hw) // 2, y0 + 250), handle, font=self.font_title, fill=self.c_text)
        
        # Subtitle
        sh_t = shape_ar(title)
        tw = draw.textlength(sh_t, font=self.font_sub)
        draw.text(((self.w - tw) // 2, y0 + 330), sh_t, font=self.font_sub, fill=(100, 116, 139))
        
        # Follow Button
        btn_w, btn_h = 320, 64
        bx0 = cx - btn_w // 2
        by0 = y0 + 430
        
        if is_followed:
            draw.rounded_rectangle([bx0, by0, bx0 + btn_w, by0 + btn_h], radius=16, fill=(240, 253, 244), outline=self.c_green, width=2)
            ft = shape_ar("✓ تـمـت المـتـابـعـة")
            ftw = draw.textlength(ft, font=self.font_card)
            draw.text((bx0 + (btn_w - ftw) // 2, by0 + 12), ft, font=self.font_card, fill=self.c_green)
        else:
            draw.rounded_rectangle([bx0, by0, bx0 + btn_w, by0 + btn_h], radius=16, fill=self.c_accent)
            ft = shape_ar("+ مـتـابـعـة")
            ftw = draw.textlength(ft, font=self.font_card)
            draw.text((bx0 + (btn_w - ftw) // 2, by0 + 12), ft, font=self.font_card, fill=self.c_white)
            
        return base_im
