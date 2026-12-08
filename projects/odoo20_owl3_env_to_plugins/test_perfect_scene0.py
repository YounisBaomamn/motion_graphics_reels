import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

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

def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - math.pow(1.0 - x, 3)

def smooth_spring(x: float, c1: float = 0.8) -> float:
    x = clamp01(x)
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def shape_ar(text: str) -> str:
    import arabic_reshaper
    from bidi.algorithm import get_display
    return get_display(arabic_reshaper.reshape(text))

def render_scene0_perfect(rel_t: float) -> Image.Image:
    im = Image.new("RGB", (W, H), COLOR_BG_DARK)
    draw = ImageDraw.Draw(im)
    
    # Mascot animation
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
        
    # Hero Card: Smooth scale-up from center (0.2s to 0.9s)
    card_w = 940
    card_h = 390
    cx_mid = W // 2
    cy_mid = 500 + card_h // 2  # 695
    
    c_prog = ease_out_cubic(clamp01((rel_t - 0.2) / 0.7))
    if c_prog > 0:
        cur_w = int(card_w * c_prog)
        cur_h = int(card_h * c_prog)
        cx1 = cx_mid - cur_w // 2
        cy1 = cy_mid - cur_h // 2
        cx2 = cx1 + cur_w
        cy2 = cy1 + cur_h
        
        draw.rounded_rectangle([cx1, cy1, cx2, cy2], radius=int(36 * c_prog), fill=COLOR_CARD_DARK, outline=(65, 48, 80), width=2)
        
        # 1. Top Pill: OWL 2 ➔ OWL 3 • Odoo 20
        # Pill expands from 1.0s to 1.5s
        t1 = "OWL 2"
        t2 = "OWL 3   •   Odoo 20"
        w1 = font_pill.getbbox(t1)[2]
        w2 = font_pill.getbbox(t2)[2]
        arr_w = 48
        gap = 22
        content_w = w1 + gap + arr_w + gap + w2
        full_pill_w = content_w + 64
        top_pill_h = 58
        top_pill_y = 500 + 35
        
        if rel_t >= 1.0:
            pill1_prog = ease_out_cubic(clamp01((rel_t - 1.0) / 0.5))
            cur_pill_w = int(full_pill_w * pill1_prog)
            top_pill_x = cx_mid - cur_pill_w // 2
            
            draw.rounded_rectangle([top_pill_x, top_pill_y, top_pill_x + cur_pill_w, top_pill_y + top_pill_h], 
                                   radius=29, fill=(45, 25, 60), outline=(147, 51, 234), width=2)
            
            # Text and arrow ONLY appear when pill is 100% drawn (rel_t >= 1.5s)
            if rel_t >= 1.5:
                content_prog = ease_out_cubic(clamp01((rel_t - 1.5) / 0.5))
                alpha = int(255 * content_prog)
                text_clr = (alpha, alpha, alpha)
                arr_clr = (int(210 * content_prog), int(170 * content_prog), int(255 * content_prog))
                
                # Text t1
                draw.text((cx_mid - content_w // 2 + w1 // 2, top_pill_y + top_pill_h // 2), t1, font=font_pill, fill=text_clr, anchor="mm")
                
                # Bold thick arrow
                ax1 = cx_mid - content_w // 2 + w1 + gap
                ay = top_pill_y + top_pill_h // 2
                ax2 = ax1 + arr_w
                arrow_w = 6
                draw.line([(ax1, ay), (ax2 - 8, ay)], fill=arr_clr, width=arrow_w)
                head_sz = 11
                draw.polygon([(ax2, ay), (ax2 - head_sz, ay - head_sz), (ax2 - head_sz, ay + head_sz)], fill=arr_clr)
                
                # Text t2
                draw.text((ax2 + gap + w2 // 2, top_pill_y + top_pill_h // 2), t2, font=font_pill, fill=text_clr, anchor="mm")
                
        # 2. Cinematic Typewriter Effect for "this.env" (rel_t >= 2.3s to 3.6s)
        full_code = "this.env"
        if rel_t >= 2.3:
            full_code_w = font_code_big.getbbox(full_code)[2]
            start_code_x = cx_mid - full_code_w // 2
            code_y = 500 + 195
            
            type_prog = clamp01((rel_t - 2.3) / 1.2)  # relaxed 1.2s typing
            chars_to_show = max(1, int(len(full_code) * type_prog))
            typed_code = full_code[:chars_to_show]
            
            # Subtle soft glow behind the text
            if type_prog > 0.5:
                glow_prog = clamp01((type_prog - 0.5) * 2)
                glow_w = int(full_code_w * 0.9)
                draw.rounded_rectangle([cx_mid - glow_w // 2, code_y - 45, cx_mid + glow_w // 2, code_y + 45],
                                       radius=20, fill=(35, 28, 25))
            
            # Draw typed text with rock-solid Left-Middle anchor
            draw.text((start_code_x, code_y), typed_code, font=font_code_big, fill=COLOR_AMBER, anchor="lm")
            
            # Blinking cursor while typing
            if type_prog < 1.0:
                cur_bbox = font_code_big.getbbox(typed_code)
                cur_w = cur_bbox[2] - cur_bbox[0]
                cursor_x = start_code_x + cur_w + 6
                # Blink cursor at 4Hz
                if int(rel_t * 8) % 2 == 0:
                    draw.line([(cursor_x, code_y - 40), (cursor_x, code_y + 40)], fill=(255, 220, 100), width=6)
                    
            # 3. Bold Red Strikethrough Line (rel_t >= 3.8s to 4.5s)
            if rel_t >= 3.8:
                del_prog = ease_out_cubic(clamp01((rel_t - 3.8) / 0.6))
                line_y = code_y + 4
                cur_lw = int((full_code_w + 50) * del_prog)
                start_lx = cx_mid - (full_code_w + 50) // 2
                draw.line([(start_lx, line_y), (start_lx + cur_lw, line_y)], fill=COLOR_RED, width=14)
                
        # 4. Bottom Pill: "From Environment to Plugins" (rel_t >= 4.7s to 5.8s)
        p_bot_txt = "From Environment to Plugins"
        p_bot_w = font_pill.getbbox(p_bot_txt)[2]
        full_bot_w = p_bot_w + 64
        bot_pill_h = 58
        bot_pill_y = 500 + 295
        
        if rel_t >= 4.7:
            pill2_prog = ease_out_cubic(clamp01((rel_t - 4.7) / 0.5))
            cur_bot_w = int(full_bot_w * pill2_prog)
            bot_pill_x = cx_mid - cur_bot_w // 2
            
            draw.rounded_rectangle([bot_pill_x, bot_pill_y, bot_pill_x + cur_bot_w, bot_pill_y + bot_pill_h], 
                                   radius=29, fill=(35, 25, 45), outline=(180, 140, 220), width=1)
            
            # Content fades in AFTER pill is 100% drawn (rel_t >= 5.2s)
            if rel_t >= 5.2:
                bot_content_prog = ease_out_cubic(clamp01((rel_t - 5.2) / 0.5))
                b_alpha = int(220 * bot_content_prog)
                b_clr = (b_alpha, int(200 * bot_content_prog), int(240 * bot_content_prog))
                draw.text((cx_mid, bot_pill_y + bot_pill_h // 2), p_bot_txt, font=font_pill, fill=b_clr, anchor="mm")
                
    # Lower 3 Cards (Paced harmoniously: 6.2s, 7.7s, 9.2s)
    cards_y = 960
    cards = [
        ("1", "بدون بيانات خفية", "وداعا لتمرير البيانات العشوائي عبر الشجرة", COLOR_PURPLE, 6.2),
        ("2", "نظام Plugins", "كل ميزة بملف Plugin مستقل ومحكم", COLOR_EMERALD, 7.7),
        ("3", "نظيف و Type-Safe", "كود منظم وسهل الاختبار والصيانة للمستقبل", COLOR_AMBER, 9.2),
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

# Test key moments
test_moments = [
    (1.2, "t_1.2_pill_expanding_empty.png"),
    (1.8, "t_1.8_pill_full_content_fade.png"),
    (2.8, "t_2.8_typewriter_typing.png"),
    (3.6, "t_3.6_typewriter_done_glow.png"),
    (4.2, "t_4.2_strikethrough_drawing.png"),
    (4.9, "t_4.9_bot_pill_expanding_empty.png"),
    (5.5, "t_5.5_bot_pill_full_content.png"),
    (6.8, "t_6.8_card1_active.png"),
    (8.2, "t_8.2_card2_active.png"),
    (9.8, "t_9.8_all_3_cards_full.png"),
]

for t, name in test_moments:
    f = render_scene0_perfect(t)
    out = Path(rf"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\{name}")
    f.save(out)
    print(f"Saved: {out}")
