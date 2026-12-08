import subprocess
import os

video_path = r"D:\motion_graphics_reels\output\odoo20_owl3_env_to_plugins_reel.mp4"
out_dir = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames"

for t in [32.0, 35.0, 38.5]:
    out_img = os.path.join(out_dir, f"frame_{t:.1f}s.png")
    cmd = [
        "ffmpeg", "-y", "-ss", str(t), "-i", video_path,
        "-vframes", "1", out_img
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"Extracted {out_img}")
