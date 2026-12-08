# 🎬 Odoo & AI Motion Graphics Production Standard (REEL_PRODUCTION_STANDARD.md)
> **Permanent Architecture & Production Specification** for automated Instagram Reels, TikTok, and YouTube Shorts.  
> Adopts the high-retention, modern tech creator aesthetic (benchmarked against `@mohbuild` & `@mshaerx`).

---

## 1. Cloned Voice & TTS Architecture (ElevenLabs)
Automated voice narration is powered by Eng. Younis's fine-tuned clone on ElevenLabs.

- **ElevenLabs API Key:** `sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc`
- **Voice ID:** `S3DBztgoWZe9kEGifsgg` (Backup legacy: `o2VTdHgIhw3GJ3Kn3rKY`)
- **Voice Name:** `younis_studio_v2`
- **Target Dialect & Tone:**
  - **White Saudi / Gulf Tech Dialect (اللهجة البيضاء السعودية/التقنية المتزنة):** Calm, authoritative, relaxed presentation tone matching startup founders and tech consultants in Riyadh and the GCC.
  - **Strict Pacing Standard:** Never rush speech delivery. Enforce deliberate sentence-by-sentence synthesis with **0.7s to 0.9s breathing pauses** between statements.
  - **Technical Terms Handling:** Write technical keywords directly in English (`this.env`, `usePlugin`, `Plugins`, `Type-Safe`, `State`). ElevenLabs natively pronounces them with crisp English clarity without robotic transliteration artifacts.
  - **Negative Constraints:** NEVER use Egyptian phrasing/colloquials. Never use numeric digits for numbers (`18`, `20`); write them phonetically in Arabic words (e.g., `أودو عشرين`).
- **Engine Parameters:**
  ```json
  {
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
      "stability": 0.62,
      "similarity_boost": 0.88,
      "style": 0.0,
      "use_speaker_boost": true
    }
  }
  ```

---

## 2. Studio Vocal Mastering Pipeline (FFmpeg Chain)
Every synthesized narration track must pass through this automated studio mastering chain before mixing:

```bash
highpass=f=80,equalizer=f=220:t=q:w=1.2:g=2.2,equalizer=f=4500:t=q:w=1.5:g=2.8,compand=attacks=0.03:decays=0.3:points=-80/-80|-40/-32|-20/-16|-10/-9|0/-6:gain=2,loudnorm=I=-14:LRA=7:TP=-1.5
```

### Acoustic Processing Stages:
1. **High-Pass Filter (`80Hz`):** Eliminates AC hum, desk thuds, and sub-bass room rumble.
2. **Warmth & Body EQ (`220Hz, +2.2dB`):** Restores chest resonance and broadcast authority.
3. **Clarity & Articulation EQ (`4.5kHz, +2.8dB`):** Enhances crisp vocal intelligibility and presence.
4. **Broadcast Compressor (`compand`):** Smooths volume dynamics for punchy, consistent narration.
5. **Loudness Normalization (`loudnorm`):** Locks volume to industry social media standard (**-14 LUFS**, True Peak **-1.5dB**).

---

## 3. Visual Art Direction & Strict RTL Grammar

### 🚫 Anti-Patterns (Strict Prohibitions)
1. **NO LEFT-TO-RIGHT (LTR) ARABIC WORD FLOW:**
   - Arabic text must NEVER be laid out left-to-right.
   - Subtitle words MUST be laid out **Right-to-Left (RTL)**: Word 0 on the far right, progressing leftward.
2. **NO TOP BADGE / CAPSULE (Zero Pill Headers):**
   - The top 300px must remain open negative space allowing the Hook Headline to breathe.
3. **NO CARD STACKING:**
   - Single focal hero element per scene (macOS window).
4. **NO EMOJI CHARACTERS IN STANDARD FONTS:**
   - Never embed emojis (like `⛔` or `⚠️`) in text strings where fonts produce missing glyph boxes `[]`. Always draw clean PIL vector shapes or use PNG icons.

### ✅ Mandatory Visual Grammar
1. **Warm Minimalist Editorial Canvas:**
   - Background Color: Premium warm cream/off-white (`#F7F4EE`).
   - Grid Pattern: Subtle architectural dot-grid drifting smoothly horizontally (`#DCD6CC`).
2. **Hook Headline (Strict RTL Alignment):**
   - Placement: Upper third (`y: 260` - `370`).
   - Font: `IBMPlexSansArabic-Bold` (Size: 68-74px).
   - Hierarchy: Primary text in deep slate (`#1E232A`), keyword accent in terracotta/brick red (`#C84B31`).
3. **Hero Central Interactive Window:**
   - Dimensions: Centered floating macOS app window (`940px × 720px`, `radius: 28px`, fill: `#FFFFFF`, border: `2px #E4DED6`).
   - Elevation: Soft natural Gaussian blur drop shadow (`offset_y: 20px`, `blur: 28px`, alpha: 38).
   - Window Bar: 3 macOS window controls + centered active file tab.
