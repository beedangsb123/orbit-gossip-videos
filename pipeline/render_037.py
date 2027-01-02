"""Orbit Gossip 037 — Space Scandals: "PRESS CONFERENCE" — Pluto takes questions about 2006. Photoreal.
Framework: PRESS CONFERENCE (M = Pluto, dry wounded British uk_m_pluto; F = American reporter us_f_reporter). Free voices (Qwen3-TTS).
Gag: Pluto sits behind a bank of microphones (own Blender render, pipeline/blender_mics.py); the press corps = NASA's real Deep Space Network dishes, bright cuts between the dark ones.
Facts: NASA Science "Pluto: Facts" (248-year orbit, discovered 1930, reclassified 2006, average -387 F); IAU press release iau0603 (24 Aug 2006, "has not cleared the neighbourhood around its orbit");
NASA history "15 years ago: New Horizons launched" (19 Jan 2006; 14 Jul 2015); NASA Science "Kuiper Belt: Facts" (millions of small icy objects, "King of the Kuiper Belt"). 2006 - 1930 = 76 years = 31 % of one 248-year lap.
Work dir: ld/ (PIA11709 landing movie 0-47 s) bl/ (same, from 75 s) fl/ (PIA21863 flyover from 40 s) io/ (SVS 4370 ions) rk/ (blender_rock.py, icy, alpha) img/. usage: render_037.py stills <prefix> t... | full a b out.mp4 | times"""
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, cairo
import cine as K
from engine import text, text_w, ease, eout, lerp, rrect, end_card_logo, W, H, FPS

META = json.load(open("meta.json")); ST = [0.0]
for m in META: ST.append(ST[-1] + m["dur"])
SPEECH = ST[-1]; END = 1.5; TOTAL = SPEECH + END
def wt(i, j): return ST[i] + META[i]["words"][j][1]
WS = [[(w, ST[i] + a, ST[i] + b) for w, a, b in m["words"]] for i, m in enumerate(META)]
rd = lambda p: cv2.imread(p)[:, :, ::-1].astype(np.float32)
YEL = (1.0, .86, .25); RED = (.95, .2, .18); NAVY = (.05, .08, .2); _C = {}
def lazy(k, fn):
    if k not in _C: _C[k] = fn()
    return _C[k]
def seq(d, t, n):
    x = min(max(t * 30, 0), n - 1.001); i = int(x); u = x - i; g = lambda j: rd(f"{d}/{j + 1:04d}.jpg")
    return g(i) if u < .05 else g(i) * (1 - u) + g(i + 1) * u
