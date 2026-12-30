"""Orbit Gossip 034 — Space Scandals: "SPORTS COMMENTARY" — WASP-103b, the planet shaped like a football. FIRST PHOTOREAL VIDEO (PLAYBOOK 2026-12-29).
Framework: sports commentary (play-by-play F = Matilda, colour analyst M = Liam): replay, inside lane, lap time, the call, benched; crowd + whistle bed (crowd.py).
Facts: ESA 11 Jan 2022 "Cheops reveals a rugby ball-shaped exoplanet": deformed by tidal forces, "more like that of a rugby ball than a sphere"; first time the deformation
of an exoplanet has been detected; almost twice Jupiter's size, 1.5x its mass; orbits in less than a day (DLR: 22 hours); very inflated by heating from its star; Hercules.
Picture (no cartoons): real NASA SDO Sun footage (GSFC_20160426_SDO_m12224_SolarFlare_4K, recoloured gold), WASP-103b = photoplanet from the real Hubble OPAL Jupiter map
(GSFC_20171208_Archive_e000537) heat-tinted + stretched (ILLUSTRATION tag on screen), Jupiter = photoplanet from Cassini map PIA07782, teaser = Hubble's real 3I/ATLAS image (NASA 3I/ATLAS briefing).
usage (work dir with meta.json, sf/, sdisk/, comet.mp4, maps): python render_034.py stills <prefix> t1 t2 ... | python render_034.py full a b out.mp4"""
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, cairo
import cine as K
from photoplanet import Planet
from engine import text, text_w, ease, eout, back, lerp, rrect, end_card_logo, W, H, FPS

META = json.load(open("meta.json"))
ST = [0.0]
for m in META: ST.append(ST[-1] + m["dur"])
SPEECH = ST[-1]; END = 1.5; TOTAL = SPEECH + END


def wt(i, j):
    return ST[i] + META[i]["words"][j][1]


# caption words (global times), spoken -> written
REMAP = {"twenty-two": "22"}
WS = []
for i, m in enumerate(META):
    ws = m["words"]; k = 0
    while k < len(ws):
        w, a, b = ws[k][0], ws[k][1], ws[k][2]
        if i == 1 and w == "Wasp": WS.append(("WASP-103b!", ST[i] + a, ST[i] + ws[k + 2][2], i)); k += 3; continue
        WS.append((REMAP.get(w, w), ST[i] + a, ST[i] + b, i)); k += 1

PW = Planet("jup_hst.jpg")            # WASP-103b stand-in: real Hubble Jupiter map, heat-tinted
PJ = Planet("jupmap.jpg")             # Jupiter itself (Cassini map)
SF = sorted(os.listdir("sf"))[40:176]; SD = sorted(os.listdir("sdisk"))
rng = np.random.default_rng(3); STARS = np.zeros((H, W), np.float32)
for x, y, b in rng.random((620, 3)): cv2.circle(STARS, (int(x * W), int(y * H)), 1 if b < .93 else 2, float(55 + 200 * b ** 4), -1, cv2.LINE_AA)
NEB = cv2.GaussianBlur(cv2.resize(rng.random((24, 14)).astype(np.float32), (W, H)), (0, 0), 60)
_cache = {}
HOT = (1.18, .80, .62)
YEL = (1.0, .86, .25); RED = (.92, .16, .18); NAVY = (.05, .08, .2)
COMET = None


def img(path):
    if path not in _cache:
        if len(_cache) > 8: _cache.clear()
        _cache[path] = cv2.imread(path)[:, :, ::-1].astype(np.float32)
    return _cache[path]


def ping(t, n, speed=0.6):
    x = int(t * 30 * speed) % (2 * n - 2); return x if x < n else 2 * n - 2 - x


def sky(warm=1.0):
    f = np.repeat(STARS[..., None], 3, 2) * np.float32((1, .93, .85)) * .8
    return f + (NEB[..., None] * np.float32((40, 22, 30)) * warm)


