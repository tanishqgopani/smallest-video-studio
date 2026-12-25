# smallest-video-studio

A Claude Code skill that makes Smallest AI videos end to end: idea, script, voice, animation, 4K export and caption. It carries the house taste, 18 recipes, working examples and the scripts behind them, so a new person gets a good first version instead of starting from zero.

## Install

```bash
git clone https://github.com/tanishqgopani/smallest-video-studio.git ~/.claude/skills/smallest-video-studio
```

Restart Claude Code. Update later with:

```bash
git -C ~/.claude/skills/smallest-video-studio pull
```

## Use

Ask in plain words, or start with `/smallest-video-studio`:

- "Make a 30 second launch film for Pulse keyword boosting, 16:9."
- "Record a real call between our agent and an angry customer and turn it into a video."
- "Animate these two numbers for a vertical post: 40 crore invested, 25 crore profit."
- "Here is a clip I like. Same motion, our brand."
- "Put captions on this podcast intro and make it feel premium."

It asks for what is missing, shows you words and a still, then builds, reviews its own work and exports.

**To get the best out of it:** give one idea per film, say where it will be posted, attach a reference if you have one, supply the real numbers and names, and react to stills ("bigger", "calmer", "keep v2 and change only the font").

## What you need

| | For |
|---|---|
| Claude Code, Node 22 or newer, `ffmpeg`, Python 3 | everything (`npx hyperframes` downloads itself) |
| `SMALLEST_API_KEY` | Lightning voices, Pulse transcripts, cloning, live agents |
| `ELEVENLABS_API_KEY` | narration, optional |
| Python packages below | data, tracking and footage scripts |
| macOS | only `placeholder_tts.sh` and `person_matte.swift` |
| After Effects | only if you want an editable project |

```bash
python3 -m venv ~/.venvs/films && ~/.venvs/films/bin/pip install numpy scipy pillow opencv-python-headless soundfile websockets requests
```

Give keys in chat when asked. The scripts read them from the environment and never save them. Silent graphics need no key.

## What is inside

| Path | |
|---|---|
| `SKILL.md` | rules, workflow, which recipe to use |
| `references/taste.md` | the taste: what gets approved, what gets sent back, and why |
| `references/` | recipes, styles, exact design values, audio, building, remaking a reference, known problems |
| `examples/` | films to start from; its README says which run as they are |
| `scripts/` | voice, transcripts, live calls, captions, tracking, dust, VHS, export, GIF |
| `remake-kit/` | a builder and a strict reviewer agent, up to three rounds |
| `assets/` | fonts, logos, gradient, halftone, grain, 3D tiles |

## Rules it keeps

Demos are the product's real output. No invented numbers or customers. No music unless asked. Voices are cloned only with consent. Staged parts are labelled.

## Rights

`assets/fonts` is Aeonik Pro, a commercial typeface licensed to Smallest: use it for Smallest work only and do not pass it on. The logos belong to Smallest. The pixel fonts in `examples/pixel-phone-voice-clone` (Press Start 2P, Silkscreen) are under the SIL Open Font License; the flags are from flag-icons (MIT).
