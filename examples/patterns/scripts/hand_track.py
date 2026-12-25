"""Per-frame screen tracking for a green-screen hand video: matrix3d per frame + hand/phone x-extents on the frame rows.
  hand_track.py hand.mp4 assets/track.js       -> window.TRACK = {fps, loop, frames} for examples/patterns/hand-phone-call.html
Only for a hand that was really filmed; a photographed hand stays still (scripts/hand_plate.py). Green screen only.
ROWS are the heights where the thin frame passes behind the hand. Needs opencv-python-headless, numpy."""
ROWS = (300, 780)
import sys, json, numpy as np, cv2
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS); out = []
def quad(img):
    b, g, r = [img[..., i].astype(int) for i in range(3)]
    m = (((g > 120) & (g > r + 50) & (g > b + 50))).astype(np.uint8) * 255
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :].astype(float)
    d = np.roll(c, -8, 0) - np.roll(c, 8, 0); ang = np.degrees(np.arctan2(d[:, 1], d[:, 0])); cx, cy = c.mean(0)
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
    return [inter(F[v], F[h]) for v, h in (("l", "t"), ("r", "t"), ("r", "b"), ("l", "b"))]
def mat(dst, w=390, h=844):
    A_, B_ = [], []
    for (x, y), (u, v) in zip([(0, 0), (w, 0), (w, h), (0, h)], dst):
        A_ += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B_ += [u, v]
    k = np.linalg.solve(np.array(A_), np.array(B_)); return [k[0], k[3], 0, k[6], k[1], k[4], 0, k[7], 0, 0, 1, 0, k[2], k[5], 0, 1]
while True:
    ok, img = cap.read()
    if not ok: break
    if img.shape[1] != 1920: img = cv2.resize(img, (1920, 1080))
    try: q = quad(img); last = q
    except Exception: q = last; print('fallback at frame', len(out))
    mx, my = np.mean([p[0] for p in q]), np.mean([p[1] for p in q])
    qe = [(x + (x - mx) * 0.012, y + (y - my) * 0.006) for x, y in q]          # a hair larger so no green shows at the edge
    b_, g_, r_ = [img[..., i].astype(int) for i in range(3)]
    fg = ~((b_ > r_ + 18) & (b_ > g_ - 5) & ((r_ + g_ + b_) / 3 > 110))
    cuts = []
    for y in ROWS:
        xs = np.nonzero(fg[y, 132:1788])[0] + 132
        cuts.append([int(xs.min()) - 8, int(xs.max()) + 8] if len(xs) else [960, 960])
    out.append({"m": [round(v, 6) if abs(v) < 0.01 else round(v, 4) for v in mat(qe)], "c": cuts, "q": [[round(x, 1), round(y, 1)] for x, y in qe]})
open(sys.argv[2], "w").write("window.TRACK = " + json.dumps({"fps": fps, "loop": round(len(out) / fps, 4), "frames": out}) + ";\n")
print(len(out), "frames at", fps)
