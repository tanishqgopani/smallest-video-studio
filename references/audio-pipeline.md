# Audio pipeline

All Smallest endpoints use `Authorization: Bearer $SMALLEST_API_KEY`. Scripts in `../scripts/` wrap each step. Make one Python environment for them: `python3 -m venv ~/.venvs/films && ~/.venvs/films/bin/pip install numpy scipy pillow opencv-python-headless soundfile websockets requests`.

## Lightning TTS

`POST https://api.smallest.ai/waves/v1/tts` JSON `{text, voice_id, model, sample_rate:24000, speed, language, output_format:"wav"}`, header `Accept: audio/wav`.

- `model: lightning_v3.1_pro` for Pro voices (`kaitlyn`, `blake`, `meher`, `sophie`, `sam` …); `lightning_v3.1` for the standard pool. Voice and model must be paired. The model id `lightning_v3.1_pro_10_26` is the October 2026 build. The current voices, with language, accent and gender: `GET https://api.smallest.ai/waves/v1/lightning-v3.1-pro/get_voices`.
- Always trim: cut leading/trailing silence at −46 dB with 60 ms / 120 ms padding and 10/40 ms fades (`smallest_tts.py` does it).
- Roles that worked: narrator `meher`, agent `blake`, caller `kaitlyn`. Indian bank call: agent `jasleen`, `nila` or `parvathy`; customer `kishore`, `dinesh` or `mandar`. Audition three or four with the real line and let the person choose.
- Speed 0.93 gave deliberate, emotional reads for the clone quiz; 1.0 elsewhere.

## Voice cloning

`POST /waves/v1/voice-cloning` (multipart): `displayName`, `file` (5–15 s, < 5 MB), `model=lightning-v3.1-pro`, `language`, `accent`, `tags`. Send the file with an explicit type (`-F "file=@x.wav;type=audio/wav"`) or you get `Invalid file type`. The response `data.voiceId` is used as `voice_id` with model `lightning_v3.1_pro`.

**Consent:** only clone a speaker who agreed. The most convincing demo is a real person's own recording, with their consent. A cloned stock Lightning voice also works, but it sounds the same as the stock voice, so say so. Sanity check a clone without listening: compare median F0 and spectral centroid of original vs clone clips (autocorrelation pitch); they should sit in the same range.

## Pronunciation dictionaries

`POST /waves/v1/pronunciation-dicts` `{items:[{word, pronunciation}]}` → `id`; use `pronunciation_dicts:[id]` in the TTS body. The pronunciation is **plain words written as they sound**.

- Hyphenated respellings (`hun-day`, `en-vid-ee-uh`) were read literally and came out wrong.
- Concatenated plain words worked better (`shivawn`, `envidia`); for Hyundai the Indian reading `hyun dye` round-tripped as "Hyundai".
- Output is **non-deterministic**: one dictionary gave "Yandai", "Hyun Dai", "Hanyada" and "Hyundai" across takes. Generate 4–6 takes, run each through Pulse, keep a take where the entities transcribe cleanly (`smallest_stt.py --check`). Tell the user you validated by transcription only.
- Raw Lightning with no dictionary transcribed Hyundai, Nvidia and Siobhan correctly in tests — consider letting the model read hard names unaided and reserve the dictionary for genuinely hard words.

## Pulse STT

`POST /waves/v1/stt/?model=pulse&language=en&word_timestamps=true[&diarize=true]` with the raw bytes and the right `Content-Type`. Add `keywords=suite:2,NACH:2` to boost words it mishears (label the result). Send 16 kHz mono. Returns `transcription`, `words[{word,start,end,speaker}]`, `utterances[]`. Diarization worked cleanly for a two-speaker call (speaker 0 = agent, 1 = customer by who opens the call — label by reading the content).

Timing quirks (found by measuring against the audio): word **ends** are stretched through the following pause; some **starts** are early inside the customer's hesitations. `scripts/call_data.py` and `scripts/words_and_envelope.py` fix both. To fold spoken digits into a written ID, adapt `examples/patterns/scripts/build_transcript.py` (its rules are one sample call's). They use `silencedetect` (−40 dB, ≥0.25 s): snap a word start that lies inside a pause to the pause end; clamp an end that spans a pause to the pause start.

No Smallest key? `npx hyperframes transcribe file.wav --model medium.en --json` runs locally, but it has given wrong words on short clips and times up to 1 s off. Check it against the audio.

## ElevenLabs (narration only)

`scripts/elevenlabs_tts.py`. Cartesia works the same way if that is the key they have. Never present another vendor's audio as a Smallest model. Library voices need a paid plan via the API; the free plan returns 402. Premade voices work on free. Voice-settings guess for the house read: stability 0.5, similarity 0.75, style ~0.2, speaker boost on.

