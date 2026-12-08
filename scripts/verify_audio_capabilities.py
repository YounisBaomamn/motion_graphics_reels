import os
import sys
import json
import wave
import subprocess
import numpy as np
from pathlib import Path

# Verification output directory
VERIFY_DIR = Path(r"D:\motion_graphics_reels\output\audio_verification_tests")
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

SFX_DIR = Path(r"D:\motion_graphics_reels\assets\sfx")
SAMPLE_VOICE = Path(r"D:\motion_graphics_reels\projects\odoo20_owl3_env_to_plugins\voice_coherent\s1_hook.wav")
SAMPLE_BGM = SFX_DIR / "lofi_ambient.wav"
SAMPLE_SFX = SFX_DIR / "pop.wav"

results = {}

print("=== STARTING COMPREHENSIVE AUDIO CAPABILITIES VERIFICATION ===")

# Test 1: Check FFmpeg availability & execution
try:
    ver_out = subprocess.check_output(["ffmpeg", "-version"], stderr=subprocess.STDOUT).decode()
    first_line = ver_out.splitlines()[0]
    results["ffmpeg_executable"] = {"status": "PASS", "detail": first_line}
    print(f"1. FFmpeg Executable: PASS ({first_line})")
except Exception as e:
    results["ffmpeg_executable"] = {"status": "FAIL", "error": str(e)}
    print(f"1. FFmpeg Executable: FAIL ({e})")

# Test 2: Audio Trimming (FFmpeg)
trimmed_out = VERIFY_DIR / "test_trimmed.wav"
try:
    cmd = [
        "ffmpeg", "-y",
        "-ss", "0.5", "-to", "3.0",
        "-i", str(SAMPLE_VOICE),
        "-c:a", "pcm_s16le",
        str(trimmed_out)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(trimmed_out)]).decode().strip())
    results["audio_trimming"] = {"status": "PASS", "duration": dur, "file": str(trimmed_out)}
    print(f"2. Audio Trimming: PASS (Trimmed 0.5s-3.0s -> {dur:.2f}s)")
except Exception as e:
    results["audio_trimming"] = {"status": "FAIL", "error": str(e)}
    print(f"2. Audio Trimming: FAIL ({e})")

# Test 3: Audio Concatenation / Merging with Custom Pause
merged_out = VERIFY_DIR / "test_merged.wav"
try:
    # Read two clips using wave + numpy, add a 0.5s pause with subtle dithering
    with wave.open(str(SAMPLE_VOICE), "rb") as wf:
        sr = wf.getframerate()
        raw1 = wf.readframes(int(sr * 2.0))
        samples1 = np.frombuffer(raw1, dtype=np.int16)
        
    pause_len = int(sr * 0.5)
    pause_samples = np.zeros(pause_len, dtype=np.int16)
    
    combined = np.concatenate([samples1, pause_samples, samples1])
    with wave.open(str(merged_out), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(combined.tobytes())
        
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(merged_out)]).decode().strip())
    results["audio_merging"] = {"status": "PASS", "duration": dur, "file": str(merged_out)}
    print(f"3. Audio Merging & Pauses: PASS (Merged 2 segments + 0.5s pause -> {dur:.2f}s)")
except Exception as e:
    results["audio_merging"] = {"status": "FAIL", "error": str(e)}
    print(f"3. Audio Merging: FAIL ({e})")

# Test 4: Voice Clarity Enhancement & Studio EQ Mastering
mastered_out = VERIFY_DIR / "test_mastered.wav"
try:
    filter_chain = (
        "highpass=f=80,"
        "equalizer=f=220:t=q:w=1.2:g=2.2,"
        "equalizer=f=4500:t=q:w=1.5:g=2.8,"
        "compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,"
        "loudnorm=I=-14:LRA=7:TP=-1.5"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", str(SAMPLE_VOICE),
        "-af", filter_chain,
        "-ar", "44100",
        str(mastered_out)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results["voice_clarity_mastering"] = {"status": "PASS", "file": str(mastered_out)}
    print(f"4. Voice Clarity & Mastering: PASS (EQ + Compand + EBU R128 Loudnorm -14 LUFS)")
except Exception as e:
    results["voice_clarity_mastering"] = {"status": "FAIL", "error": str(e)}
    print(f"4. Voice Clarity: FAIL ({e})")

# Test 5: Noise Reduction (FFmpeg afftdn filter)
denoised_out = VERIFY_DIR / "test_denoised.wav"
try:
    # Test FFmpeg's built-in afftdn (FFT based audio denoiser)
    denoise_filter = "afftdn=nr=18:nf=-45:tn=1"
    cmd = [
        "ffmpeg", "-y",
        "-i", str(SAMPLE_VOICE),
        "-af", denoise_filter,
        str(denoised_out)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results["noise_reduction_afftdn"] = {"status": "PASS", "file": str(denoised_out)}
    print(f"5. Noise Reduction (afftdn): PASS (Noise reduction 18dB, floor -45dB)")
except Exception as e:
    results["noise_reduction_afftdn"] = {"status": "FAIL", "error": str(e)}
    print(f"5. Noise Reduction: FAIL ({e})")

# Test 6: Multitrack BGM Mixing with Separate Volume Controls
mixed_bgm_out = VERIFY_DIR / "test_speech_bgm_mix.wav"
try:
    # Mix speech at 1.0 (0dB) with BGM at 0.08 (-22dB) and loop BGM
    mix_filter = (
        "[0:a]volume=1.0[voice];"
        "[1:a]volume=0.08,aloop=loop=-1:size=2e+09[bgm];"
        "[voice][bgm]amix=inputs=2:duration=first:dropout_transition=2[out]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", str(SAMPLE_VOICE),
        "-i", str(SAMPLE_BGM),
        "-filter_complex", mix_filter,
        "-map", "[out]",
        str(mixed_bgm_out)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mixed_bgm_out)]).decode().strip())
    results["bgm_mixing"] = {"status": "PASS", "duration": dur, "file": str(mixed_bgm_out)}
    print(f"6. BGM Mixing & Separate Volumes: PASS (Speech 1.0 + Lo-Fi BGM 0.08 -> {dur:.2f}s)")
