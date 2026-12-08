import subprocess
from pathlib import Path

out_dir = Path(r"d:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\new_video_frames")
out_dir.mkdir(exist_ok=True)

# Extract frames at 1.2s, 1.8s, 2.8s, 3.8s, 4.8s, 5.5s
times = [1.2, 1.8, 2.8, 3.8, 4.8, 5.5]
for t in times:
    out_img = out_dir / f"frame_at_{t:.1f}s.png"
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(t),
        "-i", r"D:\motion_graphics_reels\output\odoo20_owl3_env_to_plugins_reel.mp4",
        "-vframes", "1",
        str(out_img)
    ]
    subprocess.run(cmd, check=True)
print("Extracted verification frames from final video!")
