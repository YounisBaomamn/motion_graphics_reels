from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from pathlib import Path

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

def draw_rounded_rect(draw, bbox, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=outline, width=width)

font_hero = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 68)
font_subtitle = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 36)
font_num = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 42)
font_card_title = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 34)
font_card_desc = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 25)

pillars = [
    ("Modular & Isolated", "عزل تام للاعتماديات بدون تداخل المكونات أو تسريب البيانات.", (147, 51, 234), (52, 211, 153)),
    ("Type-Safe & Predictable", "تتبع صريح لكل كائن وحالته مع توافقية ممتازة مع أدوات الفحص البرمجي.", (34, 197, 94), (52, 211, 153)),
    ("Zero Global State Chaos", "وداعاً لفوضى الكائنات العامة المشتركة وتسهيل اختبار وصيانة الكود.", (59, 130, 246), (96, 165, 250)),
    ("Global Services Reimagined", "خدمات النظام الأساسية أصبحت Plugins تضمن كفاءة وسرعة فائقة.", (245, 158, 11), (251, 191, 36))
]

def render_scene3_test(layout_mode: str, out_path: str):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), (15, 12, 22))
    draw = ImageDraw.Draw(im)
    
    # Header
    hy = 220
    h1 = shape_ar("الأثر التقني في Odoo 20")
    h1_w = font_hero.getbbox(h1)[2]
    draw.text((W - 80 - h1_w, hy), h1, font=font_hero, fill=(255, 255, 255))
    
    h2 = shape_ar("لماذا هذا التحول ضروري لمستقبل النظام؟")
    h2_w = font_subtitle.getbbox(h2)[2]
    draw.text((W - 80 - h2_w, hy + 90), h2, font=font_subtitle, fill=(245, 158, 11))
    
    cw = 940
    ch = 200
    cx = (W - cw) // 2
    start_y = 470
    gap = 35
    
    for i, (p_title, p_desc, cir_clr, title_clr) in enumerate(pillars):
        cy = start_y + i * (ch + gap)
        
        # Card Background
        draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=26, fill=(24, 20, 32), outline=(50, 42, 65), width=2)
        
        if layout_mode == "rtl_circle_right":
            # Circle on the RIGHT (Natural Arabic flow)
            cir_d = 76
            cir_x = cx + cw - 35 - cir_d
            cir_y = cy + (ch - cir_d) // 2
            draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=cir_clr)
            draw.text((cir_x + cir_d // 2, cir_y + cir_d // 2), str(i + 1), font=font_num, fill=(255, 255, 255), anchor="mm")
            
            # Texts aligned to the right, just to the left of circle
            text_right = cir_x - 28
            
            # Title
            t_w = font_card_title.getbbox(p_title)[2]
            draw.text((text_right - t_w, cy + 42), p_title, font=font_card_title, fill=title_clr)
            
            # Desc
            sh_desc = shape_ar(p_desc)
            d_w = font_card_desc.getbbox(sh_desc)[2]
            draw.text((text_right - d_w, cy + 112), sh_desc, font=font_card_desc, fill=(240, 240, 245))
            
        elif layout_mode == "circle_left_properly_bounded":
            # Circle on LEFT, but text properly bounded inside card
            cir_d = 76
            cir_x = cx + 35
            cir_y = cy + (ch - cir_d) // 2
            draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=cir_clr)
            draw.text((cir_x + cir_d // 2, cir_y + cir_d // 2), str(i + 1), font=font_num, fill=(255, 255, 255), anchor="mm")
            
            tx = cir_x + cir_d + 30
            # Title
            draw.text((tx, cy + 42), p_title, font=font_card_title, fill=title_clr)
            
            # Desc (Left-aligned or within bounds)
            sh_desc = shape_ar(p_desc)
            draw.text((tx, cy + 112), sh_desc, font=font_card_desc, fill=(240, 240, 245))
            
    im.save(out_path)
    print("Saved:", out_path)

render_scene3_test("rtl_circle_right", r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames\test_scene3_rtl.png")
render_scene3_test("circle_left_properly_bounded", r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames\test_scene3_ltr.png")