def warp(a, x, y, s, rot, ax, ay, mode=cv2.BORDER_CONSTANT):
    """point (ax, ay) of `a` lands on (x, y); scale s; rotation rot (rad, clockwise on screen)"""
    c, n = math.cos(rot) * s, math.sin(rot) * s
    return cv2.warpAffine(a, np.float32([[c, -n, x - c * ax + n * ay], [n, c, y - n * ax - c * ay]]), (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_CUBIC, borderMode=mode)
def cam(a, cx, cy, z=1.0):
    s = H / a.shape[0] * z; hw, hh = W / 2 / s, H / 2 / s
    return warp(a, W / 2, H / 2, s, 0, min(max(cx, hw), a.shape[1] - hw), min(max(cy, hh), a.shape[0] - hh), cv2.BORDER_REFLECT)
def screen(f, s): return 255 - (255 - np.clip(f, 0, 255)) * (255 - np.clip(s, 0, 255)) / 255
def sharp(f, k=.5): return f + k * (f - cv2.GaussianBlur(f, (0, 0), 2.4))
def glow(f, k=.6, s=22):
    b = cv2.GaussianBlur(cv2.resize(np.clip(f, 0, 255), (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), s / 2); return f + cv2.resize(b, (W, H)) * k
def deep(t, g=.7, rot=.4):
    a = lazy("hudf", lambda: cv2.GaussianBlur(np.clip(rd("img/hudf.jpg") - 18, 0, None), (0, 0), .8)); return warp(a, W / 2, H / 2, .62, rot, 1150 + 9 * t, 1050 - 5 * t, cv2.BORDER_REFLECT) * g
def shake(f, t, k=1.0):
    dx = k * (9 * math.sin(t * 5.3) + 6 * math.sin(t * 9.1 + 1)); dy = k * (8 * math.sin(t * 4.4 + 2) + 6 * math.sin(t * 10.7)); return warp(f, W / 2 + dx, H / 2 + dy, 1.035, k * .006 * math.sin(t * 3.7), W / 2, H / 2, cv2.BORDER_REFLECT)

# ---------- overlays ----------
def claim(c, s, y=372, size=118, pul=1.0): text(c, s, W / 2, y, min(size, size * 980 / max(1, text_w(c, s, size))) * pul, col=(1, 1, 1), stroke=15)
def lower3(c, s, t0, t, y=1265, col=YEL, sub=None, sz=54):
    if t < t0: return
    a = ease((t - t0) / .16); sz = min(sz, sz * 860 / max(1, text_w(c, s, sz))); w = text_w(c, s, sz) + 90; x = W / 2 - w / 2 - (1 - a) * 80
    c.set_source_rgba(*NAVY, .86 * a); rrect(c, x, y - 52, w, 92, 14); c.fill(); c.set_source_rgba(*col, a); rrect(c, x, y - 52, 14, 92, 7); c.fill()
    text(c, s, x + w / 2 + 6, y + 6, sz, alpha=a)
    if sub: text(c, sub, W / 2, y + 78, 32, col=(1, 1, 1), alpha=.95 * a, stroke=6)
def badge(c):
    s = "SPACE SCANDALS · PRESS CONFERENCE"; sz = 27; w = text_w(c, s, sz) + 48
    c.set_source_rgba(0, 0, 0, .5); rrect(c, W / 2 - w / 2, 168, w, 48, 24); c.fill(); text(c, s, W / 2, 201, sz, col=(1, .93, .8))
def itag(c, s): text(c, s, W / 2, 1572, 25, col=(1, 1, 1), stroke=5, alpha=.9)
PT = "Real photo: NASA New Horizons (enhanced color) · mics: 3D"

# ---------- pieces ----------
def disc_mask(a):
    g = (cv2.GaussianBlur(a.max(2), (0, 0), 3) > 34).astype(np.uint8); cs, _ = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); (x, y), r = cv2.minEnclosingCircle(max(cs, key=cv2.contourArea))
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); return np.clip((r - 7 - np.hypot(xx - x, yy - y)) / 3, 0, 1), x, y, r
def PL():
    a = sharp(rd("img/pluto.jpg"), .5); m, x, y, r = disc_mask(a); return np.clip(a, 0, 255), m, x, y, r
def pluto(f, x, y, r, rot=0.0, g=1.12):
    a, m, ax, ay, R = lazy("pl", PL); s = r / R; rim = np.float32((120, 165, 255))
    p = warp(a, x, y, s, rot, ax, ay); q = warp(m, x, y, s, rot, ax, ay)[..., None]; h = np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(q[..., 0], (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), max(1, r * .05 / 8)), (W, H)), 0, 1)[..., None]
    return (f + h * rim * .30) * (1 - q) + p * g * q
def mics(f, t, y=0, s=1.0, blur=0.0, dx=0.0):
    a = lazy(("mic", round(blur, 1)), lambda: _mic(blur)); p = warp(a, W / 2 + dx, 2140 + y, s, .006 * math.sin(t * 1.3), 700, 1400); al = p[..., 3:4]
    return f * (1 - al) + p[..., :3]
def _mic(b):
    a = cv2.imread("img/mics.png", -1).astype(np.float32); al = a[..., 3:4] / 255; o = np.concatenate([a[:, :, 2::-1] * al * 1.1, al], 2); return cv2.GaussianBlur(o, (0, 0), b) if b > .1 else o
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
def flash(f, t, hits):
    """press camera flashes: a quick burst low in the frame that also lights the whole scene for an instant"""
    for t0, x, y in hits:
        u = t - t0
        if 0 <= u < .22:
            k = (1 - u / .22) ** 2; d = np.hypot(_xx - x, _yy - y); f = f * (1 + .30 * k) + (k * (235 * np.exp(-d / 60) + 90 * np.exp(-d / 260) + 110 * np.exp(-np.abs(_yy - y) / 5) * np.exp(-np.abs(_xx - x) / 190)))[..., None]
    return f
def podium(t, z=1.0, rot=0.0, blur=0.0, dx=0.0, x=540, y=770, r=545):
    f = deep(t, .75); f = pluto(f, 540 + (x - 540) * z + dx * .4, 800 + (y - 800) * z, r * z, rot); return mics(f, t, 130 * min(z - 1, .15) + 330 * max(0, z - 1.15), min(z ** 1.5, 1.24), blur, dx * 1.6)
