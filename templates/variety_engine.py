# -*- coding: utf-8 -*-
"""
Anti-Repetition Variety Engine & New Diverse Visual Styles
Extends BrandSceneStudio with 4 distinct visual languages (HUD Tech Scanner,
Kinetic Big-Number Impact, Paper-Cut Editorial Collage, 3D Podium Spotlight)
plus Green Screen overlay compositing and ReelVarietyManager to prevent
consecutive Reels from ever sharing the same template, hook, or motion pattern.
"""

import json
import math
import random
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from templates.scene_library import (
    BASE_DIR,
    FONT_CAIRO,
    FONT_IBM,
    BrandSceneStudio,
    clamp01,
    ease_in_out_cubic,
    ease_out_back,
    ease_out_cubic,
    shape_ar,
)

HISTORY_PATH = BASE_DIR / "templates" / "reel_history.json"
CATALOG_PATH = BASE_DIR / "assets" / "overlays" / "catalog.json"

ALL_IDENTITIES = [
    "younis_editorial",
    "satr_teal_gold",
    "espresso_luxury",
    "odoo_enterprise",
]

OPENING_HOOKS = [
    "hud_tech_scanner",
    "kinetic_big_number",
    "editorial_papercut_collage",
    "podium_spotlight_card",
    "chat_typing_hook",
    "chat_pain_stack",
]

BODY_SCENES = [
    "hud_tech_scanner",
    "kinetic_big_number",
    "editorial_papercut_collage",
    "podium_spotlight_card",
    "isometric_workspace",
    "split_comparison",
    "doc_pipeline_drop",
    "checklist_badge_card",
    "plugin_selector_card",
    "phone_mockup_interactive",
    "notification_toast_over_phone",
]

CTA_SCENES = [
    "comment_keyword_cta",
    "bookmark_follow_cta",
    "podium_spotlight_card",
]

TRANSITIONS = ["arch_wipe", "radial_wipe", "slide_push"]


