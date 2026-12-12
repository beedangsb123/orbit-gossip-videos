"""Orbit Gossip — WHAT IF? POV #1: "You jump into Jupiter" (1–2 min format test, Bidhan 2026-12-12: "do what if like POV… just try once").
Follows NASA's Galileo probe (7 Dec 1995): 106,000 mph entry, ~16,000 °C / 28,832 °F shock heat (≈3× the Sun's surface), parachute, ~2.4× Earth gravity at the
cloud tops, winds ~640 m/s, 58 min of data, transmitter lost ~112 mi down at 22.7 atm, later vaporized; no solid surface; liquid metallic hydrogen deeper down.
Images: Jupiter PIA22946 + clouds PIA21984 (NASA/JPL-Caltech/SwRI/MSSS/Kevin M. Gill, CC BY); Galileo probe descent art ARC-1989-AC89-0146-2 (NASA Ames);
Sun PIA26681 (NASA/SDO). Astronaut, tunnel, HUD, scale, radio, metal ocean, Earth dot = drawn. Helpers copied from render_016.py.
usage (work dir with meta.json): python render_pov001.py stills <prefix> t1 t2 ... | python render_pov001.py full [a b out.mp4]"""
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
END = 1.5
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



# ================= 007: Space Scandals — "Filter-Gate": Mars's blue sunset =================
MARSRED = hexc("D2552E"); SKYBLUE = hexc("8FC8FF"); OK_GREEN = hexc("2FBF71"); ORANGE2 = hexc("FF9A3C")
CARD_X, CARD_Y, CARD_W = 90, 370, 900
IMG_Y = CARD_Y + 92; IMG_H = int(CARD_W * 1080 / 1344)          # sunset.png 1344x1080 -> 900x723
SUN = (CARD_X + 462 * CARD_W / 1344, IMG_Y + 636 * CARD_W / 1344)  # the Sun's position inside the card


def series_banner(c, t, y=300, size=56):
    if t <= 0: return
    sticker(c, "SPACE SCANDALS", W / 2, y, size, t, bg=YELLOW, fg=INK, outline=PINK, ang=-0.03)


def img_box(c, name, x, y, w, h, fx=0.5, fy=0.5, zoom=1.0, a=1.0, r=26, edge=None):
    """real image, cover-fit into a rounded box (no Ken Burns unless zoom > 1)"""
    S = _img(name); k = max(w / S.get_width(), h / S.get_height()) * zoom
    c.save(); rrect(c, x, y, w, h, r); c.clip()
    c.translate(x + w / 2, y + h / 2); c.scale(k, k); c.translate(-S.get_width() * fx, -S.get_height() * fy)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    if edge: c.set_source_rgba(*edge, a); c.set_line_width(6); rrect(c, x, y, w, h, r); c.stroke()


def avatar(c, x, y, r):
    """drawn Mars avatar (red disc + ring in brand pink)"""
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, *hexc("F08A5D")); g.add_color_stop_rgb(1, *hexc("8E2A12"))
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*PINK); c.set_line_width(4); c.arc(x, y, r + 4, 0, 2 * math.pi); c.stroke()


def verified(c, x, y, r):
    c.set_source_rgb(*hexc("3D9BFF")); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(r * 0.28); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - r * 0.45, y); c.line_to(x - r * 0.1, y + r * 0.38); c.line_to(x + r * 0.5, y - r * 0.38); c.stroke()


def post_card(c, t, likes=0, comments=0, label="Posted just now · Gale Crater", img="sunset.png", glow=0.0):
    """social-media post of the REAL Curiosity sunset (PIA19400)"""
    h = 92 + IMG_H + 96
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, CARD_X + 10, CARD_Y + 14, CARD_W, h, 30); c.fill()
    c.set_source_rgb(*hexc("17102E")); rrect(c, CARD_X, CARD_Y, CARD_W, h, 30); c.fill()
    avatar(c, CARD_X + 52, CARD_Y + 46, 28)
    text(c, "@mars", CARD_X + 96, CARD_Y + 44, 36, col=WHITE, align="left")
    verified(c, CARD_X + 96 + text_w(c, "@mars", 36) + 26, CARD_Y + 32, 14)
    text(c, label, CARD_X + 96, CARD_Y + 78, 22, col=(0.75, 0.72, 0.85), align="left")
    img_box(c, img, CARD_X, IMG_Y, CARD_W, IMG_H, r=0)
    if glow > 0:
        g = cairo.RadialGradient(SUN[0], SUN[1], 10, SUN[0], SUN[1], 260)
        g.add_color_stop_rgba(0, *SKYBLUE, 0.55 * glow); g.add_color_stop_rgba(1, *SKYBLUE, 0)
        c.save(); c.rectangle(CARD_X, IMG_Y, CARD_W, IMG_H); c.clip(); c.set_source(g); c.paint(); c.restore()
    fy = IMG_Y + IMG_H + 50
    heart(c, CARD_X + 50, fy, 20, PINK)
    text(c, f"{likes:,}", CARD_X + 86, fy + 13, 36, col=WHITE, align="left")
    c.set_source_rgb(1, 1, 1); c.set_line_width(4); c.arc(CARD_X + 300, fy - 2, 20, 0, 2 * math.pi); c.stroke()
    text(c, f"{comments:,}", CARD_X + 334, fy + 13, 36, col=WHITE, align="left")
    c.set_source_rgba(*PINK, 1); c.set_line_width(5); rrect(c, CARD_X, CARD_Y, CARD_W, h, 30); c.stroke()


def comment(c, s, x, y, t, col=WHITE, bg=PINK, size=44, ang=0.0):
    if t <= 0: return
    k = back(t / 0.3); w = text_w(c, s, size) + 56; h = size * 1.6
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k)
    c.set_source_rgba(0, 0, 0, 0.35); rrect(c, -w / 2 + 6, -h / 2 + 8, w, h, 22); c.fill()
    c.set_source_rgb(*bg); rrect(c, -w / 2, -h / 2, w, h, 22); c.fill()
    c.move_to(-w / 2 + 30, h / 2 - 2); c.line_to(-w / 2 + 14, h / 2 + 26); c.line_to(-w / 2 + 62, h / 2 - 2); c.close_path(); c.fill()
    text(c, s, 0, size * 0.36, size, col=col); c.restore()


def mars_disc(c, cx, cy, r, t, blue=0.0):
    g = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.1, cx, cy, r)
    c0 = lerpc(hexc("F08A5D"), hexc("BFE3FF"), blue); c1 = lerpc(hexc("8E2A12"), hexc("1E4FD8"), blue)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); c.set_source(g); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
    c.set_source_rgba(0, 0, 0, 0.14)
    for dx, dy, rr in ((-0.3, -0.2, 0.18), (0.25, 0.3, 0.12), (0.4, -0.35, 0.09), (-0.1, 0.45, 0.1)):
        c.arc(cx + dx * r, cy + dy * r, rr * r, 0, 2 * math.pi); c.fill()
    c.restore()


def lane_sign(c, x, y, t, k=1.0):
    """highway sign: RED <- | -> BLUE"""
    if k <= 0: return
    s = back(k)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("8A8F98")); c.rectangle(-300, 120, 22, 260); c.fill(); c.rectangle(278, 120, 22, 260); c.fill()
    c.set_source_rgba(0, 0, 0, 0.35); rrect(c, -390, -120, 800, 260, 26); c.fill()
    c.set_source_rgb(*hexc("1E7A43")); rrect(c, -400, -130, 800, 260, 26); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(6); rrect(c, -385, -115, 770, 230, 20); c.stroke()
    for sx, lab, col in ((-1, "RED", MARSRED), (1, "BLUE", SKYBLUE)):
        c.set_source_rgb(*col); c.move_to(sx * 360, 0); c.line_to(sx * 280, -60); c.line_to(sx * 280, 60); c.close_path(); c.fill()
        text(c, lab, sx * 150, 26, 72, col=col, stroke=6)
    c.set_source_rgb(1, 1, 1); c.rectangle(-4, -100, 8, 200); c.fill()
    c.restore()


def receipt(c, x, y, t, rows, k=1.0):
    """paper receipt that prints down"""
    if k <= 0: return
    w = 720; full = 120 + 92 * len(rows); h = full * eout(k)
    c.save(); c.translate(x - w / 2, y)
    c.set_source_rgba(0, 0, 0, 0.35); c.rectangle(10, 12, w, h); c.fill()
    c.set_source_rgb(*CREAM); c.rectangle(0, 0, w, h); c.fill()
    c.rectangle(0, 0, w, h); c.clip()
    text(c, "RECEIPT", w / 2, 78, 58, col=INK)
    for j, (a, b, tj) in enumerate(rows):
        if t < tj: continue
        yy = 160 + j * 92
        c.set_source_rgba(*INK, 0.25); c.set_line_width(3); c.set_dash([10, 8]); c.move_to(30, yy - 60); c.line_to(w - 30, yy - 60); c.stroke(); c.set_dash([])
        text(c, a, 40, yy, 40, col=INK, align="left"); text(c, b, w - 40, yy, 44, col=PINK, align="right")
    c.restore()


def ring_light(c, x, y, r, t, a=1.0):
    for i in range(5, 0, -1):
        c.set_source_rgba(1, 0.97, 0.85, 0.07 * i * a); c.set_line_width(14 + 10 * i); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(16); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()


def dust(c, t, region, n=140, a=1.0, seed=11):
    r = np.random.default_rng(seed); x0, y0, w, h = region
    for _ in range(n):
        px = x0 + (r.random() * w + t * 30 * (0.5 + r.random())) % w; py = y0 + (r.random() * h + 8 * math.sin(t * 2 + r.random() * 6)) % h
        c.set_source_rgba(*hexc("F4B27A"), (0.45 + 0.5 * r.random()) * a); c.arc(px, py, 1.6 + 2.2 * r.random(), 0, 2 * math.pi); c.fill()


def blue_rays(c, t, k):
    """blue light streaming in around the Sun"""
    if k <= 0: return
    c.save(); c.rectangle(CARD_X, IMG_Y, CARD_W, IMG_H); c.clip()
    for j in range(9):
        ang = -math.pi / 2 + (j - 4) * 0.2 + 0.03 * math.sin(t * 2 + j)
        L = 470 * ease(k)
        c.set_source_rgba(*SKYBLUE, 0.75); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        x1 = SUN[0] + math.cos(ang) * 60; y1 = SUN[1] + math.sin(ang) * 60
        c.move_to(x1, y1); c.line_to(SUN[0] + math.cos(ang) * L, SUN[1] + math.sin(ang) * L); c.stroke()
    c.restore()


def spotlight(c, t, k):
    if k <= 0: return
    a = ease(k)
    c.save(); c.rectangle(CARD_X, IMG_Y, CARD_W, IMG_H); c.clip()
    g = cairo.LinearGradient(0, IMG_Y, 0, SUN[1]); g.add_color_stop_rgba(0, *SKYBLUE, 0.05 * a); g.add_color_stop_rgba(1, *SKYBLUE, 0.6 * a)
    c.move_to(SUN[0] - 40, IMG_Y); c.line_to(SUN[0] + 40, IMG_Y); c.line_to(SUN[0] + 150, SUN[1] + 40); c.line_to(SUN[0] - 150, SUN[1] + 40)
    c.close_path(); c.set_source(g); c.fill(); c.restore()


def notif(c, t, y=330):
    if t <= 0: return
    k = eout(t / 0.3); x = W / 2 - 440; yy = y - (1 - k) * 200
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, x + 8, yy + 10, 880, 120, 28); c.fill()
    c.set_source_rgba(*hexc("F4F1FA"), 0.97); rrect(c, x, yy, 880, 120, 28); c.fill()
    avatar(c, x + 66, yy + 60, 34)
    text(c, "@mars posted a new photo", x + 120, yy + 54, 40, col=INK, align="left")
    text(c, "another blue sunset...", x + 120, yy + 98, 30, col=PINK, align="left")


def hook_frame(c, t, likes=None):
    background(c, t)
    lk = likes if likes is not None else int(lerp(0, 956000, ease(t / 3.5)))
    post_card(c, t, likes=lk, comments=int(lerp(0, 4800, ease(t / 3.5))))





