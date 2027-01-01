"""Orbit Gossip 036 — Space Scandals: "FEEDING TIME" — Swift J0230, the black hole that eats a star one bite at a time. Photoreal.
Framework: NATURE DOCUMENTARY (M = hushed British narrator uk_m_nature, F = whispering American cameraman us_m_cameraman). First FREE-VOICE video (Qwen3-TTS).
Whenever the cameraman talks the picture goes handheld with thin viewfinder corners + REC; the narrator gets calm, steady shots.
Facts: NASA 7 Sep 2023 "Swift learns a new trick, spots a snacking black hole" (Sun-like star, > 200,000 solar masses, ~3 Earth masses a pass, outbursts roughly every few weeks, > 500 million light-years);
Pasham et al. 2024 (arXiv 2411.05948): no eruptions in Jun-Sep 2023 and Jul-Sep 2024, so they seem to have stopped; another model (a stripped Jupiter-size planet) is possible.
Picture: NASA animations SVS 14408 (this very event), 12005, 13326; real photos: DSCOVR EPIC Earth, Pan-STARRS galaxy (Niels Bohr Institute/D. Malesani), New Horizons Pluto, SDO Sun.
Work dir folders: sn/ (14408, 30 fps) d3/ (13326 360 sim from 8 s) sw/ (12005 from 13.5 s) sf/ (SDO disc) img/. usage: render_036.py stills <prefix> t... | full a b out.mp4 | events"""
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
    """frame of an image folder at time t (s, 30 fps) with sub-frame blending (slow motion without stutter)"""
    x = min(max(t * 30, 0), n - 1.001); i = int(x); u = x - i; g = lambda j: rd(f"{d}/{j + 1:04d}.jpg")
    return g(i) if u < .05 else g(i) * (1 - u) + g(i + 1) * u
SN = lambda t: seq("sn", t, 2040); D3 = lambda t: seq("d3", t - 8, 210); SW = lambda t: seq("sw", t - 13.5, 240)
def warp(a, x, y, s, rot, ax, ay, mode=cv2.BORDER_CONSTANT):
    """point (ax, ay) of `a` lands on (x, y); scale s; rotation rot (rad, clockwise on screen)"""
    c, n = math.cos(rot) * s, math.sin(rot) * s
    return cv2.warpAffine(a, np.float32([[c, -n, x - c * ax + n * ay], [n, c, y - n * ax - c * ay]]), (W, H), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_CUBIC, borderMode=mode)
def cam(a, cx, cy, z=1.0):
    """9:16 window of a 16:9 frame centred on (cx, cy), never past its edge"""
    s = H / a.shape[0] * z; hw, hh = W / 2 / s, H / 2 / s
    return warp(a, W / 2, H / 2, s, 0, min(max(cx, hw), a.shape[1] - hw), min(max(cy, hh), a.shape[0] - hh), cv2.BORDER_REFLECT)
def screen(f, s): return 255 - (255 - np.clip(f, 0, 255)) * (255 - np.clip(s, 0, 255)) / 255
def sharp(f, k=.5): return f + k * (f - cv2.GaussianBlur(f, (0, 0), 2.4))
def glow(f, k=.6, s=22):
    b = cv2.GaussianBlur(cv2.resize(np.clip(f, 0, 255), (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), s / 2); return f + cv2.resize(b, (W, H)) * k
def deep(t, g=.55, rot=.4):
    """real Hubble deep field as a far, small background, drifting"""
    a = lazy("hudf", lambda: cv2.GaussianBlur(np.clip(rd("img/hudf.jpg") - 18, 0, None), (0, 0), .8)); return warp(a, W / 2, H / 2, .62, rot, 1150 + 9 * t, 1050 - 5 * t, cv2.BORDER_REFLECT) * g
def over(f, t, g=.55, rot=.4, src=None):
    """deep field only where the picture itself is dark (no stars shining through a disk)"""
    m = cv2.resize(np.clip(f if src is None else src, 0, 255).max(2).astype(np.float32), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))), (0, 0), 1.5); m = cv2.resize(m, (W, H))
    return screen(f, deep(t, g, rot) * (1 - np.clip((m - 12) / 30, 0, 1))[..., None])
