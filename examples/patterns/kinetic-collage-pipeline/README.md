# One timeline file drives the picture and the sound

These are the scripts of one finished film, kept as a pattern: names like `b1` and paths like `vo/belle.wav` are that film's own. Copy the idea, not the numbers. They lived in the project's `tools/` folder and read files that are not included (`clipinfo.json`: length and words of each clip; `tools/index.tpl.html`: the composition with `@AUDIO@` and `@TOTAL@` in it).

1. `cut_voiceover.py` cuts one narration take into lines at measured silences and writes their durations and word times.
2. `timeline_template.py` (or `timeline_opening_demos.py`) stacks the lines with gaps and writes `assets/timeline.js`: starts, durations, words, cues.
3. `gen_audio_tags.py` writes one `<audio>` tag per clip into the composition template.
4. `mix_music_sfx.py` builds one ducked music and effects track from the same cues. Only when the person asked for music.

Change a line and rerun: nothing is timed by hand.
