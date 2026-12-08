import json
from pathlib import Path

conv_id = "88f9d386-7692-4a3b-a8d0-bea03512a421"
transcript_path = Path(rf"C:\Users\Younis\.gemini\antigravity\brain\{conv_id}\.system_generated\logs\transcript.jsonl")

lines = transcript_path.read_text(encoding="utf-8").splitlines()
for line in lines[-40:]:
    d = json.loads(line)
    for c in d.get("tool_calls", []):
        cmd = str(c.get("args"))
        if "telegram" in cmd.lower() or "voice" in cmd.lower() or "ogg" in cmd.lower():
            print(c.get("name"), cmd[:120])