def shake(f, t, k=1.0):
    dx = k * (9 * math.sin(t * 5.3) + 6 * math.sin(t * 9.1 + 1)); dy = k * (8 * math.sin(t * 4.4 + 2) + 6 * math.sin(t * 10.7)); r = k * .006 * math.sin(t * 3.7)
    return warp(f, W / 2 + dx, H / 2 + dy, 1.035, r, W / 2, H / 2, cv2.BORDER_REFLECT)

# ---------- overlays ----------
def claim(c, s, y=400, size=112, pul=1.0): text(c, s, W / 2, y, min(size, size * 980 / max(1, text_w(c, s, size))) * pul, col=(1, 1, 1), stroke=14)
def lower3(c, s, t0, t, y=1265, col=YEL, sub=None, sz=54):
    if t < t0: return
    a = ease((t - t0) / .16); sz = min(sz, sz * 860 / max(1, text_w(c, s, sz))); w = text_w(c, s, sz) + 90; x = W / 2 - w / 2 - (1 - a) * 80
    c.set_source_rgba(*NAVY, .84 * a); rrect(c, x, y - 52, w, 92, 14); c.fill(); c.set_source_rgba(*col, a); rrect(c, x, y - 52, 14, 92, 7); c.fill()
    text(c, s, x + w / 2 + 6, y + 6, sz, alpha=a)
    if sub: text(c, sub, W / 2, y + 78, 30, col=(1, 1, 1), alpha=.95 * a, stroke=6)
def finder(c, t, i):
    """cameraman's viewfinder: four thin corners + blinking REC"""
    c.set_source_rgba(1, 1, 1, .8); c.set_line_width(5)
    for x, y, sx, sy in ((90, 270, 1, 1), (W - 90, 270, -1, 1), (90, 1330, 1, -1), (W - 90, 1330, -1, -1)):
        c.move_to(x + 80 * sx, y); c.line_to(x, y); c.line_to(x, y + 80 * sy); c.stroke()
    if (t - ST[i]) % .9 < .6: c.set_source_rgba(.95, .1, .1, 1); c.arc(140, 320, 13, 0, 7); c.fill()
    text(c, "REC", 168, 332, 34, align="left", stroke=4)
def badge(c):
    s = "SPACE SCANDALS · FEEDING TIME"; sz = 27; w = text_w(c, s, sz) + 48
    c.set_source_rgba(0, 0, 0, .5); rrect(c, W / 2 - w / 2, 168, w, 48, 24); c.fill(); text(c, s, W / 2, 201, sz, col=(1, .93, .8))
def itag(c, s): text(c, s, W / 2, 1572, 25, col=(1, 1, 1), stroke=5, alpha=.9)
A14 = "NASA animation of this black hole (artist's concept)"

def hero(t):
    """the star in front of the black hole; t = seconds after the loop frame (3.4 s in NASA's clip). The camera leads the star."""
    f = SN(3.4 + t); return sharp(cam(f, 1000 - 42 * t, 540), .6)
