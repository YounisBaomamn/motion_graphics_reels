# -*- coding: utf-8 -*-
from pathlib import Path
from PIL import Image, ImageDraw
import sys

sys.path.append(r"d:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
from render_final_reel import Owl3MigrationReelEngine

engine = Owl3MigrationReelEngine()
im = Image.new("RGB", (1080, 1920), (15, 12, 19))
draw = ImageDraw.Draw(im)

# Render Scene 1 at t=6.0 (fully transitioned)
engine.render_scene_1(im, draw, 6.0, 12.0)

out_p = Path(r"d:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\scene1_verified.png")
im.save(out_p)
print(f"Saved: {out_p}")
