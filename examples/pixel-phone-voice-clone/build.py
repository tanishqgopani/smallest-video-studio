#!/usr/bin/env python3
"""Voice cloning told on the screen of an illustrated candybar phone, 4:5. Typed claim -> the original sample records -> cloning -> the clone talks.
  1. record the original (a person who agreed) or use a stock voice and say so; clone it with clone_voice.py
  2. generate the clone's lines, transcribe each (smallest_stt.py), keep takes where every word came back right
  3. fill in film.json (sample_seconds must be the true length), then  python3 build.py  -> index.html + assets/audio/mix.wav
Needs ffmpeg, numpy, scipy."""
import numpy as np, scipy.io.wavfile as wav
import json, os, subprocess, sys

A = "assets/audio"; os.makedirs(A, exist_ok=True)
def sh(*a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def lufs(f):
    out = subprocess.run(["ffmpeg", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])
def level(src, dst, target=-16):
    sh("ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"volume={target - lufs(src):.2f}dB,alimiter=limit=0.89:level=false", "-ar", "44100", "-ac", "1", dst)
def mix(S, total):
    ins, fl = [], []
    for i, k in enumerate(S):
        ins += ["-i", f"{A}/{k}.wav"]; ms = int(S[k] * 1000)
        fl.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[s{i}]")
    fl.append("".join(f"[s{i}]" for i in range(len(S))) + f"amix=inputs={len(S)}:normalize=0,apad=whole_dur={total},atrim=0:{total},alimiter=limit=0.9[m]")
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[m]", f"{A}/mix.wav")
def words(text, f):
    """the script's own spelling on the transcript's times; a different word count means the take was misread or needs a manual look"""
    pw, tok = json.load(open(f))["words"], text.split(" ")
    if len(pw) != len(tok): sys.exit(f"{f}: {len(pw)} words heard, {len(tok)} in the script. Listen to the take, regenerate it, or set \"use\" (see film.json).")
    return [[t, round(w["start"], 3), round(w["end"], 3)] for t, w in zip(tok, pw)]

F = json.load(open("film.json"))
level(F["sample"], f"{A}/sample.wav"); S = {"sample": 2.6}; D = dur(f"{A}/sample.wav")
CL0 = round(S["sample"] + D + 0.35, 3); CL1 = round(CL0 + 2.0, 3); t = CL1 + 0.8; lines = []
for i, q in enumerate(F["lines"]):
    level(q["wav"], f"{A}/k{i}.wav"); d = dur(f"{A}/k{i}.wav"); S[f"k{i}"] = round(t, 3)
    lines.append({"t": round(t, 3), "d": round(d, 3), "W": words(q["text"], q["words"])}); t += d + q.get("pause", 0.4)
END = round(t + 0.2, 3); TOTAL = round(END + 2.8, 2); mix(S, TOTAL)
sr, x = wav.read(f"{A}/mix.wav"); x = x.astype(np.float32).mean(axis=1) / 32768; hop = sr // 30
E = [float(np.sqrt((x[i:i + hop] ** 2).mean())) for i in range(0, len(x) - hop, hop)]; m = max(E)
DATA = {"S": S, "D": {"sample": round(D, 3)}, "cl0": CL0, "cl1": CL1, "end": END, "total": TOTAL, "env": [round((e / m) ** 0.6, 3) for e in E],
        "title": F["title"], "secs": F["sample_seconds"], "lines": lines}
h = open("build/template.html").read().replace("@TOTAL@", str(TOTAL)).replace("@DATA@", json.dumps(DATA, ensure_ascii=False)); open("index.html", "w").write(h)
print("index.html", TOTAL, "s")
