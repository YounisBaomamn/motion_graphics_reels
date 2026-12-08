import json
from pathlib import Path

conv_id = "88f9d386-7692-4a3b-a8d0-bea03512a421"
transcript_path = Path(rf"C:\Users\Younis\.gemini\antigravity\brain\{conv_id}\.system_generated\logs\transcript.jsonl")

lines = transcript_path.read_text(encoding="utf-8").splitlines()
responses = []
for line in lines:
    d = json.loads(line)
    if d.get("source") == "MODEL" and d.get("type") == "PLANNER_RESPONSE" and d.get("content"):
        responses.append(d.get("content"))
    elif d.get("source") == "USER_EXPLICIT" and d.get("type") == "USER_INPUT":
        responses.append(f"USER: {d.get('content')}")

for r in responses[-6:]:
    print("---------------------------------")
    print(r)
