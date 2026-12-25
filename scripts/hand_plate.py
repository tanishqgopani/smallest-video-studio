#!/usr/bin/env python3
"""Turn a generated 'hand holding a phone with a solid green screen' photo into the plates a composition needs.

  python3 hand_plate.py plate_4k.png --out assets/ [--frame 92,300,1828,780]

Writes (all at 1920x1080):
  photo_keyed.png   the photo with the green screen keyed out (grown a few px so no light line shows at the glass edge)
  sky.jpg           a clean background with the hand + phone painted out (for an opening/context screen)
  screen.json       screen corners, a CSS matrix3d that maps a 390x844 iOS screen onto the glass, a dark backing polygon,
                    and the x-extents of hand+phone on the frame's top/bottom rows (so a thin outline frame can pass 'behind' them)
Generate the plate with the reference photo as an image reference, quality high, 4k (see references/video-recipes.md, recipe 5).
Needs: numpy, pillow, opencv-python-headless.
"""
import argparse, json, os
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("plate"); ap.add_argument("--out", default="assets"); ap.add_argument("--frame", default="92,300,1828,780")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
src = np.asarray(Image.open(a.plate).convert("RGB")).astype(np.float32); H0, W0 = src.shape[:2]; s = 1080 / H0
r, g, b = src[..., 0], src[..., 1], src[..., 2]

# 1. screen corners: fit four lines to the green region's boundary (ignore the rounded corners and the island notch)
m = (((g > 140) & (g > r + 60) & (g > b + 60))).astype(np.uint8) * 255
c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :].astype(float)
d = np.roll(c, -15, 0) - np.roll(c, 15, 0); ang = np.degrees(np.arctan2(d[:, 1], d[:, 0])); cx, cy = c.mean(0)
grp = {"l": [], "r": [], "t": [], "b": []}
for p, q in zip(c, ang):
    if abs(abs(q) - 90) < 25: grp["l" if p[0] < cx else "r"].append(p)
    elif abs(q) < 35 or abs(abs(q) - 180) < 35: grp["t" if p[1] < cy else "b"].append(p)
F = {}
for k, P in grp.items():
    P = np.array(P)
    if k in "lr":
        lo, hi = np.percentile(P[:, 1], [15, 85]); P = P[(P[:, 1] > lo) & (P[:, 1] < hi)]; F[k] = np.polyfit(P[:, 1], P[:, 0], 1)
    else:
        lo, hi = np.percentile(P[:, 0], [20, 80]); P = P[(P[:, 0] > lo) & (P[:, 0] < hi)]
        if k == "t": f = np.polyfit(P[:, 0], P[:, 1], 1); res = P[:, 1] - np.polyval(f, P[:, 0]); P = P[res < np.percentile(res, 60)]
        F[k] = np.polyfit(P[:, 0], P[:, 1], 1)
def inter(pv, ph): A, B = pv; C, D = ph; y = (C * B + D) / (1 - C * A); return A * y + B, y
Q = [inter(F[v], F[h]) for v, h in (("l", "t"), ("r", "t"), ("r", "b"), ("l", "b"))]
dst = [(x * s, y * s) for x, y in Q]

# 2. CSS matrix3d for a 390x844 screen element (transform-origin 0 0)
w, h = 390, 844; A_, B_ = [], []
for (x, y), (u, v) in zip([(0, 0), (w, 0), (w, h), (0, h)], dst):
    A_ += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B_ += [u, v]
k = np.linalg.solve(np.array(A_), np.array(B_)); M = [k[0], k[3], 0, k[6], k[1], k[4], 0, k[7], 0, 0, 1, 0, k[2], k[5], 0, 1]
mx, my = np.mean([p[0] for p in dst]), np.mean([p[1] for p in dst])
backing = [(x + (x - mx) * 0.035, y + (y - my) * 0.02) for x, y in dst]

# 3. keyed photo: green -> transparent, grown 3 px at 4k so the glass edge never shows a light line; despill
green = cv2.dilate(((g - np.maximum(r, b)) > 25).astype(np.uint8), np.ones((7, 7), np.uint8))
alpha = cv2.GaussianBlur((1 - green).astype(np.float32), (0, 0), 1.2)
rgb = src.copy(); rgb[..., 1] = g - np.maximum(0, g - np.maximum(r, b))
Image.fromarray(np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8), "RGBA").resize((1920, 1080), Image.LANCZOS).save(f"{a.out}/photo_keyed.png")

# 4. clean sky (hand + phone painted out) and the hand/phone extents on the frame rows
sm = cv2.resize(src, (960, 540)).astype(np.uint8); R, G, B = [sm[..., i].astype(int) for i in range(3)]
sky = (B > R + 18) & (B > G - 5) & ((R + G + B) / 3 > 110)
msk = cv2.dilate((~sky).astype(np.uint8) * 255, np.ones((31, 31), np.uint8))
Image.fromarray(cv2.resize(cv2.GaussianBlur(cv2.inpaint(sm, msk, 31, cv2.INPAINT_TELEA), (0, 0), 14), (1920, 1080), interpolation=cv2.INTER_CUBIC)).save(f"{a.out}/sky.jpg", quality=95)
big = cv2.resize(src.astype(np.uint8), (1920, 1080)); R, G, B = [big[..., i].astype(int) for i in range(3)]
fg = ~((B > R + 18) & (B > G - 5) & ((R + G + B) / 3 > 110))
X0, Y0, X1, Y1 = [int(v) for v in a.frame.split(",")]
cut = {}
for y in (Y0, Y1):
    xs = np.nonzero(fg[y, X0 + 40:X1 - 40])[0] + X0 + 40
    cut[y] = [int(xs.min()) - 8, int(xs.max()) + 8] if len(xs) else None
json.dump({"corners": dst, "matrix3d": "matrix3d(" + ",".join(f"{v:.9g}" for v in M) + ")", "backing": backing, "frame": [X0, Y0, X1, Y1], "frame_cuts": cut},
          open(f"{a.out}/screen.json", "w"), indent=1)
print(json.dumps({"corners": [[round(x, 1), round(y, 1)] for x, y in dst], "frame_cuts": cut}))
