"""Orbit Gossip 006 — Planet Reviews: "Shopping Edition" — Saturn (it could float in a bathtub). Helpers copied from render_005.py; scenes at the end.
Images: Cassini PIA11141, PIA17474, PIA12654 (NASA/JPL(-Caltech)/Space Science Institute, PD); ring-rain concept PIA16842; Curiosity Mars sunset PIA19400.
Facts: NASA Science "Saturn: Facts" (less dense than water, bathtub; rings extend up to 175,000 mi, ~30 ft thick); NASA 2018 ring rain (gone in 300 Myr).
(005 header follows) Orbit Gossip 005 — Planet Reviews: "Weather Report" — Io.
Copied from render_004.py (helpers kept as-is) + TV weather-report scenes below.
Real images: Galileo Io PIA00292 (NASA/JPL, public domain); Juno JIRAM hot spot PIA26527 (NASA/JPL-Caltech/SwRI/ASI/INAF/JIRAM,
public domain); Juno Jupiter + Io PIA25726 (NASA/JPL-Caltech/SwRI/MSSS, processing Alain Mirón Velázquez, CC BY).
Facts: NASA Science "Io: Facts" (hundreds of volcanoes, lava fountains dozens of miles high, surface bulges up and down by as much
as 330 ft / 100 m; a bit larger than Earth's Moon); NASA JPL 2025-01-28 "NASA Juno mission spots most powerful volcanic activity on Io
to date" (hot spot larger than Lake Superior, ~40,000 sq mi; estimated 400 volcanoes). Teaser: NASA Science "Saturn: Facts"
(less dense than water, could float in a bathtub).
usage (work dir with meta.json): python render_005.py stills <prefix> t1 t2 ... | python render_005.py full [a b out.mp4]"""
import cairo, json, math, os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine
from engine import *

SPACE = hexc("120A2E"); PURPLE = hexc("3B1C7A"); PINK = hexc("FF3D9A"); CYAN = hexc("3DF5FF"); CREAM = hexc("FFF4E0")
YELLOW = hexc("FFE14D"); INK = hexc("140B24"); STARC = hexc("FFB15A")
engine.CAP_ACCENT = hexc("FF5FB0")
engine.SPK_TXT = {"M": (0.92, 0.97, 1.0), "F": (1.0, 0.95, 0.97), None: WHITE}

_meta = json.load(open("meta.json"))
_S = json.load(open("script_el.json")) if os.path.exists("script_el.json") else {"lines": _meta}
DROP = set(_S.get("drop", []))
ORIG = [j for j in range(len(_S["lines"])) if j not in DROP]     # scene numbers (original line indices) that are kept
assert len(ORIG) == len(_meta), (len(ORIG), len(_meta))
META = dict(zip(ORIG, _meta))
meta = _meta
NSC = len(_S["lines"])                                             # end card = scene NSC
END = 2.4
ORDER = ORIG + [NSC]
STARTS = []; DURS = []; _t = 0
for j in ORIG: STARTS.append(_t); DURS.append(META[j]["dur"]); _t += META[j]["dur"]
STARTS.append(_t); DURS.append(END)
TOTAL = _t + END
from collections import defaultdict
ST = defaultdict(lambda: -1000.0, {o: STARTS[k] for k, o in enumerate(ORDER)})   # start time by scene number


def wt(i, key, default):
    if i not in META: return default
    for w in META[i]["words"]:
        if w[0].lower().strip(".,!?'\"").startswith(key.lower()): return w[1]
    return default


# ---------------- background: nebula + stars ----------------
_rng = np.random.default_rng(3)
def _nebula():
    n1 = fbm(H + 300, W + 300, octaves=6, seed=21, base=3); n2 = fbm(H + 300, W + 300, octaves=5, seed=5, base=2)
    base = ramp(n1, [(0, hexc("1C1046")), (0.45, hexc("2E1868")), (0.7, hexc("6A2A8C")), (1, hexc("C2448F"))])
    cy = ramp(n2, [(0, (0, 0, 0)), (0.6, (0, 0, 0)), (1, hexc("2A8FB0"))])
    a = np.clip(base + 0.55 * cy, 0, 1)
    return (a * 255).astype(np.float32)
NEB = _nebula()
STARS = [(_rng.random() * W, _rng.random() * H, _rng.random(), _rng.random()) for _ in range(260)]


def background(c, t, drift=1.0, dim=1.0):
    ox = int(150 + 120 * math.sin(t * 0.05 * drift)); oy = int(150 + 120 * math.cos(t * 0.04 * drift))
    a = NEB[oy:oy + H, ox:ox + W] * dim + (1 - dim) * 30
    s = to_surface(a / 255); c.set_source_surface(s, 0, 0); c.paint()
    for x, y, s_, ph in STARS:
        px = (x - t * (6 + 26 * s_) * drift) % W
        tw = 0.45 + 0.55 * abs(math.sin(t * (1.5 + 2 * ph) + ph * 9))
        r = 0.8 + 2.4 * s_ ** 2
        c.set_source_rgba(1, 0.97, 0.92, 0.85 * tw); c.arc(px, y, r, 0, 2 * math.pi); c.fill()
        if s_ > 0.93:
            c.set_source_rgba(1, 1, 1, 0.35 * tw); c.set_line_width(1.5)
            c.move_to(px - 9, y); c.line_to(px + 9, y); c.move_to(px, y - 9); c.line_to(px, y + 9); c.stroke()


# ---------------- the planet (procedural blue hot Jupiter) ----------------
def _bands():
    h, w = 512, 1024
    lat = np.linspace(-1, 1, h)[:, None]
    n = fbm(h, w, octaves=6, seed=8, base=4); n2 = fbm(h, w, octaves=4, seed=2, base=8)
    v = 0.5 + 0.28 * np.sin(lat * 13 + n * 5.0) + 0.22 * (n2 - 0.5)
    col = ramp(np.clip(v, 0, 1), [(0, hexc("0A1E6E")), (0.35, hexc("1846B8")), (0.6, hexc("2F7BE8")), (0.85, hexc("7CC8FF")), (1, hexc("D7F1FF"))])
    wx = np.sin(np.pi * np.arange(w) / w)[None, :, None] ** 2      # seamless in longitude (no vertical seam)
    return col * wx + np.roll(col, w // 2, axis=1) * (1 - wx)
BANDS = _bands()


_DISC = None
DISC_R = 1063 / 1080 * 700   # planet radius inside hd_disc.png (1400 px square)


def planet(c, cx, cy, r, t, light=(-0.7, -0.35), heat=0.0, terminator=0.0, spin=0.02, glints=1.0):
    """REAL image: NASA/ESA/M. Kornmesser illustration of HD 189733b (CC BY 4.0), lit from the right.
    heat tints it orange; terminator darkens the left half hard (day/night scene); glints = glass sparkles."""
    global _DISC
    if _DISC is None: _DISC = cairo.ImageSurface.create_from_png("hd_disc.png")
    r = max(8, r)
    g = cairo.RadialGradient(cx, cy, r * 0.95, cx, cy, r * 1.3)
    g.add_color_stop_rgba(0, *CYAN, 0.30); g.add_color_stop_rgba(1, *CYAN, 0)
    c.set_source(g); c.arc(cx, cy, r * 1.32, 0, 2 * math.pi); c.fill()
    k = r / DISC_R
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
    c.save(); c.translate(cx, cy); c.rotate(0.03 * math.sin(t * 0.4) + spin * t * 0.5); c.scale(k, k); c.translate(-700, -700)
    c.set_source_surface(_DISC, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
    if heat > 0:
        c.set_source_rgba(1.0, 0.42, 0.1, 0.55 * heat); c.paint()
    if terminator > 0:
        lg = cairo.LinearGradient(cx - r, 0, cx + r, 0)
        lg.add_color_stop_rgba(0, 0, 0, 0.02, 0.92 * terminator); lg.add_color_stop_rgba(0.46, 0, 0, 0.02, 0.85 * terminator)
        lg.add_color_stop_rgba(0.56, 0, 0, 0, 0); lg.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(lg); c.paint()
    if glints > 0:
        rr = np.random.default_rng(11)
        for j in range(26):
            a_, d_ = rr.random() * 2 * math.pi, math.sqrt(rr.random()) * 0.9
            x = cx + math.cos(a_) * d_ * r; y = cy + math.sin(a_) * d_ * r
            if x < cx - 0.1 * r: continue
            tw = max(0.0, math.sin(t * (3 + 4 * rr.random()) + j)) ** 6
            if tw < 0.05: continue
            s_ = r * 0.035 * (0.5 + tw)
            c.set_source_rgba(1, 1, 1, 0.9 * tw * glints); c.set_line_width(max(1, r * 0.006))
            c.move_to(x - s_, y); c.line_to(x + s_, y); c.move_to(x, y - s_); c.line_to(x, y + s_); c.stroke()
    c.restore()


def star(c, x, y, r, t):
    for i in range(7, 0, -1):
        c.set_source_rgba(*STARC, 0.07 * (1 + 0.15 * math.sin(t * 3 + i))); c.arc(x, y, r * (1 + i * 0.35), 0, 2 * math.pi); c.fill()
    g = cairo.RadialGradient(x - r * 0.2, y - r * 0.2, 0, x, y, r)
    g.add_color_stop_rgb(0, 1, 0.97, 0.85); g.add_color_stop_rgb(0.6, *hexc("FFC46B")); g.add_color_stop_rgb(1, *hexc("F2772E"))
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def glass_rain(c, t, n=70, ang=-0.12, speed=1.0, alpha=1.0, region=(0, 0, W, H), seed=1, length=110):
    """sideways streaks of glass: thin cyan-white lines with a bright glint head, moving right->left"""
    r = np.random.default_rng(seed); x0, y0, w, h = region
    for j in range(n):
        a, b, s = r.random(), r.random(), r.random()
        sp = (900 + 1400 * s) * speed
        x = x0 + w + 200 - ((a * (w + 400) + t * sp) % (w + 400)); y = y0 + b * h + (x - x0) * math.tan(ang)
        L = length * (0.6 + s)
        g = cairo.LinearGradient(x, y, x + L, y + L * math.tan(-ang) * 0.0 + L * math.sin(ang))
        g.add_color_stop_rgba(0, 1, 1, 1, 0.95 * alpha); g.add_color_stop_rgba(0.15, *CYAN, 0.7 * alpha); g.add_color_stop_rgba(1, *CYAN, 0)
        c.set_source(g); c.set_line_width(2 + 3 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, y); c.line_to(x + L, y + L * math.sin(ang)); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.9 * alpha); c.arc(x, y, 2 + 2.5 * s, 0, 2 * math.pi); c.fill()


# ---------------- tabloid graphics (look v1) ----------------
def sticker(c, s, x, y, size, t, bg=PINK, fg=WHITE, ang=-0.05, maxw=940, outline=YELLOW):
    """tabloid headline sticker: slams in (scale 1.6 -> 1), tilted, thick outline + drop shadow"""
    if t <= 0: return
    w = text_w(c, s, size)
    if w > maxw - 70: size *= (maxw - 70) / w; w = maxw - 70
    k = min(1, t / 0.18); sc = lerp(1.6, 1.0, eout(k)) + 0.04 * math.sin(min(1, max(0, t - 0.18) / 0.2) * math.pi)
    bw, bh = w + 70, size * 1.45
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.set_source_rgba(0, 0, 0, 0.5 * k); rrect(c, -bw / 2 + 12, -bh / 2 + 14, bw, bh, 14); c.fill()
    c.set_source_rgba(*bg, k); rrect(c, -bw / 2, -bh / 2, bw, bh, 14); c.fill()
    c.set_source_rgba(*outline, k); c.set_line_width(7); rrect(c, -bw / 2, -bh / 2, bw, bh, 14); c.stroke()
    text(c, s, 0, size * 0.36, size, col=fg, alpha=k)
    c.restore()


def burst(c, s, x, y, r, t, bg=YELLOW, fg=INK, spikes=14, ang=0.18, size=None):
    """starburst 'EXCLUSIVE' badge that pops and slowly spins"""
    if t <= 0: return
    k = back(t / 0.3); a = min(1, t / 0.1)
    c.save(); c.translate(x, y); c.rotate(ang + 0.15 * math.sin(t * 2)); c.scale(k, k)
    c.move_to(r, 0)
    for j in range(1, spikes * 2 + 1):
        rr = r if j % 2 == 0 else r * 0.78; aa = j * math.pi / spikes; c.line_to(rr * math.cos(aa), rr * math.sin(aa))
    c.close_path(); c.set_source_rgba(0, 0, 0, 0.4 * a); c.fill_preserve(); c.set_source_rgba(*bg, a); c.fill_preserve()
    c.set_source_rgba(*PINK, a); c.set_line_width(5); c.stroke()
    sz = size or r * 0.34; lines = s.split("\n")
    for j, ln in enumerate(lines):
        text(c, ln, 0, sz * 0.36 + (j - (len(lines) - 1) / 2) * sz * 1.05, sz, col=fg, alpha=a)
    c.restore()


def stamp(c, s, x, y, t, col=PINK, size=120, ang=-0.14):
    if t <= 0: return
    k = min(1, t / 0.14); sc = lerp(2.2, 1, eout(k)); w = text_w(c, s, size) + 60
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.set_source_rgba(*col, 0.92 * k); c.set_line_width(12); rrect(c, -w / 2, -size * 0.8, w, size * 1.25, 16); c.stroke()
    text(c, s, 0, size * 0.36, size, col=col, alpha=0.95 * k)
    c.restore()


def flash(c, t, dur=0.22):
    """paparazzi flash transition (partial, never a full white or black frame)"""
    if t < 0 or t > dur: return
    k = 1 - t / dur
    g = cairo.RadialGradient(W * 0.7, H * 0.3, 0, W * 0.7, H * 0.3, H * 0.9)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.75 * k); g.add_color_stop_rgba(1, 1, 0.85, 0.95, 0.2 * k)
    c.set_source(g); c.paint()