# ================= 008: Space Scandals — "LEAKED": Enceladus sprays her secret ocean into space =================
ICE = hexc("BFE8FF"); WATER = hexc("3DA9FF"); DEEP = hexc("0E5FB8"); VANW = hexc("F4F1FA"); GOLDW = hexc("E8B43A")
PX, PY, PW, PH = 60, 380, 960, 870          # hook panel (real Cassini plume photo PIA17198)
# moon + jets position inside plume.png (1275x719): moon centre ~(625,-20) r~150, jets at (~640,170)


def plume_panel(c, t, zoom=1.0, a=1.0, edge=CYAN, fx=0.5, fy=0.5):
    img_box(c, "plume.png", PX, PY, PW, PH, fx=fx, fy=fy, zoom=zoom, a=a, edge=edge)


def jet_xy(zoom=1.0, fx=0.5, fy=0.5):
    S = _img("plume.png"); k = max(PW / S.get_width(), PH / S.get_height()) * zoom
    return PX + PW / 2 + (640 - S.get_width() * fx) * k, PY + PH / 2 + (150 - S.get_height() * fy) * k


def spray(c, x, y, t, k=1.0, spread=0.45, length=700, n=70, seed=4, a=1.0, ang=math.pi / 2, clip=None):
    """icy particles shooting out of the jets"""
    if k <= 0: return
    r = np.random.default_rng(seed)
    c.save()
    if clip: rrect(c, *clip, 26); c.clip()
    for _ in range(int(n * min(1, k))):
        ph = r.random(); sp = 0.6 + 0.8 * r.random(); th = ang + (r.random() - 0.5) * spread
        d = ((t * sp * 0.9 + ph) % 1.0) * length
        px = x + math.cos(th) * d; py = y + math.sin(th) * d
        al = a * (1 - d / length) * 0.9
        c.set_source_rgba(*ICE, al); c.arc(px, py, 2 + 3.5 * r.random(), 0, 2 * math.pi); c.fill()
    c.restore()


def enc_disc(c, cx, cy, r, a=1.0):
    S = _img("enc_disc.png"); k = 2 * r / S.get_width()
    c.save(); c.translate(cx - r, cy - r); c.scale(k, k); c.set_source_surface(S, 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def alarm_bar(c, t, y=330, s="LEAK DETECTED"):
    if t <= 0: return
    k = eout(t / 0.25); blink = 0.65 + 0.35 * (1 if (t * 3) % 1 < 0.5 else 0)
    c.save(); c.translate(0, -(1 - k) * 120)
    c.set_source_rgba(*hexc("D81E3C"), 0.95); c.rectangle(0, y - 50, W, 100); c.fill()
    for j in range(-1, 12):
        c.set_source_rgba(*YELLOW, 0.9); x0 = j * 100 + (t * 160) % 100
        c.move_to(x0, y + 50); c.line_to(x0 + 40, y + 50); c.line_to(x0 + 80, y + 38); c.line_to(x0 + 40, y + 38); c.close_path(); c.fill()
    text(c, s, W / 2, y + 22, 64, col=WHITE, stroke=6, alpha=blink)
    c.restore()


def profile_card(c, t, k=1.0, y=900):
    """drawn social profile of @enceladus with bio 'Just ice'"""
    if k <= 0: return
    s = back(min(1, k)); x = W / 2
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, -420 + 10, -150 + 12, 840, 300, 30); c.fill()
    c.set_source_rgb(*hexc("17102E")); rrect(c, -420, -150, 840, 300, 30); c.fill()
    c.set_source_rgb(*CYAN); c.set_line_width(5); rrect(c, -420, -150, 840, 300, 30); c.stroke()
    text(c, "@enceladus", -380, -80, 48, col=WHITE, align="left")
    verified(c, -380 + text_w(c, "@enceladus", 48) + 30, -96, 18)
    text(c, "BIO:", -380, 10, 40, col=(0.75, 0.72, 0.85), align="left")
    text(c, "\"Just ice. Nothing to hide.\"", -380, 80, 50, col=ICE, align="left")
    c.restore()


def webb_mirror(c, x, y, s, t, a=1.0):
    """18 gold hexagons (drawn Webb mirror icon)"""
    hs = s; dx = hs * 1.5; dy = hs * math.sqrt(3)
    cells = [(0, 0), (0, -1), (0, 1), (1, -0.5), (1, 0.5), (-1, -0.5), (-1, 0.5), (0, -2), (0, 2), (1, -1.5), (1, 1.5), (-1, -1.5), (-1, 1.5),
             (2, -1), (2, 0), (2, 1), (-2, -1), (-2, 0), (-2, 1)]
    for i, (q, r) in enumerate(cells):
        if (q, r) == (0, 0): continue
        cx = x + q * dx; cy = y + r * dy
        c.move_to(cx + hs * 0.92, cy)
        for j in range(1, 6): c.line_to(cx + hs * 0.92 * math.cos(j * math.pi / 3), cy + hs * 0.92 * math.sin(j * math.pi / 3))
        c.close_path(); sh = 0.75 + 0.25 * math.sin(t * 3 + i)
        c.set_source_rgba(GOLDW[0] * sh + 0.1, GOLDW[1] * sh + 0.05, GOLDW[2] * sh, a); c.fill()


def water_meter(c, x, y, t, val, k=1.0):
    if k <= 0: return
    s = back(min(1, k))
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.4); c.arc(8, 12, 230, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hexc("C9CED8")); c.arc(0, 0, 230, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*CREAM); c.arc(0, 0, 200, 0, 2 * math.pi); c.fill()
    text(c, "WATER METER", 0, -110, 36, col=INK)
    c.set_source_rgb(*INK); rrect(c, -170, -60, 340, 100, 14); c.fill()
    text(c, val, 0, 14, 66, col=YELLOW)
    text(c, "GALLONS / SEC", 0, 100, 34, col=DEEP)
    ang = t * 14
    c.set_source_rgb(*PINK); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 150); c.line_to(42 * math.cos(ang), 150 + 42 * math.sin(ang)); c.stroke()
    c.restore()


