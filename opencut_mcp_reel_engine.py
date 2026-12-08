# -*- coding: utf-8 -*-
"""
Professional Motion Graphics Reel Engine: OpenCut & MCP AI Video Editor
Tailored for Eng. Younis
Format: 1080x1920 (9:16 Vertical Reel) @ 30 FPS
Features:
- Kinetic Arabic Typography with smooth spring physics & luxury shadows
- Dynamic glassmorphic UI cards, badges, and timeline diagrams
- Synchronized multi-track SFX + Ambient Lo-Fi BGM + Neural Voice narration
- 100% Python Pillow + NumPy + FFmpeg rendering pipeline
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
AUDIO_DIR = ASSETS_DIR / "audio" / "opencut_reel"
OUTPUT_DIR = BASE_DIR / "output"
PROJECT_DIR = BASE_DIR / "projects" / "opencut_mcp_reel"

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

def load_wav_mono_f32(path: Path, target_sr: int = 44100) -> np.ndarray:
    cmd = [
        FFMPEG_PATH, "-y", "-i", str(path),
        "-ar", str(target_sr), "-ac", "1", "-f", "f32le", "-"
    ]
    res = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(res.stdout, dtype=np.float32)

class OpenCutReelEngine:
    def __init__(self):
        self.width = 1080
        self.height = 1920
        self.fps = 30
        
        # Typography
        ibm_bold = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
        cairo_bold = str(FONTS_DIR / "Cairo.ttf")
        
        self.font_hero = ImageFont.truetype(ibm_bold, 64)
        self.font_title = ImageFont.truetype(ibm_bold, 48)
        self.font_card = ImageFont.truetype(ibm_bold, 36)
        self.font_sub = ImageFont.truetype(ibm_bold, 28)
        self.font_body = ImageFont.truetype(ibm_bold, 24)
        self.font_small = ImageFont.truetype(ibm_bold, 18)
        self.font_code = ImageFont.truetype(cairo_bold, 26)

        # Studio Deep Indigo Cyber Gradient
        self.bg_image = self._create_cyber_gradient_bg()

    def _create_cyber_gradient_bg(self) -> Image.Image:
        w, h = self.width, self.height
        im = Image.new("RGBA", (w, h), (10, 13, 20, 255))
        draw = ImageDraw.Draw(im)
        
        # Deep Tech Indigo gradient (#0C101B to #06080E)
        top_c = np.array([12, 16, 27], dtype=float)
        bot_c = np.array([6, 8, 14], dtype=float)
        for y in range(h):
            r = y / h
            c = (top_c * (1.0 - r) + bot_c * r).astype(int)
            draw.line([(0, y), (w, y)], fill=tuple(c) + (255,))
            
        # Volumetric Neon Glows (Cyan & Violet)
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        # Top-right Cyan flare
        gdraw.ellipse([200, 100, 960, 800], fill=(0, 229, 255, 30))
        # Bottom-left Violet / Magenta flare
        gdraw.ellipse([80, 1100, 900, 1800], fill=(138, 35, 135, 35))
        glow = glow.filter(ImageFilter.GaussianBlur(160))
        
        return Image.alpha_composite(im, glow)

    # --- Header Component ---
    def draw_scene_header(self, draw: ImageDraw.Draw, tag: str, title_white: str, title_accent: str, rel_t: float, accent_color=(0, 229, 255)):
        cx = 540
        # Category Badge
        st_tag = shape_ar(f"• {tag} •")
        tb_tag = draw.textbbox((0, 0), st_tag, font=self.font_small)
        draw.text((cx - (tb_tag[0] + tb_tag[2]) // 2, 110), st_tag, font=self.font_small, fill=(148, 163, 184))
        
        # Line 1 (White Bold)
        p1 = clamp01(rel_t / 0.35)
        dy1 = (1.0 - ease_out_cubic(p1)) * -25
        st1 = shape_ar(title_white)
        tb1 = draw.textbbox((0, 0), st1, font=self.font_hero)
        draw.text((cx - (tb1[0] + tb1[2]) // 2, 175 + dy1), st1, font=self.font_hero, fill=(255, 255, 255))
        
        # Line 2 (Glowing Accent)
        p2 = clamp01((rel_t - 0.15) / 0.35)
        if p2 > 0.05:
            dy2 = (1.0 - ease_out_cubic(p2)) * -20
            st2 = shape_ar(title_accent)
            tb2 = draw.textbbox((0, 0), st2, font=self.font_hero)
            tx = cx - (tb2[0] + tb2[2]) // 2
            ty = 265 + dy2
            # Drop shadow
            draw.text((tx + 2, ty + 3), st2, font=self.font_hero, fill=(0, 0, 0, 200))
            draw.text((tx, ty), st2, font=self.font_hero, fill=accent_color)

    # =========================================================================
    # SCENE 0: Hook - Goodbye CapCut Subscriptions!
    # =========================================================================
    def render_scene_0(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "ثورة المونتاج المجاني", "وداعاً لاشتراكات", "CapCut المدفوعة!", rel_t, accent_color=(250, 204, 21))
        
        # Comparison Card: CapCut Pro vs OpenCut
        cx, cy = 540, 560
        p_card = clamp01((rel_t - 0.3) / 0.45)
        s_card = smooth_spring(p_card, c1=0.7)
        cw, ch = int(880 * s_card), int(260 * s_card)
        x0, y0 = cx - cw // 2, cy - ch // 2
        
        draw.rounded_rectangle([x0 + 6, y0 + 10, x0 + cw + 6, y0 + ch + 10], radius=28, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=28, fill=(18, 24, 38), outline=(56, 189, 248), width=3)
        
        if s_card > 0.7:
            # Left: CapCut Pro (Crossed out)
            draw.text((x0 + 60, y0 + 40), shape_ar("CapCut Pro"), font=self.font_title, fill=(156, 163, 175))
            draw.text((x0 + 60, y0 + 110), shape_ar("$19.99 / شهر"), font=self.font_card, fill=(239, 68, 68))
            # Red Strike-through
            p_strike = clamp01((rel_t - 0.8) / 0.3)
            if p_strike > 0.1:
                sx_end = int((x0 + 60) + 240 * p_strike)
                draw.line([(x0 + 50, y0 + 130), (sx_end, y0 + 130)], fill=(239, 68, 68), width=6)
                # Red Stamp
                draw.rounded_rectangle([x0 + 170, y0 + 160, x0 + 290, y0 + 210], radius=10, fill=(239, 68, 68))
                draw.text((x0 + 195, y0 + 170), shape_ar("ملغي"), font=self.font_small, fill=(255, 255, 255))
            
            # Center VS Divider
            draw.line([(cx, y0 + 30), (cx, y0 + ch - 30)], fill=(51, 65, 85), width=2)
            
            # Right: OpenCut (Green Hero Badge)
            draw.text((cx + 70, y0 + 40), shape_ar("OpenCut"), font=self.font_title, fill=(52, 211, 153))
            draw.text((cx + 70, y0 + 110), shape_ar("مجاني 100%"), font=self.font_card, fill=(250, 204, 21))
            # Green Badge
            draw.rounded_rectangle([cx + 70, y0 + 160, cx + 330, y0 + 210], radius=10, fill=(16, 185, 129))
            draw.text((cx + 90, y0 + 170), shape_ar("مفتوح المصدر FOSS"), font=self.font_small, fill=(255, 255, 255))
            
        # 3 Value Pillar Cards
        cards = [
            ("• مونتاج احترافي كامل بدون قيود", "تايم لاين متعدد المسارات + تأثيرات", (0, 229, 255), 2.2),
            ("• بدون علامات مائية ولا اشتراكات", "كل الميزات مفتوحة ومجانية للأبد", (16, 185, 129), 4.2),
            ("• يشتغل مباشرة على متصفحك", "لا يحتاج برامج ثقيلة ولا تراخيص", (250, 204, 21), 6.0),
        ]
        
        card_w, card_h = 920, 130
        for idx, (title, sub, col, t_st) in enumerate(cards):
            if rel_t >= t_st:
                p_c = clamp01((rel_t - t_st) / 0.35)
                sc = smooth_spring(p_c, c1=0.7)
                cy_c = 820 + idx * 165
                cw_c, ch_c = int(card_w * sc), int(card_h * sc)
                cx0, cy0 = 540 - cw_c // 2, cy_c - ch_c // 2
                
                draw.rounded_rectangle([cx0 + 4, cy0 + 8, cx0 + cw_c + 4, cy0 + ch_c + 8], radius=22, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([cx0, cy0, cx0 + cw_c, cy0 + ch_c], radius=22, fill=(20, 28, 44), outline=col, width=2)
                
                if sc > 0.7:
                    draw.text((cx0 + 45, cy0 + 24), shape_ar(title), font=self.font_card, fill=(255, 255, 255))
                    draw.text((cx0 + 45, cy0 + 74), shape_ar(sub), font=self.font_body, fill=(148, 163, 184))

        # Bottom Callout
        if rel_t > 7.2:
            st_bot = shape_ar("بديل حقيقي يحفظ خصوصية فيديوهاتك!")
            tb_b = draw.textbbox((0, 0), st_bot, font=self.font_sub)
            draw.text((540 - (tb_b[0] + tb_b[2]) // 2, 1480), st_bot, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 1: Architecture & Performance - Rust Core & Local First
    # =========================================================================
    def render_scene_1(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "السرعة والخصوصية", "نواة Rust فائقة السرعة", "كل المعالجة محلية!", rel_t, accent_color=(0, 229, 255))
        
        # Web Browser Mockup Window
        p_win = clamp01(rel_t / 0.45)
        s_win = smooth_spring(p_win, c1=0.7)
        win_w, win_h = 920, int(760 * s_win)
        wx, wy = 540 - win_w // 2, 410
        
        draw.rounded_rectangle([wx + 6, wy + 10, wx + win_w + 6, wy + win_h + 10], radius=24, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([wx, wy, wx + win_w, wy + win_h], radius=24, fill=(17, 24, 39), outline=(56, 189, 248), width=2)
        
        if s_win > 0.7:
            # Browser Top Bar
            draw.rectangle([wx, wy, wx + win_w, wy + 55], fill=(30, 41, 59))
            # 3 Window dots
            draw.ellipse([wx + 25, wy + 20, wx + 40, wy + 35], fill=(239, 68, 68))
            draw.ellipse([wx + 50, wy + 20, wx + 65, wy + 35], fill=(245, 158, 11))
            draw.ellipse([wx + 75, wy + 20, wx + 90, wy + 35], fill=(16, 185, 129))
            # Browser URL bar
            draw.rounded_rectangle([wx + 130, wy + 12, wx + win_w - 50, wy + 44], radius=8, fill=(15, 23, 42))
            draw.text((wx + 150, wy + 16), "https://opencut.app", font=self.font_small, fill=(148, 163, 184))
            
            # Editor Timeline Simulation Inside Browser
            # Track 1 (Video)
            draw.rounded_rectangle([wx + 40, wy + 110, wx + win_w - 40, wy + 220], radius=14, fill=(30, 41, 59))
            draw.text((wx + 60, wy + 130), shape_ar("Track V1 [فيديو رئيسي]"), font=self.font_sub, fill=(255, 255, 255))
            
            # Video Clips on track
            draw.rounded_rectangle([wx + 60, wy + 165, wx + 420, wy + 205], radius=8, fill=(14, 165, 233))
            draw.text((wx + 80, wy + 172), shape_ar("Clip_01.mp4"), font=self.font_small, fill=(255, 255, 255))
            
            draw.rounded_rectangle([wx + 440, wy + 165, wx + win_w - 60, wy + 205], radius=8, fill=(59, 130, 246))
            draw.text((wx + 460, wy + 172), shape_ar("Clip_02.mp4 (B-Roll)"), font=self.font_small, fill=(255, 255, 255))
            
            # Track 2 (Audio / Subtitles)
            draw.rounded_rectangle([wx + 40, wy + 240, wx + win_w - 40, wy + 340], radius=14, fill=(30, 41, 59))
            draw.text((wx + 60, wy + 255), shape_ar("Track A1 [صوت + تفريغ Whisper]"), font=self.font_sub, fill=(250, 204, 21))
            
            # Audio wave representation
            draw.rounded_rectangle([wx + 60, wy + 290, wx + win_w - 60, wy + 325], radius=6, fill=(16, 185, 129))
            draw.text((wx + 80, wy + 295), shape_ar("تفريغ صوتي وترجمة ذكية فورية"), font=self.font_small, fill=(255, 255, 255))

            # Playhead animation
            playhead_x = wx + 100 + int((win_w - 200) * ((rel_t * 0.4) % 1.0))
            draw.line([(playhead_x, wy + 90), (playhead_x, wy + 360)], fill=(239, 68, 68), width=4)
            draw.polygon([(playhead_x - 10, wy + 90), (playhead_x + 10, wy + 90), (playhead_x, wy + 105)], fill=(239, 68, 68))
            
            # 3 Tech Pill Badges Inside Window
            pills = [
                ("Rust + WebAssembly", (234, 88, 12)),
                ("Local WGPU Engine", (0, 229, 255)),
                ("Whisper AI Offline", (16, 185, 129)),
            ]
            for i, (p_text, p_col) in enumerate(pills):
                px0 = wx + 40 + i * 280
                draw.rounded_rectangle([px0, wy + 400, px0 + 260, wy + 460], radius=12, fill=(15, 23, 42), outline=p_col, width=2)
                draw.text((px0 + 20, wy + 418), p_text, font=self.font_small, fill=p_col)

        # 2 Key Security Callout Cards Below
        secs = [
            ("• خصوصية 100% محلية", "فيديوهاتك لا تُرفع لأي سيرفر.. كل المونتاج يتم داخل جهازك!", 4.0),
            ("• تصدير فوري فائق السرعة", "استفادة كاملة من كرت الشاشة ومعالج جهازك بدون انتظار السحابة", 7.5),
        ]
        for idx, (t, d, t_st) in enumerate(secs):
            if rel_t >= t_st:
                p_s = clamp01((rel_t - t_st) / 0.35)
                ss = smooth_spring(p_s, c1=0.7)
                cy_s = 1260 + idx * 160
                sw, sh = int(920 * ss), int(130 * ss)
                sx0, sy0 = 540 - sw // 2, cy_s - sh // 2
                
                draw.rounded_rectangle([sx0 + 4, sy0 + 8, sx0 + sw + 4, sy0 + sh + 8], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=20, fill=(20, 28, 44), outline=(16, 185, 129), width=2)
                
                if ss > 0.7:
                    draw.text((sx0 + 40, sy0 + 24), shape_ar(t), font=self.font_card, fill=(255, 255, 255))
                    draw.text((sx0 + 40, sy0 + 74), shape_ar(d), font=self.font_body, fill=(148, 163, 184))

    # =========================================================================
    # SCENE 2: The MCP Game-Changer - Agent Autonomous Video Editing
    # =========================================================================
    def render_scene_2(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "الميزة الثورية الأكبر", "دعم بروتوكول MCP", "الذكاء الاصطناعي يمنتج لك!", rel_t, accent_color=(250, 204, 21))
        
        # Agent Prompt Bubble
        cx = 540
        p_msg = clamp01(rel_t / 0.40)
        s_msg = smooth_spring(p_msg, c1=0.7)
        mw, mh = int(900 * s_msg), int(140 * s_msg)
        mx0, my0 = cx - mw // 2, 410 - mh // 2
        
        draw.rounded_rectangle([mx0 + 6, my0 + 10, mx0 + mw + 6, my0 + mh + 10], radius=24, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([mx0, my0, mx0 + mw, my0 + mh], radius=24, fill=(30, 41, 59), outline=(139, 92, 246), width=3)
        
        if s_msg > 0.7:
            draw.text((mx0 + 40, my0 + 20), shape_ar("أمر للمساعد الذكي (Prompt):"), font=self.font_sub, fill=(196, 181, 253))
            prompt_txt = shape_ar('"قص فترات الصمت، رتب المقاطع، وأضف ترجمة احترافية"')
            draw.text((mx0 + 40, my0 + 70), prompt_txt, font=self.font_card, fill=(255, 255, 255))

        # Animated Pulse Arrow / Protocol Connector
        p_arrow = clamp01((rel_t - 1.2) / 0.3)
        if p_arrow > 0.05:
            pulse_y = 515 + int(50 * ease_out_cubic(p_arrow))
            draw.rounded_rectangle([cx - 160, pulse_y - 25, cx + 160, pulse_y + 25], radius=14, fill=(139, 92, 246))
            draw.text((cx - 130, pulse_y - 15), "• MCP PROTOCOL •", font=self.font_sub, fill=(255, 255, 255))
            draw.line([(cx, pulse_y + 25), (cx, pulse_y + 60)], fill=(139, 92, 246), width=4)

        # Agent Automated Actions Board
        actions = [
            ("• تقطيع تلقائي ذكي (Smart Cut)", "إزالة كل فترات التوقف والتكرار بدقة الكلمة", (0, 229, 255), 2.8),
            ("• تفريغ نصي وترجمة فورية (Captions)", "توليد نصوص متحركة متزامنة مع نبرة الصوت", (16, 185, 129), 5.5),
            ("• تطبيق المؤثرات والانتقالات (FX)", "إضافة زووم، نصوص موشن، وفلاتر سينمائية", (250, 204, 21), 8.2),
            ("• تصدير جاهز بضغطة زر واحدة", "تجهيز الفيديو بدقة عالية للنشر على ريلز وتيك توك", (244, 63, 94), 10.4),
        ]
        
        act_w, act_h = 920, 120
        for idx, (t, d, col, t_st) in enumerate(actions):
            if rel_t >= t_st:
                p_a = clamp01((rel_t - t_st) / 0.35)
                sa = smooth_spring(p_a, c1=0.7)
                cy_a = 660 + idx * 150
                aw, ah = int(act_w * sa), int(act_h * sa)
                ax0, ay0 = 540 - aw // 2, cy_a - ah // 2
                
                draw.rounded_rectangle([ax0 + 4, ay0 + 8, ax0 + aw + 4, ay0 + ah + 8], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([ax0, ay0, ax0 + aw, ay0 + ah], radius=20, fill=(20, 28, 44), outline=col, width=2)
                
                if sa > 0.7:
                    draw.text((ax0 + 40, ay0 + 20), shape_ar(t), font=self.font_card, fill=(255, 255, 255))
                    draw.text((ax0 + 40, ay0 + 66), shape_ar(d), font=self.font_body, fill=(148, 163, 184))

        # Bottom Punchline
        if rel_t > 11.5:
            st_bot = shape_ar("لا مزيد من إضاعة الساعات في قص الفيديوهات!")
            tb_b = draw.textbbox((0, 0), st_bot, font=self.font_sub)
            draw.text((540 - (tb_b[0] + tb_b[2]) // 2, 1310), st_bot, font=self.font_sub, fill=(250, 204, 21))

    # =========================================================================
    # SCENE 3: CTA - Free, Local & Ready to Use
    # =========================================================================
    def render_scene_3(self, im: Image.Image, draw: ImageDraw.Draw, rel_t: float, dur: float):
        self.draw_scene_header(draw, "ابدأ الآن مجاناً", "جربه على جهازك", "بدون أي تكلفة!", rel_t, accent_color=(52, 211, 153))
        
        # Main Hero Emblem Card
        cx, cy = 540, 520
        p_hero = clamp01(rel_t / 0.45)
        s_hero = smooth_spring(p_hero, c1=0.7)
        hw, hh = int(880 * s_hero), int(260 * s_hero)
        hx0, hy0 = cx - hw // 2, cy - hh // 2
        
        draw.rounded_rectangle([hx0 + 6, hy0 + 12, hx0 + hw + 6, hy0 + hh + 12], radius=32, fill=(0, 0, 0, 160))
        draw.rounded_rectangle([hx0, hy0, hx0 + hw, hy0 + hh], radius=32, fill=(20, 30, 48), outline=(16, 185, 129), width=3)
        
        if s_hero > 0.7:
            # GitHub Emblem & Stars
            draw.text((cx - 160, hy0 + 30), "OpenCut", font=self.font_hero, fill=(255, 255, 255))
            draw.text((cx - 190, hy0 + 110), shape_ar("مشروع رائد: أكثر من 96 ألف نجمة"), font=self.font_title, fill=(250, 204, 21))
            
            # Repo Link Chip
            draw.rounded_rectangle([hx0 + 80, hy0 + 180, hx0 + hw - 80, hy0 + 240], radius=14, fill=(15, 23, 42), outline=(56, 189, 248), width=2)
            draw.text((hx0 + 120, hy0 + 195), "github.com/OpenCut-app/OpenCut", font=self.font_card, fill=(56, 189, 248))

        # 3 Quick Steps to Start
        steps = [
            ("1. افتحه من المتصفح أو نزله لسطح المكتب", 1.8),
            ("2. اربطه مع وكيل الذكاء الاصطناعي عبر MCP", 3.6),
            ("3. اطلب منه مونتاج فيديوهاتك بلحظات!", 5.4),
        ]
        
        step_w, step_h = 920, 105
        for idx, (txt, t_st) in enumerate(steps):
            if rel_t >= t_st:
                p_s = clamp01((rel_t - t_st) / 0.35)
                ss = smooth_spring(p_s, c1=0.7)
                cy_s = 720 + idx * 135
                sw, sh = int(step_w * ss), int(step_h * ss)
                sx0, sy0 = 540 - sw // 2, cy_s - sh // 2
                
                draw.rounded_rectangle([sx0 + 4, sy0 + 6, sx0 + sw + 4, sy0 + sh + 6], radius=20, fill=(0, 0, 0, 140))
                draw.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=20, fill=(20, 28, 44), outline=(0, 229, 255), width=2)
                
                if ss > 0.7:
                    draw.text((sx0 + 40, sy0 + 30), shape_ar(txt), font=self.font_card, fill=(255, 255, 255))

        # Big CTA Button
        if rel_t > 6.4:
            p_btn = clamp01((rel_t - 6.4) / 0.35)
            s_btn = smooth_spring(p_btn, c1=0.8)
            bw, bh = int(840 * s_btn), int(110 * s_btn)
            bx0, by0 = cx - bw // 2, 1190 - bh // 2
            
            draw.rounded_rectangle([bx0 + 6, by0 + 8, bx0 + bw + 6, by0 + bh + 8], radius=28, fill=(0, 0, 0, 160))
            draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=28, fill=(16, 185, 129))
            if s_btn > 0.7:
                cta_t = shape_ar("ابدأ الآن مجاناً على جهازك!")
                tb_c = draw.textbbox((0, 0), cta_t, font=self.font_title)
                draw.text((cx - (tb_c[0] + tb_c[2]) // 2, by0 + 26), cta_t, font=self.font_title, fill=(255, 255, 255))

# =============================================================================
# MASTER BUILDER & SOUND DESIGN MIXER
# =============================================================================
def build_opencut_reel():
    print("🎬 Initializing OpenCut AI Video Editor Reel Production...")
    engine = OpenCutReelEngine()
    
    # Measure scenes durations from exact generated wavs
    scenes_def = [
        {"id": "scene0", "wav": AUDIO_DIR / "scene0.wav", "render": engine.render_scene_0},
        {"id": "scene1", "wav": AUDIO_DIR / "scene1.wav", "render": engine.render_scene_1},
        {"id": "scene2", "wav": AUDIO_DIR / "scene2.wav", "render": engine.render_scene_2},
        {"id": "scene3", "wav": AUDIO_DIR / "scene3.wav", "render": engine.render_scene_3},
    ]
    
    current_time = 0.0
    for sc in scenes_def:
        with wave.open(str(sc["wav"]), "rb") as wf:
            dur = wf.getnframes() / float(wf.getframerate())
        sc["duration"] = dur
        sc["start"] = current_time
        sc["end"] = current_time + dur
        current_time += dur
        print(f"   Scene {sc['id']}: start={sc['start']:.2f}s, dur={dur:.2f}s, end={sc['end']:.2f}s")
        
    total_duration = current_time
    total_frames = int(total_duration * engine.fps)
    print(f"📊 Total Video Duration: {total_duration:.2f}s ({total_frames} frames @ 30 FPS)")
    
    # 1. Pipe Raw Frames directly to FFmpeg
    raw_video = PROJECT_DIR / "raw_video.mp4"
    final_output = OUTPUT_DIR / "opencut_mcp_ai_editor_reel.mp4"
    
    ffmpeg_video_cmd = [
        FFMPEG_PATH, "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{engine.width}x{engine.height}",
        "-r", str(engine.fps),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(raw_video)
    ]
    
    print("🎨 Rendering visual frames with spring physics and kinetic typography...")
    proc = subprocess.Popen(ffmpeg_video_cmd, stdin=subprocess.PIPE)
    
    for f_idx in range(total_frames):
        t = f_idx / engine.fps
        
        # Locate active scene
        active_sc = scenes_def[-1]
        for sc in scenes_def:
            if sc["start"] <= t < sc["end"]:
                active_sc = sc
                break
                
        rel_t = t - active_sc["start"]
        dur = active_sc["duration"]
        
        # Base background
        img = engine.bg_image.copy()
        draw = ImageDraw.Draw(img)
        
        # Render scene contents
        active_sc["render"](img, draw, rel_t, dur)
        
        # Stream frame to FFmpeg
        proc.stdin.write(img.convert("RGB").tobytes())
        if f_idx % (engine.fps * 5) == 0:
            print(f"   Rendered {f_idx}/{total_frames} frames ({int(f_idx / total_frames * 100)}%)...")
            
    proc.stdin.close()
    proc.wait()
    print("✔ Visual stream rendered successfully.")
    
    # 2. Sound Design & Multi-Track Mixing
    print("🔊 Engineering synchronized sound design (Voice + Ambient + SFX)...")
    sr = 44100
    total_samples = int(total_duration * sr)
    mixed_audio = np.zeros(total_samples, dtype=np.float32)
    
    # Concat Scene Voices
    for sc in scenes_def:
        v_data = load_wav_mono_f32(sc["wav"], sr)
        st_sample = int(sc["start"] * sr)
        end_sample = min(total_samples, st_sample + len(v_data))
        mixed_audio[st_sample:end_sample] += v_data[:end_sample - st_sample]
        
    # Add Ambient Lo-Fi BGM (ducked)
    bgm_file = SFX_DIR / "lofi_ambient.wav"
    if bgm_file.exists():
        bgm_data = load_wav_mono_f32(bgm_file, sr)
        repeats = int(np.ceil(total_samples / len(bgm_data)))
        bgm_loop = np.tile(bgm_data, repeats)[:total_samples]
        # Fade in & out
        fade_len = int(0.5 * sr)
        bgm_loop[:fade_len] *= np.linspace(0, 1, fade_len)
        bgm_loop[-fade_len:] *= np.linspace(1, 0, fade_len)
        mixed_audio += bgm_loop * 0.08  # Quiet background
        
    # SFX Files
    whoosh = SFX_DIR / "whoosh.wav"
    card_slide_1 = SFX_DIR / "card_slide_1.wav"
    card_slide_2 = SFX_DIR / "card_slide_2.wav"
    stamp_thud = SFX_DIR / "stamp_thud.wav"
    pop = SFX_DIR / "pop.wav"
    ding = SFX_DIR / "ding.wav"
    warm_chime = SFX_DIR / "warm_chime.wav"
    code_success = SFX_DIR / "code_success_chime.wav"
    pop_harmonic_1 = SFX_DIR / "pop_harmonic_1.wav"
    pop_harmonic_2 = SFX_DIR / "pop_harmonic_2.wav"
    
    s0 = scenes_def[0]["start"]
    s1 = scenes_def[1]["start"]
    s2 = scenes_def[2]["start"]
    s3 = scenes_def[3]["start"]
    
    sfx_events = [
        # Scene 0
        (whoosh, s0 + 0.1, 0.20),
        (card_slide_1, s0 + 0.35, 0.22),
        (stamp_thud, s0 + 0.85, 0.26),  # Cancel stamp
        (pop_harmonic_1, s0 + 2.2, 0.20),
        (pop_harmonic_1, s0 + 4.2, 0.20),
        (pop_harmonic_1, s0 + 6.0, 0.20),
        (warm_chime, s0 + 7.2, 0.22),
        
        # Scene 1
        (whoosh, s1 - 0.15, 0.22),
        (card_slide_2, s1 + 0.35, 0.20),
        (pop, s1 + 1.2, 0.18),
        (pop_harmonic_2, s1 + 4.0, 0.22),
        (warm_chime, s1 + 7.5, 0.22),
        
        # Scene 2
        (whoosh, s2 - 0.15, 0.22),
        (pop, s2 + 0.25, 0.20),
        (code_success, s2 + 1.2, 0.24), # MCP pulse
        (pop_harmonic_1, s2 + 2.8, 0.20),
        (pop_harmonic_2, s2 + 5.5, 0.20),
        (card_slide_1, s2 + 8.2, 0.20),
        (ding, s2 + 10.4, 0.24),
        (warm_chime, s2 + 11.5, 0.22),
        
        # Scene 3
        (whoosh, s3 - 0.15, 0.22),
        (card_slide_1, s3 + 0.35, 0.22),
        (ding, s3 + 1.8, 0.20),
        (pop, s3 + 3.6, 0.20),
        (warm_chime, s3 + 5.4, 0.22),
        (code_success, s3 + 6.4, 0.28),  # Ready CTA
    ]
    
    for sfx_path, t_sec, vol in sfx_events:
        if sfx_path.exists():
            s_data = load_wav_mono_f32(sfx_path, sr) * vol
            st_s = int(t_sec * sr)
            end_s = min(total_samples, st_s + len(s_data))
            chunk = end_s - st_s
            if chunk > 0:
                mixed_audio[st_s:end_s] += s_data[:chunk]
                
    # Normalize volume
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
        
    # 3. Final Mux
    print(f"🎬 Muxing visual stream with master audio -> {final_output.name}...")
    final_mux_cmd = [
        FFMPEG_PATH, "-y",
        "-i", str(raw_video),
        "-i", str(final_soundtrack),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(final_output)
    ]
    subprocess.run(final_mux_cmd, check=True)
    print(f"\n🎉 SUCCESS! OpenCut MCP AI Video Reel ready at:\n{final_output}")
    return final_output

if __name__ == "__main__":
    build_opencut_reel()
