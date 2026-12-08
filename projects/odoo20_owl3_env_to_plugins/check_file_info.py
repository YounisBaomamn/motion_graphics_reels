import os, time
p = r'D:\motion_graphics_reels\output\odoo20_owl3_env_to_plugins_reel.mp4'
print('File exists:', os.path.exists(p))
print('Size:', os.path.getsize(p))
print('Modified:', time.ctime(os.path.getmtime(p)))