EARTH = lambda: lazy("epic", lambda: rd("img/epic.jpg"))
def earth(f, x, y, r, rot=0.0, stretch=1.0, ang=0.0, g=1.35):
    """real DSCOVR photo of Earth, cut round; stretch > 1 pulls it long along `ang` (falling in)"""
    a = EARTH(); s = r / 812; R = int(r * max(1, stretch) * 1.15) + 2
    x0, x1, y0, y1 = max(0, int(x - R)), min(W, int(x + R)), max(0, int(y - R)), min(H, int(y + R))
    if x1 <= x0 or y1 <= y0 or r < 2: return f
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); X, Y = xx - x, yy - y; ca, sa = math.cos(ang), math.sin(ang)
    u, v = (X * ca + Y * sa) / stretch, (-X * sa + Y * ca) * stretch ** .5; px, py = u * ca - v * sa, u * sa + v * ca; d = np.hypot(px, py)
    cr, sr = math.cos(rot), math.sin(rot); mx, my = (px * cr + py * sr) / s, (-px * sr + py * cr) / s
    src = lazy("epic_s", lambda: cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA)) if s < .5 else a; k = src.shape[0] / 2048
    tx = cv2.remap(src, (1024 * k + mx * k).astype(np.float32), (1024 * k + my * k).astype(np.float32), cv2.INTER_LINEAR) * g
    al = np.clip((r - d) / 1.6, 0, 1)[..., None]; h = (np.exp(-np.clip(d - r, 0, None) / (r * .05)) * (d >= r) * 70)[..., None] * np.float32((.4, .65, 1))
    f[y0:y1, x0:x1] = (f[y0:y1, x0:x1] + h) * (1 - al) + tx * al; return f

def s0(t, c):
    tb = wt(0, 7) - .05
    if t < tb:
        f = hero(t); z = 1 + .16 * ease((t - .38) / .2) + .12 * max(0, t - .6) / 3; f = K.zoomed(f, z, (.5, .62))
        claim(c, "3 EARTHS PER BITE", pul=1 + .05 * max(0, 1 - abs(t - .5) / .18)); itag(c, A14); return f
    u = t - tb; f = SW(14.35 + .75 * u)      # the star's gas is pulled off in one long string (turned so that it hangs down the screen)
    f = warp(f, 560, 500, 1.34 + .10 * u, -math.radians(50) - .05 * u, 1340, 280); f = glow(sharp(f, .5), .5); f = over(f, t, .5); tb2 = wt(0, 8)
    k = max(0, 1 - abs(t - tb2 - .03) / .12); itag(c, "NASA animation: a star being pulled apart (artist's concept)"); return f + 70 * k * np.float32((1, .7, .4))
def s1(t, c):
    u = t - ST[1]; f = sharp(cam(SN(10.2 + u * .9), 880 - 60 * u, 540, 1.0), .4) * 1.05; f = shake(K.zoomed(f, 1 + .03 * u), t); finder(c, t, 1); itag(c, A14); return f
def s2(t, c):
    te, tl = wt(2, 5) - .05, wt(2, 7) - .05
    if t < tl:
        u = t - ST[2]; f = SW(15.25 + .42 * u)      # the string of gas whips round the (invisible) hole
        f = warp(f, 500, 690, 1.30 + .05 * u, .10 - .03 * u, 600, 800); f = glow(sharp(f, .7) * 1.45, .55); f = over(f, t, .6, 1.0)
        if t >= te:
            for j in range(3):
                k = eout((t - te - .17 * j) / .28)
                if k > 0: f = earth(f, 235 + 305 * j, 1085, 132 * (k + .12 * math.sin(k * math.pi)), .1 * j)
            lower3(c, "ONE BITE = ABOUT 3 EARTHS", te + .25, t, y=1262, sub="of star gas, by weight (NASA estimate)")
            itag(c, "NASA animation (artist's concept) + real NASA DSCOVR photo of Earth")
        else: itag(c, "NASA animation: a star being pulled apart (artist's concept)")
        return f
    u = t - tl; tt = 15.9 + 1.05 * u; x = float(np.interp(tt, (15.5, 16, 16.25, 16.5, 16.75, 17, 17.25, 17.6), (820, 960, 1010, 1000, 920, 770, 600, 540)))
    f = sharp(cam(SN(tt), x, 540), .4); itag(c, A14); return f
