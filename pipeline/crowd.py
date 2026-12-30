"""crowd.py (2026-12-30, video 034 sports framework): adds a synthetic stadium crowd bed + cheers + referee whistles to mix.wav.
crowd.json: {"cheers": [t...], "whistle": [t...]}; usage: python crowd.py [bed_gain] -> rewrites mix.wav (original kept as mix_nocrowd.wav)"""
import json, sys, os, numpy as np, soundfile as sf
a, SR = sf.read("mix_nocrowd.wav" if os.path.exists("mix_nocrowd.wav") else "mix.wav")
if not os.path.exists("mix_nocrowd.wav"): sf.write("mix_nocrowd.wav", a, SR)
N = len(a); t = np.arange(N) / SR; rng = np.random.default_rng(9); g = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * ((f > lo) & (f < hi)) * (1 / (1 + (f / 2500) ** 2)), len(x))
bed = sum(band(rng.normal(0, 1, N), 250, 4000) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.13 + 0.07 * k) * t + k)) for k in range(4))
bed /= np.abs(bed).max(); env = np.full(N, 0.035)
C = json.load(open("crowd.json"))
for c in C["cheers"]: env += 0.11 * np.clip((t - c + .05) / .25, 0, 1) * np.exp(-np.clip(t - c - .2, 0, None) / .9)
crowd = bed * env * g
for w in C.get("whistle", []):
    m = (t >= w) & (t < w + .45); tt = t[m] - w
    crowd[m] += 0.10 * np.sin(2 * np.pi * (2900 + 120 * np.sign(np.sin(2 * np.pi * 28 * tt))) * tt) * np.clip(tt / .02, 0, 1) * np.clip((.45 - tt) / .05, 0, 1)
crowd[-int(1.6 * SR):] *= np.linspace(1, 0, int(1.6 * SR))
out = a + (crowd[:, None] if a.ndim > 1 else crowd); out *= 0.95 / np.abs(out).max(); sf.write("mix.wav", out, SR); print("crowd added")