def pool(c, x, y, w, h, t, fill):
    c.set_source_rgba(0, 0, 0, 0.35); rrect(c, x + 10, y + 14, w, h, 18); c.fill()
    c.set_source_rgb(*hexc("E9EEF5")); rrect(c, x - 16, y - 16, w + 32, h + 32, 22); c.fill()
    c.set_source_rgb(*hexc("2A3550")); c.rectangle(x, y, w, h); c.fill()
    fh = h * max(0, min(1, fill))
    g = cairo.LinearGradient(0, y + h - fh, 0, y + h); g.add_color_stop_rgb(0, *WATER); g.add_color_stop_rgb(1, *DEEP)
    c.set_source(g); c.rectangle(x, y + h - fh, w, fh); c.fill()
    for j in range(1, 8):   # lane ropes
        ly = y + h * j / 8
        if ly < y + h - fh: continue
        for q in range(0, int(w), 26):
            c.set_source_rgb(*(PINK if (q // 26) % 2 else WHITE)); c.arc(x + q + 13, ly, 6, 0, 2 * math.pi); c.fill()
    if fh > 4:
        c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(4)
        for q in range(0, int(w), 60):
            yy = y + h - fh + 4 * math.sin(t * 6 + q * 0.1); c.move_to(x + q, yy); c.line_to(x + q + 30, yy); c.stroke()


def van(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.35); rrect(c, -230, 70, 470, 30, 15); c.fill()
    c.set_source_rgb(*VANW); rrect(c, -230, -120, 330, 190, 18); c.fill()
    c.move_to(100, -80); c.line_to(170, -80); c.line_to(230, -10); c.line_to(230, 70); c.line_to(100, 70); c.close_path(); c.fill()
    c.set_source_rgb(*hexc("8FC8FF")); c.move_to(120, -64); c.line_to(162, -64); c.line_to(208, -12); c.line_to(120, -12); c.close_path(); c.fill()
    c.set_source_rgb(*PINK); c.rectangle(-230, -10, 460, 26); c.fill()
    text(c, "SPACE PLUMBING", -65, -50, 34, col=DEEP)
    for wx in (-140, 150):
        c.set_source_rgb(0.1, 0.1, 0.12); c.arc(wx, 70, 42, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.7, 0.72, 0.78); c.arc(wx, 70, 18, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.2, 0.2, 0.25); c.set_line_width(5); a = -t * 12
        c.move_to(wx, 70); c.line_to(wx + 18 * math.cos(a), 70 + 18 * math.sin(a)); c.stroke()
    c.restore()


def wrench(c, x, y, s, ang):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgb(*hexc("C9CED8")); rrect(c, -14, -10, 28, 200, 12); c.fill()
    c.arc(0, -30, 46, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*SPACE); c.rectangle(-16, -90, 32, 60); c.fill()
    c.restore()


def cassini(c, x, y, s, t, ang=-0.3):
    """drawn Cassini (white dish, gold body, long boom)"""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgb(*hexc("4A4F5C")); c.set_line_width(6); c.move_to(-40, 40); c.line_to(-260, 120); c.stroke()
    c.set_source_rgb(*GOLDW); rrect(c, -40, -10, 80, 150, 12); c.fill()
    c.set_source_rgb(*hexc("2A2A33")); c.arc(30, 110, 22, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(0, -30); c.scale(1, 0.38); c.set_source_rgb(*hexc("F2F2F2")); c.arc(0, 0, 120, 0, 2 * math.pi); c.fill(); c.restore()
    c.set_source_rgb(*hexc("BFC5CF")); c.set_line_width(5); c.move_to(0, -30); c.line_to(0, -90); c.stroke()
    c.restore()


def salt_shaker(c, x, y, s, t, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    c.set_source_rgba(1, 1, 1, 0.85); rrect(c, -60, -60, 120, 170, 30); c.fill()
    c.set_source_rgb(*hexc("BFC5CF")); rrect(c, -64, -110, 128, 60, 20); c.fill()
    c.set_source_rgb(*INK)
    for dx in (-24, 0, 24): c.arc(dx, -96, 6, 0, 2 * math.pi); c.fill()
    text(c, "S", 0, 50, 70, col=INK)
    c.restore()


def broken_heart(c, x, y, r, k):
    if k <= 0: return
    sp = 24 * ease(k)
    for sx in (-1, 1):
        c.save(); c.translate(x + sx * sp, y); c.rotate(sx * 0.15 * ease(k))
        c.rectangle(-r * 2 if sx < 0 else 0, -r * 2, r * 2, r * 4); c.clip()
        heart(c, 0, 0, r, PINK); c.restore()
    c.set_source_rgb(*SPACE); c.set_line_width(10)
    c.move_to(x, y - r * 0.5); c.line_to(x - 14, y - r * 0.1); c.line_to(x + 14, y + r * 0.2); c.line_to(x, y + r * 0.8); c.stroke()


def earth_mini(c, cx, cy, r):
    g = cairo.RadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r)
    g.add_color_stop_rgb(0, *hexc("7FD3FF")); g.add_color_stop_rgb(1, *hexc("1846B8")); c.set_source(g); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.set_source_rgb(*hexc("3FAE5A"))
    for dx, dy, rr in ((-0.3, -0.2, 0.35), (0.35, 0.25, 0.3), (0.1, -0.55, 0.2)):
        c.arc(cx + dx * r, cy + dy * r, rr * r, 0, 2 * math.pi); c.fill()
    c.restore()


def moon_img(c, cx, cy, r, a=1.0):
    S = _img("moon.png"); k = 2 * r / S.get_width()
    c.save(); c.translate(cx - r, cy - r); c.scale(k, k); c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint_with_alpha(a); c.restore()






# ================= 010: Space Scandals — "SPACE STINKS": what space smells like =================
MEAT = hexc("8B3A2A"); MEAT2 = hexc("B5523B"); FAT = hexc("F2D6B3"); METAL = hexc("FF8A2A"); SMOKE = (0.62, 0.62, 0.68)
RASP = hexc("E0245E"); WOOD = hexc("8A5A32")
PX, PY, PW, PH = 60, 380, 960, 870


def visor_panel(c, t, zoom=1.0):
    img_box(c, "visor.png", PX, PY, PW, PH, fx=0.40, fy=0.45, zoom=zoom, edge=PINK)


def steam(c, x, y, s, t, a=1.0, n=3, col=(1, 1, 1)):
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        xx = (j - (n - 1) / 2) * 60; ph = (t * 0.9 + j * 0.33) % 1.0
        c.set_source_rgba(*col, a * 0.85 * math.sin(math.pi * ph))
        c.move_to(xx, -ph * 100)
        for q in range(1, 8): c.line_to(xx + 14 * math.sin(t * 5 + q * 0.9 + j), -ph * 100 - q * 20)
        c.stroke()
    c.restore()


def steak(c, x, y, s, t, sear=1.0, ang=-0.12):
    """drawn T-bone-ish steak: fat rim, meat, grill marks"""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    def blob(k):
        c.move_to(-150 * k, -20 * k); c.curve_to(-160 * k, -110 * k, 40 * k, -120 * k, 120 * k, -70 * k)
        c.curve_to(190 * k, -30 * k, 170 * k, 80 * k, 60 * k, 95 * k); c.curve_to(-40 * k, 110 * k, -140 * k, 70 * k, -150 * k, -20 * k); c.close_path()
    c.set_source_rgba(0, 0, 0, 0.35); c.save(); c.translate(10, 14); blob(1.0); c.fill(); c.restore()
    blob(1.0); c.set_source_rgb(*FAT); c.fill()
    blob(0.86); g = cairo.RadialGradient(-20, -20, 10, 0, 0, 160); g.add_color_stop_rgb(0, *MEAT2); g.add_color_stop_rgb(1, *MEAT); c.set_source(g); c.fill()
    c.set_source_rgba(*hexc("3A160F"), 0.9 * sear); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in (-70, -10, 50):
        c.move_to(k - 40, -60); c.line_to(k + 40, 60); c.stroke()
    c.restore()


def grill(c, x, y, s, t):
    """kettle barbecue"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("2B2B33")); c.set_line_width(14)
    for dx in (-110, 110): c.move_to(dx * 0.6, 60); c.line_to(dx, 260); c.stroke()
    c.move_to(0, 80); c.line_to(0, 250); c.stroke()
    c.arc(0, 0, 180, 0, math.pi); c.close_path(); c.set_source_rgb(*hexc("1A1A22")); c.fill()
    c.set_source_rgb(*hexc("9AA0AE")); c.set_line_width(8); c.move_to(-190, 0); c.line_to(190, 0); c.stroke()
    for j in range(5):
        fx = -120 + j * 60; ph = (t * 2.5 + j * 0.3) % 1
        c.set_source_rgba(*LAVA, 0.8 * (1 - ph)); c.arc(fx, 20 - ph * 30, 14, 0, 2 * math.pi); c.fill()
    c.restore()


def garage(c, x, y, s, t, door=0.0):
    """little garage; the door opens like a mouth (door 0..1)"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("D9D2E9")); c.move_to(-220, -60); c.line_to(0, -200); c.line_to(220, -60); c.line_to(220, 200); c.line_to(-220, 200); c.close_path(); c.fill()
    c.set_source_rgb(*PINK); c.move_to(-250, -50); c.line_to(0, -225); c.line_to(250, -50); c.set_line_width(26); c.stroke()
    oh = 210 * ease(door)
    c.set_source_rgb(*INK); c.rectangle(-150, -10, 300, 210); c.fill()
    c.set_source_rgb(*hexc("8D86A3")); c.rectangle(-150, -10, 300, 210 - oh); c.fill()
    c.set_source_rgb(*hexc("6E6787")); c.set_line_width(4)
    for q in range(1, 6):
        yy = -10 + q * (210 - oh) / 6; c.move_to(-150, yy); c.line_to(150, yy); c.stroke()
    if door > 0.2:   # teeth
        c.set_source_rgb(1, 1, 1)
        for q in range(6):
            tx = -150 + q * 50; ty = -10 + 210 - oh
            c.move_to(tx, ty); c.line_to(tx + 25, ty + 30); c.line_to(tx + 50, ty); c.close_path(); c.fill()
    text(c, "GARAGE", 0, -80, 44, col=INK)
    c.restore()


def chip(c, s, x, y, t, bg=INK, fg=YELLOW, size=58, edge=PINK):
    if t <= 0: return
    k = back(min(1, t / 0.3)); w = text_w(c, s, size) + 60; h = size * 1.6
    c.save(); c.translate(x, y); c.scale(k, k)
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, -w / 2 + 6, -h / 2 + 8, w, h, h / 2); c.fill()
    c.set_source_rgba(*bg, 0.94); rrect(c, -w / 2, -h / 2, w, h, h / 2); c.fill()
    c.set_source_rgb(*edge); c.set_line_width(5); rrect(c, -w / 2, -h / 2, w, h, h / 2); c.stroke()
    text(c, s, 0, size * 0.36, size, col=fg); c.restore()


def sparks(c, x, y, t, n=18, seed=3, a=1.0):
    r = np.random.default_rng(seed)
    for j in range(n):
        an = -math.pi / 2 + (r.random() - 0.5) * 2.4; sp = 160 + 220 * r.random(); ph = (t * 1.6 + r.random()) % 1
        px = x + math.cos(an) * sp * ph; py = y + math.sin(an) * sp * ph + 260 * ph * ph
        c.set_source_rgba(*LAVA2, a * (1 - ph)); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(px, py); c.line_to(px - math.cos(an) * 22, py - math.sin(an) * 22); c.stroke()


def smoke_puffs(c, x, y, s, t, a=1.0, n=5):
    if a <= 0: return
    for j in range(n):
        ph = (t * 0.5 + j / n) % 1
        rr = (40 + 90 * ph) * s
        c.set_source_rgba(*SMOKE, a * 0.7 * (1 - ph)); c.arc(x + (j - n / 2) * 30 * s + 40 * math.sin(j + t), y - ph * 300 * s, rr, 0, 2 * math.pi); c.fill()


def crime_tape(c, y, ang, t, k=1.0, s="CRIME SCENE · DO NOT CROSS · "):
    if k <= 0: return
    e = eout(min(1, k))
    c.save(); c.translate(W / 2, y); c.rotate(ang)
    L = 1500 * e
    c.set_source_rgba(0, 0, 0, 0.4); c.rectangle(-750 + 6, -48 + 10, L, 96); c.fill()
    c.set_source_rgb(*YELLOW); c.rectangle(-750, -48, L, 96); c.fill()
    c.rectangle(-750, -48, L, 96); c.clip()
    text(c, (s * 4), -750 - (t * 80) % 400, 20, 50, col=INK, align="left")
    c.restore()


def notepad(c, x, y, s, t, k=1.0):
    if k <= 0: return
    sc = back(min(1, k)) * s
    c.save(); c.translate(x, y); c.rotate(0.08); c.scale(sc, sc)
    c.set_source_rgb(1, 0.98, 0.85); rrect(c, -150, -190, 300, 380, 16); c.fill()
    c.set_source_rgb(*PINK); c.rectangle(-150, -190, 300, 50); c.fill()
    c.set_source_rgba(0.4, 0.6, 0.9, 0.6); c.set_line_width(3)
    for q in range(6): c.move_to(-120, -100 + q * 50); c.line_to(120, -100 + q * 50); c.stroke()
    text(c, "MOON:", -10, -60, 46, col=INK); text(c, "SUSPECT", 0, 0, 46, col=hexc("C81E4A"))
    c.set_source_rgb(*hexc("22C55E")); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-60, 80); c.line_to(-15, 130); c.line_to(80, 30); c.stroke()
    c.restore()


def raspberry(c, x, y, s, t, k=1.0):
    if k <= 0: return
    sc = back(min(1, k)) * s
    c.save(); c.translate(x, y); c.scale(sc, sc)
    for (dx, dy) in [(0, -60), (-40, -30), (40, -30), (-55, 15), (0, 0), (55, 15), (-35, 55), (35, 55), (0, 90), (-20, -95), (20, -95)]:
        c.set_source_rgb(*RASP); c.arc(dx, dy, 34, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.35); c.arc(dx - 10, dy - 10, 9, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hexc("3FAE5A"))
    for an in range(5):
        a_ = -math.pi / 2 + (an - 2) * 0.5
        c.move_to(0, -120); c.line_to(math.cos(a_) * 70, -120 + math.sin(a_) * 30 - 10); c.line_to(math.cos(a_ + 0.25) * 40, -110); c.close_path(); c.fill()
    c.restore()


def barrel(c, x, y, s, t, k=1.0):
    if k <= 0: return
    sc = back(min(1, k)) * s
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.move_to(-100, -140); c.curve_to(-140, -50, -140, 50, -100, 140); c.line_to(100, 140); c.curve_to(140, 50, 140, -50, 100, -140); c.close_path()
    c.set_source_rgb(*WOOD); c.fill()
    c.set_source_rgb(*hexc("3B3B44")); c.set_line_width(14)
    for yy in (-95, 95): c.move_to(-122, yy); c.line_to(122, yy); c.stroke()
    c.set_source_rgb(*FAT); rrect(c, -80, -40, 160, 80, 12); c.fill()
    text(c, "RUM", 0, 22, 56, col=INK)
    c.restore()


def cocktail(c, x, y, s, t, k=1.0):
    if k <= 0: return
    sc = back(min(1, k)) * s
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgba(*PINK, 0.85); c.move_to(-130, -120); c.line_to(130, -120); c.line_to(0, 30); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(8); c.move_to(-150, -140); c.line_to(150, -140); c.line_to(0, 40); c.close_path(); c.stroke()
    c.move_to(0, 40); c.line_to(0, 180); c.stroke(); c.move_to(-80, 180); c.line_to(80, 180); c.stroke()
    raspberry(c, 90, -150, 0.45, t)
    c.restore()


def neon(c, s, x, y, size, t, col=PINK, k=1.0):
    if k <= 0: return
    fl = 1.0 if (t * 7) % 3 > 0.25 else 0.4
    for lw, a in ((24, 0.15), (12, 0.3)):
        c.save(); c.set_line_width(lw); c.set_source_rgba(*col, a * fl * k)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        w = text_w(c, s, size); c.move_to(x - w / 2, y); c.text_path(s); c.stroke(); c.restore()
    text(c, s, x, y, size, col=lerpc(col, WHITE, 0.55), alpha=fl * k)


def diamond(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-40, -20); c.line_to(-20, -45); c.line_to(20, -45); c.line_to(40, -20); c.line_to(0, 45); c.close_path()
    c.set_source_rgba(*hexc("BFF6FF"), a); c.fill_preserve(); c.set_source_rgba(1, 1, 1, a); c.set_line_width(4); c.stroke()
    c.move_to(-40, -20); c.line_to(40, -20); c.stroke(); c.restore()


def diamond_rain(c, t, region=(80, 420, 920, 820), n=22, a=1.0):
    x0, y0, w, h = region; r = np.random.default_rng(5)
    for j in range(n):
        px = x0 + r.random() * w; py = y0 + ((r.random() * h + t * (300 + 200 * r.random())) % h)
        diamond(c, px, py, 0.45 + 0.3 * r.random(), a)





# ================= 012: Space Scandals — "THE HEXAGON HAT": Saturn's six-sided jet stream =================
GOLD = hexc("F2C14E"); HATC = hexc("2A1650"); BLUEH = hexc("4C7BFF"); ROCKC = hexc("7A6A5C")
IMGCRED = "Image: NASA/JPL-Caltech/Space Science Institute (Cassini)"
HEXC = (500, 505, 512)        # PIA17652 1024x1024: centre + radius of the round false-color view
SATC = (2335, 1133, 775)      # PIA11141 4613x2233: globe centre + radius (rings reach ~2.5 r)
EARC = (1853, 1861, 1705)     # Blue Marble 3718x3718: disc centre + radius
TOPC = (1810, 880)            # PIA17474 3600x2700: north pole (hexagon centre)
HEXR = 0.79                   # hexagon "radius" as a share of the round view's radius
HEXROT = -0.06


STEEL = hexc("9AA6B8"); STEEL2 = hexc("5D6878")


def sparkle(c, x, y, s, t, a=1.0, ph=0.0):
    tw = 0.5 + 0.5 * math.sin(t * 8 + ph)
    c.save(); c.translate(x, y); c.rotate(0.3 * t + ph); c.set_source_rgba(1, 1, 1, a * (0.5 + 0.5 * tw))
    L = s * (0.6 + 0.6 * tw)
    for q in range(4):
        c.rotate(math.pi / 2); c.move_to(0, -L); c.line_to(L * 0.18, 0); c.line_to(0, L); c.line_to(-L * 0.18, 0); c.close_path(); c.fill()
    c.restore()


def star_row(c, x, y, n_on, k, size=46):
    for j in range(5):
        if k * 5 < j: break
        cx = x + (j - 2) * size * 2.3
        c.save(); c.translate(cx, y); c.move_to(0, -size)
        for q in range(1, 10):
            rr = size if q % 2 == 0 else size * 0.45; aa = -math.pi / 2 + q * math.pi / 5; c.line_to(rr * math.cos(aa), rr * math.sin(aa))
        c.close_path(); c.set_source_rgb(*(YELLOW if j < n_on else hexc("4A3A6A"))); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke(); c.restore()


def hexfc(c, cx, cy, r, a=1.0, spin=0.0, zoom=1.0, fx=None, fy=None):
    """REAL Cassini PIA17652 (false colour) clipped to a circle; zoom>1 pushes in on (fx, fy) image px"""
    S = _img("hexfc.png"); k = r / HEXC[2] * zoom
    fx = HEXC[0] if fx is None else fx; fy = HEXC[1] if fy is None else fy
    g = cairo.RadialGradient(cx, cy, r * 0.95, cx, cy, r * 1.22)
    g.add_color_stop_rgba(0, *PINK, 0.30 * a); g.add_color_stop_rgba(1, *PINK, 0)
    c.set_source(g); c.arc(cx, cy, r * 1.24, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.set_source_rgb(*SPACE); c.paint()
    c.translate(cx, cy); c.rotate(spin); c.scale(k, k); c.translate(-fx, -fy)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    c.set_source_rgba(*YELLOW, a); c.set_line_width(6); c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()


def hex_pts(cx, cy, R, rot=0.0, sy=1.0):
    return [(cx + R * math.cos(rot + j * math.pi / 3), cy + R * sy * math.sin(rot + j * math.pi / 3)) for j in range(6)]


def hex_trace(c, cx, cy, R, rot, k, col=YELLOW, w=12, a=1.0):
    """draws the hexagon outline progressively (k 0..1)"""
    if k <= 0: return
    p = hex_pts(cx, cy, R, rot); n = 6 * min(1, k)
    c.set_source_rgba(*col, a); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*p[0])
    for j in range(1, int(n) + 1): c.line_to(*p[j % 6])
    f = n - int(n)
    if f > 0 and int(n) < 6:
        a0 = p[int(n) % 6]; a1 = p[(int(n) + 1) % 6]; c.line_to(lerp(a0[0], a1[0], f), lerp(a0[1], a1[1], f))
    c.stroke()


def jet_flow(c, cx, cy, R, rot, t, a=1.0, n=26):
    """arrows/streaks racing around the hexagon path (the jet stream)"""
    p = hex_pts(cx, cy, R, rot)
    for j in range(n):
        u = (j / n + t * 0.22) % 1.0; s = u * 6; e = int(s); f = s - e
        a0 = p[e % 6]; a1 = p[(e + 1) % 6]
        x = lerp(a0[0], a1[0], f); y = lerp(a0[1], a1[1], f)
        ang = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
        c.save(); c.translate(x, y); c.rotate(ang)
        c.set_source_rgba(*CYAN, 0.9 * a); c.move_to(18, 0); c.line_to(-14, -13); c.line_to(-6, 0); c.line_to(-14, 13); c.close_path(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.5 * a); c.set_line_width(4); c.move_to(-10, 0); c.line_to(-60, 0); c.stroke()
        c.restore()


def saturn(c, cx, cy, r, a=1.0, gold=0.0, ang=0.0):
    """REAL Cassini Saturn (PIA11141, black keyed out); r = globe radius on screen; gold tints the globe"""
    S = _img("saturn.png"); k = r / SATC[2]
    c.save(); c.translate(cx, cy); c.rotate(ang); c.scale(k, k); c.translate(-SATC[0], -SATC[1])
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    if gold > 0:
        c.save(); c.translate(cx, cy); c.rotate(ang); c.scale(1, 0.92); c.arc(0, 0, r * 0.99, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*GOLD, 0.6 * gold * a); c.fill()


def earth(c, cx, cy, r, a=1.0):
    S = _img("earth.png"); k = r / EARC[2]
    g = cairo.RadialGradient(cx, cy, r * 0.95, cx, cy, r * 1.3)
    g.add_color_stop_rgba(0, *CYAN, 0.3 * a); g.add_color_stop_rgba(1, *CYAN, 0)
    c.set_source(g); c.arc(cx, cy, r * 1.3, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.translate(cx, cy); c.scale(k, k); c.translate(-EARC[0], -EARC[1])
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def hex_hat(c, x, y, s, t, spin=0.0, wob=0.0, col=HATC, swirl=0.0):
    """hexagonal top hat sitting with its brim centre at (x, y)"""
    c.save(); c.translate(x, y); c.rotate(0.06 * math.sin(t * 3) * wob - 0.08); c.scale(s, s)
    # crown: three visible faces of a hexagonal prism
    top = hex_pts(0, -260, 120, spin, 0.32); bot = hex_pts(0, 0, 135, spin, 0.32)
    faces = sorted(range(6), key=lambda j: (top[j][1] + top[(j + 1) % 6][1]))
    for j in faces:
        q = [bot[j], bot[(j + 1) % 6], top[(j + 1) % 6], top[j]]
        if (q[0][1] + q[1][1]) / 2 < 0 - 1: continue          # back faces
        sh = 0.55 + 0.45 * math.cos(spin + j * math.pi / 3 + 0.5)
        c.move_to(*q[0])
        for p in q[1:]: c.line_to(*p)
        c.close_path(); c.set_source_rgb(col[0] * (0.6 + 0.6 * sh), col[1] * (0.6 + 0.6 * sh), min(1, col[2] * (0.6 + 0.7 * sh)))
        c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.move_to(*top[0])
    for p in top[1:]: c.line_to(*p)
    c.close_path(); c.set_source_rgb(*hexc("4A2A86")); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # band
    c.set_source_rgb(*PINK); c.set_line_width(26)
    bp = hex_pts(0, -55, 133, spin, 0.32); vis = [p for p in bp if p[1] >= -55 - 1]
    c.move_to(-133, -55); c.curve_to(-60, -10, 60, -10, 133, -55); c.stroke()
    # brim
    c.save(); c.scale(1, 0.26); c.arc(0, 0, 230, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*hexc("1E0F3C")); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if swirl > 0:   # hurricane spinning out of the hat
        for j in range(3):
            c.set_source_rgba(*CYAN, 0.8 * swirl); c.set_line_width(10 - 2 * j)
            a0 = t * 6 + j * 2.1
            c.arc(0, -330, 60 + 40 * j, a0, a0 + 3.6); c.stroke()
    c.restore()


def scissors(c, x, y, s, t, snip=0.0):
    c.save(); c.translate(x, y); c.scale(s, s); op = 0.35 * abs(math.sin(t * 10)) * snip + 0.1
    for sg in (1, -1):
        c.save(); c.rotate(sg * op)
        c.set_source_rgb(*STEEL); c.move_to(0, 0); c.line_to(170, -10 * sg); c.line_to(170, 4 * sg); c.close_path(); c.fill()
        c.set_source_rgb(*PINK); c.set_line_width(14); c.arc(-60, 26 * sg, 34, 0, 2 * math.pi); c.stroke()
        c.restore()
    c.set_source_rgb(*INK); c.arc(0, 0, 10, 0, 2 * math.pi); c.fill(); c.restore()


def wind_streaks(c, t, region=(0, 300, W, 1050), n=30, a=1.0, speed=1.0, seed=6):
    x0, y0, w, h = region; r = np.random.default_rng(seed)
    for j in range(n):
        s = r.random(); y = y0 + r.random() * h; L = 120 + 260 * s
        x = x0 + w + 300 - ((r.random() * (w + 600) + t * (1400 + 1600 * s) * speed) % (w + 600))
        g = cairo.LinearGradient(x, y, x + L, y); g.add_color_stop_rgba(0, 1, 1, 1, 0.85 * a); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); c.set_line_width(3 + 5 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, y); c.curve_to(x + L * 0.3, y - 14, x + L * 0.6, y + 14, x + L, y); c.stroke()


def spiral(c, cx, cy, r, t, a=1.0, col=CYAN):
    for arm in range(3):
        c.set_source_rgba(*col, 0.85 * a); c.set_line_width(9)
        c.move_to(cx, cy)
        for q in range(1, 60):
            u = q / 60; an = t * 4 + arm * 2.094 + u * 7.5; rr = r * u
            c.line_to(cx + math.cos(an) * rr, cy + math.sin(an) * rr)
        c.stroke()


def dye_bottle(c, x, y, s, t, pour=0.0):
    c.save(); c.translate(x, y); c.rotate(-2.2 * min(1, pour)); c.scale(s, s)
    c.set_source_rgb(*GOLD); rrect(c, -70, -110, 140, 220, 26); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*WHITE); c.rectangle(-30, -170, 60, 60); c.fill(); c.set_source_rgb(*INK); c.rectangle(-30, -170, 60, 60); c.stroke()
    c.set_source_rgb(*WHITE); rrect(c, -58, -50, 116, 100, 10); c.fill()
    text(c, "GOLD", 0, -5, 34, col=INK); text(c, "DYE", 0, 34, 34, col=PINK)
    c.restore()
    if pour > 0.6:
        k = min(1, (pour - 0.6) / 0.4)
        c.set_source_rgba(*GOLD, 0.95); c.set_line_width(26 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        ex, ey = x + 150 * s, y + 90 * s
        c.move_to(ex, ey); c.curve_to(ex + 40, ey + 80, ex + 20, ey + 200 * k, ex + 10, ey + 320 * k); c.stroke()


def asteroid(c, x, y, s, t, a=1.0):
    r = np.random.default_rng(12)
    rad = [1 + 0.22 * (r.random() - 0.5) + 0.12 * math.sin(j * 1.7) for j in range(14)]
    c.save(); c.translate(x, y); c.rotate(t * 0.6); c.scale(s, s)
    c.move_to(110 * rad[0], 0)
    for j in range(1, 15):
        an = j * 2 * math.pi / 14; c.line_to(110 * rad[j % 14] * math.cos(an), 90 * rad[j % 14] * math.sin(an))
    c.close_path(); g = cairo.RadialGradient(-30, -30, 10, 0, 0, 120)
    g.add_color_stop_rgba(0, *hexc("B3A08C"), a); g.add_color_stop_rgba(1, *hexc("4E4036"), a)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(5); c.stroke()
    for (px, py, pr) in ((-30, -10, 18), (35, 25, 14), (20, -40, 10)):
        c.set_source_rgba(0, 0, 0, 0.3 * a); c.arc(px, py, pr, 0, 2 * math.pi); c.fill()
    c.restore()


def shooting_stars(c, t, n=7, a=1.0, seed=9, region=(0, 300, W, 900)):
    r = np.random.default_rng(seed); x0, y0, w, h = region
    for j in range(n):
        ph = r.random(); per = 0.9 + 0.6 * r.random(); u = ((t + ph * per) % per) / per
        sx = x0 + w * (0.3 + 0.9 * r.random()); sy = y0 + h * 0.6 * r.random()
        L = 1000 * u; x = sx - L * 0.8; y = sy + L * 0.6
        g = cairo.LinearGradient(x, y, x + 260, y - 195); g.add_color_stop_rgba(0, 1, 1, 1, a * (1 - u)); g.add_color_stop_rgba(1, *YELLOW, 0)
        c.set_source(g); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(x, y); c.line_to(x + 260, y - 195); c.stroke()
        c.set_source_rgba(1, 1, 1, a * (1 - u)); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()




# ================= 013: Space Scandals — "CATFISHED": the Geminids come from asteroid 3200 Phaethon =================
HOT = hexc("FF5A1F"); SODIUM = hexc("FFB020"); SKIN = hexc("FF7A6B")
CRED_KITT = "Image: KPNO/NOIRLab/NSF/AURA/R. Sparks (CC BY 4.0)"
CRED_GEM = "Image: International Gemini Observatory/NOIRLab/NSF/AURA (CC BY 4.0)"
CRED_RADAR = "Radar: Arecibo Observatory/NASA/NSF (2017)"


def kitt(c, t, x=40, y=280, w=1000, h=1100, zoom=1.0, fx=0.42, fy=0.42, a=1.0, edge=YELLOW):
    img_box(c, "kitt.png", x, y, w, h, fx=fx, fy=fy, zoom=zoom * (1 + 0.012 * t), a=a, r=34, edge=edge)


def comet(c, x, y, s, t, a=1.0, ang=0.5, tail_k=1.0, col=CYAN):
    """drawn glamorous comet: icy head + long glowing tail pointing away (ang = tail direction)"""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    L = 620 * tail_k
    for wdt, al in ((150, 0.18), (90, 0.3), (40, 0.55)):
        g = cairo.LinearGradient(0, 0, L, 0); g.add_color_stop_rgba(0, *col, al * a); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.move_to(0, -wdt * 0.35); c.curve_to(L * 0.4, -wdt * 0.6, L * 0.8, -wdt, L, -wdt * 1.1)
        c.line_to(L, wdt * 1.1); c.curve_to(L * 0.8, wdt, L * 0.4, wdt * 0.6, 0, wdt * 0.35); c.close_path(); c.fill()
    for i in range(5, 0, -1):
        c.set_source_rgba(1, 1, 1, 0.12 * a); c.arc(0, 0, 40 + i * 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.arc(0, 0, 42, 0, 2 * math.pi); c.fill()
    c.restore()


def rock(c, x, y, s, t, a=1.0, burn=0.0, spin=0.6):
    """the drawn Phaethon character (asteroid helper) + optional sunburn tint"""
    asteroid(c, x, y, s, t * spin / 0.6, a=a)
    if burn > 0:
        c.save(); c.translate(x, y); c.rotate(t * spin); c.scale(s, s)
        c.set_source_rgba(*SKIN, 0.55 * burn * a); c.save(); c.scale(1, 0.82); c.arc(0, 0, 108, 0, 2 * math.pi); c.restore(); c.fill()
        c.restore()


def fake_tail(c, x, y, s, t, k=1.0, col=SODIUM, ang=0.35, clip=False):
    """sodium tail behind the rock (orange-yellow); clip=True draws the 'clip-on' fake tail joke (a hair clip at the join)"""
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    L = 560 * eout(min(1, k))
    for wdt, al in ((110, 0.22), (60, 0.4), (24, 0.7)):
        g = cairo.LinearGradient(80, 0, 80 + L, 0); g.add_color_stop_rgba(0, *col, al); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.move_to(80, -wdt * 0.3); c.line_to(80 + L, -wdt); c.line_to(80 + L, wdt); c.line_to(80, wdt * 0.3); c.close_path(); c.fill()
    if clip:
        c.set_source_rgb(*PINK); rrect(c, 70, -34, 46, 68, 12); c.fill(); c.set_source_rgb(*WHITE); c.set_line_width(4); rrect(c, 70, -34, 46, 68, 12); c.stroke()
    c.restore()


def fizz(c, x, y, t, a=1.0, n=26, seed=8, spread=300, rise=420):
    r = np.random.default_rng(seed)
    for j in range(n):
        ph = (t * (0.8 + r.random()) + r.random()) % 1
        px = x + (r.random() - 0.5) * spread + 18 * math.sin(t * 6 + j); py = y - ph * rise
        rr = 6 + 14 * r.random()
        c.set_source_rgba(*SODIUM, a * (1 - ph) * 0.9); c.set_line_width(4); c.arc(px, py, rr, 0, 2 * math.pi); c.stroke()


def element_tile(c, x, y, t, k=1.0):
    if t <= 0: return
    s = back(min(1, t / 0.3)) * k
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.05)
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, -120, -130, 250, 270, 18); c.fill()
    c.set_source_rgb(*SODIUM); rrect(c, -130, -140, 250, 270, 18); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6); rrect(c, -130, -140, 250, 270, 18); c.stroke()
    text(c, "11", -95, -95, 36, col=INK, align="left")
    text(c, "Na", -5, 40, 130, col=INK)
    text(c, "SODIUM", -5, 105, 36, col=INK)
    c.restore()


