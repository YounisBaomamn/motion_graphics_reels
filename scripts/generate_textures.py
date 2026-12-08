"""
Generate seamless editorial textures (paper_grain.png, film_grain.png, warm_leak.png)
inside D:\\motion_graphics_reels\\remotion_studio\\public\\textures\\
"""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT_DIR = Path(r"D:\motion_graphics_reels\remotion_studio\public\textures")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_paper_grain(w: int = 1080, h: int = 1920):
    rng = np.random.default_rng(42)
    noise = rng.normal(242, 10, (h, w)).clip(210, 255).astype(np.uint8)
    rgb = np.stack([noise, (noise * 0.98).astype(np.uint8), (noise * 0.94).astype(np.uint8)], axis=-1)
    img = Image.fromarray(rgb, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.6))
    img.save(OUT_DIR / "paper_grain.png", optimize=True)


def make_film_grain(w: int = 1080, h: int = 1920):
    rng = np.random.default_rng(99)
    noise = rng.normal(128, 28, (h, w)).clip(0, 255).astype(np.uint8)
    alpha = np.full((h, w), 36, dtype=np.uint8)
    rgba = np.stack([noise, noise, noise, alpha], axis=-1)
    img = Image.fromarray(rgba, mode="RGBA")
    img.save(OUT_DIR / "film_grain.png", optimize=True)


def make_warm_leak(w: int = 1080, h: int = 1920):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((-220, -180, 620, 680), fill=(245, 158, 11, 72))
    draw.ellipse((520, 1280, 1320, 2120), fill=(200, 75, 49, 64))
    img = img.filter(ImageFilter.GaussianBlur(radius=140))
    img.save(OUT_DIR / "warm_leak.png", optimize=True)


if __name__ == "__main__":
    make_paper_grain()
    make_film_grain()
    make_warm_leak()
    print(f"Generated 3 editorial textures in {OUT_DIR}")
