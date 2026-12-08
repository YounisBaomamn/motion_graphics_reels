import json
import subprocess
from pathlib import Path

proj = Path(r"D:\motion_graphics_reels\projects\antigravity_students_reel")
sfx = Path(r"D:\motion_graphics_reels\assets\sfx")
meta = json.loads((proj / "timeline_meta.json").read_text(encoding="utf-8"))
ids = ["scene0", "scene1", "scene2", "scene3", "scene4"]

vlist = proj / "vconcat.txt"
lines = []
for i in ids:
    p = (proj / "scenes" / f"{i}.mp4").as_posix()
    lines.append(f"file '{p}'")
vlist.write_text("\n".join(lines), encoding="utf-8")

vid_full = proj / "video_full.mp4"
subprocess.run(
    ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(vlist), "-c", "copy", str(vid_full)],
    check=True,
)

inputs = ["-i", str(sfx / "lofi_ambient.wav")]
filter_parts = ["[1:a]aloop=loop=-1:size=2e+09,volume=0.08[bgm]"]
offset_ms = 0
mix_labels = ["[bgm]"]
in_idx = 2

for idx, sid in enumerate(ids):
    wav = proj / "audio" / f"{sid}.wav"
    inputs += ["-i", str(wav)]
    filter_parts.append(f"[{in_idx}:a]adelay={offset_ms}|{offset_ms}[v{idx}]")
    mix_labels.append(f"[v{idx}]")
    in_idx += 1
    if idx > 0:
        inputs += ["-i", str(sfx / "whoosh.wav")]
        w_ms = max(0, offset_ms - 200)
        filter_parts.append(f"[{in_idx}:a]volume=0.35,adelay={w_ms}|{w_ms}[w{idx}]")
        mix_labels.append(f"[w{idx}]")
        in_idx += 1
    offset_ms += int(round(meta[sid]["scene_duration"] * 1000))

total_dur = offset_ms / 1000.0
labels_str = "".join(mix_labels)
filter_parts.append(
    f"{labels_str}amix=inputs={len(mix_labels)}:duration=longest:normalize=0,atrim=0:{total_dur:.2f}[aout]"
)

out_mp4 = proj / "antigravity_students_reel_preview.mp4"
subprocess.run(
    ["ffmpeg", "-y", "-i", str(vid_full)]
    + inputs
    + [
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "0:v",
        "-map",
        "[aout]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        str(out_mp4),
    ],
    check=True,
)
print("PREVIEW_READY:", out_mp4)
