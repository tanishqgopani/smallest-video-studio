#!/usr/bin/env python3
"""Drive REAL Smallest voice-agent calls from code and record both sides on one clock.

  live_call.py create   --config agent.json                              -> creates + publishes an agent, prints its id
  live_call.py scripted --agent ID --script script.json --out out/take1  -> pre-recorded caller lines vs a live agent
  live_call.py pair     --a ID --b ID --out out/t1 [--end-tool accept]   -> two live agents talk to each other

Everything the agents say is live and unedited. We behave like a normal call client: agent audio plays out in real
time, and on the server's `interruption` event we drop the audio that has not been played yet.
Outputs in --out: one wav per side + mix.wav (24 kHz mono, same clock) + events.json (every event with its time).

Key: SMALLEST_API_KEY from the environment, for one command. Needs: pip install numpy soundfile websockets requests

agent.json   {"name": "...", "prompt": "..." or "prompt_file": "prompt.txt", "first_message": "...", "voice": "zorin", "gender": "male",
              "speaks_first": true, "tools": [{"name": "...", "description": "...", "params": {"price": "what it is"}}]}
script.json  {"tools": {"get_record": {"any": "json reply"}},
              "lines": [{"when": "turn", "wait": 0.8, "wav": "lines/open.wav"},     after the agent finishes a turn
                        {"when": "cut",  "wait": 2.3, "wav": "lines/objection.wav"},  barge in after it has talked 2.3 s
                        {"when": "turn", "wait": 1.5, "hangup": true}]}
"""
import argparse, asyncio, base64, json, os, ssl, sys, time
import numpy as np, requests, soundfile as sf, websockets

SR = 24000
CH = SR // 50                       # 20 ms chunks
LOUD = 0.006                        # rms above this = audible speech, not keep-alive silence
SHOW = ("transcript", "caller_line", "interruption", "session.closed", "error", "function_call", "end")


def key():
    k = os.environ.get("SMALLEST_API_KEY")
    if not k: sys.exit("SMALLEST_API_KEY is not set")
    return k


def api(method, base, path, **kw):
    r = requests.request(method, base + "/atoms/v1" + path, headers={"Authorization": "Bearer " + key()}, timeout=30, **kw)
    if r.status_code == 401: sys.exit("401 unauthorized: the key was rejected. Ask for a new one, don't work around it.")
    if r.status_code >= 300: sys.exit(f"{method} {path}: http {r.status_code}: {r.text[:400]}")
    return r.json()


# ---------- one webcall ----------
class Call:
    def __init__(self, name, base, agent, clock, log, tools, maxs):
        d = api("POST", base, "/conversation/register-call", json={
            "agent_id": agent, "mode": "webcall", "input_audio_format": f"pcm_{SR}", "output_audio_format": f"pcm_{SR}"})
        self.token = d.get("data", d).get("access_token")
        self.url = base.replace("http", "ws", 1) + "/atoms/v1/agent/connect?token=" + self.token
        self.name, self.now, self.log, self.tools = name, clock, log, tools
        self.track = np.zeros(int((maxs + 30) * SR), np.float32)
        self.cursor = self.loud_end = 0.0
        self.talking, self.start_t, self.stop_t, self.tool_pending, self.closed = False, -1.0, -1.0, False, False
        self.used = set()

    async def __aenter__(self):
        ctx = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE")) if self.url.startswith("wss") else None
        self.ws = await websockets.connect(self.url, max_size=None, ssl=ctx)
        self.task = asyncio.create_task(self._receive())
        return self

    async def __aexit__(self, *a):
        try:
            await self.ws.send(json.dumps({"type": "session.close"}))
            await asyncio.wait_for(self.task, 5)
        except Exception:
            self.task.cancel()
        await self.ws.close()

    async def send(self, chunk):
        pcm = (np.clip(chunk, -1, 1) * 32767).astype("<i2").tobytes()
        await self.ws.send(json.dumps({"type": "input_audio_buffer.append", "audio": base64.b64encode(pcm).decode()}))

    def _play(self, pcm):
        start = max(self.cursor, self.now())
        if len(pcm) and np.abs(pcm).max() > 0.02 and self.loud_end < self.now() - 0.6:
            start = max(self.cursor, self.now() + 0.15)             # new utterance: 150 ms jitter buffer
        i = int(start * SR); n = max(0, min(len(pcm), len(self.track) - i))
        self.track[i:i + n] = pcm[:n]
        self.cursor = start + len(pcm) / SR
        nf = len(pcm) // CH
        if nf:
            loud = np.where(np.sqrt((pcm[:nf * CH].reshape(nf, CH) ** 2).mean(1)) > LOUD)[0]
            if len(loud): self.loud_end = max(self.loud_end, start + (loud[-1] + 1) * 0.02)

    async def _answer(self, m):
        name, args = m.get("name"), json.loads(m.get("arguments") or "{}")
        self.used.add(name)
        out = self.tools.get(name, {"logged": True})
        self.log(self.name, "function_call", name=name, args=args, output=out)
        await asyncio.sleep(0.2)
        await self.ws.send(json.dumps({"type": "function_call.result", "call_id": m.get("call_id"), "output": json.dumps(out)}))

    async def _receive(self):
        try:
            async for raw in self.ws:
                m = json.loads(raw); ty = m.get("type")
                if ty == "output_audio.delta":
                    self._play(np.frombuffer(base64.b64decode(m["audio"]), "<i2").astype(np.float32) / 32768)
                    continue
                if ty == "interruption":                               # drop what has not been played yet
                    i = int(self.now() * SR); self.track[i:int(self.cursor * SR)] = 0
                    self.cursor = self.now(); self.loud_end = min(self.loud_end, self.now())
                elif ty == "agent_start_talking": self.talking, self.tool_pending, self.start_t = True, False, self.now()
                elif ty == "agent_stop_talking": self.talking, self.stop_t = False, self.now()
                elif ty == "function_call":
                    self.tool_pending = True; asyncio.create_task(self._answer(m)); continue
                self.log(self.name, ty, **{k: v for k, v in m.items() if k not in ("type", "audio")})
                if ty in ("session.closed", "error"): break
        except websockets.ConnectionClosed:
            pass
        self.closed = True


