# Styles

A style is a bundle: background, type treatment, layout and motion. Offer two or three that fit, let the person pick or blend, or describe their own. Values are in [design-system.md](design-system.md); the judgement behind them is in [taste.md](taste.md).

## Constants (every style)

- Aeonik Pro for Smallest films. Another company's film uses that company's fonts and colours. Sentence case.
- Real logo files, never recoloured. No capsule labels, underlines, tracked capitals, shadows or glows.
- Demo audio comes from the product it represents.
- **Gradients move, flat colours do not have to.** A frozen gradient looks like a screenshot; flat white and flat near-black are complete as they are.
- Fade a gradient out before the end card.

## Colours from the user

Ask for them at intake: "Which colours? Give 2–5 hex codes or names, and say dark or light." Then:

1. **Base** = `colors[0]`: near-black (dark theme) or near-white (light theme), tinted toward their hue so it feels related. If they gave only vivid colours, derive the base.
2. **Ramp** = remaining colours ordered dark → light; the lightest is used rarely (it is the highlight). Two colours is enough: base + one.
3. Dark theme: intensity 0.4–0.85. Light theme: `light: true`, intensity ~0.6–0.8, colour pools toward the edges so the centre stays readable.
4. Ink (text) is white or near-black chosen for contrast against the area it sits on at the brightest frame (at least 3:1 for large text). Accent for highlighted words = one of their colours that passes that check, else ink at weight 500.
5. Orange, pink or anything else is fine **if the user asked for it**. Rose for errors is a Smallest rule only.
6. No colours given: use flat white with blue, or offer three suggestions (e.g. blue/sky, ink/white + one accent, warm white/orange).

## The styles

### 1. Launch film (dark contours, house blues)
- For: product launches, feature announcements, concept explainers. Example: `examples/patterns/entities-launch.html`, `examples/patterns/concept-explainer.html`.
- Background: `contours`, colours `["#050607","#051257","#124de0","#2b78e6","#6bb3ff"]`, stops `[0,0.40,0.50,0.64,1.0]`, intensity arc ~0.42 → 0.6–0.9 → 0, dark vignette, grain at 0.24.
- Use it when they want the launch-film look; for something quieter take style 8 or 9.
- Type: masked word rises, 82–130 px statements, hero words in sky `#8ec5ff`, sentence-case labels 28 px (no tracked caps).
- Layout: left-aligned statements (x = 190), posters with hairline rows, one diagram per scene, narrator waveform at the bottom, small cream logo top-left.
- End: cream logo on near-black.

### 2. Light explainer (white → black end)
- For: quizzes, short explainers, anything meant to feel calm and editorial. Example: `examples/patterns/voice-clone-quiz.html`.
- Background: `light: true`, pale blue `["#ffffff","#f0f6ff","#dde9ff","#c7ddff"]`, intensity ~0.4; no grain (it greys the white).
- Type: ink `#0b1124`, dim 0.26–0.40, plain type between hairlines instead of cards, black corner logo (about 250 px, at 72,58).
- End: clip-path wipe white → black from the bottom, cream logo on black.

### 3. Call demo (photoreal phone + live transcript)
- For: voice-agent call recordings. Examples: `examples/patterns/call-with-live-transcript.html`, `examples/patterns/hand-phone-call.html`; recipe 5.
- Dark desk photo with a phone, iOS call UI drawn in HTML and warped onto the glass, white transcript card, blue highlighted terms. Background is the photo with a very slow drift. Intake needs the call recording and a phone photo.

### 4. Data-led demo (waveform and real outputs)
- For: showing a model's real output: STT results, short-word catches, before/after. Example: `examples/patterns/short-words-stt.html`.
- White, whole-call waveform, results appearing in cells between hairlines, honest labels ("Demo audio · Pulse transcript"). Black end.

### 5. Brand-colour gradient (custom colours)
- For: anything where the user supplies colours. Use the layout vocabulary of style 1 (dark) or 2 (light) on a `mesh` or `flow` background in their colours.
- `mesh` = soft drifting colour pools (best for light themes and bold colours); `flow` = slow diagonal bands (calm, corporate); `contours` = marbled lines (technical).
- End card: logo on near-black, or on the brand base colour if the logo stays legible (check contrast).

### 6. Type-only poster
- For: statements, quotes, one-line announcements, teasers (5–15 s). Huge Medium type (150–250 px), one accent colour, a few words per beat, a slow `flow` background at low intensity (0.3–0.5).
- Fastest to produce; no diagrams. Use when the script is a few lines and there is no data to show.


