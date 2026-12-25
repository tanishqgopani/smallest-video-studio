# Remaking a reference, and building with agents

Use this when someone hands over a clip or a Figma frame ("make this in our brand", "copy this exactly"), or when a short polished shot is worth a builder and a strict reviewer.

**What to copy:** layout, order of events, sizes, motion, easing, timing. **What to replace:** colours, type, words, logo, characters, signature objects. If it is another company's film, someone who knows it should see the same craft, not the same brand.

## 1. Read the reference

```bash
bash scripts/sheet.sh ref.mp4 sheets/ 24       # every frame, 24 to a sheet
```
- Crop letterboxing, note the real frame rate, transcribe any voice.
- Write a map: for each beat the start and end frame, what enters, from where, how, how big, how long it holds, how it leaves. Measure positions in pixels from full-size frames; do not estimate them.
- Different length wanted? Keep the speed of the moves and stretch the holds.
- Text-only clips under 5 s: list every frame's words, position and scale. Most "it doesn't feel the same" notes come from a scale or a hold that is two frames off.

## 2. A Figma frame

It is the specification. Take the numbers from the design tool (context, variables, a screenshot), build a still, lay it over the screenshot, and only then animate. Do not improve it.

## 3. One still

Build the hardest frame, put it beside the reference, and look at both at full size. For a new look send it before going on.

## 4. Build and compare

```bash
bash scripts/sheet.sh --vs draft.mp4 ref.mp4 sheets/ 6      # ours left with a red border, reference right with blue
```
Fix in this order: layout, timing, easing, texture.

## 5. With agents

For a shot of 3-15 s that has to be excellent. It costs far more than building it yourself, so ask first unless they said "run the agents". For one film, a single reviewer at the end is enough.

1. Bake every input first, so that no agent needs a key: voice file, word times and loudness (`scripts/words_and_envelope.py`), fonts, images.
2. Write `SPEC.md` in the project: what it is, exact length, beats with times, look, the words allowed on screen, what to copy from which file, the rules (deterministic, no music, no reference brand), where the builder may write (`anim/` only). `examples/languages-cards/NOTES.md` shows how precise the beats should be.
3. Copy `remake-kit/compare.sh` to `tools/compare.sh`.
4. Run the Workflow tool with `scriptPath: remake-kit/build-review.workflow.js` and `args: {root, what, reference, checklist}`. The builder maps, makes a still, builds and compares; the reviewer looks at frames and approves at 8.5 or sends numbered fixes. Three rounds at most.
5. No Workflow tool? Do the same with two agents by hand: a builder, then a reviewer who gets the files but not the builder's opinion.

Long films: split into parts that start and end on the same frame, build each as its own composition, join with `examples/waveform-transcript/stitch.sh`.

## 3D product shots

three.js works in HyperFrames: render in the timeline's `onUpdate`, wait for the module and the fonts before building, `preserveDrawingBuffer: true`. Model the product from photographs, check it on a turntable against them, then animate. To copy a move, measure the pose in each reference frame, turn the poses into quaternions and interpolate smoothly. On white, lower the exposure, add a pale bounce light and a soft contact shadow on the ground (the one shadow that belongs there: it is the object's own).

## Moves worth reusing

- **Sound in, text out:** the product stays on screen as the converter; bars travel into one side, pieces leave the other and build the words.
- **Text to product:** the transcript recedes to pale grey and grows slightly; the product scales up from nothing in front of it.
- **Several languages:** three cards, centre in colour, sides grey, greetings in their own scripts.
