---
name: motion-graphics-reels
description: Motion Graphics, Instagram Reels & Short Video Production Engine. Use when generating, analyzing, editing, or producing kinetic typography videos, Arabic motion graphics, or reels from voice notes, scripts, or reference videos.
---

# Motion Graphics & Reels Production Engine

Portable production suite for generating vertical (`1080x1920`) and horizontal (`1920x1080`) Arabic RTL kinetic motion graphics with studio audio mastering, word-by-word Arabic synchronization, multi-track SFX, and live browser preview.

## Workspace Layout
- `remotion_studio/`: **Primary Production Engine** (React/TypeScript + Remotion 4 + `lucide-react` + `zod` Inspector Props + `roughjs` hand-drawn SVG + `three`/`@remotion/three` 3D).
- `assets/audio/`: Voice recordings and narration clips.
- `assets/fonts/`: Modern Arabic fonts (`IBMPlexSansArabic-Bold.ttf`, `Cairo.ttf`, `Tajawal-Bold.ttf`).
- `assets/sfx/`: Spatial sound effects (`whoosh.wav`, `pop.wav`, `click.wav`, `lofi_ambient.wav`, etc.) mirrored in `remotion_studio/public/sfx/`.
- `remotion_studio/public/overlays/`: Ready-made motion overlays and sequences usable via `<OffthreadVideo>`.
- `reference_reels/`: Inspected reference videos and extracted motion/storyboard ideas (local, gitignored).
- `ANIMATION_STYLES_CATALOG.md`: 25 ready-to-use code-based animation styles (SVG, Canvas, CSS, Three.js, WebGL shaders) for instant scene styling inside Remotion.
- `external_skills/motion-graphics-skill/`: Paper/Editorial motion kit, reference sheets, and `make_paper_assets.py`.
- `external_skills/antigravitymotion/SKILL.md`: Full beginner/guided reference for motion design in Remotion.
- **External Free Icon & Illustration References:**
  - `https://iconscout.com/` — 3D icons, illustrations, vector SVGs, and Lottie animations.
  - `https://www.flaticon.com/` — Free flat/line/color vector icons & stickers (SVG/PNG).
  - `https://texturelabs.org/` — Free high-res paper, film, grunge, and light textures.
- `scripts/`:
  - `sync_audio_to_remotion.py`: Applies FFmpeg mastering (`-14 LUFS`) + `faster-whisper` word timestamps -> `remotion_studio/public/audio/narration.wav` & `remotion_studio/src/narrationData.json`.
  - `capture_ui.py`: Captures clean 2x Playwright UI screenshots into `remotion_studio/public/images/`.
  - `generate_textures.py`: Generates editorial overlays (`paper_grain.png`, `film_grain.png`, `warm_leak.png`) into `remotion_studio/public/textures/`.

## Primary Production Workflow (Remotion-First)
1. **Follow Official Remotion Skills:** Use `remotion-best-practices`, `remotion-markup`, and `remotion-interactivity` (bundled in `.agents/skills/`) when creating or editing compositions.
2. **Lock ONE `BrandIdentity`** from `templates/brand_identities.json` (`younis_editorial`, `satr_teal_gold`, `espresso_luxury`, `odoo_enterprise`) via `remotion_studio/src/brandIdentities.ts` — or add a new brand identity for your own channel.
3. **Voice & RTL Sync:** Record or generate voiceover (e.g. ElevenLabs or local mic), then master/transcribe with `scripts/sync_audio_to_remotion.py` so `<RtlCaptions>` highlights words right-to-left in sync with speech.
4. **Live Preview First (Never Auto-Render):** Launch `npx remotion studio --port 3000` inside `remotion_studio/` to inspect both `9:16` and `16:9` compositions and tweak Inspector Props (brand, background, texture overlay, SFX, copy) before running `npx remotion render`.
5. **Post-Reel Skill Loop:** After finishing a reel, save any newly discovered visual or pacing rules back into `REEL_IDEAS_BANK.md` or `remotion_studio/src/`.

## Style DNA & Engineering Guardrails
- **Topic-Driven Brand Identity & Anti-Copy Rule (Mandatory):** Never copy a reference creator's exact color palette or visual brand verbatim. Always match the color palette to the reel's topic, while adopting only layout clarity, pacing, and motion craft.
- **Structure vs. Skin Separation:** `BrandIdentity` controls colors, logo, and fonts; **Style DNA** controls motion physics, camera choreography, pacing, and transitions.
- **4 Quick Motion Presets:** `swiss-kinetic-120` (120 BPM Bauhaus/kinetic brutalism), `obsidian-neon-glass` (`#000000` + Cool Aurora/Warm Sunset blooms + `#090910` frosted squircles), `luxury-editorial-slow` (1.5s–2.5s holds, Z-push, 55%+ negative space), `tech-bento-snap` (3D-tilted modular frames; **Anti-UI Rule**: never flat web cards or static navbars).
- **MotionAnalyze Style DNA (7 Sections for Reference Videos):** 1) Source & Technical Baseline, 2) Color Palette DNA, 3) Typography DNA, 4) Composition & Depth DNA, 5) Motion/Camera/Audio DNA, 6) Graphic Element DNA (Anti-UI Rule), 7) Creative Direction Summary.
- **Arabic RTL & Remotion Guardrails:**
  - Composition IDs: hyphens `-` only (never underscores `_`).
  - Arabic text: `dir="rtl"`, `letterSpacing: 0`, `<span dir="ltr">2030</span><span>؟</span>` for numbers/punctuation, `overflow: visible` + `lineHeight: 1.45` so ascenders never clip.
  - Whisper: always `condition_on_previous_text=False` (already set in `scripts/sync_audio_to_remotion.py`).
  - SFX discipline: trim every SFX with `<Sequence durationInFrames={...}>` + 8-frame fade-out, and limit bright `pop`/`ding` cues to 1–2 hero moments.
  - Windows CLI: use `npm.cmd` / `npx.cmd` and verify with `npx.cmd tsc --noEmit`.