def gold(s):
    g = np.clip((s.max(2) * .6 + s.mean(2) * .4 - 10) / 175, 0, 1.25)
    return np.stack([255 * np.clip(g * 1.75, 0, 1), 255 * np.clip(g * 1.25 - .10, 0, 1) ** 1.35, 190 * np.clip(g * 1.3 - .55, 0, 1) ** 1.5], 2)


def screen(f, s):
    return 255 - (255 - np.clip(f * (1 - np.clip(s.mean(2, keepdims=True) / 60, 0, 1)), 0, 255)) * (255 - np.clip(s, 0, 255)) / 255


def sun_dome(f, t, top=0.62, z=1.0, dx=0.0):
    """real SDO limb filling the bottom: `top` = fraction of the dome's height that is visible"""
    s = img("sf/" + SF[ping(t, len(SF))]); sh, sw = s.shape[:2]
    M = np.float32([[z, 0, W / 2 - sw / 2 * z + dx], [0, z, H - sh * z * top]])
    s = cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_LINEAR)
    ramp = (np.clip((np.arange(H) - (H - sh * z * top)) / 460, 0, 1) ** 1.3)[:, None, None]
    return screen(f, gold(s) * ramp)


def sun_disc(f, t, cx, cy, r):
    s = img("sdisk/" + SD[ping(t, len(SD), .6)]); k = r / 466.0
    M = np.float32([[k, 0, cx - 556 * k], [0, k, cy - 534 * k]])
    return screen(f, gold(cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_LINEAR)) * 1.1)


def football(f, t, cx, cy, r, st, spin=None, light=(-.35, .86, .42), angle=math.pi / 2 - .22, gain=1.75, tint=HOT):
    return PW.draw(f, cx, cy, r / (st ** .4), (t * .16 + 1.0) if spin is None else spin, light=light, stretch=st, angle=angle, tint=tint, rim=(255, 140, 70), gain=gain, flow=.05, ambient=.045)


