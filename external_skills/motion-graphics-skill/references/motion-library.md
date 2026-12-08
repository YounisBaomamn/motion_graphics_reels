# Motion library — recipes for every move in the references

Each move: what it is, the exact After Effects recipe (frames at 24 fps — scale proportionally for 25/30/60),
and the matching function in `scripts/motion_kit.jsx`. Eases are AE bezier keyframes:
"out 85" = outgoing influence 85% on the first key, "in 85" = incoming influence 85% on the last key, speed 0.

Contents: Brand defaults · Entrances · Emphasis · Text · Draw-on · Transitions · Camera · Edit rhythm · Texture · Sound

---

## Brand defaults (Bisho — apply on top of every recipe below)

- Colours in every recipe below become **black / red / B&W** (see `brand-identity.md`); background is always
  `MK.brandBackground(comp)`.
- Eases: replace the per-recipe eases with `MK.EASE.expoOut` (12/90) for entrances and camera moves,
  `MK.EASE.sCurve` (33/80) for hero moves, `MK.EASE.settle` (10/92) for 3D settles. Overshoots, linear
  shakes and stop-motion stepping are off (`MK.brandMode = true`) unless he asks for them.
- Durations stretch a little vs. the references: entrances 10–22 f instead of 6–12 f, so the curves read smooth.

