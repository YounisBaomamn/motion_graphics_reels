from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

fonts_dir = Path(r"D:\motion_graphics_reels\assets\fonts")
font_badge = ImageFont.truetype(str(fonts_dir / "IBMPlexSansArabic-Bold.ttf"), 26)
font_subtitle = ImageFont.truetype(str(fonts_dir / "IBMPlexSansArabic-Bold.ttf"), 30)

W, H = 600, 400
im = Image.new("RGB", (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

def draw_badge_centered_perfect(draw, center_x, center_y, text, bg_color, text_color=(255, 255, 255), dot_color=None):
    bbox = font_badge.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    
    pad_x = 24
    pad_y = 12
    dot_d = 10 if dot_color else 0
    dot_gap = 12 if dot_color else 0
    
    total_content_w = dot_d + dot_gap + tw
    pill_w = total_content_w + pad_x * 2
    pill_h = th + pad_y * 2 + 4  # comfortable height
    
    x1 = center_x - pill_w // 2
    y1 = center_y - pill_h // 2
    x2 = x1 + pill_w
    y2 = y1 + pill_h
    
    draw.rounded_rectangle([x1, y1, x2, y2], radius=pill_h // 2, fill=bg_color)
    
    if dot_color:
        dot_cx = x1 + pad_x + dot_d // 2
        draw.ellipse([dot_cx - 5, center_y - 5, dot_cx + 5, center_y + 5], fill=dot_color)
        text_cx = x1 + pad_x + dot_d + dot_gap + tw // 2
    else:
        text_cx = center_x
        
    draw.text((text_cx, center_y - 1), text, font=font_badge, fill=text_color, anchor="mm")

# Test Badge 1: OWL 2
draw_badge_centered_perfect(draw, 300, 80, "OWL 2 — ODOO 17 / 18 / 19", (120, 30, 40), dot_color=(239, 68, 68))

# Test Badge 2: OWL 3
draw_badge_centered_perfect(draw, 300, 160, "OWL 3 — ODOO 20", (20, 80, 50), dot_color=(16, 185, 129))

# Test MIGRATION
m_w = 260
m_h = 58
m_cy = 260
draw.rounded_rectangle([300 - m_w // 2, m_cy - m_h // 2, 300 + m_w // 2, m_cy + m_h // 2], radius=m_h // 2, fill=(147, 51, 234), outline=(190, 120, 255), width=2)
draw.text((300, m_cy - 1), "MIGRATION", font=font_subtitle, fill=(255, 255, 255), anchor="mm")

out_p = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_badges_perfect.png")
im.save(out_p)
print("Saved:", out_p)
