# Gotchas

Each of these cost real time. Search for the symptom.

## Working

- A reference sampled every 2 s hides the transitions and the typing. Make 24 fps sheets (`scripts/sheet.sh`).
- Judge motion from stills at least 3 s apart, and transitions from every frame. One still tells you neither.
- A reviewer agent works best with image paths, the brief and exact questions. If you give it your opinion it agrees with you.
- After a change of direction, rebuild the look first and the details last.
- One heavy render at a time. Three After Effects or 4K renders in parallel can take the machine down.
- Write new outputs under new names. Keep old `index.html` files outside the project: two root compositions fail the check and can double the audio.

## Sound and timing

- **Pulse word ends stretch over the following pause, and some starts are early**, by up to 0.35 s after a breath. Snap to the measured sound (`words_and_envelope.py`, `call_data.py`, `build_transcript.py` do).
- Send speech to Pulse as 16 kHz mono. 48 kHz files have made it repeat itself. `smallest_stt.py` converts.
- Its segment-final words can be missing from the word list on some models; compare the list with the full text.
- Whisper-style local transcription gave wrong words and times on short synthetic clips. Use Pulse, or `silencedetect` for phrases and character weight for words.
- Cut at the middle of a measured silence, not at a transcript time, or a last syllable goes.
- A trim chain with `areverse` produced silent files. Check `volumedetect` after every trim.
- The same line generated twice is read differently. Take 4-6, transcribe, keep a clean one.
- Loudness-normalising each clip still left the narrator 2.5 dB above the others. Measure in the finished mix.
- The clone endpoint needs `-F "file=@x.wav;type=audio/wav"`.
- `unauthorized` means the key was rotated: ask for a new one.
- ElevenLabs free plan: library voices and the music API return 402; premade voices and sound generation work.
- Changing one spoken name shifts everything after it. Match words, not indices.
- Say "less than half a second", not a made-up number, about a clip you measured roughly.

## HyperFrames

- `draw()` called only from the first tween's `onUpdate` runs before later tweens have moved on a jump. Drive everything from one time tween, or add `tl.eventCallback("onUpdate", draw)`.
- Do not write the same property from GSAP and from `draw()`.
- A tweened plain-object property named `snap` is read as GSAP's snapping option and does nothing.
- HyperFrames owns `.clip` visibility through `data-start` and `data-duration`. Setting it yourself is ignored; every scene shows at once.
- `set opacity:1` on a parent whose child fades in later shows the child, hides it, then fades it.
- Frame 0 is the thumbnail. Have something on it.
- `offsetTop` counts from the nearest positioned ancestor. Adding a parent's offset to a child's when neither parent is positioned counts it twice, and a scrolling list flies off the screen.
- Two root compositions: keep templates in a subfolder (`build/`).
- `check` reports overlaps for words hidden in masks and for a transparent canvas over text. Look at the stills, then ignore or mark them with `data-layout-allow-occlusion`. Contrast warnings are usually right.
- Measure widths and heights after fonts load and in the final state, then apply the starting state.
- `mk()` in the older examples makes a `<span>`; labels and blocks need a `<div>`.
- Words that animate their width need `overflow: hidden` and `vertical-align: top`.
- Some setups block files that contain `innerHTML`. Build with `createElement` and `textContent`.
- Random layouts are seeded, and checked with the real words: one long word changes the page.
- Do not upgrade HyperFrames in the middle of a film.

## Picture

- **The logo looks tiny** because `logo.png` has wide empty margins. Use `logo_white_tight.png` on dark and `logo_black.png` on light.
- Grain over white makes it grey; grain over a phone screen makes it a print.
- White at 75% intensity in the light gradient keeps the paper white; at 90% the whole frame turns the brand colour.
- Fade a gradient out before the logo.
- `hue-rotate` on blue drifts to violet beyond about 12 degrees.
- Check text against the brightest and the darkest part of whatever moves behind it.
- A number that sits where blocks are falling cannot be read. Park it at its final height.
- A font swap changes widths and hierarchy: re-fit sizes and line breaks, keep the timing.
- System fonts for other scripts must be declared with `@font-face local()`; check each greeting for empty boxes.
- Image models: ask for the highest quality and 4K. Submit three or four at a time.
- Background removers make a backlit hand half transparent. Key it from a green screen, or cut it by difference against the clean background.

## Phones and footage

- A flat rotated rectangle never fits a photographed screen: use the homography scripts.
- A light line around the glass: grow the key a few pixels and put a dark backing under it, traced from the hole itself.
- A phone screen without a status bar looks fake.
- Phone exposure pumps when its screen dims. Lock brightness with one scalar per frame; per-channel gains tint white text.
- Talking-head takes from phones have a variable frame rate. Convert to constant 30 fps before cutting.

## Export

- White text on green in H.264 gets green, blocky edges. Use ProRes 4444.
- On green, use solid colours. Semi-transparent white keys out.
- Check the file you send: size, duration, frame count, that it has sound (or has none), and one still.
- Chat apps recompress big files: send the share copy there and the 4K file for upload.
- Some ffmpeg builds have no `drawtext`. Make labels in the composition or with PIL.
- Stitching parts: trim each to an exact frame count or the voice drifts.

## After Effects hand-off (optional, macOS)

- Run scripts with `osascript -e 'tell application "Adobe After Effects 2026" to DoScriptFile "/path/build.jsx"'` (use the installed version's name). `open -a … -r script` opens the app and does nothing.
- `"text" + someArray` in ExtendScript opens a dialog that blocks everything. Use `.toString()`.
- Suppress dialogs (`app.beginSuppressDialogs()`), save under a new name, and collect footage beside the project so it opens elsewhere.
- Text layers use the PostScript font name (`AeonikPro-Regular`).
- If the person has edited the project, open theirs, back it up and change only what was asked.