def panel(c, x, y, w, h, t, col=INK, a=0.82, edge=PINK):
    if t <= 0: return
    k = eout(t / 0.25)
    c.save(); c.translate(x + w / 2, y + h / 2); c.scale(lerp(0.85, 1, k), lerp(0.85, 1, k)); c.translate(-w / 2, -h / 2)
    c.set_source_rgba(0, 0, 0, 0.35 * k); rrect(c, 10, 14, w, h, 26); c.fill()
    c.set_source_rgba(*col, a * k); rrect(c, 0, 0, w, h, 26); c.fill()
    c.set_source_rgba(*edge, k); c.set_line_width(6); rrect(c, 0, 0, w, h, 26); c.stroke()
    c.restore()


def counter(t, v0, v1, dur, fmt="{:,}"):
    return fmt.format(int(round(lerp(v0, v1, eout(t / dur))))) if t > 0 else fmt.format(v0)


def tag(c, s, t, y=1262, x=70):
    source_tag(c, s, t, y=y, x=x, size=22)


def mini_planet(c, cx, cy, r, t):
    """badge/logo icon: blue planet with a pink ring and a speech-bubble tail"""
    c.save()
    c.translate(cx, cy); c.rotate(-0.4); c.scale(1.6, 0.42); c.arc(0, 0, r, math.pi, 2 * math.pi); c.restore()
    c.set_source_rgba(*PINK, 1); c.set_line_width(max(2, r * 0.18)); c.stroke()
    g = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.1, cx, cy, r)
    g.add_color_stop_rgb(0, *hexc("9DE6FF")); g.add_color_stop_rgb(0.6, *hexc("2F7BE8")); g.add_color_stop_rgb(1, *hexc("12308A"))
    c.set_source(g); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
    c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(max(1, r * 0.12))
    for k in (-0.35, 0.15, 0.55):
        c.move_to(cx - r, cy + k * r); c.curve_to(cx - r * 0.3, cy + k * r - r * 0.12, cx + r * 0.3, cy + k * r + r * 0.12, cx + r, cy + k * r); c.stroke()
    c.restore()
    c.save()
    c.translate(cx, cy); c.rotate(-0.4); c.scale(1.6, 0.42); c.arc(0, 0, r, 0, math.pi); c.restore()
    c.set_source_rgba(*PINK, 1); c.set_line_width(max(2, r * 0.18)); c.stroke()
    a = t * 2.5; mx = cx + math.cos(a) * r * 1.6 * math.cos(-0.4) - math.sin(a) * r * 0.42 * math.sin(-0.4)
    my = cy + math.cos(a) * r * 1.6 * math.sin(-0.4) + math.sin(a) * r * 0.42 * math.cos(-0.4)
    c.set_source_rgba(*YELLOW, 1); c.arc(mx, my, r * 0.14, 0, 2 * math.pi); c.fill()


def badge_og(c, t, y=190):
    size = 38; h = 70
    tw = text_w(c, "ORBIT ", size); tw2 = text_w(c, "GOSSIP", size)
    w = 92 + tw + tw2 + 34; x = W / 2 - w / 2
    c.save()
    c.set_source_rgba(0, 0, 0, 0.35); rrect(c, x + 3, y + 6, w, h, h / 2); c.fill()
    g = cairo.LinearGradient(x, 0, x + w, 0); g.add_color_stop_rgba(0, *hexc("2A1459"), 0.94); g.add_color_stop_rgba(1, *hexc("150A30"), 0.94)
    rrect(c, x, y, w, h, h / 2); c.set_source(g); c.fill()
    rim = cairo.LinearGradient(x, 0, x + w, 0); rim.add_color_stop_rgb(0, *PINK); rim.add_color_stop_rgb(0.5, *YELLOW); rim.add_color_stop_rgb(1, *PINK)
    rrect(c, x + 2, y + 2, w - 4, h - 4, h / 2 - 2); c.set_source(rim); c.set_line_width(4); c.stroke()
    ph = (t % 4.0) / 0.8
    if ph < 1:
        sx = x + ph * (w + 120) - 60
        c.save(); rrect(c, x, y, w, h, h / 2); c.clip()
        sg = cairo.LinearGradient(sx - 40, 0, sx + 40, 0)
        sg.add_color_stop_rgba(0, 1, 1, 1, 0); sg.add_color_stop_rgba(0.5, 1, 1, 1, 0.4); sg.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(sg); c.paint(); c.restore()
    mini_planet(c, x + 50, y + h / 2, 17, t)
    tx = x + 92; ty = y + h / 2 + size * 0.36
    text(c, "ORBIT ", tx, ty, size, col=WHITE, align="left", stroke=4)
    text(c, "GOSSIP", tx + tw, ty, size, col=hexc("FF6FB8"), align="left", stroke=4)
    c.restore()


def logo_png(path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1080); c = cairo.Context(s)
    g = cairo.RadialGradient(420, 380, 60, 540, 540, 620)
    g.add_color_stop_rgb(0, *hexc("4A2391")); g.add_color_stop_rgb(1, *hexc("140A30"))
    c.set_source(g); c.paint()
    r_ = np.random.default_rng(9)
    for _ in range(90):
        c.set_source_rgba(1, 1, 1, 0.3 + 0.6 * r_.random()); c.arc(r_.random() * 1080, r_.random() * 1080, 1 + 3 * r_.random() ** 3, 0, 2 * math.pi); c.fill()
    # speech bubble behind the planet
    c.save(); c.translate(720, 330)
    rrect(c, -170, -110, 340, 200, 90); c.move_to(-60, 85); c.line_to(-150, 170); c.line_to(10, 88); c.close_path()
    c.set_source_rgb(*PINK); c.fill()
    for j in range(3):
        c.set_source_rgb(1, 1, 1); c.arc(-80 + j * 80, -10, 24, 0, 2 * math.pi); c.fill()
    c.restore()
    mini_planet(c, 480, 600, 250, 0.9)
    text(c, "ORBIT", 540, 960, 120, col=WHITE, stroke=14)
    s.write_to_png(path)


LOGO_PATH = "logo_og.png"
if not os.path.exists(LOGO_PATH): logo_png(LOGO_PATH)
LOGO = cairo.ImageSurface.create_from_png(LOGO_PATH)


# ---------------- little drawn props ----------------
def cloud(c, x, y, s, col=(0.75, 0.78, 0.85), a=1.0):
    c.set_source_rgba(*col, a)
    for dx, dy, r in ((-60, 10, 50), (-10, -20, 65), (55, 0, 55), (100, 20, 40), (-100, 25, 38)):
        c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.fill()
    rrect(c, x - 138 * s, y + 10 * s, 276 * s, 60 * s, 30 * s); c.fill()


def rain_down(c, x, y, w, h, t, col=(0.6, 0.8, 1.0), n=26, seed=3):
    r = np.random.default_rng(seed); c.set_source_rgba(*col, 0.9); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        px = x + r.random() * w; py = y + ((r.random() * h + t * 700) % h)
        c.move_to(px, py); c.line_to(px, py + 36); c.stroke()


def rain_side(c, x, y, w, h, t, n=26, seed=4):
    r = np.random.default_rng(seed); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        py = y + r.random() * h; px = x + w - ((r.random() * w + t * 900) % w)
        c.set_source_rgba(*CYAN, 0.95); c.move_to(px, py); c.line_to(px + 48, py - 6); c.stroke()
        c.set_source_rgba(1, 1, 1, 1); c.arc(px, py, 4, 0, 2 * math.pi); c.fill()


def arrow(c, x0, y0, x1, y1, col=YELLOW, w=16, k=1.0):
    x1 = lerp(x0, x1, k); y1 = lerp(y0, y1, k); ang = math.atan2(y1 - y0, x1 - x0)
    c.set_source_rgba(*col, 1); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0, y0); c.line_to(x1 - math.cos(ang) * w, y1 - math.sin(ang) * w); c.stroke()
    c.move_to(x1, y1)
    for s_ in (2.6, -2.6): c.line_to(x1 - math.cos(ang + s_ * 0.2) * w * 3, y1 - math.sin(ang + s_ * 0.2) * w * 3)
    c.close_path(); c.fill()


def sunglasses(c, cx, cy, r, t):
    if t <= 0: return
    k = eout(t / 0.35); yy = cy - r * 0.15 - (1 - k) * 300
    c.save(); c.set_source_rgba(0.05, 0.05, 0.08, 0.97)
    for sx in (-1, 1):
        c.save(); c.translate(cx + sx * r * 0.33, yy); c.scale(r * 0.3, r * 0.2); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_line_width(r * 0.06); c.move_to(cx - r * 0.1, yy - r * 0.04); c.line_to(cx + r * 0.1, yy - r * 0.04); c.stroke()
    c.move_to(cx - r * 0.62, yy - r * 0.05); c.line_to(cx - r * 0.95, yy - r * 0.15); c.stroke()
    c.move_to(cx + r * 0.62, yy - r * 0.05); c.line_to(cx + r * 0.95, yy - r * 0.15); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.45)
    for sx in (-1, 1):
        c.save(); c.translate(cx + sx * r * 0.33 - r * 0.1, yy - r * 0.07); c.scale(r * 0.08, r * 0.04); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()


