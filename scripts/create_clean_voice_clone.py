# -*- coding: utf-8 -*-
"""
Enhances the 4 cleanest 48kHz recordings and uploads them to ElevenLabs
to create a fresh, studio-clean Instant Voice Clone (preserving the old voice).
Then generates a single 5-second test sample for listening verification.
"""

import json
import os
import subprocess
from pathlib import Path

import requests

API_KEY = os.environ.get("ELEVENLABS_API_KEY", "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc")

SRC_DIR = Path(r"D:\motion_graphics_reels\assets\voice_samples_2026_11_25")
ENH_DIR = SRC_DIR / "studio_enhanced"
ENH_DIR.mkdir(parents=True, exist_ok=True)

CLEAN_CLIPS = [
    "03_9_41_14.wav",  # Hook (14.9s)
    "06_9_43_11.wav",  # OWL 2 (23.6s)
    "01_9_41_10.wav",  # OWL 3 (21.4s)
    "04_9_41_17.wav",  # CTA (15.7s)
]

# Studio voice enhancement for cloning:
# - 85Hz high-pass (cuts room/AC rumble)
# - afftdn=12dB (removes subtle room noise)
# - Gentle warmth (200Hz +1.8dB) & crisp clarity (4.5kHz +2.2dB)
# - Natural -16 LUFS / -1.5 dBTP (preserves dynamic range)
STUDIO_ENHANCE_FILTER = (
    "highpass=f=85,"
    "afftdn=nr=12:nf=-48:tn=1,"
    "equalizer=f=200:t=q:w=1.2:g=1.8,"
    "equalizer=f=4500:t=q:w=1.5:g=2.2,"
    "loudnorm=I=-16:LRA=7:TP=-1.5"
)


def main():
    enhanced_files = []
    for fname in CLEAN_CLIPS:
        in_wav = SRC_DIR / fname
        out_mp3 = ENH_DIR / f"{in_wav.stem}_studio.mp3"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(in_wav),
            "-af", STUDIO_ENHANCE_FILTER,
            "-ar", "44100", "-ac", "1",
            "-c:a", "libmp3lame", "-b:a", "256k",
            str(out_mp3),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        enhanced_files.append(out_mp3)
        print(f"Enhanced: {out_mp3.name} ({out_mp3.stat().st_size // 1024} KB)")

    # Upload to ElevenLabs /v1/voices/add
    url_add = "https://api.elevenlabs.io/v1/voices/add"
    headers = {"xi-api-key": API_KEY}
    data = {
        "name": "younis_studio_v2",
        "description": "Eng. Younis - Clean 48kHz Studio Tech Voice (White Saudi/Yemeni Dialect) - No WhatsApp compression.",
        "remove_background_noise": "true",
        "labels": json.dumps({"language": "ar", "accent": "saudi", "use_case": "tech_reels"}),
    }

    open_files = []
    try:
        files_payload = []
        for p in enhanced_files:
            fh = open(p, "rb")
            open_files.append(fh)
            files_payload.append(("files", (p.name, fh, "audio/mpeg")))

        print("Uploading 4 studio-enhanced clips to ElevenLabs...")
        resp = requests.post(url_add, headers=headers, data=data, files=files_payload, timeout=90)
    finally:
        for fh in open_files:
            fh.close()

    if resp.status_code != 200:
        raise RuntimeError(f"ElevenLabs voices/add failed: HTTP {resp.status_code} - {resp.text}")

    new_voice_id = resp.json().get("voice_id")
    print(f"NEW CLONED VOICE CREATED: voice_id={new_voice_id}")

    # Generate 1 short 5-second test sample using locked Variant 1 settings
    test_text = "إدارة مبيعاتك وتقاريرك مع أودو... ما صارت بس أسرع، صارت أوضح بكثير!"
    tts_url = f"https://api.elevenlabs.io/v1/text-to-speech/{new_voice_id}"
    tts_headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": API_KEY,
    }
    tts_payload = {
        "text": test_text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.40,
            "similarity_boost": 0.72,
            "style": 0.15,
            "speed": 1.00,
            "use_speaker_boost": True,
        },
    }

    tts_resp = requests.post(tts_url, headers=tts_headers, json=tts_payload, timeout=45)
    if tts_resp.status_code != 200:
        raise RuntimeError(f"Test TTS failed: HTTP {tts_resp.status_code} - {tts_resp.text}")

    test_out = Path(r"D:\motion_graphics_reels\audio_quality_tests\voice_tuning\younis_studio_v2_test.mp3")
    test_out.write_bytes(tts_resp.content)

    # Probe duration
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(test_out),
    ]).decode().strip())

    result = {
        "new_voice_id": new_voice_id,
        "voice_name": "younis_studio_v2",
        "source_clips": [p.name for p in enhanced_files],
        "test_clip": str(test_out),
        "test_duration_s": round(dur, 3),
        "test_characters_consumed": len(test_text),
    }
    (ENH_DIR / "new_voice_info.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"5s Test Clip saved: {test_out} ({dur:.2f}s, {len(test_text)} chars)")


if __name__ == "__main__":
    main()
