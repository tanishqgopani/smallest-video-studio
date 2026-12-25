# Examples

Start one with `scripts/new_project.sh <folder> <name>`; it copies the brand assets and lists the files you still have to supply.

**Runs as it is** (silent sample content; replace the words, data and footage):

| Name | Shape | What it is |
|---|---|---|
| `launch-film` | 16:9 | a feature launch told with one word that goes wrong and then right |
| `number-grid` | 9:16 | before and after of one number |
| `number-bars` | 9:16 | two amounts built from blocks |
| `agent-call-rings` | 16:9 | a two-sided call: two dust rings that move with the voices, live transcript, the agent's tool calls |
| `dot-word-gif` | 16:9 | 10 s quote GIF, "words • • • words" |
| `speaker-captions` | 16:9 | captions beside a speaker, with optional head tracking |
| `split-live-transcript` | 16:9 | fast speech left, its live transcript right |
| `logo-pen-outro` | 16:9 | a logo that draws itself |
| `languages-cards` | 16:9 | three cards that act out one spoken line (uses macOS system fonts for some scripts; elsewhere install Noto) |

**Built by its own script** (fill in `film.json`, put your takes in `takes/`, run `~/.venvs/films/bin/python build.py` in the project):

| Name | Shape | What it is |
|---|---|---|
| `hardest-sentence-cards` | 16:9 | sentences that trip text to speech, tricky words turning into chips as they are said |
| `pixel-phone-voice-clone` | 4:5 | voice cloning told on the screen of an illustrated candybar phone |

**Patterns: finished films to copy parts from** (in `patterns/`). They will not render: their audio, transcripts and photos are not included, and some still hold placeholders such as `@TOTAL@`. The people, the bank, the IDs and the amounts in them are invented. They are older than parts of `references/taste.md`; where they fade words in, tag a demo or use a small label, follow the taste file.

| Name | Take from it |
|---|---|
| `entities-launch` | masked word rises, poster rows, a dictionary card, launch-film pacing |
| `concept-explainer` | one diagram per sentence, `seg()` word timing, moving gradient |
| `call-with-live-transcript` | iOS call screen on a photographed phone, spoken digits folding into a written ID |
| `hand-phone-call` | hand-held phone plate, thin frame behind the phone, "0 of 5 resolved" open loop |
| `agent-circle-opening` | an opening where a caller joins a line and the call itself breaks |
| `voice-clone-quiz` | two voice columns lit by the speaking voice, white to black ending |
| `short-words-stt` | whole-call waveform, real speech-to-text results in a hairline grid |
| `kinetic-collage-launch`, `kinetic-collage-pipeline` | words flying past in depth, pixel-mosaic wipe, halftone, iris; the scripts show how one timeline file drives picture and sound |
| `scripts/` | `build_transcript.py` (fold spoken digits into written IDs), `enhance_footage.py` (steady a flickering phone clip), `hand_track.py` (fit a screen to a filmed hand) |
