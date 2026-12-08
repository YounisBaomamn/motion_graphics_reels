import subprocess
from pathlib import Path

out_dir = Path(r"d:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\extracted_frames")
out_dir.mkdir(exist_ok=True)

# Extract frames every 0.25 seconds for the first 5 seconds
cmd = [
    "ffmpeg", "-y",
    "-i", r"D:\motion_graphics_reels\output\odoo20_owl3_env_to_plugins_reel.mp4",
    "-vf", "fps=4",
    "-t", "5",
    str(out_dir / "frame_%03d.png")
]
subprocess.run(cmd, check=True)
print("Extracted frames!")
