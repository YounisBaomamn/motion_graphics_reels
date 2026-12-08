import json
from pathlib import Path

conv_id = "88f9d386-7692-4a3b-a8d0-bea03512a421"
transcript_path = Path(rf"C:\Users\Younis\.gemini\antigravity\brain\{conv_id}\.system_generated\logs\transcript.jsonl")

with open(transcript_path, "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        content = data.get("content", "")
        if "younis" in content.lower() or "voice" in content.lower() or "نبرة" in content or "صوت" in content:
            src = data.get("source", "")
            tp = data.get("type", "")
            print(f"[{src} - {tp}]: {content[:200]}...\n")
