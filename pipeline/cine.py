"""cine.py (added 2026-12-27, video 040, first SOLO "YOU ARE THE ..." film) — the cinematic toolkit:
  dolly(img, depth, t...)  2.5-D camera move on ONE still: a smooth depth map makes near things grow faster than far ones
  clip(dir/file)           AI or real clip with fractional-speed frame blending (slow motion without stutter)
  dust / grade / lift      drifting particles, grain + vignette, and an automatic lift so dark frames never have a black edge band
  words(c, ...)            small clean white captions, phrase by phrase, no stickers
  mix(...)                 beds (room, wind) + hits + slow drone, ducked under one voice; writes mix.wav for check_levels/check_final
Gaps between lines are DESIGNED here (pad_lines) instead of squeezed out: silence is part of the format."""
import json, math, os, subprocess, glob
import numpy as np, cv2, soundfile as sf
from engine import text, text_w, W, H, ease, fbm
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_rng = np.random.default_rng(7)
_P = _rng.random((170, 6))
_HZ = cv2.resize(np.asarray(fbm(480, 540, seed=5), np.float32)[:480, :540], (W * 2, H * 2))
_HZ = (_HZ - _HZ.min()) / (np.ptp(_HZ) + 1e-6)
_GR = [_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(4)]


def pad_lines(gaps, pre):
    """append designed silence to each l{i}.wav (once: originals kept in raw/) and update meta.json"""
    os.makedirs("raw", exist_ok=True); meta = json.load(open("raw/meta.json" if os.path.exists("raw/meta.json") else "meta.json"))
    if not os.path.exists("raw/meta.json"): json.dump(meta, open("raw/meta.json", "w"))
    for i, m in enumerate(meta):
        r = f"raw/l{i}.wav"
        if not os.path.exists(r): os.rename(f"l{i}.wav", r)
        a, sr = sf.read(r); a = np.concatenate([a, np.zeros((int(gaps[i] * sr),) + a.shape[1:])]); sf.write(f"l{i}.wav", a, sr); m["dur"] = len(a) / sr
    json.dump(meta, open("meta.json", "w"), ensure_ascii=False)


