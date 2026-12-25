# Design system (Smallest house look)

Exact values. When in doubt, be quieter and plainer. The judgement behind them is in [taste.md](taste.md).

**The default when someone says "make it look like us":** flat white, ink type, one normal blue, big Aeonik, black logo on white at the end (styles 8 and 9 in `styles.md` are the two everyday looks; use 9, flat near-black, for calls and mood). The moving blue contours of style 1 and the soft brand gradient are for launch moments, or when asked for by name. If they give their own colours, keep the constants (Aeonik, real logos, no pills, underlines, shadows or glows) and use theirs.

## Palette

| Token | Dark theme | Light theme |
|---|---|---|
| background | `#050607` + flowing blue contours | `#ffffff` + very pale blue wash at the edges |
| ink | `#f3f5f4` | `#0b1124` |
| dim text | ink at 0.45–0.55 | ink at 0.26–0.40 |
| label grey | — | `#7d88a3` |
| accent | sky `#8ec5ff` / `#b4e0ff` | blue `#1f5fe0`, sky `#7db4ff` |
| error / wrong | rose `#ff7a9c` (light: `#d6336c`) | same |

Errors are rose, not orange, so that they never read as a brand colour. Orange belongs to the brand gradient and to small accents only. Avoid flooding the frame with saturated blue.

**Endings:** white films end on the black logo on white; dark films on the cream logo on near-black. A wipe from white to black, or a gradient that grows out of something in the film, are options, not the rule. Hold the logo 1.5-2 s.

## Type

Aeonik Pro only: Regular 400 for body, Medium 500 for headlines/emphasis. `@font-face` from `assets/fonts`. Sentence case everywhere. Tight tracking on big type (−0.03 to −0.055em). Small labels: sentence case, Regular or Medium, normal tracking (0 to −0.01em), 28 px, in the dim colour — e.g. "Voice by Lightning v3.1 Pro". **Never** tracked uppercase.

Sizes that worked at 1920×1080: title 76 · hero 130–250 · statement 82–104 · speaker captions 88 · transcript 36–52 · caption 40–44 · small label 28 at least (24 only for a credit). Line height: .95 for display and captions, 1.3 for transcripts.

**Vertical, 1080×1920:** number 300–470 · headline 96–130 · supporting line 60–68 · captions 64–76 · smallest text 34 · logo on the end card 420–480 wide, in a corner 220. Keep words out of the top 220 px, the bottom 340 px and the right 120 px, where the apps draw their buttons and captions (sensible margins, not official figures). **1080×1350:** the same sizes less 10%, 80 px margins all round.

## Labels and highlights (the "no pills" rules)

- Section/speaker labels: **icon + text + hairline rule** (flex row, `::after` 1.5 px line at 28% opacity). Never a rounded capsule.
- Highlighted words in transcripts: **change colour only** (blue) and weight 500. No underline, no wash, no tag above the word.
- Marker tags above words are plain text (no box) and only for "wrong" demos.
- Cards: rounded rectangles (radius 22–30) are fine on dark; on light use plain type between hairlines instead of cards. Buttons: radius 14, not capsules.
- Waveforms: thin bars (5–7 px, 2–3 px radius). They are the one rounded thing that's welcome.

## Background shader

**Use `assets/gradient-bg.js`** (`GradientBG.create(canvas, {colors, mode, light, speed, stops})`, then `bg.draw(t, intensity)` inside the single timeline-driven `draw()`). It takes any 2–6 colours and has three moving modes: `contours` (the house look below), `mesh` (drifting colour pools), `flow` (slow bands). The house blues are `["#050607","#051257","#124de0","#2b78e6","#6bb3ff"]` with stops `[0,0.40,0.50,0.64,1.0]`. `examples/patterns/concept-explainer.html` shows it wired in.

A gradient must visibly move for the whole film: drive `t` linearly from 0 to the film's duration, keep `speed` ≥ 0.5, and tween only `intensity` per scene.

The notes below describe the contour look of style 1.

### Dark contours

