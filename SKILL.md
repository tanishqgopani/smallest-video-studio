---
name: smallest-video-studio
description: Make Smallest AI videos and motion graphics end to end, from idea and script to voice, animation, 4K export and social caption, in the house taste. Covers launch and brand films, explainers, real voice-agent calls with a live transcript (agent vs caller, agent vs agent), voice-clone and voice-comparison videos, speech-to-text demos, split-screen live transcription, chart and number animations, quote GIFs, podcast intros and talking-head captions, logo outros, reference remakes ("copy this video exactly"), 90s/VHS ad looks, putting a video on a phone screen, and green-screen or transparent overlays. Use it whenever someone asks for a video, animation, motion graphic, GIF, reel, teaser, intro, outro, demo film or video caption for Smallest AI, Lightning, Pulse, Atoms, Electron, Hydra or voice agents, hands over a reference clip or a Figma frame to animate, or says "make this look like our videos", even if they never say "skill" or "studio". Use it instead of smallest-ai-animation.
---

# Smallest AI video studio

A film studio in a folder: the taste, the recipes, working examples and the scripts behind them. The look is a choice for each film; the taste is constant.

**Read [references/taste.md](references/taste.md) before you choose a look, and run its 60-second check before you show anything.** It is the part that most decides whether the work is accepted.

The products: **Lightning** turns text into speech, **Pulse** turns speech into text, **Atoms** is the platform for voice agents (say "voice agents" in public), **Electron** is the language model behind them, **Hydra** is speech to speech.

## Six rules that are never traded away

1. **Never fake a demo.** Audio or text that stands for Lightning, Pulse or a voice agent comes from that product, mistakes included. Other voices (ElevenLabs, Cartesia) narrate only. If a key is rejected, stop and ask for a new one.
2. **No invented claims.** No benchmark, latency, language count, customer or "trained on" unless the person said it or the docs do. List what they must verify.
3. **Time everything from the real audio,** never by eye.
4. **Clean frames.** No shadows or glows on text or devices, no capsule labels, tracked capitals, underlines or game-show styling.
5. **No music or sound effects unless asked.**
6. **One independent review before anything is shown.** Hand a reviewer agent the frames, the brief and taste.md, without your opinion. Fix its list, then deliver.

## Workflow

**1. Intake.** Ask in one message, and only what the request leaves open:
- The idea, the length and where it will be posted (X 16:9, feed 4:5 or 1080x1350, reels and shorts 9:16). If they hand over footage, keep its shape.
- The look: offer two or three fitting styles from [references/styles.md](references/styles.md), one line each. If there is a reference clip or a Figma frame, that settles it; read [references/reference-remake-agents.md](references/reference-remake-agents.md).
- Keys, saying what each unlocks: `SMALLEST_API_KEY` for Lightning, Pulse, cloning and agents; `ELEVENLABS_API_KEY` for narration only. A silent graphic needs neither.

If they asked for speed or gave a full brief, skip the questions, state your assumptions in a line and build.

**2. Words.** Hook, script split into beats with a picture for each, closing line. Get a yes before building, unless the script is theirs. Mark missing facts as `[placeholders]`.

**3. Sound.** Generate several takes, transcribe each with Pulse, keep one where every word came back right, then get word times ([references/audio-pipeline.md](references/audio-pipeline.md)). You cannot hear it: say what you checked by transcript and ask them to listen for tone.

**4. One still.** Build the hardest frame first and look at it at full size. Send it if the look is new.

**5. Build.** Pick the nearest example and start a project:
```bash
bash scripts/new_project.sh <folder> <example>     # scripts/ is in this skill folder; no arguments lists the examples
```
[examples/README.md](examples/README.md) says which run as they are and which (`examples/patterns/`) are finished films to copy parts from. Building notes: [references/hyperframes-build.md](references/hyperframes-build.md). Keep films in the person's own folder, never inside this skill.

**6. Check.** `npx hyperframes check` (it cannot see text drawn on a canvas), full-size stills at every beat plus the first and last frame, `scripts/sheet.sh` on the render, then the reviewer. If its fixes change the look, have it look once more. Search [references/gotchas.md](references/gotchas.md) when something looks wrong.

