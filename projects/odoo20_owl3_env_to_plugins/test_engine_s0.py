# -*- coding: utf-8 -*-
from pathlib import Path
from PIL import Image, ImageDraw
import sys

sys.path.append(r"d:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
from render_final_reel import Owl3MigrationReelEngine

engine = Owl3MigrationReelEngine()

# Test at t=0.6s (card empty), t=3.8s (card full), t=8.5s (3 cards visible)
for t, name in [(0.6, "engine_s0_empty.png"), (3.8, "engine_s0_card_ready.png"), (8.5, "engine_s0_full.png")]:
    im = Image.new("RGB", (1080, 1920), (15, 12, 19))
    draw = ImageDraw.Draw(im)
    engine.render_scene_0(im, draw, t, 10.85)
    out_p = Path(rf"d:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\{name}")
    im.save(out_p)
    print("Saved:", out_p)
