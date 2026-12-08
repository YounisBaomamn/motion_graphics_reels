import os
import sys
import json
import base64
import subprocess
import requests
from pathlib import Path

PROJECT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
OUTPUT_VOICE_DIR = PROJECT_DIR / "voice_unified"
OUTPUT_VOICE_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"

# Unified text with natural pauses via punctuation (zero artificial zero-padding)
# Strict requirement: "Odoo" always in English, all tech terms in English
FULL_SCRIPT = (
    "في Odoo 20 وإطار OWL 3... "
    "Odoo حذفت رسمياً أهم ميزة كان يعتمد عليها المطورين، وهي this.env. "
    "سابقاً... كنا نشارك البيانات عبر useSubEnv ونقرأها من this.env، "
    "وهذا كان يسبب فوضى وتداخل في الـ State العامة. "
    "الآن... التحول صار كامل إلى نظام الـ Plugins الصريح والمحكوم. "
    "بضغطة واحدة، تستدعي usePlugin، ويصير كودك منظم، Type-Safe، ومحمي تماماً. "
    "احفظ هذا المرجع لتطوير موديولاتك القادمة، وتابع الحساب للمزيد."
)

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps"
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "xi-api-key": API_KEY
}

payload = {
    "text": FULL_SCRIPT,
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
        "stability": 0.60,
        "similarity_boost": 0.88,
        "style": 0.0,
        "speed": 0.98, # Natural human speed, articulate without sluggishness
        "use_speaker_boost": True
    }
}

print("Synthesizing unified natural voice in ElevenLabs...")
session = requests.Session()
response = session.post(url, headers=headers, json=payload, timeout=60)

if response.status_code != 200:
    print(f"Error {response.status_code}: {response.text}")
    sys.exit(1)

data = response.json()
audio_bytes = base64.b64decode(data["audio_base64"])
alignment = data.get("alignment", {})

raw_audio_path = OUTPUT_VOICE_DIR / "younis_unified_raw.mp3"
raw_audio_path.write_bytes(audio_bytes)
print(f"Saved raw audio to: {raw_audio_path}")

# Extract words with timestamps
chars = alignment.get("characters", [])
char_starts = alignment.get("character_start_times_seconds", [])
char_ends = alignment.get("character_end_times_seconds", [])

words = []
current_word = []
word_start = None
word_end = None

for i, ch in enumerate(chars):
    st = char_starts[i]
    en = char_ends[i]
    
    if ch.strip() == "":
        if current_word:
            w_text = "".join(current_word).strip()
            # Clean punctuation from word
            clean_w = w_text.strip("،.؟!-—…")
            if clean_w:
                words.append({
                    "word": clean_w,
                    "start": round(word_start, 3),
                    "end": round(word_end, 3)
                })
            current_word = []
            word_start = None
            word_end = None
    else:
        if word_start is None:
            word_start = st
        word_end = en
        current_word.append(ch)

if current_word:
    w_text = "".join(current_word).strip()
    clean_w = w_text.strip("،.؟!-—…")
    if clean_w:
        words.append({
            "word": clean_w,
            "start": round(word_start, 3),
            "end": round(word_end, 3)
        })

print(f"Extracted {len(words)} words from alignment.")

# Merge compound tokens
def merge_compounds(w_list):
    merged = []
    i = 0
    while i < len(w_list):
        w = w_list[i]
        if i + 1 < len(w_list):
            next_w = w_list[i + 1]
            pair = (w["word"], next_w["word"])
            if pair in [("Odoo", "20"), ("OWL", "3"), ("this", "env"), ("Type", "Safe")]:
                label_map = {
                    ("Odoo", "20"): "Odoo 20",
                    ("OWL", "3"): "OWL 3",
                    ("this", "env"): "this.env",
                    ("Type", "Safe"): "Type-Safe"
                }
                merged.append({
                    "word": label_map[pair],
                    "start": w["start"],
                    "end": next_w["end"]
                })
                i += 2
                continue
        merged.append(w)
        i += 1
    return merged

merged_words = merge_compounds(words)
words_path = OUTPUT_VOICE_DIR / "words.json"
with open(words_path, "w", encoding="utf-8") as f:
    json.dump(merged_words, f, ensure_ascii=False, indent=2)
print(f"Saved merged words ({len(merged_words)} words) to: {words_path}")

# Studio mastering with FFmpeg
mastered_audio_path = OUTPUT_VOICE_DIR / "younis_unified_mastered.wav"
master_filter = (
    "highpass=f=80,"
    "equalizer=f=220:t=q:w=1.2:g=2.2,"
    "equalizer=f=4500:t=q:w=1.5:g=2.8,"
    "compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,"
    "loudnorm=I=-14:LRA=7:TP=-1.5"
)

cmd = [
    "ffmpeg", "-y",
    "-i", str(raw_audio_path),
    "-af", master_filter,
    "-ar", "44100",
    str(mastered_audio_path)
]
subprocess.run(cmd, check=True)
print(f"Mastered voice saved to: {mastered_audio_path}")

# Get audio duration
probe_cmd = [
    "ffprobe", "-v", "error",
    "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1",
    str(mastered_audio_path)
]
duration_str = subprocess.check_output(probe_cmd).decode().strip()
print(f"Total Unified Voice Duration: {float(duration_str):.2f} seconds")