4. **Interactive Cursor & Physics:**
   - Sleek vector macOS arrow cursor gliding on a smooth cubic bezier trajectory (`ease_in_out_cubic`).
   - Depresses on click (`scale: 0.94`) with expanding concentric click ripples.
   - Spring physics feedback (`ease_out_back`) for cards and badges.
5. **Micro-Foley Sound Design:**
   - Tactile mouse click: `click.wav` (-14dB)
   - Soft window entrance pop: `pop.wav` (-18dB)
   - Clean success chime: `code_success_chime.wav` (-16dB)
   - Background Lo-Fi music bed: `lofi_ambient.wav` looped softly at **-24dB**.
6. **Kinetic Lower-Third Subtitles (STRICT RTL ORDER):**
   - Exactly 1 single line in the lower third (`y: 1630`), 3-4 words per beat.
   - Word 0 positioned at the **rightmost boundary**, subsequent words placed **leftward**.
   - Active colored highlight bar (mint `#BBF7D8`) highlighting from right to left in sync with speech.

---

## 4. Execution Workflow for New Reels
1. **Scripting:** White Saudi Tech Arabic with English technical terms (`this.env`, `Plugins`).
2. **TTS Synthesis:** Sentence-by-sentence synthesis with 0.85s pauses using ElevenLabs `Voice ID: o2VTdHgIhw3GJ3Kn3rKY`.
3. **Mastering:** FFmpeg studio filter chain to -14 LUFS.
4. **Motion Generation:** Single-hero mockup, animated cursor, strict RTL word layout for subtitles.
5. **Delivery:** Export MP4, register CapCut desktop draft, and send immediate Telegram notification.

---

## 5. Five-Element Prompt Anatomy & Copy-Paste Templates

Every video generation prompt should specify these 5 elements to avoid rework:
1. **Technical Specs:** Aspect ratio (`9:16 vertical` or `16:9 horizontal`), resolution (`1080p` / `4K`), and frame rate (`30fps` / `60fps`).
2. **Visual Aesthetic:** Style, background, typography contrast, color palette, and zero visual clutter.
3. **Scene-by-Scene Breakdown:** Explicit time ranges (e.g., `[00:00 - 00:08]`) and what appears on screen in each segment.
4. **Motion Direction:** Requested transitions and camera/element moves (`smooth slide-in`, `subtle push-in`, `split-screen comparison`).
5. **Audio & SFX Sync:** Lock scene timing to the voiceover file, specify subtle SFX (whooshes, UI ticks, soft bass), and keep narration dominant.

### Template 1: Setup & Skill Initialization (Once per Project)
```text
Initialize a clean video production workspace in this folder. Install and configure the required video rendering dependencies and copy the video/canvas motion graphics skill into my Antigravity skills folder so you can render MP4 videos locally. Confirm once the environment and FFmpeg/renderer tools are ready.
```

### Template 2: Vertical Motion Graphics Explainer (9:16)
```text
Create a high-craft 2D/3D motion graphics explainer video (9:16 vertical, 1080x1920, 60fps) synchronized precisely to the audio file "voiceover.mp3" in this folder. Use a clean, modern, minimalist studio aesthetic with high-contrast typography, sharp vector iconography, smooth easing curves, and zero visual clutter.

Break the video into clear scenes matching the spoken phrases and pauses in "voiceover.mp3":
- Scene 1 (Hook): Bold kinetic headline and visual problem comparison.
- Scene 2 (Core Concept): Clean animated diagram explaining the mechanism step by step.
- Scene 3 (Before vs. After): Split vertical comparison showing the practical difference.
- Scene 4 (Takeaway): Minimalist summary card with key points.

Add subtle, well-balanced sound effects (soft whooshes, UI ticks, subtle bass swell) mixed low beneath the voiceover so narration stays crystal clear. Render the final video as "final_video.mp4".
```

### Template 3: Talking-Head Cleanup & Captions
```text
Edit the raw camera recording "raw_video.mp4" in this folder. Automatically detect and cut out false starts, repeated takes, filler words, and silent pauses longer than 0.4 seconds while keeping natural breathing room between sentences. Add clean, high-contrast word-level animated captions positioned safely in the center-lower third, apply subtle zoom punch-ins on key emphasis points, and export an editable timeline plus a preview MP4.
```

### Template 4: Iterative Refinement (Post-Preview)
```text
Update Scene 2 between 00:12 and 00:22: increase the font size of the main label by 20% for better mobile readability, slow down the transition easing so it feels smoother, and lower the background SFX volume by 4dB. Keep all other scenes unchanged and re-render the updated preview.
```

---

## 6. Pre-Publish Final QA Checklist
Before publishing any exported MP4, verify:
- **Word-Boundary Cuts:** No clipped word starts or ends during fast editorial cuts.
- **Arabic & Term Accuracy:** Zero typos, no broken/overlapping Arabic letters, and clean RTL/LTR isolation.
- **Safe Zones (9:16):** All captions and key visuals stay clear of TikTok & Reels bottom/right UI overlays.
- **Mobile Audio Check:** Test on phone speakers to verify SFX and music bed sit cleanly beneath the voiceover.
- **Project Preservation:** Keep code, `transcript.json`, and raw assets inside the project folder for instant future edits or aspect-ratio conversions.
