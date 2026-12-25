#!/usr/bin/env python3
"""One voice clip -> a data file with word times (snapped to the real sound) and a 60 Hz loudness envelope, for compositions and for agents
that must not need an API key.
  words_and_envelope.py clip.wav clip.json(from smallest_stt.py) assets/note.js [--var NOTE]
Needs ffmpeg, numpy."""
import argparse, json, re, subprocess
import numpy as np
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("wav"); p.add_argument("words"); p.add_argument("out"); p.add_argument("--var", default="NOTE"); a = p.parse_args()
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a.wav, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
e = np.array([np.sqrt((x[i:i + 800] ** 2).mean()) for i in range(0, len(x) - 800, 800)]); e = np.minimum(1, (e / max(e.max(), 1e-6)) ** .75)
log = subprocess.run(["ffmpeg", "-i", a.wav, "-af", "silencedetect=noise=-40dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
gaps = list(zip(*[[float(v) for v in re.findall(k + r": ([\d.]+)", log)] for k in ("silence_start", "silence_end")]))
d = json.load(open(a.words)); W = []
for w in d["words"]:
    s, t = w["start"], w["end"]
    for g0, g1 in gaps:
        if g0 - .02 <= s < g1 - .03: s = g1 - .03          # a start inside a pause moves to the sound
        if s < g0 < t - .08: t = g0 + .04                  # an end stretched over a pause is cut back
    W.append([w["word"], round(s, 3), round(t, 3)])
open(a.out, "w").write(f"window.{a.var} = " + json.dumps({"text": d.get("transcription"), "duration": round(len(x) / 48000, 3), "words": W, "envHz": 60, "env": [round(float(v), 3) for v in e]}, ensure_ascii=False) + ";\n")
print(len(W), "words,", len(e), "envelope frames")
