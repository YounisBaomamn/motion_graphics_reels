# Brand identity — Bisho (the user's own)

STATUS: **filled** (2026-11-06) from the user's own piece "Final texture.mp4" (1080×1920, 23.98 fps, 6 s)
and the user's explicit rules. Reference frames: `assets/reference-sheets/BRAND_*.jpg`.

**The user's rules, in their words (non-negotiable):**
1. Background = **white paper with a visible paper texture** (it must read as paper, not a flat solid —
   corrected by the user on 2026-11-06), with a **light black grid at low opacity** on top.
2. Everything above it uses only **black and red**.
3. Motion is **keyframed** (real keyframes they can edit in AE, not baked), **easy ease**, and the
   **graph must be smooth** (clean speed curves in the Graph Editor — no linear snaps, no jitter).

These override the family palettes in `style-analysis.md`. The families still give the *moves*; this file
gives the *look* and the *feel of the curves*.

## Colours (measured)
| role | hex | where it's used |
|---|---|---|
| background | white paper ≈ `#FBFBF9` with texture (fibres, mottling, faint vignette) | full frame, always — never flat |
| grid lines | black `#000000` at **4% opacity** (range 3–6%) | over the white; ≈117 px cells, 3–4 px lines @1080 wide; fades out softly near the frame edges |
| primary red (type, strokes) | `#D82E2C` | wordmark, hand-drawn circle, accents |
| light red (fills, paper) | `#FA4A4A` | big paper squares / blocks, often with a subtle paper texture |
| ink | `#0A0A0A` | logo, labels, body copy |
| photos & props | greyscale / B&W | screenshots, comics, newspapers, props (camera, magnifier) in B&W so red stays the only colour |
| shadows | black 20–35%, soft (distance 8–15, softness 30–50) | under every card/photo/prop |

Allowed exceptions: content photos that carry their own colour (e.g. a comic page) — keep them small and
desaturate when they compete with the red.

## Type (confirmed by the user 2026-11-06)
**English → Helvetica. Arabic → Lyon (Lyon Arabic Display).** Use these PostScript names in AE scripts
(`TextDocument.font`); all are installed on his Mac.

| role | English | Arabic | notes |
|---|---|---|---|
| wordmark / headlines | `Helvetica-Bold` + `Helvetica-Light` in the same word ("**Texture**labs") | `LyonArabicDisplay-Bold` + `LyonArabicDisplay-Regular` | weight contrast is the signature; both parts red |
| labels / logo line | `Helvetica-Bold`, caps, black, tracking +20 | `LyonArabicDisplay-Bold`, black | small |
| body | `Helvetica` (Regular), black | `LyonArabicDisplay-Regular`, black | short lines |

Installed files: `/System/Library/Fonts/Helvetica.ttc` (Helvetica, -Bold, -Light, -Oblique…) and
`~/Library/Fonts/LyonArabicDisplay-Regular.otf`, `LyonArabicDisplay-Bold.otf`. Lyon Arabic has only
Regular and Bold here — for the Arabic two-weight wordmark use Bold + Regular. Arabic text in AE needs
*Preferences › Type › Text Engine: South Asian and Middle Eastern*. `MK.text` picks the font automatically
from the script of the string (Arabic → Lyon, otherwise Helvetica).

## Logo & fixed UI
- Logo: T(l) mark with superscript x, black, inside a white card; "TEXTURE LABS" underneath; a red
  hand-drawn circle stroke draws around it. Ask for the logo file — don't redraw it.
- Format seen: vertical 9:16 for the page (also works in 16:9 with the same rules).

## Texture & finish
- Cards/photos: white paper with thin borders, soft drop shadows, slightly overlapping, small rotations (±2–6°).
- Red squares have a faint paper/fabric texture.
- Props are real B&W photo cut-outs (camera, magnifying glass) used as **foreground depth layers**: big,
  out of focus, crossing the frame.
- Subtle texture "boil" every ~6 frames during holds (paper texture swapping at ~4 fps) — keeps holds alive.

## Signature moves (measured from the speed profile)
| move | frames @24 | curve |
|---|---|---|
| **Camera push-in (dolly)** — whole collage scales ~100 → 260–280% toward the subject; title flies off the top | 17 f | starts at full speed, **long smooth deceleration** (outgoing influence ≈ 10–15%, incoming ≈ 90%) — "expo out" |
| **Foreground prop pass** — blurred B&W prop slides in from a corner, crosses, exits during the push | 20–24 f | same expo-out; Gaussian blur 30–60 (depth of field) |
| **Hero prop arrives** (magnifier) — enters from bottom-right on an arc, rotates into place, lens reveals a different texture inside the circle | ~34 f | **smooth S-curve, skewed late**: outgoing ≈ 33%, incoming ≈ 80% |
| **Hold** with texture boil | 36–40 f | — |
| **3D card settle** — cut to a card tilted in 3D (X/Y rotation 20–35°, scale ~115%), settles flat | ~22 f | expo-out (outgoing ≈ 10, incoming ≈ 90) |
| **Paper fold reveal** — a white sheet folds over a red square from the left, revealing the logo card | 10–12 f | ease out ≈ 80 |
| **Wordmark letter fade** — letters fade in left→right with a soft edge (they look pink while half-transparent) | ~1 letter / 2 f | text animator, range Start 0→100, shape Ramp Up |
| **Red circle draw-on** around the logo | 12–16 f | trim paths, ease out 80 |
| Side photos slide in behind the main card with a little rotation | 10 f | ease out 85 |

Rhythm: build (≈1 s) → push (0.7 s) → hero move (1.4 s) → hold (1.6 s) → cut → settle + reveal (1.2 s) → hold.
About 40% of frames are still; the rest is smooth decelerating motion — never linear, never bouncy.

## How the families map onto this brand
| content type | family moves to borrow | in brand colours |
|---|---|---|
| explainer / tutorial | A: cut-outs, labels type-on, marker circle, pointer | circle & pointer red, labels black, cut-outs B&W |
| stat / teaser / post | B: pieces arrive one by one | arrive with brand eases (smooth, not stop-motion) |
| history / timeline | C: digit roll, ring iris | digits black, ghost copies light grey, rings red → white |
| brand story / promo | D: torn reveal, tape labels, match-cut montage | tape white, handwriting red/black, photos B&W |
| Arabic archive | E → `dahih-style` skill | keep that skill's palette unless the user says otherwise |

Brand overrides that change a family's motion: Family B's stop-motion stepping and Family A's linear shake
are replaced by smooth eased keys unless the user explicitly asks for that rough feel.
