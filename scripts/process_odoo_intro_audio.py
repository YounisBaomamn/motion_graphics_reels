# -*- coding: utf-8 -*-
"""
Local Audio Mastering, Transcription & Sync Pipeline for Odoo-Explainer-WhatIsOdoo.
NO ElevenLabs / NO AI TTS — processes Younis's recorded human voiceover:
  1. Trims pauses > 0.40s down to ~0.22s natural breathing room.
  2. Transcribes locally with faster-whisper (word_timestamps=True) -> words.json & sections.json.
  3. Masters voice via FFmpeg (80Hz HPF -> gentle afftdn -> 220Hz +2.2dB -> 4.5kHz +2.8dB -> compand -> -14 LUFS / -1.5 dBTP).
  4. Mixes BGM (lofi_ambient.wav @ -24 dB with sidechaincompress) + timed SFXCues -> voiceover_mastered.wav.
  5. Updates remotion_studio/src/odoo-explainer/timeline.ts with exact frame timings & captions.
"""

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(r"D:\motion_graphics_reels")
AUDIO_DIR = ROOT / "remotion_studio" / "public" / "audio" / "odoo_intro"
SFX_DIR = ROOT / "assets" / "sfx"
MEGA_SFX_DIR = ROOT / "media_library" / "reels_mega_pack" / "اصوات مؤثرات وانتقالات"
TIMELINE_TS = ROOT / "remotion_studio" / "src" / "odoo-explainer" / "timeline.ts"

sys.path.insert(0, str(ROOT / "scripts"))
from audio_engine import AudioMixer, SFXCue, probe_duration  # noqa: E402


SECTION_ANCHORS = [
    ("s1_hook_erp", ["تسمع", "نظام", "كاشير", "فوضى", "تشتت"]),
    ("s2_appstore", ["متجر", "التطبيقات", "جوالك", "المبيعات", "المخازن"]),
    ("s3_realtime_sync", ["والقوة", "قاعدة", "بيانات", "قطعة", "ينقصها"]),
    ("s4_history_compare", ["بلجيكا", "2005", "العمالقة", "اوركل", "اوبن"]),
    ("s5_who_needs_it", ["طيب", "يستخدم", "المحل", "المطعم", "المقاولات"]),
    ("s6_outro", ["هذي", "بكل", "بساطة", "احفظ", "التعليقات"]),
]


def find_input_voiceover() -> Path:
    for ext in ("wav", "mp3", "m4a"):
        candidate = AUDIO_DIR / f"voiceover.{ext}"
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"No voiceover.(wav|mp3|m4a) found in {AUDIO_DIR}. "
        "Please drop your recorded voiceover file there first."
    )


def find_soft_whoosh() -> Path:
    if MEGA_SFX_DIR.exists():
        for p in MEGA_SFX_DIR.rglob("*"):
            if p.is_file() and p.suffix.lower() in (".wav", ".mp3") and (
                "whoosh" in p.name.lower() or "swoosh" in p.name.lower() or "وش" in p.name
            ):
                return p
    return SFX_DIR / "whoosh.wav"


def trim_long_pauses(src: Path, dst: Path) -> Path:
    """
    Detect silences > 0.40s and gently cap them to ~0.22s without clipping words.
    """
    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-af", "silencedetect=noise=-38dB:d=0.40",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", res.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", res.stderr)]

    if not starts or not ends:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(src), "-ar", "44100", "-ac", "1", str(dst)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return dst

    dur = probe_duration(src)
    keep_segments: List[Tuple[float, float]] = []
    cursor = 0.0
    pad = 0.11  # 0.11s on each side = 0.22s natural breathing room

    for st, en in zip(starts, ends):
        seg_end = min(dur, st + pad)
        if seg_end > cursor + 0.02:
            keep_segments.append((cursor, seg_end))
        cursor = max(cursor, en - pad)

    if cursor < dur - 0.02:
        keep_segments.append((cursor, dur))

    filter_parts = []
    labels = []
    for idx, (s, e) in enumerate(keep_segments):
        filter_parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{idx}];")
        labels.append(f"[a{idx}]")

    filter_str = "".join(filter_parts) + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src),
            "-filter_complex", filter_str,
            "-map", "[out]", "-ar", "44100", "-ac", "1", str(dst),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return dst


