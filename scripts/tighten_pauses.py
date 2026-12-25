#!/usr/bin/env python3
"""Tighten a talking-head take: shorten every hesitation gap so the speaker sounds sure, and drop chosen filler words.
  tighten_pauses.py in.mp4 out.mp4 words.json [drop word indices, comma-separated]
words.json = Pulse output for the same file (smallest_stt.py). Pauses over 0.18 s shrink to 0.14 s.
Writes out.mp4.warp.json: kept intervals [old start, old end, new start], to move captions onto the new clock.
Needs ffmpeg, numpy."""
import json, subprocess, sys
import numpy as np

src, out, wj = sys.argv[1], sys.argv[2], sys.argv[3]
drop = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[4] else []
MAXGAP, KEEP = 0.18, 0.07          # pauses longer than MAXGAP shrink to 2*KEEP
FPS = 30

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16) / 32768; h = 160
e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)])
db = 20 * np.log10(e + 1e-9); db = np.convolve(db, np.ones(3) / 3, mode="same")
floor, peak = np.percentile(db, 8), np.percentile(db, 97); thr = floor + 0.22 * (peak - floor)
dur = len(x) / 16000

# silent runs
sil, s = [], None
for i, q in enumerate(db < thr):
    if q and s is None: s = i
    if (not q or i == len(db) - 1) and s is not None:
        a, b = s * 0.01, i * 0.01
        if b - a > MAXGAP: sil.append((a + KEEP, b - KEEP))
        s = None

# filler words to drop (from Pulse timings; trimmed to the nearest quiet frames around them)
words = json.load(open(wj))["words"]
cuts = list(sil)
for k in drop:
    a, b = words[k]["start"], words[k]["end"]
    nxt = words[k + 1]["start"] if k + 1 < len(words) else b
    cuts.append((a - 0.02, min(b, nxt) - 0.01))

# merge cuts, snap to frames
cuts.sort(); merged = []
for a, b in cuts:
    a, b = max(0, a), min(dur, b)
    if b - a < 1 / FPS: continue
    if merged and a <= merged[-1][1] + 0.02: merged[-1] = (merged[-1][0], max(merged[-1][1], b))
    else: merged.append((a, b))
snap = lambda t: round(t * FPS) / FPS
keep, t = [], 0.0
for a, b in merged:
    a, b = snap(a), snap(b)
    if a - t >= 2 / FPS: keep.append((t, a))
    t = b
if dur - t > 1 / FPS: keep.append((t, snap(dur)))

# cut
fc, n = [], len(keep)
for i, (a, b) in enumerate(keep):
    d = b - a
    fc.append(f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.012):.4f}:d=0.012[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", out], check=True)
new, segs = 0.0, []
for a, b in keep:
    segs.append([round(a, 4), round(b, 4), round(new, 4)]); new += b - a
json.dump({"segs": segs, "old_dur": dur, "new_dur": round(new, 4), "dropped_words": drop}, open(out + ".warp.json", "w"))
removed = dur - new
print(f"{len(merged)} gaps closed, {removed:.2f}s removed: {dur:.2f}s -> {new:.2f}s")