def s3(t, c):
    """three real Earths fall into NASA's black hole, one after another"""
    u = t - ST[3]; f = D3(11.05 + .35 * u); cx, cy = 540, 760; f = warp(f, cx, cy, .86 + .05 * u, -.25, 1200, 1200); f = glow(f * 1.12, .7); f = over(f, t, .6, 1.6)
    for j, (x0, y0) in enumerate(((200, 1190), (880, 1130), (850, 440))):
        p = min(1, max(0, (u + .05 - .33 * j) / .62)) ** 1.5
        if p >= 1: continue
        a0 = math.atan2(y0 - cy, x0 - cx); d0 = math.hypot(x0 - cx, y0 - cy); a = a0 + 1.9 * p ** 1.6; d = d0 * (1 - p) ** .8; x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        f = earth(f, x, y, 150 * (1 - p) ** .6, .4 * j + p, 1 + 1.5 * p, math.atan2(cy - y, cx - x))
    f = shake(f, t); finder(c, t, 3); itag(c, "Illustration, not to scale: NASA black hole simulation + real Earth photo"); return f
def s5(t, c):
    u = t - ST[5]; f = sharp(cam(SN(12.9 + u * .9), 700 + 30 * u, 540, 1.0 + .08 * u), .4) * .92; f = shake(f, t); finder(c, t, 5); itag(c, A14); return f
SDO = lambda t: seq("sf", (t * .6) % 3.4, 108)
def gold(s):
    g = np.clip((s.max(2) * .6 + s.mean(2) * .4 - 10) / 175, 0, 1.25)
    return np.stack([255 * np.clip(g * 1.75, 0, 1), 255 * np.clip(g * 1.25 - .10, 0, 1) ** 1.35, 190 * np.clip(g * 1.3 - .55, 0, 1) ** 1.5], 2)
A_, E_, TH, BX, BY = 545, .74, math.radians(64), 400, 580; B_ = A_ * math.sqrt(1 - E_ * E_)
def pos(E): x, y = A_ * (math.cos(E) - E_), B_ * math.sin(E); return BX - x * math.cos(TH) - y * math.sin(TH), BY - x * math.sin(TH) + y * math.cos(TH)     # the long side points down-right
def solve(M):
    E = M
    for _ in range(14): E = E - (E - E_ * math.sin(E) - M) / (1 - E_ * math.cos(E))
    return E
def orbit(c, t, M, dash):
    """a real photo of our Sun (as the star) on a long orbit round NASA's simulated black hole; M = laps done, whole numbers = the close pass"""
    near = max(0, 1 - abs(M - round(M)) / .10); b = warp(D3(10.1 + .1 * (t - ST[4])), BX, BY, .46, -.2, 1200, 1200); f = over(glow(b * (1.1 + .9 * near), .6 + 1.3 * near, 16), t, .7, 2.2)
    if dash > 0:
        c.set_source_rgba(1, .88, .45, .8); c.set_line_width(5); c.set_dash([20, 15]); n = int(160 * dash)
        for k in range(n + 1): (c.move_to if k == 0 else c.line_to)(*pos(2 * math.pi * k / 160))
        c.stroke(); c.set_dash([])
    x, y = pos(solve(2 * math.pi * (M % 1))); sun = gold(SDO(t))
    for lag, al in ((.024, .10), (.018, .14), (.012, .2), (.006, .3), (0, 1)):          # short light trail
        if lag: x1, y1 = pos(solve(2 * math.pi * ((M - lag) % 1)))
        else: x1, y1 = x, y
        S = lazy_sun(sun, 215) * al; h, w = S.shape[:2]; x0, y0 = int(x1 - w / 2), int(y1 - h / 2); X0, X1, Y0, Y1 = max(0, x0), min(W, x0 + w), max(0, y0), min(H, y0 + h)
        if X1 > X0 and Y1 > Y0: f[Y0:Y1, X0:X1] = screen(f[Y0:Y1, X0:X1], S[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])
    itag(c, "Illustration, not to scale: NASA black hole simulation + real photo of our Sun"); return f
