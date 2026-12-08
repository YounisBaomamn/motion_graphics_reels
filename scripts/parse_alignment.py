import json
from pathlib import Path

alignment_file = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_standard\alignment.json")
with open(alignment_file, "r", encoding="utf-8") as f:
    data = json.load(f)

chars = data["characters"]
starts = data["character_start_times_seconds"]
ends = data["character_end_times_seconds"]

words = []
cur_word = ""
cur_start = None
cur_end = None

for c, s, e in zip(chars, starts, ends):
    if c in [" ", ".", "!", "،", "؟", "…", "—", "-"]:
        if cur_word:
            words.append({"word": cur_word, "start": round(cur_start, 2), "end": round(cur_end, 2)})
            cur_word = ""
            cur_start = None
            cur_end = None
    else:
        if cur_start is None:
            cur_start = s
        cur_end = e
        cur_word += c

if cur_word:
    words.append({"word": cur_word, "start": round(cur_start, 2), "end": round(cur_end, 2)})

print(f"Total words: {len(words)}")
for i, w in enumerate(words):
    print(f"{i:2d}: {w['start']:5.2f}s - {w['end']:5.2f}s | {w['word']}")

out_words_path = alignment_file.parent / "words.json"
with open(out_words_path, "w", encoding="utf-8") as f:
    json.dump(words, f, ensure_ascii=False, indent=2)
print("Saved words to:", out_words_path)
