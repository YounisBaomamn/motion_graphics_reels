from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_subtitle = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 32)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 96)
font_badge = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 30)
font_pill = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 28)

W, H = 1080, 750
im = Image.new('RGB', (W, H), (15, 12, 19))
draw = ImageDraw.Draw(im)

cw = 940
ch = 380
cx = (W - cw) // 2
cy = 80

# Card background with subtle gradient/border
draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=36, fill=(28, 22, 35), outline=(65, 48, 80), width=2)

card_right = cx + cw - 50

# 1. Top Subtitle with a sleek Badge for "Odoo 20"
# Arabic part: "تحديث تقني في"
ar_txt = get_display(arabic_reshaper.reshape("تحديث تقني في"))
ar_bbox = font_subtitle.getbbox(ar_txt)
ar_w = ar_bbox[2] - ar_bbox[0]

# Odoo 20 badge
badge_w = 170
badge_h = 48
badge_x = card_right - badge_w
badge_y = cy + 38

# Draw Odoo 20 badge (Amber pill)
draw.rounded_rectangle([badge_x, badge_y, badge_x + badge_w, badge_y + badge_h], radius=14, fill=(45, 35, 15), outline=(232, 177, 0), width=2)
odoo_bbox = font_pill.getbbox("Odoo 20")
ow = odoo_bbox[2] - odoo_bbox[0]
oh = odoo_bbox[3] - odoo_bbox[1]
draw.text((badge_x + (badge_w - ow) // 2, badge_y + (badge_h - oh) // 2 - 2), "Odoo 20", font=font_pill, fill=(232, 177, 0))

# Text "تحديث تقني في" to the right of the badge
draw.text((badge_x - 18 - ar_w, cy + 42), ar_txt, font=font_subtitle, fill=(220, 210, 230))


# 2. Main Title: this.env + Strikethrough + Glassmorphic "ملغي تماماً" Pill
code_x = cx + 55
code_y = cy + 120
draw.text((code_x, code_y), "this.env", font=font_code, fill=(255, 255, 255))

code_w = font_code.getbbox("this.env")[2]
# Sleek thin strike line
line_y = code_y + 70
draw.line([(code_x - 10, line_y), (code_x + code_w + 15, line_y)], fill=(239, 68, 68), width=7)

# Pill: Glassmorphic Red "ملغي تماماً"
pill_w = 260
pill_h = 76
pill_x = cx + cw - 50 - pill_w
pill_y = cy + 140

draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=38, fill=(45, 18, 24), outline=(239, 68, 68), width=2)

# Small procedural red 'X' icon inside pill
ix = pill_x + 32
iy = pill_y + pill_h // 2
isize = 10
draw.line([(ix - isize, iy - isize), (ix + isize, iy + isize)], fill=(239, 68, 68), width=3)
draw.line([(ix - isize, iy + isize), (ix + isize, iy - isize)], fill=(239, 68, 68), width=3)

# Text "ملغي تماماً" inside pill
m_txt = get_display(arabic_reshaper.reshape("ملغي تماماً"))
m_bbox = font_badge.getbbox(m_txt)
mw = m_bbox[2] - m_bbox[0]
draw.text((pill_x + 60 + (pill_w - 75 - mw) // 2, pill_y + 17), m_txt, font=font_badge, fill=(255, 140, 140))


# 3. Bottom Row: Sleek, non-cluttered pill "From Environment ➔ Plugins"
bot_y = cy + 270

# Option A: Pill with "From Environment ➔ Plugins"
p_text = "From Environment ➔ Plugins"
# procedural arrow between
env_bbox = font_pill.getbbox("From Environment")
ew = env_bbox[2] - env_bbox[0]
plug_bbox = font_pill.getbbox("Plugins")
pw = plug_bbox[2] - plug_bbox[0]

bot_pill_w = ew + 70 + pw + 50
bot_pill_h = 56
bot_pill_x = cx + 55

draw.rounded_rectangle([bot_pill_x, bot_y, bot_pill_x + bot_pill_w, bot_y + bot_pill_h], radius=28, fill=(20, 42, 35), outline=(16, 185, 129), width=1)

# Draw "From Environment"
draw.text((bot_pill_x + 25, bot_y + 11), "From Environment", font=font_pill, fill=(180, 230, 210))

# Draw Arrow
arr_x = bot_pill_x + 25 + ew + 15
arr_y = bot_y + bot_pill_h // 2
draw.line([(arr_x, arr_y), (arr_x + 30, arr_y)], fill=(16, 185, 129), width=3)
draw.polygon([(arr_x + 32, arr_y), (arr_x + 22, arr_y - 6), (arr_x + 22, arr_y + 6)], fill=(16, 185, 129))

# Draw "Plugins"
draw.text((arr_x + 40, bot_y + 11), "Plugins", font=font_pill, fill=(16, 185, 129))

# Arabic short tag on the right: "التحول الجديد في OWL 3"
owl3_txt = get_display(arabic_reshaper.reshape("التحول إلى OWL 3"))
ow_w = font_pill.getbbox(owl3_txt)[2]
draw.text((card_right - ow_w, bot_y + 13), owl3_txt, font=font_pill, fill=(180, 170, 195))

im.save(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_luxury_hero.png')
print("Saved luxury hero to test_luxury_hero.png")
