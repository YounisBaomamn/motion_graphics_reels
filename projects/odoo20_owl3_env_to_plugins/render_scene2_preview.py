import asyncio
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess
from render_final_reel import Owl3MigrationReelEngine, TEMP_DIR, COLOR_BG_DARK, FFMPEG_PATH

engine = Owl3MigrationReelEngine()
out_mp4 = Path(r"D:\motion_graphics_reels\output\preview_scene2_centered.mp4")
dur = 12.0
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
    engine.render_scene_2(im, draw, t, dur)
    proc.stdin.write(im.tobytes())

proc.stdin.close()
proc.wait()
print(f"Scene 2 centered preview rendered: {out_mp4}")
