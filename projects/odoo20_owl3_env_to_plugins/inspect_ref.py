from PIL import Image
im = Image.open('D:/motion_graphics_reels/references/owl2_to_owl3_linkedin.png')
# let's save a resized version to inspect
im_resized = im.resize((800, int(800 * im.height / im.width)))
im_resized.save('D:/motion_graphics_reels/projects/odoo20_owl3_env_to_plugins/ref_overview.png')
print('Dimensions:', im.size)