class Clock:
    def __init__(self): self.t0 = time.monotonic(); self.ev = []
    def __call__(self): return time.monotonic() - self.t0
    def log(self, who, kind, **k):
        e = {"t": round(self(), 3), "who": who, "type": kind, **k}; self.ev.append(e)
        if kind in SHOW: print(e, flush=True)


async def ticks(clock, stop):
    """20 ms pacing that never drifts"""
    nxt = clock()
    while not stop():
        yield
        nxt += 0.02; await asyncio.sleep(max(0, nxt - clock()))


def save(out, tracks, clock):
    os.makedirs(out, exist_ok=True)
    n = min(int((clock() + 0.5) * SR), min(len(t) for t in tracks.values()))
    for k, t in tracks.items(): sf.write(os.path.join(out, k + ".wav"), t[:n], SR)
    sf.write(os.path.join(out, "mix.wav"), np.clip(sum(t[:n] for t in tracks.values()), -1, 1), SR)
    json.dump(clock.ev, open(os.path.join(out, "events.json"), "w"), indent=1)
    print("saved", out, round(n / SR, 1), "s")


# ---------- scripted caller vs live agent ----------
async def scripted(a):
    J = json.load(open(a.script)); here = os.path.dirname(os.path.abspath(a.script)); lines = []
    for q in J["lines"]:
        x = None
        if not q.get("hangup"):
            x, sr = sf.read(os.path.join(here, q["wav"]), dtype="float32")
            if sr != SR: sys.exit(f"{q['wav']}: {sr} Hz, needs {SR} (ffmpeg -i in.wav -ar {SR} -ac 1 out.wav)")
            x = x if x.ndim == 1 else x.mean(1)
        lines.append((q["when"], float(q.get("wait", 0.8)), q.get("wav"), x))
    clock = Clock(); C = Call("agent", a.base, a.agent, clock, clock.log, J.get("tools", {}), a.max)
    caller = np.zeros(len(C.track), np.float32)
    async with C:
        step, cur, pos, cpos, line_end, hang = 0, None, 0, 0, 0.0, False
        async for _ in ticks(clock, lambda: C.closed or hang or clock() > a.max):
            t = clock()
            if cur is None and step < len(lines):
                when, wait, f, x = lines[step]
                ended = not C.talking and not C.tool_pending and C.stop_t > line_end and t - max(C.stop_t, C.loud_end) >= (wait if when == "turn" else 0.8)
                barge = when == "cut" and C.talking and C.start_t > line_end and t - C.start_t >= wait
                stuck = line_end > 0 and t - line_end >= 45              # the agent never answered: move on
                if ended or barge or stuck:
                    step += 1
                    if x is None: hang = True; clock.log("caller", "end", reason="hangup"); continue
                    cur, pos, cpos = x, 0, int(t * SR); clock.log("caller", "caller_line", file=f, barge_in=bool(barge))
            chunk = np.zeros(CH, np.float32)
            if cur is not None:
                c = cur[pos:pos + CH]; chunk[:len(c)] = c; pos += CH
                caller[cpos:cpos + CH] = chunk; cpos += CH               # written contiguously: placing by the clock clicks
                if pos >= len(cur): cur, line_end = None, t
            await C.send(chunk)
    save(a.out, {"agent": C.track, "caller": caller}, clock)


