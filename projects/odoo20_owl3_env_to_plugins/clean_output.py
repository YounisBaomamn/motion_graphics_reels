import os
p = r"D:\motion_graphics_reels\output\odoo20_owl3_env_to_plugins_reel.mp4"
if os.path.exists(p):
    os.remove(p)
    print("Deleted old video file!")
else:
    print("Old video file does not exist.")
