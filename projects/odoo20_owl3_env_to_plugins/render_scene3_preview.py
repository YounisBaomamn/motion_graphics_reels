import asyncio
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess
from render_final_reel import Owl3MigrationReelEngine, COLOR_BG_DARK, FFMPEG_PATH

engine = Owl3MigrationReelEngine()
out_mp4 = Path(r"D:\motion_graphics_reels\output\preview_scene3_fixed.mp4")
dur = 14.0
fps = 30
total_frames = int(dur * fps)

pipe_cmd = [
    FFMPEG_PATH, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{engine.W}x{engine.H}",
    "-pix_fmt", "rgb24",
    "-r", str(fps),
    "-i", "-",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    str(out_mp4)
]

proc = subprocess.Popen(pipe_cmd, stdin=subprocess.PIPE)

for frame_idx in range(total_frames):
    t = frame_idx / fps
    im = Image.new("RGB", (engine.W, engine.H), COLOR_BG_DARK)
    draw = ImageDraw.Draw(im)
    engine.render_scene_3(im, draw, t, dur)
    proc.stdin.write(im.tobytes())

proc.stdin.close()
proc.wait()
print(f"Scene 3 fixed preview rendered: {out_mp4}")