**7. Deliver.** `bash scripts/export.sh <project> <out_base>` writes a 4K file for upload and a small one for chat, in the film's own shape. One heavy render at a time. Say what you verified, what is staged and which claims they must check. Then offer the caption.

## Which recipe

Storyboards, timings and corrections for each are in [references/video-recipes.md](references/video-recipes.md).

| They want | Recipe | Start from |
|---|---|---|
| A product or feature launch | 1 launch film | `launch-film`; scenes from `entities-launch`, `kinetic-collage-launch` |
| A concept made clear | 2 diagram explainer | `concept-explainer` |
| "Why we exist", few words, mood | 3 brand film | `scripts/dust.py` + large type |
| A real agent on a real call, or two agents | 4 live call | `agent-call-rings` + `scripts/live_call.py` |
| A recorded call shown on a phone | 5 phone call | `hand-phone-call`, `call-with-live-transcript` |
| Voice cloning | 6 voice clone | `pixel-phone-voice-clone`, `voice-clone-quiz` |
| "Can you tell which one?" | 7 blind comparison | the recipe (no fixed look) |
| Hard sentences, a dare to comment | 8 hardest sentence | `hardest-sentence-cards` |
| Speech to text on fast or messy speech | 9 live transcription | `split-live-transcript`, `short-words-stt` |
| A number, a chart, a result | 10 number animation | `number-bars`, `number-grid` |
| A GIF for a quote post | 11 dot-word GIF | `dot-word-gif`, `scripts/gif.sh` |
| A podcast intro, captions on a person | 12 speaker edit | `speaker-captions` |
| "Copy this video, our brand" | 13 reference remake | `remake-kit/` |
| A logo sting | 14 logo outro | `logo-pen-outro` |
| An old TV or parody ad look | 15 VHS finish | `scripts/vhs_look.py` |
| A video on a phone in someone's hand | 16 screen replacement | `scripts/screen_replace.py` |
| Text or callouts to lay over an edit | 17 overlay | "Alpha" in hyperframes-build.md |
| Drawn characters or scenes | 18 illustrated scene | the recipe's reviewer list |

Nothing fits? Take the taste and the workflow, invent the picture, and show a still first.

## Captions for the post

First line: one clear statement or question, no "In this video". Then the concrete problem or what to listen for, then one line of call to action. No hype words, no emoji strings. Do not reveal the result or the model names unless asked; put the product link in the first reply. Offer a shorter X version. Write "banking and finance" in full. If the `smallest-copy-style-guide` skill is installed, use it.

## Keys and privacy

Keys arrive in chat. Pass them inline as environment variables for one command; never write them to a file, a script, a log or a composition, and never print them. Send each key only to its own service. Do not commit a customer's audio, names or figures to a repository.

## What is here

- `references/`: `taste.md`, `styles.md` (looks and colours), `design-system.md` (type, colour and layout values), `video-recipes.md`, `audio-pipeline.md`, `hyperframes-build.md`, `reference-remake-agents.md`, `gotchas.md`, `inspiration.md`.
- `scripts/`: each file explains itself in its first lines. Run the Python ones with `~/.venvs/films/bin/python`; if that is missing, create it:
  `python3 -m venv ~/.venvs/films && ~/.venvs/films/bin/pip install numpy scipy pillow opencv-python-headless soundfile websockets requests`.
  Voice and text: `smallest_tts.py`, `smallest_stt.py`, `clone_voice.py`, `elevenlabs_tts.py`, `placeholder_tts.sh`, `live_call.py`. Data for films: `call_data.py`, `words_and_envelope.py`, `envelope.py`, `spectrum.py`. Footage: `tighten_pauses.py`, `screen_replace.py`, `hand_plate.py`, `phone_quad.py`, `person_matte.swift`, `vhs_look.py`, `dust.py`. Delivery: `new_project.sh`, `sheet.sh`, `stitch.sh`, `strobe_check.py`, `export.sh`, `gif.sh`.
- `assets/`: Aeonik Pro (licensed to Smallest, internal use), logos, grain, `gradient-bg.js`, `halftone.js`, neutral 3D object tiles.
- `remake-kit/`: the builder and reviewer agent loop with its comparison script.

Learned something the hard way? Add it to `references/gotchas.md`, or to `taste.md` if it is a judgement.
