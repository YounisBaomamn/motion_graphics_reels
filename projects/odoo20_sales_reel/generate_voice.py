# -*- coding: utf-8 -*-
import os
import sys
import asyncio
import subprocess
from pathlib import Path
import edge_tts

BASE_DIR = Path(r"D:\motion_graphics_reels")
PROJECT_DIR = BASE_DIR / "projects" / "odoo20_sales_reel"
PROJECT_DIR.mkdir(parents=True, exist_ok=True)
FFMPEG_PATH = "ffmpeg"

SCENES = [
    {
        "idx": 0,
        "name": "Hook",
        "voice_text": "أودو 20 غيّر قواعد اللعبة في المبيعات! ميزات كنا نبرمجها مخصصة، صارت اليوم مدمجة بالنظام."
    },
    {
        "idx": 1,
        "name": "Lock Invoicing",
        "voice_text": "أولاً: ميزة قفل الفوترة الجديدة. وقّف الفواتير واحمِ حساباتك، وبنفس الوقت عدّل بنودك بدون ما تجمّد أمر البيع."
    },
    {
        "idx": 2,
        "name": "Modular Quotations",
        "voice_text": "ما يحتاج تسجل منتج عشان تبيع خدمة سريعة؛ اكتب الوصف مباشرة! وقوالب العروض صارت تنحفظ كأقسام تختارها مع صور المنتجات بضغطة زر."
    },
    {
        "idx": 3,
        "name": "Margins & Commissions",
        "voice_text": "هوامش الربح صارت تفاعلية بالسطر، عدل الهامش والسعر يتحدث بلحظتها! والأهم؟ العمولات صارت تنحسب على المحصل كاش، مو بس فواتير على الورق."
    },
    {
        "idx": 4,
        "name": "Impact & Architecture",
        "voice_text": "للشركات: تسريع صفقات وحماية للسيولة. وللمطورين: ترقيم أسطر أصيل ومعمارية تقلل الكود المخصص."
    },
    {
        "idx": 5,
        "name": "Outro CTA",
        "voice_text": "أودو 20 بيغير طريقتك بالكامل! جاهز تجهز نظامك للترقية؟ شاركنا رأيك بالتعليقات وتواصل معنا للاستشارات والتطوير!"
    }
]

def get_audio_duration(audio_path: str) -> float:
    cmd = [FFMPEG_PATH, "-i", str(audio_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            try:
                parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
                return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
            except Exception:
                pass
    return 5.0

async def save_with_retry(text: str, voice: str, rate: str, out_file: Path, max_retries: int = 4):
    for attempt in range(1, max_retries + 1):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate)
            await comm.save(str(out_file))
            if out_file.exists() and out_file.stat().st_size > 1000:
                return
        except Exception as e:
            print(f"      [Retry {attempt}/{max_retries}] Error: {e}")
            await asyncio.sleep(1.5 * attempt)
    raise RuntimeError(f"Failed to generate audio for text after {max_retries} retries.")

async def synthesize_all():
    voice = "ar-SA-HamedNeural"
    total_time = 0.0
    results = []
    
    print("🎙️ Synthesizing dynamic studio voiceovers with edge-tts (Rate: +15%)...")
    for sc in SCENES:
        idx = sc["idx"]
        mp3_file = PROJECT_DIR / f"scene_{idx}.mp3"
        wav_file = PROJECT_DIR / f"scene_{idx}.wav"
        
        await save_with_retry(sc["voice_text"], voice, "+15%", mp3_file)
        
        # Convert to 44.1kHz mono WAV
        subprocess.run([
            FFMPEG_PATH, "-y", "-i", str(mp3_file),
            "-ar", "44100", "-ac", "1",
            str(wav_file)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        dur = get_audio_duration(str(wav_file))
        start_t = total_time
        end_t = total_time + dur + 0.25 # breathing buffer
        total_time = end_t
        results.append({
            "idx": idx,
            "name": sc["name"],
            "dur": dur,
            "start": start_t,
            "end": end_t
        })
        print(f"   ✔ Scene {idx} [{sc['name']}]: {dur:.2f}s (End: {end_t:.2f}s)")
        
    print(f"\n🎉 Total Audio Duration: {total_time:.2f} seconds.")
    
    # Concatenate master voice
    concat_txt = PROJECT_DIR / "concat_list.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for r in results:
            clean_p = str(PROJECT_DIR / f"scene_{r['idx']}.wav").replace("\\", "/")
            f.write(f"file '{clean_p}'\n")
            
    master_voice = PROJECT_DIR / "master_voice.wav"
    subprocess.run([
        FFMPEG_PATH, "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        str(master_voice)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"✔ Master Voice exported: {master_voice}")

if __name__ == "__main__":
    asyncio.run(synthesize_all())
