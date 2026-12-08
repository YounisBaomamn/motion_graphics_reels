# -*- coding: utf-8 -*-
"""
Real-World Validation Suite for Audio Production Engine Integration.
- Zero paid ElevenLabs API calls.
- Tests timestamp scaling with atempo, old vs new mixer quality,
  -14 LUFS / -1.5 dBTP compliance, and video+audio rendering compatibility.
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"D:\motion_graphics_reels\scripts")
sys.path.insert(0, r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")

from audio_engine import (
    AudioMixer,
    ProcessingConfig,
    SFXCue,
    SpeechProcessor,
    analyze_audio,
    probe_duration,
    scale_timestamps,
)
import generate_calm_coherent_voice as gccv
import render_definitive_calm_reel as rdcr

VAL_DIR = Path(r"D:\motion_graphics_reels\output\audio_integration_validation")
VAL_DIR.mkdir(parents=True, exist_ok=True)

PROJECT_DIR = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins")
VOICE_DIR = PROJECT_DIR / "voice_coherent"
SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")

VOICE_MASTERED = VOICE_DIR / "younis_coherent_mastered.wav"
OLD_MIXED_AUDIO = PROJECT_DIR / "mixed_definitive_audio.wav"
WORDS_JSON = VOICE_DIR / "words.json"
SECTIONS_JSON = VOICE_DIR / "sections.json"


def main():
    report = {}

    # 1. Verify Voice ID & Settings preservation in generate_calm_coherent_voice.py (no API call)
    assert gccv.VOICE_ID == "o2VTdHgIhw3GJ3Kn3rKY", f"Unexpected VOICE_ID: {gccv.VOICE_ID}"
    report["1_config_preservation"] = {
        "status": "PASS",
        "voice_id": gccv.VOICE_ID,
        "sections_count": len(gccv.SECTIONS),
        "compound_map_keys": len(gccv.COMPOUND_MAP),
    }
    print(f"[PASS] 1. Voice ID & config preserved: {gccv.VOICE_ID}")

    # 2. Timestamp Synchronization Test with atempo (0.90x and 1.15x)
    words = json.loads(WORDS_JSON.read_text(encoding="utf-8"))
    sections = json.loads(SECTIONS_JSON.read_text(encoding="utf-8"))
    orig_dur = probe_duration(VOICE_MASTERED)
    orig_last_word_end = words[-1]["end"]

    slow_wav = SpeechProcessor.process(VOICE_MASTERED, VAL_DIR / "voice_090.wav", ProcessingConfig(speed=0.90))
    fast_wav = SpeechProcessor.process(VOICE_MASTERED, VAL_DIR / "voice_115.wav", ProcessingConfig(speed=1.15))
    slow_dur = probe_duration(slow_wav)
    fast_dur = probe_duration(fast_wav)

    scaled_words_slow = scale_timestamps(words, 0.90)
    scaled_words_fast = scale_timestamps(words, 1.15)
    scaled_sec_slow = scale_timestamps(sections, 0.90)

    slow_drift = abs(slow_dur - scaled_words_slow[-1]["end"])
    fast_drift = abs(fast_dur - scaled_words_fast[-1]["end"])
    assert slow_drift < 0.15, f"Slow timestamp drift too high: {slow_drift}"
    assert fast_drift < 0.15, f"Fast timestamp drift too high: {fast_drift}"

    report["2_timestamp_sync"] = {
        "status": "PASS",
        "original_audio_s": round(orig_dur, 3),
        "original_last_word_end_s": orig_last_word_end,
        "atempo_090_audio_s": round(slow_dur, 3),
        "atempo_090_scaled_word_end_s": scaled_words_slow[-1]["end"],
        "atempo_090_drift_s": round(slow_drift, 3),
        "atempo_115_audio_s": round(fast_dur, 3),
        "atempo_115_scaled_word_end_s": scaled_words_fast[-1]["end"],
        "atempo_115_drift_s": round(fast_drift, 3),
        "scaled_section_1_end_s": scaled_sec_slow[0]["end"],
    }
    print(f"[PASS] 2. Timestamp Sync: 0.90x drift={slow_drift:.3f}s | 1.15x drift={fast_drift:.3f}s")

    # 3. Before / After Audio Mixing Quality Comparison
    old_metrics = analyze_audio(OLD_MIXED_AUDIO)

    new_mixed_wav = VAL_DIR / "new_mixed_definitive_audio.wav"
    sfx_cues = [
        SFXCue(SFX_DIR / "pop.wav", delay_ms=350, volume=0.12),
        SFXCue(SFX_DIR / "reject_cancel.wav", delay_ms=9800, volume=0.16),
        SFXCue(SFX_DIR / "paper_slide.wav", delay_ms=11800, volume=0.12),
        SFXCue(SFX_DIR / "tech_hud_ping.wav", delay_ms=23800, volume=0.14),
        SFXCue(SFX_DIR / "click.wav", delay_ms=33500, volume=0.20),
        SFXCue(SFX_DIR / "code_success_chime.wav", delay_ms=34000, volume=0.16),
    ]
    AudioMixer.mix(
        voice_path=VOICE_MASTERED,
        output_path=new_mixed_wav,
        bgm_path=SFX_DIR / "lofi_ambient.wav",
        sfx_cues=sfx_cues,
        voice_volume=1.0,
        bgm_volume=0.063,
        enable_ducking=True,
        master_fade_in_s=0.0,
        master_fade_out_s=0.35,
        normalize_final=True,
        target_lufs=-14.0,
        true_peak_db=-1.5,
    )
    new_metrics = analyze_audio(new_mixed_wav)

    assert new_metrics["true_peak_dbfs"] <= -1.4, f"True peak exceeded ceiling: {new_metrics['true_peak_dbfs']}"
    assert -15.0 <= new_metrics["integrated_lufs"] <= -13.0, f"LUFS out of target: {new_metrics['integrated_lufs']}"

    report["3_before_after_mix_comparison"] = {
        "status": "PASS",
        "old_inline_ffmpeg": old_metrics,
        "new_audio_mixer_with_ducking": new_metrics,
    }
    print("[PASS] 3. Before/After Audio Comparison:")
    print("   OLD inline mix:", old_metrics)
    print("   NEW AudioMixer:", new_metrics)

    # 4. Real-World Video Renderer Validation (short 4-second sample using render_definitive_calm_reel)
    sample_mp4 = VAL_DIR / "sample_integrated_reel_4s.mp4"
    sample_frames = 120  # 4.0 seconds @ 30 FPS
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{rdcr.WIDTH}x{rdcr.HEIGHT}",
        "-pix_fmt", "rgba",
        "-r", str(rdcr.FPS),
        "-i", "-",
        "-i", str(new_mixed_wav),
        "-t", "4.0",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "veryfast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "256k",
        str(sample_mp4),
    ]
    pipe = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for f_idx in range(sample_frames):
        frame_img = rdcr.render_frame_by_time(f_idx / rdcr.FPS)
        pipe.stdin.write(frame_img.tobytes())
    pipe.stdin.close()
    ret = pipe.wait()
    assert ret == 0 and sample_mp4.exists(), "Sample MP4 render failed"
    mp4_dur = probe_duration(sample_mp4)

    report["4_video_renderer_compatibility"] = {
        "status": "PASS",
        "sample_mp4": str(sample_mp4),
        "sample_duration_s": round(mp4_dur, 3),
        "sample_size_kb": round(sample_mp4.stat().st_size / 1024, 2),
    }
    print(f"[PASS] 4. Video Renderer Compatibility: {sample_mp4.name} ({mp4_dur:.2f}s, {report['4_video_renderer_compatibility']['sample_size_kb']} KB)")

    out_json = VAL_DIR / "validation_results.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nValidation results saved to: {out_json}")


if __name__ == "__main__":
    main()
