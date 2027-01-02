"""mix_press.py (2027-01-02, video 037, press-conference framework): voice + dry pizzicato + room murmur + camera shutters + a few soft effects, all original numpy synthesis.
cues.json: {"total": s, "silence": [[t0, t1], ...] (music drops out), "hits": [[kind, t, gain], ...]}; kinds: shutter roar thump gulp blip pass powerdown crickets rise
usage (work dir with meta.json + l*.wav + cues.json): python mix_press.py -> mix.wav"""
import json, numpy as np, soundfile as sf
SR = 44100; C = json.load(open("cues.json")); T = C["total"]; N = int(T * SR); t = np.arange(N) / SR; rng = np.random.default_rng(3)
L = lambda d: np.arange(int(d * SR)) / SR; hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def put(b, at, x):
    s = max(0, int(at * SR)); e = min(N, s + len(x))
    if s < N: b[s:e] += x[:e - s]
def lp(a, f0): F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); return np.fft.irfft(F / np.sqrt(1 + (f / f0) ** 4), len(a))
v = np.zeros(N); pos = 0.0
for i, m in enumerate(json.load(open("meta.json"))): a, _ = sf.read(f"l{i}.wav"); put(v, pos, a); pos += m["dur"]
v = v / np.abs(v).max() * .92; rv = sum(np.concatenate([np.zeros(int(.041 * SR * k)), v[:-int(.041 * SR * k)]]) * .05 / k for k in (1, 2, 3)); v = v + lp(rv, 2500)
def pizz(n, a):    # soft plucked string: quick decay, few harmonics
    x = L(.5); f = hz(n); return a * np.exp(-x * 11) * (np.sin(2 * np.pi * f * x) + .45 * np.sin(4 * np.pi * f * x) * np.exp(-x * 8) + .18 * np.sin(6 * np.pi * f * x) * np.exp(-x * 14)) * np.clip(x / .003, 0, 1)
mu = np.zeros(N); bt = 60 / 98     # dry, slightly pompous pattern in F major: bass on 1 and 3, little answers in between
bars = [(41, (60, 65, 69, 65)), (38, (57, 62, 65, 62)), (43, (58, 62, 67, 62)), (36, (58, 60, 64, 60))]
for b in range(int(T / (4 * bt)) + 1):
    r, n4 = bars[b % 4]; s = b * 4 * bt
    put(mu, s, pizz(r, .55)); put(mu, s + 2 * bt, pizz(r + 7, .42))
    for k, n in enumerate(n4): put(mu, s + (k + .5) * bt, pizz(n, .17)); put(mu, s + (k + .5) * bt + bt / 3, pizz(n + (3 if k % 2 else 0), .07))
pad = sum(a * np.sin(2 * np.pi * hz(n) * d * t + p) for n, a, d, p in ((29, .35, 1, 0), (41, .28, 1.002, 1), (48, .16, .999, 2), (57, .07, 1.001, 3))) * (.8 + .2 * np.sin(2 * np.pi * .11 * t))
g = np.ones(N)
for a, b in C["silence"]: g *= 1 - np.clip((t - a) / .25, 0, 1) * np.clip((b - t) / .15, 0, 1)
bed = mu / np.abs(mu).max() * .30 * g + pad * .085 * (.35 + .65 * g)
fx = np.zeros(N)
mur = lp(rng.standard_normal(N), 620) - lp(rng.standard_normal(N), 140) * .3; env = lp(np.abs(rng.standard_normal(N)), 3.0); env = (env - env.min()) / np.ptp(env); mur = mur / np.abs(mur).max() * (.35 + .65 * env)      # a room full of people, far away
for a, b in C.get("room", []): mg = np.clip((t - a) / .12, 0, 1) * np.clip((b - t) / .12, 0, 1); fx += mur * mg * .075
for k, at, a in C["hits"]:
    if k == "shutter":      # SLR: mirror slap, then curtain
        for d_, g_ in ((0, 1), (.055, .7)): x = L(.045); n = rng.standard_normal(len(x)); n = n - lp(n, 1500); put(fx, at + d_, a * g_ * n / np.abs(n).max() * np.exp(-x * 95))
    if k == "roar": x = L(2.6); n = lp(rng.standard_normal(len(x)), 260); put(fx, at, a * n / np.abs(n).max() * np.clip(x / .35, 0, 1) * np.clip((2.6 - x) / .5, 0, 1))
    if k == "thump": x = L(1.3); put(fx, at, a * np.exp(-x * 3.6) * np.sin(2 * np.pi * (36 * x + 55 / 11 * (1 - np.exp(-x * 11)))))
    if k == "gulp": x = L(.26); f = 330 * np.exp(-x * 7) + 70; put(fx, at, a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9) * np.clip(x / .01, 0, 1))
    if k == "blip": x = L(.25); put(fx, at, a * np.sin(2 * np.pi * 880 * x) * np.exp(-x * 20))
    if k == "pass": x = L(.9); n = lp(rng.standard_normal(len(x)), 500); put(fx, at - .4, a * n / np.abs(n).max() * np.sin(np.pi * x / .9) ** 3)
    if k == "powerdown": x = L(1.3); f = 190 * np.exp(-x * 2.1) + 24; put(fx, at, a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip((1.3 - x) / .5, 0, 1) * np.clip(x / .05, 0, 1))
    if k == "crickets":
        for j in range(3):
            x = L(.16); put(fx, at + j * .3, a * np.sin(2 * np.pi * 4300 * x) * (np.sin(2 * np.pi * 19 * x) ** 2) * np.sin(np.pi * x / .16))
    if k == "rise": x = L(1.1); n = lp(rng.standard_normal(len(x)), 900); put(fx, at, a * n / np.abs(n).max() * (x / 1.1) ** 2 * np.clip((1.1 - x) / .06, 0, 1))
e = np.convolve(np.abs(v), np.ones(4410) / 4410, "same"); duck = np.convolve(1 - .5 * np.clip(e / .05, 0, 1), np.ones(6615) / 6615, "same")
out = v + bed * duck + fx * (.45 + .55 * duck); n = int(.7 * SR); out[-n:] *= np.linspace(1, 0, n); out *= .95 / np.abs(out).max(); sf.write("mix.wav", np.stack([out, out], 1), SR); print("mix", round(T, 2))
