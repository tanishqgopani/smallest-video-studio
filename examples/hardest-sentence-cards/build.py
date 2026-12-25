#!/usr/bin/env python3
"""Hardest-sentence cards, 16:9. Each card shows what was typed; the words that trip text to speech turn into white chips as they are said.
  1. generate every line with the product you are showing (smallest_tts.py), several takes each
  2. smallest_stt.py take.wav --out take.json for each; keep a take only if every word came back right
  3. fill in film.json, then run  python3 build.py  in the project folder -> index.html + assets/audio/mix.wav
film.json: "hard" = positions of the tricky words (0 = first). "use" (optional) = how many spoken words each typed word became,
for example "10:30" read as "ten thirty" is 2."""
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

F = json.load(open("film.json")); C = F["cards"]; cta = F["cta"]
S, D, t, cards = {}, {}, 0.3, []                       # the first card is already there on frame 0
for i, c in enumerate(C):
    level(c["wav"], f"{A}/c{i}.wav"); D[f"c{i}"] = dur(f"{A}/c{i}.wav"); S[f"c{i}"] = round(t, 3); t += D[f"c{i}"] + 0.95
    tok = c["text"].split(" "); use = c.get("use")
    if use:
        pw, k, typed = json.load(open(c["words"]))["words"], 0, []
        if sum(use) != len(pw) or len(use) != len(tok): sys.exit(f"card {i}: \"use\" adds up to {sum(use)}, the take has {len(pw)} words")
        for w, u in zip(tok, use): typed.append([w, round(pw[k]["start"], 3), round(pw[k + u - 1]["end"], 3)]); k += u
    else: typed = words(c["text"], c["words"])
    cards.append({"voice": c["voice"], "title": c["title"], "note": c["note"], "typed": [w + [k in c["hard"]] for k, w in enumerate(typed)]})
level(cta["wav"], f"{A}/cta.wav"); D["cta"] = dur(f"{A}/cta.wav"); S["cta"] = round(t + 0.25, 3); TOTAL = round(S["cta"] + D["cta"] + 2.2, 2)
mix(S, TOTAL)
DATA = {"S": S, "D": {k: round(v, 3) for k, v in D.items()}, "total": TOTAL, "cards": cards, "cta": words(cta["text"], cta["words"]), "ask1": cta["first_line_words"]}
h = open("build/template.html").read().replace("@TOTAL@", str(TOTAL)).replace("@DATA@", json.dumps(DATA, ensure_ascii=False)); open("index.html", "w").write(h)
print("index.html", TOTAL, "s")
