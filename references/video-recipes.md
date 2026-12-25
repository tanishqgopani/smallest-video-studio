# Video recipes

What each kind of film needs, in the order it plays, with the corrections that shaped it. Times are seconds in the finished film. Example names are in `examples/` or `examples/patterns/` (finished films to copy parts from); start one with `scripts/new_project.sh`. `PY` below is the Python environment from the README: `PY=~/.venvs/films/bin/python`.

Contents: 1 launch film · 2 diagram explainer · 3 brand film · 4 live call · 5 phone call · 6 voice clone · 7 blind comparison · 8 hardest sentence · 9 live transcription · 10 number animation · 11 dot-word GIF · 12 speaker edit · 13 reference remake · 14 logo outro · 15 VHS finish · 16 screen replacement · 17 overlay · 18 illustrated scene

## 1. Launch film (30-50 s)

**Shape:** the problem in one sentence a user would recognise → "Introducing <product>, our <category>, now <what changed>" → the feature shown working → one supporting feature → "Start building with <product> today." → logo.

- Start from `launch-film`: runs as it is, 17 s, one word in the middle that goes wrong and then right. Bigger films to borrow scenes from: `entities-launch` (statements, poster rows, dictionary card) and `kinetic-collage-launch` (words flying past in depth, objects on tiles, mosaic wipe, halftone, iris).
- Let one thought leave completely before the next arrives. "Introducing X" lands as one block, not letter by letter, and holds 3 s or more.
- Show a failure as the call itself breaking (the line snaps, the caller goes), not as a red cross.
- The demo is the product's own audio with the line on screen as large plain type and one thin waveform. No glass card, no tag or voice label over it; credit the voice at the end.
- Do not talk over the demo.

## 2. Diagram explainer (30-60 s)

One visual idea per sentence, drawn from its nouns and verbs. `concept-explainer` is built this way:

| Sentence says | Picture |
|---|---|
| "an addition problem" | bars that start where the last one ended; a total spans them |
| "bolted on" | a block drops on top of the stack |
| "removes the stack" | the stack collapses into one word |
| "audio in, audio out" | a waveform that travels straight through |

Split the script into beats with one audio clip each. Fade the background before the logo.

## 3. Brand film (25-45 s)

Why the company exists. Few words, large, dark, close to silence.

- Lines typed one at a time in Aeonik on flat near-black. Behind them, brand dust: grains that gather into sound figures and answer the voice.
```bash
$PY scripts/dust.py voice.wav --cues 0,4.2,9.8 --out assets/dust.mp4 --still 31.0-32.4
```
- Two or three bursts of hard-cut archive photographs (6-10 pictures, 3-5 frames each) where the words need the world: people talking, telephones, crowds. Use public-domain or free-licence sources (Prelinger Archives, NASA, Library of Congress, StockSnap) and keep a list of them. Whole photographs only, no cut-out faces.
- One line gets real stillness: everything stops (`--still`).
- Keep the dust at about 60% so the type leads.
- Rejected on the way: a ring around the text, specks drifting like snow, a warm colour wash, cutting to music when nobody asked.
- Run `scripts/strobe_check.py` on the result.

## 4. Live call with a real agent (45-130 s)

A real agent on a real call, or two agents against each other. This is the strongest proof, so nothing in it may be faked.

**Make the call**
1. Write `agent.json` (prompt, voice, tools) and create the agent: `scripts/live_call.py create`. The format is explained at the top of the script.
2. Caller is a person, a scripted voice (`scripted`: pre-recorded Lightning lines played when the agent stops) or a second agent (`pair`).
3. Decide **before** running which take will be shown ("the third of five", "the first that finishes") and say so in the post. Never keep running until the result flatters.
4. Listen for these: audio that keeps playing after an interruption (the script drops it), long silences, and an agent that refuses instead of arguing.

**Write the situation**
- Give the agent facts it can look up (tools that return the case file, the photos, the price list) and a goal. Its best moments are when it answers a push with evidence.
- The other side pushes back like a real person. One interruption, one "wait, what?".
- Do not trim the call to a highlight reel unless asked: "remove dead silence" means the silences.

**Show it**: `agent-call-rings`
```bash
$PY scripts/call_data.py --side "Ava=take/agent.wav" --side "Daniel=take/caller.wav" --events take/events.json --offset 3 --out assets/data.js
```
(`pair` calls write `a.wav` and `b.wav`.) Two dust rings (empty inside, no text in them), one transcript in time order that scrolls and fades at the top, tool calls as one quiet line. Under each name say what it is: live agent, scripted caller. A question over the first seconds works better than a title.