| brand move | recipe | kit |
|---|---|---|
| **Dolly push-in** | null parent of the whole collage, Scale 100 → 260–280% in 17 f, expo-out, focus on the subject | `MK.dolly(comp, layers, t, 270, 17, focus)` |
| **Depth prop** | B&W prop cut-out crosses a corner, Gaussian Blur 30–60, 20–24 f expo-out | `MK.depthProp(layer, t, from, to)` |
| **Hero arc** | prop enters from bottom-right on a curved path, rotates 35° → 0, 34 f S-curve | `MK.heroArc(layer, t)` |
| **Lens reveal** | inside the magnifier circle show a different texture: texture layer with the lens circle as alpha matte, parented to the lens | manual (track matte) |
| **3D card settle** | X rot 32° → 0, Y rot −18° → 0, Scale 115 → 100, 22 f settle ease | `MK.settle3D(layer, t)` |
| **Fold reveal** | white sheet rotates on Y around its left edge 90° → 0, 11 f | `MK.foldReveal(layer, t)` |
| **Letter fade** | text animator Opacity 0, Range Start 0 → 100, shape Ramp Up, ~2 f per letter | `MK.letterFade(textLayer, t)` |
| **Two-weight wordmark** | "Bold part" + "Light part", both red, kerned as one word | `MK.wordmark(comp, "Texture", "labs")` |
| **Red circle draw-on** | red stroke 6–8 px around the logo, trim 0 → 100 in 12–16 f, ease out 80 | `MK.ellipse` + `MK.drawOn` |
| **Texture boil on holds** | swap/offset the paper texture every 6 f (`posterizeTime(4)` on the texture's position or evolution) | manual |

## Entrances

| move | recipe | kit |
|---|---|---|
| **Pop** (dot, sticker, icon) | Scale 0 → 110 (f4) → 100 (f7). Ease: in 85 on every key. | `MK.pop(layer, t)` |
| **Drop from top** (sticky note, card) | Position Y −(h) → target (f10), Rotation −12° → 3° → 0° (f12). Motion blur on. Ease out 30 / in 90. Optional land: Scale 102→100 at f10–f13. | `MK.dropIn(layer, t)` |
| **Rise from bottom** (photo, clipping) | Position Y +300 px → target (f10–12), Rotation ±6° → final tilt, Opacity 0→100 in first 3 f. | `MK.riseIn(layer, t)` |
| **Slide with blur** (label, object) | Position X off → target in 8 f, ease in 90. Layer + comp motion blur, shutter 180–360°. | `MK.slideIn(layer, t, dir)` |
| **Unroll / torn-edge wipe** (photo strip) | Rect mask, right edge animates left→right in 8 f; add *Roughen Edges* (border 6–10, scale 40) for a torn leading edge. | `MK.wipeReveal(layer, t, dir, torn)` |
| **Unfold** (square photo) | Scale [100,0] → [100,100] in 8 f, anchor at top or centre, ease in 85. | `MK.unfold(layer, t)` |
| **Tape slap** (tape label) | Scale 120 → 100 in 3 f, Rotation ±4° → final, no ease on first key (impact). | `MK.slap(layer, t)` |
| **Stagger** | siblings start 3–6 f apart (lists, labels), 10–12 f apart (collage pieces). | `MK.stagger(layers, t, gap, fn)` |

## Emphasis

| move | recipe | kit |
|---|---|---|
| **No / wrong shake** | Position X: +18, −14, +9, −4, 0 px over 8 f, linear, motion blur on. | `MK.shake(layer, t)` |
| **Breath push** (whole group) | Camera/null Scale 100 → 112 (f14) → 100 (f30), easy-ease both. | `MK.breath(layer, t)` |
| **Colour tint flash** (danger) | *Tint* or *Fill* effect red `#B40C0C` 0→100% in 2 f, red disc behind pops. | `MK.tintFlash(layer, t, color)` |
| **Echo / ghost trail** | *Echo*: time −0.04 s, echoes 3, decay 0.5, operator "Composite in back"; or duplicate layer ×3 with 2-f offset and 60/35/15% opacity, grey fill. | `MK.echo(layer)` |
| **Pointer moves to item** | triangle Position Y steps to each list item, 5 f each, ease in 85. | `MK.slideIn` on pointer |
| **Highlight sweep** | solid in accent colour, *Multiply*, anchor at left edge, Scale X 0 → 100 over ~1 f per character (10–20 f). | `MK.highlight(comp, rect, t, color)` |

## Text

| move | recipe | kit |
|---|---|---|
| **Type on** | Source Text expression (works for Arabic — it cuts the logical string): `var d=0; var cps=24; text.sourceText.substr(0, Math.max(0, Math.floor((time-inPoint-d)*cps)))` — ~1 char / frame for labels, 30–40 cps for body. | `MK.typeOn(textLayer, cps, delay)` |
| **Digit roll** | One text layer per digit inside a precomp with a mask = digit box. Old digit slides up 100% height in 6 f, new comes from below; *Echo* on each digit layer; digits start 2 f apart left→right. | `MK.digitRoll(comp, from, to, t, opts)` |
| **Keyword bold** | Body copy in mono; key nouns set Bold in the same text layer (character ranges), not a different colour. | — |
| **Scramble exit** | Text animator: Character Offset 0→20 with Randomize Order + Opacity 100→0 over 8 f. | manual |

## Draw-on (hand-made marks)

| move | recipe | kit |
|---|---|---|
| **Marker circle / underline / arrow / bracket** | Shape stroke 4–8 px, round caps, *Trim Paths* End 0 → 100 in 8–12 f, ease in 80. Add *Turbulent Displace* (amount 6, size 30) with `posterizeTime(8)` on Evolution for a boiling hand-drawn line. | `MK.drawOn(layer, t, frames)` + `MK.boil(layer)` |
| **Connector bar** | rectangle Scale X 0 → 100 from left anchor, 8 f; label pops at end. | `MK.unfold` (X axis) |

## Transitions

| move | recipe | kit |
|---|---|---|
| **Ring iris** (Family C) | 3–4 ellipse shape layers, one per tint, Scale 0 → 250% staggered 3 f, 14–16 f each, ease in 85; last ring = new bg colour. Reverse order to close. | `MK.ringIris(comp, t, colors)` |
| **Torn-paper tunnel** (Family D) | Same as ring iris but each ring is a torn-paper PNG/shape with *Roughen Edges* + halftone fill; cut-out subject stays on top. | `MK.ringIris(comp, t, colors, {torn:true})` |
| **Torn reveal** | Duplicate the outgoing layer twice; each gets a torn mask (left/right halves); halves move ±(w/2+100) px and rotate ±6° in 8 f, ease out 70. Next clip sits underneath. | `MK.tornReveal(layer, t)` |
| **Paper swing** (Family E) | White solid with paper texture, 3D layer, Y Rotation −90° → 0° → 90° across 14 f around a left-edge anchor; scene cut happens under the sheet. | use `dahih-style` |
| **Circle mask swap** | Circle mask on a holder; old subject slides out vertically with blur, new slides in (6–8 f each). | `MK.slideIn` + mask |
| **Hard cut on the beat** | default between scenes in Family D; land cuts on music hits or VO stresses. | — |

## Camera

| move | recipe | kit |
|---|---|---|
| **Punch-in** | Photo/null Scale 100 → fill (≈ 180–220%) in 10 f, easy-ease; slow push +3% during hold; out in 10 f. | `MK.punchIn(layer, t, toScale, hold)` |
| **Pan to wider diagram** | Null parent of all content, Position moves ~1 screen width in 18–24 f, ease 60/60, motion blur. | `MK.pan(null, t, dx, dy, frames)` |
| **Parallax pan down** | Null for background moves 0.6× of the foreground null. | manual |
| **Slow drift** (Family C) | constant `wiggle(0.3, 6)` on the camera null so nothing is ever 100% still. | `MK.drift(layer)` |

## Edit rhythm

| pattern | recipe |
|---|---|
| **Build-and-hold** (A, B, E) | entrance 6–12 f → hold 36–96 f → next entrance. 60–70% of frames still. |
| **Burst / hold** (D) | 4–6 cuts 2–4 f apart, then a 2–4 s hold. |
| **Accelerating match-cut** (D) | same symbol at same screen spot; shot lengths 12, 10, 8, 6, 4, 3, 3, 2, 2, 2 f → resolve on a clean graphic on white with a 1 s hold. `MK.montage(comp, layers, lengths)` |
| **Fixed cut-out, changing world** (D) | cut-out layer spans the whole sequence; background clips cut every 12 f. |

## Texture & finish

- Paper or grid background always (never flat digital white/black).
- *Noise* adjustment 3–5% (or a grain plate on Overlay) over the whole comp.
- Stop-motion feel (B, parts of D): `posterizeTime(12)` on Position/Rotation + `wiggle(12, 1.5)` jitter. `MK.stopMotion(layer, fps)`.
- Photos: cream border 8–12 px, *Drop Shadow* distance 6, softness 18, opacity 35%.
- Cut-outs: thin (2 px) off-white edge stroke for the paper-cut look.

## Sound (to brief the editor or add SFX)

pop → soft "bloop"; drop/slap → paper tap; tear → paper rip; draw-on → marker squeak; type-on → light typewriter
ticks (not per letter for long copy); ring iris → whoosh; montage → each cut on a percussive hit.
