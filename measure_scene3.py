from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from pathlib import Path

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

font_title = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 36)
font_desc = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 26)

pillars = [
    ("Modular & Isolated", "عزل تام للاعتماديات بدون تداخل المكونات أو تسريب البيانات"),
    ("Type-Safe & Predictable", "تتبع صريح لكل كائن وحالته مع توافقية ممتازة مع الفحص البرمجي"),
    ("Zero Global State Chaos", "وداعاً لفوضى الكائنات العامة وتسهيل صيانة واختبار الكود"),
    ("Global Services Reimagined", "خدمات النظام أصبحت Plugins تضمن أداءً وسرعة فائقة في الواجهة")
]

avail_w = 720
for title, desc in pillars:
    tw = font_title.getbbox(title)[2]
    sh_desc = shape_ar(desc)
    dw = font_desc.getbbox(sh_desc)[2]
    print(f"Title '{title}': w={tw}px | Desc: w={dw}px (avail: {avail_w}px)")
