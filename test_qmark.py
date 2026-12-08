from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from pathlib import Path

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
font_hero = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 58)

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

im = Image.new("RGB", (1080, 400), (15, 12, 22))
draw = ImageDraw.Draw(im)

draw.text((540, 100), shape_ar("جاهز لتطوير Odoo 20؟"), font=font_hero, fill=(255, 255, 255), anchor="mm")
draw.text((540, 200), shape_ar("؟" + " " + "جاهز لتطوير Odoo 20"), font=font_hero, fill=(255, 255, 255), anchor="mm")
draw.text((540, 300), shape_ar("جاهز لتطوير Odoo 20") + " ؟", font=font_hero, fill=(255, 255, 255), anchor="mm")

im.save(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames\test_qmark.png")
