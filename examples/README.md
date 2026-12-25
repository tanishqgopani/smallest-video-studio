# Examples

Start one with `scripts/new_project.sh <folder> <name>`; it copies the brand assets and lists the files you still have to supply.

**Runs as it is** (fictional or silent sample content; replace the words, data and footage):

| Name | Shape | What it is |
|---|---|---|
| `agent-call-rings` | 16:9 | a real two-sided call: two dust rings that move with the voices, live transcript, the agent's tool calls |
| `number-bars` | 9:16 | two numbers built from blocks |
| `dot-word-gif` | 16:9 | 10 s quote GIF, "words • • • words" |
| `speaker-captions` | 16:9 | captions beside a speaker, with optional head tracking |
| `split-live-transcript` | 16:9 | fast speech left, its live transcript right |
| `logo-pen-outro` | 16:9 | a logo that draws itself |
| `languages-cards` | 16:9 | three cards that act out one spoken line |

**Built by its own script** (fill in `film.json`, put your takes in `takes/`, run `python3 build.py` in the project):

| Name | Shape | What it is |
|---|---|---|
| `hardest-sentence-cards` | 16:9 | sentences that trip text to speech, tricky words turning into chips as they are said |
| `pixel-phone-voice-clone` | 4:5 | voice cloning told on the screen of an illustrated candybar phone |

**Patterns to read and copy from** (finished films whose audio, transcripts or photos are not included; they will not render until you supply them):

| Name | Take from it |
|---|---|
| `entities-launch` | masked word rises, poster rows, a dictionary card, launch-film pacing |
| `concept-explainer` | one diagram per sentence, `seg()` word timing, moving gradient |
| `call-with-live-transcript` | iOS call screen on a photographed phone, spoken digits folding into a written ID |
| `hand-phone-call` | hand-held phone plate, thin frame behind the phone, "0 of 5 resolved" open loop |
| `counter-reveal-call`, `agent-circle-opening`, `periwinkle-circle-opening` | openings built around one glowing voice and its spectrum |
| `voice-clone-quiz` | two voice columns lit by the speaking voice, white to black ending |
| `short-words-stt` | whole-call waveform, real speech-to-text results in a hairline grid |
| `kinetic-collage-launch`, `kinetic-collage-pipeline` | words flying past in depth, pixel-mosaic wipe, halftone, iris; the scripts show how one timeline file drives picture and sound |
| `waveform-transcript` | waveform + transcript scene, 3D planet orb (`planet.js`), `stitch.sh` to join parts built separately |
