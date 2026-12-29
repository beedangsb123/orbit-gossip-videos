"""sound for photoreal sample 001: two voices, low drone, soft wind, and NASA's REAL dust devil recording (Perseverance SuperCam, 27 Sep 2021) in the "recorded on Mars" shot.
usage (work dir with vo/, rv/25657.wav): python mix.py -> mix.wav"""
import os, sys, numpy as np, soundfile as sf
sys.argv = [sys.argv[0], 'none']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R, cine as K
SR = 44100; N = int(R.TOT * SR); t = np.arange(N) / SR; ST, EN = R.ST, R.EN; v = np.zeros(N)
for i in range(len(ST)): a, _ = sf.read(f'vo/l{i}.wav'); s = int(ST[i] * SR); v[s:s + len(a)] += a[:N - s]
rv = sum(np.concatenate([np.zeros(int(.041 * SR) * k), v[:-int(.041 * SR) * k]]) * .05 / k for k in (1, 2, 3)); v = v + K.lp(rv, 2200)
b = np.zeros(N)
def bed(k, t0, t1, g, cut=None, sp=1.0, fi=.6, fo=.6):
    x = K.load_sfx(k); x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x); L = int((t1 - t0) * SR); y = np.zeros(L + len(x)); xf = len(x) // 4; w = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / xf); p = 0
    while p < L: y[p:p + len(x)] += x * w; p += len(x) - xf
    y = y[:L]; a, c = int(fi * SR), int(fo * SR); y[:a] *= np.linspace(0, 1, a); y[-c:] *= np.linspace(1, 0, c); y = K.lp(y, cut) if cut else y; s = int(t0 * SR); b[s:s + L] += g * y[:N - s]
def hit(k, t0, g, sp=1.0, cut=None):
    x = K.load_sfx(k); x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x); x = K.lp(x, cut) if cut else x; s = int(t0 * SR); e = min(N, s + len(x)); b[s:e] += g * x[:e - s]
sh = {n: (a, c) for n, a, c in R.SH}; A = lambda n: sh[n][0]; Z = lambda n: sh[n][1]
bed('wind', 0, A('L') + .3, .13, 700, .8, .05, .8); bed('wind', A('C'), A('Dd') + .2, .16, 1400, .9); bed('wind', A('E'), A('F') + .3, .26, 2600, 1.0); bed('wind', A('F'), A('H2') + .4, .12, 1200, 1.1)
bed('wind', EN[7] - .2, A('H2') + .5, .30, 3000, .75, 1.2, .7); hit('whoosh', EN[7] + .55, .24, .55, 2500); hit('boom', EN[7] + 1.05, .42, .7); hit('boom', 0.02, .42, .8); hit('boom', A('J') + .02, .34, .9)
bed('wind', A('J'), A('K') + .3, .10, 900); bed('wind', A('Z'), R.TOT, .12, 900, .9, .4, 1.2)
# the real recording, clearly on its own: music and other wind step back
m, sr = sf.read('rv/25657.wav'); m = m.mean(1); t0 = A('L') + .1; t1 = A('Z') + .25; q = np.array([R.MARS(x) for x in (t0, t1)]); seg = m[int(q[0] * sr):int(q[1] * sr)]; seg = np.interp(np.arange(0, len(seg) - 1, sr / SR), np.arange(len(seg)), seg)
g = np.sqrt(np.convolve(seg ** 2, np.ones(4410) / 4410, 'same')); seg = seg / (g.max() + 1e-9); seg = np.tanh(seg * 1.6) / 1.6 * .30; k = int(.25 * SR); seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k); mars = np.zeros(N); s = int(t0 * SR); mars[s:s + len(seg)] += seg[:N - s]
# slow drone + a sparse low pulse
dr = [[0, [38, 45, 50], 1.0], [A('C'), [38, 45, 53, 57], 1.25], [A('Dd'), [36, 43, 51], .9], [A('E'), [34, 41, 50, 53], 1.1], [A('F'), [38, 45, 50, 57], 1.0], [A('G'), [37, 44, 50], 1.0], [ST[7], [26, 38, 44, 50], 1.5], [A('H2'), [38, 45], .55],
      [A('J'), [38, 45, 50, 53, 57], 1.4], [A('K'), [34, 41, 50, 53, 58], 1.25], [A('L'), [38], .30], [A('Z'), [38, 45, 50, 54, 57], 1.3]]
d = np.zeros(N)
for j, (a, notes, gg) in enumerate(dr):
    e = dr[j + 1][0] if j + 1 < len(dr) else R.TOT; env = np.clip((t - a) / 1.1, 0, 1) * np.clip((e + .8 - t) / 1.0, 0, 1)
    for q, n in enumerate(notes):
        f = 440 * 2 ** ((n - 69) / 12)
        for det, am in ((1, 1), (1.003, .7), (2.001, .28), (3.0, .10)): d += gg * env * am / (1 + .3 * q) * np.sin(2 * np.pi * f * det * t + q) * (.8 + .2 * np.sin(2 * np.pi * (.07 + .03 * q) * t + q))
for x in np.arange(A('C'), A('H2'), 1.5):
    if x < A('F') or x > A('F'): u = t - x; w = (u > 0) & (u < .5); d[w] += 3.2 * np.sin(2 * np.pi * 52 * u[w]) * np.exp(-u[w] * 11)
e = np.convolve(np.abs(v), np.ones(4410) / 4410, 'same'); duck = np.convolve(1 - .5 * np.clip(e / .05, 0, 1), np.ones(8820) / 8820, 'same')
o = v * 1.0 + (b * .55 + .020 * d) * duck + mars * (1 - .25 * np.clip(e / .05, 0, 1)); o[-int(1.0 * SR):] *= np.linspace(1, 0, int(1.0 * SR)) ** 1.4; o = o / np.abs(o).max() * .9
sf.write('mix.wav', np.stack([o, o], 1), SR); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
i = v ** 2 > 1e-5; print('voice', round(db(v[e > .02]), 1), 'bed under voice', round(db(((b * .55 + .02 * d) * duck)[e > .02]), 1), 'eat', round(db(o[int((EN[7] + .3) * SR):int((ST[8] - .1) * SR)]), 1), 'mars', round(db(o[int((EN[11]) * SR):int(ST[12] * SR)]), 1))