def s4(t, c):
    u = t - ST[4]; d = ST[5] - ST[4]; M = .72 + 2.62 * u / d; n = int(M); f = orbit(c, t, M, 0); f = K.zoomed(f, 1.04 + .05 * u / d, (.37, .32))
    if n: lower3(c, f"FEEDING NO. {n}", ST[4] + (n - .72) / 2.62 * d, t + .1, y=1262, sub="about one every few weeks (NASA Swift)")
    return f
def s6(t, c):
    u = t - ST[6]; d = ST[7] - ST[6]; f = orbit(c, t, .34 + 1.0 * u / d, ease((u - .1) / .6)); lower3(c, "STUCK IN ORBIT", wt(6, 2), t, y=1262); return f
def lazy_sun(S, n):
    h, w = S.shape[:2]; k = n / (h * 1.0); return cv2.GaussianBlur(cv2.resize(S[:, (w - h) // 2:(w + h) // 2], (n, n), interpolation=cv2.INTER_AREA), (0, 0), .6)
def dying(t, k):
    """NASA's simulated black hole with its glowing disk fading to embers (k 0..1)"""
    f = warp(D3(8.1 + .25 * (t - ST[7])), 540, 800, .92, 0, 1200, 1200); src = f; m = f.mean(2, keepdims=True); f = f * (1 - .5 * k) + m * np.float32((1.0, .45, .3)) * .5 * k; g = lerp(1.2, .36, k)
    f = glow(f * g, .8 * (1 - k) + .15); return over(f, t, .55, 2.9, src)
def s7(t, c):
    u = t - ST[7]; ts = wt(7, 5); k = ease((t - ts + .35) / .8); f = K.zoomed(dying(t, k), 1.18 + .05 * u, (.5, .42))
    lower3(c, "NO MORE FLARES SEEN", ts + .15, t, sub="checks in 2023 and 2024 (Pasham et al.)"); itag(c, "NASA black hole simulation (illustration)"); return f
def s8(t, c):
    f = K.zoomed(dying(t, .8), 1.9 + .2 * ease((t - ST[8]) / .3), (.5, .415)); f = shake(f * 1.25, t, 1.3); finder(c, t, 8); itag(c, "NASA black hole simulation (illustration)"); return f
def s9(t, c):
    u = t - ST[9]; f = sharp(cam(SN(56.15 + u * .9), 810 + 20 * u, 520, 1.0 + .04 * u), .4); lower3(c, "NASA'S SWIFT TELESCOPE FOUND IT", ST[9] + .08, t); itag(c, "NASA animation (artist's concept)"); return f
def s10(t, c):
    """the disk tilts open like an eye"""
    u = t - ST[10]; d = ST[11] - ST[10]; f = D3(9.75 + 2.85 * ease(u / d * 1.02)); f = warp(f, 540, 760, .98 + .16 * u, 0, 1200, 1200); f = glow(f * 1.18, .75); f = over(f, t, .55, .9); f = shake(f, t, 1.2)
    finder(c, t, 10); itag(c, "NASA black hole simulation (illustration)"); return f
def s11(t, c):
    u = t - ST[11]; a = lazy("gal", lambda: cv2.GaussianBlur(cv2.resize(rd("dl/gal.jpg"), None, fx=2.4, fy=2.4, interpolation=cv2.INTER_CUBIC), (0, 0), 5)); z = lerp(2.1, 1.18, ease(u / 2.3))
    f = warp(a, W / 2, lerp(760, 830, ease(u / 2.3)), z, 0, 642 * 2.4, 392 * 2.4, cv2.BORDER_REFLECT); f = glow(np.clip(f - 6, 0, None) * 1.55, .35)
    lower3(c, "500 MILLION LIGHT-YEARS AWAY", wt(11, 2), t); itag(c, "REAL photo of its galaxy: Pan-STARRS / Niels Bohr Institute / D. Malesani"); return f
def s12(t, c):
    u = t - ST[12]; f = D3(12.7 + .3 * u); f = warp(f, 540, 780, 1.16 - .30 * ease(u / 1.5), .1, 1200, 1200); f = glow(f * 1.15, .7); f = over(f, t, .55, .9); f = shake(f, t, 1.5)
    finder(c, t, 12); itag(c, "NASA black hole simulation (illustration)"); return f
def s13(t, c):
    tp = wt(13, 3) - .05
    if t < tp: u = t - ST[13]; f = K.zoomed(hero(4.6 + u), 1.10 + .04 * u, (.5, .4)); lower3(c, "FOLLOW SPACE SCANDALS", ST[13] + .05, t); itag(c, A14); return f
    u = t - tp; a = lazy("plu", lambda: rd("img/pluto_s.jpg")); f = deep(t, .5, 1.3); al = lazy("plum", lambda: disc_mask(a)); r = .03 * u
    p = warp(a, 540, 760, .70 + .035 * u, r, 790, 790); m = warp(al, 540, 760, .70 + .035 * u, r, 790, 790)[..., None]; f = f * (1 - m) + p * 1.12 * m
    lower3(c, "TOMORROW: PLUTO FACES THE PRESS", tp + .05, t, y=1330); itag(c, "Real photo: NASA New Horizons (enhanced color)"); return f
def disc_mask(a):
    g = (cv2.GaussianBlur(a.max(2), (0, 0), 3) > 48).astype(np.uint8); cs, _ = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = np.zeros(g.shape, np.uint8); cv2.drawContours(m, [cv2.convexHull(max(cs, key=cv2.contourArea))], -1, 1, -1)
    return cv2.GaussianBlur(cv2.erode(m, np.ones((13, 13), np.uint8)).astype(np.float32), (0, 0), 2)
def s14(t, c):
    """camera finds the star again and lands exactly on frame 0"""
    u = t - ST[14]; r = SPEECH - t; k = ease((u - .55) / 1.25); f = SN(3.4 - r); f = sharp(cam(f, lerp(520, 1000, k), lerp(200, 540, k), lerp(1.5, 1.0, k)), .6)
    q = 1 - ease((u - 1.7) / .35); f = f * lerp(.62, 1, k); f = shake(f, t, 1.3 * q) if q > .01 else f
    if q > .3: finder(c, t, 14)
    if r < .35: claim(c, "3 EARTHS PER BITE", pul=1 - .25 * (1 - eout((.35 - r) / .2)))
    itag(c, A14); return f
SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]

LOGO = cairo.ImageSurface.create_from_png("logo_og.png")
_yy = np.arange(H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
_RB = np.clip(1 - (H - _yy) / 420, 0, 1) ** 1.2; _RT = np.clip(1 - _yy / 420, 0, 1) ** 1.2

def frame(t):
    a = np.zeros((H, W, 4), np.uint8); s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    i = next((k for k in range(len(SHOTS)) if t < ST[k + 1]), None)
    if i is not None: f = SHOTS[i](t, c)
    else:
        u = t - SPEECH; f = hero(u) * .55; end_card_logo(c, u, W / 2, 760, 250, LOGO)
        if u > .15: text(c, "FOLLOW @orbit.gossip", W / 2, 1130, 62, stroke=9, alpha=ease((u - .15) / .25))
        if u > .35: text(c, "Tomorrow: Pluto faces the press", W / 2, 1235, 44, col=YEL, stroke=7, alpha=ease((u - .35) / .25))
    f = K.grade(np.clip(f, 0, 255), t, vign=.2, grain=3.0, lift=30, tint=(150, 95, 70)); f = K.edge_texture(f, t)
    for sl, ramp in ((slice(H - 150, H), _RB), (slice(0, 150), _RT)):
        m_ = float(f[sl].mean())
        if m_ < 34: f = f + (ramp * (34 - m_) * 1.25)[..., None] * (f[sl].mean((0, 1)) + 8) / (m_ + 8)
    f = np.clip(f, 0, 255)
    if i is not None: badge(c); K.words(c, WS[i], t, y=1445, size=68, col=(1, 1, 1) if META[i]["speaker"] == "M" else (1, .9, .45))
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
