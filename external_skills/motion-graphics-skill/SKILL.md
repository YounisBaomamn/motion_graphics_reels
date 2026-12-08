---
name: motion-graphics-skill
description: Plan and build motion-graphic videos (explainers, brand stories, timelines, promos, page posts, reels) in Bisho's own identity — white paper-textured background with a faint grid, black and red only, B&W photo collage, smooth eased keyframes — using moves measured from his references (type-on labels, marker circles, digit rolls, ring-iris and torn-reveal transitions, dolly push-ins, depth props, 3D card settles, fold reveals, match-cut montages). Outputs a timed shot list and a real After Effects build with editable keyframes (.jsx motion kit, or live in AE). Use whenever the user says موشن جرافيك, موشن, اديتنج موشن, motion graphic editing, "اعمل لي موشن", "التاسك بتاع الموشن", sends a script/VO/brief and asks for animation, asks how to animate a scene "زي الريفرنس" or "بنفس الهوية بتاعتي", wants After Effects keyframes/expressions/graphs, or sends motion references to match — even if they don't name the skill. For the Daheeh archive look specifically, hand off to the dahih-style skill.
---

# Motion Graphics Skill

Bisho edits in **After Effects** and will fix things by hand after you, so everything you make must be real,
named, editable keyframes. The look is **his brand** (white + faint grid, black and red, B&W collage); the
**moves** come from six reference videos plus his own piece, measured frame by frame.

Files (read when needed):
- `references/brand-identity.md` — **his identity: colours, type, curves, signature moves. Read every time.**
- `references/style-analysis.md` — the 6 references → 5 style families, measured timings. Read once per job.
- `references/motion-library.md` — every move as an AE recipe (frames, values, eases) + matching kit function.
- `scripts/motion_kit.jsx` — ExtendScript library: brand (`MK.brandBackground`, `MK.wordmark`, `MK.dolly`,
  `MK.depthProp`, `MK.heroArc`, `MK.settle3D`, `MK.foldReveal`, `MK.letterFade`, `MK.EASE`) + family moves
  (`MK.typeOn`, `MK.drawOn`, `MK.digitRoll`, `MK.ringIris`, `MK.tornReveal`, `MK.punchIn`, `MK.montage`, …).
- `assets/reference-sheets/` — `BRAND_*.jpg` (his piece) and `A_…E_*.jpg` (the families). Look before building.

