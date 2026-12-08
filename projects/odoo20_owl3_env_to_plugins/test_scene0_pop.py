from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
IMAGES_DIR = Path(r"D:\motion_graphics_reels\assets\images")

W, H = 1080, 1920

font_hero = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 68)
font_title = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 50)
font_subtitle = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 36)
font_body = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
font_pill = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 30)
font_code_big = ImageFont.truetype(str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf"), 110)

COLOR_BG_DARK = (15, 12, 19)
COLOR_CARD_DARK = (28, 22, 35)
COLOR_CARD_BORDER = (55, 42, 68)
COLOR_PURPLE = (113, 75, 103)
COLOR_AMBER = (232, 177, 0)
COLOR_EMERALD = (16, 185, 129)
COLOR_RED = (239, 68, 68)
COLOR_TEXT_PRIMARY = (255, 255, 255)
COLOR_TEXT_MUTED = (180, 170, 195)

def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))

def smooth_spring(x: float, c1: float = 0.8) -> float:
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def shape_ar(text: str) -> str:
    import arabic_reshaper
    from bidi.algorithm import get_display
    return get_display(arabic_reshaper.reshape(text))

def render_scene0_frame(rel_t: float) -> Image.Image:
    im = Image.new("RGB", (W, H), COLOR_BG_DARK)
    draw = ImageDraw.Draw(im)
    
    # Mascot
    owl_p = IMAGES_DIR / "new_owl.png"
    if owl_p.exists():
        owl_img = Image.open(str(owl_p)).convert("RGBA")
        m_prog = smooth_spring(clamp01(rel_t / 0.8))
        my = int(-220 + m_prog * 400)
        mascot_w = 260
        mascot_h = 260
        resized_mascot = owl_img.resize((mascot_w, mascot_h), Image.Resampling.LANCZOS)
        mx = (W - mascot_w) // 2
        im.paste(resized_mascot, (mx, my), resized_mascot)
        
    # Hero Card: Pops from small to full size in place!
    card_w = 940
    card_h = 390
    cx_mid = W // 2
    cy_mid = 500 + card_h // 2  # 695
    
    c_prog = smooth_spring(clamp01((rel_t - 0.2) / 0.6))
    if c_prog > 0:
        cur_w = int(card_w * c_prog)
        cur_h = int(card_h * c_prog)
        cx1 = cx_mid - cur_w // 2
        cy1 = cy_mid - cur_h // 2
        cx2 = cx1 + cur_w
        cy2 = cy1 + cur_h
        
        draw.rounded_rectangle([cx1, cy1, cx2, cy2], radius=int(36 * c_prog), fill=COLOR_CARD_DARK, outline=(65, 48, 80), width=2)
        
        # Elements inside the card appear sequentially AFTER card settles!
        
        # 1. Top Pill: OWL 2 ➔ OWL 3 • Odoo 20 (appears at rel_t >= 1.0)
        top_prog = smooth_spring(clamp01((rel_t - 1.0) / 0.5))
        if top_prog > 0:
            t1 = "OWL 2"
            t2 = "OWL 3   •   Odoo 20"
            w1 = font_pill.getbbox(t1)[2]
            w2 = font_pill.getbbox(t2)[2]
            arr_w = 46  # wider arrow
            gap = 22
            content_w = w1 + gap + arr_w + gap + w2
            top_pill_w = int((content_w + 64) * top_prog)
            top_pill_h = 58
            top_pill_x = cx_mid - top_pill_w // 2
            top_pill_y = 500 + 35
            
            draw.rounded_rectangle([top_pill_x, top_pill_y, top_pill_x + top_pill_w, top_pill_y + top_pill_h], 
                                   radius=29, fill=(45, 25, 60), outline=(147, 51, 234), width=2)
            
            if top_prog > 0.6:
                # Text t1
                draw.text((cx_mid - content_w // 2 + w1 // 2, top_pill_y + top_pill_h // 2), t1, font=font_pill, fill=(255, 255, 255), anchor="mm")
                
                # Bold thick arrow
                ax1 = cx_mid - content_w // 2 + w1 + gap
                ay = top_pill_y + top_pill_h // 2
                ax2 = ax1 + arr_w
                arrow_w = 5  # thick bold line
                draw.line([(ax1, ay), (ax2 - 8, ay)], fill=(210, 170, 255), width=arrow_w)
                head_sz = 10
                draw.polygon([(ax2, ay), (ax2 - head_sz, ay - head_sz), (ax2 - head_sz, ay + head_sz)], fill=(210, 170, 255))
                
                # Text t2
                draw.text((ax2 + gap + w2 // 2, top_pill_y + top_pill_h // 2), t2, font=font_pill, fill=(255, 255, 255), anchor="mm")
                
        # 2. Big Code: this.env (appears at rel_t >= 1.8)
        code_prog = smooth_spring(clamp01((rel_t - 1.8) / 0.5))
        if code_prog > 0:
            code_txt = "this.env"
            code_w = font_code_big.getbbox(code_txt)[2]
            code_x = cx_mid
            code_y = 500 + 195
            draw.text((code_x, code_y), code_txt, font=font_code_big, fill=COLOR_AMBER, anchor="mm")
            
            # 3. Bold Red Strikethrough Line (appears at rel_t >= 2.6)
            del_prog = smooth_spring(clamp01((rel_t - 2.6) / 0.5))
            if del_prog > 0:
                line_y = code_y + 4
                cur_lw = int((code_w + 50) * del_prog)
                start_lx = code_x - (code_w + 50) // 2
                draw.line([(start_lx, line_y), (start_lx + cur_lw, line_y)], fill=COLOR_RED, width=14)
                
        # 4. Bottom Pill: From Environment to Plugins (appears at rel_t >= 3.3)
        sub_prog = smooth_spring(clamp01((rel_t - 3.3) / 0.5))
        if sub_prog > 0:
            p_bot_txt = "From Environment to Plugins"
            p_bot_w = font_pill.getbbox(p_bot_txt)[2]
            bot_pill_w = int((p_bot_w + 64) * sub_prog)
            bot_pill_h = 58
            bot_pill_x = cx_mid - bot_pill_w // 2
            bot_pill_y = 500 + 295
            
            draw.rounded_rectangle([bot_pill_x, bot_pill_y, bot_pill_x + bot_pill_w, bot_pill_y + bot_pill_h], 
                                   radius=29, fill=(35, 25, 45), outline=(180, 140, 220), width=1)
            if sub_prog > 0.6:
                draw.text((cx_mid, bot_pill_y + bot_pill_h // 2), p_bot_txt, font=font_pill, fill=(220, 200, 240), anchor="mm")

    # Lower 3 Cards (With deliberate pacing: 4.4s, 6.2s, 8.0s)
    cards_y = 960
    cards = [
        ("1", "بدون بيانات خفية", "وداعا لتمرير البيانات العشوائي عبر الشجرة", COLOR_PURPLE, 4.4),
        ("2", "نظام Plugins", "كل ميزة بملف Plugin مستقل ومحكم", COLOR_EMERALD, 6.2),
        ("3", "نظيف و Type-Safe", "كود منظم وسهل الاختبار والصيانة للمستقبل", COLOR_AMBER, 8.0),
    ]
    
    cw = 940
    ch = 180
    gap = 45
    
    for i, (num, h1, h2, clr, c_start) in enumerate(cards):
        c_prog = smooth_spring(clamp01((rel_t - c_start) / 0.7))
        if c_prog > 0:
            c_x = (W - cw) // 2
            c_y = int(cards_y + i * (ch + gap) + (1 - c_prog) * 60)
            
            draw.rounded_rectangle([c_x, c_y, c_x + cw, c_y + ch], radius=28, fill=COLOR_CARD_DARK, outline=COLOR_CARD_BORDER, width=2)
            
            # Circle on the RIGHT side of the card (RTL)
            cir_d = 90
            cir_x = c_x + cw - 40 - cir_d
            cir_y = c_y + (ch - cir_d) // 2
            draw.ellipse([cir_x, cir_y, cir_x + cir_d, cir_y + cir_d], fill=clr)
            
            # Center number in circle
            center_cx = cir_x + cir_d // 2
            center_cy = cir_y + cir_d // 2
            draw.text((center_cx, center_cy), num, font=font_hero, fill=(255, 255, 255), anchor="mm")
            
            # Texts aligned to the right (RTL)
            text_right_edge = cir_x - 35
            h1_ar = shape_ar(h1)
            h2_ar = shape_ar(h2)
            
            h1_w = font_title.getbbox(h1_ar)[2] - font_title.getbbox(h1_ar)[0]
            h2_w = font_body.getbbox(h2_ar)[2] - font_body.getbbox(h2_ar)[0]
            
            draw.text((text_right_edge - h1_w, c_y + 36), h1_ar, font=font_title, fill=COLOR_TEXT_PRIMARY)
            draw.text((text_right_edge - h2_w, c_y + 104), h2_ar, font=font_body, fill=COLOR_TEXT_MUTED)

    return im

# Generate snapshots at key moments:
# 1. Card pops in empty at t=0.6s
# 2. Card has top pill + this.env + thick red strike + bottom pill at t=3.8s
# 3. Card 1 appears at t=5.0s
# 4. Card 2 appears at t=7.0s
# 5. Full scene with all 3 cards at t=9.5s

f1 = render_scene0_frame(0.6)
f1.save(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_s0_empty_card.png")

f2 = render_scene0_frame(3.8)
f2.save(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_s0_card_ready.png")

f3 = render_scene0_frame(9.5)
f3.save(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_s0_full.png")

print("Saved test frames successfully!")
