import os
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

WIDTH, HEIGHT = 1080, 1920
FPS = 30
TOTAL_FRAMES = 255  # 8.5 seconds (matching 8.4s voice)

SCRATCH = r"C:\Users\Younis\.gemini\antigravity\brain\42268669-8a28-42e3-b285-083496106546\scratch"
FONTS_DIR = r"D:\motion_graphics_reels\assets\fonts"
SFX_DIR = r"D:\motion_graphics_reels\assets\sfx"
OUTPUT_VIDEO = r"D:\motion_graphics_reels\output\younis_full_ai_reel.mp4"

FONT_IBM_BOLD = os.path.join(FONTS_DIR, "IBMPlexSansArabic-Bold.ttf")
FONT_TAHOMA = "C:/Windows/Fonts/tahoma.ttf"
FONT_TAHOMA_BD = "C:/Windows/Fonts/tahomabd.ttf"
FONT_ARIAL_BD = "C:/Windows/Fonts/arialbd.ttf"
FONT_ARIAL = "C:/Windows/Fonts/arial.ttf"

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except:
        return ImageFont.load_default()

def ar(text):
    if not text:
        return ""
    clean = "".join(c for c in text if ord(c) < 0x2000 or (0x0600 <= ord(c) <= 0x06FF) or (0xFB50 <= ord(c) <= 0xFEFF))
    reshaped = arabic_reshaper.reshape(clean)
    return get_display(reshaped)

def ease_out_back(x):
    c1 = 1.70158
    c3 = c1 + 1.0
    x = max(0.0, min(1.0, x))
    return 1.0 + c3 * math.pow(x - 1.0, 3) + c1 * math.pow(x - 1.0, 2)

def ease_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - math.pow(1.0 - x, 3)

def ease_in_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - math.pow(-2 * x + 2, 3) / 2

def draw_vector_asterisk(draw, cx, cy, radius, color):
    for angle in [0, 45, 90, 135]:
        rad = math.radians(angle)
        dx = math.cos(rad) * radius
        dy = math.sin(rad) * radius
        draw.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=color, width=max(2, int(radius * 0.22)))

def draw_vector_sparkle(draw, cx, cy, size, color):
    pts = [
        (cx, cy - size),
        (cx + size * 0.28, cy - size * 0.28),
        (cx + size, cy),
        (cx + size * 0.28, cy + size * 0.28),
        (cx, cy + size),
        (cx - size * 0.28, cy + size * 0.28),
        (cx - size, cy),
        (cx - size * 0.28, cy - size * 0.28),
    ]
    draw.polygon(pts, fill=color)

def draw_vector_checkmark(draw, cx, cy, size, color, width=3):
    pts = [
        (cx - size * 0.45, cy),
        (cx - size * 0.1, cy + size * 0.38),
        (cx + size * 0.5, cy - size * 0.38)
    ]
    draw.line(pts, fill=color, width=width, joint="curve")

def draw_cursor(draw, x, y, clicking=False, click_t=0.0):
    scale = 1.5
    pts = [
        (0, 0),
        (0, int(22 * scale)),
        (int(5.5 * scale), int(17 * scale)),
        (int(10.5 * scale), int(26 * scale)),
        (int(14 * scale), int(24 * scale)),
        (int(9 * scale), int(15 * scale)),
        (int(16 * scale), int(15 * scale))
    ]
    poly = [(x + px, y + py) for px, py in pts]
    
    if clicking:
        r1 = int(18 + click_t * 22)
        r2 = int(28 + click_t * 30)
        draw.ellipse([x - r1, y - r1, x + r1, y + r1], outline=(200, 75, 49, int(220 * (1.0 - click_t))), width=3)
        draw.ellipse([x - r2, y - r2, x + r2, y + r2], outline=(200, 75, 49, int(120 * (1.0 - click_t))), width=2)
        
    shadow_poly = [(px + 3, py + 4) for px, py in poly]
    draw.polygon(shadow_poly, fill=(0, 0, 0, 45))
    draw.polygon([(px-1, py) for px, py in poly], fill=(255, 255, 255))
    draw.polygon([(px+1, py) for px, py in poly], fill=(255, 255, 255))
    draw.polygon([(px, py-1) for px, py in poly], fill=(255, 255, 255))
    draw.polygon([(px, py+1) for px, py in poly], fill=(255, 255, 255))
    draw.polygon(poly, fill=(24, 26, 30))

