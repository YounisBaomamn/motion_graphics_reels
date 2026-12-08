import os, glob
from pathlib import Path

brain_dir = Path(r"C:\Users\Younis\.gemini\antigravity\brain")
for f in brain_dir.glob("*/.system_generated/logs/transcript.jsonl"):
    try:
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if "voice_profiles" in txt or "younis_reference_master" in txt or "younis_voice" in txt:
            print("MATCH in conv:", f.parts[-4])
    except Exception as e:
        pass
