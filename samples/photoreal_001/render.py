"""PHOTOREAL SAMPLE 001 (2026-12-29, not posted) - NATURE DOCUMENTARY: the dust devil that ate a dust devil (Mars, Perseverance, 25 Jan 2025).
Real NASA photos and footage full frame; the colour dust devils in the wide shots are ray-marched (pipeline/dustdevil.py) and tagged "Illustration".
usage, in a work dir that holds im/ (NASA photos), rv/ (NASA footage), vo/ (voice):
  python render.py plates | stills out.jpg t... | part k n | join"""
import sys, os, json, math, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../pipeline')
import numpy as np, cv2, cairo
import cine as K, dustdevil as D
from engine import text, text_w, rrect
cv2.setNumThreads(1)
W, H, FPS, PRE = 1080, 1920, 30, 0.12
M = json.load(open('vo/meta.json')); LN = M['lines']; TOT = round(M['total'] + PRE, 2); ST = [l['start'] + PRE for l in LN]; EN = [s + l['dur'] for s, l in zip(ST, LN)]
E = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a)))); X = lambda t, a, b: min(1, max(0, (t - a) / (b - a)))


# ---------- plates ----------
def skyup(c, top, seed, dark=0.26):
    h, w = c.shape[:2]; row = cv2.GaussianBlur(c[6:40].mean(0, keepdims=True), (0, 0), w / 5, borderType=cv2.BORDER_REPLICATE); y = np.linspace(1, 0, top)[:, None, None]
    sky = np.repeat(row, top, 0) * (1 - dark * y); g = np.random.default_rng(seed).normal(0, 1, (top, w)).astype(np.float32); sky += cv2.GaussianBlur(g, (0, 0), 1.0)[..., None] * 2.0
    f = np.linspace(0, 1, 90)[:, None, None]; out = np.concatenate([sky, c], 0); out[top:top + 90] = np.repeat(row, 90, 0) * (1 - f) + out[top:top + 90] * f; return out.astype(np.float32)


def plates():
    rd = lambda i, x, y, w, h, s: cv2.resize(cv2.imread(f'im/{i}.jpg')[y:y + h, x:x + w, ::-1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32); P = {}
    P['A'] = skyup(rd('PIA24663', 9300, 150, 3000, 3150, 1900 / 3000), 1450, 1)                      # Van Zyl Overlook: horizon at 1450 + 317
    P['B'] = skyup(cv2.resize(rd('PIA25736', 850, 75, 1250, 1590, 1.0), None, fx=1.45, fy=1.45, interpolation=cv2.INTER_LANCZOS4), 1450, 2)
    r = rd('PIA26373', 9300, 1250, 3000, 3560, 1900 / 3000); w = (r.min(2) > 238) | (r.max(2) < 14); w = cv2.dilate(w.astype(np.uint8), np.ones((5, 5))) > 0; w[int(r.shape[0] * .55):] = False
    sky = np.linspace(0, 1, r.shape[0])[:, None, None] ** .8 * np.float32((30, 24, 16)) + np.float32((186, 158, 126)); m = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.2)[..., None]
    P['D'] = skyup(r * (1 - m) + sky * m, 1100, 3)                                                       # crater rim; the blank white sky of the mosaic is filled in
    P['E'] = skyup(rd('PIA24542', 4700, 720, 4500, 8200, .4), 900, 4)
    P['H1'] = skyup(rd('PIA26574', 7250, 950, 1700, 2900, .95), 260, 5, .06); P['H2'] = skyup(rd('PIA26344', 5750, 760, 1700, 2900, .95), 260, 6, .06)
    P['Z'] = skyup(rd('PIA26574', 2000, 700, 9700, 6300, .5), 500, 7, .1)
    for k, v in P.items(): np.save(f'pl_{k}.npy', np.clip(v, 0, 255).astype(np.uint8)); print(k, v.shape)
    # real footage
    os.makedirs('fr', exist_ok=True); subprocess.check_call("ffmpeg -v error -y -ss 132.4 -t 6.4 -i rv/wind.mp4 -vf crop=1920:576:0:252 -q:v 1 fr/c%04d.jpg", shell=True)
    subprocess.check_call("ffmpeg -v error -y -i rv/26528.gif fr/g%02d.png", shell=True)


