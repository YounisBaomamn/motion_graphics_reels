import json
from pathlib import Path

conv_id = "88f9d386-7692-4a3b-a8d0-bea03512a421"
transcript_path = Path(rf"C:\Users\Younis\.gemini\antigravity\brain\{conv_id}\.system_generated\logs\transcript.jsonl")

lines = transcript_path.read_text(encoding="utf-8").splitlines()
for line in lines[-10:]:
    d = json.loads(line)
    if d.get("source") == "MODEL" and d.get("type") == "PLANNER_RESPONSE":
        print("=== MODEL RESPONSE ===")
        print(d.get("content"))
    elif d.get("source") == "USER_EXPLICIT":
        print("=== USER REQUEST ===")
        print(d.get("content"))