## No key available (placeholder narration and timings)

Only when the user has not supplied a voice key and cannot be reached. Label it a placeholder and offer to redo it with a key.

1. One text file per beat (a beat = one or two sentences) → `scripts/placeholder_tts.sh out_dir beat1.txt beat2.txt …` (macOS `say`, 24 kHz mono, trimmed). Check `volumedetect`.
2. Phrase boundaries: `ffmpeg -i clip.wav -af silencedetect=noise=-38dB:d=0.14 -f null -` → speech segments between the silences; each segment is a phrase in the script.
3. Word times inside a phrase: spread the words across the segment by character weight (`len(word)+1.5`). Good to ±0.1 s, enough for kinetic type. `examples/patterns/concept-explainer.html` has the `seg(clip, start, end, text)` helper.
4. Envelopes for the narrator waveform and signal visuals: `scripts/envelope.py clips… --out assets/data.js`.
5. When a key arrives, regenerate the clips with the same beat split, re-run steps 2–4, and update the `seg()` phrase boundaries and the `<audio>` durations; nothing else changes.

## Spectra and envelopes for visuals

`scripts/spectrum.py clip.wav … --out data.js --var NAME` → per clip `{dur, spec[frames][36], env[]}` at 30 fps, normalised across all clips so loudness is comparable. The composition interpolates between frames, so 60 fps rendering stays smooth.

## Phone-quality audio (for "works on bad lines" demos)

```
ffmpeg -i clean.wav -f lavfi -i "anoisesrc=color=pink:amplitude=0.012:sample_rate=24000" \
  -filter_complex "[0:a]highpass=f=300,lowpass=f=3400,acompressor=threshold=-24dB:ratio=3[v];[v][1:a]amix=inputs=2:duration=first:weights=1 0.5,aresample=8000" \
  -acodec pcm_mulaw -ar 8000 -ac 1 phone.wav
ffmpeg -i phone.wav -acodec pcm_s16le -ar 8000 phone_pcm.wav     # playable in the browser, still sounds narrowband
```
Send the mu-law file to Pulse; play the PCM copy in the film. Be honest on screen: the source is synthetic speech degraded to a phone line, not a real-world noise stress test.

## Syncing a call recording to a phone filmed on a desk

The phone's own mic is usually silent, so cross-correlation fails. Sync by the on-screen call timer: if the timer reads 00:00 at footage time `t0`, start the recording at `t0`. If the footage shows "connecting" for a couple of seconds first, keep that as a natural intro.

## Matching a voice from a recording

When someone says "the voice in this clip, but ours": cut 10-20 s of clean speech from the clip, generate the same sentence in every voice of the right gender and accent, and compare numbers, because you cannot hear: median pitch and its range, speaking rate, spectral centroid, first two or three formants. Shortlist three, generate several takes of each, and let the person pick. A gentle EQ match (two or three bands, 3 dB at most) closes the last gap. This finds the nearest stock voice; it is not a clone and needs no consent.

## Live agent calls

`scripts/live_call.py` creates an agent, runs a call and records each side in its own file on one clock, with `events.json` (interruptions, tool calls, hang-up). What matters if you change it:
- Send caller audio continuously, silence included, in real time. Gaps end the turn early.
- On `interruption`, throw away agent audio that has not been played yet, or it talks over the caller.
- Leave about 0.8 s after the agent stops before the next scripted line.
- Client-side tools let the agent look things up; answer them at once, or it stalls.

## Cleaning a talking-head voice

```bash
ffmpeg -i in.mp4 -vn -af "aresample=48000,highpass=f=75,afftdn=nr=14:nf=-32,equalizer=f=280:t=q:w=1.2:g=-2.5,equalizer=f=3400:t=q:w=1.4:g=2.5,deesser=i=0.35,acompressor=threshold=-22dB:ratio=3:attack=6:release=110:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000" -ac 1 voice.wav
```
With an RNNoise model file, `arnndn=m=model.rnnn:mix=0.92` instead of `afftdn` cleans more.

## Music under a voice (only when asked)

Bring the track to about -26 LUFS, duck it with the voice, finish at -14 to -16 LUFS:
```bash
ffmpeg -i film.mp4 -i music.wav -filter_complex "[0:a]asplit=2[v][k];[1:a]volume=-10dB,afade=t=in:d=0.4[m];[m][k]sidechaincompress=threshold=0.04:ratio=3:attack=25:release=350[d];[v][d]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-15:TP=-1:LRA=9,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k out.mp4
```
Set the `volume` from the track's measured loudness (`-af ebur128`). Use music the person is licensed to use, and say where it came from.

## Finished-mix check

Measure the file you send: overall loudness, each voice's loudness within 1 dB of the other, silences where planned (`silencedetect`), first word not clipped.
