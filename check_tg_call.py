import json
from pathlib import Path

conv_id = "88f9d386-7692-4a3b-a8d0-bea03512a421"
transcript_path = Path(rf"C:\Users\Younis\.gemini\antigravity\brain\{conv_id}\.system_generated\logs\transcript.jsonl")

lines = transcript_path.read_text(encoding="utf-8").splitlines()
for line in lines[-25:]:
    if "send_alert_to_telegram.py" in line:
        d = json.loads(line)
        print(d.get("tool_calls"))