def profile(c, t, reveal=0.0, y=330):
    """dating-app card: 'Comet, loves long tails' -> reveal swaps the photo for the REAL radar mugshot"""
    panel(c, 110, y, 860, 900, t, col=hexc("FFFFFF"), a=0.97, edge=PINK)
    if t <= 0.1: return
    a = ease((t - 0.1) / 0.2)
    px, py, pw, ph = 150, y + 40, 780, 560
    c.save(); rrect(c, px, py, pw, ph, 24); c.clip()
    c.set_source_rgb(*hexc("1A1040")); c.paint()
    if reveal < 0.5:
        for j in range(30):
            rr = np.random.default_rng(j); c.set_source_rgba(1, 1, 1, 0.7 * a); c.arc(px + rr.random() * pw, py + rr.random() * ph, 2 + 2 * rr.random(), 0, 2 * math.pi); c.fill()
        comet(c, px + 260, py + 330, 0.8, t, a=a, ang=-0.55)
        sparkle(c, px + 170, py + 200, 30, t, a)
    else:
        S = _img("mug.png"); k = max(pw / S.get_width(), ph / S.get_height())
        c.translate(px + pw / 2, py + ph / 2); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
        c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint()
    c.restore()
    if reveal < 0.5:
        text(c, "Totally a Comet, 23", 170, y + 680, 52, col=INK, align="left", alpha=a)
        text(c, "loves long, glowing tails", 170, y + 750, 40, col=(0.4, 0.38, 0.5), align="left", alpha=a)
    else:
        text(c, "Actually: an ASTEROID", 170, y + 680, 52, col=RED, align="left")
        text(c, "“The tail is real, I swear”", 170, y + 750, 40, col=(0.4, 0.38, 0.5), align="left")
    heart(c, 860, y + 830, 44, PINK, a)
    c.set_source_rgba(*INK, a); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(200, y + 800); c.line_to(260, y + 860); c.move_to(260, y + 800); c.line_to(200, y + 860); c.stroke()