# ---------- two live agents ----------
async def pair(a):
    clock = Clock(); tools = json.load(open(a.tools)) if a.tools else {}
    A, B = (Call(n, a.base, i, clock, clock.log, tools, a.max) for n, i in (("a", a.a), ("b", a.b)))
    state = {"done": False, "end": None}

    async def feed(me, other):                     # stream what the other agent is playing right now
        rp = int(clock() * SR) // CH * CH
        async for _ in ticks(clock, lambda: state["done"] or me.closed):
            await me.send(other.track[rp:rp + CH]); rp += CH

    async def referee():
        while not state["done"]:
            await asyncio.sleep(0.25); t = clock()
            if state["end"] is None and set(a.end_tool or []) & (A.used | B.used): state["end"] = t
            quiet = all(t - c.loud_end > 3 and c.cursor < t for c in (A, B))
            why = ("max_time" if t > a.max else "call_closed" if A.closed or B.closed else
                   "end_tool" if state["end"] and ((quiet and t - state["end"] > 3) or t - state["end"] > 25) else None)
            if why: clock.log("referee", "end", reason=why); state["done"] = True
    async with A, B: await asyncio.gather(feed(A, B), feed(B, A), referee())
    save(a.out, {"a": A.track, "b": B.track}, clock)


# ---------- create + publish ----------
def create(a):
    C = json.load(open(a.config)); here = os.path.dirname(os.path.abspath(a.config))
    prompt = C.get("prompt") or open(os.path.join(here, C["prompt_file"])).read()
    ids = []
    for t in C.get("tools", []):
        ids.append(api("POST", a.base, "/tool", json={"definition": {
            "type": "client_tool", "expectsResponse": True, "timeoutMs": 4000, "name": t["name"], "description": t["description"],
            "llmParameters": [{"name": n, "description": d, "type": "text", "required": True} for n, d in t.get("params", {}).items()]}})["data"]["toolId"])
    d = api("POST", a.base, "/agent", json={"name": C["name"], "language": {"switching": {"isEnabled": False}}})["data"]
    aid = d if isinstance(d, str) else d["_id"]
    br = api("GET", a.base, f"/agent/{aid}/branches")["data"]; br = br if isinstance(br, list) else br.get("branches", [])
    br = [x.get("branch", x) for x in br]; b = next((x for x in br if x.get("isDefault")), br[0])["_id"]
    first = C.get("speaks_first", True)
    api("PUT", a.base, f"/agent/{aid}/branches/{b}/draft", json={
        "singlePromptConfig": {"prompt": prompt, "toolRefs": ids}, "firstMessage": C.get("first_message", ""),
        "synthesizer": {"voiceConfig": {"model": C.get("voice_model", "waves_lightning_v3_1_pro"), "voiceId": C["voice"], "gender": C.get("gender", "female")},
                        "speed": 1, "sampleRate": SR},
        "allowInterruptions": True, "interruptionBackoffTimer": 0, "waitForUserToSpeakFirst": not first, "muteUserUntilFirstBotResponse": False,
        "voiceDetectionConfig": {"confidence": 0.7, "minVolume": 0.6, "triggerTimeInSecs": 0.2, "releaseTimeInSecs": 0.8}})
    api("POST", a.base, f"/agent/{aid}/branches/{b}/draft/publish", json={})
    status = "?"
    for _ in range(30):                                                   # publishing is not instant
        status = str(api("GET", a.base, f"/agent/{aid}/branches/{b}/revisions?limit=1")["data"]["revisions"][0].get("status"))
        if status.startswith("published") or "fail" in status: break
        time.sleep(a.poll)
    print(json.dumps({"agent": aid, "status": status}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base", default="https://api.smallest.ai"); s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("create"); q.add_argument("--config", required=True); q.add_argument("--poll", type=float, default=4)
    q = s.add_parser("scripted"); q.add_argument("--agent", required=True); q.add_argument("--script", required=True)
    q.add_argument("--out", required=True); q.add_argument("--max", type=float, default=290)
    q = s.add_parser("pair"); q.add_argument("--a", required=True); q.add_argument("--b", required=True); q.add_argument("--out", required=True)
    q.add_argument("--tools", help="json: tool name -> reply"); q.add_argument("--end-tool", action="append"); q.add_argument("--max", type=float, default=360)
    a = p.parse_args()
    if a.cmd == "create": create(a)
    else: asyncio.run({"scripted": scripted, "pair": pair}[a.cmd](a))
