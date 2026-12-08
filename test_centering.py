import os
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
font_code_bold = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
font_subtitle = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)

def shape_ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

def draw_rounded_rect(draw, bbox, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=outline, width=width)

# Option A: Both Centered
# Option B: Badges Centered, Text on Right (or matching)
# Option C: Badges on Right, Text on Right (RTL badges: [new_pill] <-- [old_pill]) - wait, English code reads LTR so [old] -> [new] is natural.

def render_option(mode: str, out_path: str):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), (15, 12, 22))
    draw = ImageDraw.Draw(im)
    
    # Title
    h1 = shape_ar("قواعد الاستبدال في كودك")
    h1_w = font_subtitle.getbbox(h1)[2]
    draw.text((W - 80 - h1_w, 220), h1, font=font_subtitle, fill=(255, 255, 255))
    
    rules = [
        ("this.env", "REMOVED", "لا وجود لمتغير env السحري بعد الآن", (239, 68, 68)),
        ("useSubEnv()", "providePlugins()", "استبدال تزويد البيئة بالبلج إنز المعرفة", (216, 180, 254)),
        ("useEnv()", "usePlugin()", "الوصول المباشر والصريح لمثيلات البلج إن", (52, 211, 153)),
        ("Services", "Global Plugins", "ترحيل الخدمات العامة إلى Global Plugins", (245, 158, 11)),
    ]
    
    start_y = 470
    cw = 920
    ch = 220
    cx = (W - cw) // 2
    
    for i, (old_t, new_t, desc, clr) in enumerate(rules):
        cy = start_y + i * 255
        draw_rounded_rect(draw, (cx, cy, cx + cw, cy + ch), radius=26, fill=(24, 20, 32), outline=(50, 42, 65), width=2)
        
        old_bbox = font_code_bold.getbbox(old_t)
        old_txt_w = old_bbox[2] - old_bbox[0]
        old_pill_w = max(150, old_txt_w + 50)
        pill_h = 58
        pill_y = cy + 34
        
        new_bbox = font_code_bold.getbbox(new_t)
        new_txt_w = new_bbox[2] - new_bbox[0]
        new_pill_w = max(160, new_txt_w + 50)
        
        arrow_w = 48
        gap = 22
        total_pills_w = old_pill_w + gap + arrow_w + gap + new_pill_w
        
        if mode == "centered_all":
            # Badges centered
            group_x = (W - total_pills_w) // 2
            old_x1 = group_x
            arrow_x1 = old_x1 + old_pill_w + gap
            arrow_x2 = arrow_x1 + arrow_w
            new_x1 = arrow_x2 + gap
            
            # Draw old pill
            draw_rounded_rect(draw, (old_x1, pill_y, old_x1 + old_pill_w, pill_y + pill_h), radius=16, fill=(45, 30, 40), outline=(80, 50, 70), width=1)
            draw.text((old_x1 + old_pill_w // 2, pill_y + pill_h // 2), old_t, font=font_code_bold, fill=(240, 150, 150), anchor="mm")
            
            # Arrow
            ay = pill_y + pill_h // 2
            draw.line([(arrow_x1, ay), (arrow_x2, ay)], fill=(160, 150, 180), width=4)
            draw.polygon([(arrow_x2, ay), (arrow_x2 - 10, ay - 10), (arrow_x2 - 10, ay + 10)], fill=(160, 150, 180))
            
            # Draw new pill
            new_text_fill = (0, 0, 0) if clr in [(245, 158, 11), (52, 211, 153)] else (255, 255, 255)
            draw_rounded_rect(draw, (new_x1, pill_y, new_x1 + new_pill_w, pill_y + pill_h), radius=16, fill=clr)
            draw.text((new_x1 + new_pill_w // 2, pill_y + pill_h // 2), new_t, font=font_code_bold, fill=new_text_fill, anchor="mm")
            
            # Text Centered
            desc_ar = shape_ar(f"• {desc}")
            draw.text((W // 2, cy + 145), desc_ar, font=font_subtitle, fill=(255, 255, 255), anchor="mm")
            
        elif mode == "badges_center_text_right":
            # Badges centered
            group_x = (W - total_pills_w) // 2
            old_x1 = group_x
            arrow_x1 = old_x1 + old_pill_w + gap
            arrow_x2 = arrow_x1 + arrow_w
            new_x1 = arrow_x2 + gap
            
            draw_rounded_rect(draw, (old_x1, pill_y, old_x1 + old_pill_w, pill_y + pill_h), radius=16, fill=(45, 30, 40), outline=(80, 50, 70), width=1)
            draw.text((old_x1 + old_pill_w // 2, pill_y + pill_h // 2), old_t, font=font_code_bold, fill=(240, 150, 150), anchor="mm")
            
            ay = pill_y + pill_h // 2
            draw.line([(arrow_x1, ay), (arrow_x2, ay)], fill=(160, 150, 180), width=4)
            draw.polygon([(arrow_x2, ay), (arrow_x2 - 10, ay - 10), (arrow_x2 - 10, ay + 10)], fill=(160, 150, 180))
            
            new_text_fill = (0, 0, 0) if clr in [(245, 158, 11), (52, 211, 153)] else (255, 255, 255)
            draw_rounded_rect(draw, (new_x1, pill_y, new_x1 + new_pill_w, pill_y + pill_h), radius=16, fill=clr)
            draw.text((new_x1 + new_pill_w // 2, pill_y + pill_h // 2), new_t, font=font_code_bold, fill=new_text_fill, anchor="mm")
            
            # Text Right Aligned
            desc_ar = shape_ar(f"• {desc}")
            dw = font_subtitle.getbbox(desc_ar)[2]
            draw.text((cx + cw - 50 - dw, cy + 130), desc_ar, font=font_subtitle, fill=(255, 255, 255))

    im.save(out_path)
    print("Saved:", out_path)

render_option("centered_all", r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames\compare_centered_all.png")
render_option("badges_center_text_right", r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames\compare_badges_center_text_right.png")