def still(path, sharpen=0.6):
    a = cv2.imread(path)[:, :, ::-1]; s = max(W / a.shape[1], H / a.shape[0])
    a = cv2.resize(a, (math.ceil(a.shape[1] * s), math.ceil(a.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    return np.clip(a + sharpen * (a - cv2.GaussianBlur(a, (0, 0), 2.2)), 0, 255)


def depth(blobs, floor=None, blur=45):
    """near map 0..1 from ellipses (cx, cy, rx, ry, value) in 0..1 frame units + floor=(y0, y1): ramps 0->1 between them"""
    d = np.zeros((H, W), np.float32)
    if floor: d = np.clip((_yy / H - floor[0]) / (floor[1] - floor[0]), 0, 1)
    for cx, cy, rx, ry, v in blobs: d = np.maximum(d, v * (((_xx / W - cx) / rx) ** 2 + ((_yy / H - cy) / ry) ** 2 < 1))
    return cv2.GaussianBlur(d, (0, 0), blur)


def dolly(img, dep, z=0.1, dx=0.0, dy=0.0, base=1.03, c=(0.5, 0.5), rot=0.0):
    """z = how far the camera has moved in (near parts scale by 1+z, far parts by 1+0.35z); dx/dy = sideways slide in px (near moves more)"""
    k = base * (1 + z * (0.35 + 0.65 * dep)); cx, cy = c[0] * W, c[1] * H; x, y = _xx - cx, _yy - cy
    if rot: x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
    p = 0.3 + 0.7 * dep; ox, oy = (img.shape[1] - W) / 2, (img.shape[0] - H) / 2
    return cv2.remap(img, (cx + ox + x / k + dx * p).astype(np.float32), (cy + oy + y / k + dy * p).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class clip:
    def __init__(self, path, fps=25, fill=False):
        """fill=True (2026-12-28, 041): a landscape (16:9) clip is scaled to cover the 9:16 frame and centre-cropped instead of stretched"""
        d = "fr_" + os.path.basename(path).split(".")[0]; self.fps = fps
        vf = f"scale=-2:{H}:flags=lanczos,crop={W}:{H}" if fill else f"scale={W}:{H}:flags=lanczos"
        if not os.path.isdir(d): os.makedirs(d); subprocess.check_call(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-q:v", "2", d + "/%04d.jpg"])
        self.f = sorted(glob.glob(d + "/*.jpg")); self.c = {}

    def g(self, i):
        i = min(max(i, 0), len(self.f) - 1)
        if i not in self.c:
            if len(self.c) > 6: self.c.clear()
            self.c[i] = cv2.imread(self.f[i])[:, :, ::-1].astype(np.float32)
        return self.c[i]

    def at(self, t):
        x = t * self.fps; i = int(x); u = x - i
        return self.g(i) if u < 0.02 else self.g(i) * (1 - u) + self.g(i + 1) * u


def tilt(img, y):
    """window of a tall still; y = 0 top .. 1 bottom (sub-pixel)"""
    return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, -y * (img.shape[0] - H)]]), (W, H), flags=cv2.INTER_LINEAR)


def zoomed(a, z, c=(0.5, 0.5)):
    return cv2.warpAffine(a, np.float32([[z, 0, c[0] * W * (1 - z)], [0, z, c[1] * H * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)


def dust(a, t, col=(255, 220, 160), amt=1.0, n=170, wind=(10, -14)):
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, y, s, ph, v, b in _P[:n]:
        px = (x * W + t * wind[0] * (0.5 + 2 * v) + 26 * math.sin(t * 0.6 + ph * 9)) % W; py = (y * H + t * wind[1] * (0.5 + 2 * v) + 18 * math.sin(t * 0.5 + ph * 5)) % H
        cv2.circle(m, (int(px / 2 * 16), int(py / 2 * 16)), int((0.6 + 2.6 * s ** 4) * 16), (0.25 + 0.6 * b) * (0.6 + 0.4 * math.sin(t * 1.7 + ph * 20)), -1, cv2.LINE_AA, 4)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.0), (W, H))[..., None]
    return a + m * np.float32(col) * 0.75 * amt


def grade(a, t, vign=0.28, grain=5.0, lift=33.0, tint=(150, 140, 135)):
    g = cv2.resize(_GR[int(t * 24) % 4], (W, H))[..., None]
    r2 = ((_xx / W - 0.5) ** 2 + 0.7 * (_yy / H - 0.5) ** 2)[..., None]
    a = a * (1 - vign * 1.6 * r2) + g * grain
    ox, oy = int((t * 14) % W), int((t * 9) % H); hz = _HZ[oy:oy + H, ox:ox + W]
    for band, ramp in ((a[:150], np.clip(1 - _yy / 520, 0, 1)), (a[-150:], np.clip(1 - (H - _yy) / 520, 0, 1)), (a[:, :60], np.clip(1 - _xx / 260, 0, 1)), (a[:, -60:], np.clip(1 - (W - _xx) / 260, 0, 1))):
        need = lift - float(band.mean())
        if need > 0: a = a + (ramp * (0.35 + 1.3 * hz) * need * 1.25)[..., None] * (np.float32(tint) / 142)
    return np.clip(a, 0, 255)


def edge_texture(a, t, need=13.0, depth=320):
    """2026-12-28 (041): a flat blue sky or a black night sky fails check_edges (std < 6 in the top/bottom 150 px) even when the
    mean is fine. Where a band is too smooth, fold drifting fbm haze into it, fading to zero `depth` px from the edge."""
    ox, oy = int((t * 11) % W), int((t * 7) % H); hz = _HZ[oy:oy + H, ox:ox + W] - 0.5
    for sl, ramp in ((slice(0, 150), np.clip(1 - _yy / depth, 0, 1)), (slice(H - 150, H), np.clip(1 - (H - _yy) / depth, 0, 1))):
        sd = float(a[sl].mean(2).std())
        if sd < need: a = a + (ramp * hz * (need - sd) * 9.0)[..., None] * (0.6 + 0.4 * a.mean((0, 1)) / max(1.0, a.mean()))
    return a


def words(c, ws, t, y=1430, size=62, hold=0.5, col=(1, 1, 1)):
    """phrase captions: white (or the speaker's colour, 2026-12-28 two-voice cine), soft shadow; a phrase = up to 5 words or until punctuation"""
    ph, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) == 5 or w[0][-1] in ".?!," or w[0].endswith('."'): ph.append(cur); cur = []
    if cur: ph.append(cur)
    act = [p for p in ph if p[0][1] <= t + 0.04]
    if not act or t > act[-1][-1][2] + hold + 0.35: return
    p = act[-1]; a = min(1, max(0, (t - p[0][1] + 0.04) / 0.14)) * min(1, max(0, (p[-1][2] + hold + 0.35 - t) / 0.3))
    s = " ".join(w[0] for w in p); sz = min(size, size * 880 / max(1, text_w(c, s, size)))
    c.push_group(); text(c, s, W / 2, y, sz, col=col, stroke=7); c.pop_group_to_source(); c.paint_with_alpha(a)


# ---------------- sound ----------------
def load_sfx(k):
    a, sr = sf.read(f"{HERE}/sfx/{k}.wav"); a = a.mean(1) if a.ndim > 1 else a
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    return a / (np.abs(a).max() + 1e-9)


def lp(a, hz):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); return np.fft.irfft(F / np.sqrt(1 + (f / hz) ** 4), len(a))