def orbit_map(c, t, k=1.0, cy=800):
    """REAL Sun (SDO) + Mercury's orbit + Phaethon's long, skinny orbit diving inside it"""
    cx = 230
    S = _img("sun.png"); r = 95; kk = 2 * r * 1.35 / S.get_width()
    c.save(); c.arc(cx, cy, r * 1.15, 0, 2 * math.pi); c.clip(); c.translate(cx, cy); c.scale(kk, kk); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(k); c.restore()
    # Mercury's orbit (dashed circle) + real Mercury
    rm = 190; c.set_source_rgba(1, 1, 1, 0.6 * k); c.set_line_width(4); c.set_dash([12, 10]); c.arc(cx, cy, rm, 0, 2 * math.pi); c.stroke(); c.set_dash([])
    am = -1.2 + t * 0.9; mx, my = cx + rm * math.cos(am), cy + rm * math.sin(am)
    M = _img("mercury.png"); km = 2 * 26 / 350
    c.save(); c.arc(mx, my, 26, 0, 2 * math.pi); c.clip(); c.translate(mx, my); c.scale(km, km); c.translate(-180, -250)
    c.set_source_surface(M, 0, 0); c.paint_with_alpha(k); c.restore()
    text(c, "MERCURY", mx, my - 40, 30, col=WHITE, stroke=6, alpha=k)
    # Phaethon's orbit: ellipse with perihelion (~0.14 AU) inside Mercury (0.39 AU)
    a_, e_ = 470, 0.89; b_ = a_ * math.sqrt(1 - e_ ** 2); fcx = cx + a_ * e_   # Sun at the left focus
    c.save(); c.translate(fcx, cy); c.rotate(-0.0); c.scale(1, b_ / a_); c.arc(0, 0, a_, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*YELLOW, 0.85 * k); c.set_line_width(5); c.stroke()
    E = math.pi + 2.2 * math.sin(t * 0.55)    # swings through perihelion (E = pi)
    px, py = fcx + a_ * math.cos(E), cy + b_ * math.sin(E)
    return px, py


def thermometer(c, x, y, h, k, t):
    if t <= 0: return
    a = ease(t / 0.2)
    c.set_source_rgba(1, 1, 1, 0.95 * a); rrect(c, x - 40, y - h, 80, h + 30, 40); c.fill(); c.arc(x, y + 40, 70, 0, 2 * math.pi); c.fill()
    g = cairo.LinearGradient(0, y, 0, y - h); g.add_color_stop_rgb(0, *RED); g.add_color_stop_rgb(1, *YELLOW)
    c.set_source(g); c.arc(x, y + 40, 52, 0, 2 * math.pi); c.fill()
    hh = (h - 30) * min(1, k); rrect(c, x - 22, y - hh, 44, hh + 40, 22); c.fill()


def calendar(c, x, y, t):
    if t <= 0: return
    k = back(min(1, t / 0.3))
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(-0.05)
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, -200, -200, 420, 430, 30); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -210, -215, 420, 430, 30); c.fill()
    c.set_source_rgb(*PINK); rrect(c, -210, -215, 420, 120, 30); c.fill(); c.rectangle(-210, -135, 420, 40); c.fill()
    text(c, "DECEMBER", 0, -135, 54, col=WHITE)
    text(c, "13", 0, 90, 200, col=INK)
    text(c, "SUN NIGHT", 0, 170, 46, col=PINK)
    c.restore()


