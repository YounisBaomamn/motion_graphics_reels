import os
import sys
import json
import base64
import requests
from pathlib import Path

API_KEY = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps"
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "xi-api-key": API_KEY
}

# Test text with phonetic Arabic for "أودو عشرين", but English for other tech terms
# And with clear paragraph separators
test_script = (
    "في أودو عشرين وإطار OWL 3... حذفت Odoo رسمياً أهم ميزة كان يعتمد عليها المطورين، وهي this.env.\n\n"
    "سابقاً... كنا نشارك البيانات عبر useSubEnv ونقرأها من this.env... وهذا كان يسبب فوضى وتداخل في الـ State العامة.\n\n"
    "الآن... التحول صار كامل إلى نظام الـ Plugins الصريح والمحكوم.\n\n"
    "بضغطة واحدة، تستدعي usePlugin... ويصير كودك منظم، Type-Safe، ومحمي تماماً.\n\n"
    "احفظ هذا المرجع لتطوير موديولاتك القادمة، وتابع الحساب للمزيد."
)

payload = {
    "text": test_script,
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
        "stability": 0.65,
        "similarity_boost": 0.88,
        "style": 0.0,
        "speed": 0.90, # 0.90 speed gives a calm, articulate, measured delivery
        "use_speaker_boost": True
    }
}

print("Synthesizing test with paragraph breaks...")
resp = requests.post(url, headers=headers, json=payload, timeout=60)
if resp.status_code != 200:
    print("Error:", resp.status_code, resp.text)
    sys.exit(1)

data = resp.json()
audio_bytes = base64.b64decode(data["audio_base64"])
out_p = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\test_breaks.mp3")
out_p.write_bytes(audio_bytes)
print(f"Saved to: {out_p}")

# Inspect alignment to see duration and pauses
alignment = data.get("alignment", {})
chars = alignment.get("characters", [])
starts = alignment.get("character_start_times_seconds", [])
ends = alignment.get("character_end_times_seconds", [])

if ends:
    print(f"Total duration: {ends[-1]:.2f}s")

# Let's inspect pauses between sentences
words = []
curr_w = []
w_st = None
w_en = None

for i, ch in enumerate(chars):
    st = starts[i]
    en = ends[i]
    if ch.strip() == "":
        if curr_w:
            w_text = "".join(curr_w).strip("،.؟!-—…\n ")
            if w_text:
                words.append({"word": w_text, "start": round(w_st, 3), "end": round(w_en, 3)})
            curr_w = []
            w_st = None
            w_en = None
    else:
        if w_st is None:
            w_st = st
        w_en = en
        curr_w.append(ch)

if curr_w:
    w_text = "".join(curr_w).strip("،.؟!-—…\n ")
    if w_text:
        words.append({"word": w_text, "start": round(w_st, 3), "end": round(w_en, 3)})

print(f"Total words: {len(words)}")
# Check gap after this.env (end of sentence 1)
for i in range(len(words)-1):
    gap = words[i+1]["start"] - words[i]["end"]
    if gap > 0.4:
        print(f"Pause after '{words[i]['word']}': {gap:.2f}s (next: '{words[i+1]['word']}')")
