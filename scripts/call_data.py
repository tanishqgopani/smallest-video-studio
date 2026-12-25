#!/usr/bin/env python3
"""Turn a recorded two-sided call into the data file the transcript films read (window.CALL).

  call_data.py --side "Ava=out/take1/agent.wav" --side "Caller=out/take1/caller.wav" --events out/take1/events.json --offset 3.0 --out assets/data.js
Each side is transcribed on its own (cleaner than diarizing the mix) by Pulse, word starts are snapped to the real sound, and turns are
split at gaps over 0.7 s. A side can also be NAME=file.wav=words.json to reuse a transcript.
--events adds the agent's real tool calls (from live_call.py). --offset = when the call starts in the film.
Fix spellings in the output by hand (names, amounts, IDs), never the wording: the screen must match what was said.
Key: SMALLEST_API_KEY. Needs ffmpeg, numpy."""
import argparse, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smallest_stt import transcribe

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--side", action="append", required=True); p.add_argument("--events"); p.add_argument("--offset", type=float, default=0)
p.add_argument("--gap", type=float, default=.7); p.add_argument("--language", default="en"); p.add_argument("--out", required=True)
a = p.parse_args(); O = a.offset; FPS = 30
sides, turns, dur = [], [], 0
for k, s in enumerate(a.side):
    name, wav, *w = s.split("=")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
    e = np.array([np.sqrt((x[i:i + 160] ** 2).mean()) for i in range(0, len(x) - 160, 160)]); dur = max(dur, len(x) / 16000)
    on = e > max(.004, np.percentile(e[e > .004], 95) * .06 if (e > .004).any() else .004)
    words = (json.load(open(w[0])) if w else transcribe(wav, language=a.language))["words"]; W = []; cur = None
    for q in words:
        t = q["start"]; i = min(int(t * 100), len(on) - 1)
        if not on[i]:                                          # a start inside a pause moves to where the sound begins
            nxt = np.flatnonzero(on[i:i + 60]); t = (i + nxt[0]) / 100 if len(nxt) else t
        if cur is None or t - cur["end"] > a.gap: cur = {"side": k, "t": round(t + O, 3), "end": 0, "words": []}; W.append(cur)
        cur["words"].append([q["word"], round(t + O, 3)]); cur["end"] = max(t, min(q["end"], t + .9))
    for c in W: c["end"] = round(c["end"] + O, 3)
    turns += W
    n = 16000 // FPS; v = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]); v = np.clip(v / max(1e-6, np.percentile(v, 98)), 0, 1) ** .7
    sides.append({"name": name, "env": [round(float(q), 2) for q in v]})
tools = []
if a.events:
    for q in json.load(open(a.events)):
        if q["type"] == "function_call": tools.append({"t": round(q["t"] + O, 3), "name": q["name"], "result": "; ".join(f"{k.replace('_', ' ')}: {v}" for k, v in (q.get("output") or {}).items())[:90]})
turns.sort(key=lambda q: q["t"])
D = {"offset": O, "end": round(dur + O, 3), "envFps": FPS, "sides": sides, "turns": turns, "tools": tools}
open(a.out, "w").write("window.CALL = " + json.dumps(D, ensure_ascii=False, indent=0) + ";\n")
print(len(turns), "turns,", sum(len(q["words"]) for q in turns), "words,", len(tools), "tool calls, call ends at", D["end"])
