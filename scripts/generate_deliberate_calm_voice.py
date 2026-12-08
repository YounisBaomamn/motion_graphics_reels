import requests
import json
import base64
import time
import subprocess
from pathlib import Path

API_KEY = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"

OUTPUT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_deliberate")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sentences = [
    {
        "id": "s1_hook",
        "text": "في Odoo 20، وإطار OWL 3.. أودو حذفت رسمياً أهم ميزة كان يعتمد عليها المطورين، وهي this.env."
    },
    {
        "id": "s2_problem",
        "text": "سابقاً.. كنا نشارك البيانات عبر useSubEnv ونقرأها من this.env، وهذا كان يسبب فوضى وتداخل في الـ State العامة."
    },
    {
        "id": "s3_plugins",
        "text": "الآن.. التحول صار كامل إلى نظام الـ Plugins الصريح والمحكوم."
    },
    {
        "id": "s4_action",
        "text": "بضغطة واحدة، تستدعي usePlugin، ويصير كودك منظم، Type-Safe، ومحمي تماماً."
    },
    {
        "id": "s5_cta",
        "text": "احفظ هذا المرجع لتطوير موديولاتك القادمة، وتابع الحساب للمزيد."
    }
]

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps"
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "xi-api-key": API_KEY
}

sentence_clips = []
all_words = []
current_timeline = 0.0

PAUSE_BETWEEN_SENTENCES = 1.30 # Generous 1.30s pause between sections

session = requests.Session()

for idx, item in enumerate(sentences):
    payload = {
        "text": item["text"],
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.65,
            "similarity_boost": 0.88,
            "style": 0.0,
            "speed": 0.86, # 0.86 speed = calm, deliberate, relaxed
            "use_speaker_boost": True
        }
    }
    print(f"Synthesizing {idx+1}/{len(sentences)}: {item['id']} at speed 0.86...")
    
    res_data = None
    for attempt in range(4):
        try:
            resp = session.post(url, json=payload, headers=headers, timeout=30)
            if resp.status_code == 200:
                res_data = resp.json()
                break
            else:
                print(f"Attempt {attempt+1} failed with status {resp.status_code}: {resp.text}")
                time.sleep(2)
        except Exception as ex:
            print(f"Attempt {attempt+1} connection error: {ex}")
            time.sleep(2)
            
    if not res_data:
        print(f"Fatal error synthesizing {item['id']}")
        sys.exit(1)
        
    audio_bytes = base64.b64decode(res_data["audio_base64"])
    raw_mp3 = OUTPUT_DIR / f"{item['id']}.mp3"
    with open(raw_mp3, "wb") as f:
        f.write(audio_bytes)
        
    alignment = res_data.get("alignment", {})
    chars = alignment.get("characters", [])
    starts = alignment.get("character_start_times_seconds", [])
    ends = alignment.get("character_end_times_seconds", [])
    
    cur_word = ""
    cur_start = None
    cur_end = None
    
    for c, s, e in zip(chars, starts, ends):
        if c in [" ", ".", "!", "،", "؟", "…", "—"]:
            if cur_word:
                all_words.append({
                    "word": cur_word,
                    "sentence_id": item["id"],
                    "start": round(current_timeline + cur_start, 2),
                    "end": round(current_timeline + cur_end, 2)
                })
                cur_word = ""
                cur_start = None
                cur_end = None
        else:
            if cur_start is None:
                cur_start = s
            cur_end = e
            cur_word += c
    if cur_word:
        all_words.append({
            "word": cur_word,
            "sentence_id": item["id"],
            "start": round(current_timeline + cur_start, 2),
            "end": round(current_timeline + cur_end, 2)
        })

    clean_wav = OUTPUT_DIR / f"{item['id']}.wav"
    subprocess.run(["ffmpeg", "-y", "-i", str(raw_mp3), "-ar", "44100", "-ac", "1", str(clean_wav)], check=True, capture_output=True)
    
    probe_cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(clean_wav)]
    dur = float(subprocess.check_output(probe_cmd).decode().strip())
    
    sentence_clips.append({
        "id": item["id"],
        "wav": clean_wav,
        "duration": dur,
        "start_time": current_timeline,
        "end_time": current_timeline + dur
    })
    
    current_timeline += dur + PAUSE_BETWEEN_SENTENCES

print(f"Total speech timeline: {current_timeline:.2f}s")

# Concatenate with 1.3s pauses
concat_list = OUTPUT_DIR / "concat_list.txt"
with open(concat_list, "w", encoding="utf-8") as f:
    for i, sc in enumerate(sentence_clips):
        f.write(f"file '{sc['wav'].name}'\n")
        if i < len(sentence_clips) - 1:
            silence_wav = OUTPUT_DIR / f"silence_{i}.wav"
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                "-t", str(PAUSE_BETWEEN_SENTENCES), str(silence_wav)
            ], check=True, capture_output=True)
            f.write(f"file '{silence_wav.name}'\n")

raw_combined = OUTPUT_DIR / "raw_combined.wav"
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0",
    "-i", str(concat_list),
    "-c", "copy",
    str(raw_combined)
], check=True)

# Studio Mastering Chain
mastered_voice = OUTPUT_DIR / "younis_calm_mastered.wav"
filter_chain = (
    "highpass=f=80,"
    "equalizer=f=220:t=q:w=1.2:g=2.2,"
    "equalizer=f=4500:t=q:w=1.5:g=2.8,"
    "compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,"
    "loudnorm=I=-14:LRA=7:TP=-1.5"
)
subprocess.run([
    "ffmpeg", "-y",
    "-i", str(raw_combined),
    "-af", filter_chain,
    str(mastered_voice)
], check=True)

with open(OUTPUT_DIR / "words.json", "w", encoding="utf-8") as f:
    json.dump(all_words, f, ensure_ascii=False, indent=2)

with open(OUTPUT_DIR / "sentence_clips.json", "w", encoding="utf-8") as f:
    json.dump(sentence_clips, f, default=str, ensure_ascii=False, indent=2)

print(f"Master voiceover generated: {mastered_voice}")