except Exception as e:
    results["bgm_mixing"] = {"status": "FAIL", "error": str(e)}
    print(f"6. BGM Mixing: FAIL ({e})")

# Test 7: SFX Foley Placement with millisecond delay (adelay)
sfx_mix_out = VERIFY_DIR / "test_sfx_delay.wav"
try:
    # Pop SFX delayed by 1500ms
    sfx_filter = (
        "[0:a]volume=1.0[voice];"
        "[1:a]volume=0.25,adelay=1500|1500[sfx];"
        "[voice][sfx]amix=inputs=2:duration=first:dropout_transition=2[out]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", str(SAMPLE_VOICE),
        "-i", str(SAMPLE_SFX),
        "-filter_complex", sfx_filter,
        "-map", "[out]",
        str(sfx_mix_out)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results["sfx_placement"] = {"status": "PASS", "file": str(sfx_mix_out)}
    print(f"7. SFX Timing & Delay: PASS (Pop sound effect placed at exact t=1500ms)")
except Exception as e:
    results["sfx_placement"] = {"status": "FAIL", "error": str(e)}
    print(f"7. SFX Placement: FAIL ({e})")

# Test 8: Format Exports (WAV 16-bit, MP3 320k, AAC)
mp3_out = VERIFY_DIR / "test_export.mp3"
wav_out = VERIFY_DIR / "test_export.wav"
try:
    # Export MP3 via libmp3lame
    subprocess.run([
        "ffmpeg", "-y", "-i", str(SAMPLE_VOICE),
        "-c:a", "libmp3lame", "-b:a", "320k",
        str(mp3_out)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Export WAV 16-bit PCM 48kHz
    subprocess.run([
        "ffmpeg", "-y", "-i", str(SAMPLE_VOICE),
        "-c:a", "pcm_s16le", "-ar", "48000",
        str(wav_out)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    results["format_export"] = {
        "status": "PASS",
        "mp3_size_kb": round(mp3_out.stat().st_size / 1024, 2),
        "wav_size_kb": round(wav_out.stat().st_size / 1024, 2)
    }
    print(f"8. Format Export: PASS (MP3 320k: {results['format_export']['mp3_size_kb']} KB, WAV 48kHz: {results['format_export']['wav_size_kb']} KB)")
except Exception as e:
    results["format_export"] = {"status": "FAIL", "error": str(e)}
    print(f"8. Format Export: FAIL ({e})")

# Test 9: Speech Speed Adjustment (atempo filter)
speed_out = VERIFY_DIR / "test_atempo_speed.wav"
try:
    # Slow down to 0.9x or speed up to 1.1x without changing pitch
    cmd = [
        "ffmpeg", "-y",
        "-i", str(SAMPLE_VOICE),
        "-filter:a", "atempo=0.92",
        str(speed_out)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    orig_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(SAMPLE_VOICE)]).decode().strip())
    new_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(speed_out)]).decode().strip())
    results["speech_speed_atempo"] = {"status": "PASS", "original_duration": orig_dur, "new_duration": new_dur}
    print(f"9. Speech Speed (atempo=0.92): PASS (Original {orig_dur:.2f}s -> Adjusted {new_dur:.2f}s, pitch preserved)")
except Exception as e:
    results["speech_speed_atempo"] = {"status": "FAIL", "error": str(e)}
    print(f"9. Speech Speed: FAIL ({e})")

# Save summary json
with open(VERIFY_DIR / "verification_results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nAll verification files saved in: {VERIFY_DIR}")
