import requests
import json
import base64
import subprocess
from pathlib import Path

API_KEY = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"

OUTPUT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_calm")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

raw_mp3 = OUTPUT_DIR / "younis_calm_raw.mp3"
mastered_wav = OUTPUT_DIR / "younis_calm_mastered.wav"
alignment_json = OUTPUT_DIR / "alignment.json"

# Write English terms directly in English, add natural pauses (commas, periods)
script_text = (
    "في أودو عشرين، وإطار OWL 3.. "
    "أودو حذفت رسمياً أهم ميزة كان يعتمد عليها المطورين، وهي this.env. "
    "سابقاً.. كنا نشارك البيانات عبر useSubEnv ونقرأها من this.env، "
    "وهذا كان يسبب فوضى وتداخل في الـ State العامة. "
    "الآن.. التحول صار كامل إلى نظام الـ Plugins. "
    "بضغطة واحدة، تستدعي usePlugin، "
    "ويصير كودك منظم، Type-Safe، ومحمي تماماً. "
    "احفظ هذا المرجع لتطوير موديولاتك القادمة، وتابع الحساب للمزيد."
)

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps"
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "xi-api-key": API_KEY
}
payload = {
    "text": script_text,
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
        "stability": 0.58,
        "similarity_boost": 0.88,
        "style": 0.05,
        "use_speaker_boost": True
    }
}

print("Synthesizing calm, professional voiceover with English terms...")
resp = requests.post(url, json=payload, headers=headers)
print("Status:", resp.status_code)

if resp.status_code == 200:
    res_data = resp.json()
    audio_bytes = base64.b64decode(res_data["audio_base64"])
    with open(raw_mp3, "wb") as f:
        f.write(audio_bytes)
    
    with open(alignment_json, "w", encoding="utf-8") as f:
        json.dump(res_data.get("alignment", {}), f, ensure_ascii=False, indent=2)

    # Mastering chain
    filter_chain = (
        "highpass=f=80,"
        "equalizer=f=220:t=q:w=1.2:g=2.2,"
        "equalizer=f=4500:t=q:w=1.5:g=2.8,"
        "compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,"
        "loudnorm=I=-14:LRA=7:TP=-1.5"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_mp3),
        "-af", filter_chain,
        "-ar", "44100", "-ac", "1",
        str(mastered_wav)
    ]
    subprocess.run(cmd, check=True)
    print("Mastered calm voiceover saved:", mastered_wav)
else:
    print("Error:", resp.text)
