#!/usr/bin/env python3
"""Background video of the brand dust: white grains on near-black (#080808) that gather into sound figures and react to the voice.
Use this instead of drifting specks (which read as snow).

  dust.py voice.wav --cues 0,4.2,9.8,15.1 --out assets/dust.mp4 [--fps 30] [--still 31.0-32.4] [--dur 40]
    --cues   start time of each spoken line: the figure changes and the grains are kicked there
    --still  a span where nothing moves at all (for the one line that needs silence), repeatable
Put it under the text as a muted <video>; about 60% opacity keeps text easy to read.
Needs: a C compiler (cc), ffmpeg, numpy, scipy. About 1-2 s of work per second of film."""
import argparse, os, subprocess, tempfile
import numpy as np, scipy.io.wavfile as wf, scipy.ndimage as nd

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("voice"); p.add_argument("--cues", default="0"); p.add_argument("--out", required=True)
p.add_argument("--fps", type=int, default=30, choices=(20, 30, 60)); p.add_argument("--still", action="append", default=[]); p.add_argument("--dur", type=float)
a = p.parse_args()
# n, m, A, B, C, k: which figure the plate makes
FIG = [(2, 3, 1, .45, .8, 1.7), (3, 2, .8, -.5, .5, 1.3), (3, 1, .9, .6, .3, 2), (4, 2, -.8, .4, .9, 2.0), (3, 4, .7, -.7, .6, 1.9), (5, 4, .8, .5, 0, 2),
       (1, 3, .9, .35, 1.1, 2.4), (4, 3, 1, -.6, .4, 1.5), (1, 2, .9, .6, .7, 1.5), (2, 4, .8, .55, .5, 2.0), (3, 4, .9, -.9, 0, 2), (2, 3, .6, .3, 1.0, 1.8)]
sr, v = wf.read(a.voice); v = v.astype(float); v = v.mean(1) if v.ndim > 1 else v; v /= max(1e-9, np.abs(v).max())
n = int(round((a.dur or len(v) / sr) * 60)); h = sr // 60
e = np.array([np.abs(v[j * h:j * h + h]).mean() if (j + 1) * h <= len(v) else 0 for j in range(n)])
e = nd.gaussian_filter1d(e, 2); e = np.clip(e / max(1e-9, np.percentile(e, 97)), 0, 1)
cues = sorted(float(c) for c in a.cues.split(",")); still = [tuple(map(float, s.split("-"))) for s in a.still]
starts = {int(np.ceil((c - .3) * 60)) for c in cues[1:]}
rows = []
for j in range(n):
    t = j / 60; f = FIG[max([0] + [q for q, c in enumerate(cues) if t >= c - .3]) % len(FIG)]
    force = max(.004, np.clip((t - .45) / .9, 0, 1) ** 1.5)          # loose dust first, it gathers as the voice begins
    if any(x < t < y for x, y in still): force = 0
    rows.append((*f[:5], f[5] * np.pi, .42 if j in starts else 0, e[j], force, max(.84, 1 - .22 * max(0, t - 4.4))))
with tempfile.TemporaryDirectory() as d:
    np.savetxt(d + "/plan.txt", rows, fmt="%.4f")
    subprocess.run(["cc", "-O3", "-ffast-math", "-w", "-o", d + "/dust", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dust.c"), "-lm"], check=True)
    g = subprocess.Popen([d + "/dust", d + "/plan.txt", str(60 // a.fps)], stdout=subprocess.PIPE)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "1920x1080", "-r", str(a.fps), "-i", "-", "-c:v", "libx264",
                    "-crf", "14", "-preset", "fast", "-g", str(a.fps), "-pix_fmt", "yuv420p", a.out], stdin=g.stdout, check=True)
print(a.out, round(n / 60, 2), "s,", len(cues), "figures")
