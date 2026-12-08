from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from pathlib import Path

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

font_hero = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 68)
font_title = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 50)
font_subtitle = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 36)

# Test how bullets currently look
bullets = [
    "وداعا لـ this.env و useSubEnv()",
    "أهلا بـ providePlugins() و usePlugin()",
    "بنية برمجية Type-Safe ونظيفة تماما"
]
for b in bullets:
    print("RAW:", b)
    print("SHAPED:", shape_ar(f"• {b}"))
