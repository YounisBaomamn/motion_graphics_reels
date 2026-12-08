from PIL import Image, ImageDraw, ImageFont

font_pill = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 30)
font_code = ImageFont.truetype(r'D:\motion_graphics_reels\assets\fonts\IBMPlexSansArabic-Bold.ttf', 110)

W, H = 1080, 500
im = Image.new('RGB', (W, H), (28, 22, 35))
draw = ImageDraw.Draw(im)

# Top Pill with procedural arrow
t1 = "OWL 2"
t2 = "OWL 3   •   Odoo 20"
w1 = font_pill.getbbox(t1)[2]
w2 = font_pill.getbbox(t2)[2]
arr_w = 40
gap = 20
content_w = w1 + gap + arr_w + gap + w2
pill_w = content_w + 60
pill_h = 58
pill_x = (W - pill_w) // 2
pill_y = 50

draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=29, fill=(45, 25, 60), outline=(147, 51, 234), width=2)

# text 1
draw.text((pill_x + 30, pill_y + 11), t1, font=font_pill, fill=(255, 255, 255))

# arrow
ax = pill_x + 30 + w1 + gap
ay = pill_y + pill_h // 2
draw.line([(ax, ay), (ax + arr_w - 6, ay)], fill=(200, 160, 255), width=3)
draw.polygon([(ax + arr_w, ay), (ax + arr_w - 10, ay - 6), (ax + arr_w - 10, ay + 6)], fill=(200, 160, 255))

# text 2
draw.text((ax + arr_w + gap, pill_y + 11), t2, font=font_pill, fill=(255, 255, 255))

# Center this.env + Red strike
code_txt = "this.env"
code_w = font_code.getbbox(code_txt)[2]
cx = (W - code_w) // 2
cy = 160
draw.text((cx, cy), code_txt, font=font_code, fill=(232, 177, 0))

# Red strike
line_y = cy + 80
draw.line([(cx - 20, line_y), (cx + code_w + 20, line_y)], fill=(239, 68, 68), width=8)

# Bottom pill
p_bot_txt = "From Environment to Plugins"
p_bot_w = font_pill.getbbox(p_bot_txt)[2]
p_bot_box = ((W - p_bot_w - 60) // 2, 330, (W + p_bot_w + 60) // 2, 390)
draw.rounded_rectangle(p_bot_box, radius=30, fill=(35, 25, 45), outline=(180, 140, 220), width=1)
draw.text(((W - p_bot_w) // 2, 342), p_bot_txt, font=font_pill, fill=(220, 200, 240))

im.save(r'D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_procedural_pill.png')
print("Saved procedural pill test")
