#!/usr/bin/env python3
"""Photosensitivity check for fast cuts and flashes (WCAG style: more than 3 general flashes in any second fails).
  strobe_check.py film.mp4            Needs ffmpeg, numpy. Exit code 1 when a second goes over the limit."""
import subprocess, sys
import numpy as np
f = sys.argv[1]
num, den = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate", "-of", "csv=p=0", f],
                          capture_output=True, text=True).stdout.strip().strip(",").split("/")
fps = float(num) / float(den)
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=64:36:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"],
                                 capture_output=True).stdout, np.uint8).reshape(-1, 36, 64)
L = (a / 255.0) ** 2.2
# a flash = a pair of opposing luminance changes of 10%+ over 25%+ of the frame
ref, direction, events = L[0].copy(), np.zeros((36, 64)), []
for i in range(1, len(L)):
    d = L[i] - ref; up, dn = d >= .1, d <= -.1
    if (up & (direction <= 0)).mean() > .25: events.append((i, 1))
    if (dn & (direction >= 0)).mean() > .25: events.append((i, -1))
    c = up | dn; direction[c] = np.sign(d[c])
    ref = np.where(c, L[i], np.where(direction > 0, np.maximum(ref, L[i]), np.where(direction < 0, np.minimum(ref, L[i]), ref)))
turns, last = [], 0
for i, s in events:
    if s != last: turns.append(i); last = s
worst = sorted(((sum(i <= q < i + fps for q in turns) / 2, round(i / fps, 2)) for i in turns), reverse=True)[:6]
bad = bool(worst) and worst[0][0] > 3
print("flashes per second, worst first (count, at second):", worst or "none"); print("FAIL: slow it down or match brightness between frames" if bad else "ok")
sys.exit(bad)
