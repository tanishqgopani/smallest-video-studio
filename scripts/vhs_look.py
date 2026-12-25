#!/usr/bin/env python3
"""90s broadcast / VHS finish for a 1080p clip (parody ads, "old TV" beats). Video only; mux the sound afterwards.
  vhs_look.py in.mp4 out.mp4 [tv_off_start_seconds]      Needs ffmpeg, numpy, opencv-python-headless."""
import sys, subprocess, numpy as np, cv2
cap = cv2.VideoCapture(sys.argv[1]); FPS = cap.get(5); W, H = 1920, 1080; SW, SH = 720, 405
rng = np.random.default_rng(1990)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3
scan = (1 - 0.045 * (0.5 + 0.5 * np.cos(yy / (H / SH) * 2 * np.pi)))[..., None]
wob_phase = rng.uniform(0, 6.28, 3); n = 0
TOFF = float(sys.argv[3]) if len(sys.argv) > 3 else None
def tv_off(img, dt):
    """CRT switch-off: picture squashes to a hot line (0.22 s), line shrinks to a dot (0.16 s), dot fades (0.2 s)"""
    out = np.zeros_like(img); cy, cx = H // 2, W // 2
    if dt < 0.22:
        p = dt / 0.22; sy = max(0.006, (1 - p) ** 2.4); hh = max(3, int(H * sy))
        sq = cv2.resize(img, (W, hh), interpolation=cv2.INTER_AREA) * (1 + 2.2 * p) + 120 * p
        out[cy - hh // 2:cy - hh // 2 + hh] = sq
    elif dt < 0.38:
        q = (dt - 0.22) / 0.16; ww = max(8, int(W * (1 - q) ** 2.2)); hh = 4
        out[cy - hh // 2:cy + hh // 2, cx - ww // 2:cx + ww // 2] = 255
    elif dt < 0.58:
        r = 1 - (dt - 0.38) / 0.2; cv2.circle(out, (cx, cy), 5, (255, 255, 255), -1)
        out = out * r
    out = out + cv2.GaussianBlur(out, (0, 0), 14) * 0.9                 # phosphor glow
    return out
while True:
    ok, f = cap.read()
    if not ok: break
    if f.shape[:2] != (H, W): f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    sd = cv2.resize(f, (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32)
    ycc = cv2.cvtColor(sd.astype(np.uint8), cv2.COLOR_BGR2YCrCb).astype(np.float32)
    Y, Cr, Cb = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    # luma: tape-style sharpening halo + grain
    Y = Y + 0.55 * (Y - cv2.GaussianBlur(Y, (0, 0), 1.6))
    Y = Y + rng.normal(0, 3.2, Y.shape).astype(np.float32)
    # chroma: low horizontal bandwidth, bleeds right, a touch more saturated
    def bleed(C):
        c = cv2.resize(C, (SW // 4, SH), interpolation=cv2.INTER_AREA); c = cv2.resize(c, (SW, SH), interpolation=cv2.INTER_CUBIC)
        c = cv2.GaussianBlur(c, (0, 0), sigmaX=1.6, sigmaY=0.4); c = np.roll(c, 2, axis=1)
        return 128 + (c - 128) * 1.18
    Cr, Cb = bleed(Cr), bleed(Cb)
    sd = cv2.cvtColor(np.clip(np.dstack([Y, Cr, Cb]), 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2BGR).astype(np.float32)
    # tape wobble: slow per-line horizontal drift, plus head-switching noise in the bottom lines
    t = n / FPS; rows = np.arange(SH, dtype=np.float32)
    shift = 0.35 * np.sin(rows / 37 + t * 1.7 + wob_phase[0]) + 0.25 * np.sin(rows / 11 + t * 5.3 + wob_phase[1])
    hs = 8; shift[-hs:] += np.linspace(0, 7, hs) + rng.normal(0, 1.2, hs)
    mapx = (np.arange(SW, dtype=np.float32)[None, :] - shift[:, None]).astype(np.float32); mapy = np.repeat(rows[:, None], SW, 1).astype(np.float32)
    sd = cv2.remap(sd, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    sd[-hs:] = sd[-hs:] * 0.85 + rng.normal(0, 14, (hs, SW, 1))
    up = cv2.resize(sd, (W, H), interpolation=cv2.INTER_CUBIC)
    # grade: lifted blacks, soft highlights, warm broadcast tone
    up = 14 + up * (226 - 14) / 255
    up[..., 2] *= 1.03; up[..., 0] *= 0.96
    up = up * vig[..., None] * scan
    if TOFF is not None and n / FPS >= TOFF: up = tv_off(up, n / FPS - TOFF)
    ff.stdin.write(np.clip(up, 0, 255).astype(np.uint8).tobytes()); n += 1
ff.stdin.close(); ff.wait(); print(n, "frames")