def rocks():
    L = []
    for k in range(6):
        a = cv2.imread(f"rk/{k * 24:04d}.png", -1).astype(np.float32); al = a[..., 3] > 20; ys, xs = np.where(al); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; n = max(a.shape[:2]) + 8
        b = np.zeros((n, n, 4), np.float32); y0, x0 = (n - a.shape[0]) // 2, (n - a.shape[1]) // 2; b[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a; q = b[..., 3:4] / 255; L.append(np.concatenate([(b[:, :, 2::-1] * 1.05 + 6) * q, q], 2))
    return L
_R = np.random.default_rng(11); _RP = np.stack([_R.uniform(-1, 1, 900), _R.uniform(-1, 1, 900), _R.random(900), _R.random(900), _R.random(900)], 1)
def field(f, t, n, z0, z1, speed=.06, keep=None, size=230):
    """icy rocks in 3-D: depth runs from far (1) to near (0); only those with depth in [z0, z1) are drawn, far first"""
    L = lazy("rk", rocks); items = []
    for i, (X, Y, d, a, b) in enumerate(_RP[:n]):
        z = (d - speed * t) % 1.0
        if z0 <= z < z1: items.append((z, X, Y, a, b, i))
    for z, X, Y, a, b, i in sorted(items, reverse=True):
        q = .16 + 1.5 * z; x, y = W / 2 + X * 620 / q * .8, 800 + Y * 900 / q * .8; r = size * (.25 + .75 * b ** 2) / q * .32; r = int(max(3, min(r, 330)))
        if keep and math.hypot(x - keep[0], y - keep[1]) < keep[2] + r: continue
        if x < -r or x > W + r or y < -r or y > H + r: continue
        g = np.float32((1, .93, .87)) * (.30 + .62 * (1 - z) ** 1.3) * (.7 + .3 * b); src = L[i % 6]; n_ = src.shape[0]; s = 2 * r / n_; ang = a * 360 + (20 * b - 10) * t * 2
        M = cv2.getRotationMatrix2D((n_ / 2, n_ / 2), ang, s); M[:, 2] += r - n_ / 2; p = cv2.warpAffine(src, M, (2 * r, 2 * r), flags=cv2.INTER_AREA if s > .5 else cv2.INTER_LINEAR) if s > .35 else cv2.resize(src, (2 * r, 2 * r), interpolation=cv2.INTER_AREA)
        if z < .10: p = cv2.GaussianBlur(p, (0, 0), 1 + (0.10 - z) * 60)
        x0, y0 = int(x) - r, int(y) - r; X0, X1, Y0, Y1 = max(0, x0), min(W, x0 + 2 * r), max(0, y0), min(H, y0 + 2 * r)
        if X1 <= X0 or Y1 <= Y0: continue
        p = p[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; fade = min(1, z / .05, (1 - z) / .08); al = p[..., 3:4] * fade; f[Y0:Y1, X0:X1] = f[Y0:Y1, X0:X1] * (1 - al) + p[..., :3] * g * fade
    return f
def dish(c, t, i, p, ax, ay, s0, s1, lab=None):
    """the press: a real Deep Space Network dish, slow push"""
    u = (t - ST[i]) / (ST[i + 1] - ST[i]); a = lazy(p, lambda: sharp(rd(f"img/{p}.jpg"), .4)); k = a.shape[0]; f = warp(a, 540, 760, lerp(s0, s1, u), 0, ax * k, ay * k, cv2.BORDER_REFLECT)
    if lab: lower3(c, lab, ST[i] + .02, t)
    itag(c, "The press: a real NASA Deep Space Network dish"); return f

# ---------- shots ----------
FL0 = [(.36, 150, 1330), (.95, 930, 1290), (1.62, 300, 1350)]
def hero(t): return podium(t, 1 + .10 * ease((t - .34) / .16) + .05 * max(0, t - .5) / 2.5, .02 * t)
def s0(t, c): claim(c, "PLUTO GOT FIRED", pul=1 + .06 * max(0, 1 - abs(t - .46) / .16)); itag(c, PT); return flash(hero(t), t, FL0)
def s1(t, c):
    u = t - ST[1]; f = podium(t, 1.42 + .07 * u, .05 + .02 * u, 2.5, -30 * u, x=540, y=735); f = flash(f, t, [(wt(1, 3), 880, 1300)]); lower3(c, "PLUTO · PLANET 1930-2006", wt(1, 2) - .05, t, y=1275); itag(c, PT); return f
def s2(t, c): return dish(c, t, 2, "PIA13277", .84, .33, .95, 1.03, "THE PRESS")
AU, EC, INC, TH = 455, .2488, .52, math.radians(-28)
def opos(E, a=AU, e=EC): x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E); X = x * math.cos(TH) - y * math.sin(TH); Y = x * math.sin(TH) + y * math.cos(TH); return 560 + X, 760 + Y * INC * 1.25
def kep(M):
    E = M
    for _ in range(12): E -= (E - EC * math.sin(E) - M) / (1 - EC * math.cos(E))
    return E
