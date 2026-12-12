"""Build the Orbit Gossip VIDEO-CALL cut from two Nuance Labs studio recordings (tools/orbit_studio.py) — 2026-12-12 sample for Bidhan.
usage (in a work dir holding wave.png, sw.png, x3.png, logo_og.png, hd_disc.png and script_call.json):
  python build_call.py <sonia.webm> <sonia-lines.json|-> <mira.webm> <mira-lines.json|-> <out.mp4>
script_call.json: {"order": [["F",0],["M",0],...], "F": [[spoken, caption], ...], "M": [...]} (F = Sonia, M = Mira; lines in recording order)
Steps: cut each line (speech start - 0.05 s .. speech end + 0.2 s + a short natural pause), timed words (Nuance transcript if present,
else spread by length), faces as rounded tiles (speaking = the line's own footage, listening = idle footage, ping-pong), scenes via
render_014call.py, voice cleaned (high-pass, presence EQ, compression, loudness -16 LUFS) with the music ~18 dB under and soft SFX."""
import json, os, sys, subprocess, math
import numpy as np, soundfile as sf
P = os.path.dirname(os.path.abspath(__file__))
SW, LW, SM, LM, OUT = sys.argv[1:6]
SR = 48000; FPS = 30; END = 1.5
TILE = {"F": (20, 1200, 515, 440), "M": (545, 1200, 515, 440)}
SC = json.load(open("script_call.json"))
rng = np.random.default_rng(7)


def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def load(webm, lines_json, who):
    ff("-i", webm, "-vf", "fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", f"{who}.mkv")
    ff("-i", webm, "-vn", "-ac", "1", "-ar", str(SR), f"{who}.wav")
    a, _ = sf.read(f"{who}.wav")
    L = json.load(open(lines_json)) if lines_json != "-" else None
    return a, L


def speech_bounds(a, s0, s1):
    seg = a[int(s0 * SR):int(s1 * SR)]
    env = np.convolve(np.abs(seg), np.ones(480) / 480, "same"); thr = max(0.012 * env.max(), 0.002)
    idx = np.where(env > thr)[0]
    return s0 + idx[0] / SR, s0 + idx[-1] / SR


def transcript_turns(L):
    tr = (L or {}).get("transcript")
    if not tr: return None
    turns = tr.get("turns") if isinstance(tr, dict) else tr
    if not isinstance(turns, list): return None
    return [t for t in turns if t.get("role") == "assistant" and t.get("words")]


rec = {}
for who, webm, lj in (("F", SW, LW), ("M", SM, LM)):
    a, L = load(webm, lj, who)
    lines = (L or {}).get("lines") if L else None
    if not lines: lines = json.load(open(f"windows_{who}.json"))          # fallback: [{"send":..,"done":..}, ...]
    rec[who] = {"a": a, "lines": lines, "turns": transcript_turns(L), "dur": len(a) / SR}

# ---- cut every line ----
meta, cuts = [], []
for n, (who, k) in enumerate(SC["order"]):
    R = rec[who]; ln = R["lines"][k]
    nxt = R["lines"][k + 1]["send"] if k + 1 < len(R["lines"]) else min(R["dur"], ln["done"] + 3.0)
    st, en = speech_bounds(R["a"], ln["send"], nxt)
    last = n == len(SC["order"]) - 1
    pause = 0.0 if last else float(rng.uniform(0.32, 0.55))
    a0, a1 = st - 0.05, en + 0.2 + pause
    spoken, cap = SC[who][k]
    words = None; T = R["turns"]
    if T:   # Nuance's timed words for this line (one turn may hold every line): those starting between this send and the next
        tw = [w for turn in T for w in turn["words"] if ln["send"] <= w["start"] < nxt]
        ws = spoken.split()
        if tw:
            w0 = tw[0]["start"]; nT = len(tw)
            # script words onto Nuance's word times (counts can differ, e.g. "B-flat" vs "B flat"): proportional index map
            words = []
            for j, x in enumerate(ws):
                q = min(nT - 1, round(j * (nT - 1) / max(1, len(ws) - 1))); w = tw[q]
                words.append([x, round(st - a0 + w["start"] - w0, 3), round(st - a0 + w["end"] - w0, 3)])
    if not words:
        ws = spoken.split(); wl = [len(x) + 1.5 for x in ws]; tot = sum(wl); t = st - a0; words = []
        for x, l in zip(ws, wl):
            d = (en - st) * l / tot; words.append([x, round(t, 3), round(t + d * 0.9, 3)]); t += d
    seg = R["a"][int(a0 * SR):int(a1 * SR)].copy()
    fade = int(0.08 * SR); seg[-fade:] *= np.linspace(1, 0, fade)
    sf.write(f"l{n}.wav", seg, SR)
    meta.append({"dur": round(len(seg) / SR, 3), "cap": cap, "speaker": who, "words": words})
    cuts.append({"who": who, "a0": a0, "dur": len(seg) / SR, "st": st, "en": en})
    print(n, who, f"{a0:.2f}+{len(seg)/SR:.2f}s pause {pause:.2f}")
json.dump(meta, open("meta.json", "w"))
TOTAL = sum(m["dur"] for m in meta) + END

