# Motion Graphics & Reels Studio — Agent Instructions

This repository is a self-contained Arabic RTL & kinetic motion graphics production studio powered by **Remotion 4** (`remotion_studio/`) and Python audio/asset scripts (`scripts/`).

## Bundled Skills (Auto-Discovered)
All required skills are included in `.agents/skills/`:
- `motion-graphics-reels`: Core workflow, Arabic RTL rules, Style DNA presets, brand identities, and SFX discipline.
- `remotion-best-practices`, `remotion-markup`, `remotion-interactivity`, `remotion-render`, `remotion-studio`: Official Remotion engineering guidelines.

Additional reference kits are in `external_skills/` (`antigravitymotion` and `motion-graphics-skill`).

## Core Rules
1. **Remotion-First:** Build new reels inside `remotion_studio/src/` and register them in `remotion_studio/src/Root.tsx` using hyphenated Composition IDs (never underscores).
2. **Preview Before Render:** Always launch Remotion Studio (`npx remotion studio --port 3000` inside `remotion_studio/`) so the user can inspect and tweak props before rendering.
3. **Arabic RTL Safety:** Always set `dir="rtl"`, `letterSpacing: 0`, `lineHeight: 1.45`, and `overflow: visible` on Arabic text. Wrap numbers/Latin text in `<span dir="ltr">...</span>`.
4. **Type-Check:** Run `npx tsc --noEmit` (or `npx.cmd tsc --noEmit` on Windows) inside `remotion_studio/` after editing TypeScript files.
5. **Keep Heavy Media Out of Git:** Never commit large `.mp4`, `.mov`, or raw `.wav` narration files. Lightweight SFX in `assets/sfx/` and `remotion_studio/public/sfx/` are tracked.
