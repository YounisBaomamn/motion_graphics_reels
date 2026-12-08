import sys
from pathlib import Path
from PIL import Image, ImageDraw

project_dir = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
sys.path.append(str(project_dir))
from render_final_reel import Owl3MigrationReelEngine

engine = Owl3MigrationReelEngine()

# Test Scene 1 at t=5.0s (both windows open with JS/TS icons)
im1 = Image.new("RGBA", (1080, 1920), (14, 11, 18, 255))
draw1 = ImageDraw.Draw(im1)
engine.render_scene_1(im1, draw1, 5.0, 15.0)
im1.save(str(project_dir / "verify_frames" / "test_upgrade_scene1.png"))
print("Scene 1 frame rendered successfully!")

# Test Scene 3 at t=6.5s (all 4 pillars with tech icons)
im3 = Image.new("RGBA", (1080, 1920), (14, 11, 18, 255))
draw3 = ImageDraw.Draw(im3)
engine.render_scene_3(im3, draw3, 6.5, 15.0)
im3.save(str(project_dir / "verify_frames" / "test_upgrade_scene3.png"))
print("Scene 3 frame rendered successfully!")
