# -*- coding: utf-8 -*-
"""
Standalone Diagnostic Script: Micro-Tuning ElevenLabs Generation Quality.
Generates 3 raw single-sentence MP3 variants into audio_quality_tests/voice_tuning/
with zero BGM, SFX, normalization, or post-processing filters.
"""

import json
import os
import subprocess
from pathlib import Path

import requests

API_KEY = os.environ.get("ELEVENLABS_API_KEY", "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc")
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"
MODEL_ID = "eleven_multilingual_v2"

TEST_SENTENCE = "إدارة مبيعاتك وتقاريرك مع أودو... ما صارت بس أسرع، صارت أوضح بكثير!"

OUT_DIR = Path(r"D:\motion_graphics_reels\audio_quality_tests\voice_tuning")
OUT_DIR.mkdir(parents=True, exist_ok=True)

VARIANTS = [
    {
        "filename": "variant_1_expressive.mp3",
        "voice_settings": {
            "stability": 0.40,
            "similarity_boost": 0.70,
            "speed": 1.00,
            "style": 0.15,
            "use_speaker_boost": True,
        },
    },
    {
        "filename": "variant_2_balanced.mp3",
        "voice_settings": {
            "stability": 0.50,
            "similarity_boost": 0.75,
            "speed": 1.00,
            "style": 0.0,
            "use_speaker_boost": True,
        },
    },
    {
        "filename": "variant_3_energetic.mp3",
        "voice_settings": {
            "stability": 0.35,
            "similarity_boost": 0.65,
            "speed": 1.03,
            "style": 0.20,
            "use_speaker_boost": True,
        },
    },
]


def probe_duration(path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    return round(float(subprocess.check_output(cmd).decode().strip()), 3)


def main():
    char_count_per_run = len(TEST_SENTENCE)
    assert char_count_per_run < 100, f"Sentence too long: {char_count_per_run} chars"

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": API_KEY,
    }

    metadata = {
        "voice_id": VOICE_ID,
        "model_id": MODEL_ID,
        "test_sentence": TEST_SENTENCE,
        "characters_per_variant": char_count_per_run,
        "total_characters_consumed": 0,
        "post_processing": "None (raw ElevenLabs MP3 output only)",
        "variants": [],
    }

    session = requests.Session()
    for v in VARIANTS:
        out_path = OUT_DIR / v["filename"]
        payload = {
            "text": TEST_SENTENCE,
            "model_id": MODEL_ID,
            "voice_settings": v["voice_settings"],
        }

        resp = session.post(url, headers=headers, json=payload, timeout=45)
        if resp.status_code != 200:
            raise RuntimeError(f"ElevenLabs API error for {v['filename']}: HTTP {resp.status_code} - {resp.text}")

        out_path.write_bytes(resp.content)
        dur = probe_duration(out_path)
        metadata["total_characters_consumed"] += char_count_per_run
        metadata["variants"].append({
            "filename": v["filename"],
            "path": str(out_path),
            "size_bytes": len(resp.content),
            "duration_s": dur,
            "voice_settings": v["voice_settings"],
        })
        print(f"Generated {v['filename']}: {dur}s ({len(resp.content)} bytes)")

    meta_path = OUT_DIR / "tuning_metadata.json"
    meta_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Total characters consumed: {metadata['total_characters_consumed']}")
    print(f"Metadata saved to: {meta_path}")


if __name__ == "__main__":
    main()