def black_hole(c, x, y, r, t, a=1.0):
    for i in range(8, 0, -1):
        c.set_source_rgba(*hexc("FF9A3C"), 0.07 * a * (1 + 0.3 * math.sin(t * 4 + i))); c.arc(x, y, r * (1 + i * 0.16), 0, 2 * math.pi); c.fill()
    c.save(); c.translate(x, y); c.scale(1, 0.3); c.set_source_rgba(*hexc("FFC46B"), 0.9 * a); c.set_line_width(r * 0.25); c.arc(0, 0, r * 1.6, 0, 2 * math.pi); c.stroke(); c.restore()
    c.set_source_rgba(0, 0, 0, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(x, y); c.scale(1, 0.3); c.set_source_rgba(*hexc("FFE0A0"), a); c.set_line_width(r * 0.18); c.arc(0, 0, r * 1.6, 0, math.pi); c.stroke(); c.restore()


def notes(c, x, y, t, a=1.0, n=6):
    for j in range(n):
        ph = (t * 0.7 + j / n) % 1; px = x + (j - n / 2) * 70 + 40 * math.sin(t * 3 + j); py = y - ph * 380
        al = a * min(1, 4 * (1 - ph))
        c.set_source_rgba(*[YELLOW, CYAN, PINK][j % 3], al)
        c.save(); c.translate(px, py); c.scale(1, 0.75); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_line_width(6); c.move_to(px + 16, py); c.line_to(px + 16, py - 70); c.line_to(px + 44, py - 55); c.stroke()


def shampoo(c, x, y, s, t, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    c.set_source_rgb(*CYAN); rrect(c, -90, -150, 180, 300, 40); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*WHITE); rrect(c, -50, -210, 100, 64, 12); c.fill(); c.set_source_rgb(*INK); rrect(c, -50, -210, 100, 64, 12); c.stroke()
    c.set_source_rgb(*WHITE); rrect(c, -74, -80, 148, 150, 14); c.fill()
    text(c, "ANTI", 0, -30, 34, col=INK); text(c, "DANDRUFF", 0, 15, 26, col=PINK); text(c, "for rocks", 0, 52, 22, col=INK)
    c.restore()


def flakes(c, x, y, t, a=1.0, n=22, seed=4, w=260, fall=520):
    r = np.random.default_rng(seed)
    for j in range(n):
        ph = (t * (0.6 + 0.5 * r.random()) + r.random()) % 1
        px = x + (r.random() - 0.5) * w + 20 * math.sin(t * 4 + j); py = y + ph * fall
        c.save(); c.translate(px, py); c.rotate(t * 3 + j); c.set_source_rgba(0.85, 0.8, 0.72, a * (1 - ph * 0.6))
        c.rectangle(-7, -4, 14, 8); c.fill(); c.restore()






# ================= WHAT IF POV 001: "You jump into Jupiter" (following NASA's Galileo probe, 7 Dec 1995) =================
CRED_GLOBE = "Image: NASA/JPL-Caltech/SwRI/MSSS/Kevin M. Gill (CC BY)"
CRED_PROBE = "Art: NASA Ames (Galileo probe descent)"
JCOL = [hexc("F1E2C6"), hexc("E2B888"), hexc("C9875A"), hexc("9C5A3C"), hexc("6A3A2E")]          # ammonia / NH4SH / water cloud tones
HOTC = [hexc("FFF3B0"), hexc("FFB13C"), hexc("FF6A1A"), hexc("C8321A"), hexc("6A1410")]
DEEPC = [hexc("5A4488"), hexc("46347A"), hexc("3A2C6A"), hexc("4E3C80"), hexc("33285E")]
METALC = [hexc("E8EEF6"), hexc("A8B4C8"), hexc("6C7890"), hexc("A8B4C8"), hexc("3C465A")]
SUIT = hexc("F6F4FA"); VISOR = hexc("3DD6FF"); GLOBE_C = (680, 676, 505)   # globe centre/radius inside jupiter.png (1400 px)


def globe(c, cx, cy, r, t, a=1.0, rot=0.0):
    S = _img("jupiter.png"); gx, gy, gr = GLOBE_C; k = r / gr
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(k, k); c.translate(-gx, -gy)
    c.arc(gx, gy, gr, 0, 2 * math.pi); c.clip()
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def tunnel(c, t, cols, speed=1.0, cx=W / 2, cy=860, glow=0.0):
    """falling-through-the-clouds tunnel: concentric rings rushing outward (the reference's ring shot, Jupiter colours)"""
    n = 9; ph = (t * 0.55 * speed) % 1.0
    for j in range(n, -1, -1):
        u = (j + ph) / n; r = 60 + (u ** 2.2) * 1500
        col = cols[(j + int(t * 0.55 * speed)) % len(cols)]
        c.set_source_rgb(*col); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    if glow > 0:
        g = cairo.RadialGradient(cx, cy, 30, cx, cy, 900); g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.85 * glow); g.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
        c.set_source(g); c.paint()
    # drifting cloud specks everywhere (texture for the edge check + depth)
    rs = np.random.default_rng(21)
    for j in range(150):
        x = rs.random() * W; y0 = rs.random() * H; sp = 40 + 120 * rs.random()
        y = (y0 - t * sp * speed) % H; r_ = 3 + 6 * rs.random()
        c.set_source_rgba(1, 1, 1, 0.22 + 0.25 * rs.random()); c.arc(x, y, r_, 0, 2 * math.pi); c.fill()
    # speed lines
    rr = np.random.default_rng(3)
    for j in range(28):
        an = rr.random() * 2 * math.pi; p = (t * (1.2 + rr.random()) * speed + rr.random()) % 1
        r0 = 200 + p * 900; L = 60 + 160 * p
        c.set_source_rgba(1, 1, 1, 0.35 * p); c.set_line_width(4); c.move_to(cx + math.cos(an) * r0, cy + math.sin(an) * r0)
        c.line_to(cx + math.cos(an) * (r0 + L), cy + math.sin(an) * (r0 + L)); c.stroke()


def astro(c, x, y, s, t, flail=1.0, rot=0.0, chute=0.0, fire=0.0, panic=0.0, sad=0.0, wave=0.0):
    """original cartoon astronaut (Orbit Gossip's faller): white suit, cyan visor, pink backpack stripe"""
    if chute > 0:
        k = back(min(1, chute)); c.save(); c.translate(x, y - 250 * s * k); c.scale(s * k, s * k)
        c.set_source_rgb(*PINK); c.arc(0, 0, 200, math.pi, 2 * math.pi); c.close_path(); c.fill()
        for j in range(4): c.set_source_rgb(*(YELLOW if j % 2 else WHITE)); c.move_to(-200 + j * 100, 0); c.curve_to(-170 + j * 100, -150, -130 + j * 100, -170, -100 + j * 100 + 0, -190 + 0 * j); c.line_to(-100 + j * 100, 0); c.close_path(); c.fill()
        c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3)
        for sx in (-200, -100, 100, 200): c.move_to(sx, 0); c.line_to(0, 230); c.stroke()
        c.restore()
    c.save(); c.translate(x, y); c.rotate(rot + 0.08 * math.sin(t * 3) * flail); c.scale(s, s)
    if fire > 0:
        for i in range(6, 0, -1):
            c.set_source_rgba(1, 0.55 + 0.07 * i, 0.15, 0.10 * fire); c.arc(0, 10, 150 + i * 22 + 10 * math.sin(t * 20 + i), 0, 2 * math.pi); c.fill()
    w1 = math.sin(t * 9) * 0.5 * flail
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):   # arms up, flailing
        c.set_source_rgb(*SUIT); c.set_line_width(34)
        ang = -2.2 + 0.35 * sx * w1 if sx < 0 else -0.95 + 0.35 * w1
        if wave and sx > 0: ang = -1.2 + 0.6 * math.sin(t * 10)
        c.move_to(sx * 48, -30); c.line_to(sx * 48 + math.cos(ang) * 95, -30 + math.sin(ang) * 95); c.stroke()
        c.set_source_rgb(*PINK); c.arc(sx * 48 + math.cos(ang) * 100, -30 + math.sin(ang) * 100, 20, 0, 2 * math.pi); c.fill()
    for sx in (-1, 1):   # legs kicking
        c.set_source_rgb(*SUIT); c.set_line_width(36); a2 = math.pi / 2 + sx * (0.35 + 0.25 * math.sin(t * 8 + sx) * flail)
        c.move_to(sx * 26, 60); c.line_to(sx * 26 + math.cos(a2) * 100, 60 + math.sin(a2) * 100); c.stroke()
        c.set_source_rgb(*INK); c.arc(sx * 26 + math.cos(a2) * 108, 60 + math.sin(a2) * 108, 22, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*SUIT); rrect(c, -62, -50, 124, 130, 40); c.fill()
    c.set_source_rgb(*PINK); c.rectangle(-62, 20, 124, 18); c.fill()
    c.set_source_rgb(*CYAN); c.arc(0, -5, 12, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*SUIT); c.arc(0, -105, 70, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hexc("C9C6D6")); c.set_line_width(5); c.arc(0, -105, 70, 0, 2 * math.pi); c.stroke()
    g = cairo.LinearGradient(-40, -140, 40, -70); g.add_color_stop_rgb(0, *VISOR); g.add_color_stop_rgb(1, *hexc("1E6FD8"))
    c.set_source(g); rrect(c, -50, -140, 100, 70, 30); c.fill()
    c.set_source_rgb(*INK)   # face inside the visor
    ey = -112
    if panic > 0:
        for sx in (-1, 1): c.arc(sx * 18, ey, 9, 0, 2 * math.pi); c.fill()
        c.arc(0, -86, 11 * panic + 3, 0, 2 * math.pi); c.fill()
    elif sad > 0:
        for sx in (-1, 1): c.arc(sx * 18, ey, 6, 0, 2 * math.pi); c.fill()
        c.set_line_width(5); c.arc(0, -78, 14, math.pi * 1.15, math.pi * 1.85); c.stroke()
    else:
        for sx in (-1, 1): c.arc(sx * 18, ey, 7, 0, 2 * math.pi); c.fill()
        c.set_line_width(5); c.arc(0, -96, 14, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.7); c.arc(-26, -128, 9, 0, 2 * math.pi); c.fill()
    c.restore()


def hud(c, gt, depth=None, speed=None, clock=None, temp=None, y=275):
    """mission-control readout bar under the badge (big numbers, like the reference)"""
    items = [(lab, v) for lab, v in (("DEPTH", depth), ("SPEED", speed), ("TIME", clock), ("HEAT", temp)) if v is not None]
    if not items: return
    n = len(items); wcol = 960 / n
    c.set_source_rgba(*INK, 0.82); rrect(c, 60, y, 960, 150, 26); c.fill()
    c.set_source_rgba(*CYAN, 0.9); c.set_line_width(4); rrect(c, 60, y, 960, 150, 26); c.stroke()
    for j, (lab, v) in enumerate(items):
        cx = 60 + wcol * (j + 0.5)
        text(c, lab, cx, y + 46, 34, col=CYAN)
        text(c, v, cx, y + 116, 66 if len(v) < 11 else 54, col=YELLOW if lab != "HEAT" else hexc("FF8A3C"), stroke=6)


def mi(v): return "{:,} MI".format(int(round(v)))


def scale_card(c, x, y, t, k=1.0):
    if t <= 0: return
    e = back(min(1, t / 0.3)); c.save(); c.translate(x, y); c.scale(e, e)
    c.set_source_rgba(0, 0, 0, 0.4); rrect(c, -170, -110, 350, 230, 30); c.fill()
    c.set_source_rgb(*CREAM); rrect(c, -180, -120, 360, 230, 30); c.fill()
    c.set_source_rgb(*INK); rrect(c, -120, -90, 240, 90, 14); c.fill()
    text(c, "× " + "{:.1f}".format(lerp(1.0, 2.4, eout(min(1, t / 0.8)))), 0, -24, 60, col=hexc("6CFF9A"))
    text(c, "YOUR WEIGHT", 0, 70, 38, col=INK)
    c.restore()


def wind_streaks(c, t, a=1.0):
    rr = np.random.default_rng(11)
    for j in range(40):
        y = 300 + rr.random() * 1100; p = (t * (1.8 + 2 * rr.random()) + rr.random()) % 1
        x = -300 + p * 1700; L = 160 + 220 * rr.random()
        c.set_source_rgba(1, 1, 1, 0.55 * a * math.sin(p * math.pi)); c.set_line_width(5); c.move_to(x, y); c.line_to(x + L, y - 30); c.stroke()


def radio(c, x, y, t, bars):
    c.save(); c.translate(x, y)
    c.set_source_rgba(*INK, 0.85); rrect(c, -150, -120, 300, 200, 24); c.fill()
    for j in range(5):
        on = j < bars; c.set_source_rgb(*(hexc("6CFF9A") if on else hexc("4A3A6A"))); c.rectangle(-100 + j * 44, 40 - (j + 1) * 26, 30, (j + 1) * 26); c.fill()
    text(c, "SIGNAL" if bars > 0 else "NO SIGNAL", 0, 70, 34, col=WHITE if bars > 0 else RED)
    c.restore()


def metal_ocean(c, t, k=1.0):
    g = cairo.LinearGradient(0, 700, 0, 1400); g.add_color_stop_rgba(0, *hexc("DDE6F2"), k); g.add_color_stop_rgba(1, *hexc("3C465A"), k)
    c.set_source(g); c.move_to(0, 1400)
    for j in range(28): c.line_to(j * 40, 820 + 26 * math.sin(j * 0.6 + t * 2.5))
    c.line_to(W, 1400); c.close_path(); c.fill()
    for j in range(9):
        x = (j * 137 + t * 90) % W; c.set_source_rgba(1, 1, 1, 0.75 * k); c.set_line_width(6); c.move_to(x, 900 + j * 40); c.line_to(x + 70, 900 + j * 40); c.stroke()


def pov_banner(c, t, y=300, size=56):
    if t <= 0: return
    sticker(c, "WHAT IF? · POV", W / 2, y, size, t, bg=CYAN, fg=INK, outline=PINK, ang=-0.03)


def hook(c, t, tt_sticker):
    globe(c, W / 2, 900, 470, t, rot=0.02 * t)
    sticker(c, "JUMP INTO JUPITER?!", W / 2, 1270, 100, tt_sticker, bg=PINK, ang=-0.04)