## 5. Phone call on a phone (45-120 s)

- `hand-phone-call`: a photographed hand holds the phone, a thin white frame runs behind it, light type. `call-with-live-transcript`: phone on a dark desk, transcript card beside it.
- **Plate:** generate at the model's highest quality and 4K from a real reference photo, with a flat screen, **green** for `hand_plate.py` (over a blue-sky background), **blue** for `phone_quad.py` (image models garble interface text). Default quality looks like stock. Pick the take whose hand looks real.
- **Screen:** draw the iOS call screen in HTML with its status bar and warp it on with `matrix3d`: `scripts/hand_plate.py` for a hand, `scripts/phone_quad.py` for a phone lying flat.
- **The hand stays a still photograph.** AI video of the hand looked wrong. Cut the hand out and let the background gradient move behind it. (The pattern film still plays a hand video: use `photo_keyed.png` in its place.)
- The phone sits on the centre line. Left column transcript, right column details, same top and bottom, nothing touching the frame.
- **Open loop:** a question over the running call, then "Resolved 0 of 5" with the five items listed. Each closes on the exact line that fixes it. A money counter and a call clock were both rejected as pointless.
- Transcript: words on the spoken time; IDs and amounts arrive digit by digit, then fold into the written form. Highlight in black weight or deep navy, never pale blue on sky.
- Indian call: Indian names, Indian voices, "Haan, one sec", ₹ with Indian grouping. "NACH" (the automatic debit mandate) is the word most often misheard; make six takes.

## 6. Voice clone (20-40 s)

- `pixel-phone-voice-clone` (4:5): everything happens on the little screen: claim typed → original records → cloning → the clone talks → sign-off. State the true sample length.
- `voice-clone-quiz`: two columns, the speaking voice lights up, the reveal is a sentence.
- Clone only someone who agreed, or a stock Lightning voice, and say which. Never clone a voice from another vendor's library. A clone of a stock voice sounds the same as the stock voice, so a real person's recording is the better demo.

## 7. Blind comparison ("which sounds more natural?")

No house look exists for this. Ask for a reference post, or draw the picture from the film's own subject; avoid cassettes, player cards with stock faces, score boards and karaoke type. The **structure** that went through:

1. Start directly with audio. No intro.
2. Voice A, B, C: the same script, the same loudness, about 12 s each, a plain letter on screen. Do not reorder clips to help anyone.
3. The frame half-fades behind one centred pause icon: "Comment which sounds more natural."
4. 2-3 s of silence. Then "Revealing in 3, 2, 1", each digit changing on its spoken number, 1 s apart.
5. Full model names. Then the logo.

The narrator is not one of the contestants and is slightly quieter than them; measure both in the finished mix. No faces beside voices. Every clip is labelled truthfully, and the order of play is not changed after hearing the result.

## 8. Hardest sentence (25-45 s)

`hardest-sentence-cards`. Opens on the first demo. The top of the card is what was typed; tricky words turn into white chips as they are said; the panel below names the trap in one line. Ends on a dare: "Write a sentence Lightning can't say."

- Use sentences that stack traps: heteronyms, "Dr. St. James lives on St. James St.", six awkward names, Hinglish. A single trap or a price reads as easy.
- Transcribe every take and show only takes that were read correctly, but do not claim it never fails. Weak spots seen so far: 911 and 9-11, phone area codes, "Lt. Col.", "Apt.", fractions, some Irish and Welsh names.
- No second transcript layer ("Lightning said…"); it repeats what they hear.

## 9. Live transcription (15-60 s)