M30 = 2 * math.pi * (1930 - 1989.7) / 248; yrs = lambda y: opos(kep(M30 + 2 * math.pi * y / 248))      # years after 1930 -> screen point (real orbit shape, perihelion 1989)
def path(c, y0, y1, col, w, dash=None):
    c.set_source_rgba(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_dash(dash or []); n = max(2, int(abs(y1 - y0)))
    for k in range(n + 1): (c.move_to if k == 0 else c.line_to)(*yrs(lerp(y0, y1, k / n)))
    c.stroke(); c.set_dash([])
def orbit(t, c, y, trail, ghost):
    f = deep(t, .38, 1.1); d = np.hypot(_xx - 560, (_yy - 760)); f = f + (255 * np.exp(-d / 16) + 120 * np.exp(-d / 70) + 34 * np.exp(-d / 330))[..., None] * np.float32((1, .9, .68))
    path(c, 0, 248, (1, 1, 1, .5), 4, [3, 15]) if ghost else None
    e = trail[1]; px = yrs(y)
    while e > trail[0] and math.hypot(yrs(e)[0] - px[0], yrs(e)[1] - px[1]) < 84: e -= .5      # the line stops at the edge of the globe
    col = trail_col(trail); trail = (trail[0], e)
    b = trail[0]
    while y > 200 and b < e and math.hypot(yrs(b)[0] - px[0], yrs(b)[1] - px[1]) < 84: b += .5
    trail = (b, e)
    if trail[1] > trail[0]: path(c, *trail, (*col, .28), 20); path(c, *trail, (*col, 1), 8)
    x, yy = yrs(y); return f, x, yy
def trail_col(tr): return RED if tr[1] <= 76.5 and len(tr) == 2 and _C.get("red") else YEL
def s3(t, c):
    t0 = ST[3]; d = wt(3, 9) - t0 - .1; k = ease(min(1, max(0, (t - t0) / d))); y = 248 * k; _C["red"] = False
    f, x, yy = orbit(t, c, y, (0, y), True); f = pluto(f, x, yy, 74, .2, 1.2); lower3(c, f"1 PLUTO YEAR = {int(round(y))} EARTH YEARS", t0, t, y=1265); text(c, "SUN", 560, 850, 30, stroke=5, alpha=.9); itag(c, "Real orbit shape, Pluto not to scale"); return f
def s4(t, c): return s45(t, c)
def s45(t, c):
    t0 = ST[4]; d = wt(5, 0) + .15 - t0; k = ease(min(1, max(0, (t - t0) / d))); y = 76 * k; _C["red"] = True
    f, x, yy = orbit(t, c, y, (0, y), True); f = pluto(f, x, yy, 74, .2, 1.2)
    x0, y0 = yrs(0); text(c, "1930", x0 + 10, y0 - 100, 46, stroke=8); text(c, "SUN", 560, 850, 30, stroke=5, alpha=.9)
    if k >= .999: text(c, "2006", x - 10, yy + 128, 58 * (1 + .25 * max(0, 1 - (t - t0 - d) / .15)), col=(1, .45, .4), stroke=10)
    if t >= t0 + d: lower3(c, "FIRED 31% INTO LAP ONE", t0 + d, t, y=1265, col=RED)
    itag(c, "Real orbit shape, Pluto not to scale"); return f
def s5(t, c):
    ty = wt(5, 4) - .06
    if t < ty: return s45(t, c)
    u = t - ty; f = podium(t, 1.75 + .05 * u, .12, 4, 0, x=520, y=700); f = flash(f, t, [(ty + .28, 200, 1290), (ty + .52, 900, 1330)]); itag(c, PT); return f
def s6(t, c): return dish(c, t, 6, "PIA26716", .325, .50, 1.02, 1.10)
def s7(t, c):
    u = t - ST[7]; tm = wt(7, 4) - .06; k = ease((t - tm) / .7); r = lerp(430, 120, k); f = deep(t, .7, .9); n = int(lerp(26, 900, k)); f = field(f, t, n, .5, 1, size=lerp(170, 130, k)); f = pluto(f, 540, lerp(740, 720, k), r, .05 * u); f = field(f, t, n, .16, .5, keep=(540, 730, r + 20), size=130)
    lower3(c, "MILLIONS OF ICY OBJECTS", wt(7, 5), t, y=1265, sub="The Kuiper Belt (NASA)"); itag(c, "Real Pluto photo · rocks: 3D illustration, not to scale"); return f
def s8(t, c): return dish(c, t, 8, "PIA23214", .55, .42, .88, .96)
def s9(t, c):
    tf = wt(9, 8) - .06
    if t < tf:
        u = t - ST[9]; d = tf - ST[9]; k = ease((u - .75) / .5); z = .74 + .05 * u; A = lazy("ka", lambda: sharp(rd("img/KSC-06pd0101.jpg"), .4)); B = lazy("kb", lambda: sharp(rd("img/KSC-06pd0102.jpg"), .4)); sk = lambda q: 5 * math.sin(q * 41) + 4 * math.sin(q * 63 + 1)
        ya = lerp(1180, 980, ease(u / d)); xa = 742; f = warp(A, 540 + sk(u), 900 + sk(u + 3), z * 1.15, 0, xa, ya, cv2.BORDER_REFLECT)
        if k > 0: f = f * (1 - k) + k * warp(B, 540 + sk(u), 900 + sk(u + 3), z * 1.15, 0, xa, ya, cv2.BORDER_REFLECT)
        lower3(c, "JAN. 19, 2006: LAUNCH", wt(9, 1), t); itag(c, "Real photos: NASA, New Horizons launch"); return f
    u = t - tf; f = podium(t, 1.06 - .05 * u, .03, 0, 0); f = f * (1 - .25 * ease((t - wt(9, 12)) / .5)); lower3(c, "AUG. 24, 2006: FIRED", wt(9, 10), t, y=1275, col=RED); f = flash(f, t, [(wt(9, 10) + .05, 180, 1320), (wt(9, 12) + .1, 900, 1300)]); itag(c, PT); return f
def s10(t, c):
    u = t - ST[10]; a = seq("bl", 3.4 + u * .7, 150); s = 2.05 + .1 * u; f = warp(a, 540, 760, s * .74, 0, 905 - 5 * u, 545, cv2.BORDER_CONSTANT); f = screen(glow(f * 1.5, .8), deep(t, .5, 2.1) * (np.hypot(_xx - 540, _yy - 760) > 560)[..., None]); lower3(c, "-387°F, ON AVERAGE", ST[10] + .1, t); itag(c, "Real photos: NASA New Horizons, Pluto's blue haze"); return f
def s11(t, c):
    th = wt(11, 3) - .05; a0 = ST[11]; x = lerp(13.5, 31.0, ease((t - a0) / (th - a0)) ** .9) if t < th else lerp(31.0, 38.5, eout((t - th) / (ST[12] - th)) * .85 + .15 * (t - th) / (ST[12] - th))
    k = ease((t - th) / .22); a = seq("ld", x, 1262); f = warp(a, 540, lerp(760, 960, k), lerp(1.25, 1.80, k), 0, lerp(960, 1010, k), 540, cv2.BORDER_CONSTANT); f = sharp(f, .4) * 1.16; f = np.maximum(f, deep(t, .6, 1.7) * (f.max(2, keepdims=True) < 16))
    lower3(c, "JULY 14, 2015: NASA ARRIVES", a0 + .1, t) if t < th else lower3(c, "PLUTO'S HEART IS REAL", wt(11, 6), t, sub="A basin full of frozen nitrogen")
    itag(c, "Made from real photos: NASA New Horizons"); return f
def s12(t, c): return dish(c, t, 12, "PIA23682", .53, .46, .95, 1.03)
def s13(t, c):
    u = t - ST[13]; k = ease(u / 1.9); f = deep(t, .8, 2.6); f = field(f, t, 420, .45, 1); f = pluto(f, 540, lerp(1010, 900, k), lerp(620, 660, k), -.05 + .03 * u, 1.16); f = field(f, t, 120, .12, .3, keep=(540, 800, 380), size=170)
    lower3(c, "KING OF THE KUIPER BELT", wt(13, 0) + .05, t, sub="A real nickname, says NASA", y=1275); f = flash(f, t, [(wt(13, 4) + .25, 160, 1330), (wt(13, 4) + .45, 920, 1300), (wt(13, 4) + .68, 420, 1350)]); itag(c, "Real Pluto photo · rocks: 3D illustration, not to scale"); return f
def s14(t, c):
    tm = wt(14, 3) - .05
    if t < tm: u = t - ST[14]; f = sharp(cam(seq("fl", 1.0 + 2.2 * u, 960), 560 + 30 * u, 360), .5) * 1.05; lower3(c, "FOLLOW SPACE SCANDALS", ST[14] + .05, t); itag(c, "NASA flyover of Pluto, made from real data"); return f
    u = t - tm; a = seq("io", 4.2 + 2.4 * u, 298); f = sharp(cam(a, 985 * 16 / 9, 960, 1.0 + .07 * u), .3) * 1.3; lower3(c, "TOMORROW: WHO STOLE MARS'S AIR?", tm + .05, t); itag(c, "NASA MAVEN visualization"); return f
def s15(t, c):
    """wide on the mics, settles exactly on frame 0"""
    r = SPEECH - t; k = ease(1 - r / (SPEECH - ST[15])); f = podium(-r, lerp(1.30, 1.0, k), -.02 * r)
    if r < .30: claim(c, "PLUTO GOT FIRED", pul=1 - .25 * (1 - eout((.30 - r) / .2)))
    itag(c, PT); return flash(f, t, [(ST[15] + .25, 880, 1300)])
SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15]
LOGO = cairo.ImageSurface.create_from_png("logo_og.png")
_RB = np.clip(1 - (H - _yy) / 420, 0, 1) ** 1.2; _RT = np.clip(1 - _yy / 420, 0, 1) ** 1.2