class DiverseSceneStudio(BrandSceneStudio):
    """Extended studio with 4 new non-macOS visual styles + Green Screen overlay support."""

    def __init__(self, identity_name: Optional[str] = None, width: int = 1080, height: int = 1920):
        super().__init__(identity_name=identity_name, width=width, height=height)
        self.font_mega = ImageFont.truetype(FONT_IBM, 150)
        self.font_mono = ImageFont.truetype(FONT_CAIRO, 22)

    # -------------------------------------------------------------------------
    # NEW STYLE 1: HUD Tech Scanner (Futuristic Grid + Scanning Laser + Nodes)
    # -------------------------------------------------------------------------
    def draw_hud_tech_scanner(
        self,
        base_im: Image.Image,
        t_enter: float,
        scan_progress: float,
        header_tag: str,
        center_title: str,
        nodes: List[Tuple[str, str]],
        bg_variant: str = "dark",
    ) -> Image.Image:
        p = ease_out_cubic(t_enter)
        im = base_im.copy()
        draw = ImageDraw.Draw(im)

        accent = self.brand["accent_primary"]
        accent2 = self.brand["accent_secondary"]
        is_dark = bg_variant == "dark" or self._is_dark(self.brand["bg_primary"])
        txt_c = self.brand["text_on_dark"] if is_dark else self.brand["text_primary"]
        grid_c = (accent2[0], accent2[1], accent2[2], 38)

        # Tech blueprint grid
        for gx in range(90, self.w, 90):
            draw.line([(gx, 420), (gx, 1460)], fill=grid_c, width=1)
        for gy in range(420, 1460, 90):
            draw.line([(90, gy), (self.w - 90, gy)], fill=grid_c, width=1)

        # Corner HUD brackets
        bx1, by1, bx2, by2 = 80, 440, self.w - 80, 1420
        blen = int(55 * p)
        for (cx, cy, dx, dy) in [(bx1, by1, 1, 1), (bx2, by1, -1, 1), (bx1, by2, 1, -1), (bx2, by2, -1, -1)]:
            draw.line([(cx, cy), (cx + dx * blen, cy)], fill=accent, width=5)
            draw.line([(cx, cy), (cx, cy + dy * blen)], fill=accent, width=5)

        # Animated horizontal laser scan line
        scan_y = int(by1 + (by2 - by1) * (scan_progress % 1.0))
        draw.line([(bx1 + 10, scan_y), (bx2 - 10, scan_y)], fill=accent2, width=3)

        # Header telemetry tag
        ht = shape_ar(header_tag)
        htb = draw.textbbox((0, 0), ht, font=self.font_mono)
        draw.text((self.w // 2 - (htb[2] - htb[0]) // 2, 470), ht, font=self.font_mono, fill=accent2)

        # Center title
        ct = shape_ar(center_title)
        ctb = draw.textbbox((0, 0), ct, font=self.font_title)
        draw.text((self.w // 2 - (ctb[2] - ctb[0]) // 2, 530), ct, font=self.font_title, fill=txt_c)

        # Radial/stacked HUD module nodes
        start_y = 660
        for idx, (label, val) in enumerate(nodes[:4]):
            np_prog = ease_out_back(clamp01((t_enter - idx * 0.12) / 0.5))
            if np_prog <= 0.02:
                continue
            ny = start_y + idx * 175
            card_fill = (38, 44, 54, 235) if is_dark else self.brand["surface"]
            im = self._draw_shadow_card(
                im,
                (140, ny, self.w - 140, ny + 135),
                radius=18,
                fill=card_fill,
                border=accent2 if idx == 0 else self.brand["border"],
                border_width=2,
            )
            draw = ImageDraw.Draw(im)
            # Status LED dot
            draw.ellipse([175, ny + 52, 199, ny + 76], fill=self.brand["success"] if idx % 2 == 0 else accent)
            lb = shape_ar(label)
            lbb = draw.textbbox((0, 0), lb, font=self.font_card)
            draw.text((self.w - 180 - (lbb[2] - lbb[0]), ny + 26), lb, font=self.font_card, fill=txt_c)

            vl = shape_ar(val)
            vlb = draw.textbbox((0, 0), vl, font=self.font_sub)
            draw.text((self.w - 180 - (vlb[2] - vlb[0]), ny + 76), vl, font=self.font_sub, fill=accent2)

        return im

    # -------------------------------------------------------------------------
    # NEW STYLE 2: Kinetic Big-Number Impact (Giant Stat + Progress Ring)
    # -------------------------------------------------------------------------
    def draw_kinetic_big_number(
        self,
        base_im: Image.Image,
        t_enter: float,
        number_text: str,
        unit_label: str,
        sub_caption: str,
        ring_ratio: float = 0.88,
        bg_variant: str = "primary",
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        im = base_im.copy()
        draw = ImageDraw.Draw(im)
        cx, cy = self.w // 2, 860
        radius = int(280 * clamp01(p))

        accent = self.brand["accent_primary"]
        accent2 = self.brand["accent_secondary"]
        bg_c = self.brand["bg_dark"] if bg_variant == "dark" else (
            self.brand["bg_secondary"] if bg_variant == "secondary" else self.brand["bg_primary"]
        )
        txt_c = self.brand["text_on_dark"] if self._is_dark(bg_c) else self.brand["text_primary"]

        if radius > 20:
            # Track ring
            draw.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=0, end=360, fill=self.brand["border"], width=22)
            # Active animated arc
            end_deg = -90 + int(360 * ring_ratio * ease_out_cubic(t_enter))
            draw.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=-90, end=end_deg, fill=accent, width=26)

        # Giant number
        nb = draw.textbbox((0, 0), number_text, font=self.font_mega)
        nw, nh = nb[2] - nb[0], nb[3] - nb[1]
        draw.text((cx - nw // 2, cy - nh // 2 - 30), number_text, font=self.font_mega, fill=accent)

        # Unit label inside/below ring
        ul = shape_ar(unit_label)
        ulb = draw.textbbox((0, 0), ul, font=self.font_title)
        draw.text((cx - (ulb[2] - ulb[0]) // 2, cy + 75), ul, font=self.font_title, fill=txt_c)

        # Sub caption pill below
        im = self._draw_shadow_card(
            im,
            (150, 1220, self.w - 150, 1340),
            radius=28,
            fill=self.brand["surface"],
            border=accent2,
            border_width=2,
        )
        draw = ImageDraw.Draw(im)
        sc = shape_ar(sub_caption)
        scb = draw.textbbox((0, 0), sc, font=self.font_card)
        draw.text((cx - (scb[2] - scb[0]) // 2, 1256), sc, font=self.font_card, fill=self.brand["text_primary"])
        return im

    # -------------------------------------------------------------------------
    # NEW STYLE 3: Paper-Cut Editorial Collage (Tilted Cards + Tape Accents)
    # -------------------------------------------------------------------------
    def draw_editorial_papercut_collage(
        self,
        base_im: Image.Image,
        t_enter: float,
        cards: List[Tuple[str, str]],
        stamp_text: str = "جديد",
        bg_variant: str = "secondary",
    ) -> Image.Image:
        im = base_im.copy()
        angles = [-3.5, 2.8, -2.0]
        y_positions = [500, 790, 1080]

        for idx, (title, desc) in enumerate(cards[:3]):
            p = ease_out_back(clamp01((t_enter - idx * 0.15) / 0.55))
            if p <= 0.02:
                continue
            card_w, card_h = 820, 230
            card_img = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
            cdraw = ImageDraw.Draw(card_img)
            cdraw.rounded_rectangle(
                [0, 0, card_w - 1, card_h - 1],
                radius=20,
                fill=self.brand["surface"],
                outline=self.brand["border"],
                width=3,
            )
            # Tape strip at top center
            tape_c = self.brand["accent_soft"]
            cdraw.rectangle([card_w // 2 - 70, 0, card_w // 2 + 70, 24], fill=tape_c)

            t_sh = shape_ar(title)
            tb = cdraw.textbbox((0, 0), t_sh, font=self.font_title)
            cdraw.text((card_w - 48 - (tb[2] - tb[0]), 46), t_sh, font=self.font_title, fill=self.brand["accent_primary"])

            d_sh = shape_ar(desc)
            db = cdraw.textbbox((0, 0), d_sh, font=self.font_sub)
            cdraw.text((card_w - 48 - (db[2] - db[0]), 124), d_sh, font=self.font_sub, fill=self.brand["text_primary"])

            rot = card_img.rotate(angles[idx] * p, expand=True, resample=Image.Resampling.BICUBIC)
            dest_x = (self.w - rot.width) // 2
            dest_y = int(y_positions[idx] + (1.0 - p) * 90)
            im.alpha_composite(rot, dest=(dest_x, dest_y))

        # Diagonal stamp badge
        if t_enter > 0.4:
            sp = ease_out_back(clamp01((t_enter - 0.4) / 0.4))
            draw = ImageDraw.Draw(im)
            st = shape_ar(stamp_text)
            stb = draw.textbbox((0, 0), st, font=self.font_card)
            bw = (stb[2] - stb[0]) + 60
            bx = 130
            by = 440
            im = self._draw_shadow_card(
                im,
                (bx, by, bx + bw, by + 76),
                radius=38,
                fill=self.brand["accent_primary"],
            )
            draw = ImageDraw.Draw(im)
            draw.text((bx + 30, by + 16), st, font=self.font_card, fill=self.brand["text_on_dark"])

        return im

    # -------------------------------------------------------------------------
    # NEW STYLE 4: 3D Podium Spotlight Card (Pedestal + Floating Feature)
    # -------------------------------------------------------------------------
    def draw_podium_spotlight_card(
        self,
        base_im: Image.Image,
        t_enter: float,
        float_phase: float,
        badge_text: str,
        hero_title: str,
        hero_subtitle: str,
        bg_variant: str = "dark",
    ) -> Image.Image:
        p = ease_out_back(t_enter)
        im = base_im.copy()
        draw = ImageDraw.Draw(im)
        cx = self.w // 2

        # Glowing 3D podium ellipse at bottom of stage
        podium_y = 1230
        accent = self.brand["accent_primary"]
        accent2 = self.brand["accent_secondary"]
        draw.ellipse([cx - 330, podium_y - 45, cx + 330, podium_y + 75], fill=(accent[0], accent[1], accent[2], 55))
        draw.ellipse([cx - 260, podium_y - 25, cx + 260, podium_y + 45], fill=self.brand["surface_muted"], outline=accent, width=3)

        # Floating hero card levitating above podium
        bob_y = int(math.sin(float_phase * 2.0 * math.pi) * 14)
        card_top = int(600 + (1.0 - p) * 120) + bob_y
        im = self._draw_shadow_card(
            im,
            (130, card_top, self.w - 130, card_top + 480),
            radius=32,
            fill=self.brand["surface"],
            border=accent,
            border_width=3,
        )
        draw = ImageDraw.Draw(im)

        # Top badge
        bt = shape_ar(badge_text)
        btb = draw.textbbox((0, 0), bt, font=self.font_sub)
        bw = (btb[2] - btb[0]) + 56
        draw.rounded_rectangle([cx - bw // 2, card_top + 55, cx + bw // 2, card_top + 115], radius=30, fill=self.brand["accent_soft"])
        draw.text((cx - (btb[2] - btb[0]) // 2, card_top + 68), bt, font=self.font_sub, fill=accent)

        # Hero title
        ht = shape_ar(hero_title)
        htb = draw.textbbox((0, 0), ht, font=self.font_hero)
        draw.text((cx - (htb[2] - htb[0]) // 2, card_top + 175), ht, font=self.font_hero, fill=self.brand["text_primary"])

        # Hero subtitle
        hs = shape_ar(hero_subtitle)
        hsb = draw.textbbox((0, 0), hs, font=self.font_card)
        draw.text((cx - (hsb[2] - hsb[0]) // 2, card_top + 305), hs, font=self.font_card, fill=accent2)

        return im


class ReelVarietyManager:
    """Guarantees no two consecutive Reels repeat the same identity, hook, or scene flow."""

    def __init__(self, history_path: Path = HISTORY_PATH):
        self.history_path = history_path

    def load_history(self) -> List[Dict]:
        if self.history_path.exists():
            return json.loads(self.history_path.read_text(encoding="utf-8")).get("reels", [])
        return []

    def save_history(self, reels: List[Dict]) -> None:
        self.history_path.write_text(json.dumps({"reels": reels}, indent=2, ensure_ascii=False), encoding="utf-8")

    def available_overlays(self) -> List[str]:
        if CATALOG_PATH.exists():
            return list(json.loads(CATALOG_PATH.read_text(encoding="utf-8")).get("overlays", {}).keys())
        return []

    def pick_fresh_blueprint(self, num_scenes: int = 5) -> Dict:
        """Select a fresh, non-repeating Reel blueprint based on recent history."""
        history = self.load_history()
        last = history[-1] if history else {}

        # Rotate identity
        last_id = last.get("identity")
        id_choices = [i for i in ALL_IDENTITIES if i != last_id]
        identity = random.choice(id_choices)

        # Rotate opening hook
        last_hook = last.get("opening_hook")
        hook_choices = [h for h in OPENING_HOOKS if h != last_hook]
        opening_hook = random.choice(hook_choices)

        # Pick diverse body scenes without back-to-back repeats
        last_scenes = set(last.get("scenes", [])[:2])
        pool = [s for s in BODY_SCENES if s != opening_hook and s not in last_scenes]
        if len(pool) < num_scenes - 2:
            pool = [s for s in BODY_SCENES if s != opening_hook]
        body = random.sample(pool, k=max(1, num_scenes - 2))

        cta = random.choice([c for c in CTA_SCENES if c != last.get("cta")])
        scenes = [opening_hook] + body + [cta]

        # Pick overlays
        overlays = self.available_overlays()
        chosen_overlays = random.sample(overlays, k=min(3, len(overlays))) if overlays else []

        return {
            "identity": identity,
            "opening_hook": opening_hook,
            "scenes": scenes,
            "cta": cta,
            "transitions": [random.choice(TRANSITIONS) for _ in range(len(scenes) - 1)],
            "overlays": chosen_overlays,
        }

    def record_reel(self, reel_name: str, blueprint: Dict) -> None:
        history = self.load_history()
        history.append({"name": reel_name, **blueprint})
        self.save_history(history[-20:])
