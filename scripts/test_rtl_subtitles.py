import os
import sys
import re
import math
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

FONTS_DIR = Path(r"D:\motion_graphics_reels\assets\fonts")
FONT_IBM_BOLD = str(FONTS_DIR / "IBMPlexSansArabic-Bold.ttf")
FONT_ARIAL_BD = "C:/Windows/Fonts/arialbd.ttf"

def get_font(path, size):
    return ImageFont.truetype(path, size)

def is_english(text: str) -> bool:
    return bool(re.search(r'[a-zA-Z]', text))

def clean_ar(text: str) -> str:
    cleaned = re.sub(r'[\U00010000-\U0010ffff\u2600-\u26ff\u2700-\u27bf\u2300-\u23ff\u2b50-\u2b55\ufe0f]', '', text)
    return cleaned.strip()

def ar(text: str) -> str:
    if not text:
        return ""
    c = clean_ar(text)
    return get_display(arabic_reshaper.reshape(c))

# Test phrase: ["في", "أودو", "عشرين", "وإطار", "OWL", "3"]
words = ["في", "أودو", "عشرين"]

img = Image.new("RGBA", (1080, 400), (247, 244, 238, 255))
draw = ImageDraw.Draw(img)

font_ar = get_font(FONT_IBM_BOLD, 42)
font_en = get_font(FONT_ARIAL_BD, 40)

tokens = []
total_w = 0
gap = 20

for w in words:
    if is_english(w):
        wt = w
        f = font_en
    else:
        wt = ar(w)
        f = font_ar
    bbox = f.getbbox(wt)
    tw = bbox[2] - bbox[0]
    tokens.append({"raw": w, "text": wt, "w": tw, "font": f})
    total_w += tw
total_w += gap * (len(tokens) - 1)

# Center the whole group
center_x = 540
right_edge = center_x + total_w // 2

# RTL placement: token 0 is at right_edge!
cur_right = right_edge
sub_y = 200

# Let's say token 0 ("في") is active
active_idx = 0

for idx, tok in enumerate(tokens):
    tok_left = cur_right - tok["w"]
    tok["left"] = tok_left
    tok["right"] = cur_right
    
    if idx == active_idx:
        pad_x = 14
        pad_y = 8
        hl_box = [tok_left - pad_x, sub_y - 32 - pad_y, cur_right + pad_x, sub_y + 16 + pad_y]
        draw.rounded_rectangle(hl_box, radius=10, fill=(187, 247, 216))
        draw.text((tok_left, sub_y - 10), tok["text"], font=tok["font"], fill=(20, 30, 25), anchor="lm")
    else:
        draw.text((tok_left, sub_y - 10), tok["text"], font=tok["font"], fill=(60, 65, 75), anchor="lm")
        
    cur_right -= tok["w"] + gap

out_path = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_rtl_test.png")
img.save(out_path)
print("Saved test RTL subtitle:", out_path)