# ---- idle (listening) footage per persona: stretches with no speech ----
def idle_pool(who):
    R = rec[who]; a = R["a"]; env = np.convolve(np.abs(a), np.ones(960) / 960, "same"); thr = max(0.012 * env.max(), 0.002)
    quiet = env < thr; segs = []; i = int(1.0 * SR)
    while i < len(a):
        if quiet[i]:
            j = i
            while j < len(a) and quiet[j]: j += 1
            if (j - i) / SR > 1.0: segs.append((i / SR + 0.25, j / SR - 0.25))
            i = j
        else: i += 1
    return sorted(segs, key=lambda s: -(s[1] - s[0]))


def tile_vf(who):
    x, y, w, h = TILE[who]; r = 16
    ch = int(704 * h / w) // 2 * 2
    alpha = (f"if(lt(X,{r})*lt(Y,{r}),if(lte(hypot({r}-X,{r}-Y),{r}),255,0),"
             f"if(gt(X,W-{r})*lt(Y,{r}),if(lte(hypot(X-(W-{r}),{r}-Y),{r}),255,0),"
             f"if(lt(X,{r})*gt(Y,H-{r}),if(lte(hypot({r}-X,Y-(H-{r})),{r}),255,0),"
             f"if(gt(X,W-{r})*gt(Y,H-{r}),if(lte(hypot(X-(W-{r}),Y-(H-{r})),{r}),255,0),255))))")
    return f"crop=704:{ch}:0:(in_h-{ch})/3,scale={w}:{h},format=yuva420p,geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='{alpha}'"


def track(who):
    pool = idle_pool(who); print(who, "idle pool", [(round(a, 1), round(b, 1)) for a, b in pool[:4]])
    pieces = []; t = 0.0; cur = [0, pool[0][0], 1]          # pool index, position, direction
    def idle(d):
        nonlocal cur
        while d > 0.04:
            i, pos, dr = cur; s0, s1 = pool[i]
            room = (s1 - pos) if dr > 0 else (pos - s0)
            take = min(d, room)
            if take < 0.15:
                cur = [i, pos, -dr]; continue                    # ping-pong at the ends
            pieces.append((pos if dr > 0 else pos - take, take, dr < 0))
            cur = [i, pos + dr * take, dr]; d -= take
    for c in cuts:
        if c["who"] == who: pieces.append((c["a0"], c["dur"], False))
        else: idle(c["dur"])
    idle(END + 0.2)
    vf = tile_vf(who); files = []
    for j, (s, d, rev) in enumerate(pieces):
        f = f"tr_{who}_{j}.mov"; files.append(f)
        ff("-ss", f"{s:.3f}", "-i", f"{who}.mkv", "-t", f"{d:.3f}", "-an", "-vf", vf + (",reverse" if rev else "") + ",fps=30", "-c:v", "png", f)
    open(f"tr_{who}.txt", "w").write("".join(f"file {f}\n" for f in files))
    ff("-f", "concat", "-i", f"tr_{who}.txt", "-c", "copy", f"track_{who}.mov")

track("F"); track("M")

# ---- frames ----
N = math.ceil(TOTAL * FPS); q = (N + 3) // 4; procs = []
for k in range(4):
    procs.append(subprocess.Popen([sys.executable, f"{P}/render_014call.py", "full", str(k * q), str(min(N, (k + 1) * q)), f"c{k}.mp4"]))
for p in procs: p.wait()
open("list.txt", "w").write("".join(f"file c{k}.mp4\n" for k in range(4)))
ff("-f", "concat", "-i", "list.txt", "-c", "copy", "v.mp4")

# ---- audio: crisp voice, quiet bed ----
subprocess.run([sys.executable, f"{P}/audio2.py", "0", "3", "112"], check=True, env={**os.environ, "STEMS": "1"})
st = np.load("stems.npz"); n = len(st["music"]); sr0 = int(st["sr"])
voice = np.concatenate([sf.read(f"l{i}.wav")[0] for i in range(len(meta))])
sf.write("voice_raw.wav", voice, SR)
ff("-i", "voice_raw.wav", "-af", "highpass=f=85,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1.4:g=3.5,equalizer=f=9000:t=q:w=1:g=1.5,"
   "acompressor=threshold=-22dB:ratio=3:attack=4:release=90:makeup=4,loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", str(sr0), "-ac", "1", "voice.wav")
v, _ = sf.read("voice.wav"); v = np.pad(v, (0, max(0, n - len(v))))[:n]
rms = lambda x: float(np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))) if np.any(np.abs(x) > 1e-4) else 1e-9
music = st["music"] / rms(st["music"]) * rms(v) * 0.12          # ~18 dB under the voice
sfx = st["sfx"] / (np.max(np.abs(st["sfx"])) + 1e-9) * 0.12
mix = v + music + sfx
mix = np.tanh(mix / 0.95) * 0.95
sf.write("mix_call.wav", np.stack([mix, mix], 1), sr0)

x0, y0 = TILE["F"][:2]; x1, y1 = TILE["M"][:2]
ff("-i", "v.mp4", "-i", "track_F.mov", "-i", "track_M.mov", "-i", "mix_call.wav", "-filter_complex",
   f"[0:v][1:v]overlay={x0}:{y0}:eof_action=pass[a];[a][2:v]overlay={x1}:{y1}:eof_action=pass[v]",
   "-map", "[v]", "-map", "3:a", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "5200k", "-maxrate", "6000k", "-bufsize", "10M",
   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT)
print("done", OUT, round(TOTAL, 2))
