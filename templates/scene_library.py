# -*- coding: utf-8 -*-
"""
Unified Brand-Locked Motion Graphics Scene Library
Combines strict visual identity locking (brand_identities.json) with
11+ diverse, high-retention motion graphic scene metaphors & transitions.
"""

import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import arabic_reshaper
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = Path(r"D:\motion_graphics_reels")
FONTS_DIR = BASE_DIR / "assets" / "fonts"
IDENTITIES_PATH = BASE_DIR / "templates" / "brand_identities.json"

FONT_IBM = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
FONT_CAIRO = str(FONTS_DIR / "Cairo.ttf")
FONT_TAJAWAL = str(FONTS_DIR / "Tajawal-Bold.ttf")


def shape_ar(text: str) -> str:
    """Reshape Arabic text for RTL PIL rendering, stripping unsupported emojis."""
    if not text:
        return ""
    try:
        clean = "".join(
            c
            for c in text
            if ord(c) < 0x2000
            or (0x0600 <= ord(c) <= 0x06FF)
            or (0xFB50 <= ord(c) <= 0xFEFF)
        )
        return get_display(arabic_reshaper.reshape(clean))
    except Exception:
        return text


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - math.pow(1.0 - x, 3)


def ease_out_back(x: float, c1: float = 1.70158) -> float:
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)


def ease_in_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 4.0 * x * x * x if x < 0.5 else 1.0 - math.pow(-2.0 * x + 2.0, 3) / 2.0


def load_brand_identity(name: Optional[str] = None) -> Dict:
    """Load a locked BrandIdentity dict from brand_identities.json."""
    data = json.loads(IDENTITIES_PATH.read_text(encoding="utf-8"))
    target = name or data.get("default_identity", "younis_editorial")
    identities = data["identities"]
    if target not in identities:
        raise ValueError(f"Unknown brand identity '{target}'. Available: {list(identities.keys())}")
    raw = identities[target]
    # Convert color lists to tuples
    out = {}
    for k, v in raw.items():
        out[k] = tuple(v) if isinstance(v, list) and len(v) == 4 else v
    return out


