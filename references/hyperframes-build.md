# Building and rendering with HyperFrames

HyperFrames (`npx hyperframes`, Node 22 or newer) renders an HTML page to video by stepping one paused timeline. If its own skills are missing, `npx hyperframes skills update` installs them; `hyperframes` holds the rules and `hyperframes-registry` has ready-made blocks. This file is the short list of what mattered on these videos.

## Project setup

```bash
bash <skill>/scripts/new_project.sh ~/films/my-film number-bars
```
That is all a project needs: `index.html` and `assets/`. One composition per project; keep older iterations out of the project root (two root `index*.html` files raise `multiple_root_compositions` and can double the audio). Move old versions to `_old/`.

Root: `<div id="root" data-composition-id="main" data-start="0" data-duration="N" data-width="1920" data-height="1080">`. Register one paused GSAP timeline at `window.__timelines["main"]`. Building inside `document.fonts.ready.then(build)` is fine (needed so word widths and block heights are measured with Aeonik loaded). Do **not** use `requestAnimationFrame` (lint error).

## Time everything from audio

- `<audio id="…" src="…" data-start="T" data-duration="D" data-track-index="n" data-volume="1">` — every audio needs a unique id. Cut one recording into segments with `data-media-start` when demos must be inserted between lines; cut at the **middle of real silences** (`silencedetect`), not at transcript times (a cut at a transcript end clipped the last word of a line once).
- Keep a `STARTS`/`NS` table in the script that matches the audio tags; derive beat times from `start + wordStart`.
- Drive anything continuous (shader time, waveforms, timers, handheld camera, marquees) from one tween on a proxy object whose `onUpdate` calls `draw()` — it re-runs on every seek, so renders are deterministic.

The examples load GSAP from a public CDN, so checks and renders need the internet. Offline, save the file in `assets/` and change the `<script src>`.

## Lint and runtime gotchas

- Never tween `visibility`/`autoAlpha` on a `.clip`; animate a child. Don't mix a CSS initial `transform` with a GSAP tween on the same property — use `fromTo`.
- A security hook rejected files containing `innerHTML`. Build DOM with `createElement`/`textContent`/`append` (helper `mk(cls,text,tag)` in the examples). Remember `mk` defaults to `<span>` — block-level labels and text blocks need `"div"` or they flow inline.
- **`check` cannot see text drawn on a canvas.** It passes such a film with "0 text checks". Read the stills at full size.
- "7 HyperFrames skills out of date" after a command is only a notice.
- `check` reports layout "content_overlap" for words hidden inside reveal masks and for intentionally stacked beats; judge by snapshots. Real contrast failures on dim labels are worth fixing (raise opacity).
- Animating `width`/`height` of inline words to fold them together works (`overflow:hidden` + explicit px widths measured at build); set `vertical-align:top` on inline-block words or baselines jump while `overflow:hidden` is on.

## Commands

```
npx hyperframes check
npx hyperframes snapshot --at 2.5,8,14.2          # PNGs and a contact sheet (look at it)
npx hyperframes render -o draft.mp4 --quality draft  # quick look
bash <skill>/scripts/export.sh . ../my-film 30        # 4K file for upload + small share copy
```
If a project pins a version, keep it. Built and tested with 0.8.211. Snapshots may land in `.hyperframes/artifacts/snapshots/`; the command prints the path.

Audio checks on the render: `ffmpeg -i out.mp4 -af silencedetect=noise=-45dB:d=0.4 -f null -` — speech should start where planned and pauses should be the planned ones. A render prints "Audio lowered by x dB to stay under −1 dBTP" — normal.

## Alpha: transparency and green screen

```bash
npx hyperframes render -o callouts.mov --format mov --quality high      # ProRes 4444 with alpha; leave html, body and #root without a background
```
For a green screen set `#root` to `#00ff00` and render the same `.mov`. Never re-encode it to H.264: 4:2:0 colour leaves blocky green edges on white text. Solid colours only, no shadows or half-transparent white. Offer the transparent file too; most editors prefer it.

## Sizes

Author at 1920x1080, 1080x1920, 1080x1350 or 1080x1080. `export.sh` reads the shape and renders 16:9, 9:16 and 1:1 at 4K. A 4:5 film has no 4K preset and renders at its own size: author it at 2160x2700 if it must be 4K. Canvas drawings need their backing size doubled to stay sharp at 4K.

## Footage enhancement (real phone clips)

`examples/patterns/scripts/enhance_footage.py in.mp4 out.mp4 <seconds> <hold_frames>` was written for one clip: set the crop boxes at the top to your background and your screen first. What it does:
- Phone auto-exposure swings when the screen dims; that was the "flicker". Fix = per-frame **scalar** brightness lock for background and screen regions (median target), then temporal denoise (`hqdn3d=6:5:9:7`), a cooler grade (`colorchannelmixer` to pull the orange cast, curves keeping highlights, `unsharp`, vignette).
- Do **not** match per-channel gains on the screen: its red channel is near zero, so white text turned teal.
- When the phone dims its backlight for a few seconds, no gain brings the colour back: hold the last good screen through those frames with a soft blend (weight from a dilated `gain > 1.06` mask). The on-screen timer pausing 2–3 s is acceptable.
- Output constant 30 fps with dense keyframes (`-g 30`) for seeking.
- The screen text can be verified against the audio by the on-screen timer (see audio-pipeline).

## Photoreal phone from a generated photo

1. Generate a top-down flat-lay with a **blank blue** screen (no text/icons — image models garble UI text), phone on the left third, empty dark desk on the right for the transcript. Upscale it if it is under 2K: a 1344 px still is too soft at 1080p.
2. `scripts/phone_quad.py phone.png --design 385 737 --stage-height 1080 --left -5` → `matrix3d(...)` for the UI layer.
3. Build the real iOS call UI in HTML inside that layer (status bar 9:41, island + orange mic dot, signal/wifi/battery, timer under bold name, 3×2 glass buttons: Speaker FaceTime Mute / More End(red) Keypad). Use the proportions from a real screenshot, not memory.
4. Black bezel ring + inner shadow + a diagonal glass reflection; grain **below** the screen layer; same handheld transform on photo and screen.
5. Timer counts from the sync point; "calling…" before; "Call Ended" at the end.