def camera_flashes(c, t, seed=2):
    r = np.random.default_rng(seed)
    for j in range(9):
        x = 60 + r.random() * (W - 120); y = 300 + r.random() * 900; ph = r.random() * 1.2
        k = ((t + ph) % 1.2) / 1.2
        if k < 0.12:
            a = 1 - k / 0.12
            for i in range(4, 0, -1):
                c.set_source_rgba(1, 1, 1, 0.18 * a); c.arc(x, y, 30 * i, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(1, 1, 1, a); c.set_line_width(4)
            c.move_to(x - 70, y); c.line_to(x + 70, y); c.move_to(x, y - 70); c.line_to(x, y + 70); c.stroke()


def wifi_card(c, t, reveal):
    """the joke: the planet's 'name' looks like a wifi PASSWORD -> it appears in the password field"""
    panel(c, 120, 520, 840, 560, t, col=hexc("F7F3FF"), a=0.97, edge=PINK)
    if t <= 0.15: return
    a = ease((t - 0.15) / 0.2)
    c.save(); c.translate(W / 2, 640)
    for j, rr in enumerate((90, 62, 34)):
        c.set_source_rgba(*PURPLE, a); c.set_line_width(14); c.arc(0, 40, rr, math.pi * 1.25, math.pi * 1.75); c.stroke()
    c.arc(0, 40, 10, 0, 2 * math.pi); c.fill(); c.restore()
    text(c, "Join \u201cSpace_Cafe_5G\u201d", W / 2, 760, 54, col=INK, alpha=a)
    text(c, "Password", 200, 830, 34, col=(0.45, 0.42, 0.55), align="left", alpha=a)
    c.set_source_rgba(0.9, 0.88, 0.96, a); rrect(c, 180, 845, 720, 110, 18); c.fill()
    pw = "\u2022" * 10 if reveal <= 0 else "HD189733b"
    text(c, pw, W / 2, 920, 70 if reveal > 0 else 60, col=PURPLE, alpha=a)
    if reveal > 0:
        c.set_source_rgba(0.18, 0.75, 0.44, ease(reveal / 0.3) * a); rrect(c, 330, 985, 420, 70, 35); c.fill()
        text(c, "CONNECTED!", W / 2, 1032, 40, col=WHITE, alpha=ease(reveal / 0.3) * a)


def beach_bubble(c, x, y, t, pop=-1.0):
    if t <= 0: return
    k = back(t / 0.35)
    if pop > 0:
        if pop > 0.25: return
        k *= 1 + pop * 3; a_ = 1 - pop / 0.25
    else: a_ = 1
    c.save(); c.translate(x, y); c.scale(k, k)
    c.set_source_rgba(1, 1, 1, 0.95 * a_)
    for dx, dy, r in ((-260, 20, 140), (-120, -90, 170), (60, -100, 170), (230, -10, 150), (130, 110, 150), (-110, 120, 150)):
        c.arc(dx, dy, r, 0, 2 * math.pi); c.fill()
    for dx, dy, r in ((-160, 290, 36), (-210, 360, 22)):
        c.arc(dx, dy, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(0, 0, 270, 0, 2 * math.pi); c.clip()
    g = cairo.LinearGradient(0, -270, 0, 270); g.add_color_stop_rgb(0, *hexc("8FD8FF")); g.add_color_stop_rgb(0.55, *hexc("27A9E1")); g.add_color_stop_rgb(0.56, *hexc("F2D58B")); g.add_color_stop_rgb(1, *hexc("E8C06A"))
    c.set_source_rgba(1, 1, 1, 0); c.rectangle(-270, -270, 540, 540); c.set_source(g); c.paint_with_alpha(a_)
    c.set_source_rgba(1, 0.9, 0.4, a_); c.arc(150, -150, 50, 0, 2 * math.pi); c.fill()
    # umbrella
    c.set_source_rgba(*PINK, a_); c.move_to(-180, 40); c.curve_to(-120, -110, 40, -110, 90, 40); c.close_path(); c.fill()
    c.set_source_rgba(0.3, 0.2, 0.1, a_); c.set_line_width(8); c.move_to(-45, 0); c.line_to(-30, 190); c.stroke()
    # drink with tiny umbrella
    c.set_source_rgba(1, 0.6, 0.2, a_); c.move_to(110, 120); c.line_to(190, 120); c.line_to(170, 220); c.line_to(130, 220); c.close_path(); c.fill()
    c.set_source_rgba(*YELLOW, a_); c.move_to(120, 105); c.curve_to(140, 60, 180, 60, 200, 105); c.close_path(); c.fill()
    c.restore(); c.restore()


def droplets(c, t, cx, cy, k=1.0, seed=6):
    r = np.random.default_rng(seed)
    for j in range(22):
        x = cx + (r.random() - 0.5) * 860 + math.sin(t * 1.5 + j) * 20; y = cy + (r.random() - 0.5) * 760 + math.cos(t * 1.2 + j) * 16
        rr = (22 + 60 * r.random() ** 2) * eout(k * 1.5 - j * 0.03)
        if rr <= 1: continue
        g = cairo.RadialGradient(x - rr * 0.35, y - rr * 0.4, rr * 0.05, x, y, rr)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.95); g.add_color_stop_rgba(0.35, 0.7, 0.95, 1, 0.55); g.add_color_stop_rgba(1, 0.2, 0.6, 1, 0.25)
        c.set_source(g); c.arc(x, y, rr, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(2.5); c.arc(x, y, rr, 0, 2 * math.pi); c.stroke()


def chandelier(c, x, y, s, t, swing=0.0):
    c.save(); c.translate(x, y); c.rotate(swing); c.scale(s, s)
    c.set_source_rgb(*hexc("E8C15A")); c.set_line_width(8); c.move_to(0, -400); c.line_to(0, 0); c.stroke()
    c.set_line_width(14)
    c.move_to(-260, 40); c.curve_to(-200, 140, 200, 140, 260, 40); c.stroke()
    c.move_to(-160, 120); c.curve_to(-100, 200, 100, 200, 160, 120); c.stroke()
    c.arc(0, 10, 34, 0, 2 * math.pi); c.fill()
    for j, xx in enumerate((-260, -130, 0, 130, 260)):
        yy = 40 if abs(xx) == 260 else (110 if abs(xx) == 130 else 150)
        c.set_source_rgb(*hexc("E8C15A")); c.rectangle(xx - 8, yy - 50, 16, 50); c.fill()
        fl = 1 + 0.15 * math.sin(t * 18 + j)
        c.set_source_rgba(1, 0.8, 0.3, 0.95); c.save(); c.translate(xx, yy - 62); c.scale(10 * fl, 20 * fl); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        for d in range(3):
            gy = yy + 30 + d * 38; g = cairo.RadialGradient(xx - 4, gy - 6, 1, xx, gy, 16)
            g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(1, 0.5, 0.9, 1, 0.6)
            c.set_source(g); c.move_to(xx, gy - 20); c.line_to(xx + 12, gy); c.line_to(xx, gy + 20); c.line_to(xx - 12, gy); c.close_path(); c.fill()
    c.restore()


def gauge(c, cx, cy, r, v, vmax, t, label_="KM/H"):
    if t <= 0: return
    a = ease(t / 0.25)
    c.save(); c.set_source_rgba(*INK, 0.85 * a); c.arc(cx, cy, r + 30, math.pi, 2 * math.pi); c.close_path(); c.fill()
    for j in range(21):
        an = math.pi + math.pi * j / 20; rr = r - (34 if j % 5 == 0 else 18)
        c.set_source_rgba(1, 1, 1, 0.8 * a); c.set_line_width(6 if j % 5 == 0 else 3)
        c.move_to(cx + math.cos(an) * rr, cy + math.sin(an) * rr); c.line_to(cx + math.cos(an) * r, cy + math.sin(an) * r); c.stroke()
    g = cairo.LinearGradient(cx - r, 0, cx + r, 0); g.add_color_stop_rgb(0, *CYAN); g.add_color_stop_rgb(0.6, *YELLOW); g.add_color_stop_rgb(1, *PINK)
    k = min(1, v / vmax); c.set_source(g); c.set_line_width(22); c.arc(cx, cy, r - 60, math.pi, math.pi + math.pi * k); c.stroke()
    an = math.pi + math.pi * k + 0.03 * math.sin(t * 40)
    c.set_source_rgba(*PINK, a); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx, cy); c.line_to(cx + math.cos(an) * (r - 40), cy + math.sin(an) * (r - 40)); c.stroke()
    c.set_source_rgba(1, 1, 1, a); c.arc(cx, cy, 20, 0, 2 * math.pi); c.fill()
    text(c, "{:,}".format(int(round(v / 10) * 10)), cx, cy - 80, 110, col=WHITE, alpha=a, stroke=10)
    text(c, label_, cx, cy + 60, 48, col=YELLOW, alpha=a, stroke=8)
    c.restore()


def window_fly(c, t):
    """a window frame flies past the camera (the 'sandblasted by a window' gag)"""
    if t <= 0: return
    k = min(1, t / 0.9); x = lerp(W + 400, -500, eout(k)); y = 720 + 60 * math.sin(k * 6); s = lerp(0.6, 1.4, k); rot = k * 2.2
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.set_source_rgba(0.95, 0.95, 1, 0.95); c.set_line_width(22); c.rectangle(-150, -170, 300, 340); c.stroke()
    c.set_line_width(14); c.move_to(0, -170); c.line_to(0, 170); c.move_to(-150, 0); c.line_to(150, 0); c.stroke()
    c.set_source_rgba(0.6, 0.9, 1, 0.35); c.rectangle(-140, -160, 280, 320); c.fill()
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(6); c.move_to(-110, -120); c.line_to(-40, -50); c.stroke()
    c.restore()
    c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(5)
    for j in range(6):
        yy = y - 160 + j * 64; c.move_to(x + 220, yy); c.line_to(x + 220 + 220 * (1 - k * 0.5), yy); c.stroke()


def thermo(c, x, y, h, v, t):
    if t <= 0: return
    a = ease(t / 0.2)
    c.set_source_rgba(1, 1, 1, 0.95 * a); rrect(c, x - 45, y - h, 90, h + 40, 45); c.fill(); c.arc(x, y + 40, 80, 0, 2 * math.pi); c.fill()
    g = cairo.LinearGradient(0, y, 0, y - h); g.add_color_stop_rgb(0, *hexc("FF3B2F")); g.add_color_stop_rgb(1, *YELLOW)
    c.set_source(g); c.arc(x, y + 40, 60, 0, 2 * math.pi); c.fill()
    hh = (h - 40) * min(1, v / 1000); rrect(c, x - 25, y - hh, 50, hh + 40, 25); c.fill()
    for j in range(6):
        yy = y - (h - 40) * j / 5; c.set_source_rgba(*INK, a); c.set_line_width(5); c.move_to(x + 45, yy); c.line_to(x + 75, yy); c.stroke()


def review_card(c, t, stars_k):
    panel(c, 110, 470, 860, 620, t, col=hexc("FFFFFF"), a=0.97, edge=YELLOW)
    if t <= 0.1: return
    a = ease((t - 0.1) / 0.2)
    text(c, "VISITOR REVIEWS", W / 2, 570, 50, col=PURPLE, alpha=a)
    for j in range(5):
        x = W / 2 - 320 + j * 160; y = 700; on = j == 0; k = back((stars_k - j * 0.08) / 0.3) if on else ease((stars_k - j * 0.08) / 0.3)
        if k <= 0: continue
        c.save(); c.translate(x, y); c.scale(k, k); c.move_to(0, -62)
        for i in range(1, 10):
            rr = 62 if i % 2 == 0 else 26; an = -math.pi / 2 + i * math.pi / 5; c.line_to(rr * math.cos(an), rr * math.sin(an))
        c.close_path()
        if on: c.set_source_rgb(*YELLOW); c.fill_preserve(); c.set_source_rgb(*hexc("E0A800"))
        else: c.set_source_rgb(0.85, 0.85, 0.88)
        c.set_line_width(5); c.stroke(); c.restore()
    text(c, "“Hot. Windy. Raining glass.”", W / 2, 850, 50, col=INK, alpha=a)
    text(c, "Would not visit.", W / 2, 940, 64, col=PINK, alpha=ease((stars_k - 0.6) / 0.3))
    text(c, "- Max, 1 star", W / 2, 1020, 38, col=(0.4, 0.4, 0.5), alpha=ease((stars_k - 0.8) / 0.3))


def orbit_scene(c, t, spinv=2.8):
    sx, sy = W / 2, 760
    star(c, sx, sy, 90, t)
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(3); c.set_dash([14, 12])
    c.save(); c.translate(sx, sy); c.scale(1, 0.42); c.arc(0, 0, 360, 0, 2 * math.pi); c.restore(); c.stroke(); c.set_dash([])
    an = t * spinv; px = sx + math.cos(an) * 360; py = sy + math.sin(an) * 360 * 0.42
    planet(c, px, py, 60, t, light=(sx - px, sy - py), glints=0)
    for j in range(14):   # motion trail
        a2 = an - j * 0.06; c.set_source_rgba(*CYAN, 0.25 * (1 - j / 14))
        c.arc(sx + math.cos(a2) * 360, sy + math.sin(a2) * 360 * 0.42, 50 * (1 - j / 18), 0, 2 * math.pi); c.fill()


def cake(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("FF9EC9")); rrect(c, -220, -60, 440, 180, 30); c.fill()
    c.set_source_rgb(*hexc("FFF0F6")); rrect(c, -170, -190, 340, 140, 26); c.fill()
    c.set_source_rgb(1, 1, 1)
    for j in range(9): c.arc(-200 + j * 50, -60, 26, 0, math.pi); c.fill()
    for j, xx in enumerate((-110, -40, 40, 110)):
        c.set_source_rgb(*CYAN); c.rectangle(xx - 10, -290, 20, 100); c.fill()
        fl = 1 + 0.2 * math.sin(t * 20 + j * 2)
        c.set_source_rgba(1, 0.75, 0.2, 1); c.save(); c.translate(xx, -315); c.scale(13 * fl, 24 * fl); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()


def confetti(c, t, seed=5, n=60):
    r = np.random.default_rng(seed)
    for j in range(n):
        x = r.random() * W + math.sin(t * 3 + j) * 30; y = ((r.random() * H) + t * (200 + 200 * r.random())) % H
        c.save(); c.translate(x, y); c.rotate(t * 4 + j); c.set_source_rgba(*[PINK, YELLOW, CYAN, WHITE][j % 4], 0.9)
        c.rectangle(-10, -5, 20, 10); c.fill(); c.restore()


def scorecard(c, t, pers_t):
    panel(c, 100, 430, 880, 700, t, col=INK, a=0.88, edge=PINK)
    if t <= 0.1: return
    a = ease((t - 0.1) / 0.2)
    text(c, "FINAL RATINGS", W / 2, 540, 60, col=YELLOW, alpha=a)
    text(c, "LOOKS", 170, 680, 56, col=WHITE, align="left", alpha=a)
    sticker(c, "10/10", 790, 662, 72, t - 0.4, bg=hexc("2FBF71"), outline=WHITE, ang=0.04, maxw=400)
    if pers_t > 0:
        text(c, "PERSONALITY", 170, 870, 56, col=WHITE, align="left", alpha=ease(pers_t / 0.2))
        sticker(c, "0/10", 820, 852, 72, pers_t - wt(18, "hurricane", 1.0), bg=hexc("E0303A"), outline=WHITE, ang=-0.05, maxw=300)
        if pers_t > wt(18, "windows", 2.0): text(c, "(hurricane + windows)", W / 2, 1020, 44, col=hexc("FFB3D6"), alpha=ease((pers_t - wt(18, "windows", 2.0)) / 0.3))



GREEN = hexc("2FBF71"); RED = hexc("E0303A"); ACID = hexc("C8E83A")
_IMG = {}
VR = {"clouds": 671.3, "radar": 695.0}


def _img(name):
    if name not in _IMG: _IMG[name] = cairo.ImageSurface.create_from_png(name)
    return _IMG[name]
def heart(c, x, y, r, col, a=1.0):
    c.save(); c.translate(x, y); c.set_source_rgba(*col, a)
    c.move_to(0, r * 0.9); c.curve_to(-r * 1.6, -r * 0.2, -r * 0.7, -r * 1.3, 0, -r * 0.45)
    c.curve_to(r * 0.7, -r * 1.3, r * 1.6, -r * 0.2, 0, r * 0.9); c.close_path(); c.fill(); c.restore()

def series_banner(c, t, y=300):
    if t <= 0: return
    sticker(c, "PLANET REVIEWS", W / 2, y, 64, t, bg=YELLOW, fg=INK, outline=PINK, ang=-0.03)

def neutron_star(c, cx, cy, r, t, k=1.0):
    a = t * 2.2
    for s_ in (1, -1):
        c.save(); c.translate(cx, cy); c.rotate(a + (0 if s_ > 0 else math.pi))
        g = cairo.LinearGradient(0, 0, 0, -700); g.add_color_stop_rgba(0, *CYAN, 0.8 * k); g.add_color_stop_rgba(1, *CYAN, 0)
        c.move_to(-12, 0); c.line_to(-90, -700); c.line_to(90, -700); c.line_to(12, 0); c.close_path(); c.set_source(g); c.fill(); c.restore()
    for i in range(6, 0, -1):
        c.set_source_rgba(0.7, 0.9, 1, 0.08 * k); c.arc(cx, cy, r * (1 + i * 0.4), 0, 2 * math.pi); c.fill()
    g = cairo.RadialGradient(cx - r * 0.3, cy - r * 0.3, 0, cx, cy, r)
    g.add_color_stop_rgba(0, 1, 1, 1, k); g.add_color_stop_rgba(1, 0.55, 0.8, 1, k)
    c.set_source(g); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()



# ================= 003: Planet Reviews x Real or Fake? — the neutron star =================
GREENB = hexc("22C55E"); ORANGE = hexc("FF5A1F")


def photo_panel(c, name, t, x=60, y=300, w=960, h=1040, zoom=0.02, fx=0.5, fy=0.5, edge=PINK, a=1.0, k0=1.0):
    """real image inside a rounded panel (never full-bleed: keeps edges lit for the Facebook border check)"""
    S = _img(name); k = max(w / S.get_width(), h / S.get_height()) * k0 * (1 + zoom * t)
    c.save(); rrect(c, x, y, w, h, 34); c.clip()
    c.translate(x + w / 2, y + h / 2); c.scale(k, k); c.translate(-S.get_width() * fx, -S.get_height() * fy)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    c.set_source_rgba(*edge, a); c.set_line_width(6); rrect(c, x, y, w, h, 34); c.stroke()


def mag_star_xy(x=60, y=300, w=960, h=1040, t=0, zoom=0.02, fx=0.5, fy=0.5, k0=1.0):
    """screen position + radius of the neutron star inside ns_magnetar.png (star at 380,749 r~89 in 760x1080)"""
    S = _img("ns_magnetar.png"); k = max(w / S.get_width(), h / S.get_height()) * k0 * (1 + zoom * t)
    return x + w / 2 + (380 - S.get_width() * fx) * k, y + h / 2 + (749 - S.get_height() * fy) * k, 89 * k


def buzzer(c, x, y, r, label_, col, t, pressed=0.0, glow=0.0):
    if t <= 0: return
    k = back(t / 0.3); p = ease(pressed / 0.12) if pressed > 0 else 0
    c.save(); c.translate(x, y); c.scale(k, k)
    if glow > 0:
        for i in range(5, 0, -1):
            c.set_source_rgba(*col, 0.12 * glow); c.arc(0, 0, r * (1 + i * 0.12), 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.2, 0.2, 0.25); c.save(); c.scale(1, 0.45); c.arc(0, r * 0.9, r * 1.15, 0, 2 * math.pi); c.restore(); c.fill()
    dy = r * 0.18 * p
    c.set_source_rgb(*[v * 0.7 for v in col]); c.save(); c.scale(1, 0.45); c.arc(0, r * 0.55 + dy * 2, r, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(-r, -r * 0.25 + dy, 2 * r, r * 0.5); c.fill()
    g = cairo.RadialGradient(-r * 0.3, -r * 0.45 + dy, r * 0.1, 0, -r * 0.25 + dy, r)
    g.add_color_stop_rgb(0, *[min(1, v * 1.4 + 0.2) for v in col]); g.add_color_stop_rgb(1, *col)
    c.set_source(g); c.save(); c.translate(0, -r * 0.25 + dy); c.scale(1, 0.45); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    text(c, label_, x, y + r * 0.95 + 40, 60 * k, col=WHITE, stroke=8)


def verdict(c, word, t, y=820):
    """big REAL (green check) / FAKE (red X) result card"""
    if t <= 0: return
    col = GREENB if word == "REAL" else RED
    k = back(t / 0.3)
    c.save(); c.translate(W / 2, y); c.rotate(-0.05); c.scale(k, k)
    c.set_source_rgba(0, 0, 0, 0.5); rrect(c, -330, -150, 680, 320, 40); c.fill()
    c.set_source_rgb(*col); rrect(c, -340, -165, 680, 320, 40); c.fill()
    c.set_source_rgb(*YELLOW); c.set_line_width(10); rrect(c, -340, -165, 680, 320, 40); c.stroke()
    c.set_source_rgb(1, 1, 1); c.set_line_width(30); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if word == "REAL": c.move_to(-260, -10); c.line_to(-205, 50); c.line_to(-110, -70); c.stroke()
    else: c.move_to(-250, -60); c.line_to(-140, 50); c.move_to(-140, -60); c.line_to(-250, 50); c.stroke()
    text(c, word, 90, 45, 150, col=WHITE, stroke=10)
    c.restore()


def sugar_cube(c, x, y, s, t=0, sparkle=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.35); c.move_to(-60, 70); c.line_to(80, 70); c.line_to(110, 50); c.line_to(-30, 50); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.move_to(-70, -40); c.line_to(50, -40); c.line_to(50, 70); c.line_to(-70, 70); c.close_path(); c.fill()
    c.set_source_rgb(0.86, 0.88, 0.95); c.move_to(50, -40); c.line_to(90, -70); c.line_to(90, 40); c.line_to(50, 70); c.close_path(); c.fill()
    c.set_source_rgb(0.95, 0.96, 1); c.move_to(-70, -40); c.line_to(-30, -70); c.line_to(90, -70); c.line_to(50, -40); c.close_path(); c.fill()
    r = np.random.default_rng(4); c.set_source_rgba(0.75, 0.78, 0.88, 1)
    for _ in range(30): c.arc(-65 + r.random() * 110, -35 + r.random() * 100, 2.5, 0, 2 * math.pi); c.fill()
    if sparkle:
        for j in range(3):
            a = max(0, math.sin(t * 4 + j * 2)) ** 4; px, py = (-90, 100, 20)[j], (-90, -20, 95)[j]
            c.set_source_rgba(*CYAN, a); c.set_line_width(5); c.move_to(px - 22, py); c.line_to(px + 22, py); c.move_to(px, py - 22); c.line_to(px, py + 22); c.stroke()
    c.restore()


def scale_dial(c, x, y, t, val, crack=0.0):
    """bathroom scale under the sugar cube; display counts up"""
    c.save(); c.translate(x, y)
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, -300, 20, 610, 150, 40); c.fill()
    c.set_source_rgb(*hexc("EDEAF6")); rrect(c, -310, 0, 620, 150, 40); c.fill()
    c.set_source_rgb(*INK); rrect(c, -270, 30, 540, 90, 16); c.fill()
    text(c, val, 0, 92, 44, col=hexc("FF5FB0"))
    if crack > 0:
        c.set_source_rgba(*INK, min(1, crack * 3)); c.set_line_width(6)
        c.move_to(-300, 0); c.line_to(-280, 60); c.line_to(-295, 100); c.line_to(-275, 150); c.stroke()
        c.move_to(295, 0); c.line_to(280, 70); c.line_to(298, 150); c.stroke()
    c.restore()


def donut(c, x, y, r, t):
    c.save(); c.translate(x, y); c.rotate(t * 0.8)
    c.set_source_rgb(*hexc("E0A060")); c.arc(0, 0, r, 0, 2 * math.pi); c.arc_negative(0, 0, r * 0.38, 2 * math.pi, 0); c.fill()
    c.set_source_rgb(*PINK); c.arc(0, 0, r * 0.88, 0, 2 * math.pi); c.arc_negative(0, 0, r * 0.45, 2 * math.pi, 0); c.fill()
    r_ = np.random.default_rng(8)
    for j in range(18):
        a = r_.random() * 2 * math.pi; d = r * (0.52 + 0.3 * r_.random())
        c.set_source_rgb(*[YELLOW, CYAN, WHITE][j % 3]); c.save(); c.translate(math.cos(a) * d, math.sin(a) * d); c.rotate(r_.random() * 3)
        rrect(c, -12, -4, 24, 8, 4); c.fill(); c.restore()
    c.restore()


def skyline(c, x0, y0, w, t, k=1.0, col=hexc("2A1C55"), lit=True):
    r = np.random.default_rng(12); x = x0
    while x < x0 + w:
        bw = 40 + r.random() * 60; bh = (80 + r.random() * 260) * k
        c.set_source_rgb(*col); c.rectangle(x, y0 - bh, bw - 6, bh); c.fill()
        if lit:
            for wy in range(int(bh // 30)):
                for wx in range(int((bw - 16) // 18)):
                    if r.random() < 0.45:
                        c.set_source_rgba(1, 0.9, 0.5, 0.8); c.rectangle(x + 6 + wx * 18, y0 - bh + 10 + wy * 30, 8, 12); c.fill()
        x += bw


def couch(c, x, y, s, t, k):
    """couch wedged in a doorway (wiggles)"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("8A6A4A")); c.rectangle(-170, -330, 40, 520); c.fill(); c.rectangle(130, -330, 40, 520); c.fill(); c.rectangle(-170, -330, 340, 40); c.fill()
    c.rotate(-0.5 + 0.06 * math.sin(t * 10) * k)
    c.set_source_rgb(*PINK); rrect(c, -300, -60, 600, 130, 30); c.fill()
    c.set_source_rgb(*hexc("D02C7E")); rrect(c, -300, -140, 600, 100, 30); c.fill()
    rrect(c, -330, -110, 70, 190, 26); c.fill(); rrect(c, 260, -110, 70, 190, 26); c.fill()
    c.restore()


def blender(c, x, y, s, t, spin=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("3A3A48")); rrect(c, -150, 120, 300, 160, 30); c.fill()
    c.set_source_rgb(*RED); c.arc(0, 200, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.75, 0.95, 1, 0.35); c.move_to(-130, -260); c.line_to(130, -260); c.line_to(100, 120); c.line_to(-100, 120); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(6); c.move_to(-130, -260); c.line_to(130, -260); c.line_to(100, 120); c.line_to(-100, 120); c.close_path(); c.stroke()
    c.set_source_rgba(*PINK, 0.85); c.move_to(-108, 0); c.line_to(108, 0); c.line_to(100, 115); c.line_to(-100, 115); c.close_path(); c.fill()
    a = t * 30 * spin
    c.set_source_rgb(0.9, 0.9, 0.95)
    for j in range(2):
        c.save(); c.translate(0, 95); c.scale(1, 0.3); c.rotate(a + j * math.pi / 2); rrect(c, -80, -10, 160, 20, 10); c.restore(); c.fill()
    for j in range(4):
        c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(5); c.arc(0, 40, 140 + j * 18, a + j, a + j + 0.6); c.stroke()
    c.restore()


def smoothie(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*PINK); c.move_to(-110, -150); c.line_to(110, -150); c.line_to(80, 170); c.line_to(-80, 170); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.move_to(-110, -150); c.line_to(110, -150); c.line_to(80, 170); c.line_to(-80, 170); c.close_path(); c.stroke()
    c.set_source_rgb(*CYAN); c.set_line_width(16); c.move_to(30, -150); c.line_to(80, -300); c.stroke()
    # heartbeat line across the cup
    ph = (t * 1.2) % 1.0
    c.set_source_rgb(1, 1, 1); c.set_line_width(9); c.set_line_join(cairo.LINE_JOIN_ROUND)
    pts = [(-95, 10), (-45, 10), (-25, -50), (0, 70), (20, -10), (40, 10), (95, 10)]
    n = max(2, int(len(pts) * min(1, ph * 2) + 1)); c.move_to(*pts[0])
    for p in pts[1:n]: c.line_to(*p)
    c.stroke()
    c.restore()


def credit_card(c, x, y, s, ang, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgba(*hexc("2F7BE8"), a); rrect(c, -170, -105, 340, 210, 22); c.fill()
    c.set_source_rgba(*YELLOW, a); rrect(c, -130, -50, 60, 46, 8); c.fill()
    c.set_source_rgba(0.1, 0.1, 0.15, a); c.rectangle(-170, -80, 340, 0); c.fill()
    for j in range(4): text(c, "••••", -105 + j * 75, 50, 34, col=WHITE, alpha=a)
    c.restore()


def angry_brows(c, x, y, r, t, k):
    if k <= 0: return
    c.save(); c.set_source_rgba(0.1, 0.0, 0.05, k); c.set_line_width(r * 0.22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    wob = 0.04 * math.sin(t * 14)
    c.move_to(x - r * 0.75, y - r * 0.55 - r * wob); c.line_to(x - r * 0.12, y - r * 0.2); c.stroke()
    c.move_to(x + r * 0.75, y - r * 0.55 + r * wob); c.line_to(x + r * 0.12, y - r * 0.2); c.stroke()
    c.restore()


def radio_chart(c, t, k):
    """1967-style chart recorder: paper scrolls, regular blips"""
    panel(c, 90, 520, 900, 520, k + 0.3, col=hexc("F3EBD2"), a=0.98, edge=YELLOW)
    if k <= 0: return
    c.save(); rrect(c, 110, 540, 860, 480, 20); c.clip()
    c.set_source_rgba(0.6, 0.75, 0.6, 0.5); c.set_line_width(2)
    off = (t * 220) % 60
    for j in range(17): c.move_to(110 + j * 60 - off, 540); c.line_to(110 + j * 60 - off, 1020); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(5); c.move_to(110, 800)
    for xx in range(110, 971, 4):
        u = xx + t * 220; ph = (u % 300) / 300
        yy = 800 + 6 * math.sin(u * 0.37) + (-200 * math.exp(-((ph - 0.5) * 40) ** 2))
        c.line_to(xx, yy)
    c.stroke(); c.restore()


def alien(c, x, y, s, t, k):
    """original cartoon 'little green man' (generic, waving)"""
    if k <= 0: return
    sc = back(k / 0.35) * s
    c.save(); c.translate(x, y + 8 * math.sin(t * 5)); c.scale(sc, sc)
    G = hexc("5EE06A")
    c.set_source_rgb(*G); rrect(c, -55, 40, 110, 150, 40); c.fill()
    c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*G)
    c.move_to(-50, 80); c.line_to(-110, 30 + 25 * math.sin(t * 9)); c.stroke()
    c.move_to(50, 80); c.line_to(100, 140); c.stroke()
    c.save(); c.scale(1, 0.85); c.arc(0, -40, 110, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_line_width(8); c.move_to(-40, -120); c.line_to(-70, -190); c.move_to(40, -120); c.line_to(70, -190); c.stroke()
    c.arc(-70, -195, 14, 0, 2 * math.pi); c.fill(); c.arc(70, -195, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.05, 0.05, 0.1)
    for sx in (-1, 1):
        c.save(); c.translate(sx * 42, -45); c.rotate(sx * 0.4); c.scale(30, 20); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(-48, -52, 6, 0, 2 * math.pi); c.fill(); c.arc(36, -52, 6, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.05, 0.05, 0.1); c.set_line_width(6); c.arc(0, 0, 26, 0.3, math.pi - 0.3); c.stroke()
    c.restore()


def uranus(c, cx, cy, r, t):
    S = _img("uranus.png"); k = r / 515.0
    g = cairo.RadialGradient(cx, cy, r * 0.95, cx, cy, r * 1.3); g.add_color_stop_rgba(0, *CYAN, 0.3); g.add_color_stop_rgba(1, *CYAN, 0)
    c.set_source(g); c.arc(cx, cy, r * 1.32, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.translate(cx, cy); c.scale(k, k); c.translate(-640, -640)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()


def egg(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("F4EBD6")); c.save(); c.scale(1, 1.3); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*hexc("9AAE2A")); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(3):
        xx = -50 + j * 50; c.move_to(xx, -110)
        for q in range(1, 8): c.line_to(xx + 14 * math.sin(t * 6 + q + j), -110 - q * 16)
        c.stroke()
    c.restore()




# ================= 004: Planet Reviews — "Listing vs Reality": Uranus =================
GREENB = hexc("22C55E"); ORANGE = hexc("FF5A1F"); STINK = hexc("9BD13A")


def photo_panel(c, name, t, x=60, y=300, w=960, h=1040, zoom=0.02, fx=0.5, fy=0.5, edge=PINK, a=1.0, k0=1.0):
    """real image inside a rounded panel (never full-bleed: keeps edges lit for the Facebook border check)"""
    S = _img(name); k = max(w / S.get_width(), h / S.get_height()) * k0 * (1 + zoom * t)
    c.save(); rrect(c, x, y, w, h, 34); c.clip()
    c.translate(x + w / 2, y + h / 2); c.scale(k, k); c.translate(-S.get_width() * fx, -S.get_height() * fy)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    c.set_source_rgba(*edge, a); c.set_line_width(6); rrect(c, x, y, w, h, 34); c.stroke()


def stink(c, x, y, s, t, a=1.0, n=3):
    """cartoon stink lines (wavy green) rising"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        xx = (j - (n - 1) / 2) * 70; ph = (t * 0.8 + j * 0.33) % 1.0
        c.set_source_rgba(*STINK, a * math.sin(math.pi * ph))
        c.move_to(xx, -ph * 120)
        for q in range(1, 9): c.line_to(xx + 18 * math.sin(t * 5 + q * 0.9 + j), -ph * 120 - q * 22)
        c.stroke()
    c.restore()


def stink_cloud(c, x, y, s, t, a=1.0):
    if a <= 0: return
    cloud(c, x, y + 6 * math.sin(t * 2), s, col=STINK, a=0.75 * a)
    stink(c, x, y - 60 * s, s * 0.9, t, a)


def listing_card(c, label, body, t, x, y, w=840, good=True, size=62):
    """vacation-rental style card: LISTING (green tick) vs REALITY (red)"""
    if t <= 0: return
    k = eout(t / 0.25); h = 220
    c.save(); c.translate(x, y); c.scale(lerp(0.8, 1, k), lerp(0.8, 1, k)); c.translate(-w / 2, -h / 2)
    c.set_source_rgba(0, 0, 0, 0.4 * k); rrect(c, 10, 14, w, h, 28); c.fill()
    c.set_source_rgba(1, 1, 1, 0.97 * k); rrect(c, 0, 0, w, h, 28); c.fill()
    col = GREENB if good else RED
    c.set_source_rgba(*col, k); rrect(c, 0, 0, w, 74, 28); c.fill(); c.rectangle(0, 40, w, 34); c.fill()
    text(c, label, 40, 54, 44, col=WHITE, align="left", alpha=k)
    c.set_source_rgba(1, 1, 1, k); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if good: c.move_to(w - 90, 36); c.line_to(w - 70, 56); c.line_to(w - 36, 18); c.stroke()
    else: c.move_to(w - 82, 18); c.line_to(w - 46, 54); c.move_to(w - 46, 18); c.line_to(w - 82, 54); c.stroke()
    tw = text_w(c, body, size); sz = size * min(1, (w - 60) / tw)
    text(c, body, w / 2, 165, sz, col=INK, alpha=k)
    c.restore()


def suitcase(c, x, y, s, t):
    c.save(); c.translate(x, y); c.rotate(0.06 * math.sin(t * 6)); c.scale(s, s)
    c.set_source_rgb(*hexc("6B3FA0")); c.set_line_width(18); c.arc(0, -150, 60, math.pi, 2 * math.pi); c.stroke()
    c.set_source_rgb(*PINK); rrect(c, -200, -150, 400, 280, 34); c.fill()
    c.set_source_rgb(*YELLOW); c.rectangle(-200, -40, 400, 30); c.fill()
    c.set_source_rgb(*INK); c.arc(-140, 140, 22, 0, 2 * math.pi); c.fill(); c.arc(140, 140, 22, 0, 2 * math.pi); c.fill()
    c.restore()


def spray_can(c, x, y, s, t, k=0.0):
    """air freshener can; k>0: eggs burst out of the nozzle"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*CYAN); rrect(c, -90, -120, 180, 330, 30); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -70, -20, 140, 130, 16); c.fill()
    text(c, "FRESH", 0, 38, 38, col=PURPLE); text(c, "AIR", 0, 88, 38, col=PURPLE)
    c.set_source_rgb(0.8, 0.8, 0.85); rrect(c, -50, -175, 100, 60, 12); c.fill()
    c.set_source_rgb(*INK); c.rectangle(40, -160, 30, 18); c.fill()
    c.restore()
    if k > 0:
        nx, ny = x + 75 * s, y - 150 * s
        c.set_source_rgba(*STINK, 0.3 * min(1, k * 2)); c.arc(760, 830, 300 * min(1, k), 0, 2 * math.pi); c.fill()
        for j, (tx, ty) in enumerate(((720, 640), (880, 820), (650, 980), (900, 1060), (760, 820))):
            kk = eout((k - j * 0.12) / 0.45)
            if kk <= 0: continue
            egg(c, lerp(nx, tx, kk), lerp(ny, ty, kk) - 120 * math.sin(math.pi * kk), 0.8 * min(1, kk * 2), t)


def tilt_axis(c, cx, cy, r, t, k):
    """dashed spin axis tipped ~98 degrees + arc with the angle"""
    if k <= 0: return
    ang = lerp(0, math.radians(97.77), eout(k))
    c.save(); c.set_dash([22, 14]); c.set_line_width(8); c.set_source_rgba(*YELLOW, 1)
    dx, dy = math.sin(ang) * r * 1.5, -math.cos(ang) * r * 1.5
    c.move_to(cx - dx, cy - dy); c.line_to(cx + dx, cy + dy); c.stroke(); c.set_dash([])
    c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(5); c.move_to(cx, cy - r * 1.5); c.line_to(cx, cy + r * 1.5); c.stroke()
    c.set_source_rgba(*PINK, 1); c.set_line_width(10); c.arc(cx, cy, r * 0.55, -math.pi / 2, -math.pi / 2 + ang); c.stroke()
    c.restore()


def sideways_room(c, t, k):
    """a hotel room rotated 90 degrees: the bed is stuck to the wall"""
    if k <= 0: return
    panel(c, 120, 480, 840, 760, k + 0.3, col=hexc("F6E9D7"), a=0.98, edge=YELLOW)
    c.save(); rrect(c, 120, 480, 840, 760, 26); c.clip()
    c.translate(W / 2, 860); c.rotate(-math.pi / 2 * eout(k / 0.6) + 0.03 * math.sin(t * 3))
    c.set_source_rgb(*hexc("B07A4F")); c.rectangle(-460, 230, 920, 200); c.fill()          # floor (now a wall)
    c.set_source_rgb(*hexc("8C5A8E")); rrect(c, -260, 60, 420, 120, 20); c.fill()          # bed base
    c.set_source_rgb(1, 1, 1); rrect(c, -250, 20, 400, 70, 24); c.fill()                   # mattress
    c.set_source_rgb(*PINK); rrect(c, -40, 10, 190, 110, 24); c.fill()                      # blanket
    c.set_source_rgb(*hexc("FFF4C2")); rrect(c, -240, -10, 100, 50, 20); c.fill()          # pillow
    c.set_source_rgb(*hexc("6B3FA0")); c.rectangle(-290, -40, 30, 220); c.fill()           # headboard
    c.set_source_rgb(*hexc("4A2D7A")); c.rectangle(230, 40, 120, 150); c.fill()            # nightstand
    c.set_source_rgb(*YELLOW); c.move_to(250, 40); c.line_to(330, 40); c.line_to(310, -20); c.line_to(270, -20); c.close_path(); c.fill()
    c.restore()


def snow(c, t, region=(120, 480, 840, 760), n=40, a=1.0):
    x0, y0, w, h = region; r = np.random.default_rng(9)
    c.set_source_rgba(1, 1, 1, 0.9 * a)
    for j in range(n):
        x = x0 + (r.random() * w + 30 * math.sin(t + j)) % w; y = y0 + (r.random() * h + t * (60 + 60 * r.random())) % h
        c.arc(x, y, 4 + 5 * r.random(), 0, 2 * math.pi); c.fill()


def lease_doc(c, t, k):
    if k <= 0: return
    c.save(); c.translate(W / 2, 860); c.rotate(-0.04); s = back(k / 0.35); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, -330, -380, 680, 780, 20); c.fill()
    c.set_source_rgb(1, 0.99, 0.95); rrect(c, -340, -390, 680, 780, 20); c.fill()
    text(c, "RENTAL LEASE", 0, -290, 64, col=INK)
    text(c, "Tenant: you", -280, -190, 40, col=(0.35, 0.35, 0.45), align="left")
    text(c, "Property: Uranus", -280, -130, 40, col=(0.35, 0.35, 0.45), align="left")
    c.set_source_rgb(0.8, 0.8, 0.86)
    for j in range(5): c.rectangle(-280, -60 + j * 50, 560 - (j % 2) * 140, 14); c.fill()
    text(c, "Term: 21 YEARS", 0, 250, 62, col=RED)
    c.set_source_rgb(*INK); c.set_line_width(4); c.move_to(-200, 330); c.line_to(200, 330); c.stroke()
    c.restore()


def bubble_text(c, s, x, y, t, size=60, col=WHITE, bg=INK):
    if t <= 0: return
    k = back(t / 0.3); w = text_w(c, s, size) + 70; h = size * 1.7
    c.save(); c.translate(x, y); c.scale(k, k)
    c.set_source_rgba(*bg, 0.92); rrect(c, -w / 2, -h / 2, w, h, h / 2); c.fill()
    c.move_to(-30, h / 2 - 4); c.line_to(-60, h / 2 + 40); c.line_to(10, h / 2 - 4); c.close_path(); c.fill()
    text(c, s, 0, size * 0.36, size, col=col); c.restore()


def uranus_panel(c, t, y=330, h=1000, edge=CYAN, zoom=0.02):
    photo_panel(c, "uranus.png", t, x=60, y=y, w=960, h=h, zoom=zoom, edge=edge)


def hook_frame(c, t):
    background(c, t)
    uranus_panel(c, t)


# ================= 005: Planet Reviews — "Weather Report": Io =================
LAVA = hexc("FF6A1A"); LAVA2 = hexc("FFC93C"); ROCK = hexc("5A3A2E"); TVBLUE = hexc("1E4FD8")


def screen_img(c, name, x, y, k, a=1.0):
    """paint an image on black with SCREEN blending (black = transparent)"""
    S = _img(name); c.save(); c.translate(x, y); c.scale(k, k)
    c.set_operator(cairo.OPERATOR_SCREEN); c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint_with_alpha(a); c.restore()


def io_disc(c, cx, cy, r, t, sx=1.0, sy=1.0, glow=1.0):
    """REAL Galileo image of Io (io.png: disc r=470 centred in 1000x1000), optional squash sx/sy"""
    S = _img("io.png"); k = r / 470.0
    g = cairo.RadialGradient(cx, cy, r * 0.95, cx, cy, r * 1.35); g.add_color_stop_rgba(0, *LAVA, 0.38 * glow); g.add_color_stop_rgba(1, *LAVA, 0)
    c.set_source(g); c.arc(cx, cy, r * 1.36, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(cx, cy); c.scale(sx, sy); c.arc(0, 0, max(1, r), 0, 2 * math.pi); c.clip()
    c.rotate(0.02 * t); c.scale(k, k); c.translate(-500, -500)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()


def flame(c, x, y, s, t, a=1.0):
    """cartoon flame icon (no emoji: Poppins can't draw them)"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s * (1 + 0.06 * math.sin(t * 12 + x)))
    for col, k in ((LAVA, 1.0), (LAVA2, 0.62), ((1, 0.97, 0.85), 0.3)):
        c.set_source_rgba(*col, a); c.move_to(0, -60 * k - 10)
        c.curve_to(30 * k, -25 * k, 42 * k, 10 * k, 0, 40 * k); c.curve_to(-42 * k, 10 * k, -30 * k, -25 * k, 0, -60 * k - 10); c.fill()
    c.restore()


def lava_rain(c, t, region=(80, 380, 920, 900), n=34, a=1.0, seed=7):
    x0, y0, w, h = region; r = np.random.default_rng(seed)
    for j in range(n):
        x = x0 + r.random() * w; y = y0 + (r.random() * h + t * (500 + 400 * r.random())) % h
        c.set_source_rgba(*LAVA, 0.95 * a); c.save(); c.translate(x, y); c.scale(1, 1.5); c.arc(0, 0, 9 + 6 * r.random(), 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(*LAVA2, 0.9 * a); c.arc(x - 3, y - 4, 4, 0, 2 * math.pi); c.fill()


def weather_bar(c, t, y=292):
    """TV lower-third style 'LIVE · IO WEATHER CENTER' bar under the ORBIT GOSSIP badge"""
    if t <= 0: return
    k = eout(t / 0.3); w = 760; x = W / 2 - w / 2 + (1 - k) * -300
    c.set_source_rgba(0, 0, 0, 0.35 * k); rrect(c, x + 6, y + 8, w, 72, 14); c.fill()
    c.set_source_rgba(*TVBLUE, 0.95 * k); rrect(c, x, y, w, 72, 14); c.fill()
    c.set_source_rgba(*RED, k); rrect(c, x, y, 170, 72, 14); c.fill(); c.rectangle(x + 150, y, 20, 72); c.fill()
    blink = 0.5 + 0.5 * math.sin(t * 6)
    c.set_source_rgba(1, 1, 1, k * blink); c.arc(x + 36, y + 36, 11, 0, 2 * math.pi); c.fill()
    text(c, "LIVE", x + 100, y + 51, 40, col=WHITE, alpha=k)
    text(c, "IO WEATHER CENTER", x + 170 + (w - 170) / 2, y + 51, 40, col=WHITE, alpha=k)


def volcano(c, x, y, s, t, k=1.0, erupt=0.0, seed=0):
    """little volcano icon for the weather map; erupt>0 = lava fountain"""
    if k <= 0: return
    sc = s * back(k)
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgba(0, 0, 0, 0.35); c.move_to(-46, 6); c.line_to(48, 6); c.line_to(6, -48); c.close_path(); c.fill()
    c.set_source_rgb(*ROCK); c.move_to(-44, 0); c.line_to(44, 0); c.line_to(12, -50); c.line_to(-12, -50); c.close_path(); c.fill()
    c.set_source_rgb(*LAVA); c.move_to(-12, -50); c.line_to(12, -50); c.line_to(18, -40); c.line_to(6, -30); c.line_to(0, -42); c.line_to(-8, -28); c.line_to(-18, -40); c.close_path(); c.fill()
    c.restore()
    if erupt > 0:
        rr = np.random.default_rng(seed)
        for j in range(14):
            ph = (t * (0.9 + 0.5 * rr.random()) + rr.random()) % 1.0; vx = (rr.random() - 0.5) * 180; vy = 420 + 260 * rr.random()
            px = x + vx * ph * s; py = y - 50 * sc - (vy * ph - 520 * ph * ph) * s * erupt
            c.set_source_rgba(*(LAVA if j % 2 else LAVA2), 0.95 * (1 - ph * 0.6)); c.arc(px, py, (7 + 6 * rr.random()) * s, 0, 2 * math.pi); c.fill()


def umbrella(c, x, y, s, t, ang=0.0, burn=0.0):
    """pink umbrella; burn 0..1 = scorched holes + smoke"""
    c.save(); c.translate(x, y); c.rotate(ang + 0.05 * math.sin(t * 3)); c.scale(s, s)
    c.set_source_rgb(*INK); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, -150); c.line_to(0, 170); c.stroke(); c.arc(-30, 170, 30, 0, math.pi); c.stroke()
    c.set_source_rgb(*PINK); c.move_to(-230, -40); c.curve_to(-200, -260, 200, -260, 230, -40)
    c.close_path(); c.fill()
    c.set_source_rgb(*YELLOW); c.set_line_width(6)
    for xx in (-115, 0, 115): c.move_to(0, -205); c.curve_to(xx * 0.6, -170, xx, -90, xx, -45); c.stroke()
    if burn > 0:
        rr = np.random.default_rng(3)
        for j in range(7):
            kk = ease((burn - j * 0.1) / 0.3)
            if kk <= 0: continue
            hx = -170 + rr.random() * 340; hy = -170 + rr.random() * 110; hr = (16 + 18 * rr.random()) * kk
            c.set_source_rgb(0.12, 0.06, 0.04); c.arc(hx, hy, hr * 1.35, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*SPACE); c.arc(hx, hy, hr, 0, 2 * math.pi); c.fill()
    c.restore()
    if burn > 0.3:
        for j in range(5):
            ph = (t * 0.7 + j * 0.2) % 1.0
            c.set_source_rgba(0.6, 0.6, 0.65, 0.45 * (1 - ph)); c.arc(x - 80 + j * 40 + 30 * math.sin(t + j), y - 220 * s - ph * 260, 26 + 40 * ph, 0, 2 * math.pi); c.fill()


def forecast_board(c, t, y=560):
    """five-day forecast tiles: every day = LAVA"""
    days = ["MON", "TUE", "WED", "THU", "FRI"]
    for j, d_ in enumerate(days):
        k = eout((t - j * 0.12) / 0.3)
        if k <= 0: continue
        x = 80 + j * 188; yy = y + (1 - k) * 80
        c.set_source_rgba(0, 0, 0, 0.35 * k); rrect(c, x + 6, yy + 8, 170, 330, 20); c.fill()
        c.set_source_rgba(*TVBLUE, 0.95 * k); rrect(c, x, yy, 170, 330, 20); c.fill()
        c.set_source_rgba(*YELLOW, k); c.set_line_width(4); rrect(c, x, yy, 170, 330, 20); c.stroke()
        text(c, d_, x + 85, yy + 58, 40, col=WHITE, alpha=k)
        flame(c, x + 85, yy + 160, 0.95, t + j, a=k)
        text(c, "LAVA", x + 85, yy + 290, 40, col=LAVA2, alpha=k)


def floor_waves(c, t, amp=1.0):
    """checkered floor heaving up and down like a tide + a chair surfing it"""
    def fy(x): return 1060 + amp * 70 * math.sin(x / 150 - t * 2.4)
    c.save(); rrect(c, 60, 640, 960, 700, 34); c.clip()
    c.set_source_rgb(*hexc("2A1C55")); c.paint()
    c.set_source_rgba(1, 1, 1, 0.08); 
    for j in range(8): c.rectangle(60, 640 + j * 50, 960, 2); c.fill()
    for row in range(6):
        for col in range(13):
            x0 = 60 + col * 80; x1 = x0 + 80
            y0 = fy(x0) + row * 55; y1 = fy(x1) + row * 55
            c.move_to(x0, y0); c.line_to(x1, y1); c.line_to(x1, y1 + 55); c.line_to(x0, y0 + 55); c.close_path()
            c.set_source_rgb(*((0.95, 0.92, 0.86) if (row + col) % 2 == 0 else hexc("C24B8F"))); c.fill()
    cx = 540; cy = fy(cx); sl = math.atan2(fy(cx + 40) - fy(cx - 40), 80)
    c.save(); c.translate(cx, cy); c.rotate(sl)
    c.set_source_rgb(*YELLOW); c.rectangle(-70, -120, 140, 22); c.fill(); c.rectangle(-70, -260, 22, 160); c.fill()
    c.set_line_width(16); c.set_source_rgb(*YELLOW); c.move_to(-60, -98); c.line_to(-60, 0); c.move_to(60, -98); c.line_to(60, 0); c.stroke()
    c.restore(); c.restore()
    c.set_source_rgb(*PINK); c.set_line_width(6); rrect(c, 60, 640, 960, 700, 34); c.stroke()


def fire_truck(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.3); c.rectangle(-300, 120, 600, 20); c.fill()
    c.set_source_rgb(*RED); rrect(c, -300, -60, 420, 180, 16); c.fill(); rrect(c, 120, -130, 180, 250, 22); c.fill()
    c.set_source_rgb(0.75, 0.9, 1); rrect(c, 160, -100, 110, 90, 12); c.fill()
    c.set_source_rgb(0.85, 0.85, 0.9); c.set_line_width(10)
    c.move_to(-280, -90); c.line_to(100, -90); c.move_to(-280, -60); c.line_to(100, -60)
    for j in range(8): c.move_to(-270 + j * 50, -90); c.line_to(-270 + j * 50, -60)
    c.stroke()
    c.set_source_rgb(*YELLOW); c.rectangle(-300, 30, 600, 18); c.fill()
    bl = 0.5 + 0.5 * math.sin(t * 14)
    c.set_source_rgba(0.3, 0.6, 1, bl); c.arc(200, -140, 18, 0, 2 * math.pi); c.fill()
    for wx in (-200, 200):
        c.set_source_rgb(*INK); c.arc(wx, 120, 52, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.8, 0.8, 0.85); c.arc(wx, 120, 22, 0, 2 * math.pi); c.fill()
    c.restore()


def bathtub(c, x, y, s, t):
    """generic drawn ringed planet floating in a bathtub (teaser)"""
    c.save(); c.translate(x, y); c.scale(s, s)
    bob = 10 * math.sin(t * 2.2)
    c.save(); c.translate(0, -70 + bob); c.rotate(-0.25)
    c.set_source_rgb(*hexc("E8C98A")); c.save(); c.scale(1, 0.32); c.arc(0, 0, 230, math.pi, 2 * math.pi); c.restore(); c.set_line_width(18); c.stroke()
    g = cairo.RadialGradient(-40, -40, 10, 0, 0, 130); g.add_color_stop_rgb(0, *hexc("FFF1C9")); g.add_color_stop_rgb(1, *hexc("D9A65A"))
    c.set_source(g); c.arc(0, 0, 130, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(14)
    for k_ in (-60, 0, 55): c.move_to(-125, k_); c.curve_to(-40, k_ - 15, 40, k_ + 15, 125, k_); c.stroke()
    c.set_source_rgb(*hexc("E8C98A")); c.save(); c.scale(1, 0.32); c.arc(0, 0, 230, 0, math.pi); c.restore(); c.set_line_width(18); c.stroke()
    c.restore()
    c.set_source_rgba(*CYAN, 0.85); c.rectangle(-330, -20, 660, 40); c.fill()
    for j in range(9):
        ph = (t * 0.6 + j * 0.11) % 1.0
        c.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); c.arc(-280 + j * 70, -20 - ph * 160, 10 + 10 * (j % 3), 0, 2 * math.pi); c.set_line_width(4); c.stroke()
    c.set_source_rgb(1, 1, 1); c.move_to(-360, -30); c.line_to(360, -30); c.curve_to(350, 160, 260, 200, 0, 200); c.curve_to(-260, 200, -350, 160, -360, -30); c.fill()
    c.set_source_rgb(*YELLOW); c.rectangle(-260, 190, 30, 60); c.fill(); c.rectangle(230, 190, 30, 60); c.fill()
    c.restore()



# ================= 006: Planet Reviews — Shopping Edition — Saturn (it could float in a bathtub) =================
SKIN = hexc("FFD23F"); DUCKO = hexc("FF8A1F"); WATER = hexc("4FC3F7"); SHOPRED = hexc("E0303A")
SAT_AR = 700 / 1660


def sat(c, cx, cy, w, t, a=1.0, rot=-0.0, bob=0.0):
    """REAL Cassini image of Saturn (PIA11141, NASA/JPL/Space Science Institute), black sky keyed out"""
    if a <= 0 or w <= 1: return
    S = _img("saturn_cut.png"); k = w / S.get_width()
    c.save(); c.translate(cx, cy + bob * math.sin(t * 2.2)); c.rotate(rot + 0.02 * math.sin(t * 0.8)); c.scale(k, k)
    c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def tub_back(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("DDE6F2")); c.save(); c.scale(1, 0.18); c.arc(0, 0, 380, math.pi, 2 * math.pi); c.restore(); c.fill()
    c.restore()


def tub_front(c, x, y, s, t, water=1.0):
    """bathtub front + water line (draw tub_back, then the floating thing, then this)"""
    c.save(); c.translate(x, y); c.scale(s, s)
    if water > 0:
        c.set_source_rgba(*WATER, 0.55 * water); c.save(); c.scale(1, 0.18); c.arc(0, 0, 370, 0, 2 * math.pi); c.restore(); c.fill()
        for j in range(8):
            ph = (t * 0.6 + j * 0.13) % 1.0
            c.set_source_rgba(1, 1, 1, 0.85 * (1 - ph) * water); c.set_line_width(4)
            c.arc(-300 + j * 85, -10 - ph * 200, 9 + 9 * (j % 3), 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(1, 1, 1); c.move_to(-390, 0); c.line_to(390, 0); c.curve_to(380, 200, 280, 250, 0, 250)
    c.curve_to(-280, 250, -380, 200, -390, 0); c.fill()
    c.set_source_rgb(*hexc("C9D6E8")); c.set_line_width(8); c.move_to(-390, 0); c.line_to(390, 0); c.stroke()
    c.set_source_rgb(*hexc("BFC8D6")); c.rectangle(-300, 0, 600, 0); c.fill()
    c.set_source_rgb(*YELLOW); rrect(c, -290, 235, 40, 70, 10); c.fill(); rrect(c, 250, 235, 40, 70, 10); c.fill()
    c.set_source_rgb(*hexc("B8C2D0")); c.set_line_width(14); c.move_to(330, -10); c.line_to(330, -130); c.curve_to(330, -190, 260, -190, 250, -150); c.stroke()
    c.restore()


def shop_bar(c, t, y=292, label="ORBIT SHOPPING NETWORK"):
    if t <= 0: return
    k = eout(t / 0.3); w = 860; x = W / 2 - w / 2 + (1 - k) * -300
    c.set_source_rgba(0, 0, 0, 0.35 * k); rrect(c, x + 6, y + 8, w, 72, 14); c.fill()
    c.set_source_rgba(*PURPLE, 0.96 * k); rrect(c, x, y, w, 72, 14); c.fill()
    c.set_source_rgba(*SHOPRED, k); rrect(c, x, y, 170, 72, 14); c.fill(); c.rectangle(x + 150, y, 20, 72); c.fill()
    blink = 0.5 + 0.5 * math.sin(t * 6)
    c.set_source_rgba(1, 1, 1, k * blink); c.arc(x + 36, y + 36, 11, 0, 2 * math.pi); c.fill()
    text(c, "LIVE", x + 100, y + 51, 40, col=WHITE, alpha=k)
    text(c, label, x + 170 + (w - 170) / 2, y + 51, 38, col=YELLOW, alpha=k)


def price_tag(c, s, x, y, size, t, ang=-0.12, bg=YELLOW, fg=INK, sub=None):
    """price tag (hole + string) that swings in"""
    if t <= 0: return
    k = back(t / 0.3); w = text_w(c, s, size) + 110; h = size * 1.7 + (size * 0.7 if sub else 0)
    c.save(); c.translate(x, y); c.rotate(ang + 0.06 * math.sin(t * 3) * math.exp(-t)); c.scale(k, k)
    c.set_source_rgba(0, 0, 0, 0.4); c.move_to(-w / 2 + 12, -h / 2 + 14); c.line_to(w / 2 + 12, -h / 2 + 14); c.line_to(w / 2 + 12, h / 2 + 14)
    c.line_to(-w / 2 + 12, h / 2 + 14); c.line_to(-w / 2 - 50 + 12, 14); c.close_path(); c.fill()
    c.set_source_rgb(*bg); c.move_to(-w / 2, -h / 2); c.line_to(w / 2, -h / 2); c.line_to(w / 2, h / 2); c.line_to(-w / 2, h / 2); c.line_to(-w / 2 - 50, 0); c.close_path(); c.fill_preserve()
    c.set_source_rgb(*PINK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*INK); c.arc(-w / 2 - 10, 0, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(4); c.move_to(-w / 2 - 10, 0); c.curve_to(-w / 2 - 80, -40, -w / 2 - 90, -110, -w / 2 - 140, -130); c.stroke()
    yy = size * 0.36 - (size * 0.35 if sub else 0)
    text(c, s, 10, yy, size, col=fg)
    if sub: text(c, sub, 10, yy + size * 0.95, size * 0.5, col=PINK)
    c.restore()


def duck(c, x, y, s, t, a=1.0):
    """cartoon rubber duck"""
    if a <= 0: return
    c.save(); c.translate(x, y + 8 * math.sin(t * 2.4)); c.scale(s, s); c.rotate(0.05 * math.sin(t * 2))
    c.set_source_rgba(*SKIN, a)
    c.save(); c.scale(1.5, 0.9); c.arc(0, 40, 80, 0, 2 * math.pi); c.restore(); c.fill()
    c.arc(-55, -50, 62, 0, 2 * math.pi); c.fill()
    c.move_to(80, 0); c.curve_to(160, -40, 150, 40, 110, 60); c.close_path(); c.fill()
    c.set_source_rgba(*DUCKO, a); c.move_to(-110, -55); c.curve_to(-170, -60, -175, -30, -112, -30); c.close_path(); c.fill()
    c.set_source_rgba(*INK, a); c.arc(-70, -68, 10, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.arc(-73, -72, 3.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc("E8B82E"), a); c.set_line_width(6); c.move_to(-10, 30); c.curve_to(30, 60, 70, 50, 90, 20); c.stroke()
    c.restore()


def earth(c, x, y, r, a=1.0):
    """simple drawn Earth icon (not a real image)"""
    if r <= 0.5 or a <= 0: return
    c.set_source_rgba(*hexc("2B7BE4"), a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip(); c.set_source_rgba(*hexc("37C26A"), a)
    for dx, dy, rr in ((-0.35, -0.25, 0.38), (0.3, 0.2, 0.32), (0.1, -0.5, 0.2), (-0.2, 0.55, 0.22)):
        c.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi); c.fill()
    c.restore(); c.set_source_rgba(1, 1, 1, 0.8 * a); c.set_line_width(max(1, r * 0.08)); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()


def pancake(c, cx, cy, s, t, k=1.0):
    """giant flat pancake = Saturn's ring (with syrup + butter)"""
    if k <= 0: return
    c.save(); c.translate(cx, cy); c.scale(s * back(k), s * back(k)); c.rotate(-0.12)
    for j, col in enumerate((hexc("8A4B16"), hexc("C9822E"), hexc("E8B061"))):
        c.set_source_rgb(*col); c.save(); c.translate(0, 18 - j * 9); c.scale(1, 0.2); c.arc(0, 0, 430, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(*hexc("7A3A0A"), 0.85); c.save(); c.translate(-40, -14); c.scale(1, 0.16); c.arc(0, 0, 250, 0, 2 * math.pi); c.restore(); c.fill()
    for dx in (-200, -60, 120, 260):
        dl = 30 + 25 * math.sin(t * 2 + dx)
        c.set_source_rgba(*hexc("7A3A0A"), 0.9); rrect(c, dx, 20, 22, 30 + dl, 11); c.fill()
    c.set_source_rgb(*hexc("FFE680")); rrect(c, -70, -70, 140, 60, 12); c.fill()
    c.set_source_rgb(*hexc("FFF4B8")); rrect(c, -70, -70, 140, 20, 10); c.fill()
    c.restore()


def suitcase2(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.06 * math.sin(t * 3))
    c.set_source_rgb(*PINK); rrect(c, -120, -80, 240, 170, 24); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(14); c.move_to(-45, -80); c.line_to(-45, -120); c.line_to(45, -120); c.line_to(45, -80); c.stroke()
    c.set_source_rgb(*YELLOW); c.rectangle(-120, -10, 240, 22); c.fill()
    c.set_source_rgb(*INK); c.arc(-80, 100, 16, 0, 2 * math.pi); c.fill(); c.arc(80, 100, 16, 0, 2 * math.pi); c.fill()
    c.restore()


def countdown(c, x, y, t, k=1.0):
    """'OFFER ENDS IN' flip clock"""
    if k <= 0: return
    a = ease(k)
    c.set_source_rgba(0, 0, 0, 0.4 * a); rrect(c, x - 400 + 8, y - 110 + 10, 800, 230, 26); c.fill()
    c.set_source_rgba(*INK, 0.95 * a); rrect(c, x - 400, y - 110, 800, 230, 26); c.fill()
    c.set_source_rgba(*SHOPRED, a); c.set_line_width(6); rrect(c, x - 400, y - 110, 800, 230, 26); c.stroke()
    text(c, "OFFER ENDS IN", x, y - 50, 44, col=YELLOW, alpha=a)
    text(c, "300,000,000 YRS", x, y + 70, 86, col=WHITE, alpha=a, stroke=6)


def cart(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("D0D6E2")); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(-260, -170); c.line_to(-200, -170); c.line_to(-150, 80); c.line_to(200, 80); c.stroke()
    c.move_to(-190, -120); c.line_to(250, -120); c.line_to(210, 30); c.line_to(-160, 30); c.close_path(); c.stroke()
    for j in range(1, 6): xx = -190 + j * 75; c.move_to(xx, -120); c.line_to(xx - 8, 30); c.stroke()
    c.set_source_rgb(*INK); c.arc(-110, 120, 26, 0, 2 * math.pi); c.fill(); c.arc(170, 120, 26, 0, 2 * math.pi); c.fill()
    c.restore()


def hook_frame(c, t):
    background(c, t)
    photo_panel(c, "saturn_eq.png", t, x=60, y=400, w=960, h=760, zoom=0.025, fy=0.5, edge=YELLOW)
    shop_bar(c, t + 0.6, y=300)


# ---------------- scenes (one per ORIGINAL line index) ----------------
def s0(c, t, d):   # F This planet could float in your bathtub. And it's on sale!
    hook_frame(c, t)
    TF = wt(0, "float", 0.82); TB = wt(0, "bathtub", 1.47); TS = wt(0, "sale", 2.93)
    sticker(c, "IT FLOATS?!", W / 2, 500, 110, t + 0.4, bg=PINK, ang=-0.05)
    if t > TB - 0.15:
        k = eout((t - TB + 0.15) / 0.4); yy = lerp(1500, 1050, k)
        tub_back(c, W / 2, yy, 0.95); duck(c, 260, yy - 40, 0.55 * k, t); tub_front(c, W / 2, yy, 0.95, t)
        text(c, "YOUR BATHTUB", W / 2, yy + 150, 50, col=INK, alpha=k)
    if t > TS - 0.1: price_tag(c, "ON SALE!", 790, 820, 86, t - TS + 0.1, ang=0.1)
    tag(c, "Image: NASA/JPL/Space Science Institute (Cassini)", t - 0.8, y=1360, x=90)


def s1(c, t, d):   # M Sold! Quick question... how big is my tub?
    background(c, t)
    TS = wt(1, "sold", 0.42); TQ = wt(1, "quick", 0.68); TH = wt(1, "how", 2.49); TT = wt(1, "tub", 3.2)
    sat(c, W / 2, 760, 980, t, bob=8)
    if t > TS - 0.1: stamp(c, "SOLD!", W / 2, 520, t - TS + 0.1, col=SHOPRED, size=150, ang=-0.12)
    if t > TH - 0.1:
        k = back((t - TH + 0.1) / 0.35)
        tub_back(c, W / 2, 1130, 0.16 * k); tub_front(c, W / 2, 1130, 0.16 * k, t)
        arrow(c, 760, 1180, 590, 1145, col=YELLOW, w=10, k=ease((t - TH) / 0.3))
        text(c, "MY TUB", 840, 1205, 52, col=YELLOW, stroke=8, alpha=ease((t - TH) / 0.3))
    if t > TT - 0.1: sticker(c, "HOW BIG IS MY TUB?", W / 2, 1290, 76, t - TT + 0.1, bg=PINK, ang=0.03)


def s2(c, t, d):   # F [laughs] It's Planet Reviews, shopping edition! Today: Saturn, the biggest bath toy.
    background(c, t)
    TP = wt(2, "planet", 1.14); TSH = wt(2, "shopping", 2.36); TT = wt(2, "today", 3.55); TSA = wt(2, "saturn", 4.26); TB = wt(2, "biggest", 5.16)
    shop_bar(c, t - TSH + 0.2, y=300)
    if t < TT - 0.1:
        sticker(c, "HA!", W / 2, 760, 140, t + 0.1, bg=YELLOW, fg=INK, outline=PINK, ang=-0.08) if t < TP - 0.1 else None
        if t > TP - 0.1: series_banner(c, t - TP + 0.1, y=700)
        if t > TSH - 0.1: sticker(c, "SHOPPING EDITION", W / 2, 880, 92, t - TSH + 0.1, bg=PINK, ang=0.03)
        if t > TSH: cart(c, W / 2, 1150, 0.9 * back((t - TSH) / 0.4), t)
    else:
        tt = t - TT + 0.1
        # product display: spotlight + turntable
        k = ease(tt / 0.3)
        g = cairo.RadialGradient(W / 2, 820, 50, W / 2, 820, 560); g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.28 * k); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
        c.set_source(g); c.arc(W / 2, 820, 560, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*PINK, k); c.save(); c.translate(W / 2, 1110); c.scale(1, 0.18); c.arc(0, 0, 330, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(*PURPLE, k); c.rectangle(W / 2 - 330, 1110, 660, 60); c.fill()
        sat(c, W / 2, 830 - (1 - eout(tt / 0.4)) * 400, 940, t, a=k, bob=10)
        sticker(c, "TODAY'S DEAL", W / 2, 470, 90, tt, bg=SHOPRED, ang=-0.04)
        if t > TSA - 0.1: text(c, "SATURN", W / 2, 620, 96, col=YELLOW, stroke=12, alpha=ease((t - TSA + 0.1) / 0.25))
        if t > TB - 0.1: sticker(c, "BIGGEST BATH TOY EVER", W / 2, 1270, 78, t - TB + 0.1, bg=YELLOW, fg=INK, outline=PINK, ang=0.03)
        tag(c, "Image: NASA/JPL/Space Science Institute (Cassini)", tt - 0.3, y=1360, x=90)


def s3(c, t, d):   # F Saturn is less dense than water. Big enough tub? It floats!
    background(c, t)
    TL = wt(3, "less", 0.77); TW = wt(3, "water", 1.6); TB = wt(3, "big", 2.49); TF = wt(3, "floats", 3.68)
    if t < TB - 0.1:
        sticker(c, "LESS DENSE THAN WATER", W / 2, 440, 84, t - TL + 0.2, bg=CYAN, fg=INK, outline=PINK)
        # two glasses: water vs Saturn-stuff, Saturn's sits higher (lighter)
        for j, (lab, col, lvl) in enumerate((("WATER", WATER, 0.9), ("SATURN", hexc("E8C98A"), 0.62))):
            kk = back((t - j * 0.25) / 0.35)
            if kk <= 0: continue
            x = 330 + j * 420
            c.save(); c.translate(x, 900); c.scale(kk, kk)
            c.set_source_rgba(1, 1, 1, 0.25); rrect(c, -130, -230, 260, 420, 26); c.fill()
            c.set_source_rgb(*col); hh = 400 * lvl * (0.6 + 0.4 * ease(t / 0.8)); rrect(c, -120, 180 - hh, 240, hh, 20); c.fill()
            c.set_source_rgb(1, 1, 1); c.set_line_width(8); rrect(c, -130, -230, 260, 420, 26); c.stroke()
            c.restore()
            text(c, lab, x, 1180, 60, col=WHITE, stroke=8, alpha=ease(kk))
        if t > TW - 0.1: text(c, "LIGHTER", 750, 640, 56, col=YELLOW, stroke=8, alpha=ease((t - TW + 0.1) / 0.3))
    else:
        tt = t - TB + 0.1
        tub_back(c, W / 2, 1020, 1.25)
        if t < TF - 0.05: yy = lerp(200, 900, ease(tt / (TF - TB)))
        else: yy = 900 - 40 * math.exp(-(t - TF) * 3) * math.cos((t - TF) * 9)
        sat(c, W / 2, yy, 900, t)
        tub_front(c, W / 2, 1020, 1.25, t)
        sticker(c, "BIG ENOUGH TUB?", W / 2, 420, 92, tt, bg=PINK)
        if t > TF - 0.05:
            droplets(c, t, W / 2, 900, k=min(1, (t - TF) / 0.5), seed=6) if t - TF < 0.6 else None
            stamp(c, "IT FLOATS!", W / 2, 1210, t - TF + 0.05, col=PINK, size=110, ang=-0.05)
    tag(c, "Source: NASA Science (Saturn facts)", t - TL, y=1340 if t < TB else 1262, x=70)


def s4(c, t, d):   # M A rubber duck nine times wider than Earth?
    background(c, t)
    TR = wt(4, "rubber", 0.23); TN = wt(4, "nine", 0.95); TE = wt(4, "earth", 2.17)
    sticker(c, "A RUBBER DUCK?!", W / 2, 420, 100, t - TR + 0.15, bg=YELLOW, fg=INK, outline=PINK)
    sat(c, W / 2, 800, 1050, t)
    duck(c, 860, 610, 0.7 * back((t - TR) / 0.35), t)
    if t > TN - 0.1:
        r = 1050 * 665 / 1660 / 18.0   # globe = 665 of 1660 px in the cutout -> 9 Earths side by side
        for j in range(9):
            kk = back((t - TN + 0.1 - j * 0.07) / 0.25)
            earth(c, W / 2 + 5 - 4 * 2 * r + j * 2 * r, 795, r * kk)
        sticker(c, "9x WIDER THAN EARTH", W / 2, 1240, 86, t - TN + 0.1, bg=PINK, ang=-0.03)
    tag(c, "Earth icons: drawn to scale (Saturn ~9x Earth's width, NASA)", t - TN, y=1330, x=70)


def s5(c, t, d):   # F But wait, there's more! Free rings! They stretch 175,000 miles... but they're about thirty feet thick.
    background(c, t)
    TM = wt(5, "more", 0.8); TF = wt(5, "free", 1.52); TS = wt(5, "stretch", 2.85); TH = wt(5, "hundred", 3.18); TB = wt(5, "but", 5.72); T30 = wt(5, "thirty", 6.3)
    if t < TS - 0.1:
        burst(c, "BUT WAIT,\nTHERE'S\nMORE!", W / 2, 760, 330, t + 0.1, size=86)
        if t > TF - 0.1: price_tag(c, "FREE RINGS!", W / 2 + 40, 1200, 92, t - TF + 0.1, ang=-0.06, sub="$0.00")
    elif t < TB - 0.1:
        tt = t - TS + 0.1
        photo_panel(c, "jewel.png", tt, x=60, y=430, w=960, h=760, zoom=0.02, edge=YELLOW)
        sticker(c, "FREE RINGS", W / 2, 360, 84, tt, bg=PINK, ang=-0.03)
        if t > TH - 0.1:
            k = ease((t - TH + 0.1) / 0.5)
            arrow(c, W / 2, 1230, lerp(W / 2, 950, k), 1230, col=YELLOW, w=12); arrow(c, W / 2, 1230, lerp(W / 2, 130, k), 1230, col=YELLOW, w=12)
            sticker(c, counter(t - TH + 0.1, 0, 175000, 0.8) + " MILES", W / 2, 1300, 80, t - TH + 0.1, bg=YELLOW, fg=INK, outline=PINK, ang=0.02)
        tag(c, "Image: NASA/JPL-Caltech/Space Science Institute (Cassini)", tt - 0.3, y=1370, x=70)
    else:
        tt = t - TB + 0.1
        photo_panel(c, "edge.png", tt, x=60, y=430, w=960, h=860, zoom=0.0, fx=0.5, fy=0.72, edge=CYAN)
        sticker(c, "...BUT HOW THICK?", W / 2, 360, 84, tt, bg=PINK, ang=-0.03)
        if t > T30 - 0.1:
            k = ease((t - T30 + 0.1) / 0.3)
            arrow(c, 860, 650, 680, 880, col=YELLOW, w=12, k=k)
            stamp(c, "~30 FT (10 m) THICK", W / 2, 1170, t - T30 + 0.1, col=YELLOW, size=80, ang=-0.05)
        tag(c, "Image: NASA/JPL/Space Science Institute · Source: NASA Science (Saturn facts)", tt - 0.3, y=1370, x=60)


def s6(c, t, d):   # M Thirty feet? That's not a ring, that's the world's biggest pancake!
    background(c, t)
    TR = wt(6, "ring", 2.22); TW = wt(6, "world's", 3.3); TP = wt(6, "pancake", 4.03)
    sticker(c, "30 FEET?!", W / 2, 420, 120, t + 0.1, bg=PINK, ang=-0.05)
    if t < TW - 0.1:
        sat(c, W / 2, 820, 960, t)
        if t > TR - 0.1: stamp(c, "NOT A RING", W / 2, 1200, t - TR + 0.1, col=SHOPRED, size=100, ang=0.06)
    else:
        tt = t - TW + 0.1
        pancake(c, W / 2, 860, 1.05, t, k=tt / 0.4)
        S = _img("saturn_cut.png")
        # Saturn's globe only (clip a circle out of the cutout) sitting in the middle of the pancake
        c.save(); c.arc(W / 2 + 2, 797, 138, 0, 2 * math.pi); c.clip(); sat(c, W / 2 - 4, 800, 700, t); c.restore()
        if t > TP - 0.1: sticker(c, "WORLD'S BIGGEST PANCAKE", W / 2, 1230, 76, t - TP + 0.1, bg=YELLOW, fg=INK, outline=PINK, ang=0.03)


def s7(c, t, d):   # F One catch... the rings are raining onto Saturn. NASA says they could vanish within 300 million years.
    background(c, t, dim=0.85)
    TC = wt(7, "catch", 0.31); TR = wt(7, "raining", 1.79); TN = wt(7, "nasa", 3.34); TV = wt(7, "vanish", 4.29); T3 = wt(7, "three", 5.07)
    sticker(c, "ONE CATCH...", W / 2, 400, 90, t - TC + 0.1, bg=INK, fg=YELLOW, outline=SHOPRED, ang=-0.03)
    photo_panel(c, "ringrain.png", t, x=60, y=500, w=960, h=700, zoom=0.03, fy=0.48, edge=CYAN)
    if t > TR - 0.1:
        k = ease((t - TR + 0.1) / 0.3)
        text(c, "RING RAIN", W / 2, 570, 64, col=CYAN, stroke=10, alpha=k)
        rain_down(c, 240, 640, 600, 520, t, col=(0.6, 0.9, 1.0), n=int(24 * k) + 1, seed=9)
    if t > T3 - 0.1: countdown(c, W / 2, 1250, t, k=(t - T3 + 0.1) / 0.3)
    elif t > TV - 0.1: stamp(c, "VANISH?!", W / 2, 1290, t - TV + 0.1, col=YELLOW, size=110)
    if t < T3 - 0.1: tag(c, "Concept art: NASA/JPL-Caltech/SSI/Univ. of Leicester · Source: NASA (2018)", t - 0.6, y=1235, x=70)


def s8(c, t, d):   # M The rings are leaving? So it really is a limited-time offer!
    background(c, t)
    TL = wt(8, "leaving", 0.63); TLI = wt(8, "limited-time", 2.47)
    sticker(c, "THE RINGS ARE LEAVING?", W / 2, 420, 84, t + 0.1, bg=PINK)
    sat(c, W / 2 - 60, 820, 820, t)
    if t > TL - 0.1: suitcase2(c, 850, 1010, 0.8 * back((t - TL + 0.1) / 0.35), t)
    if t > TLI - 0.1:
        bl = 0.75 + 0.25 * math.sin(t * 14)
        sticker(c, "LIMITED-TIME OFFER!", W / 2, 1230, 86, t - TLI + 0.1, bg=SHOPRED, fg=WHITE, outline=YELLOW, ang=-0.04)
        c.set_source_rgba(*SHOPRED, 0.25 * bl); c.set_line_width(14); rrect(c, 70, 320, 940, 1060, 34); c.stroke()


def s9(c, t, d):   # F Tomorrow on Planet Reviews: Mars, where sunsets are blue. Follow so you don't miss it!
    background(c, t)
    TP = wt(9, "planet", 0.63); TM = wt(9, "mars", 1.93); TB = wt(9, "blue", 3.72); TF = wt(9, "follow", 4.7)
    sticker(c, "TOMORROW", W / 2, 340, 104, t + 0.1, bg=PINK, ang=-0.05)
    series_banner(c, t - TP, y=480)
    if t > TM - 0.1:
        photo_panel(c, "mars.png", t - TM, x=90, y=600, w=900, h=600, zoom=0.02, fy=0.55, edge=CYAN, a=ease((t - TM + 0.1) / 0.3))
        text(c, "MARS", W / 2, 700, 80, col=WHITE, stroke=10, alpha=ease((t - TM + 0.1) / 0.3))
        tag(c, "Image: NASA/JPL-Caltech/MSSS/Texas A&M Univ. (Curiosity)", t - TM, y=1235, x=100)
    if t > TB - 0.1: sticker(c, "BLUE SUNSETS?!", W / 2, 1150, 86, t - TB + 0.1, bg=CYAN, fg=INK, outline=PINK, ang=0.03)
    if t > TF: sticker(c, "FOLLOW SO YOU DON'T MISS IT", W / 2, 1300, 62, t - TF, bg=YELLOW, fg=INK, outline=PINK)


def s10(c, t, d):  # M loop: Me? I'm still shopping for that bathtub.
    hook_frame(c, t)
    TS = wt(10, "still", 0.98); TB = wt(10, "bathtub", 2.06)
    sticker(c, "ME?", W / 2, 500, 110, t + 0.1, bg=PURPLE, outline=CYAN, ang=-0.04)
    if t > TS - 0.1: cart(c, 760, 1080, 0.75 * back((t - TS + 0.1) / 0.35), t)
    if t > TB - 0.15:
        sticker(c, "STILL SHOPPING FOR A TUB", W / 2, 1270, 74, t - TB + 0.15, bg=PINK, ang=0.03)


def s_end(c, t, d):
    background(c, t)
    end_card_logo(c, t, W / 2, 700, 250, LOGO)
    sticker(c, "FOLLOW", W / 2, 1060, 110, t - 0.4, ang=-0.04)
    if t > 0.7: text(c, "Tomorrow: Mars, where sunsets are blue", W / 2, 1200, 46, col=YELLOW, stroke=8, alpha=ease((t - 0.7) / 0.4))
    if t > 0.9: text(c, "@orbit.gossip · Planet Reviews", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - 0.9) / 0.4))


SCENES = {0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, NSC: s_end}
assert all(o in SCENES for o in ORDER), [o for o in ORDER if o not in SCENES]
NO_FLASH = ()


def frame(c, gt, surf):
    k = max(j for j in range(len(STARTS)) if STARTS[j] <= gt + 1e-9)
    t = gt - STARTS[k]; d = DURS[k]; i = ORDER[k]
    c.set_source_rgb(*SPACE); c.paint()
    c.save()
    if k > 0 and t < 0.25 and i not in NO_FLASH:
        z = 1 + 0.05 * (1 - eout(t / 0.25)); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    SCENES[i](c, t, d)
    c.restore()
    if k > 0 and i not in NO_FLASH: flash(c, t)
    badge_og(c, gt)
    if i in META:
        m = META[i]; captions(c, m["cap"], m["dur"], t, speaker=m.get("speaker"), words=m.get("words"))


def events():
    s = ST; ev = [("boom", 0.0), ("pop", 0.05), ("bubble", s[0] + wt(0, "bathtub", 1.47)), ("ding", s[0] + wt(0, "sale", 2.93))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("thunk", s[1] + wt(1, "sold", 0.42)), ("trombone", s[1] + wt(1, "tub", 3.2))]
    ev += [("ding", s[2] + wt(2, "planet", 1.14)), ("whoosh", s[2] + wt(2, "shopping", 2.36)), ("boom", s[2] + wt(2, "today", 3.55)), ("ding", s[2] + wt(2, "biggest", 5.16))]
    ev += [("ding", s[3] + 0.4), ("whoosh", s[3] + wt(3, "big", 2.49)), ("splash", s[3] + wt(3, "floats", 3.68))]
    ev += [("pop", s[4] + wt(4, "rubber", 0.23))] + [("tick", s[4] + wt(4, "nine", 0.95) + k * 0.07) for k in range(9)]
    ev += [("boom", s[5] + 0.1), ("ding", s[5] + wt(5, "free", 1.52)), ("whoosh", s[5] + wt(5, "stretch", 2.85)), ("thunk", s[5] + wt(5, "thirty", 6.3))]
    ev += [("scratch", s[6] + 0.1), ("thunk", s[6] + wt(6, "ring", 2.22)), ("trombone", s[6] + wt(6, "pancake", 4.03))]
    ev += [("hiss", s[7] + wt(7, "raining", 1.79)), ("clank", s[7] + wt(7, "three", 5.07))]
    ev += [("whoosh", s[8] + wt(8, "leaving", 0.63)), ("ding", s[8] + wt(8, "limited-time", 2.47))]
    ev += [("ding", s[9] + 0.1), ("whoosh", s[9] + wt(9, "mars", 1.93)), ("pop", s[9] + wt(9, "follow", 4.7))]
    ev += [("boom", s[10] + 0.05), ("trombone", s[10] + wt(10, "bathtub", 2.06)), ("pop", s[NSC] + 0.4)]
    return [e for e in ev if e[1] >= 0]


if __name__ == "__main__":
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    if sys.argv[1] == "stills":
        for x in sys.argv[3:]:
            frame(c, float(x), surf); surf.write_to_png(f"{sys.argv[2]}_{x}.png")
    else:
        json.dump({"total": TOTAL, "events": events(), "music_style": "default"}, open("events.json", "w"))
        a, b = (int(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, int(math.ceil(TOTAL * FPS)))
        out = sys.argv[4] if len(sys.argv) > 4 else "video.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for f in range(a, b):
            frame(c, f / FPS, surf); p.stdin.write(surf.get_data())
        p.stdin.close(); p.wait(); print("frames", a, b, "total", TOTAL)
