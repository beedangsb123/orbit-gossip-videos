"""Orbit Gossip 035 — Space Scandals: "BORDER CONTROL" — interstellar comet 3I/ATLAS at Solar System passport control. Photoreal (PLAYBOOK 2026-12-29).
Framework: border security (officer F = Laura, traveler comet M = Charlie): passport, speeding, liquids scan, date of birth, length of stay.
Facts: NASA Science "3I/ATLAS Facts and FAQs" (third known interstellar object; ~137,000 mph when discovered; hyperbolic, never comes back; past Jupiter Mar 2026);
ESA "Five things Juice has revealed about Comet 3I/ATLAS" 2 Apr 2026 (2,000 kg water vapour/s on 2 Nov 2025 = 70 Olympic pools per day; likely created more than 10 billion years ago).
Picture: Rubin Observatory Dec 2025 photo split into comet_layer.png + star_layer.png (see prep in LOG), Gemini South photos, Hubble, SDO Sun footage, a real Olympic pool (depth3d), Webb Cosmic Cliffs,
Cassini-map Jupiter (photoplanet), NASA black-hole visualization. usage in work dir: render_035.py stills <prefix> t... | full a b out.mp4"""
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, cairo
import cine as K
from photoplanet import Planet
from engine import text, text_w, ease, eout, lerp, rrect, end_card_logo, W, H, FPS

META = json.load(open("meta.json")); ST = [0.0]
for m in META: ST.append(ST[-1] + m["dur"])
SPEECH = ST[-1]; END = 1.5; TOTAL = SPEECH + END
def wt(i, j): return ST[i] + META[i]["words"][j][1]

WS = []
for i, m in enumerate(META):
    ws = m["words"]; k = 0
    while k < len(ws):
        w, a, b = ws[k]
        if i == 2 and w == "a" and ws[k + 1][0] == "hundred": WS.append(("137,000", ST[i] + a, ST[i] + ws[k + 3][2], i)); k += 4; continue
        WS.append(({"Seventy": "70"}.get(w, w), ST[i] + a, ST[i] + b, i)); k += 1