SPLIT = {3: (4, 8), 9: (4, 8)}      # caption breaks that keep a number or a phrase together
def phrase(i, t):
    k = [0, *SPLIT.get(i, ()), len(WS[i])]; on = [j for j in range(len(k) - 1) if WS[i][k[j]][1] <= t + .04]
    return WS[i][k[on[-1]]:k[on[-1] + 1]] if on else WS[i][:k[1]]
def frame(t):
    a = np.zeros((H, W, 4), np.uint8); s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    i = next((k for k in range(len(SHOTS)) if t < ST[k + 1]), None)
    if i is not None: f = SHOTS[i](t, c)
    else:
        u = t - SPEECH; f = hero(0) * .5; end_card_logo(c, u, W / 2, 760, 250, LOGO)
        if u > .15: text(c, "FOLLOW @orbit.gossip", W / 2, 1130, 62, stroke=9, alpha=ease((u - .15) / .25))
        if u > .35: text(c, "Tomorrow: who stole Mars's air?", W / 2, 1235, 46, col=YEL, stroke=8, alpha=ease((u - .35) / .25))
    f = K.grade(np.clip(f, 0, 255), t, vign=.16, grain=3.0, lift=30, tint=(95, 105, 150)); f = K.edge_texture(f, t)
    for sl, ramp in ((slice(H - 150, H), _RB), (slice(0, 150), _RT)):
        m_ = float(f[sl].mean())
        if m_ < 34: f = f + (ramp * (34 - m_) * 1.25)[..., None] * (f[sl].mean((0, 1)) + 8) / (m_ + 8)
    f = np.clip(f, 0, 255)
    if i is not None: badge(c); K.words(c, phrase(i, t), t, y=1445, size=70, col=(1, 1, 1) if META[i]["speaker"] == "M" else (1, .9, .45))
    s.flush(); al = a[..., 3:4] / 255.
    return np.clip(f * (1 - al) + a[..., 2::-1].astype(np.float32), 0, 255).astype(np.uint8)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ims = [cv2.resize(frame(float(x)), (540, 960), interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        cv2.imwrite(sys.argv[2] + ".jpg", np.hstack(ims)[:, :, ::-1])
    elif sys.argv[1] == "times": print([round(x, 2) for x in ST], round(TOTAL, 2)); [print(i, [(w, round(ST[i] + a, 2)) for w, a, b in m["words"]]) for i, m in enumerate(META)]
    else:
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print("frames", a, b, "total", TOTAL)
