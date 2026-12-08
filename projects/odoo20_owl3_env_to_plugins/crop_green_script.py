from PIL import Image
im = Image.open('d:/motion_graphics_reels/projects/odoo20_owl3_env_to_plugins/crop_hero.png')
# crop just the green text
crop_green = im.crop((200, 240, 950, 320))
crop_green.save('d:/motion_graphics_reels/projects/odoo20_owl3_env_to_plugins/crop_green.png')
print('Green cropped')
