import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"D:\motion_graphics_reels\scripts")
from audio_engine import analyze_audio

IN_DIR = Path(r"D:\motion_graphics_reels\assets\voice_samples_2026_11_25")
CLEAN_DIR = IN_DIR / "cleaned"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

# Gentle studio cleanup: 85Hz high-pass (cuts AC rumble), light afftdn (10dB room noise),
# and natural -16 LUFS / -1.5 dBTP without heavy compression so ElevenLabs learns your true dynamics.
CLEAN_FILTER = "highpass=f=85,afftdn=nr=10:nf=-48:tn=1,loudnorm=I=-16:LRA=7:TP=-1.5"

for wav in sorted(IN_DIR.glob("*.wav")):
    out_wav = CLEAN_DIR / f"{wav.stem}_clean.wav"
    out_mp3 = CLEAN_DIR / f"{wav.stem}_clean.mp3"

    subprocess.run([
        "ffmpeg", "-y", "-i", str(wav),
        "-af", CLEAN_FILTER,
        "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le",
        str(out_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        "ffmpeg", "-y", "-i", str(out_wav),
        "-c:a", "libmp3lame", "-b:a", "256k",
        str(out_mp3),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    m = analyze_audio(out_wav)
    print(f"{out_wav.name}: {m}")