def render_frame(f):
    img = Image.new("RGBA", (WIDTH, HEIGHT), (247, 244, 238, 255))
    draw = ImageDraw.Draw(img)

    # 1. Dot-Grid
    dot_color = (220, 214, 204, 255)
    for x in range(40, WIDTH, 48):
        for y in range(40, HEIGHT, 48):
            draw.ellipse([x-2, y-2, x+2, y+2], fill=dot_color)

    # 2. Breathing Float for Doodles
    float_y = math.sin(f * 0.08) * 6.0

    # 3. Bold Editorial Headline (starts at y: 260 with breathing space)
    t_head = ease_out_back(min(1.0, f / 18.0))
    head_y_offset = int((1.0 - t_head) * -50)
    
    title_font = get_font(FONT_IBM_BOLD, 74)
    draw.text((WIDTH // 2, 270 + head_y_offset), ar("كيف تراجع فواتير شركتك"), font=title_font, fill=(30, 35, 42), anchor="mm")
    
    accent_text = ar("بضغطة واحدة بالذكاء الاصطناعي؟")
    draw.text((WIDTH // 2, 365 + head_y_offset), accent_text, font=title_font, fill=(200, 75, 49), anchor="mm")

    # Floating vector asterisk & sparkles
    if f >= 10:
        t_ast = ease_out_back(min(1.0, (f - 10) / 12.0))
        ast_r = int(24 * t_ast)
        if ast_r > 2:
            draw_vector_asterisk(draw, WIDTH // 2 + 420, int(260 + head_y_offset + float_y), ast_r, (200, 75, 49))

    if f >= 15:
        t_spk = ease_out_back(min(1.0, (f - 15) / 14.0))
        spk_size = int(18 * t_spk)
        if spk_size > 2:
            draw_vector_sparkle(draw, WIDTH // 2 - 420, int(365 + head_y_offset - float_y), spk_size, (255, 185, 45))

    # 4. Hero Floating Window (Single Focus)
    t_win = ease_out_back(min(1.0, max(0.0, (f - 8) / 22.0)))
    scale_win = 0.88 + 0.12 * t_win
    
    win_w, win_h = int(940 * scale_win), int(670 * scale_win)
    win_x = (WIDTH - win_w) // 2
    win_y = int(510 + (1.0 - t_win) * 80)

    # Shadow
    shadow = Image.new("RGBA", (win_w + 80, win_h + 80), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([40, 40, 40 + win_w, 40 + win_h], radius=32, fill=(40, 30, 20, int(35 * t_win)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(25))
    img.alpha_composite(shadow, (win_x - 40, win_y - 20))

    # Window Body
    draw.rounded_rectangle([win_x, win_y, win_x + win_w, win_y + win_h], radius=28, fill=(255, 255, 255), outline=(228, 222, 214), width=2)

    # Title Bar
    titlebar_h = 66
    draw.rounded_rectangle([win_x, win_y, win_x + win_w, win_y + titlebar_h + 10], radius=28, fill=(250, 248, 245))
    draw.rectangle([win_x, win_y + titlebar_h, win_x + win_w, win_y + titlebar_h + 1], fill=(232, 226, 218))

    # 3 Mac dots
    draw.ellipse([win_x + 32, win_y + 27, win_x + 46, win_y + 41], fill=(255, 95, 86))
    draw.ellipse([win_x + 56, win_y + 27, win_x + 70, win_y + 41], fill=(255, 189, 46))
    draw.ellipse([win_x + 80, win_y + 27, win_x + 94, win_y + 41], fill=(39, 201, 63))
    draw.text((win_x + win_w // 2, win_y + 34), "odoo_ai_scanner.app", font=get_font(FONT_ARIAL, 22), fill=(140, 142, 148), anchor="mm")

    # Invoice Header Box inside Window
    inv_box_y = win_y + 105
    draw.rounded_rectangle([win_x + 40, inv_box_y, win_x + win_w - 40, inv_box_y + 115], radius=16, fill=(247, 245, 242), outline=(235, 230, 222), width=1)
    
    draw.text((win_x + win_w - 70, inv_box_y + 38), ar("فاتورة توريد مواد خام #INV-2026"), font=get_font(FONT_IBM_BOLD, 28), fill=(35, 40, 48), anchor="rm")
    draw.text((win_x + win_w - 70, inv_box_y + 78), ar("المورد: شركة الابتكار المتقدمة"), font=get_font(FONT_TAHOMA, 24), fill=(120, 125, 135), anchor="rm")

    draw.text((win_x + 70, inv_box_y + 42), "SAR 48,250.00", font=get_font(FONT_ARIAL_BD, 32), fill=(35, 40, 48), anchor="lm")
    draw.text((win_x + 70, inv_box_y + 78), ar("غير مرحّلة • مسودة"), font=get_font(FONT_TAHOMA_BD, 22), fill=(217, 119, 6), anchor="lm")

    # Smart Button
    btn_y = win_y + 255
    btn_w, btn_h = 440, 76
    btn_x = win_x + (win_w - btn_w) // 2

    # Click happens at frame 105 (around 3.5s when voice says "أودو 18 يدققها بالذكاء الاصطناعي")
    is_clicking = (105 <= f <= 114)
    btn_scale = 0.94 if is_clicking else 1.0
    bw = int(btn_w * btn_scale)
    bh = int(btn_h * btn_scale)
    bx = win_x + (win_w - bw) // 2
    by = btn_y + (btn_h - bh) // 2

    btn_bg = (20, 24, 32) if not is_clicking else (15, 18, 25)
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=btn_bg, outline=(60, 65, 80), width=1)
    draw.text((bx + bw // 2 + 15, by + bh // 2), ar("تدقيق آلي بالذكاء الاصطناعي"), font=get_font(FONT_IBM_BOLD, int(26 * btn_scale)), fill=(255, 255, 255), anchor="mm")
    draw_vector_sparkle(draw, bx + 45, by + bh // 2, int(13 * btn_scale), (255, 205, 80))

    # Result Card (Springs in after frame 114)
    if f >= 114:
        t_res = ease_out_back(min(1.0, (f - 114) / 22.0))
        res_h = int(200 * t_res)
        res_y = win_y + 375
        
        if res_h > 30:
            draw.rounded_rectangle([win_x + 40, res_y, win_x + win_w - 40, res_y + res_h], radius=20, fill=(240, 253, 244), outline=(187, 247, 208), width=2)
            
            if t_res > 0.6:
                draw.ellipse([win_x + win_w - 90, res_y + 52 - 18, win_x + win_w - 54, res_y + 52 + 18], fill=(34, 197, 94))
                draw_vector_checkmark(draw, win_x + win_w - 72, res_y + 52, 16, (255, 255, 255), width=3)
                draw.text((win_x + win_w - 110, res_y + 52), ar("تمت المطابقة بنسبة 100% مع أمر الشراء PO-89"), font=get_font(FONT_IBM_BOLD, 26), fill=(22, 101, 52), anchor="rm")

            if t_res > 0.85:
                draw.text((win_x + win_w - 70, res_y + 115), ar("• الكميات والأسعار متطابقة بالكامل بدون فروقات"), font=get_font(FONT_TAHOMA, 24), fill=(21, 128, 61), anchor="rm")
                draw.text((win_x + win_w - 70, res_y + 155), ar("• تم إنشاء القيد المحاسبي وجاهز للاعتماد الفوري"), font=get_font(FONT_TAHOMA, 24), fill=(21, 128, 61), anchor="rm")

    # 5. Cursor Movement (frames 45 to 160)
    if 45 <= f <= 160:
        target_x = btn_x + btn_w - 70
        target_y = btn_y + 38
        
        if f < 100:
            t_cur = ease_in_out_cubic((f - 45) / 55.0)
            cur_x = int(820 + (target_x - 820) * t_cur + math.sin(t_cur * math.pi) * -40)
            cur_y = int(1350 + (target_y - 1350) * t_cur)
            draw_cursor(draw, cur_x, cur_y, clicking=False)
        elif 100 <= f <= 115:
            click_progress = (f - 105) / 10.0 if f >= 105 else 0.0
            draw_cursor(draw, target_x, target_y, clicking=(f >= 105), click_t=click_progress)
        else:
            t_exit = ease_in_out_cubic((f - 115) / 45.0)
            cur_x = int(target_x + t_exit * 200)
            cur_y = int(target_y + t_exit * 150)
            draw_cursor(draw, cur_x, cur_y, clicking=False)

    # 6. Kinetic Subtitles synchronized with Younis Voice!
    sub_box_y = 1630
    if f < 110:
        # Part 1 voice: "بدل ما تراجع الفاتورة بند بند يدويًا وتضيع وقتك"
        t_sub1 = ease_out_cubic(min(1.0, f / 18.0))
        hl_w = int(760 * t_sub1)
        draw.rounded_rectangle([WIDTH // 2 - hl_w // 2, sub_box_y + 45, WIDTH // 2 + hl_w // 2, sub_box_y + 68], radius=8, fill=(255, 230, 130, 220))
        draw.text((WIDTH // 2, sub_box_y + 30), ar("بدل ما تراجع الفاتورة بند بند يدويًا وتضيع وقتك"), font=get_font(FONT_IBM_BOLD, 36), fill=(25, 30, 36), anchor="mm")
        draw.text((WIDTH // 2, sub_box_y + 105), ar("التدقيق اليدوي يستهلك 80% من وقت المحاسبين"), font=get_font(FONT_TAHOMA, 28), fill=(130, 135, 145), anchor="mm")
    else:
        # Part 2 voice: "أودو 18 يدققها بالذكاء الاصطناعي في ثانية واحدة ويعتمد القيد فوراً"
        t_sub2 = ease_out_back(min(1.0, (f - 110) / 18.0))
        hl_w = int(780 * t_sub2)
        draw.rounded_rectangle([WIDTH // 2 - hl_w // 2, sub_box_y + 45, WIDTH // 2 + hl_w // 2, sub_box_y + 68], radius=8, fill=(187, 247, 208, 230))
        draw.text((WIDTH // 2, sub_box_y + 30), ar("Odoo 18 يدققها بالذكاء الاصطناعي في ثانية واحدة"), font=get_font(FONT_IBM_BOLD, 36), fill=(20, 83, 45), anchor="mm")
        draw.text((WIDTH // 2, sub_box_y + 105), ar("ويعتمد القيد المحاسبي فوراً وبدون أي أخطاء!"), font=get_font(FONT_TAHOMA, 28), fill=(100, 115, 125), anchor="mm")

    return np.array(img.convert("RGB"))

def build_video():
    print(f"Rendering {TOTAL_FRAMES} frames ({TOTAL_FRAMES / FPS:.1f}s) with Younis studio voice...")
    temp_raw_video = os.path.join(SCRATCH, "temp_visual_younis.mp4")
    
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        temp_raw_video
    ]
    
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    for f in range(TOTAL_FRAMES):
        frame_rgb = render_frame(f)
        proc.stdin.write(frame_rgb.tobytes())
        if f % 40 == 0:
            print(f"Rendered {f}/{TOTAL_FRAMES} frames ({(f/TOTAL_FRAMES)*100:.0f}%)")
            
    proc.stdin.close()
    proc.wait()

    # Audio Mixing:
    # 0: Younis Mastered Voice (main narrative at 0dB)
    # 1: Lo-Fi Ambient looped softly in background (-22dB)
    # 2: Soft Pop on window entrance (frame 12 = 0.4s)
    # 3: Click on button press (frame 105 = 3.5s)
    # 4: Success chime on audit completion (frame 118 = 3.93s)
    
    younis_voice = os.path.join(SCRATCH, "younis_studio_voice.wav")
    lofi_path = os.path.join(SFX_DIR, "lofi_ambient.wav")
    pop_path = os.path.join(SFX_DIR, "pop.wav")
    click_path = os.path.join(SFX_DIR, "click.wav")
    chime_path = os.path.join(SFX_DIR, "code_success_chime.wav")
    
    audio_cmd = [
        "ffmpeg", "-y",
        "-i", younis_voice,
        "-stream_loop", "-1", "-i", lofi_path,
        "-i", pop_path,
        "-i", click_path,
        "-i", chime_path,
        "-filter_complex",
        "[0:a]volume=1.0[voice];"
        "[1:a]volume=0.07,atrim=0:8.5[bg];"
        "[2:a]volume=0.15,adelay=400|400[sfx_pop];"
        "[3:a]volume=0.22,adelay=3500|3500[sfx_click];"
        "[4:a]volume=0.18,adelay=3930|3930[sfx_chime];"
        "[voice][bg][sfx_pop][sfx_click][sfx_chime]amix=inputs=5:duration=first:dropout_transition=0[aout]",
        "-map", "[aout]",
        "-t", "8.5",
        os.path.join(SCRATCH, "temp_audio_younis.wav")
    ]
    subprocess.run(audio_cmd, check=True)

    final_cmd = [
        "ffmpeg", "-y",
        "-i", temp_raw_video,
        "-i", os.path.join(SCRATCH, "temp_audio_younis.wav"),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        OUTPUT_VIDEO
    ]
    subprocess.run(final_cmd, check=True)
    print(f"Full Reel with Younis Voice generated at: {OUTPUT_VIDEO}")

if __name__ == "__main__":
    build_video()
