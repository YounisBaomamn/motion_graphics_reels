from PIL import Image
im = Image.open('d:/motion_graphics_reels/projects/odoo20_owl3_env_to_plugins/test_rtl_layout.png')
crop = im.crop((50, 480, 1030, 880))
crop.save('d:/motion_graphics_reels/projects/odoo20_owl3_env_to_plugins/crop_hero.png')
print('Cropped successfully')