def mix(total, offset, beds, hits, drone, voice_db=-15.0):
    """beds: [kind, t0, t1, gain, lowpass|None] looped with cross-fades; hits: [kind, t, gain, speed]; drone: [[t0, [midi...], gain], ...]"""
    N = int(total * SR); t = np.arange(N) / SR; v = np.zeros(N); meta = json.load(open("meta.json")); pos = offset
    for i, m in enumerate(meta):
        a, sr = sf.read(f"l{i}.wav"); a = a.mean(1) if a.ndim > 1 else a
        if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
        n = SR // 20; r = np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)); act = r[r > 0.25 * r.max()]
        a = a * 10 ** (np.clip(voice_db - 20 * np.log10(np.sqrt((act ** 2).mean())), -12, 14) / 20); s = int(pos * SR); e = min(N, s + len(a)); v[s:e] += a[:e - s]; pos += m["dur"]
    v = np.tanh(v * 1.15) / 1.02
    d = int(0.045 * SR); rv = sum(np.concatenate([np.zeros(d * k), v[:-d * k]]) * 0.07 / k for k in (1, 2, 3, 5)); v = v + lp(rv, 2500)      # a little stone-hall air
    b = np.zeros(N); fade = int(0.7 * SR)
    for k, t0, t1, g, cut in beds:
        x = load_sfx(k); L = int((t1 - t0) * SR); y = np.zeros(L + len(x)); xf = min(int(0.4 * SR), len(x) // 3); w = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / xf); p = 0
        while p < L: y[p:p + len(x)] += x * w; p += len(x) - xf
        y = y[:L]; f2 = min(fade, L // 2); y[:f2] *= np.linspace(0, 1, f2); y[-f2:] *= np.linspace(1, 0, f2)
        if cut: y = lp(y, cut)
        s = int(t0 * SR); e = min(N, s + L); b[s:e] += g * y[:e - s]
    for k, t0, g, sp in hits:
        x = load_sfx(k); x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x); s = int(t0 * SR); e = min(N, s + len(x)); b[s:e] += g * x[:e - s]
    m = np.zeros(N)
    for j, (t0, notes, g) in enumerate(drone):
        t1 = drone[j + 1][0] if j + 1 < len(drone) else total; env = np.clip((t - t0) / 1.4, 0, 1) * np.clip((t1 + 0.9 - t) / 1.2, 0, 1)
        for q, n in enumerate(notes):
            f = 440 * 2 ** ((n - 69) / 12)
            for det, am in ((1, 1), (1.003, 0.7), (2.001, 0.22), (3.0, 0.07)): m += g * env * am / (1 + 0.35 * q) * np.sin(2 * np.pi * f * det * t + q) * (0.8 + 0.2 * np.sin(2 * np.pi * (0.07 + 0.03 * q) * t + q))
    e = np.convolve(np.abs(v), np.ones(4410) / 4410, "same"); duck = np.convolve(1 - 0.5 * np.clip(e / 0.05, 0, 1), np.ones(8820) / 8820, "same")
    out = v + (b + 0.05 * m) * duck; out[-int(1.6 * SR):] *= np.linspace(1, 0, int(1.6 * SR)) ** 1.5
    F = np.fft.rfft(out); f = np.fft.rfftfreq(len(out), 1 / SR); out = np.fft.irfft(F * 10 ** (-5.5 / 20 * (0.5 + 0.5 * np.tanh((f - 4500) / 1500))), len(out))      # soft top end (no harsh hiss)
    out = np.tanh(out / np.percentile(np.abs(out), 99.9) * 0.9); out *= 0.95 / np.abs(out).max(); sf.write("mix.wav", np.stack([out, out], 1), SR)
    json.dump({"total": total, "voice_offset": offset, "events": []}, open("events.json", "w"))
