import json
from pathlib import Path

conv_id = "88f9d386-7692-4a3b-a8d0-bea03512a421"
transcript_path = Path(rf"C:\Users\Younis\.gemini\antigravity\brain\{conv_id}\.system_generated\logs\transcript.jsonl")

lines = transcript_path.read_text(encoding="utf-8").splitlines()
for line in lines:
    d = json.loads(line)
    calls = d.get("tool_calls", [])
    for c in calls:
        name = c.get("name") or c.get("function", {}).get("name")
        args = c.get("args") or c.get("function", {}).get("arguments")
        if name in ["run_command", "write_file", "edit_file"]:
            cmd = ""
            if isinstance(args, dict):
                cmd = args.get("CommandLine") or args.get("Path") or ""
            elif isinstance(args, str):
                cmd = args[:100]
            if "voice" in str(cmd).lower() or "3900" in str(cmd):
                print(f"{name}: {str(cmd)[:150]}")