def bloom(f, k=.55):
    b = cv2.GaussianBlur(cv2.resize(np.clip(f - 150, 0, 255).astype(np.float32), (W // 4, H // 4)), (0, 0), 14); return f + cv2.resize(b, (W, H)) * k


def hook_img(t, st=None, z=1.0):
    f = sun_dome(sky(), t)
    k = ease(min(1, max(0, (t - .3) / 3.2))) if st is None else st
    stv = 1.42 + .14 * k + .02 * math.sin(t * 2.2)
    f = football(f.astype(np.float32), t, W * .5 + 18 * math.sin(t * .5), 640, 285, stv)
    return f


# ---------------- overlays (cairo) ----------------
def claim(c, s, t, y=1190, size=104):
    pul = 1 + .06 * max(0, 1 - abs(t - (wt(0, 7) + .05)) / .18)
    sz = min(size, size * 960 / max(1, text_w(c, s, size))) * pul
    text(c, s, W / 2, y, sz, col=(1, 1, 1), stroke=12)


def lower3(c, s, t0, t, y=1150, col=YEL, sub=None):
    if t < t0: return
    a = ease((t - t0) / .18); sz = 54; w = min(940, text_w(c, s, sz) + 90); x = W / 2 - w / 2 - (1 - a) * 80
    c.set_source_rgba(*NAVY, .82 * a); rrect(c, x, y - 52, w, 92, 14); c.fill()
    c.set_source_rgba(*col, a); rrect(c, x, y - 52, 14, 92, 7); c.fill()
    text(c, s, x + w / 2 + 6, y + 6, min(sz, sz * (w - 70) / max(1, text_w(c, s, sz))), alpha=a)
    if sub: text(c, sub, W / 2, y + 74, 26, col=(1, 1, 1), alpha=.9 * a, stroke=4)


def bug(c, label, value, t0, t, x=60, y=250):
    """sports score bug, top-left"""
    if t < t0: return
    a = ease((t - t0) / .15); c.set_source_rgba(*NAVY, .85 * a); rrect(c, x, y, 380, 96, 12); c.fill()
    c.set_source_rgba(*YEL, a); rrect(c, x, y, 380, 30, 12); c.fill(); c.rectangle(x, y + 18, 380, 12); c.fill()
    text(c, label, x + 190, y + 24, 22, col=NAVY, alpha=a)
    text(c, value, x + 190, y + 80, 44, alpha=a)


def badge(c, t, replay=False):
    s = "ORBIT GOSSIP · SPACE SCANDALS"; sz = 26; w = text_w(c, s, sz) + 44
    c.set_source_rgba(0, 0, 0, .45); rrect(c, W / 2 - w / 2, 168, w, 46, 23); c.fill()
    text(c, s, W / 2, 200, sz, col=(1, .93, .8))
    if replay:
        c.set_source_rgba(*RED, .9); rrect(c, W - 260, 250, 200, 56, 10); c.fill(); text(c, "REPLAY", W - 160, 289, 30)


def itag(c, s, a=.85):
    text(c, s, W / 2, 1560, 24, col=(1, 1, 1), stroke=4, alpha=a)


def scribble_ellipse(c, cx, cy, rx, ry, k, ang=-.2):
    if k <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(ang); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*YEL, .95)
    n = 60; end = int(n * 1.12 * min(1, k))
    for j in range(end):
        a0 = j / n * 2 * math.pi; rr = 1 + .04 * (j / n)
        x, y = rx * rr * math.cos(a0), ry * rr * math.sin(a0)
        c.move_to(x, y) if j == 0 else c.line_to(x, y)
    c.stroke(); c.restore()


def arrows(c, cx, cy, L, ang, k):
    if k <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(ang); c.set_source_rgba(*YEL, .95); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for s_ in (-1, 1):
        a = L * .55 + L * .45 * k; c.move_to(s_ * L * .55, 0); c.line_to(s_ * a, 0); c.stroke()
        c.move_to(s_ * a, 0); c.line_to(s_ * (a - 40), -28); c.move_to(s_ * a, 0); c.line_to(s_ * (a - 40), 28); c.stroke()
    c.restore()


CR_SUN = "Real NASA SDO Sun footage"
ILL = "Illustration: WASP-103b from a real Hubble Jupiter map · stretch exaggerated"


# ---------------- shots ----------------
def shot(t, c):
    """returns float RGB frame; draws overlays on cairo context c"""
    L = ST
    if t < L[1]:                                                   # A: hook
        z = 1 + .08 * ease((t - .45) / .3)
        f = K.zoomed(hook_img(t), z, (.5, .4))
        fl = max(0, 1 - (t - wt(0, 7)) / .25) if t > wt(0, 7) else 0; f = f + 60 * fl
        claim(c, "FOOTBALL PLANET?!", t); itag(c, ILL); return f
    if t < wt(1, 9):                                               # B: vs Jupiter
        u = t - L[1]; f = sky(1.6)
        k = eout(u / .45); g = 1 + .05 * eout((t - wt(1, 3)) / .4) if t > wt(1, 3) else 1
        f = PJ.draw(f, lerp(-200, 245, k), 1010, 150, u * .25, light=(-.7, .2, .6), gain=1.35, rim=(200, 170, 140))
        f = football(f, t, 690 + 20 * math.sin(u), 780, 300 * g, 1.18, light=(-.7, .25, .62), angle=.15, gain=1.6)
        f = K.zoomed(f, 1 + .05 * u / 4, (.5, .5))
        text(c, "Jupiter", lerp(-200, 245, k), 1195, 34, stroke=6, alpha=.9)
        lower3(c, "WASP-103b", L[1] + .05, t, y=1300) if t < wt(1, 3) else lower3(c, "ALMOST 2× JUPITER'S SIZE", wt(1, 3), t, y=1300)
        itag(c, "Illustration · Jupiter: Cassini map · WASP-103b: Hubble Jupiter map"); return f
    if t < L[2]:                                                   # C: inside lane
        u = t - wt(1, 9); f = sun_dome(sky(), t, top=.78, z=1.15)
        x = lerp(160, 920, u / (L[2] - wt(1, 9)))
        f = football(f, t, x, 860, 210, 1.5, light=(0, .95, .3), angle=math.pi / 2, gain=1.9)
        f = bloom(f); lower3(c, "HUGGING THE INSIDE LANE", wt(1, 9) + .05, t); itag(c, ILL); return f
    if t < L[3]:                                                   # D: stretched
        u = t - L[2]; z = 1 + .12 * eout(u / .7)
        f = sun_dome(sky(), t, top=.55, z=1.25, dx=-60)
        ks = ease((t - wt(2, 8) + .2) / .9); stv = 1.08 + .6 * ks
        sh = 6 * max(0, 1 - abs(t - wt(2, 5) - .1) / .3)
        f = football(f, t, 540 + sh * math.sin(t * 70), 700, 330, stv, light=(-.1, .95, .3), angle=math.pi / 2 - .12, gain=1.8)
        f = K.zoomed(bloom(f), z, (.5, .42))
        arrows(c, 540, 700 * z - 0.42 * H * (z - 1) + 0, 250 * stv ** .5 * z, math.pi / 2 - .12, ease((t - wt(2, 8)) / .5)) if t > wt(2, 8) else None
        itag(c, ILL); return f
    if t < L[5]:                                                   # E + F: laps
        u = t - L[3]; f = sky(.8)
        sp = 1 / 3.0 if t < wt(4, 7) else 1 / 3.0 + (t - wt(4, 7)) * .9
        th = 2 * math.pi * (u / 3.0 if t < wt(4, 7) else (wt(4, 7) - L[3]) / 3.0 + (t - wt(4, 7)) / 3.0 + .45 * (t - wt(4, 7)) ** 2) - 1.2
        cx, cy = 540 + 440 * math.cos(th), 860 + 150 * math.sin(th); dep = math.sin(th)
        r = 105 * (1 + .25 * dep)
        def pl(f): return football(f, t, cx, cy, r, 1.35, light=(540 - cx, 860 - cy, 120), angle=math.atan2(860 - cy, 540 - cx), gain=1.7)
        if dep < 0: f = pl(f); f = sun_disc(f, t, 540, 860, 300)
        else: f = sun_disc(f, t, 540, 860, 300); f = pl(f)
        f = K.zoomed(bloom(f, .4), 1.04 + .04 * math.sin(u * .5), (.5, .45))
        if t < L[4]: bug(c, "LAP TIME", "22 HOURS", wt(3, 6), t)
        else:
            n = 1 + int(max(0, th + 1.2 - 2 * math.pi * (wt(4, 7) - L[3]) / 3.0) / (2 * math.pi) * 1.0 + (1 if t > wt(4, 7) else 0)) if t > wt(4, 7) else 1
            bug(c, "1 YEAR =", "UNDER A DAY", L[4], t) if t < wt(4, 7) else bug(c, "NEW YEARS", f"{n}", wt(4, 7), t)
        itag(c, "Illustration · real NASA SDO Sun footage · not to scale"); return f
    if t < L[6]:                                                   # G: instant replay + the call
        u = t - L[5]; z = 1 + .14 * ease(u / 5.0)
        f = hook_img(.9 + u * .15, st=1.0); g = f.mean(2, keepdims=True); f = (f * .55 + g * .45) * np.float32((.92, .98, 1.08))
        f[::4] *= .9; f = K.zoomed(f, z, (.5, .36))
        cyp = (640 - .36 * H) * z + .36 * H
        if t < wt(5, 6): scribble_ellipse(c, 540, cyp, 260 * z, 400 * z, ease((t - wt(5, 5) + .15) / .45), ang=-.22) if t > wt(5, 5) - .15 else None
        else: lower3(c, "FIRST EXOPLANET CAUGHT DEFORMED", wt(5, 6), t, sub="ESA Cheops, 2022")
        badge_r[0] = True; itag(c, ILL); return f
    if t < L[7]:                                                   # H: puffed up, benched
        u = t - L[6]; f = sun_dome(sky(), t, top=.5, z=1.3, dx=80)
        pf = 1 + .13 * eout((t - wt(6, 1)) / .5) if t > wt(6, 1) else 1
        f = football(f, t, 540, 760, 300 * pf, 1.5, light=(.1, .95, .25), angle=math.pi / 2 - .05, gain=2.1, tint=(1.3, .7, .48))
        f = bloom(f, .8); yy = np.arange(H)[:, None].astype(np.float32); xx = np.arange(W)[None, :].astype(np.float32)
        f = K.zoomed(f, 1.02 + .05 * u / 4, (.5, .45))
        lower3(c, "BENCHED", wt(6, 7), t, col=RED); itag(c, "Illustration · inflated by its star's heat (ESA)"); return f
    if t < L[8]:                                                   # I: follow + tomorrow teaser
        if t < wt(7, 3):
            u = t - L[7]; f = K.zoomed(hook_img(u + 1.0), 1.0 + .03 * u, (.5, .4))
            lower3(c, "FOLLOW SPACE SCANDALS", L[7] + .1, t); itag(c, ILL); return f
        u = t - wt(7, 3); f = comet(u)
        lower3(c, "TOMORROW: BORDER CONTROL", wt(7, 3), t, sub="Interstellar comet 3I/ATLAS")
        itag(c, "Real image: NASA/ESA Hubble, comet 3I/ATLAS (July 2025)"); return f
    if t < SPEECH:                                                 # J: rewind into frame 0
        u = t - L[8]; d = SPEECH - L[8]; k = ease(u / (d - .25))
        tt = lerp(2.2, 0.0, k); f = hook_img(tt)
        if k < 1:
            rows = (np.random.default_rng(int(t * 30)).random(H) < .02)[:, None, None]
            f = f * (1 - .3 * (1 - k)) + rows * 90 * (1 - k); f = np.roll(f, int(16 * (1 - k) * math.sin(t * 40)), 1)
            c.set_source_rgba(1, 1, 1, .9 * (1 - k)); text(c, "REWIND", W - 200, 290, 40, alpha=1 - k)
        claim(c, "FOOTBALL PLANET?!", 10 if k >= 1 else 10); itag(c, ILL); return f
    u = t - SPEECH; f = sky(); f = sun_dome(f, t, top=.35)
    end_card_logo(c, u, W / 2, 700, 250, LOGO)
    if u > .2: text(c, "FOLLOW @orbit.gossip", W / 2, 1060, 60, stroke=8, alpha=ease((u - .2) / .3))
    if u > .45: text(c, "Tomorrow: a visitor from another star hits border control", W / 2, 1170, 34, col=YEL, stroke=6, alpha=ease((u - .45) / .3))
    return f


def comet(u):
    global COMET
    if COMET is None:
        if not os.path.isdir("fr_comet"):
            os.makedirs("fr_comet"); subprocess.check_call(["ffmpeg", "-v", "error", "-i", "comet.mp4", "-vf", "scale=-2:1920:flags=lanczos,crop=1080:1920:893:0", "-q:v", "2", "fr_comet/%04d.jpg"])
        COMET = sorted(os.listdir("fr_comet"))
    i = min(len(COMET) - 1, int(u * 30 * .6))
    a = img("fr_comet/" + COMET[i]); a = cv2.bilateralFilter(a, 7, 30, 5); a = np.clip((a - 6) * 1.35, 0, 255)
    return K.zoomed(a, 1.0 + .04 * u, (.5, .5))


LOGO = cairo.ImageSurface.create_from_png("logo_og.png")
badge_r = [False]
_yy = np.arange(H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
_RB = np.clip(1 - (H - _yy) / 420, 0, 1) ** 1.2; _RT = np.clip(1 - _yy / 420, 0, 1) ** 1.2


def frame(t):
    a = np.zeros((H, W, 4), np.uint8); s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    badge_r[0] = False
    f = shot(t, c)
    f = K.grade(np.clip(f, 0, 255), t, lift=30, tint=(150, 95, 70)); f = K.edge_texture(f, t)
    for sl, ramp in ((slice(H - 150, H), _RB), (slice(0, 150), _RT)):
        m_ = float(f[sl].mean())
        if m_ < 36: f = f + (ramp * (36 - m_) * 1.25)[..., None] * (f[sl].mean((0, 1)) + 8) / (m_ + 8)
    f = np.clip(f, 0, 255)
    if t < SPEECH:
        badge(c, t, replay=badge_r[0])
        K.words(c, [(w, a_, b_) for w, a_, b_, i in WS], t, y=1430, size=60)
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
