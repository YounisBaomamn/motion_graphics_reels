import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")

from render_final_reel import Owl3MigrationReelEngine

engine = Owl3MigrationReelEngine()
im = Image.new("RGB", (engine.W, engine.H), (15, 12, 19))
draw = ImageDraw.Draw(im)

# Render Scene 1 at rel_t = 6.0s (full animation state)
engine.render_scene_1(im, draw, rel_t=6.0, dur=7.0)

out_p = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\scene1_engine_preview.png"
im.save(out_p)
print(f"Saved Scene 1 preview to {out_p}")