_c = {}
def pl(k, half=False):
    q = k + ('_h' if half else '')
    if q not in _c: a = np.load(f'pl_{k}.npy').astype(np.float32); _c[q] = cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) if half else a
    return _c[q]


def cam(k, cx, cy, z):
    """window of plate k centred on (cx, cy), z screen px per plate px -> frame, plate->screen function"""
    h, w = pl(k).shape[:2]; z = max(z, W / w * 1.001); cx = min(max(cx, W / 2 / z), w - W / 2 / z); cy = min(max(cy, H / 2 / z), h - H / 2 / z); half = z < .62; s = 2 if half else 1
    f = cv2.warpAffine(pl(k, half), np.float32([[z * s, 0, W / 2 - cx * z], [0, z * s, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_LINEAR if z < 1.25 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return np.clip(f, 0, 255), lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)


BIG, SML, D3 = D.Devil(3), D.Devil(5), D.Devil(8)
def devil(f, d, p, z, x, y, h, t, sh=.32, hazy=.10, op=1.0, q=.62, **k):
    fx, fy = p(x, y); r = k.get('R', .075) * h * z
    if sh: f = D.shadow(f, fx, fy + r * .15, r * 1.5, h * z * .42, sh * op * min(1, k.get('fade', 1)))
    Hs = h * z; q = min(q, 760 / Hs); hm = min(k.pop('hmax', 1.02), max(.05, (fy + 40) / Hs)); return D.put(f, d.render(Hs, t, q=q, hmax=hm, **k), fx, fy, hazy=hazy, op=op)


# ---------- shots ----------
def sA(t, s):                                           # hook: the hunter, slow push in
    f, p = cam('A', 940, 1420, .66 + .035 * s); return devil(f, BIG, p, .66 + .035 * s, 900, 1905, 1600, t + 2, lean=.17)


def head(k, s, x=.0, z=.80, d=1.0, y=1455):
    f, p = cam(k, 800 + x + 14 * d * s, y - 10 * s, z + .022 * s); return f


def sC(t, s):                                           # 210 ft wide -> tilt up 1,300 ft
    k = E(t, ST[2] + 3.0, ST[2] + 5.4); z = .92 - .27 * k; f, p = cam('B', 930 - 50 * k, 1690 - 480 * k - 12 * s, z)
    return devil(f, D3, p, z, 1010, 1900, 1750, t + 1, lean=.13, light=(-.8, .4, .3))


def sD(t, s):                                           # the rover, with the hunter behind it
    z = .62 + .02 * s; f, p = cam('E', 930, 1330, z); return devil(f, BIG, p, z, 520, 1612, 1250, t, lean=.12, sh=.22, hazy=.16)


def sE(t, s):                                           # the foot: warm ground, rising air, spin
    z = 1.42 + .03 * s; f, p = cam('A', 930 + 8 * s, 1810 - 4 * s, z); f = devil(f, BIG, p, z, 960, 2010, 2100, t * 1.25, lean=.14, spin=3.8, k=15.0, hmax=.60, sh=.42, hazy=.04)
    return f


BX, BY = 760, 2080
def rim(t):
    """both devils on the crater rim at time t: (small x, y, height, fade, lean, op), (big fade, R)"""
    a = E(t, ST[5] - .3, EN[6]); e = X(t, ST[7] + .3, EN[7] + 1.05); e2 = e ** 1.7; x = 1760 - 420 * a; x = x + (BX + 40 - x) * e2; y = 2150 - 30 * a + (BY + 6 - 2120) * e2
    return (x, y, 640 * (1 - .25 * e2), 1 - X(e, .72, 1.0), .10 - .42 * e2, 1.0), (1 + .45 * E(t, EN[7] + .5, EN[7] + 1.3), .074 + .016 * E(t, EN[7] + .5, EN[7] + 1.4))


def rimshot(t, cx, cy, z):
    f, p = cam('D', cx, cy, z); (x, y, h, fd, ln, op), (bf, bR) = rim(t)
    f = devil(f, BIG, p, z, BX, BY, 1650, t + 4, lean=.15, fade=bf, R=bR, sh=.36)
    if fd > .02: f = devil(f, SML, p, z, x, y, h, t * 1.3, lean=ln, R=.048, k=30.0, fade=fd, sh=.3, hazy=.04)
    return f


def sF(t, s): return rimshot(t, 960 + 10 * s, 1690, .60 + .012 * s)
def sG(t, s): x = rim(t)[0][0]; return rimshot(t, x - 60 + 6 * s, 1930, 1.18 + .03 * s)
def sH(t, s): k = E(t, ST[7], EN[7] + 1.1); return rimshot(t, 1010 - 150 * k, 1720, .66 + .13 * k)


E1 = lambda n: (lambda u: u * u * (3 - 2 * u))(np.linspace(0, 1, n))[:, None]
_g = None
def sJ(t, s, L):                                        # REAL: NASA's 21 frames, 25 Jan 2025
    global _g
    if _g is None: _g = [cv2.imread(x)[:, :, 0].astype(np.float32) for x in sorted(glob.glob('fr/g*.png'))]
    u = min(19.999, float(np.interp(s, [0, .95, 1.3, 1.6, 1.9, L], [0, 0, 1, 1, 2, 20]))); i = int(u); w = E(u - i, .15, .85); g = _g[i] * (1 - w) + _g[i + 1] * w
    k = E(s, .5, 2.1); z = 4.6 - 1.0 * k + .02 * s; cw = W / z; x0 = 722 + 22 * k - cw / 2; hh = int(240 * z); b = cv2.warpAffine(g, np.float32([[z, 0, -x0 * z], [0, z, 0]]), (W, hh), flags=cv2.INTER_LANCZOS4)
    b = np.clip(b + .5 * (b - cv2.GaussianBlur(b, (0, 0), 5)) + 1.0 * (cv2.GaussianBlur(b, (0, 0), 2.5) - cv2.GaussianBlur(b, (0, 0), 45)) * (1 + 2.6 * np.exp(-((np.arange(W)[None] - (645 - x0) * z) / 170) ** 2)) * np.clip((np.arange(hh)[:, None] - 95 * z) / 60, 0, 1), 0, 255); k = np.clip((82 * z - np.arange(hh)[:, None]) / 40, 0, 1); b = b * (1 - k) + (cv2.GaussianBlur(b, (0, 0), 4) * .8 + b * .2) * k; top = 330; f = np.zeros((H, W), np.float32)
    row = cv2.GaussianBlur(b[4:60].mean(0, keepdims=True), (0, 0), 160, borderType=cv2.BORDER_REPLICATE); f[:top + 60] = row * np.linspace(.70, 1, top + 60)[:, None]; e = np.linspace(0, 1, 60)[:, None]
    f[top:top + hh] = b; f[top:top + 60] = row * np.linspace(.70, 1, top + 60)[top:, None] * (1 - e) + b[:60] * e
    n = H - top - hh; q = cv2.GaussianBlur(cv2.resize(g[148:236, 890:1190], None, fx=2.4 * z, fy=2.4 * z, interpolation=cv2.INTER_CUBIC), (0, 0), 3.0)[:n, :W]; q = q / q.mean() * 42
    m = E1(56); f[top + hh:] = q * np.linspace(1.15, .8, n)[:, None]; k0 = top + hh - 56; ext = f[top + hh:][:56][::-1]
    f[k0:top + hh] = f[k0:top + hh] * (1 - m) + ext * m
    f[:top] += K._GR[int(t * 24) % 4].repeat(2, 0).repeat(2, 1)[:top] * 5
    sJ.u, sJ.z = u, z; sJ.pos = lambda x, y: ((x - x0) * z, y * z + top); return f[..., None] * np.float32((1.03, 1.0, .95))


def sK(t, s, L):                                        # ten minutes, then the dust joins the sky
    k = E(s, 1.2, L); z = .74 - .06 * k; f, p = cam('A', 1010, 1560 - 210 * k, z); fd = 1 - .97 * E(s, 1.6, L - .5)
    f = devil(f, D3, p, z, 1000, 1890, 1500, t, lean=.18 + .22 * k, sway=.03, fade=fd, R=.075 + .05 * k); hz = .20 * E(s, 2.2, L)
    ramp = np.exp(-((K._yy - 760) / 520) ** 2)[..., None] * hz * (.55 + .9 * K._HZ[600:600 + H, int(300 + 26 * s):int(300 + 26 * s) + W, None]); return f * (1 - ramp) + np.float32((226, 178, 134)) * ramp


_v = None
def sL(t, s, L):                                        # REAL colour footage (sol 148)
    global _v
    if _v is None: _v = sorted(glob.glob('fr/c*.jpg'))
    x = 18 + s * 30 * .60; i = min(int(x), len(_v) - 2); w = x - i; b = cv2.imread(_v[i])[:, :, ::-1].astype(np.float32) * (1 - w) + cv2.imread(_v[i + 1])[:, :, ::-1].astype(np.float32) * w
    z = 2.0; c = 1370 - 170 * E(s, .8, 4.6); hh = int(576 * z); b = cv2.warpAffine(b, np.float32([[z, 0, W / 2 - c * z], [0, z, 0]]), (W, hh), flags=cv2.INTER_CUBIC); b = cv2.GaussianBlur(b, (0, 0), .8)
    top = 420; f = np.zeros((H, W, 3), np.float32); row = cv2.GaussianBlur(b[14:70].mean(0, keepdims=True), (0, 0), 200, borderType=cv2.BORDER_REPLICATE); lad = np.linspace(.80, 1, top + 90)[:, None, None]; e = np.linspace(0, 1, 80)[:, None, None]
    f[:top + 90] = row * lad; f[top + 10:top + hh] = b[10:]; f[top + 10:top + 90] = (row * lad[top + 10:]) * (1 - e) + b[10:90] * e; n = H - top - hh
    lo = cv2.GaussianBlur(b[-n:][::-1], (0, 0), 5) * np.linspace(1, .75, n)[:, None, None]; f[top + hh - 6:] = np.concatenate([lo[:1].repeat(6, 0), lo], 0)
    lum = f.mean(2, keepdims=True); warm = np.clip((lum - 120) / 90, 0, 1) * .75; f = f * (1 - warm) + lum * np.float32((1.06, .93, .76)) * warm      # its processed blue-green sky is warmed to match the other shots
    f[:top] += (K._GR[int(t * 24) % 4].repeat(2, 0).repeat(2, 1)[:top] * 3)[..., None]; return f


def sZ(t, s, L):                                        # REAL selfie, 10 May 2025: from the dust devil behind it to the rover
    k = E(s, 1.0, 3.0); z = 1.55 * (1 - k) + .635 * k; x = (4000 - 2000) * .5 * (1 - k) + (8650 - 2000) * .5 * k; y = 1650 * (1 - k) + 1670 * k; f, p = cam('Z', x, y, z * (1 + .008 * s)); sZ.pos = p; return f


T3, T9 = ST[3] - .08, ST[9] - .12
SH = [('A', 0, ST[1] - .10), ('H1', ST[1] - .10, ST[2] - .12), ('C', ST[2] - .12, T3), ('Dd', T3, ST[4] - .12), ('E', ST[4] - .12, ST[5] - .12), ('F', ST[5] - .12, ST[6] - .10), ('G', ST[6] - .10, ST[7] - .10),
      ('H', ST[7] - .10, ST[8] - .12), ('H2', ST[8] - .12, T9), ('J', T9, ST[10] - .18), ('K', ST[10] - .18, ST[11] - .2), ('L', ST[11] - .2, ST[12] - .15), ('Z', ST[12] - .15, TOT + 1)]
FADE = {'K': .45, 'L': .35, 'Z': .35, 'C': .18, 'F': .18}
ILL = 'Illustration on a real Mars photo · NASA/JPL-Caltech/ASU/MSSS'; SELF = 'Real photo · NASA/JPL-Caltech/MSSS'
TAG = {'A': ILL, 'C': ILL, 'E': ILL, 'F': ILL, 'G': ILL, 'H': ILL, 'K': ILL, 'Dd': 'Real rover photo, illustrated dust devil · NASA/JPL-Caltech/MSSS', 'H1': SELF, 'H2': SELF, 'Z': 'Real photo, real dust devil · NASA/JPL-Caltech/MSSS',
       'J': 'Real footage, time-lapse · NASA/JPL-Caltech/SSI', 'L': 'Real sound, 2021 · Real footage, another day · NASA/JPL-Caltech/SSI'}


def shot(i, t):
    n, a, b = SH[i]; s = max(0, t - a); L = b - a
    return {'A': lambda: sA(t, s), 'H1': lambda: head('H1', s, x=-30, d=-1), 'H2': lambda: head('H2', s, z=.80, x=-20, y=1385), 'C': lambda: sC(t, s), 'Dd': lambda: sD(t, s), 'E': lambda: sE(t, s), 'F': lambda: sF(t, s), 'G': lambda: sG(t, s),
            'H': lambda: sH(t, s), 'J': lambda: sJ(t, s, L), 'K': lambda: sK(t, s, L), 'L': lambda: sL(t, s, L), 'Z': lambda: sZ(t, s, L)}[n]()


def tidy(ws):
    """K.words breaks after 5 words: in a 6-word phrase, join the last two so that no single word is left on its own"""
    out, cur = [], []
    for w in ws:
        cur.append(list(w))
        if w[0][-1] in '.?!,':
            if len(cur) == 6: cur[4] = [cur[4][0] + ' ' + cur[5][0], cur[4][1], cur[5][2]]; cur.pop()
            out += cur; cur = []
    return out + cur


WAVE = None
def overlay(c, t, i):
    global WAVE
    n, a, b = SH[i]; s = t - a
    for y0, y1, a0, a1 in ((0, 400, .34, 0), (1240, 1920, 0, {'J': .10, 'L': .10, 'A': .30, 'K': .10 + .32 * E(t, ST[10] - .18, ST[10] + .45)}.get(n, .42))):
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, 0, 0, 0, a0); g.add_color_stop_rgba(1, 0, 0, 0, a1); c.set_source(g); c.rectangle(0, y0, W, y1 - y0); c.fill()
    rrect(c, 60, 190, 306, 56, 28); c.set_source_rgba(.04, .05, .09, .80); c.fill(); w = text(c, 'ORBIT ', 88, 229, 31, align='left'); text(c, 'GOSSIP', 88 + w, 229, 31, col=(1, .36, .66), align='left')
    text(c, TAG[n], 63, 281, 22, col=(0, 0, 0), align='left', alpha=.45, weight=cairo.FONT_WEIGHT_NORMAL); text(c, TAG[n], 62, 280, 22, align='left', alpha=.92, weight=cairo.FONT_WEIGHT_NORMAL)
    if n == 'J':
        text(c, 'JAN 25, 2025', 62, 352, 52, align='left', alpha=X(s, .1, .4), stroke=6)
        q = X(s, .1, .3) * (1 - X(s, 1.6, 1.9)); x, y = sJ.pos(639 + 8 * sJ.u, 207); rr = 21 * sJ.z
        if q: c.set_line_width(4); c.set_source_rgba(1, 1, 1, q * .95); c.arc(x, y, rr, 0, 7); c.stroke(); text(c, 'the little one', min(max(x, 130), 800), y - rr - 18, 32, alpha=q, stroke=5)
    if n == 'L':                                        # the real recording, drawn as it plays
        if WAVE is None:
            import soundfile as sf; z, sr = sf.read('rv/25657.wav'); z = z.mean(1); q = sr // 60; z = z[:len(z) // q * q].reshape(-1, q); WAVE = np.sqrt((z ** 2).mean(1)); WAVE = (WAVE / WAVE.max()) ** .55
        q = X(s, .2, .6); T0 = MARS(t); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(-48, 49):
            j = int(T0 * 60) + k * 1; v = WAVE[j] if 0 <= j < len(WAVE) else 0; c.set_source_rgba(1, 1, 1, q * (.95 if k <= 0 else .28)); x = 540 + k * 9; c.move_to(x, 1310 - 4 - 52 * v); c.line_to(x, 1310 + 4 + 52 * v); c.stroke()
    if n == 'Z':
        q = X(s, .15, .45) * (1 - X(s, 1.35, 1.6)); x, y = sZ.pos((3985 - 2000) * .5, (3010 - 700) * .5 + 500)
        if q: c.set_line_width(4); c.set_source_rgba(1, 1, 1, q * .9); c.arc(x, y, 120, 0, 7); c.stroke()
        q = X(t, EN[13] - .15, EN[13] + .2)
        if q: text(c, 'FOLLOW ORBIT GOSSIP', W / 2, 1430, 62, alpha=q, stroke=7)
    j = max([k for k in range(len(ST)) if t >= ST[k] - .06] or [0])
    if not (n == 'Z' and t > EN[13] - .15): K.words(c, [(w[0], ST[j] + w[1], ST[j] + w[2]) for w in tidy(LN[j]['words'])], t, hold=.35, col=(1, 1, 1) if LN[j]['who'] == 'N' else (1, .84, .60))


MARS = lambda t: 10.15 + (t - (EN[11] - .35))           # wav second that plays at video time t (the gust peaks at 10.5-12.4 s of NASA's file)


def frame(t):
    i = max(k for k in range(len(SH)) if t >= SH[k][1] - 1e-6); f = shot(i, t); n, a, b = SH[i]; d = FADE.get(n, 0)
    if d and t < a + d: u = E(t, a, a + d); f = shot(i - 1, t) * (1 - u) + f * u
    if n != 'J' and n != 'L': f = K.dust(f, t, (255, 205, 150), .10 if n in ('H1', 'H2', 'Z') else .13, wind=(46, -9))
    f = K.grade(K.edge_texture(np.clip(f, 0, 255), t, need=17.0 if n in ('A', 'K', 'H1') else 9.0), t, vign=.24, grain=3.6, lift={'J': 50, 'K': 42, 'L': 40}.get(n, 33), tint=(150, 112, 84))
    p = np.zeros((H, W, 4), np.uint8); sf = cairo.ImageSurface.create_for_data(p, cairo.FORMAT_ARGB32, W, H); overlay(cairo.Context(sf), t, i); sf.flush(); al = p[..., 3:4] / 255.0
    return np.clip(f * (1 - al) + p[..., 2::-1].astype(np.float32), 0, 255).astype(np.uint8)


if __name__ == '__main__':
    m = sys.argv[1]; NF = int(round(TOT * FPS))
    if m == 'plates': plates()
    elif m == 'stills': cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(frame(float(x)), (432, 768), interpolation=cv2.INTER_AREA) for x in sys.argv[3:]])[:, :, ::-1])
    elif m == 'shots': print(TOT, [(n, round(a, 2), round(b, 2)) for n, a, b in SH])
    elif m == 'part':                                   # frames k, k+n, k+2n ... as jpg: any number of workers, restartable
        k, n = int(sys.argv[2]), int(sys.argv[3]); os.makedirs('out', exist_ok=True)
        for i in range(k, NF, n):
            o = f'out/{i:05d}.jpg'
            if not os.path.exists(o): cv2.imwrite(o + '.tmp.jpg', frame(i / FPS)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 97]); os.rename(o + '.tmp.jpg', o)
    elif m == 'join' and len(glob.glob('out/?????.jpg')) != NF: sys.exit('frames are missing')
    elif m == 'join':                                   # static gain + limiter (keeps the hush before the gust), then the encode
        import re; r = subprocess.run('ffmpeg -hide_banner -i mix.wav -af loudnorm=print_format=summary -f null -', shell=True, capture_output=True, text=True).stderr; g = -14.0 - float(re.search(r'Input Integrated:\s+(-?[\d.]+)', r)[1])
        subprocess.check_call(f'ffmpeg -v error -y -i mix.wav -af "volume={g:.2f}dB,aresample=192000,alimiter=limit=0.76:attack=3:release=60:level=disabled,aresample=48000" -c:a pcm_s24le master.wav', shell=True)
        v = f'ffmpeg -v error -y -r {FPS} -i out/%05d.jpg'; x = '-c:v libx264 -preset slow -b:v 6200k -maxrate 11M -bufsize 16M -pix_fmt yuv420p'
        subprocess.check_call(f'{v} -i master.wav {x} -c:a aac -b:a 192k -shortest -movflags +faststart {sys.argv[2]}', shell=True)