# ---------------- scenes ----------------
def s0(c, t, d):   # F What if you jumped into Jupiter? Good news: NASA already tried it.
    TJ = wt(0, "jumped", 0.73); TG = wt(0, "good", 2.41); TN = wt(0, "nasa", 3.45)
    background(c, t)
    if t < TN - 0.15:
        hook(c, t, t + 0.5)
        # diving board + astronaut jumps at "jumped"
        c.set_source_rgb(*CREAM); rrect(c, 660, 560, 360, 26, 10); c.fill(); c.set_source_rgb(*PINK); c.rectangle(960, 586, 26, 120); c.fill()
        if t < TJ - 0.1: astro(c, 760, 430, 0.75, t, flail=0.2, wave=1)
        else:
            tt = t - TJ + 0.1; x = lerp(760, W / 2, min(1, tt / 0.9)); y = 430 - 260 * tt + 520 * tt * tt
            astro(c, x, min(y, 1100), 0.75, t, flail=1.0, panic=1.0, rot=-0.6 * min(1, tt))
        if t > 0.55: chip(c, "POV: YOU", 240, 480, t - 0.55, bg=INK, fg=YELLOW, size=50)
        if t > TG - 0.1: sticker(c, "GOOD NEWS...", W / 2, 1100, 80, t - TG + 0.1, bg=YELLOW, fg=INK, outline=PINK, ang=0.04, maxw=560)
        tag(c, CRED_GLOBE, t - 0.9, y=1350, x=70)
    else:
        tt = t - TN + 0.15
        img_box(c, "probe.png", 40, 300, 1000, 1060, zoom=1.05 + 0.02 * t, edge=YELLOW, fx=0.45)
        stamp(c, "NASA ALREADY DID IT", W / 2, 1220, tt, col=YELLOW, size=78, ang=-0.07)
        tag(c, CRED_PROBE, tt - 0.2, y=1350, x=70)
    if t > 0.45: pov_banner(c, t - 0.45, y=300)


def s1(c, t, d):   # M Someone actually jumped?!
    background(c, t)
    camera_flashes(c, t)
    img_box(c, "probe.png", 140, 380, 800, 800, zoom=1.6, fx=0.62, fy=0.45, edge=PINK)
    sticker(c, "SOMEONE JUMPED?!", W / 2, 1260, 96, t + 0.1, bg=PINK, ang=0.04)
    chip(c, "GALILEO PROBE · 1995", W / 2, 400, t - 0.3, bg=INK, fg=YELLOW, size=44)


def s2(c, t, d):   # F In 1995, the Galileo probe dove in at 106,000 mph. So that's your speed.
    TG = wt(2, "galileo", 1.72); TH = wt(2, "hundred", 3.77); TY = wt(2, "your", 7.16)
    background(c, t)
    if t < TY - 0.2:
        globe(c, W / 2, 1150, 700, t)
        # probe streaks in as a fireball toward the cloud tops
        if t > TG - 0.2:
            tt = t - TG + 0.2; px = lerp(1150, 560, eout(min(1, tt / 2.0))); py = lerp(380, 640, eout(min(1, tt / 2.0)))
            for i in range(8, 0, -1): c.set_source_rgba(1, 0.7, 0.3, 0.05 * i); c.arc(px + i * 22, py - i * 9, 30 + i * 6, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*hexc("FFE9B0")); c.arc(px, py, 26, 0, 2 * math.pi); c.fill()
            chip(c, "GALILEO PROBE", px + 40, py - 90, tt, bg=INK, fg=YELLOW, size=40)
        sticker(c, "DEC 7, 1995", W / 2, 430, 84, t + 0.1, bg=INK, fg=YELLOW, outline=PINK, ang=-0.03, maxw=600)
        if t > TH - 0.1:
            tt = t - TH + 0.1
            panel(c, 110, 1030, 860, 200, tt, col=INK, a=0.9, edge=YELLOW)
            text(c, counter(tt, 0, 106000, 1.6), 400, 1170, 110, col=YELLOW, stroke=10)
            text(c, "MPH", 820, 1160, 60, col=WHITE)
            chip(c, "170,000 KM/H", 760, 1050, tt - 0.6, bg=CYAN, fg=INK, size=36, edge=INK)
        tag(c, CRED_GLOBE + " · Source: NASA", t - 0.3, y=1350, x=70)
    else:
        tt = t - TY + 0.2
        tunnel(c, t, JCOL, speed=2.2)
        astro(c, W / 2, 880, 1.05, t, panic=1.0)
        hud(c, t, speed="106,000 MPH", depth="0 MI")
        sticker(c, "YOUR SPEED", W / 2, 1240, 96, tt, bg=PINK, ang=-0.03)


def s3(c, t, d):   # M Cool. Very cool. So where do I land?
    TW = wt(3, "where", 2.60)
    background(c, t)
    tunnel(c, t, JCOL, speed=2.2)
    astro(c, W / 2, 880, 1.05, t, flail=0.5, sad=1.0 if t < TW else 0, panic=1.0 if t > TW else 0)
    hud(c, t, speed="106,000 MPH", depth=mi(lerp(0, 5, t / d)))
    if t < TW - 0.1: sticker(c, "COOL. VERY COOL.", W / 2, 1240, 90, t + 0.1, bg=INK, fg=YELLOW, outline=PINK, ang=-0.03)
    else: sticker(c, "WHERE DO I LAND?!", W / 2, 1240, 92, t - TW + 0.1, bg=PINK, ang=0.03)


def s4(c, t, d):   # F You don't. Jupiter has no solid surface. Just clouds, all the way down.
    TJ = wt(4, "jupiter", 1.32); TS = wt(4, "solid", 2.36); TC = wt(4, "clouds", 4.04)
    background(c, t)
    if t < TC - 0.15:
        img_box(c, "clouds.png", 40, 300, 1000, 1080, zoom=1.45 + 0.06 * t, fx=0.66, fy=0.58, edge=YELLOW)
        if t > TS - 0.1:
            stamp(c, "NO SOLID SURFACE", W / 2, 900, t - TS + 0.1, col=RED, size=86, ang=-0.08)
        else:
            sticker(c, "YOU DON'T.", W / 2, 900, 110, t + 0.1, bg=PINK, ang=-0.04)
        tag(c, CRED_GLOBE + " · Source: NASA Science", t - 0.3, y=1350, x=70)
    else:
        tt = t - TC + 0.15
        tunnel(c, t, JCOL, speed=1.6)
        astro(c, W / 2, 880, 1.0, t, panic=1.0)
        hud(c, t, speed="106,000 MPH", depth=mi(lerp(5, 20, tt / 2)))
        sticker(c, "CLOUDS ALL THE WAY DOWN", W / 2, 1240, 80, tt, bg=YELLOW, fg=INK, outline=PINK, ang=0.03)


def s5(c, t, d):   # M So I'm skydiving forever. Love that for me.
    TL = wt(5, "love", 2.52)
    background(c, t)
    tunnel(c, t, JCOL, speed=1.4)
    astro(c, W / 2, 880, 1.05, t, flail=0.3, rot=t * 1.2)
    hud(c, t, speed="106,000 MPH", depth=mi(lerp(20, 30, t / d)))
    if t > 0.8: burst(c, "FOREVER", 860, 620, 130, t - 0.8, size=40)
    if t < TL - 0.1: sticker(c, "SKYDIVING FOREVER", W / 2, 1240, 88, t + 0.05, bg=PINK, ang=-0.03)
    else: sticker(c, "LOVE THAT FOR ME", W / 2, 1240, 88, t - TL + 0.1, bg=YELLOW, fg=INK, outline=PINK, ang=0.03)


def s6(c, t, d):   # F First, the air hits you so hard it glows almost three times hotter than the surface of the Sun.
    TH = wt(6, "hard", 1.44); TG = wt(6, "glows", 2.09); TS = wt(6, "sun", 4.96)
    background(c, t)
    g = ease((t - TH + 0.2) / 0.6)
    tunnel(c, t, HOTC if t > TG - 0.2 else JCOL, speed=2.4, glow=0.6 * g)
    astro(c, W / 2, 880, 1.0, t, panic=1.0, fire=g)
    temp = int(lerp(0, 28832, eout(max(0, t - TG + 0.2) / 2.2)))
    hud(c, t, speed="106,000 MPH", temp="{:,}°F".format(temp))
    if t > TG - 0.1: chip(c, "16,000°C", 820, 520, t - TG + 0.1, bg=hexc("FF6A1A"), fg=WHITE, size=44, edge=YELLOW)
    if t > TS - 0.6:
        tt = t - TS + 0.6
        disc_img(c, "sun.png", 220, 560, 90 * back(min(1, tt / 0.3))) if os.path.exists("sun.png") else None
        sticker(c, "≈3× THE SUN'S SURFACE", W / 2, 1240, 80, tt, bg=hexc("FF6A1A"), outline=YELLOW, ang=-0.03)
    else:
        sticker(c, "THE AIR HITS BACK", W / 2, 1240, 88, t - TH + 0.2, bg=INK, fg=YELLOW, outline=PINK, ang=-0.03)
    tag(c, "Source: NASA (Galileo probe entry)", t - 0.3, y=1350, x=70)


def disc_img(c, name, cx, cy, r, a=1.0, rot=0.0):
    S = _img(name); k = 2 * r / S.get_width()
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def s7(c, t, d):   # M Sunscreen is not gonna cover that.
    background(c, t)
    tunnel(c, t, HOTC, speed=2.4, glow=0.5)
    astro(c, W / 2 + 120, 900, 0.75, t, panic=1.0, fire=1.0)
    # sunscreen bottle
    k = back(min(1, (t + 0.1) / 0.3)); c.save(); c.translate(280, 860); c.rotate(-0.2); c.scale(k, k)
    c.set_source_rgb(*YELLOW); rrect(c, -80, -160, 160, 300, 40); c.fill(); c.set_source_rgb(*PINK); c.rectangle(-30, -210, 60, 60); c.fill()
    text(c, "SPF", 0, -40, 56, col=INK); text(c, "50", 0, 40, 80, col=PINK); c.restore()
    if t > 0.9: stamp(c, "NOPE", 280, 860, t - 0.9, col=RED, size=110, ang=-0.2)
    sticker(c, "SUNSCREEN WON'T COVER IT", W / 2, 1240, 80, t + 0.05, bg=INK, fg=YELLOW, outline=PINK, ang=0.03)
    hud(c, t, speed="106,000 MPH", temp="28,832°F")


def s8(c, t, d):   # F Then your parachute pops, and you weigh about 2.4 times more than on Earth.
    TP = wt(8, "parachute", 0.73); TW = wt(8, "weigh", 2.05)
    background(c, t)
    sp = 1.0 if t < TP else lerp(1.0, 0.25, eout(min(1, (t - TP) / 0.8)))
    tunnel(c, t, JCOL, speed=2.0 * sp)
    astro(c, W / 2, 920, 0.8, t, flail=0.3, chute=(t - TP + 0.15) / 0.35 if t > TP - 0.15 else 0)
    spd = int(lerp(106000, 270, eout(min(1, max(0, t - TP) / 1.2))))
    hud(c, t, speed="{:,} MPH".format(spd), depth=mi(lerp(30, 40, t / d)))
    if t > TP - 0.1 and t < TW - 0.1: sticker(c, "POP!", 800, 560, 100, t - TP + 0.1, bg=YELLOW, fg=INK, outline=PINK, ang=0.1, maxw=360)
    if t > TW - 0.15:
        scale_card(c, 820, 1050, t - TW + 0.15)
        sticker(c, "2.4× HEAVIER", W / 2, 1270, 92, t - wt(8, "two", 2.61) + 0.1, bg=PINK, ang=-0.03)
    tag(c, "Source: NASA (gravity at Jupiter's cloud tops)", t - 0.3, y=1350, x=70)


def s9(c, t, d):   # M Great. I'm falling AND I gained weight.
    TF = wt(9, "falling", 1.44); TG = wt(9, "gained", 2.57)
    background(c, t)
    tunnel(c, t, JCOL, speed=0.5)
    astro(c, W / 2, 920, 0.8, t, flail=0.2, chute=1.0, sad=1.0)
    hud(c, t, speed="270 MPH", depth=mi(lerp(40, 45, t / d)))
    if t > TF - 0.1: chip(c, "FALLING ✓", 300, 620, t - TF + 0.1, bg=INK, fg=WHITE, size=46, edge=CYAN) if False else chip(c, "FALLING", 280, 620, t - TF + 0.1, bg=INK, fg=WHITE, size=46, edge=CYAN)
    if t > TG - 0.1: chip(c, "+ WEIGHT", 800, 620, t - TG + 0.1, bg=PINK, fg=WHITE, size=46, edge=YELLOW)
    sticker(c, "GREAT.", W / 2, 1240, 110, t - 0.3, bg=INK, fg=YELLOW, outline=PINK, ang=-0.04, maxw=500)


