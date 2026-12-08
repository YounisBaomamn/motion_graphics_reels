import sys
from pathlib import Path
from PIL import Image, ImageDraw

project_dir = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
sys.path.append(str(project_dir))
from render_final_reel import Owl3MigrationReelEngine

engine = Owl3MigrationReelEngine()

im0 = Image.new("RGBA", (1080, 1920), (14, 11, 18, 255))
draw0 = ImageDraw.Draw(im0)
engine.render_scene_0(im0, draw0, 2.0, 10.0)
im0.save(str(project_dir / "verify_frames" / "test_upgrade_scene0.png"))
print("Scene 0 test frame saved!")