### 7. Kinetic paper collage + halftone
- For: launch films with a human opening line, then the product. Example: `examples/patterns/kinetic-collage-launch.html` (+ `assets/halftone.js`, `assets/objects/*.png`, and the scripts in `examples/patterns/kinetic-collage-pipeline/`).
- **Paper scene** (off-white `#efeeea`, ink `#14161c`): small text (58 px Regular, tracking -0.03em) **typed in letter by letter** (each letter pops in 0.07 s with a 7 px rise); words are **scattered in a zig-zag** over the page, not centred, each line in its own region so they never collide. Each spoken noun pops a **3D render on a light-grey square tile** (170–220 px, 4 px radius, scale 0.55 -> 1 with `back.out`, slow +-12 px float). By the last line the page is full, like wallpaper. A prop can leave the page on a verb ("drops off": the handset falls).
- **Pixel-mosaic wipe:** the paper has `clip-path: path(evenodd, ...)` - outer rectangle plus one square per revealed cell (24 x 14 grid); each cell opens at a threshold that sweeps right to left with random jitter, revealing the next scene underneath. Recompute the path string in the one `draw()`.
- **Halftone gradient scene:** `GradientBG` contours -> `Halftone.create(src, dst, {cell: 7})` (dark perforations, radius grows with luminance). Hero text small and white.
- **Iris -> orb -> iris:** the gradient layer is clipped by `circle(r at 50% 43%)`; r shrinks to ~190 px on black, where a CSS orb (radial white -> sky -> blue, flat edge) takes over and breathes with the narration level; later r grows from 190 to 1600 and opens the next scene. Text under the orb on black.
- **Soft mesh demo:** `GradientBG` mesh (dark navy -> blue -> sky), no glass bubbles. Show the spoken line as large plain type with one thin waveform instead.
- Then black: small centred type, the dictionary as plain rows, logo.
- Objects: generate neutral 3D renders on a light-grey background (`#e6e6e2`) in the film's palette (black, white, blue), 1:1, no text/logos; the set in `assets/objects/` (badge, headset, car, bag, tower, card, qr, doc, bull, chart, phone, handset) is reusable. Submit three or four at a time to an image service.

**Its best opening, the sentence fly-through.**
The first sequence of `examples/patterns/kinetic-collage-launch.html` is a depth fly-through, not a paged collage: every spoken word is huge type (168 px, entities 200 px in blue `#2252e0`) placed in 3D (`F=1000` focal length, camera speed `V=820` units per second, `cz = V * t`, so each word is at depth 0 exactly when it is spoken). Words appear as faint ghosts only about 1.5 s ahead, light up on their word time, and rush past the lens and fade; object cut-outs on light shape layers sit on the opposite side of their word and pass at the sides; soft sky blobs far behind give parallax; on "drops off" the whole world falls and the pixel mosaic opens onto the halftone scene. Edge-clamp word positions so none is cut by the frame. Keep the lockups big (hero 206 px, 80% of width) and hold them 3+ s.

### 8. Flat white
For case studies, numbers and anything that must feel calm. `#ffffff`, ink `#0b0d12`, one accent. No gradient, no edge glow, no specks. Big type, one object per frame, black logo. Examples: `launch-film`, `number-bars`, `number-grid`.

### 9. Flat near-black
For brand films, live calls and quote GIFs, and to match the smallest.ai site. `#000` to `#0a0a0a`, or dark grey `#1e1f22` with one lighter card. White type; colour only on the two sides of a conversation or on small dots. Texture comes from dust grains, never from haze. Examples: `agent-call-rings`, `dot-word-gif`, `hardest-sentence-cards`.

### 10. Editorial inserts (around a talking head)
Full-frame warm cream paper with large black type and one drawn or real object, cut in for the two or three ideas that need a picture, then straight back to the person. Captions in two weights, one size. Captions: `speaker-captions`.

### Diagram explainer (a recipe on top of style 1, 5 or 6)
- A concept told with one visual idea per sentence: stacked bars that add up (delay), a bolted-on block, a stack collapsing, signal flowing straight through, a state line updating. Every visual is drawn from the script's nouns and driven from the real audio times. See `examples/patterns/concept-explainer.html` and recipe 2.

## Brand gradient (for launch moments, or when they ask for the gradient)
Soft, grainy vertical gradients with a pale top band, plus the faint white wireframe globe mark:
- Blue: `#abc7fe` (top) → `#8babf5` → `#4572e4` → `#3163df` (body) → `#3d6ee3`.
- Red-orange: `#c9b7da` (top) → `#e18275` → `#f7541a` (body) → `#ee693f`.
- Orange: `#deccb5` (top) → `#e1c6a8` → `#e9a772` → `#eb8b49` (body).
Build: CSS linear-gradient(180deg …) + two large blurred blobs drifting slowly (seek-safe in draw()) + grain.png overlay at ~0.4. White Aeonik type on top. One gradient at a time: cross-fade from blue to red-orange for a "something broke" beat, never both at once. White logo on blue at the end.

## Choosing quickly

| The user says | Start from |
|---|---|
| "launch", "introducing", "announcement" | 8 (calm, one word), 1 or 7 (bigger) |
| "explain", "how it works", no data to show | 1 or 5 + diagram explainer |
| "quiz", "calm", "editorial", "white" | 2 |
| "call", "agent demo", "transcript" | 3 |
| "results", "benchmark", "show the output" | 4 |
| "our brand", "make it look like us" (Smallest) | 8, or 9 if dark |
| "our colours are…" and gives them | 5 |
| "short", "teaser", "quote" | 6 |
| "kinetic type", "objects on tiles", "collage" | 7 |
| "minimal", "case study", "clean", a customer's story | 8 |
| "dark", "premium", a real agent call, "like the website" | 9 |
| a person talking to camera | 10 |
| "retro", "funny", "like an old ad" | recipe 15 |
