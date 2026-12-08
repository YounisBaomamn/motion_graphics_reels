from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 34)

# Test different ways to format "تحديث تقني في Odoo 20"
test_strings = [
    "تحديث تقني في Odoo 20",
    "تحديث تقني في 20 Odoo",
    "تحديث تقني في \u200eOdoo 20",
    "تحديث تقني في \u202bOdoo 20\u202c",
]

for s in test_strings:
    reshaped = arabic_reshaper.reshape(s)
    bidi_t = get_display(reshaped)
    print("INPUT: ", repr(s))
    print("BIDI:  ", repr(bidi_t))
    print("---")