## 0. The brand is the default (his rules)
1. **Background:** **white paper that looks like paper** (texture, fibres, soft mottling, faint vignette —
   never a flat solid) + a black grid at low opacity (≈5–7%, multiply, ≈117 px cells @1080). Generate it with
   `scripts/make_paper_assets.py` (also makes torn clippings, folders, plastic photo sleeves, paperclips,
   swing sheets, and faded sketches from the user's artboards).
2. **On top: only black `#0A0A0A` and red `#D82E2C`** (light red `#FA4A4A` for big paper fills). Photos and
   props in B&W so the red is the only colour.
3. **Keyframed, easy-eased, smooth graphs.** Every move is 2+ bezier keys with influence-based easing —
   default `MK.EASE.expoOut` (outgoing ≈ 12%, incoming ≈ 90%: full speed start, long smooth landing);
   `MK.EASE.sCurve` (33/80) for hero moves. No linear keys, no bounce/overshoot, no stop-motion stepping,
   no wiggle on transforms — unless he asks. Check the Speed Graph: one clean hump per move.

4. **Fonts:** English → **Helvetica** (`Helvetica-Bold` / `Helvetica-Light` / `Helvetica`);
   Arabic → **Lyon Arabic Display** (`LyonArabicDisplay-Bold` / `LyonArabicDisplay-Regular`).
   `MK.text` and `MK.wordmark` pick the right one from the string automatically.

Family palettes and fonts in `style-analysis.md` are only for reading the references — don't use them in his work.

## 0b. Style beats colour (his correction on the first project)
When he sends a reference video, **its style and motion grammar are the most important thing** — matching
only the colours is a fail. Rebuild the reference's world in brand colours: same kinds of objects, same
layout logic, same entrances, transitions, camera and rhythm. For the archive reference
(`assets/reference-sheets/E_archive-desk.jpg`, detailed in the `dahih-style` skill's style-spec) that means:
fixed paper desk with faded sketches at the edges · documents **rise from below** into a **folder**
(0.65–0.75 s, fast start / long soft landing, start rotated −3°) · photos in **plastic sleeves** ·
**folder-tab tags** with a paperclip (date = black frame, name = red frame, white label, typed on at 30 cps)
· second item: the first slides aside & shrinks to ~75% while the new one **emerges from behind** ·
**punch-in zooms** (0.5 s in, slow push in the hold) · **paper swing** between boards · camera never still.
Worked example: `examples/aziza_amir_archive_build.jsx`.

**Highlighter rule:** the red band must sit exactly ON the words and move WITH the voice. Use
`MK.highlightWords(textLayer, fontSize, t0, t1)`: it parents the band to the text layer, sizes it from the
measured ink width (band −0.66·size … +0.06·size around the baseline for Lyon), sweeps right→left for
Arabic, and t0/t1 are when the VO says those words (get them from the VO: pauses via ffmpeg
`silencedetect`, then split by word length; tell him the timings are estimates he can nudge). To highlight
only part of a line, set the line as two text layers (`line2` pattern in the example) and highlight one.

**Layout rules (his corrections, project 1):**
- **All text sits level (0°).** Cards, clippings, tags and photo sleeves that carry text land at 0° —
  only empty folders/back sheets may be tilted. A small −3° *during* the rise is fine; the rest pose is 0°.
- **Never put text or shapes on top of a photo.** Tags, captions, circles, highlights go beside / under the
  photo (a red frame drawn *around* it, outside its edges, instead of a circle over the face).
- When a beat names a real thing he has a picture of (e.g. a film poster), show the picture — not just text.
- **Parent with `layer.setParentWithJump(parent)`, then set position.** Plain `layer.parent = x` makes AE
  compensate: if the parent already has rotation keys (e.g. a rise from −3°), every child gets a hidden
  counter-rotation in Orientation and ends up tilted. This was the cause of "slanted text" on project 1.

## 1. Brief
Ask only for what's missing, in one round (Egyptian Arabic if he writes in it):
- script / voice-over (or the idea), length, aspect ratio (his page is 9:16; also 16:9 / 1:1 / 4:5)
- assets: photos, screenshots, footage, logo, props. Real people and real documents come from him — don't
  AI-generate a real person's face or a fake document; ask, or use a silhouette/illustration instead.
- a family preference, if any (otherwise pick in step 2 and say why in one line)

## 2. Pick the moves (family)

| content | family | moves to borrow (in brand colours) |
|---|---|---|
| facts, science, comparison, tutorial | **A Grid explainer** | B&W cut-outs, labels type-on, red marker circle, red pointer |
| a number/stat, teaser, post | **B Cut-out build** | pieces arrive one by one — with brand eases, not stop-motion |
| history, biography, roadmap | **C Editorial timeline** | black digit-roll + grey ghosts, red→white ring iris, photos rising |
| brand story, promo, recap | **D Scrapbook doc** | torn reveal, white tape labels, red/black handwriting, match-cut montage |
| any of the above, as the "camera" | **Brand** | dolly push-in, blurred foreground prop, hero prop on an arc, 3D card settle, fold reveal, letter-fade wordmark, red circle draw-on |
| Arabic archive in the Daheeh look | **E** | → `dahih-style` skill |

## 3. Shot list (the craft)
One beat = one idea = one scene state. For each beat:

| # | time | VO / on-screen text | elements | entrance (move, frames, ease) | hold | exit / transition |
|---|---|---|---|---|---|---|

Rules (why: the viewer must be able to read every frame, and his edits stay easy):
- **Move, then hold.** Entrances 10–22 f @24 with expo-out, hero moves ~34 f S-curve, holds 1.5–4 s.
  His piece is ~40% still frames; keep holds alive with a slow texture boil, not by wiggling.
- **Build, don't dump.** Max 3–4 new elements per beat, staggered 4–6 f (labels) or 10–12 f (collage pieces).
- **Red points.** Emphasis = red circle, red pointer, red word — not more text. Everything else black or B&W.
- **Short on-screen text.** Labels 1–3 words; body ≤ 8 words; wordmark-style Bold + Light contrast for titles.
- **Depth and finish.** Soft drop shadows under every card; blurred foreground props for depth; motion blur on
  every fast move; the grid always visible behind.
- **Cut on the voice.** Land entrances on stressed words; montage cuts on music hits.
- Transitions only between *scenes*; inside a scene the camera (dolly null) pushes or pans.

For scripts longer than ~45 s, show the shot list for a quick OK before building; for short ones, build directly.

## 4. Build in After Effects
Two ways, same result — real comps, layers and keyframes he can edit:

**a) Live in AE (when he gives access).** He will open After Effects and give you access. Drive it with the
computer-use tools (request access to "Adobe After Effects"), or run scripts via *File › Scripts › Run Script
File* on a .jsx you wrote. Build in small steps, screenshot after each scene, and tell him which comp/layer
you're on so he can follow and correct. Don't touch his other comps or project settings.

**b) Script.** Write `build_<name>.jsx` next to a copy of `motion_kit.jsx`:

