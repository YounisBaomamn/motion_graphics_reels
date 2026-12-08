import asyncio
import edge_tts
import subprocess
from pathlib import Path

OUT_DIR = Path(r"D:\motion_graphics_reels\assets\audio\opencut_reel")
OUT_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "ar-SA-HamedNeural"

SCENES = [
    {
        "id": "scene0",
        "text": "وداعاً لاشتراكات كاب كت المدفوعة! محرر فيديو جديد مفتوح المصدر بالكامل يغير قواعد المونتاج اليوم."
    },
    {
        "id": "scene1",
        "text": "اسمه أوبن كَت! يشتغل مباشرة من المتصفح، بنواة سريعة من لغة رَست، وبدون ما ترفع فيديوهاتك لأي سيرفر سحابي."
    },
    {
        "id": "scene2",
        "text": "والميزة الصادمة هي دعم بروتوكول إم سي بي! يعني وكيل الذكاء الاصطناعي يقدر يتحكم بالتايم لاين، ويقص الفيديوهات ويضيف النصوص بضغطة زر واحدة."
    },
    {
        "id": "scene3",
        "text": "مجاني، محلي بالكامل، وتقدر تجربه وتثبته على جهازك الآن بدون أي تكاليف!"
    }
]

async def generate():
    for sc in SCENES:
        out_mp3 = OUT_DIR / f"{sc['id']}.mp3"
        out_wav = OUT_DIR / f"{sc['id']}.wav"
        comm = edge_tts.Communicate(sc["text"], VOICE, rate="+8%")
        await comm.save(str(out_mp3))
        # convert to 44100 wav
        subprocess.run(["ffmpeg", "-y", "-i", str(out_mp3), "-ar", "44100", "-ac", "1", str(out_wav)], check=True, capture_output=True)
        # get dur
        res = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(out_wav)]).decode().strip()
        print(f"Generated {sc['id']}: {res}s -> {sc['text'][:40]}...")

if __name__ == "__main__":
    asyncio.run(generate())
