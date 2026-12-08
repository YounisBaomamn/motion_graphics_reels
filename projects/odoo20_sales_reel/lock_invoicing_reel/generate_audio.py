# -*- coding: utf-8 -*-
import os
import sys
import asyncio
import subprocess
from pathlib import Path
import edge_tts

BASE_DIR = Path(r"D:\motion_graphics_reels")
REEL_DIR = BASE_DIR / "projects" / "odoo20_sales_reel" / "lock_invoicing_reel"
REEL_DIR.mkdir(parents=True, exist_ok=True)
FFMPEG_PATH = "ffmpeg"

# Dedicated Script for Lock Invoicing Feature (30-35s)
VOICE_SCENES = [
    {
        "idx": 0,
        "name": "Hook",
        "text": "في أودو، عشان توقّف الفوترة كنت تضطر تقفل أمر البيع بالكامل وتجمّد كل العمليات! لكن في أودو 20؟ المعادلة تغيّرت تماماً."
    },
    {
        "idx": 1,
        "name": "Feature_Solution",
        "text": "ميزة قفل الفوترة الجديدة: مارك آز فولي إنفويست. بضغطة زر تقفل إنشاء الفواتير وتحمي حساباتك من أي تكرار، وبنفس الوقت أمر البيع يظل مرن وشغال لتعديل الكميات والمستودعات."
    },
    {
        "idx": 2,
        "name": "Business_Impact",
        "text": "حوكمة وأمان مالي كامل للحسابات، بدون ما تعطل حركة المبيعات والتسليم. وإذا احتجت تفوتر لاحقاً؟ تعيد فتحها بزر واحد."
    },
    {
        "idx": 3,
        "name": "Outro_CTA",
        "text": "كيف تشوف هالميزة الجديدة في أودو 20؟ شاركنا رأيك بالتعليقات وتواصل معنا لاستشارات الترقية والتطوير!"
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

async def synthesize_lock_invoicing_audio():
    voice = "ar-SA-HamedNeural"
    total_time = 0.0
    results = []
    
    print("🎙️ Synthesizing dedicated Lock Invoicing audio clips with edge-tts...")
    for sc in VOICE_SCENES:
        idx = sc["idx"]
        mp3_file = REEL_DIR / f"scene_{idx}.mp3"
        wav_file = REEL_DIR / f"scene_{idx}.wav"
        
        await save_with_retry(sc["text"], voice, "+14%", mp3_file)
        
        # Convert to 44.1kHz mono WAV
        subprocess.run([
            FFMPEG_PATH, "-y", "-i", str(mp3_file),
            "-ar", "44100", "-ac", "1",
            str(wav_file)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        dur = get_audio_duration(str(wav_file))
        start_t = total_time
        end_t = total_time + dur + 0.25
        total_time = end_t
        results.append({
            "idx": idx,
            "name": sc["name"],
            "dur": dur,
            "start": start_t,
            "end": end_t,
            "wav": wav_file
        })
        print(f"   ✔ Scene {idx} [{sc['name']}]: {dur:.2f}s (End: {end_t:.2f}s)")
        
    print(f"\n🎉 Total Audio Duration: {total_time:.2f} seconds.")
    
    # Concatenate master voice track
    concat_txt = REEL_DIR / "concat_list.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for r in results:
            clean_p = str(r["wav"]).replace("\\", "/")
            f.write(f"file '{clean_p}'\n")
            
    master_voice = REEL_DIR / "master_voice.wav"
    subprocess.run([
        FFMPEG_PATH, "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        str(master_voice)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"✔ Master Voice exported: {master_voice}")
    
    # Save timings metadata JSON
    with open(REEL_DIR / "timings.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    print("✔ Timings JSON saved.")

if __name__ == "__main__":
    asyncio.run(synthesize_lock_invoicing_audio())