```js
#include "motion_kit.jsx"
app.beginUndoGroup("Build <name>");
var dir = File($.fileName).parent.fsName;
var comp = MK.comp("01 Intro", 1080, 1920, 24, 6);
MK.brandBackground(comp);                                   // white + 4% grid
var card = comp.layers.add(app.project.importFile(new ImportOptions(File(dir + "/media/card.png"))));
card.transform.position.setValue([540, 900]); MK.shadow(card, 12, 40);
var wm = MK.wordmark(comp, "Texture", "labs", {size: 120, pos: [540, 470]});
MK.letterFade(wm[0], 0.2, 14); MK.letterFade(wm[1], 0.5, 10);
var cam = MK.dolly(comp, [card, wm[0], wm[1]], 1.0, 270, 17, [540, 900]);   // push-in, expo-out
var lens = comp.layers.add(app.project.importFile(new ImportOptions(File(dir + "/media/magnifier.png"))));
lens.transform.position.setValue([420, 1200]); MK.heroArc(lens, 1.7, [520, 620], 35, 34);
comp.openInViewer();
app.endUndoGroup();
```

- One comp per scene, then `00 MAIN` sequencing them with the transitions.
- Name every layer, comp and null clearly ("CAM Dolly", "Grid", "Wordmark Bold").
- Text stays live; Arabic needs *Preferences › Type › South Asian and Middle Eastern*.
- A move the kit lacks? Write it with the same conventions (seconds in, `MK.f()` for frames, `MK.keys` +
  `MK.EASE` presets) and add it to the kit if it's reusable.
- **Driving AE from the shell (macOS)** — proven on the first project (Aziza Amir, AE 2026):
  `osascript -e 'tell application "Adobe After Effects 2026" to DoScriptFile "/path/run.jsx"'`, where `run.jsx`
  wraps `$.evalFile(build.jsx)` in try/catch + an undo group and writes the error + line to a text file
  (alerts would block). Check frames with `comp.saveFrameToPng(t, File)` — it's async, so wait for the PNGs.
  Make the build re-runnable (delete its own project folder first) and `app.project.save()` at the end.
- **Camera rig that worked:** one-node camera (`autoOrient = NO_AUTO_ORIENT`) parented to `CAM Control` null
  (anchor 0,0,0), camera local position [0,0,−zoom]; null position dimensions separated, keys set per dimension
  with explicit in/out influences; boards = 3D nulls on one big white desk + 4% grid solid.
- Gotchas already fixed in the kit: 3D layers have `zRotation` not `rotation` (`MK.rot`); ExtendScript regex
  can't do `\u` ranges, so `MK.isArabic` uses char codes (otherwise Arabic falls back to Cairo); the two-weight
  wordmark is ONE text layer with `characterRange` fonts (two layers break RTL order). AE mirrors « » in RTL
  text correctly — type them normally. Children don't inherit opacity: trim their in-points instead.
  Verify fonts by reading `textDocument.font` back after the build.

## 5. Check
- Screenshot/render frames at each hold and mid-transition; compare with `BRAND_*.jpg`: white + faint grid,
  only black/red, B&W photos, shadows, clean.
- Open the Graph Editor on a few moves: smooth single humps, no linear corners, no overshoot.
- Text readable on a phone, nothing in the 9:16 UI safe zones (top ~200 px, bottom ~350 px).

## 6. Deliver
The AE project (or `build_<name>.jsx` + `motion_kit.jsx` + `media/`), `shot_list.md`, and a preview if one was
rendered. Tell him in 3 short lines, in his language: which moves you used, where to find them in the
project, and what still needs his assets.