Warped sine contours, 5 domain-warp iterations, drawn at 960×540 on a canvas scaled to 1920×1080, time-driven by the timeline (seek-safe). Intensity `I` tweened per scene: ~0.42 at the start, 0.6–0.8 mid-film, 0.85 at the CTA, 0 at the end. Ramp: near-black → navy `(0.02,0.07,0.34)` → blue `(0.07,0.30,0.88)` → sky `(0.17,0.47,0.90)` → pale `(0.42,0.70,1.0)` only above v=0.92. Keep the pale step low or text on top loses contrast.

Light variant: same warp, ramp white → `(0.94,0.965,1)` → `(0.87,0.925,1)` → `(0.78,0.87,1)`, multiplied by an edge mask so the centre stays clean (`v *= I*(0.35+0.85*edge)`). Film grain: dark theme `grain.png` overlay at opacity 0.24; light theme none (it greys the white). Add a vignette on dark.

## Motion

- Ease: `expo.out` for entrances (0.8–1.1 s), `power3.in` / `expo.in` for exits (0.5–0.7 s), `expo.inOut` for repositioning.
- **Masked rises** for headline type (natural, premium): wrap each word in `overflow:hidden` with `padding-bottom:.2em; margin-bottom:-.2em`, animate the inner word `yPercent 108 → 0`. No blur-in text: it is the most recognisable sign of a generated video.
- Scene exits: the block rises out of its mask, or something in it becomes the next scene. A clean hard cut is fine; a blur or a dip to nothing is not.
- A slow stage drift (about ±7 px, scale 1 → 1.03 over the film) is enough life. Text that is being read does not move inside it.
- Words appear on their spoken times (`start − 0.04 s`): in a live transcript instantly, with no rise, fade or blur. One caption/line at a time: a caption must be gone (fade ≤ 0.3 s after its line) before the next arrives.
- Handheld camera (only for real-world scenes like the phone photo): sums of slow sines — translate ±2 px, rotate ±0.1°, perspective ±0.15°, scale breathing 0.4%, plus a 0.2 px tremor. More than that looks shaky.

## Waveforms

The mirrored 36-band spectrum (`scripts/spectrum.py`): 45–49 bars, height from the interpolated band value (`pow(v·1.25, 0.85)`), bar *i* uses band `|i−c|/c·33`, tallest in the middle. Active voice: blue gradient bars (`#7db4ff → #1f5fe0` on light, `#bfe0ff → #3d7bff` on dark), no glow; idle voice: a dotted grey line. Decay the last frame over 0.4 s after a clip ends. Whole-call timeline waveform (bars lit as the call plays, the tiny final bars highlighted) : see `examples/patterns/short-words-stt.html`.

## Transcript card (call demos)

White card; no speaker tabs, no definition cards. Per turn: sentence-case label "Agent" (blue) / "Customer" (grey), no tracking, text 43 px / 1.5. Older turns fade to 0.28–0.30; three turns visible; top fade mask 15%. Feed scrolls so the active turn's bottom sits 120 px above the card bottom; first block padded 150 px so its label isn't under the fade. Key terms are weight 500: blue on a white card, black or near-black over a photograph or sky. Spoken sequences (IDs, amounts) appear word by word, **then** turn blue, squeeze together and grow into one written token (`NRTH0004217`, `₹42,500`) with the block height easing in step — see `examples/patterns/call-with-live-transcript.html`.

## Dust rings (live calls)

Two rings of about 11,000 grains, radius 170 at 1920, white and sand (`#deb284`), empty inside. The voice widens and ripples its own ring; the idle one rests at half brightness. No glow, no text inside. Code in `examples/agent-call-rings.html`.

## Logo and credits

Cream logo on dark (`logo_white_tight.png`), black logo on light (`logo_black.png`), 280–320 px for a logo that has the frame, about 250 px in a corner. `logo.png` has wide margins and always looks small. Don't recolour the mark. Never put a vendor name on screen unless it is ours. Say what is synthetic once, in the closing credit or the post ("Voices by Lightning v3.1 Pro, transcribed by Pulse"), not as a tag over the demo while it plays.
