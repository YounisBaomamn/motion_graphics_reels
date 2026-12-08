from PIL import Image
from pathlib import Path

icons_dir = Path(r"D:\motion_graphics_reels\assets\icons\png")
images_dir = Path(r"D:\motion_graphics_reels\assets\images")

for name in ["odoo.png", "javascript.png", "typescript.png", "zap.png", "shield_check.png"]:
    p = icons_dir / name
    img = Image.open(p)
    print(f"Icon {name}: {img.size}, mode: {img.mode}")

owl_p = images_dir / "owl_pure_clean.png"
owl_img = Image.open(owl_p)
print("OWL Mascot:", owl_img.size, owl_img.mode)
