"""
Sync Arabic voiceover (ElevenLabs / local WAV) to Remotion JSON with FFmpeg mastering
and faster-whisper word-level RTL timestamps.
"""

import argparse
import json
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

REMOTION_PUBLIC_AUDIO = Path(r"D:\motion_graphics_reels\remotion_studio\public\audio")
REMOTION_SRC_DATA = Path(r"D:\motion_graphics_reels\remotion_studio\src\narrationData.json")

FFMPEG_MASTER_CHAIN = (
    "highpass=f=80,"
    "equalizer=f=220:t=q:w=1.2:g=2.2,"
    "equalizer=f=4500:t=q:w=1.5:g=2.8,"
    "compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,"
    "loudnorm=I=-14:LRA=7:TP=-1.5"
)


def master_audio(input_path: Path, output_wav: Path) -> float:
    output_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(input_path),
            "-af",
            FFMPEG_MASTER_CHAIN,
            "-ar",
            "44100",
            "-ac",
            "1",
            str(output_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(output_wav),
        ],
        text=True,
    ).strip()
    return float(probe)


def extract_word_timings(wav_path: Path, model_size: str = "base") -> list[dict]:
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        str(wav_path),
        language="ar",
        word_timestamps=True,
        beam_size=5,
        condition_on_previous_text=False,
    )
    words: list[dict] = []
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            text = w.word.strip()
            if not text:
                continue
            words.append(
                {
                    "text": text,
                    "startMs": int(round(w.start * 1000)),
                    "endMs": int(round(w.end * 1000)),
                }
            )
    return words


def group_rtl_beats(words: list[dict], max_words: int = 4) -> list[dict]:
    beats: list[dict] = []
    for i in range(0, len(words), max_words):
        chunk = words[i : i + max_words]
        beats.append(
            {
                "startMs": chunk[0]["startMs"],
                "endMs": chunk[-1]["endMs"],
                "words": chunk,
            }
        )
    return beats


def main():
    parser = argparse.ArgumentParser(description="Master audio and export word timings to Remotion")
    parser.add_argument("input_audio", type=Path, help="Path to input .wav or .mp3")
    parser.add_argument("--model", default="base", help="faster-whisper model size")
    parser.add_argument("--no-master", action="store_true", help="Skip FFmpeg mastering chain")
    args = parser.parse_args()

    out_wav = REMOTION_PUBLIC_AUDIO / "narration.wav"
    if args.no_master:
        REMOTION_PUBLIC_AUDIO.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(args.input_audio), "-ar", "44100", "-ac", "1", str(out_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        duration = float(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(out_wav)],
                text=True,
            ).strip()
        )
    else:
        duration = master_audio(args.input_audio, out_wav)

    words = extract_word_timings(out_wav, model_size=args.model)
    beats = group_rtl_beats(words, max_words=4)

    payload = {
        "audioFile": "audio/narration.wav",
        "durationSeconds": round(duration, 3),
        "beats": beats,
    }
    REMOTION_SRC_DATA.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Synced {len(words)} words across {len(beats)} RTL beats ({duration:.2f}s) -> {REMOTION_SRC_DATA}")


if __name__ == "__main__":
    main()
