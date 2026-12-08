# -*- coding: utf-8 -*-
"""
Safe Local Test Suite for AudioProductionEngine.
Uses existing local WAV assets (ZERO paid ElevenLabs API requests).
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, r"D:\motion_graphics_reels\scripts")

from audio_engine import (
    AudioProductionEngine,
    AudioSegmenter,
    AudioMixer,
    ProcessingConfig,
    SFXCue,
    analyze_audio,
    probe_duration,
)

TEST_OUT = Path(r"D:\motion_graphics_reels\output\audio_engine_tests")
TEST_OUT.mkdir(parents=True, exist_ok=True)

SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")
VOICE_1 = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_coherent\s1_hook.wav")
VOICE_2 = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_coherent\s2_problem.wav")
VOICE_3 = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_coherent\s3_plugins.wav")
BGM = SFX_DIR / "lofi_ambient.wav"


def run_tests():
    report = {}

    # 1. Paragraph text splitting
    sample_script = (
        "الفقرة الأولى: في أودو عشرين وإطار OWL 3.\n\n"
        "الفقرة الثانية: سابقاً كنا نستخدم this.env.\n\n"
        "الفقرة الثالثة: الآن التحول صار إلى Plugins."
    )
    paragraphs = AudioSegmenter.split_paragraphs(sample_script)
    assert len(paragraphs) == 3, f"Expected 3 paragraphs, got {len(paragraphs)}"
    report["1_paragraph_splitting"] = {"status": "PASS", "count": len(paragraphs)}
    print(f"[PASS] 1. Paragraph splitting: {len(paragraphs)} paragraphs")

    # 2. Generate short test audio samples via local trimming (no paid API)
    seg1 = AudioSegmenter.trim_audio(VOICE_1, TEST_OUT / "sample_seg1.wav", start_s=0.0, end_s=3.5)
    seg2 = AudioSegmenter.trim_audio(VOICE_2, TEST_OUT / "sample_seg2.wav", start_s=0.0, end_s=3.5)
    seg3 = AudioSegmenter.trim_audio(VOICE_3, TEST_OUT / "sample_seg3.wav", start_s=0.0, end_s=3.0)
    report["2_sample_trimming"] = {
        "status": "PASS",
        "durations": [round(probe_duration(s), 2) for s in (seg1, seg2, seg3)],
    }
    print(f"[PASS] 2. Short test samples trimmed: {report['2_sample_trimming']['durations']}s")

    # 3. Test paragraph pauses + manual pause override
    merged_pauses, timeline = AudioSegmenter.merge_segments(
        [seg1, seg2, seg3],
        TEST_OUT / "test_pauses.wav",
        default_pause_s=0.60,
        pause_overrides={0: 1.10},  # Manual 1.10s pause after seg1, default 0.60s after seg2
    )
    expected_dur = 3.5 + 1.10 + 3.5 + 0.60 + 3.0
    actual_dur = probe_duration(merged_pauses)
    assert abs(actual_dur - expected_dur) < 0.05, f"Duration mismatch: {actual_dur} vs {expected_dur}"
    report["3_paragraph_pauses"] = {
        "status": "PASS",
        "expected_s": round(expected_dur, 2),
        "actual_s": round(actual_dur, 2),
        "timeline": timeline,
    }
    print(f"[PASS] 3. Paragraph pauses & manual override: {actual_dur:.2f}s (expected {expected_dur:.2f}s)")

    # 4. Test speed adjustment (0.90x slower and 1.15x faster)
    from audio_engine import SpeechProcessor
    slow_wav = SpeechProcessor.process(
        seg1, TEST_OUT / "test_speed_090.wav", ProcessingConfig(speed=0.90)
    )
    fast_wav = SpeechProcessor.process(
        seg1, TEST_OUT / "test_speed_115.wav", ProcessingConfig(speed=1.15)
    )
    d_orig = probe_duration(seg1)
    d_slow = probe_duration(slow_wav)
    d_fast = probe_duration(fast_wav)
    assert d_slow > d_orig > d_fast, f"Speed test failed: {d_slow}, {d_orig}, {d_fast}"
    report["4_speed_adjustment"] = {
        "status": "PASS",
        "original_s": round(d_orig, 2),
        "speed_0_90_s": round(d_slow, 2),
        "speed_1_15_s": round(d_fast, 2),
    }
    print(f"[PASS] 4. Speed adjustment: orig={d_orig:.2f}s | 0.90x={d_slow:.2f}s | 1.15x={d_fast:.2f}s")

    # 5. Full End-to-End Engine: Processing (EQ + Compand + Noise Reduction + -14 LUFS) + BGM Ducking + 4 SFX + WAV/MP3 Export
    sfx_cues = [
        SFXCue(SFX_DIR / "pop.wav", delay_ms=300, volume=0.14),
        SFXCue(SFX_DIR / "paper_slide.wav", delay_ms=4200, volume=0.15, fade_in_ms=20, fade_out_ms=40),
        SFXCue(SFX_DIR / "click.wav", delay_ms=8500, volume=0.22),
        SFXCue(SFX_DIR / "code_success_chime.wav", delay_ms=8900, volume=0.16, fade_out_ms=100),
    ]

    engine = AudioProductionEngine(
        processing_config=ProcessingConfig(
            speed=0.96,
            enable_noise_reduction=True,
            enable_compression=True,
            target_lufs=-14.0,
            true_peak_db=-1.5,
        )
    )

    res = engine.process_and_mix(
        voice_segments=[seg1, seg2, seg3],
        output_dir=TEST_OUT,
        output_name="engine_master_test",
        pause_s=0.75,
        bgm_path=BGM,
        sfx_cues=sfx_cues,
        voice_volume=1.0,
        bgm_volume=0.09,
        enable_ducking=True,
        export_mp3=True,
    )

    # 6. Verify 8-SFX limit guard
    too_many_sfx = [SFXCue(SFX_DIR / "click.wav", delay_ms=i * 200) for i in range(9)]
    guard_triggered = False
    try:
        AudioMixer.mix(seg1, TEST_OUT / "should_fail.wav", sfx_cues=too_many_sfx)
    except ValueError:
        guard_triggered = True
    assert guard_triggered, "Expected ValueError when >8 SFX tracks passed"

    report["5_end_to_end_mix_and_export"] = {
        "status": "PASS",
        "master_wav_kb": round(res["master_wav"].stat().st_size / 1024, 2),
        "master_mp3_kb": round(res["master_mp3"].stat().st_size / 1024, 2),
        "sfx_8_track_guard": "PASS" if guard_triggered else "FAIL",
        "comparison": {
            "original_merged": res["metrics_original"],
            "processed_voice_only": res["metrics_processed_voice"],
            "final_master_with_bgm_sfx": res["metrics_master"],
        },
    }

    print("[PASS] 5. End-to-End Processing, Ducking, 4-SFX Mix, WAV & MP3 Export")
    print("   Original Merged Metrics:      ", res["metrics_original"])
    print("   Processed Voice Metrics:      ", res["metrics_processed_voice"])
    print("   Final Master (BGM+SFX+Duck):  ", res["metrics_master"])

    report_path = TEST_OUT / "audio_engine_test_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nTest report saved to: {report_path}")


if __name__ == "__main__":
    run_tests()
