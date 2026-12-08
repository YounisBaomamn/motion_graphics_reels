from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from pathlib import Path

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

test_bullets = [
    "وداعاً لمتغير this.env والدوال القديمة",
    "أهلاً بنظام Plugins الصريح والمباشر",
    "كود منظم بالكامل و Type-Safe للمستقبل"
]

for b in test_bullets:
    print("RAW:", b)
    print("SHAPED:", shape_ar(f"• {b}"))
