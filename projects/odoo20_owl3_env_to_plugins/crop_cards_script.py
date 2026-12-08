from PIL import Image
im = Image.open('d:/motion_graphics_reels/projects/odoo20_owl3_env_to_plugins/test_rtl_layout.png')
# crop cards 1, 2, 3
crop_cards = im.crop((50, 940, 1030, 1650))
crop_cards.save('d:/motion_graphics_reels/projects/odoo20_owl3_env_to_plugins/crop_cards.png')
print('Cards cropped')