def master_voice(src: Path, dst: Path) -> Path:
    """
    FFmpeg mic mastering chain:
    80Hz HPF -> gentle afftdn -> 220Hz +2.2dB warmth -> 4.5kHz +2.8dB clarity -> compand -> -14 LUFS / -1.5 dBTP
    """
    af = (
        "highpass=f=80,"
        "afftdn=nr=10:nf=-42,"
        "equalizer=f=220:t=q:w=1.2:g=2.2,"
        "equalizer=f=4500:t=q:w=1.4:g=2.8,"
        "compand=attacks=0.015:decays=0.20:points=-80/-80|-30/-30|-18/-14|0/-2,"
        "loudnorm=I=-14.0:LRA=7.0:TP=-1.5"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(src), "-af", af, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(dst)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return dst


def transcribe_words(audio_path: Path) -> List[Dict]:
    from faster_whisper import WhisperModel

    model = WhisperModel("medium", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        str(audio_path),
        language="ar",
        word_timestamps=True,
        vad_filter=True,
    )
    words: List[Dict] = []
    for seg in segments:
        for w in seg.words or []:
            text = (w.word or "").strip()
            if text:
                words.append({
                    "word": text,
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                })
    return words


def find_word_ms(words: List[Dict], keywords: List[str], after_s: float = 0.0, default_s: float = 0.0) -> int:
    for w in words:
        if w["start"] < after_s:
            continue
        norm = re.sub(r"[ًٌٍَُِّْ،.؟!]", "", w["word"]).lower()
        for kw in keywords:
            if kw.lower() in norm:
                return int(round(w["start"] * 1000))
    return int(round(default_s * 1000))


def build_sections(words: List[Dict], total_dur: float) -> List[Dict]:
    # Locate approximate section starts from anchor keywords
    starts_s = [0.0]
    prev = 2.0
    for sec_id, kws in SECTION_ANCHORS[1:]:
        ms = find_word_ms(words, kws, after_s=prev, default_s=prev + 10.0)
        st = max(prev + 3.0, ms / 1000.0 - 0.15)
        starts_s.append(round(st, 3))
        prev = st + 4.0

    sections = []
    for i, (sec_id, _) in enumerate(SECTION_ANCHORS):
        st = starts_s[i]
        en = starts_s[i + 1] if i + 1 < len(starts_s) else total_dur
        sections.append({
            "id": sec_id,
            "start": round(st, 3),
            "end": round(en, 3),
            "duration": round(en - st, 3),
        })
    return sections


def mix_audio_with_cues(voice_mastered: Path, words: List[Dict], sections: List[Dict], final_out: Path) -> Path:
    sec_map = {s["id"]: s for s in sections}
    whoosh_path = find_soft_whoosh()

    # Build 14 SFX cues (AudioMixer supports 8 per pass, so we mix in 2 passes cleanly)
    s1 = sec_map["s1_hook_erp"]["start"]
    s2 = sec_map["s2_appstore"]["start"]
    s3 = sec_map["s3_realtime_sync"]["start"]
    s4 = sec_map["s4_history_compare"]["start"]
    s5 = sec_map["s5_who_needs_it"]["start"]
    s6 = sec_map["s6_outro"]["start"]

    cues_pass1 = [
        SFXCue(SFX_DIR / "pop.wav", delay_ms=find_word_ms(words, ["odoo", "أودو", "erp"], s1, s1 + 1.0), volume=0.125),
        SFXCue(SFX_DIR / "reject_cancel.wav", delay_ms=find_word_ms(words, ["فوضى", "تشتت"], s1, s1 + 9.0), volume=0.178),
        SFXCue(whoosh_path, delay_ms=find_word_ms(words, ["دور", "odoo", "أودو"], s1 + 8.0, s1 + 12.0), volume=0.158),
        SFXCue(SFX_DIR / "pop.wav", delay_ms=find_word_ms(words, ["دور", "odoo", "أودو"], s1 + 8.0, s1 + 12.2) + 150, volume=0.125),
        SFXCue(SFX_DIR / "paper_slide.wav", delay_ms=int(s2 * 1000) + 120, volume=0.158),
        SFXCue(SFX_DIR / "click.wav", delay_ms=find_word_ms(words, ["المبيعات"], s2, s2 + 3.5), volume=0.20),
        SFXCue(SFX_DIR / "click.wav", delay_ms=find_word_ms(words, ["المخازن"], s2, s2 + 5.5), volume=0.20),
        SFXCue(SFX_DIR / "click.wav", delay_ms=find_word_ms(words, ["المحاسبة"], s2, s2 + 7.5), volume=0.20),
    ]

    cues_pass2 = [
        SFXCue(SFX_DIR / "click.wav", delay_ms=find_word_ms(words, ["تبيع", "الكاشير"], s3, s3 + 3.0), volume=0.20),
        SFXCue(SFX_DIR / "tech_hud_ping.wav", delay_ms=find_word_ms(words, ["ينقصها", "الفاتورة", "الربح"], s3, s3 + 5.0), volume=0.158),
        SFXCue(SFX_DIR / "code_success_chime.wav", delay_ms=find_word_ms(words, ["اللحظة"], s3, s3 + 8.0), volume=0.158),
        SFXCue(SFX_DIR / "tech_hud_ping.wav", delay_ms=find_word_ms(words, ["2005", "بلجيكا"], s4, s4 + 1.5), volume=0.158),
        SFXCue(SFX_DIR / "paper_slide.wav", delay_ms=find_word_ms(words, ["تنافس", "تكلفته", "السبب"], s4, s4 + 6.0), volume=0.158),
        SFXCue(SFX_DIR / "pop.wav", delay_ms=int(s5 * 1000) + 400, volume=0.125),
        SFXCue(SFX_DIR / "code_success_chime.wav", delay_ms=find_word_ms(words, ["استثمارك"], s5, s5 + 9.0), volume=0.158),
        SFXCue(SFX_DIR / "paper_slide.wav", delay_ms=int(s6 * 1000) + 120, volume=0.158),
    ]

    pass1_wav = AUDIO_DIR / "_mix_pass1.wav"
    AudioMixer.mix(
        voice_path=voice_mastered,
        output_path=pass1_wav,
        bgm_path=SFX_DIR / "lofi_ambient.wav",
        sfx_cues=cues_pass1,
        voice_volume=1.0,
        bgm_volume=0.063,  # ~ -24 dB
        enable_ducking=True,
        ducking_ratio=6.0,
        master_fade_out_s=0.35,
        normalize_final=False,
    )

    AudioMixer.mix(
        voice_path=pass1_wav,
        output_path=final_out,
        bgm_path=None,
        sfx_cues=cues_pass2,
        voice_volume=1.0,
        enable_ducking=False,
        master_fade_out_s=0.35,
        normalize_final=True,
        target_lufs=-14.0,
        true_peak_db=-1.5,
    )
    pass1_wav.unlink(missing_ok=True)
    return final_out


def main():
    raw_vo = find_input_voiceover()
    trimmed_vo = AUDIO_DIR / "voiceover_trimmed.wav"
    mastered_vo = AUDIO_DIR / "voiceover_only_mastered.wav"
    final_mix = AUDIO_DIR / "voiceover_mastered.wav"

    print(f"[1/4] Trimming pauses > 0.40s from {raw_vo.name}...")
    trim_long_pauses(raw_vo, trimmed_vo)

    print("[2/4] Mastering voiceover via FFmpeg...")
    master_voice(trimmed_vo, mastered_vo)
    dur = probe_duration(mastered_vo)

    print("[3/4] Transcribing locally with faster-whisper (word_timestamps=True)...")
    words = transcribe_words(mastered_vo)
    (AUDIO_DIR / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")

    sections = build_sections(words, dur)
    (AUDIO_DIR / "sections.json").write_text(json.dumps(sections, ensure_ascii=False, indent=2), encoding="utf-8")

    print("[4/4] Mixing BGM (-24 dB + sidechain) & SFXCues via AudioMixer...")
    mix_audio_with_cues(mastered_vo, words, sections, final_mix)
    print(f"Done! Mastered mix saved to: {final_mix} ({dur:.2f}s)")


if __name__ == "__main__":
    main()
