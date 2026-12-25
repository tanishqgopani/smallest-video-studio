#!/usr/bin/env python3
"""Put a video on the screen of a hand-held phone or tablet in another video (tracked, with glass, softness and grain).

  screen_replace.py track     plate.mp4 track.json                       -> 4 screen corners per frame + track_check.jpg (LOOK at it)
  screen_replace.py composite plate.mp4 track.json screen.mp4 out.mp4    [--loop] [--loop-fade 6] [--seconds N] [--fps 30] [--radius 0.06]

track expects a LIT screen inside a dark bezel. For a green screen or a still photo use hand_track.py / phone_quad.py.
--loop repeats a short plate under a longer screen video. It cross-fades the seam, so head and tail must nearly match:
the tool prints the corner gap at the seam. Over about 2 px, shorten --loop-fade or pick another cut point (a long fade ghosts).
Frame rates are matched by repeating frames, not blending: blending makes the grain pulse.
Output has no sound; mux it afterwards. Needs ffmpeg, numpy, opencv-python-headless."""
import argparse, json, subprocess
import cv2, numpy as np


def cross(a, b):
    (p, u), (q, v) = a, b
    return p + np.linalg.solve(np.array([u, -v]).T, q - p)[0] * u


def fit_quad(img):
    k = img.shape[1] / 1280
    f = img.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]; m = (b + g + r) / 3
    bright = (m > 16).astype(np.uint8)
    sure = (((b - r) > 12) | ((r - b) > 25)) & (m > 18)                      # coloured pixels: the screen, not the neutral room
    er = cv2.erode(bright, np.ones((3, 3), np.uint8), iterations=2)
    n, lab, _, _ = cv2.connectedComponentsWithStats(er, 8)
    if n < 2: raise SystemExit("no lit screen found")
    votes = np.bincount(lab[sure & (er > 0)].ravel(), minlength=n); votes[0] = 0
    comp = cv2.dilate((lab == int(votes.argmax())).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) & bright
    comp = cv2.morphologyEx(comp, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    c = max(cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :].astype(float)
    s, d = c.sum(1), c[:, 0] - c[:, 1]
    rough = np.array([c[s.argmin()], c[d.argmax()], c[s.argmax()], c[d.argmin()]])   # TL TR BR BL
    lines = []
    for i in range(4):
        p0, p1 = rough[i], rough[(i + 1) % 4]; L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; nrm = np.array([-u[1], u[0]])
        t, dist = (c - p0) @ u, (c - p0) @ nrm
        P = c[(t > .18 * L) & (t < .82 * L) & (np.abs(dist) < 10 * k)]               # skip the rounded corners
        for _ in range(3):
            mu = P.mean(0); dirv = np.linalg.svd(P - mu, full_matrices=False)[2][0]; res = (P - mu) @ np.array([-dirv[1], dirv[0]])
            P = P[np.abs(res) < max(1.0, 2.5 * np.median(np.abs(res)) + .3)]
        lines.append((mu, dirv))
    return [cross(lines[(i - 1) % 4], lines[i]).tolist() for i in range(4)]


def frames(path):
    cap = cv2.VideoCapture(path)
    while True:
        ok, f = cap.read()
        if not ok: return
        yield f


def track(a):
    fps = cv2.VideoCapture(a.plate).get(cv2.CAP_PROP_FPS); q, vis = [], []
    for f in frames(a.plate):
        q.append(fit_quad(f))
        if len(q) % 24 == 1 and len(vis) < 24:
            cv2.polylines(f, [np.array(q[-1], np.int32)], True, (0, 0, 255), 2, cv2.LINE_AA); vis.append(cv2.resize(f, (640, 640 * f.shape[0] // f.shape[1])))
    while len(vis) % 3: vis.append(np.zeros_like(vis[0]))
    cv2.imwrite("track_check.jpg", np.vstack([np.hstack(vis[i:i + 3]) for i in range(0, len(vis), 3)]))
    json.dump({"fps": fps, "w": f.shape[1], "h": f.shape[0], "q": q} if q else {}, open(a.track, "w"))
    j = np.abs(np.diff(np.array(q), axis=0)).max() if len(q) > 1 else 0
    print(len(q), "frames, largest corner jump between frames", round(float(j), 2), "px. Check track_check.jpg")


def aspect(c, W, H):
    """true width/height of a rectangle seen in perspective (Zhang & He)"""
    m1, m2, m3, m4 = [np.array([x, y, 1.0]) for x, y in (c[3], c[2], c[0], c[1])]; u0, v0 = W / 2, H / 2
    k2 = np.dot(np.cross(m1, m4), m3) / np.dot(np.cross(m2, m4), m3); k3 = np.dot(np.cross(m1, m4), m2) / np.dot(np.cross(m3, m4), m2)
    n2, n3 = k2 * m2 - m1, k3 * m3 - m1; z = n2[2] * n3[2]
    flat = (np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[3])) / (np.linalg.norm(c[3] - c[0]) + np.linalg.norm(c[2] - c[1]))
    if abs(z) < 1e-9: return flat
    f2 = -((n2[0] * n3[0] - (n2[0] * n3[2] + n2[2] * n3[0]) * u0 + z * u0 * u0) + (n2[1] * n3[1] - (n2[1] * n3[2] + n2[2] * n3[1]) * v0 + z * v0 * v0)) / z
    if f2 <= 0: return flat
    f = f2 ** .5; A = np.array([[1 / f, 0, -u0 / f], [0, 1 / f, -v0 / f], [0, 0, 1]])
    r = float(np.sqrt(np.dot(A @ n2, A @ n2) / np.dot(A @ n3, A @ n3)))
    return r if .75 < r / flat < 1.33 else flat                                       # near-flat screens make the solve unstable


def composite(a):
    T = json.load(open(a.track)); W, H = 1920, round(1920 * T["h"] / T["w"] / 2) * 2; Q = np.array(T["q"]) * W / T["w"]; N = len(Q)
    g = np.exp(-.5 * (np.arange(-3, 4) / .9) ** 2); g /= g.sum(); P = np.pad(Q, ((3, 3), (0, 0), (0, 0)), mode="edge"); Q = sum(g[i] * P[i:i + N] for i in range(7))
    def grow(c, d=2.2):                                  # push the edges out so the old lit screen never peeks through
        L = []
        for i in range(4):
            u = (c[(i + 1) % 4] - c[i]) / np.linalg.norm(c[(i + 1) % 4] - c[i]); nrm = np.array([u[1], -u[0]])
            L.append((c[i] + (nrm if nrm @ (c[i] - c.mean(0)) > 0 else -nrm) * d, u))
        return np.array([cross(L[(i - 1) % 4], L[i]) for i in range(4)])
    Q = np.array([grow(c) for c in Q]); BG = np.array(list(frames(a.plate))); K = a.loop_fade if a.loop else 0; L = N - K
    if a.loop: print("corner gap at the seam", round(float(np.abs(Q[L:] - Q[:K]).max()), 2), "px (aim under 2)")
    def plate(t):
        i = int(t * T["fps"] + 1e-6)
        if not a.loop: return BG[min(i, N - 1)].astype(np.float32), Q[min(i, N - 1)]
        i %= L
        if i >= K: return BG[i].astype(np.float32), Q[i]
        w = (i + 1) / (K + 1); w = w * w * (3 - 2 * w)
        return (1 - w) * BG[L + i].astype(np.float32) + w * BG[i].astype(np.float32), (1 - w) * Q[L + i] + w * Q[i]
    src = cv2.VideoCapture(a.screen); sfps = src.get(cv2.CAP_PROP_FPS); sw, sh = int(src.get(3)), int(src.get(4)); dur = src.get(cv2.CAP_PROP_FRAME_COUNT) / sfps
    dur = min(dur, a.seconds or dur, dur if a.loop else N / T["fps"])
    ar = aspect(Q.mean(0), W, H); cw, ch = (int(sh * ar), sh) if sw / sh > ar else (sw, int(sw / ar)); x0, y0 = (sw - cw) // 2, (sh - ch) // 2
    print("screen aspect", round(ar, 3), "-> uses", cw, "x", ch, "of the", sw, "x", sh, "video")
    TW = int(max(np.linalg.norm(Q.mean(0)[1] - Q.mean(0)[0]) * 1.3, 64)); TH = int(TW / ar); R = a.radius * TW
    m = np.zeros((TH * 4, TW * 4), np.uint8); r4 = int(R * 4)
    cv2.rectangle(m, (r4, 0), (TW * 4 - r4, TH * 4), 255, -1); cv2.rectangle(m, (0, r4), (TW * 4, TH * 4 - r4), 255, -1)
    for x, y in ((R, R), (TW - R, R), (TW - R, TH - R), (R, TH - R)): cv2.circle(m, (int(x * 4), int(y * 4)), r4, 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32); sheen = (np.clip(1 - (xx / TW * .55 + yy / TH * .45) / .75, 0, 1) ** 1.6 * .07)[..., None]
    BLACK = np.array([6, 7, 8], np.float32); corners = np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]]); rng = np.random.default_rng(7)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-", "-c:v", "libx264",
                           "-crf", "14", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    pos, s = -1, None
    for n in range(int(round(dur * a.fps))):
        t = n / a.fps; bg, quad = plate(t); bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LANCZOS4)
        while pos < int(t * sfps + 1e-6):
            ok, x = src.read()
            if not ok: break
            s, pos = x, pos + 1
        c = cv2.resize(s[y0:y0 + ch, x0:x0 + cw], (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32); c = BLACK + c * (1 - BLACK / 255)
        c = c + .15 * np.maximum(cv2.GaussianBlur(c, (0, 0), 9) - BLACK, 0); c = c + sheen * 255 * (1 - c / 255)        # emitted light, then glass
        M = cv2.getPerspectiveTransform(corners, np.float32(quad)); w = cv2.GaussianBlur(cv2.warpPerspective(c, M, (W, H), flags=cv2.INTER_CUBIC), (0, 0), .75)
        w += rng.normal(0, 2.2, (H, W, 1)).astype(np.float32); k = cv2.warpPerspective(m, M, (W, H))[..., None]                 # match the plate's softness and grain
        ff.stdin.write(np.clip(bg * (1 - k) + w * k, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print(a.out, round(dur, 2), "s")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = p.add_subparsers(dest="cmd", required=True)
q = sp.add_parser("track"); q.add_argument("plate"); q.add_argument("track")
q = sp.add_parser("composite"); [q.add_argument(x) for x in ("plate", "track", "screen", "out")]
q.add_argument("--loop", action="store_true"); q.add_argument("--loop-fade", type=int, default=6); q.add_argument("--seconds", type=float)
q.add_argument("--fps", type=int, default=30); q.add_argument("--radius", type=float, default=.06, help="corner radius as a share of the screen width")
a = p.parse_args(); {"track": track, "composite": composite}[a.cmd](a)