- `split-live-transcript`: the speaker fills the left half, the transcript fills the right half (#131313) about twelve lines at a time. It is the speed that sells it, so nothing else moves.
- `short-words-stt`: a rambling answer that ends on one tiny word, then six real results, then the same clip at phone quality.
- Show real output with its real times, mistakes included. Footage must be yours to use: no film clips, sport or songs without a licence. Never print song lyrics.
- If you compare engines, use the same file, the same settings policy and a reference text checked by a person; keep that text with the project.
- Label boosting: "keyword boosting on".

## 10. Number animation (5-10 s)

One idea. `number-bars`: two amounts side by side; blocks land, the number counts above, the label sits below the line. `number-grid`: before and after of one measure; the same grid recolours and fills, so 260 is 260, not 40 + 260. No title, no footnote, no circle behind it, the baseline ends inside the frame. If a bare number would mean nothing, use one short lead-in line ("Last quarter we answered") as part of the sentence. End on the logo.

- Two amounts that do not add up stand side by side. Before and after of the same thing share one shape.
- Start with something already on screen at frame 0, and hold the last state for 2 s.
- For ranked bars or lines keep every label the viewer needs on screen throughout; highlight in place instead of zooming in.

## 11. Dot-word GIF (8-10 s)

`dot-word-gif`. Left words, a row of dots, right words. The dots cross to the next line and settle in an even row. First line says what it is, one fact per line, logo last.
```bash
bash scripts/gif.sh film.mp4 out.gif 1200 25 64
```
No grain, no gradients: they triple the file.

## 12. Speaker edit: podcast intro, talking head (15-60 s)

**Cold open for a podcast**
1. Transcribe the episode. Pick 4-8 lines that raise a question or disagree with each other. Order by tension, not by time. Show the list first.
2. Cut on breaths; no line shorter than its thought. Hold the last line a beat longer.
3. Captions (`speaker-captions`): Aeonik Regular and Medium or Bold, one size (about 88 px at 1920), white, line height .955, no shadow. One anchor per camera angle, beside the speaker, clear of face and hands. Words land when spoken, with a 0.1 s fade at most. Check word times against loudness: speech-to-text can run up to 0.35 s early.
4. On a wide shot of two people, smaller type beside the speaker's head that follows it slowly.
5. A soft lens-flare flash only where the topic really changes. No snap zooms, whips, colour cards, clicks or b-roll. These were tried and sent back.
6. Offer a version with no name titles.

**Editable project:** if the editor uses After Effects, build the project with ExtendScript: one layer per caption, named, with footage linked. If they already have a project, back it up and add to it; never rebuild over it. See gotchas.

**Social talking head**
- `scripts/tighten_pauses.py` first. Clean the voice (chain in audio-pipeline.md).
- Captions as whole thoughts, split into two centred groups, moved off the face. Full-screen inserts on warm cream paper with large type for the two or three ideas that need a picture.
- Interface shots are the real product, redrawn or captured, never a generic panel.

## 13. Reference remake

Read [reference-remake-agents.md](reference-remake-agents.md). In short: map every frame, one still, build, compare side by side, fix. For a text-only clip of a few seconds, match it to the frame: list each frame's words, position and scale, rebuild, then diff your sheet against theirs.

## 14. Logo outro (3-4 s)

`logo-pen-outro`. The exact filled shape is uncovered by a mask made of pen strokes, in the order a hand would write it, each stroke starting before the last one ends. Use the official vector; never redraw a logo by eye. Deliver a black version and a transparent one. For another company's mark, make sure the person may use it.

## 15. VHS finish: 90s advert, parody

`scripts/vhs_look.py in.mp4 out.mp4`. Shoot or generate it 4:3-framed and slightly too bright, use extruded block titles and a cheerful announcer, then degrade the finished cut once. The joke is the sincerity of the advert; the last 3 seconds are the clean, modern product. Original characters and brands only.

## 16. Screen replacement

```bash
$PY scripts/screen_replace.py track plate.mp4 track.json            # look at track_check.jpg
$PY scripts/screen_replace.py composite plate.mp4 track.json screen.mp4 out.mp4 --loop
```
The plate needs a lit screen in a dark bezel, fingers off the glass. Match the plate's softness and grain (the script does both). For a loop, choose a plate that starts and ends in nearly the same pose.

## 17. Overlay: callouts, lower thirds, green screen

Solid colours only, no shadows. Render as described under "Alpha" in [hyperframes-build.md](hyperframes-build.md): ProRes 4444 with transparency, or on green in ProRes, never H.264. Leave 1 s of empty frame before and after so an editor can trim.

## 18. Illustrated scene

Flat editorial figures and rooms drawn in code (canvas or SVG), so every part can move. If the scene must match a mock-up exactly, cut the mock-up into layers instead. Pasted-in generated images look pasted in.

Give the reviewer this list, because these are the usual faults: arms like tubes or humps, uneven back, long neck, wedge jaw, lines crossing a face, hands with no thumb, feet floating above the floor, objects bigger than people, everything frozen but one thing, items too large for the frame.

## Case studies

Flat white background, no side gradients, glows or specks. The customer's colours and type if they have them. One claim per screen, each from the customer.
When a product turns one thing into another, keep it on screen as the converter: sound visibly goes in one side, words come out of the other.
