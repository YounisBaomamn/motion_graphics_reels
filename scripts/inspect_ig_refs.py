import os
import json
import subprocess
from pathlib import Path
import requests

REF_DIR = Path(r"D:\motion_graphics_reels\references\ig_voice_refs")
REF_DIR.mkdir(parents=True, exist_ok=True)

URLS = [
    ("01_DgF_0yKxmPU", "https://www.instagram.com/reel/DgF_0yKxmPU/"),
    ("02_DgFeKEaSKzj", "https://www.instagram.com/reel/DgFeKEaSKzj/"),
    ("03_DgFSICet5r_", "https://www.instagram.com/reel/DgFSICet5r_/"),
    ("04_DgCv6FTtVIf", "https://www.instagram.com/reel/DgCv6FTtVIf/"),
    ("05_Df143kyhoPn", "https://www.instagram.com/reel/Df143kyhoPn/"),
    ("06_DgF4asSN0FT", "https://www.instagram.com/reel/DgF4asSN0FT/"),
    ("07_DgDTsTFteyu", "https://www.instagram.com/reel/DgDTsTFteyu/"),
]

# 1. Inspect ElevenLabs cloned voice samples metadata (free GET)
key = os.environ.get("ELEVENLABS_API_KEY", "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc")
r = requests.get("https://api.elevenlabs.io/v1/voices/o2VTdHgIhw3GJ3Kn3rKY", headers={"xi-api-key": key}, timeout=15)
if r.status_code == 200:
    samples = r.json().get("samples", [])
    print("=== ELEVENLABS CLONE SOURCE SAMPLES ===")
    for s in samples:
        print(f"  - {s.get('file_name')} | size={s.get('size_bytes')} bytes | mime={s.get('mime_type')}")

# 2. Download Instagram reel audio via yt-dlp
print("\n=== DOWNLOADING INSTAGRAM REEL AUDIO ===")
for name, url in URLS:
    out_tmpl = str(REF_DIR / f"{name}.%(ext)s")
    cmd = [
        "yt-dlp",
        "-x", "--audio-format", "wav",
        "--no-playlist",
        "--quiet", "--no-warnings",
        "-o", out_tmpl,
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    wav_path = REF_DIR / f"{name}.wav"
    if res.returncode == 0 and wav_path.exists():
        print(f"  [OK] {name}.wav ({wav_path.stat().st_size // 1024} KB)")
    else:
        print(f"  [FAIL] {name}: {res.stderr.strip()[:200]}")
