import subprocess
import os

video_path = r"D:\motion_graphics_reels\output\odoo20_owl3_env_to_plugins_reel.mp4"
out_dir = r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\verify_frames"
os.makedirs(out_dir, exist_ok=True)

# Extract frames at key times:
# 3.0s (Scene 0 hook), 14.0s (Scene 1 IDE), 24.0s (Scene 2 Card 1 & 2), 30.0s (Scene 2 Card 3 & 4)
times = [3.0, 14.0, 24.0, 30.0]
for t in times:
    out_img = os.path.join(out_dir, f"frame_{t:.1f}s.png")
    cmd = [
        "ffmpeg", "-y", "-ss", str(t), "-i", video_path,
        "-vframes", "1", out_img
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"Extracted {out_img}, exists: {os.path.exists(out_img)}")
