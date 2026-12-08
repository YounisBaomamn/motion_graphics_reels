import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")

from render_final_reel import Owl3MigrationReelEngine

engine = Owl3MigrationReelEngine()
im = Image.new("RGB", (engine.W, engine.H), (15, 12, 19))
draw = ImageDraw.Draw(im)

# Render Scene 0 at rel_t = 5.5s (full animation state)
engine.render_scene_0(im, draw, rel_t=5.5, dur=6.0)

out_p = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\scene0_rtl_preview.png"
im.save(out_p)
print(f"Saved preview to {out_p}")