rd = lambda p: cv2.imread(p)[:, :, ::-1].astype(np.float32)
COM, STAR = rd("comet_layer.png"), rd("star_layer.png"); HX, HY = 2466, 606
COMS = cv2.resize(COM, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
YEL = (1.0, .86, .25); RED = (.92, .16, .18); NAVY = (.05, .08, .2); GRN = (.35, .95, .5)
SF = sorted(os.listdir("sf")); BH = sorted(os.listdir("bhf"))
PJ = Planet("jupmap.jpg"); _C = {}
def lazy(k, fn):
    if k not in _C: _C[k] = fn()
    return _C[k]
def ping(t, n, sp=.6): x = int(t * 30 * sp) % (2 * n - 2); return x if x < n else 2 * n - 2 - x
def warp(a, x, y, s, rot, ax, ay, mode=cv2.BORDER_CONSTANT):
    """anchor (ax, ay) of `a` lands on (x, y); scale s; rotation rot (rad, clockwise on screen)"""
    c, n = math.cos(rot) * s, math.sin(rot) * s
    return cv2.warpAffine(a, np.float32([[c, -n, x - c * ax + n * ay], [n, c, y - n * ax - c * ay]]), (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR, borderMode=mode)
def screen(f, s): return 255 - (255 - np.clip(f, 0, 255)) * (255 - np.clip(s, 0, 255)) / 255
def stars(x=0, y=0, s=1.0, rot=0.0, g=1.25): return warp(STAR, W / 2 + x, H / 2 + y, s, rot, 1300, 1700, cv2.BORDER_REFLECT) * g + np.float32((10, 14, 26))
def comet(f, x, y, s, rot=0.0, g=1.1, tint=(1, 1, 1)):
    c = warp(COM, x, y, s, rot, HX, HY) if s >= .3 else warp(COMS, x, y, s * 4, rot, HX / 4, HY / 4)
    return screen(f, c * g * np.float32(tint))
def fit(a, z=1.0, cx=.5, cy=.5, dx=0.0, dy=0.0, rot=0.0):
    s = max(W / a.shape[1], H / a.shape[0]) * z; return warp(a, W / 2 + dx, H / 2 + dy, s, rot, a.shape[1] * cx, a.shape[0] * cy, cv2.BORDER_REFLECT)
def gold(s):
    g = np.clip((s.max(2) * .6 + s.mean(2) * .4 - 10) / 175, 0, 1.25)
    return np.stack([255 * np.clip(g * 1.75, 0, 1), 255 * np.clip(g * 1.25 - .10, 0, 1) ** 1.35, 190 * np.clip(g * 1.3 - .55, 0, 1) ** 1.5], 2)
def sun_dome(f, t, top=.55, z=1.1, dx=0):
    s = rd("sf/" + SF[ping(t, len(SF))]); sh, sw = s.shape[:2]
    s = cv2.warpAffine(s, np.float32([[z, 0, W / 2 - sw / 2 * z + dx], [0, z, H - sh * z * top]]), (W, H), flags=cv2.INTER_LINEAR)
    r = (np.clip((np.arange(H) - (H - sh * z * top)) / 460, 0, 1) ** 1.3)[:, None, None]; s = gold(s) * r; return screen(f * (1 - np.clip(s.mean(2, keepdims=True) / 50, 0, 1)), s)
def bloom(f, k=.5):
    b = cv2.GaussianBlur(cv2.resize(np.clip(f - 150, 0, 255).astype(np.float32), (W // 4, H // 4)), (0, 0), 14); return f + cv2.resize(b, (W, H)) * k
def mblur(f, ang, n):
    n = int(n) | 1
    if n < 3: return f
    k = np.zeros((n, n), np.float32); c = n // 2; dx, dy = math.cos(ang) * c, math.sin(ang) * c
    cv2.line(k, (int(round(c - dx)), int(round(c - dy))), (int(round(c + dx)), int(round(c + dy))), 1.0); return cv2.filter2D(f, -1, k / k.sum())

# ---------- overlays ----------
def claim(c, s, y=1215, size=104, pul=1.0):
    text(c, s, W / 2, y, min(size, size * 980 / max(1, text_w(c, s, size))) * pul, col=(1, 1, 1), stroke=13)
def lower3(c, s, t0, t, y=1250, col=YEL, sub=None, sz=54):
    if t < t0: return
    a = ease((t - t0) / .16); sz = min(sz, sz * 860 / max(1, text_w(c, s, sz))); w = text_w(c, s, sz) + 90; x = W / 2 - w / 2 - (1 - a) * 80
    c.set_source_rgba(*NAVY, .84 * a); rrect(c, x, y - 52, w, 92, 14); c.fill(); c.set_source_rgba(*col, a); rrect(c, x, y - 52, 14, 92, 7); c.fill()
    text(c, s, x + w / 2 + 6, y + 6, sz, alpha=a)
    if sub: text(c, sub, W / 2, y + 78, 29, col=(1, 1, 1), alpha=.95 * a, stroke=5)
def bug(c, label, val, col=YEL, x=W / 2 - 250, y=300, w=500):
    c.set_source_rgba(*NAVY, .88); rrect(c, x, y, w, 158, 16); c.fill(); c.set_source_rgba(*col, 1); rrect(c, x, y, w, 46, 16); c.fill(); c.rectangle(x, y + 26, w, 20); c.fill()
    text(c, label, x + w / 2, y + 34, 28, col=NAVY); text(c, val, x + w / 2, y + 127, 76)
def stamp(c, s, x, y, k, sz=92, col=RED, ang=-.16, sub=None):
    if k <= 0: return
    z = 1 + 1.1 * (1 - eout(min(1, k))) ; c.save(); c.translate(x, y); c.rotate(ang); c.scale(z, z)
    w = text_w(c, s, sz) + 80; h = sz * 1.55 + (44 if sub else 0); a = min(1, k * 1.5)
    c.set_source_rgba(1, 1, 1, .92 * a); rrect(c, -w / 2, -h / 2, w, h, 20); c.fill()
    c.set_source_rgba(*col, a); c.set_line_width(9); rrect(c, -w / 2 + 10, -h / 2 + 10, w - 20, h - 20, 14); c.stroke()
    text(c, s, 0, sz * .36 - (22 if sub else 0), sz, col=col, alpha=a)
    if sub: text(c, sub, 0, h / 2 - 30, 29, col=col, alpha=a)
    c.restore()
def badge(c):
    s = "SPACE SCANDALS · BORDER CONTROL"; sz = 27; w = text_w(c, s, sz) + 48
    c.set_source_rgba(0, 0, 0, .5); rrect(c, W / 2 - w / 2, 168, w, 48, 24); c.fill(); text(c, s, W / 2, 201, sz, col=(1, .93, .8))
def itag(c, s): text(c, s, W / 2, 1572, 25, col=(1, 1, 1), stroke=5, alpha=.9)

RUB = "Real photo: Rubin Observatory, Dec 2025 (motion added)"
def hook(t, k=0.0):
    """Rubin comet, head big in the upper half. t=0 is the loop frame; k 0..1 = pull back"""
    s = lerp(1.20, .84, k); z = 1 + .012 * t; dr = 26 * t
    f = stars(-250 - dr * .9, 240 + dr * .9, 1.12, 0)
    return comet(f, lerp(700, 765, k) + 5 * math.sin(t * 1.7), lerp(570, 470, k), s * z, -.10, 1.14)

def lineup(t, c):
    u = t - ST[1]; a, b = .78, wt(1, 3) - ST[1] - .02
    if u < a:
        im = lazy("oum", lambda: cv2.GaussianBlur(rd("img/oum.jpg"), (0, 0), .8)); f = fit(im, 1.25 + .25 * u, 844 / 1670, 482 / 950)
        lower3(c, "VISITOR 1: ʻOUMUAMUA, 2017".replace("ʻ", "'"), ST[1], t); itag(c, "Real photo: ESO / K. Meech et al. (it's the circled dot)")
    elif u < b:
        im = lazy("bor", lambda: rd("img/bor2.jpg")); f = fit(im, 1.55 + .2 * (u - a), 830 / 2000, 890 / 2000, dy=-120) * 1.25
        lower3(c, "VISITOR 2: BORISOV, 2019", ST[1] + a, t); itag(c, "Real photo: Gemini Observatory / NOIRLab")
    else:
        f = hook((u - b) * 1.0, 1.75 - .30 * (u - b)); f = K.zoomed(f, 1 + .10 * (1 - eout((u - b) / .3)), (.6, .3))
        lower3(c, "VISITOR 3: COMET 3I/ATLAS, 2025", ST[1] + b, t); itag(c, RUB)
    d = min(abs(u - x) for x in (0, a, b)) ; return f + (45 * max(0, 1 - d / .10) if u > .02 else 0)

def speed(t, c):
    u = t - ST[2]; im = lazy("gs", lambda: rd("img/noirlab2525a.jpg"))
    def prep():   # split the real Gemini South photo: comet stays, star streaks rush by
        cx, cy = 486, 550; yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32); a0 = math.radians(-12)
        X = (xx - cx) * math.cos(a0) + (yy - cy) * math.sin(a0); Y = -(xx - cx) * math.sin(a0) + (yy - cy) * math.cos(a0)
        m = np.exp(-(np.clip(np.abs(X + 95) - 120, 0, None) / 40) ** 2 - (np.clip(np.abs(Y) - 44, 0, None) / 20) ** 2)[..., None]
        b = im * (1 - m) + np.float32((9, 11, 13)) * m
        for ax, n in ((1, 150), (0, 150)):     # cross-fade opposite edges -> seamless tile
            b = np.moveaxis(b, ax, 0); w = np.linspace(0, 1, n, dtype=np.float32)[:, None, None]; h = b[:n] * w + b[-n:] * (1 - w); b = np.moveaxis(np.concatenate([h, b[n:-n]]), 0, ax)
        return b.astype(np.float32), np.clip(im - 14, 0, 255) * m
    bg, cm = lazy("gs2", prep); v = lerp(500, 1500, ease(u / 1.6)); d = 500 * u + 500 * u * u * .9
    ang = math.radians(-12); L = 1100; s = 2.1
    yy, xx = lazy("grid", lambda: np.mgrid[0:H, 0:W].astype(np.float32)); X = (xx - W / 2) / s; Y = (yy - 760) / s
    px = 486 + X + d / s * math.cos(ang); py = 550 + Y + d / s * math.sin(ang)
    f = cv2.remap(bg, (px % bg.shape[1]).astype(np.float32), (py % bg.shape[0]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    f = mblur(f, ang, 9 + 34 * ease(u / 1.4)) * 1.5
    sh = 5 * ease(u / 1.5); f = screen(f, warp(cm, W / 2 + 60 + sh * math.sin(t * 61), 760 + sh * math.sin(t * 47), 3.6, 0, 486, 550) * 1.35)
    k = eout((t - wt(2, 4)) / (wt(2, 7) - wt(2, 4)))
    bug(c, "SPEED CAMERA", f"{int(round(137 * max(0.0, k))) * 1000:,} mph", col=RED if k >= 1 else YEL, w=560, x=W / 2 - 280); itag(c, "Real photo: Gemini South, Aug 2025 (motion added) · speed: NASA"); return f

def sunpull(t, c):
    u = t - ST[3]; d = ST[4] - ST[3]; k = ease(u / d) ** 1.3; f = sun_dome(stars(120 * u, -60 * u, 1.0), t, top=.50 + .05 * k, z=1.25)
    x = lerp(200, 640, k); y = lerp(330, 880, k); r = -math.radians(lerp(72, 98, k))     # head down, tail away from the Sun
    f = comet(f, x, y, lerp(.50, .82, k), r + math.pi, 1.15); f = bloom(f, .45)
    lower3(c, "THE SUN'S GRAVITY SPED IT UP", wt(3, 3), t, y=1270); itag(c, "Composite: Rubin comet photo + NASA SDO Sun footage, not to scale"); return f

def xray(t, c):
    u = t - ST[4]; d = wt(5, 3) - ST[4]
    k = eout(u / .55); x = lerp(-700, 700, k) + 26 * u; m = (warp(COM, x, 660, 1.05, -.45, HX, HY)).max(2) / 255.
    yy = np.arange(H, dtype=np.float32)[:, None]
    m = np.clip((m - .045) * 1.17, 0, 1); P = np.float32([[236, 240, 238], [250, 205, 130], [240, 140, 40], [90, 170, 70], [25, 90, 170], [12, 30, 90]]); q = m * (len(P) - 1); i = np.clip(q.astype(int), 0, len(P) - 2); fr = (q - i)[..., None]
    f = P[i] * (1 - fr) + P[i + 1] * fr; e = np.abs(cv2.Laplacian(cv2.GaussianBlur(m, (0, 0), 5), cv2.CV_32F))[..., None]; f = f - e * 900
    belt = ((yy > 1010) & (yy < 1030)) * 70. + (yy > 1030) * (16 + 14 * (((np.arange(W)[None] + 420 * u) % 90) < 8)); f = f - (belt * (1 - m))[..., None]
    f = f - ((np.arange(H) % 4 < 1) * 9)[:, None, None]; f = f * (1 - .12 * np.abs(np.linspace(-1, 1, W))[None, :, None])
    sx = W * (.5 + .55 * math.sin(u * 3.0 - 1.2)); f = f - (np.exp(-((np.arange(W) - sx) / 9) ** 2) * 130)[None, :, None] * np.float32((1, .1, .6))
    if t < wt(5, 0) + .15: lower3(c, "BAGGAGE SCAN: 3I/ATLAS", ST[4] + .1, t, y=1250)
    else: lower3(c, "LIQUID DETECTED", wt(5, 0) + .15, t, y=1250, col=RED)
    p = max(0, 1 - (t - wt(5, 0) - .15) / .5) if t > wt(5, 0) + .15 else 0; f = f * (1 - np.float32((0, .55, .55)) * p)
    itag(c, "Rubin comet photo in X-ray scanner colors (illustration)"); return f

def pool(t, c):
    from depth3d import Shot
    S = lazy("pool", lambda: Shot(cv2.imread("img/pool0.jpg"), "push", 1.1, (.515, .5))); u = t - wt(5, 3); d = ST[6] - wt(5, 3)
    f = S.frame(min(1, u / d))[:, :, ::-1].astype(np.float32); f = K.zoomed(f, 1.0 + .17 * u, (.5, .45))
    lower3(c, "70 OLYMPIC POOLS OF WATER", wt(5, 3), t, y=1250); itag(c, "Photo: Tânia Rêgo/Agência Brasil, CC BY 3.0 BR · water: ESA Juice"); return f

def grid70(t, c):
    u = t - ST[6]
    def mk():
        p = rd("img/pool5.jpg"); h, w = p.shape[:2]; cw = int(h * .8); p = p[:, (w - cw) // 2:(w + cw) // 2]; return p
    p = lazy("tile", mk)
    def sheet():   # 7 x 10 = 70 pools at full resolution tw x th each
        tw, th = 308, 384; q = cv2.resize(p, (tw - 8, th - 8), interpolation=cv2.INTER_AREA); s = np.full((th * 10, tw * 7, 3), 235, np.float32)
        for r in range(10):
            for k in range(7): s[r * th + 4:r * th + th - 4, k * tw + 4:k * tw + tw - 4] = q * (1 - .06 * ((r * 7 + k * 3) % 4))
        return s
    s = lazy("sheet", sheet); k = ease(u / 1.15); z = math.exp(lerp(math.log(3.6), math.log(1080 / 2156), k)) if u < 1.15 else 1080 / 2156 * (1 + .015 * (u - 1.15))
    ax, ay = lerp(3.5 * 308, 1078, k), lerp(4.5 * 384, 1920, k); f = warp(s, W / 2, H / 2, z, 0, ax, ay, cv2.BORDER_REFLECT)
    if t >= ST[7] + .1: stamp(c, "70 POOLS A DAY", W / 2, 900, (t - ST[7] - .1) / .16, 96, sub="measured by ESA's Juice, Nov 2, 2025")
    if k > .9: itag(c, "70 × an Olympic pool (Rio 2016) · Brasil2016.gov.br, CC BY 3.0 BR")
    return f

def birth(t, c):
    if t < ST[9]:
        u = t - ST[8]; im = lazy("gn", lambda: cv2.GaussianBlur(rd("img/noirlab2532a.jpg"), (0, 0), 1.1)); f = fit(im, 1.0 + .55 * eout(u / .35) + .10 * u, 476 / 916, 420 / 847, dy=-250) * 1.3
        lower3(c, "DATE OF BIRTH: ???", ST[8] + .1, t); itag(c, "Real photo: Gemini Observatory / NOIRLab, Nov 2025"); return f
    u = t - ST[9]; im = lazy("car", lambda: rd("carina.jpg")); f = fit(im, 1.12 - .02 * u, lerp(.33, .40, u / 2.4), .5)
    lower3(c, "LIKELY 10+ BILLION YEARS OLD", ST[9] + .15, t, sub="Our Sun: 4.6 billion"); itag(c, "Real Webb photo of newborn stars: NASA, ESA, CSA, STScI · age: ESA"); return f

def leave(t, c):
    u = t - ST[10]; d = ST[12] - ST[10]; k = u / d; f = stars(-60 * u, 30 * u, 1.1, .3)
    f = f.astype(np.float32); y = lerp(1000, 330, k ** .8); x = lerp(260, 800, k ** .9); s = .95 * (1 - k) ** 1.5 + .11
    f = PJ.draw(f, 760 - 40 * k, 1500, 640, .6 + u * .10, light=(-.55, -.62, .55), gain=1.55, rim=(255, 210, 170), tilt=.2)
    f = comet(f, x, y, s, -.10, 1.25)
    if t < wt(11, 2): lower3(c, "PASSED JUPITER, MARCH 2026", ST[10] + .15, t, y=1250)
    else: stamp(c, "ONE-WAY TRIP", W / 2, 1010, (t - wt(11, 2)) / .16, 104, sub="path too fast to ever come back (NASA)")
    itag(c, "Illustration: Rubin comet photo + Cassini map of Jupiter, not to scale"); return f

def follow(t, c):
    if t < wt(12, 3) - .05:
        u = t - ST[12]; f = hook(u + .5, 1.0 + .25 * u); lower3(c, "FOLLOW SPACE SCANDALS", ST[12] + .05, t); itag(c, RUB); return f
    u = t - wt(12, 3) + .05; a = rd("bhf/" + BH[min(len(BH) - 1, int(u * 30))])
    f = warp(a, W / 2, 760, 1.30 + .10 * u, -.18, 960, 470); g = cv2.GaussianBlur(cv2.resize(f, (W // 8, H // 8)), (0, 0), 16); f = f * 1.15 + cv2.resize(g, (W, H)) * .8
    f = screen(f, stars(20 * u, 0, 1.0, 1.2, .8) * (1 - np.clip(f.max(2, keepdims=True) / 40, 0, 1)) * hole(u))
    lower3(c, "TOMORROW: FEEDING TIME", wt(12, 3), t); itag(c, "NASA visualization: Goddard / Jeremy Schnittman"); return f
def hole(u):   # no stars inside the shadow
    yy, xx = lazy("grid", lambda: np.mgrid[0:H, 0:W].astype(np.float32)); s = 1.3 + .1 * u
    return np.clip((np.hypot(xx - W / 2, yy - 770) - 250 * s) / 60, 0, 1)[..., None]

def shot(t, c):
    L = ST
    if t < L[1]:
        tz = wt(0, 4); k = 1.55 * eout((t - tz) / .45) if t > tz else 0; f = hook(t, k)
        f = K.zoomed(f, 1 + (.10 * ease((t - .42) / .16) + .16 * ease((t - wt(0, 2)) / .16) + .04 * max(0, t - wt(0, 2))) * (1 - ease((t - tz) / .3)), (.62, .3))
        if .42 < t < 1.5:   # passport scanner light sweeps down the comet
            y = lerp(-60, H + 60, (t - .42) / 1.05); f = f + (np.exp(-((np.arange(H) - y) / 16) ** 2) * 190 + np.exp(-np.clip(y - np.arange(H), 0, None) / 130) * (np.arange(H) < y) * 38)[:, None, None] * np.float32((.35, 1, .55))
        claim(c, "FROM ANOTHER STAR?!", pul=1 + .13 * max(0, 1 - abs(t - tz - .12) / .2)); itag(c, RUB); return f
    if t < L[2]: return lineup(t, c)
    if t < L[3]: return speed(t, c)
    if t < L[4]: return sunpull(t, c)
    if t < wt(5, 3): return xray(t, c)
    if t < L[6]: return pool(t, c)
    if t < L[8]: return grid70(t, c)
    if t < L[10]: return birth(t, c)
    if t < L[12]: return leave(t, c)
    if t < L[13]: return follow(t, c)
    if t < SPEECH:   # next traveler glides in and settles exactly on frame 0
        u = t - L[13]; k = eout(u / (SPEECH - L[13] - .25)); f = stars(-250 - 700 * (1 - k), 240 + 700 * (1 - k), 1.12, 0); f = mblur(f, math.radians(-45), 60 * (1 - k))
        f = comet(f, lerp(-250, 700, k), lerp(1500, 570, k), lerp(.7, 1.20, k), -.10, 1.14)
        if t > wt(13, 1): claim(c, "FROM ANOTHER STAR?!", pul=1 + .3 * (1 - eout((t - wt(13, 1)) / .2)))
        itag(c, RUB); return f
    u = t - SPEECH; f = hook(0.4 + u, .9) * .8
    end_card_logo(c, u, W / 2, 760, 250, LOGO)
    if u > .15: text(c, "FOLLOW @orbit.gossip", W / 2, 1130, 62, stroke=9, alpha=ease((u - .15) / .25))
    if u > .35: text(c, "Tomorrow: a black hole at feeding time", W / 2, 1235, 42, col=YEL, stroke=7, alpha=ease((u - .35) / .25))
    return f

LOGO = cairo.ImageSurface.create_from_png("logo_og.png")
_yy = np.arange(H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
_RB = np.clip(1 - (H - _yy) / 420, 0, 1) ** 1.2; _RT = np.clip(1 - _yy / 420, 0, 1) ** 1.2

def frame(t):
    a = np.zeros((H, W, 4), np.uint8); s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    f = shot(t, c); f = K.grade(np.clip(f, 0, 255), t, vign=.2, grain=3.5, lift=30, tint=(80, 105, 160)); f = K.edge_texture(f, t)
    for sl, ramp in ((slice(H - 150, H), _RB), (slice(0, 150), _RT)):
        m_ = float(f[sl].mean())
        if m_ < 34: f = f + (ramp * (34 - m_) * 1.25)[..., None] * (f[sl].mean((0, 1)) + 8) / (m_ + 8)
    f = np.clip(f, 0, 255)
    if t < SPEECH:
        badge(c); K.words(c, [(w, a_, b_) for w, a_, b_, i in WS], t, y=1445, size=66)
    s.flush(); al = a[..., 3:4] / 255.
    return np.clip(f * (1 - al) + a[..., 2::-1].astype(np.float32), 0, 255).astype(np.uint8)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ims = [cv2.resize(frame(float(x)), (540, 960), interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        cv2.imwrite(sys.argv[2] + ".jpg", np.hstack(ims)[:, :, ::-1])
    else:
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print("frames", a, b, "total", TOTAL)