def s10(c, t, d):  # F Winds hit half a mile per second. And look over there: a storm wider than the whole Earth.
    TL = wt(10, "look", 2.81); TS = wt(10, "storm", 4.21)
    background(c, t)
    if t < TL - 0.15:
        tunnel(c, t, JCOL, speed=0.6)
        wind_streaks(c, t, a=1.0)
        astro(c, W / 2 + 60 * math.sin(t * 6), 920, 0.8, t, flail=1.0, chute=1.0, rot=0.3 * math.sin(t * 5), panic=1.0)
        hud(c, t, speed="270 MPH", depth=mi(lerp(45, 50, t / d)))
        sticker(c, "WINDS: ½ MILE / SECOND", W / 2, 1240, 80, t + 0.1, bg=CYAN, fg=INK, outline=PINK, ang=-0.03)
        tag(c, "Source: NASA (Galileo probe winds ~640 m/s)", t - 0.3, y=1350, x=70)
    else:
        tt = t - TL + 0.15
        # zoom into the Great Red Spot area of the real Juno globe (right side of PIA22946)
        q = eout(min(1, tt / 1.5)); S = _img("jupiter.png")
        img_box(c, "jupiter.png", 40, 300, 1000, 1080, zoom=lerp(1.0, 1.9, q), fx=lerp(0.5, 0.74, q), fy=lerp(0.5, 0.33, q), edge=YELLOW)
        if t > TS - 0.15:
            ring_pulse(c, W / 2, 840, 220, t, col=PINK)
            sticker(c, "STORM WIDER THAN EARTH", W / 2, 1240, 80, t - TS + 0.15, bg=PINK, ang=0.03)
            chip(c, "GREAT RED SPOT", W / 2, 520, t - TS + 0.15, bg=INK, fg=YELLOW, size=48)
        else:
            sticker(c, "LOOK OVER THERE", W / 2, 1240, 88, tt, bg=INK, fg=YELLOW, outline=PINK, ang=-0.03)
        tag(c, CRED_GLOBE, tt - 0.3, y=1350, x=70)


def ring_pulse(c, cx, cy, r, t, col=YELLOW, a=1.0):
    ph = (t * 1.2) % 1
    c.set_source_rgba(*col, a * (1 - ph)); c.set_line_width(10); c.arc(cx, cy, r * (0.9 + 0.25 * ph), 0, 2 * math.pi); c.stroke()


def s11(c, t, d):  # M Jupiter does not do anything small, huh?
    background(c, t)
    globe(c, W / 2, 820, 400, t)
    # tiny Earth next to it (drawn) for scale: Jupiter is 11x wider
    k = back(min(1, (t + 0.05) / 0.3)); c.set_source_rgb(*hexc("2E6BFF")); c.arc(170, 520, 36 * k, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hexc("2FBF71")); c.arc(162, 512, 16 * k, 0, 2 * math.pi); c.fill()
    text(c, "EARTH", 170, 600, 34, col=WHITE, stroke=6, alpha=ease(t / 0.3))
    sticker(c, "NOTHING SMALL", W / 2, 1260, 100, t + 0.05, bg=PINK, ang=-0.04)
    chip(c, "11× WIDER THAN EARTH", W / 2, 400, t - 0.5, bg=INK, fg=YELLOW, size=44)
    tag(c, "Jupiter: NASA/JPL-Caltech/SwRI/MSSS/K. M. Gill (CC BY) · Earth drawn", t - 0.3, y=1350, x=70)


def s12(c, t, d):  # F 58 minutes in, about 112 miles down, the pressure is 23x Earth's. Galileo's radio goes silent.
    TM = wt(12, "fifty", 0.11); TD = wt(12, "hundred", 2.08); TP = wt(12, "pressure", 4.25); TR = wt(12, "radio", 7.79); TSI = wt(12, "silent", 8.59)
    background(c, t)
    dark = ease(t / 6.0)
    tunnel(c, t, JCOL if dark < 0.5 else DEEPC, speed=0.6)
    c.set_source_rgba(0.05, 0.02, 0.12, 0.2 * dark); c.paint()
    sq = 1 - 0.15 * ease((t - TP + 0.2) / 1.0)
    c.save(); c.translate(W / 2, 920); c.scale(1 / sq * 0.8 + 0.2 * sq, sq); c.translate(-W / 2, -920)
    astro(c, W / 2, 920, 0.8, t, flail=0.2, chute=1.0, panic=1.0)
    c.restore()
    clock = "{:02d}:00".format(int(lerp(5, 58, eout(min(1, t / 1.2)))))
    hud(c, t, clock=clock + " MIN", depth=mi(lerp(50, 112, eout(min(1, max(0, t - TD + 0.2) / 1.2)))), speed=None)
    if t > TP - 0.15 and t < TR - 0.2:
        sticker(c, "PRESSURE: 23× EARTH", W / 2, 1240, 84, t - TP + 0.15, bg=PINK, ang=-0.03)
    if t > TR - 0.2:
        radio(c, 820, 620, t, bars=max(0, 5 - int((t - TR + 0.2) / 0.18)))
        if t > TSI - 0.1: stamp(c, "SIGNAL LOST", W / 2, 1240, t - TSI + 0.1, col=RED, size=90, ang=-0.06)
    elif t < TP - 0.15:
        sticker(c, "58 MINUTES IN", W / 2, 1240, 92, t + 0.1, bg=INK, fg=YELLOW, outline=PINK, ang=-0.03)
    tag(c, "Source: NASA Science (Galileo probe: 58 min of data, 22.7 atm)", t - 0.3, y=1350, x=70)


def s13(c, t, d):  # M Rest in peace, little buddy.
    background(c, t, dim=0.6)
    img_box(c, "probe.png", 140, 470, 800, 640, zoom=1.7, fx=0.62, fy=0.5, edge=WHITE, a=0.9)
    c.set_source_rgba(0, 0, 0, 0.25); rrect(c, 140, 470, 800, 640, 26); c.fill()
    text(c, "GALILEO PROBE", W / 2, 1180, 60, col=WHITE, stroke=8, alpha=ease(t / 0.3))
    text(c, "1995 · 58 MIN OF DATA", W / 2, 1255, 46, col=YELLOW, stroke=6, alpha=ease((t - 0.3) / 0.3))
    sticker(c, "R.I.P. LITTLE BUDDY", W / 2, 380, 84, t + 0.1, bg=PURPLE, outline=CYAN, ang=-0.03)


def s14(c, t, d):  # F And deeper down, hydrogen gets squeezed into an ocean of liquid metal.
    TH = wt(14, "hydrogen", 1.30); TO = wt(14, "ocean", 3.24)
    background(c, t)
    tunnel(c, t, DEEPC if t < TO - 0.3 else METALC, speed=0.9)
    if t > TO - 0.3: metal_ocean(c, t, k=ease((t - TO + 0.3) / 0.5))
    astro(c, W / 2, 720, 0.7, t, flail=0.4, panic=1.0)
    hud(c, t, depth="DEEPER")
    if t > TH - 0.1 and t < TO - 0.2:
        # H atoms squeezed together
        k = ease((t - TH + 0.1) / 0.8)
        for j in range(5):
            x = lerp(200 + j * 170, 430 + j * 55, k); c.set_source_rgb(*CYAN); c.arc(x, 1100, 46, 0, 2 * math.pi); c.fill(); text(c, "H", x, 1118, 50, col=INK)
    if t > TO - 0.15: sticker(c, "LIQUID METAL OCEAN", W / 2, 1240, 88, t - TO + 0.15, bg=hexc("A8B4C8"), fg=INK, outline=PINK, ang=-0.03)
    else: sticker(c, "DEEPER DOWN...", W / 2, 1240, 92, t + 0.05, bg=INK, fg=YELLOW, outline=PINK, ang=-0.03)
    tag(c, "Scene drawn · Source: NASA (liquid metallic hydrogen)", t - 0.3, y=1350, x=70)


def s15(c, t, d):  # M An ocean of metal. I'm not even surprised anymore.
    TN = wt(15, "not", 1.88)
    background(c, t)
    tunnel(c, t, METALC, speed=0.5)
    metal_ocean(c, t)
    astro(c, W / 2, 700, 0.7, t, flail=0.0, sad=1.0)
    if t < TN - 0.1: sticker(c, "AN OCEAN OF METAL", W / 2, 1240, 88, t + 0.05, bg=PINK, ang=-0.03)
    else: sticker(c, "NOT EVEN SURPRISED", W / 2, 1240, 88, t - TN + 0.1, bg=INK, fg=YELLOW, outline=PINK, ang=0.03)


def s16(c, t, d):  # F What if, on Orbit Gossip. Meanwhile, Galileo? He's part of Jupiter now.
    TM = wt(16, "meanwhile", 2.68); TP = wt(16, "part", 4.60)
    background(c, t)
    if t < TM - 0.1:
        sticker(c, "WHAT IF?", W / 2, 560, 150, t + 0.1, bg=CYAN, fg=INK, outline=PINK, ang=-0.05)
        sticker(c, "ON ORBIT GOSSIP", W / 2, 780, 90, t - 0.9, bg=PINK, ang=0.03)
        astro(c, W / 2, 1120, 0.7, t, flail=0.2, wave=1)
    else:
        tt = t - TM + 0.1
        hook(c, t, 0 if t < TP - 0.1 else t - TP + 0.1)
        if t < TP - 0.1: sticker(c, "MEANWHILE, GALILEO?", W / 2, 1270, 86, tt, bg=PURPLE, outline=CYAN, ang=-0.04)
        else: chip(c, "PART OF JUPITER NOW", W / 2, 520, t - TP + 0.1, bg=INK, fg=YELLOW, size=50)
        pov_banner(c, tt, y=300)
        tag(c, CRED_GLOBE, tt - 0.3, y=1350, x=70)


def s_end(c, t, d):
    background(c, t)
    end_card_logo(c, t, W / 2, 700, 250, LOGO)
    sticker(c, "FOLLOW", W / 2, 1060, 110, t - 0.3, ang=-0.04)
    if t > 0.5: text(c, "More WHAT IF? POVs coming", W / 2, 1200, 42, col=YELLOW, stroke=8, alpha=ease((t - 0.5) / 0.3))
    if t > 0.7: text(c, "@orbit.gossip", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - 0.7) / 0.3))


SCENES = {i: f for i, f in enumerate([s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16])}
SCENES[NSC] = s_end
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
    s = ST; ev = [("boom", 0.0), ("pop", s[0] + 0.45), ("ding", s[0] + 0.55), ("whoosh", s[0] + wt(0, "jumped", 0.73)), ("ding", s[0] + wt(0, "nasa", 3.45))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("whoosh", s[2] + wt(2, "galileo", 1.72)), ("tick", s[2] + wt(2, "hundred", 3.77)), ("whoosh", s[2] + wt(2, "your", 7.16))]
    ev += [("crack", s[4] + wt(4, "solid", 2.36)), ("whoosh", s[4] + wt(4, "clouds", 4.04)), ("trombone", s[5] + wt(5, "love", 2.52))]
    ev += [("roar", s[6] + wt(6, "glows", 2.09)), ("ding", s[6] + wt(6, "sun", 4.96)), ("crack", s[7] + 0.9)]
    ev += [("pop", s[8] + wt(8, "parachute", 0.73)), ("tick", s[8] + wt(8, "weigh", 2.05)), ("thunk", s[9] + wt(9, "gained", 2.57))]
    ev += [("whoosh", s[10] + 0.1), ("whoosh", s[10] + wt(10, "look", 2.81)), ("boom", s[10] + wt(10, "storm", 4.21)), ("ding", s[11] + 0.5)]
    ev += [("tick", s[12] + wt(12, "fifty", 0.11)), ("thunk", s[12] + wt(12, "pressure", 4.25)), ("crack", s[12] + wt(12, "silent", 8.59))]
    ev += [("bubble", s[14] + wt(14, "hydrogen", 1.30)), ("splash", s[14] + wt(14, "ocean", 3.24))]
    ev += [("ding", s[16] + 0.1), ("whoosh", s[16] + wt(16, "meanwhile", 2.68)), ("pop", s[16] + wt(16, "part", 4.60)), ("pop", s[NSC] + 0.3)]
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
