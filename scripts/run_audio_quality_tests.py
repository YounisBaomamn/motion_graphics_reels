# -*- coding: utf-8 -*-
"""
Final Listening-Quality Validation Script.
Creates 3 variations (A: Natural Voice, B: Professional Presentation, C: Clean Voice)
in D:\motion_graphics_reels\audio_quality_tests\ using existing local assets.
Zero paid ElevenLabs API requests. Does not modify production scripts.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, r"D:\motion_graphics_reels\scripts")

from audio_engine import (
    AudioMixer,
    AudioSegmenter,
    ProcessingConfig,
    SFXCue,
    SpeechProcessor,
    analyze_audio,
    probe_duration,
)

OUT_DIR = Path(r"D:\motion_graphics_reels\audio_quality_tests")
OUT_DIR.mkdir(parents=True, exist_ok=True)

VOICE_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_coherent")
SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")

SEGMENTS = [
    VOICE_DIR / "s1_hook.wav",
    VOICE_DIR / "s2_problem.wav",
    VOICE_DIR / "s3_plugins.wav",
    VOICE_DIR / "s4_action.wav",
]
BGM_PATH = SFX_DIR / "lofi_ambient.wav"
WORDS_JSON = VOICE_DIR / "words.json"


def main():
    # Check noise floor of a single raw ElevenLabs segment to decide if noise reduction is necessary
    s1_metrics = analyze_audio(SEGMENTS[0])

    # A. Natural Voice: Speed 0.92, Stability 0.70 (from existing local clips), 0.75s pauses, no BGM/SFX, no EQ/comp
    a_path = OUT_DIR / "A_natural_voice.wav"
    _, timeline = AudioSegmenter.merge_segments(
        SEGMENTS,
        a_path,
        default_pause_s=0.75,
        fade_in_ms=25,
        fade_out_ms=60,
    )
    a_metrics = analyze_audio(a_path)

    # C. Clean Voice: Same original voice + EQ + compression + -14 LUFS (noise reduction omitted as ElevenLabs synthesis has clean digital floor)
    c_path = OUT_DIR / "C_clean_voice.wav"
    clean_cfg = ProcessingConfig(
        speed=1.0,
        highpass_hz=80,
        warmth_freq_hz=220,
        warmth_gain_db=2.2,
        clarity_freq_hz=4500,
        clarity_gain_db=2.8,
        enable_compression=True,
        enable_noise_reduction=False,
        target_lufs=-14.0,
        true_peak_db=-1.5,
    )
    SpeechProcessor.process(a_path, c_path, clean_cfg)
    c_metrics = analyze_audio(c_path)

    # B. Professional Presentation: Clean voice + soft BGM + automatic ducking + subtle SFX
    b_path = OUT_DIR / "B_professional_presentation.wav"
    sfx_cues = [
        SFXCue(SFX_DIR / "pop.wav", delay_ms=350, volume=0.12),
        SFXCue(SFX_DIR / "reject_cancel.wav", delay_ms=9800, volume=0.16),
        SFXCue(SFX_DIR / "paper_slide.wav", delay_ms=11800, volume=0.12),
        SFXCue(SFX_DIR / "tech_hud_ping.wav", delay_ms=23800, volume=0.14),
        SFXCue(SFX_DIR / "click.wav", delay_ms=33500, volume=0.20),
        SFXCue(SFX_DIR / "code_success_chime.wav", delay_ms=34000, volume=0.16),
    ]
    AudioMixer.mix(
        voice_path=c_path,
        output_path=b_path,
        bgm_path=BGM_PATH,
        sfx_cues=sfx_cues,
        voice_volume=1.0,
        bgm_volume=0.063,
        enable_ducking=True,
        ducking_threshold=0.02,
        ducking_ratio=6.0,
        master_fade_in_s=0.0,
        master_fade_out_s=0.35,
        normalize_final=True,
        target_lufs=-14.0,
        true_peak_db=-1.5,
    )
    b_metrics = analyze_audio(b_path)

    # Subtitle synchronization check for the 4-section demonstration
    all_words = json.loads(WORDS_JSON.read_text(encoding="utf-8"))
    demo_words = [w for w in all_words if w["section"] in {"s1_hook", "s2_problem", "s3_plugins", "s4_action"}]
    last_word_end = demo_words[-1]["end"]
    dur_a = probe_duration(a_path)
    sync_drift = abs(dur_a - last_word_end)

    # Compute actual pause gaps from timeline
    pauses = [
        round(timeline[i + 1]["start_s"] - timeline[i]["end_s"], 3)
        for i in range(len(timeline) - 1)
    ]

    results = {
        "raw_segment_1_metrics": s1_metrics,
        "timeline": timeline,
        "measured_pauses_s": pauses,
        "subtitle_sync": {
            "demo_word_count": len(demo_words),
            "last_word": demo_words[-1]["word"],
            "last_word_end_s": last_word_end,
            "audio_duration_s": round(dur_a, 3),
            "sync_drift_s": round(sync_drift, 3),
        },
        "variations": {
            "A_natural_voice": {"file": str(a_path), "size_kb": round(a_path.stat().st_size / 1024, 2), **a_metrics},
            "B_professional_presentation": {"file": str(b_path), "size_kb": round(b_path.stat().st_size / 1024, 2), **b_metrics},
            "C_clean_voice": {"file": str(c_path), "size_kb": round(c_path.stat().st_size / 1024, 2), **c_metrics},
        },
    }

    (OUT_DIR / "quality_metrics.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("A (Natural Voice):            ", a_metrics)
    print("B (Professional Presentation):", b_metrics)
    print("C (Clean Voice):              ", c_metrics)
    print("Pauses (s):                   ", pauses)
    print(f"Subtitle Sync Drift:           {sync_drift:.3f}s (audio={dur_a:.3f}s, last_word_end={last_word_end}s)")


if __name__ == "__main__":
    main()