class BrandSceneStudio:
    """Brand-locked 1080x1920 motion graphics scene renderer."""

    def __init__(self, identity_name: Optional[str] = None, width: int = 1080, height: int = 1920):
        self.w = width
        self.h = height
        self.brand = load_brand_identity(identity_name)

        self.font_hero = ImageFont.truetype(FONT_IBM, 66)
        self.font_title = ImageFont.truetype(FONT_IBM, 46)
        self.font_card = ImageFont.truetype(FONT_IBM, 34)
        self.font_sub = ImageFont.truetype(FONT_IBM, 26)
        self.font_small = ImageFont.truetype(FONT_IBM, 21)
        self.font_code = ImageFont.truetype(FONT_CAIRO, 24)

        self._bg_primary_cache = self._build_bg(self.brand["bg_primary"], use_dots=True)
        self._bg_secondary_cache = self._build_bg(self.brand["bg_secondary"], use_dots=True)
        self._bg_dark_cache = self._build_bg(self.brand["bg_dark"], use_dots=False)

    def _build_bg(self, bg_color: Tuple[int, int, int, int], use_dots: bool = True) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), bg_color)
        if not use_dots:
            return im
        draw = ImageDraw.Draw(im)
        dot_c = self.brand["dot_grid"]
        step = 48
        for x in range(step // 2, self.w, step):
            for y in range(step // 2, self.h, step):
                draw.ellipse([x - 2, y - 2, x + 2, y + 2], fill=dot_c)
        return im

    def _is_dark(self, rgba: Tuple[int, int, int, int]) -> bool:
        lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
        return lum < 128

    def create_canvas(self, variant: str = "primary") -> Tuple[Image.Image, ImageDraw.ImageDraw]:
        """Create a fresh canvas locked to primary, secondary, or dark brand variant."""
        if variant == "secondary":
            im = self._bg_secondary_cache.copy()
        elif variant == "dark":
            im = self._bg_dark_cache.copy()
        else:
            im = self._bg_primary_cache.copy()
        return im, ImageDraw.Draw(im)

    def _draw_shadow_card(
        self,
        base_im: Image.Image,
        bbox: Tuple[int, int, int, int],
        radius: Optional[int] = None,
        fill: Optional[Tuple[int, int, int, int]] = None,
        border: Optional[Tuple[int, int, int, int]] = None,
        border_width: int = 2,
    ) -> Image.Image:
        r = radius if radius is not None else self.brand["corner_radius"]
        fill_c = fill or self.brand["surface"]
        border_c = border or self.brand["border"]

        shadow = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        sx0, sy0, sx1, sy1 = bbox[0], bbox[1] + 18, bbox[2], bbox[3] + 18
        sdraw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=r, fill=(0, 0, 0, self.brand["shadow_alpha"]))
        shadow = shadow.filter(ImageFilter.GaussianBlur(24))
        out = Image.alpha_composite(base_im, shadow)

        draw = ImageDraw.Draw(out)
        draw.rounded_rectangle(bbox, radius=r, fill=fill_c, outline=border_c, width=border_width)
        return out

    def draw_brand_watermark(self, draw: ImageDraw.Draw, bg_variant: str = "primary"):
        """Consistent top-center brand watermark on every frame."""
        bg_c = self.brand["bg_dark"] if bg_variant == "dark" else (
            self.brand["bg_secondary"] if bg_variant == "secondary" else self.brand["bg_primary"]
        )
        txt_c = self.brand["text_on_dark"] if self._is_dark(bg_c) else self.brand["text_primary"]
        wm = shape_ar(self.brand.get("watermark", "يونس | YOUNIS"))
        tb = draw.textbbox((0, 0), wm, font=self.font_small)
        tw = tb[2] - tb[0]
        draw.text((self.w // 2 - tw // 2, 72), wm, font=self.font_small, fill=(txt_c[0], txt_c[1], txt_c[2], 190))

    def draw_hook_headline(
        self,
        draw: ImageDraw.Draw,
        text: str,
        accent_word: str = "",
        t_enter: float = 1.0,
        bg_variant: str = "primary",
        y: int = 210,
    ):
        """Draw RTL-aligned hook headline in the upper third with brand-locked accent."""
        bg_c = self.brand["bg_dark"] if bg_variant == "dark" else (
            self.brand["bg_secondary"] if bg_variant == "secondary" else self.brand["bg_primary"]
        )
        main_c = self.brand["text_on_dark"] if self._is_dark(bg_c) else self.brand["text_primary"]
        acc_c = self.brand["accent_primary"]

        dy = (1.0 - ease_out_cubic(t_enter)) * -24
        words = text.split()
        # Measure total width in RTL order (word 0 on right)
        space_w = 18
        word_boxes = []
        total_w = 0
        for w in words:
            sw = shape_ar(w)
            tb = draw.textbbox((0, 0), sw, font=self.font_hero)
            ww = tb[2] - tb[0]
            word_boxes.append((w, sw, ww))
            total_w += ww + space_w
        total_w -= space_w

        cur_x = self.w // 2 + total_w // 2
        for raw_w, shaped_w, ww in word_boxes:
            cur_x -= ww
            is_acc = accent_word and accent_word in raw_w
            draw.text((cur_x, int(y + dy)), shaped_w, font=self.font_hero, fill=acc_c if is_acc else main_c)
            cur_x -= space_w

    def draw_kinetic_subtitle(self, draw: ImageDraw.Draw, line_text: str, highlight_word: str = "", y: int = 1635, bg_variant: str = "primary"):
        """Strict RTL lower-third subtitle with brand-locked highlight pill."""
        words = line_text.split()
        if not words:
            return
        bg_c = self.brand["bg_dark"] if bg_variant == "dark" else (
            self.brand["bg_secondary"] if bg_variant == "secondary" else self.brand["bg_primary"]
        )
        base_txt_c = self.brand["text_on_dark"] if self._is_dark(bg_c) else self.brand["text_primary"]
        space_w = 16
        items = []
        total_w = 0
        for w in words:
            sw = shape_ar(w)
            tb = draw.textbbox((0, 0), sw, font=self.font_title)
            ww = tb[2] - tb[0]
            items.append((w, sw, ww))
            total_w += ww + space_w
        total_w -= space_w

        cur_x = self.w // 2 + total_w // 2
        for raw_w, shaped_w, ww in items:
            cur_x -= ww
            is_hl = highlight_word and highlight_word in raw_w
            if is_hl:
                draw.rounded_rectangle(
                    [cur_x - 14, y - 6, cur_x + ww + 14, y + 66],
                    radius=14,
                    fill=self.brand["accent_primary"],
                )
                if self._is_dark(self.brand["accent_primary"]):
                    txt_c = (255, 255, 255, 255)
                else:
                    txt_c = (20, 24, 30, 255)
            else:
                txt_c = base_txt_c
            draw.text((cur_x, y), shaped_w, font=self.font_title, fill=txt_c)
            cur_x -= space_w

    def draw_cursor(self, draw: ImageDraw.Draw, x: int, y: int, clicking: bool = False, click_p: float = 0.0):
        """Sleek macOS-style vector cursor with concentric click ripple."""
        if clicking and click_p > 0:
            r = int(12 + 34 * ease_out_cubic(click_p))
            alpha = int(200 * (1.0 - click_p))
            acc = self.brand["accent_primary"]
            draw.ellipse([x - r, y - r, x + r, y + r], outline=(acc[0], acc[1], acc[2], alpha), width=4)
        scale = 0.88 if clicking else 1.0
        pts = [
            (x, y),
            (x, y + int(34 * scale)),
            (x + int(9 * scale), y + int(25 * scale)),
            (x + int(16 * scale), y + int(38 * scale)),
            (x + int(22 * scale), y + int(35 * scale)),
            (x + int(15 * scale), y + int(22 * scale)),
            (x + int(26 * scale), y + int(22 * scale)),
        ]
        draw.polygon(pts, fill=(255, 255, 255, 255), outline=(20, 24, 30, 255))

    # =========================================================================
    # SCENE 1: Stacked Pain Chat + Counter Badge + 0% Progress Bar
    # =========================================================================
    def draw_chat_pain_stack(
        self,
        base_im: Image.Image,
        t_enter: float,
        messages: List[str],
        counter_value: int = 12,
        progress_pct: int = 0,
        footer_label: str = "اللي يعرفه النظام عنك",
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        im = base_im
        # Draw 3 stacked cards
        for idx in range(2, -1, -1):
            offset_y = idx * 44
            scale_shrink = idx * 24
            x0 = 95 + scale_shrink
            x1 = self.w - 95 - scale_shrink
            y0 = int(520 - offset_y + (1.0 - p) * 60)
            y1 = y0 + 390
            alpha_surf = self.brand["surface"] if idx == 0 else self.brand["surface_muted"]
            im = self._draw_shadow_card(im, (x0, y0, x1, y1), fill=alpha_surf)
            if idx == 0:
                draw = ImageDraw.Draw(im)
                # Top bar inside card
                draw.rounded_rectangle([x0, y0, x1, y0 + 62], radius=24, fill=self.brand["surface_muted"])
                hdr = shape_ar("محادثة جديدة")
                hb = draw.textbbox((0, 0), hdr, font=self.font_sub)
                draw.text((self.w // 2 - (hb[2] - hb[0]) // 2, y0 + 16), hdr, font=self.font_sub, fill=self.brand["text_muted"])

                # Chat bubble on right
                msg_text = messages[0] if messages else "نفس الشرح يتكرر كل مرة..."
                draw.rounded_rectangle([x0 + 110, y0 + 100, x1 - 36, y0 + 240], radius=20, fill=self.brand["accent_soft"])
                ms = shape_ar(msg_text)
                mb = draw.textbbox((0, 0), ms, font=self.font_card)
                draw.text((x1 - 60 - (mb[2] - mb[0]), y0 + 145), ms, font=self.font_card, fill=self.brand["text_primary"])

                # Input bar at bottom of card
                draw.rounded_rectangle([x0 + 36, y0 + 290, x1 - 36, y0 + 356], radius=18, fill=self.brand["surface_muted"], outline=self.brand["border"])
                inp = shape_ar("اكتب رسالتك...")
                ib = draw.textbbox((0, 0), inp, font=self.font_sub)
                draw.text((x1 - 58 - (ib[2] - ib[0]), y0 + 308), inp, font=self.font_sub, fill=self.brand["text_muted"])

        draw = ImageDraw.Draw(im)
        # Giant Counter Badge (x12 / x47)
        cnt_str = f"×{int(counter_value * clamp01(t_enter))}"
        cb = draw.textbbox((0, 0), cnt_str, font=self.font_hero)
        draw.text((self.w // 2 - (cb[2] - cb[0]) // 2, 955), cnt_str, font=self.font_hero, fill=self.brand["accent_primary"])

        # Progress Bar (0%)
        bar_x0, bar_x1, bar_y = 140, self.w - 140, 1085
        draw.rounded_rectangle([bar_x0, bar_y, bar_x1, bar_y + 18], radius=9, fill=self.brand["border"])
        if progress_pct > 0:
            fill_w = int((bar_x1 - bar_x0) * clamp01(progress_pct / 100.0))
            draw.rounded_rectangle([bar_x0, bar_y, bar_x0 + fill_w, bar_y + 18], radius=9, fill=self.brand["accent_primary"])

        pct_s = f"{progress_pct}%"
        draw.text((bar_x0, bar_y + 30), pct_s, font=self.font_sub, fill=self.brand["accent_primary"])
        fl_s = shape_ar(footer_label)
        fb = draw.textbbox((0, 0), fl_s, font=self.font_sub)
        draw.text((bar_x1 - (fb[2] - fb[0]), bar_y + 30), fl_s, font=self.font_sub, fill=self.brand["text_muted"])
        return im

    # =========================================================================
    # SCENE 2: Live Chat Typing -> Incoming Message + Hook Question
    # =========================================================================
    def draw_chat_typing_hook(
        self,
        base_im: Image.Image,
        t_enter: float,
        sender_name: str,
        status_text: str,
        message_text: str,
        hook_question: str,
        is_typing: bool = False,
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        y0 = int(490 + (1.0 - p) * 50)
        im = self._draw_shadow_card(base_im, (95, y0, self.w - 95, y0 + 360))
        draw = ImageDraw.Draw(im)

        # Header with avatar circle
        draw.ellipse([self.w - 195, y0 + 34, self.w - 125, y0 + 104], fill=self.brand["accent_primary"])
        sn = shape_ar(sender_name)
        snb = draw.textbbox((0, 0), sn, font=self.font_card)
        draw.text((self.w - 215 - (snb[2] - snb[0]), y0 + 36), sn, font=self.font_card, fill=self.brand["text_primary"])

        st = shape_ar(status_text)
        stb = draw.textbbox((0, 0), st, font=self.font_small)
        draw.text((self.w - 215 - (stb[2] - stb[0]), y0 + 82), st, font=self.font_small, fill=self.brand["success"])

        draw.line([(130, y0 + 130), (self.w - 130, y0 + 130)], fill=self.brand["border"], width=2)

        if is_typing:
            # 3 animated typing dots
            draw.rounded_rectangle([self.w - 290, y0 + 185, self.w - 135, y0 + 255], radius=24, fill=self.brand["surface_muted"])
            for i in range(3):
                dy = int(math.sin(t_enter * 8 + i * 1.1) * 5)
                cx = self.w - 245 + i * 32
                cy = y0 + 220 + dy
                draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=self.brand["text_muted"])
        else:
            draw.rounded_rectangle([140, y0 + 170, self.w - 135, y0 + 285], radius=22, fill=self.brand["accent_soft"])
            ms = shape_ar(message_text)
            mb = draw.textbbox((0, 0), ms, font=self.font_card)
            draw.text((self.w - 165 - (mb[2] - mb[0]), y0 + 208), ms, font=self.font_card, fill=self.brand["text_primary"])

        # Big Hook Question below card
        hq = shape_ar(hook_question)
        hqb = draw.textbbox((0, 0), hq, font=self.font_hero)
        draw.text((self.w // 2 - (hqb[2] - hqb[0]) // 2, y0 + 440), hq, font=self.font_hero, fill=self.brand["accent_primary"])
        return im

    # =========================================================================
    # SCENE 3: Isometric 3D Workspace Diagram + Floating Nodes
    # =========================================================================
    def draw_isometric_workspace(
        self,
        base_im: Image.Image,
        t_enter: float,
        nodes: List[str],
        caption_pill: str,
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        draw = ImageDraw.Draw(base_im)
        cx, cy = self.w // 2, int(860 + (1.0 - p) * 40)

        # Isometric diamond base (top face + 2 side faces)
        dx, dy = 300, 150
        depth = 45
        top_pts = [(cx, cy - dy), (cx + dx, cy), (cx, cy + dy), (cx - dx, cy)]
        left_pts = [(cx - dx, cy), (cx, cy + dy), (cx, cy + dy + depth), (cx - dx, cy + depth)]
        right_pts = [(cx + dx, cy), (cx, cy + dy), (cx, cy + dy + depth), (cx + dx, cy + depth)]

        draw.polygon(left_pts, fill=self.brand["border"], outline=self.brand["text_muted"])
        draw.polygon(right_pts, fill=self.brand["surface_muted"], outline=self.brand["text_muted"])
        draw.polygon(top_pts, fill=self.brand["surface"], outline=self.brand["accent_secondary"], width=3)

        # Center hub box
        hub_r = 68
        draw.ellipse([cx - hub_r, cy - hub_r // 2, cx + hub_r, cy + hub_r // 2], fill=self.brand["accent_primary"])

        # Floating node pills around the isometric platform
        positions = [
            (cx, cy - 240),
            (cx - 250, cy - 95),
            (cx + 250, cy - 95),
        ]
        for idx, label in enumerate(nodes[:3]):
            nx, ny = positions[idx]
            float_y = int(math.sin(t_enter * 4 + idx * 1.5) * 8)
            ny += float_y
            draw.line([(cx, cy), (nx, ny + 25)], fill=self.brand["accent_secondary"], width=3)
            ls = shape_ar(label)
            lb = draw.textbbox((0, 0), ls, font=self.font_sub)
            lw = lb[2] - lb[0]
            draw.rounded_rectangle(
                [nx - lw // 2 - 26, ny - 24, nx + lw // 2 + 26, ny + 32],
                radius=22,
                fill=self.brand["surface"],
                outline=self.brand["accent_primary"],
                width=3,
            )
            draw.text((nx - lw // 2, ny - 12), ls, font=self.font_sub, fill=self.brand["text_primary"])

        # Bottom pill caption
        cap_s = shape_ar(caption_pill)
        cb = draw.textbbox((0, 0), cap_s, font=self.font_card)
        cw = cb[2] - cb[0]
        draw.rounded_rectangle(
            [cx - cw // 2 - 36, cy + 250, cx + cw // 2 + 36, cy + 324],
            radius=36,
            fill=self.brand["accent_primary"],
        )
        txt_c = (255, 255, 255, 255) if self._is_dark(self.brand["accent_primary"]) else (20, 24, 30, 255)
        draw.text((cx - cw // 2, cy + 268), cap_s, font=self.font_card, fill=txt_c)
        return base_im

    # =========================================================================
    # SCENE 4: Split-Screen Comparison (Old Way vs Smart Way)
    # =========================================================================
    def draw_split_comparison(
        self,
        base_im: Image.Image,
        t_enter: float,
        top_title: str,
        top_badge: str,
        bottom_title: str,
        bottom_badge: str,
    ) -> Image.Image:
        p = ease_out_cubic(t_enter)
        draw = ImageDraw.Draw(base_im)
        mid_y = self.h // 2

        # Bottom half (Smart Way) uses bg_dark or accent_secondary
        draw.rectangle([0, mid_y, self.w, self.h], fill=self.brand["bg_dark"])
        draw.line([(0, mid_y), (self.w, mid_y)], fill=self.brand["accent_primary"], width=5)

        # Top card
        im = self._draw_shadow_card(base_im, (110, int(430 + (1.0 - p) * 30), self.w - 110, 820))
        draw = ImageDraw.Draw(im)
        ts = shape_ar(top_title)
        tb = draw.textbbox((0, 0), ts, font=self.font_title)
        draw.text((self.w // 2 - (tb[2] - tb[0]) // 2, 480), ts, font=self.font_title, fill=self.brand["text_primary"])

        bs1 = shape_ar(top_badge)
        bb1 = draw.textbbox((0, 0), bs1, font=self.font_card)
        bw1 = bb1[2] - bb1[0]
        draw.rounded_rectangle([self.w // 2 - bw1 // 2 - 30, 610, self.w // 2 + bw1 // 2 + 30, 695], radius=20, fill=self.brand["accent_soft"])
        draw.text((self.w // 2 - bw1 // 2, 632), bs1, font=self.font_card, fill=self.brand["accent_primary"])

        # Bottom card
        im = self._draw_shadow_card(im, (110, int(1040 + (1.0 - p) * 30), self.w - 110, 1430), fill=self.brand["surface_muted"])
        draw = ImageDraw.Draw(im)
        bts = shape_ar(bottom_title)
        btb = draw.textbbox((0, 0), bts, font=self.font_title)
        draw.text((self.w // 2 - (btb[2] - btb[0]) // 2, 1090), bts, font=self.font_title, fill=self.brand["text_primary"])

        bs2 = shape_ar(bottom_badge)
        bb2 = draw.textbbox((0, 0), bs2, font=self.font_card)
        bw2 = bb2[2] - bb2[0]
        draw.rounded_rectangle([self.w // 2 - bw2 // 2 - 30, 1220, self.w // 2 + bw2 // 2 + 30, 1305], radius=20, fill=self.brand["success"])
        draw.text((self.w // 2 - bw2 // 2, 1242), bs2, font=self.font_card, fill=(255, 255, 255, 255))
        return im

    # =========================================================================
    # SCENE 5: Document-to-Project Pipeline Drop
    # =========================================================================
    def draw_doc_pipeline_drop(
        self,
        base_im: Image.Image,
        t_progress: float,
        doc_label: str,
        target_title: str,
        pills: List[str],
    ) -> Image.Image:
        p = ease_in_out_cubic(t_progress)
        draw = ImageDraw.Draw(base_im)

        # Dashed vertical path
        for y in range(620, 1020, 28):
            draw.line([(self.w // 2, y), (self.w // 2, y + 14)], fill=self.brand["accent_primary"], width=5)

        # Animated dropping document card
        doc_y = int(470 + p * 410)
        im = self._draw_shadow_card(base_im, (self.w // 2 - 110, doc_y, self.w // 2 + 110, doc_y + 220), radius=24)
        draw = ImageDraw.Draw(im)
        for line_i in range(4):
            ly = doc_y + 46 + line_i * 34
            lw = 130 if line_i < 3 else 80
            draw.rounded_rectangle([self.w // 2 - lw // 2, ly, self.w // 2 + lw // 2, ly + 12], radius=6, fill=self.brand["border"])
        dl = shape_ar(doc_label)
        dlb = draw.textbbox((0, 0), dl, font=self.font_small)
        draw.text((self.w // 2 - (dlb[2] - dlb[0]) // 2, doc_y + 178), dl, font=self.font_small, fill=self.brand["accent_primary"])

        # Target dark Project Bar at bottom
        im = self._draw_shadow_card(im, (95, 1020, self.w - 95, 1250), fill=self.brand["bg_dark"], border=self.brand["accent_primary"], border_width=3)
        draw = ImageDraw.Draw(im)
        tt = shape_ar(target_title)
        ttb = draw.textbbox((0, 0), tt, font=self.font_title)
        draw.text((self.w - 145 - (ttb[2] - ttb[0]), 1055), tt, font=self.font_title, fill=self.brand["text_on_dark"])

        px = 140
        for idx, pill in enumerate(pills[:2]):
            ps = shape_ar(pill)
            pb = draw.textbbox((0, 0), ps, font=self.font_small)
            pw = pb[2] - pb[0]
            pc = self.brand["accent_primary"] if idx == 0 else self.brand["accent_secondary"]
            draw.rounded_rectangle([px, 1150, px + pw + 36, 1205], radius=18, fill=pc)
            draw.text((px + 18, 1164), ps, font=self.font_small, fill=(255, 255, 255, 255))
            px += pw + 54
        return im

    # =========================================================================
    # SCENE 6: Checklist Card + x1 Once Badge
    # =========================================================================
    def draw_checklist_badge_card(
        self,
        base_im: Image.Image,
        t_enter: float,
        card_title: str,
        badge_text: str,
        items: List[str],
        footer_pill: str,
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        y0 = int(490 + (1.0 - p) * 50)
        im = self._draw_shadow_card(base_im, (95, y0, self.w - 95, y0 + 560))
        draw = ImageDraw.Draw(im)

        # Header
        ct = shape_ar(card_title)
        draw.text((140, y0 + 38), ct, font=self.font_card, fill=self.brand["text_primary"])
        draw.line([(130, y0 + 100), (self.w - 130, y0 + 100)], fill=self.brand["border"], width=2)

        # Floating x1 circular badge on top-right
        bx, by = self.w - 145, y0 + 10
        draw.ellipse([bx - 56, by - 56, bx + 56, by + 56], fill=self.brand["accent_primary"])
        bt = shape_ar(badge_text)
        btb = draw.textbbox((0, 0), bt, font=self.font_card)
        draw.text((bx - (btb[2] - btb[0]) // 2, by - 22), bt, font=self.font_card, fill=(255, 255, 255, 255))

        # Checklist rows
        for idx, item in enumerate(items[:3]):
            ry = y0 + 140 + idx * 115
            draw.rounded_rectangle([140, ry, self.w - 140, ry + 88], radius=18, fill=self.brand["surface_muted"])
            # Check circle
            draw.ellipse([self.w - 210, ry + 22, self.w - 166, ry + 66], fill=self.brand["success"])
            it = shape_ar(item)
            itb = draw.textbbox((0, 0), it, font=self.font_sub)
            draw.text((self.w - 235 - (itb[2] - itb[0]), ry + 28), it, font=self.font_sub, fill=self.brand["text_primary"])

        # Footer pill
        fp = shape_ar(footer_pill)
        fpb = draw.textbbox((0, 0), fp, font=self.font_sub)
        fpw = fpb[2] - fpb[0]
        draw.rounded_rectangle([self.w // 2 - fpw // 2 - 36, y0 + 610, self.w // 2 + fpw // 2 + 36, y0 + 676], radius=30, fill=self.brand["bg_dark"])
        draw.text((self.w // 2 - fpw // 2, y0 + 626), fp, font=self.font_sub, fill=self.brand["text_on_dark"])
        return im

    # =========================================================================
    # SCENE 7: Plugin / Feature Selector Card
    # =========================================================================
    def draw_plugin_selector_card(
        self,
        base_im: Image.Image,
        t_enter: float,
        header: str,
        plugins: List[Tuple[str, str]],
        active_idx: int = 0,
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        y0 = int(490 + (1.0 - p) * 50)
        im = self._draw_shadow_card(base_im, (95, y0, self.w - 95, y0 + 540))
        draw = ImageDraw.Draw(im)

        ht = shape_ar(header)
        draw.text((140, y0 + 36), ht, font=self.font_card, fill=self.brand["text_primary"])

        for idx, (pname, psub) in enumerate(plugins[:3]):
            ry = y0 + 115 + idx * 130
            is_act = idx == active_idx
            b_col = self.brand["accent_primary"] if is_act else self.brand["border"]
            draw.rounded_rectangle([135, ry, self.w - 135, ry + 105], radius=18, fill=self.brand["surface_muted"], outline=b_col, width=3 if is_act else 1)
            draw.text((170, ry + 18), pname, font=self.font_sub, fill=self.brand["text_primary"])
            draw.text((170, ry + 56), psub, font=self.font_small, fill=self.brand["text_muted"])
            # New badge
            draw.rounded_rectangle([self.w - 250, ry + 26, self.w - 165, ry + 64], radius=10, fill=self.brand["accent_soft"])
            draw.text((self.w - 232, ry + 32), "New", font=self.font_small, fill=self.brand["accent_primary"])
        return im

    # =========================================================================
    # SCENE 8: Interactive Phone Mockup + Floating Callout Pills
    # =========================================================================
    def draw_phone_mockup_interactive(
        self,
        base_im: Image.Image,
        t_enter: float,
        app_title: str,
        hero_stat: str,
        slider_pct: float = 0.65,
        callouts: Optional[List[str]] = None,
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        px0, px1 = 290, self.w - 290
        py0 = int(420 + (1.0 - p) * 60)
        py1 = py0 + 960
        im = self._draw_shadow_card(base_im, (px0, py0, px1, py1), radius=54, fill=self.brand["bg_dark"], border=self.brand["border"], border_width=6)
        draw = ImageDraw.Draw(im)

        # Inner screen
        draw.rounded_rectangle([px0 + 18, py0 + 18, px1 - 18, py1 - 18], radius=42, fill=self.brand["surface"])
        # Dynamic Island notch
        draw.rounded_rectangle([self.w // 2 - 70, py0 + 34, self.w // 2 + 70, py0 + 60], radius=13, fill=self.brand["bg_dark"])

        # App title
        at = shape_ar(app_title)
        atb = draw.textbbox((0, 0), at, font=self.font_card)
        draw.text((self.w // 2 - (atb[2] - atb[0]) // 2, py0 + 100), at, font=self.font_card, fill=self.brand["text_primary"])

        # Central showcase circle
        draw.ellipse([self.w // 2 - 120, py0 + 195, self.w // 2 + 120, py0 + 435], fill=self.brand["accent_soft"], outline=self.brand["accent_primary"], width=4)
        hs = shape_ar(hero_stat)
        hsb = draw.textbbox((0, 0), hs, font=self.font_title)
        draw.text((self.w // 2 - (hsb[2] - hsb[0]) // 2, py0 + 290), hs, font=self.font_title, fill=self.brand["accent_primary"])

        # Interactive slider
        sx0, sx1, sy = px0 + 60, px1 - 60, py0 + 540
        draw.rounded_rectangle([sx0, sy, sx1, sy + 16], radius=8, fill=self.brand["border"])
        knob_x = int(sx0 + (sx1 - sx0) * clamp01(slider_pct))
        draw.rounded_rectangle([sx0, sy, knob_x, sy + 16], radius=8, fill=self.brand["accent_primary"])
        draw.ellipse([knob_x - 18, sy - 10, knob_x + 18, sy + 26], fill=self.brand["surface"], outline=self.brand["accent_primary"], width=5)

        # CTA button inside phone
        draw.rounded_rectangle([px0 + 60, py0 + 780, px1 - 60, py0 + 860], radius=22, fill=self.brand["accent_primary"])
        btn_t = shape_ar("تنفيذ الآن")
        btb = draw.textbbox((0, 0), btn_t, font=self.font_sub)
        draw.text((self.w // 2 - (btb[2] - btb[0]) // 2, py0 + 804), btn_t, font=self.font_sub, fill=(255, 255, 255, 255))

        # Floating callout pills on sides
        if callouts:
            for idx, ctext in enumerate(callouts[:2]):
                cx_pill = 140 if idx == 0 else self.w - 140
                cy_pill = py0 + 280 + idx * 240
                cs = shape_ar(ctext)
                cb = draw.textbbox((0, 0), cs, font=self.font_sub)
                cw = cb[2] - cb[0]
                draw.rounded_rectangle([cx_pill - cw // 2 - 22, cy_pill - 22, cx_pill + cw // 2 + 22, cy_pill + 30], radius=18, fill=self.brand["bg_dark"], outline=self.brand["accent_primary"], width=2)
                draw.text((cx_pill - cw // 2, cy_pill - 10), cs, font=self.font_sub, fill=self.brand["text_on_dark"])
        return im

    # =========================================================================
    # SCENE 9: Notification Toast Sliding Over Phone
    # =========================================================================
    def draw_notification_toast_over_phone(
        self,
        base_im: Image.Image,
        t_enter: float,
        toast_title: str,
        toast_body: str,
    ) -> Image.Image:
        im = self.draw_phone_mockup_interactive(base_im, 1.0, "لوحة التحكم", "99.4%", 0.85)
        p = ease_out_back(t_enter)
        ty = int(455 - (1.0 - p) * 180)
        im = self._draw_shadow_card(im, (110, ty, self.w - 110, ty + 165), radius=28, fill=self.brand["surface"], border=self.brand["success"], border_width=4)
        draw = ImageDraw.Draw(im)

        # Green notification dot
        draw.ellipse([self.w - 190, ty + 48, self.w - 140, ty + 98], fill=self.brand["success"])
        tt = shape_ar(toast_title)
        ttb = draw.textbbox((0, 0), tt, font=self.font_card)
        draw.text((self.w - 210 - (ttb[2] - ttb[0]), ty + 36), tt, font=self.font_card, fill=self.brand["text_primary"])

        tb = shape_ar(toast_body)
        tbb = draw.textbbox((0, 0), tb, font=self.font_sub)
        draw.text((self.w - 210 - (tbb[2] - tbb[0]), ty + 94), tb, font=self.font_sub, fill=self.brand["text_muted"])
        return im

    # =========================================================================
    # SCENE 10: Comment Keyword CTA + 3-Item DM Value Card
    # =========================================================================
    def draw_comment_keyword_cta(
        self,
        base_im: Image.Image,
        t_enter: float,
        prompt_line: str,
        keyword: str,
        dm_items: List[str],
        bg_variant: str = "primary",
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        draw = ImageDraw.Draw(base_im)
        bg_c = self.brand["bg_dark"] if bg_variant == "dark" else (
            self.brand["bg_secondary"] if bg_variant == "secondary" else self.brand["bg_primary"]
        )
        txt_c = self.brand["text_on_dark"] if self._is_dark(bg_c) else self.brand["text_primary"]

        pl = shape_ar(prompt_line)
        plb = draw.textbbox((0, 0), pl, font=self.font_title)
        draw.text((self.w // 2 - (plb[2] - plb[0]) // 2, 470), pl, font=self.font_title, fill=txt_c)

        # Giant Keyword Pill
        kw = shape_ar(keyword)
        kwb = draw.textbbox((0, 0), kw, font=self.font_hero)
        kw_w = kwb[2] - kwb[0]
        ky = int(580 + (1.0 - p) * 40)
        draw.rounded_rectangle([self.w // 2 - kw_w // 2 - 70, ky, self.w // 2 + kw_w // 2 + 70, ky + 130], radius=32, fill=self.brand["accent_primary"])
        draw.text((self.w // 2 - kw_w // 2, ky + 24), kw, font=self.font_hero, fill=(255, 255, 255, 255))

        # 3-Item DM Value Card
        im = self._draw_shadow_card(base_im, (110, 790, self.w - 110, 1290))
        draw = ImageDraw.Draw(im)
        hdr = shape_ar("وهبعتلك في الرسائل:")
        hb = draw.textbbox((0, 0), hdr, font=self.font_card)
        draw.text((self.w - 150 - (hb[2] - hb[0]), 830), hdr, font=self.font_card, fill=self.brand["accent_primary"])

        for idx, item in enumerate(dm_items[:3]):
            ry = 920 + idx * 110
            draw.rounded_rectangle([145, ry, self.w - 145, ry + 86], radius=16, fill=self.brand["surface_muted"])
            it = shape_ar(item)
            itb = draw.textbbox((0, 0), it, font=self.font_sub)
            draw.text((self.w - 180 - (itb[2] - itb[0]), ry + 24), it, font=self.font_sub, fill=self.brand["text_primary"])
        return im

    # =========================================================================
    # SCENE 11: Bookmark / Follow CTA + Animated Cursor Click
    # =========================================================================
    def draw_bookmark_follow_cta(
        self,
        base_im: Image.Image,
        t_enter: float,
        action_title: str,
        button_label: str,
        sub_line: str,
        clicked: bool = True,
        bg_variant: str = "primary",
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        draw = ImageDraw.Draw(base_im)
        cx, cy = self.w // 2, int(760 + (1.0 - p) * 40)
        bg_c = self.brand["bg_dark"] if bg_variant == "dark" else (
            self.brand["bg_secondary"] if bg_variant == "secondary" else self.brand["bg_primary"]
        )

        # Bookmark vector icon
        bm_pts = [(cx - 48, cy - 170), (cx + 48, cy - 170), (cx + 48, cy - 30), (cx, cy - 68), (cx - 48, cy - 30)]
        draw.polygon(bm_pts, fill=self.brand["accent_primary"])

        at = shape_ar(action_title)
        atb = draw.textbbox((0, 0), at, font=self.font_title)
        txt_c = self.brand["text_on_dark"] if self._is_dark(bg_c) else self.brand["text_primary"]
        draw.text((cx - (atb[2] - atb[0]) // 2, cy + 10), at, font=self.font_title, fill=txt_c)

        # Action button pill
        im = self._draw_shadow_card(base_im, (cx - 240, cy + 110, cx + 240, cy + 215), radius=52, fill=self.brand["bg_dark"], border=self.brand["accent_primary"], border_width=3)
        draw = ImageDraw.Draw(im)
        bl = shape_ar(button_label)
        blb = draw.textbbox((0, 0), bl, font=self.font_card)
        draw.text((cx - (blb[2] - blb[0]) // 2, cy + 142), bl, font=self.font_card, fill=self.brand["text_on_dark"])

        # Sub line
        sl = shape_ar(sub_line)
        slb = draw.textbbox((0, 0), sl, font=self.font_sub)
        draw.text((cx - (slb[2] - slb[0]) // 2, cy + 260), sl, font=self.font_sub, fill=self.brand["accent_primary"])

        self.draw_cursor(draw, cx + 110, cy + 175, clicking=clicked, click_p=0.5 if clicked else 0.0)
        return im

    # =========================================================================
    # TRANSITIONS: Arch Wipe, Radial Wipe, Slide Push
    # =========================================================================
    @staticmethod
    def apply_transition(frame_a: Image.Image, frame_b: Image.Image, progress: float, mode: str = "arch_wipe") -> Image.Image:
        p = ease_in_out_cubic(progress)
        w, h = frame_a.size
        if mode == "slide_push":
            offset = int(w * p)
            out = Image.new("RGBA", (w, h))
            out.paste(frame_a, (-offset, 0))
            out.paste(frame_b, (w - offset, 0))
            return out
        mask = Image.new("L", (w, h), 0)
        mdraw = ImageDraw.Draw(mask)
        if mode == "radial_wipe":
            r = int(math.hypot(w, h) * 0.65 * p)
            mdraw.ellipse([w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r], fill=255)
        else:  # arch_wipe (like Reel 1)
            top_y = int(h * (1.0 - p))
            arch_h = int(280 * math.sin(p * math.pi))
            mdraw.ellipse([-120, top_y - arch_h, w + 120, h + 400], fill=255)
        return Image.composite(frame_b, frame_a, mask)
