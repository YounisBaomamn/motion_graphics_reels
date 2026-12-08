import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"D:\motion_graphics_reels\scripts")
from audio_engine import analyze_audio

UPLOAD_FILES = [
    ("01_9_41_10", r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\media_1795589083855_fa731500.mp4"),
    ("02_9_41_11", r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\media_1795589083853_5dd30d67.mp4"),
    ("03_9_41_14", r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\media_1795589083853_d311322e.mp4"),
    ("04_9_41_17", r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\media_1795589083853_d380ac65.mp4"),
    ("05_9_42_10", r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\media_1795589083855_d94d58ca.mp4"),
    ("06_9_43_11", r"C:\Users\Younis\.gemini\antigravity\brain\0fd21708-66d3-44d7-8eff-ac5d83e09c75\.user_uploaded\media_1795589083854_15ff65e5.mp4"),
]

OUT_DIR = Path(r"D:\motion_graphics_reels\assets\voice_samples_2026_11_25")
OUT_DIR.mkdir(parents=True, exist_ok=True)

total_dur = 0.0
for name, src in UPLOAD_FILES:
    # Probe stream info
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=codec_name,sample_rate,channels,bit_rate",
        "-of", "json", src
    ]).decode()
    s_info = json.loads(probe).get("streams", [{}])[0]

    wav_path = OUT_DIR / f"{name}.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", src,
        "-vn", "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le",
        str(wav_path)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    metrics = analyze_audio(wav_path)
    total_dur += metrics["duration_s"]
    print(f"{name}: codec={s_info.get('codec_name')} sr={s_info.get('sample_rate')} br={s_info.get('bit_rate')} | {metrics}")

print(f"Total duration across 6 clips: {total_dur:.2f}s ({total_dur/60:.2f} min)")
