"""Orbit Gossip 021 — Space Scandals: "THE STAKEOUT" (paparazzi / paternity gossip) — STORM 58, the giant planet that may be hiding three newborn moons.
Facts (all worded as CANDIDATES): Vanderburg et al. 2026, ApJL 1013 L14 (arXiv 2612.13875): ~8.5 Jupiter masses, ~36 h of Webb data, four dips best explained by three candidate
exomoons, dust clumps not excluded, ~1 million years old; CfA release 9 Dec 2026: moons 3-7x Earth's size (puffy hydrogen), up to 45 km/s (28 mi/s).
LA-New York ~2,450 mi (3,940 km) / 28 mi/s = ~88 s -> "ninety seconds". Teaser: Phobos (NASA: sinking ~6 ft per century; crash or ring in ~50 million years).
Images: Webb NIRCam Orion Nebula ann2301b (NASA, ESA, CSA; M. McCaughrean, S. Pearson); planet = Hubble Jupiter 2017 (NASA/ESA, GSFC e000103) tinted as a STAND-IN (no photo of
STORM 58 exists); US lights GSFC e001590 (NASA Earth Observatory/NOAA); Earth GSFC e002131; Mars PIA00407 (NASA/JPL/USGS); Phobos PIA10368 (NASA/JPL-Caltech/Univ. of Arizona).
Work-dir images: planet.png orion_l.png us.png earth.png mars.png phobos.png.   usage: see render_020.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R, render_020 as P
from render_019 import *
from render_020 import baby, bracket
_img = R._img
CRED = "Orion: NASA, ESA, CSA (Webb) · planet: Hubble's Jupiter, tinted"
BC = [hexc("9DE6FF"), hexc("FFE14D"), hexc("B9F2A0")]
WALL = hexc("4A2B7F"); LAMP = hexc("FFD98A"); DUSTC = hexc("B9A58E")


_sticker, _tag = R.sticker, R.tag
def sticker(c, s, x, y, *a, **k): _sticker(c, s, x, y - 28 if y >= 1240 else y, *a, **k)
def tag(c, s, t, y=1352, x=70): _tag(c, s, t, y=1352, x=x)


def deco(c, a=.13):
    """diagonal stripes so flat rooms never read as a plain border"""
    c.save(); c.set_line_width(46)
    for j in range(-20, 14): c.set_source_rgba(*(WHITE if j % 2 else INK), a * (.8 if j % 2 else 1)); c.move_to(j * 100, 0); c.line_to(j * 100 + H, H); c.stroke()
    c.restore()


def orion(c, t, zoom=1.0, fx=.42, dim=0.0):
    """REAL Webb photo of the Orion Nebula, full bleed"""
    S = _img("orion_l.png"); k = H / S.get_height() * 1.04 * zoom; fx += .008 * t
    c.save(); c.translate(W / 2, H / 2); c.scale(k, k); c.translate(-S.get_width() * fx, -S.get_height() / 2); c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
    if dim: c.set_source_rgba(*SPACE, dim); c.paint()


def eyes(c, x, y, r, lx=0.0, ly=0.0, wide=1.0, lid=0.0, brow=0.0):
    for s_ in (-1, 1):
        ex, ey, er = x + s_ * r * .34, y - r * .12, r * .23 * wide
        c.set_source_rgb(*INK); c.arc(ex, ey, er + r * .025, 0, 2 * math.pi); c.fill(); c.set_source_rgb(1, 1, 1); c.arc(ex, ey, er, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*INK); c.arc(ex + lx * er * .5, ey + ly * er * .5, er * .5, 0, 2 * math.pi); c.fill(); c.set_source_rgb(1, 1, 1); c.arc(ex + lx * er * .5 - er * .15, ey + ly * er * .5 - er * .18, er * .14, 0, 2 * math.pi); c.fill()
        if lid: c.save(); c.arc(ex, ey, er + r * .025, 0, 2 * math.pi); c.clip(); c.set_source_rgb(*hexc("8E1F3C")); c.rectangle(ex - er * 1.2, ey - er * 1.2, er * 2.4, er * 2.4 * lid); c.fill(); c.restore()
        c.set_source_rgb(*INK); c.set_line_width(r * .06); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(ex - er, ey - er * 1.35 + s_ * brow * r * .12); c.line_to(ex + er, ey - er * 1.35 - s_ * brow * r * .12); c.stroke()


def mouth(c, x, y, r, kind="o", t=0):
    c.set_source_rgb(*INK); c.set_line_width(r * .055); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == "o": c.save(); c.translate(x, y + r * .42); c.scale(.8, 1); c.arc(0, 0, r * .12, 0, 2 * math.pi); c.restore(); c.fill()
    elif kind == "flat": c.move_to(x - r * .18, y + r * .4); c.line_to(x + r * .18, y + r * .4); c.stroke()
    else:
        c.move_to(x - r * .25, y + r * .4)
        for j in range(1, 7): c.line_to(x - r * .25 + j * r * .083, y + r * (.4 + (.05 if j % 2 else -.02)))
        c.stroke()


def storm(c, x, y, r, t=0, glow=.6, rot=-.12, dimk=0.0):
    g = cairo.RadialGradient(x, y, r * .8, x, y, r * 1.45); g.add_color_stop_rgba(0, 1, .45, .25, glow); g.add_color_stop_rgba(1, 1, .3, .4, 0); c.set_source(g); c.arc(x, y, r * 1.45, 0, 2 * math.pi); c.fill()
    disc_img(c, "planet.png", x, y, r, rot=rot + .01 * math.sin(t))
    if dimk: c.set_source_rgba(*SPACE, dimk); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def sweat(c, x, y, s, t):
    q = (t * 1.1) % 1; c.save(); c.translate(x, y + 90 * q); c.scale(s, s); c.move_to(0, -40); c.curve_to(30, 0, 26, 30, 0, 30); c.curve_to(-26, 30, -30, 0, 0, -40); c.set_source_rgba(*hexc("7FD8FF"), 1 - q * .6); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .8); c.set_line_width(4); c.stroke(); c.restore()


def webb_tel(c, x, y, s, t):
    """drawn Webb with binoculars"""
    c.save(); c.translate(x, y); c.rotate(.04 * math.sin(t * 2)); c.scale(s, s)
    for j in range(5):
        c.set_source_rgb(*lerpc(hexc("E9B8FF"), hexc("8A4FD0"), j / 4)); o = j * 16; c.move_to(-260 + o, 190 + o); c.line_to(0, 120 + o); c.line_to(260 - o, 190 + o); c.line_to(0, 270 + o * .5); c.close_path(); c.fill()
    c.restore(); webb_mirror(c, x, y, 42 * s, t)
    c.save(); c.translate(x, y); c.scale(s, s)
    for s_ in (-1, 1):
        c.set_source_rgb(*INK); rrect(c, s_ * 62 - 50, -52, 100, 120, 24); c.fill(); c.set_source_rgb(*hexc("4C5470")); rrect(c, s_ * 62 - 40, -44, 80, 100, 18); c.fill(); c.set_source_rgb(*CYAN); c.arc(s_ * 62, 10, 34, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, .7); c.arc(s_ * 62 - 10, 0, 10, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*INK); c.rectangle(-20, -10, 40, 24); c.fill(); c.restore()


DIPS = ((.16, .5), (.4, .8), (.66, 1.0), (.88, .5))
def curve(c, x, y, w, h, k, t):
    """illustrated light curve with the four dips"""
    c.set_source_rgba(*INK, .9); rrect(c, x, y, w, h, 26); c.fill(); c.set_source_rgb(*CYAN); c.set_line_width(5); rrect(c, x, y, w, h, 26); c.stroke()
    text(c, "PLANET'S BRIGHTNESS", x + 30, y + 56, 40, col=CYAN, align="left")
    c.save(); rrect(c, x, y, w, h, 26); c.clip(); c.set_source_rgb(*YELLOW); c.set_line_width(11); c.set_line_join(cairo.LINE_JOIN_ROUND); n = int(160 * min(1, k)); last = None
    for j in range(n + 1):
        u = j / 160; v = sum(dp * max(0, 1 - (abs(u - p) / .045) ** 4) for p, dp in DIPS); px, py = x + 30 + u * (w - 60), y + 105 + v * (h - 170) + 4 * math.sin(j * 2.3)
        (c.move_to if j == 0 else c.line_to)(px, py); last = (px, py, v)
    c.stroke(); c.restore()
    for q, (p, dp) in enumerate(DIPS):
        if min(1, k) > p + .05: text(c, f"DIP {q + 1}", x + 30 + p * (w - 60), y + h - 22, 36, col=PINK, stroke=6)
    if last: c.set_source_rgb(1, 1, 1); c.arc(last[0], last[1], 15, 0, 2 * math.pi); c.fill()
    return last[2] if last else 0


def bunny(c, x, y, r, t, seed=1, face=True, k=1.0):
    """fluffy dust clump"""
    if k <= 0: return
    e = back(min(1, k)); rg = np.random.default_rng(seed); c.save(); c.translate(x, y); c.scale(e, e); c.rotate(.06 * math.sin(t * 5 + seed)); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(80):
        an = rg.random() * 2 * math.pi; q = r * (.75 + .5 * rg.random()); c.set_source_rgb(*lerpc(DUSTC, hexc("6E5F52"), rg.random())); c.set_line_width(6); c.move_to(math.cos(an) * r * .4, math.sin(an) * r * .4); c.curve_to(math.cos(an) * q, math.sin(an) * q * .6, math.cos(an + .3) * q, math.sin(an + .3) * q, math.cos(an + .5) * q * .9, math.sin(an + .5) * q * .9); c.stroke()
    g = cairo.RadialGradient(-r * .3, -r * .3, r * .1, 0, 0, r * .85); g.add_color_stop_rgb(0, *hexc("E4D6C2")); g.add_color_stop_rgb(1, *hexc("94826E")); c.set_source(g); c.arc(0, 0, r * .78, 0, 2 * math.pi); c.fill()
    if face:
        for s_ in (-1, 1): c.set_source_rgb(1, 1, 1); c.arc(s_ * r * .27, -r * .1, r * .17, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*INK); c.arc(s_ * r * .27, -r * .06, r * .09, 0, 2 * math.pi); c.fill()
        c.set_line_width(r * .06); c.arc(0, r * .2, r * .14, .2, math.pi - .2); c.stroke()
    c.restore()


def stroller(c, x, y, s, t, col, inside=None):
    c.save(); c.translate(x, y); c.rotate(.05 * math.sin(t * 9 + x)); c.scale(s, s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if inside: inside(c)
    c.set_source_rgb(.85, .87, .95); c.set_line_width(14); c.move_to(100, -10); c.line_to(200, -150); c.line_to(240, -150); c.stroke(); c.move_to(-90, 60); c.line_to(80, 170); c.stroke(); c.move_to(90, 60); c.line_to(-80, 170); c.stroke()
    c.set_source_rgb(*col); c.move_to(-150, -30); c.line_to(150, -30); c.curve_to(140, 90, 80, 100, 0, 100); c.curve_to(-80, 100, -140, 90, -150, -30); c.fill()
    c.move_to(-150, -40); c.arc(-10, -40, 140, math.pi, math.pi * 1.5); c.line_to(-10, -40); c.close_path(); c.set_source_rgb(*lerpc(col, INK, .25)); c.fill()
    for s_ in (-1, 1):
        c.save(); c.translate(s_ * 85, 180); c.rotate(t * 7); c.set_source_rgb(*INK); c.arc(0, 0, 46, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*WHITE); c.set_line_width(7)
        for j in range(3): c.move_to(30 * math.cos(j * 1.05), 30 * math.sin(j * 1.05)); c.line_to(-30 * math.cos(j * 1.05), -30 * math.sin(j * 1.05)); c.stroke()
        c.restore()
    c.restore()


def mics(c, t, y=1150):
    for j, (mx, an, cc) in enumerate(((200, .35, PINK), (430, .12, CYAN), (660, -.12, YELLOW), (890, -.35, GREENB))):
        e = eout(min(1, max(0, (t - j * .06) / .25))); c.save(); c.translate(mx, lerp(1900, y + 14 * math.sin(t * 6 + j), e)); c.rotate(an)
        c.set_source_rgb(*hexc("2A2E3A")); rrect(c, -26, 60, 52, 420, 20); c.fill(); c.set_source_rgb(*cc); c.rectangle(-58, 95, 116, 78); c.fill(); text(c, "OG", 0, 152, 54, col=INK if cc != PINK else WHITE)
        c.set_source_rgb(*hexc("8C93A8")); c.arc(0, 20, 62, 0, 2 * math.pi); c.fill(); c.set_source_rgba(*INK, .4); c.set_line_width(4)
        for q in (-30, 0, 30): c.move_to(q, -35); c.line_to(q, 75); c.move_to(-55, 20 + q); c.line_to(55, 20 + q); c.stroke()
        c.restore()


PX, PY, PR = W / 2, 790, 400


def s0(c, t, d):   # F This giant planet may be hiding three babies!
    TH = wt(0, "hiding", 1.75); T3 = wt(0, "three", 2.18); orion(c, t)
    for j, (an, tt) in enumerate(((-2.5, .38), (-.62, T3 - .1), (-1.57, T3 + .08))):     # peeking out from behind the planet
        if t < tt: continue
        e = back(min(1, (t - tt) / .25)); q = PR + 45 if t > T3 - .1 or j else PR + 20
        baby(c, PX + math.cos(an) * q * e, PY + math.sin(an) * q * e, 125, t, BC[j], 1, ph=j * 2)
    z = 1 + .02 * t; storm(c, PX, PY, PR * z, t)
    look = -1 if .38 < t < 1.1 else math.sin(t * 5); eyes(c, PX, PY, PR, look, -.5 if t > T3 else 0, wide=1 + (.2 if t > T3 else 0), brow=-.6); mouth(c, PX, PY, PR, "wavy" if t < T3 else "o")
    if t > 1.2: sweat(c, PX + 270, PY - 190, 1.1, t); sweat(c, PX - 290, PY - 120, .9, t + .5)
    if t < 1: ring_pulse(c, PX, PY, PR, t)
    sticker(c, "3 SECRET BABIES?!", W / 2, 1262, 122, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    if t > TH - .05: burst(c, "CAUGHT!", 880, 1080, 125, t - TH + .05)
    tag(c, CRED, t - .2, y=1366, x=50)


def s1(c, t, d):   # M Three?! Who's the father?!
    TW = wt(1, "who", .98); orion(c, t, dim=.35, fx=.5)
    c.save(); c.translate(W / 2, 730); c.rotate(-.03); k = back(min(1, (t + .12) / .25)); c.scale(k, k)     # birth certificate
    c.set_source_rgba(0, 0, 0, .45); rrect(c, -405, -330, 850, 700, 14); c.fill(); c.set_source_rgb(*PAPERC); rrect(c, -425, -350, 850, 700, 14); c.fill(); c.set_source_rgb(*BLUED); c.set_line_width(8); rrect(c, -398, -323, 796, 646, 8); c.stroke()
    text(c, "BIRTH CERTIFICATE", 0, -235, 76, col=BLUED)
    for j in range(3): baby(c, -250 + j * 250, -80, 92, t, BC[j], (t - .05 - j * .1) / .18, ph=j * 2)
    for j, (a, b) in enumerate((("PARENT:", "GIANT PLANET"), ("FATHER:", ""))):
        text(c, a, -360, 125 + j * 125, 62, col=INK, align="left"); text(c, b, -90, 125 + j * 125, 62, col=PINK, align="left"); c.set_source_rgba(*INK, .5); c.set_line_width(4); c.move_to(-90, 142 + j * 125); c.line_to(370, 142 + j * 125); c.stroke()
    if t > TW: q = 1 + .12 * math.sin(t * 14); text(c, "???", 130, 252, 110 * q, col=RED)
    c.restore()
    if t > TW - .05: sticker(c, "WHO'S THE FATHER?!", W / 2, 1245, 112, t - TW + .05, bg=YELLOW, fg=INK, outline=PINK, ang=.04)
    else: sticker(c, "THREE?!", W / 2, 1245, 140, t + .05, bg=PINK, ang=-.05)
    tag(c, "Joke document · moons drawn", t - .2, y=1366, x=70)


def s2(c, t, d):   # F NASA's Webb watched it for thirty-six hours, and the light kept dipping.
    TT = wt(2, "thirty", 1.75); TL = wt(2, "and", 3.11) - .05; TD = wt(2, "dipping", 3.95); orion(c, t, dim=.15, fx=.36)
    if t < TL:
        x, y = 760, 640; storm(c, x, y, 235, t); eyes(c, x, y, 235, -1, .4); mouth(c, x, y, 235, "wavy")
        e = eout(min(1, t / .4)); webb_tel(c, lerp(-250, 300, e), 900, 1.05, t)
        c.set_source_rgba(*CYAN, .13 + .05 * math.sin(t * 8)); c.move_to(365, 900); c.line_to(x - 60, y - 235); c.line_to(x + 100, y + 235); c.close_path(); c.fill()
        sticker(c, "THE STAKEOUT", W / 2, 350, 108, t, bg=INK, fg=YELLOW, outline=PINK, ang=-.03)
        if t > TT - .1: sticker(c, f"{counter(t - TT + .1, 0, 36, .8)} HOURS", W / 2, 1245, 130, t - TT + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        else: chip(c, "WEBB TELESCOPE", 330, 1245, t - .25, size=56)
        tag(c, CRED, t, y=1366, x=50)
    else:
        tt = t - TL; k = min(1, (tt + .1) / 1.1); v = curve(c, 60, 830, 960, 400, k, t); x, y = W / 2, 570; storm(c, x, y, 215, t, glow=.7 - .5 * v, dimk=.5 * v)
        eyes(c, x, y, 215, math.sin(t * 9), 0, wide=1.15); mouth(c, x, y, 215, "wavy")
        for q, (p, dp) in enumerate(DIPS):
            u = (k - p) / .1
            if -1.3 < u < 1.3: baby(c, x + u * 260, y + 40, 60 + 18 * (dp > .6), t, BC[(0, 1, 2, 0)[q]], 1)
        if t > TD - .1: sticker(c, "4 DIPS!", 850, 350, 100, t - TD + .1, bg=PINK, ang=.08)
        tag(c, "Vanderburg et al. 2026, ApJ Letters · curve simplified", tt, y=1366, x=60)


def s3(c, t, d):   # M Somebody keeps walking past the lamp!
    TP = wt(3, "past", 1.27); TL = wt(3, "lamp", 1.87); u = lerp(-60, 1180, t / max(d, .1)); lx = 600; block = max(0, 1 - abs(u - lx) / 190)
    g = cairo.RadialGradient(lx, 640, 60, lx, 640, 1000); q = 1 - .6 * block; g.add_color_stop_rgb(0, *lerpc(WALL, LAMP, .75 * q)); g.add_color_stop_rgb(1, *lerpc(WALL, INK, .25)); c.set_source(g); c.paint()
    c.set_source_rgba(*PINK, .14)
    for j in range(0, 12, 2): c.rectangle(j * 95, 0, 60, 1150); c.fill()
    c.set_source_rgb(*hexc("6B3B2A")); c.rectangle(0, 1150, W, H); c.fill(); c.set_source_rgba(*INK, .25)
    for j in range(6): c.rectangle(0, 1150 + j * 130, W, 8); c.fill()
    deco(c)
    c.set_source_rgb(*hexc("2A1C40")); c.rectangle(lx - 9, 700, 18, 420); c.fill(); c.save(); c.translate(lx, 1130); c.scale(1, .25); c.arc(0, 0, 120, 0, 2 * math.pi); c.restore(); c.fill()
    storm(c, lx, 640, 165, t, glow=.9 * q, dimk=.45 * block); c.move_to(lx - 120, 470); c.line_to(lx + 120, 470); c.line_to(lx + 215, 590); c.line_to(lx - 215, 590); c.close_path(); c.set_source_rgba(*PINK, .92); c.fill()   # planet = the lamp
    hop = 34 * abs(math.sin(t * 12)); y = 740 - hop
    baby(c, u, y, 150, t, BC[0], 1)
    for s_ in (-1, 1): c.set_source_rgb(*INK); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); sw = 60 * math.sin(t * 12) * s_; c.move_to(u + s_ * 45, y + 150); c.line_to(u + s_ * 45 + sw, 1120); c.stroke(); c.save(); c.translate(u + s_ * 45 + sw + 14, 1122); c.scale(1, .5); c.arc(0, 0, 38, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*RED); c.fill()
    if t > TL - .1: sticker(c, "MOVE, KID!", W / 2, 1262, 120, t - TL + .1, bg=PINK, ang=-.04)
    else: sticker(c, "MOON WALKS BY = LIGHT DIPS", W / 2, 1262, 100, t - .15, bg=INK, fg=YELLOW, outline=PINK, ang=.02)
    chip(c, "PLANET = LAMP", 780, 380, t - .3, size=52, bg=INK, fg=CYAN, edge=CYAN); tag(c, "How the transit method works · drawn", t - .2, y=1366, x=70)


def s4(c, t, d):   # F The suspects? Newborn moons. A million years old, and up to seven times as wide as Earth.
    TN = wt(4, "newborn", 1.31) - .08; TA = wt(4, "a", 2.63) - .1; TA = META[4]["words"][4][1] - .1; TU = wt(4, "up", 3.99) - .1; T7 = wt(4, "seven", 4.39); TE = wt(4, "earth", 5.67)
    if t < TA:     # police line-up
        c.set_source_rgb(*hexc("CFC7E6")); c.paint()
        for j in range(8): c.set_source_rgba(*INK, .35); c.rectangle(0, 420 + j * 100, W, 5); c.fill(); text(c, "? MI", 40, 412 + j * 100, 44, col=PURPLE, align="left")
        g = cairo.LinearGradient(0, 1080, 0, H); g.add_color_stop_rgb(0, *hexc("5A3FA0")); g.add_color_stop_rgb(1, *hexc("33206B")); c.set_source(g); c.rectangle(0, 1150, W, H); c.fill(); deco(c)
        for j, (r, s_) in enumerate(((105, "A"), (130, "B"), (155, "C"))):
            x = 200 + j * 335; y = 1030 - r; baby(c, x, y, r, t, BC[j], (t - .02 - j * .1) / .2, ph=j)
            if t > .2 + j * .1: c.set_source_rgb(*INK); rrect(c, x - 115, 1060, 230, 84, 10); c.fill(); text(c, f"MOON {s_}?", x, 1120, 50, col=YELLOW)
        if t > TN: sticker(c, "NEWBORN MOONS?", W / 2, 1262, 118, t - TN, bg=PINK, ang=-.03)
        else: sticker(c, "THE SUSPECTS", W / 2, 1262, 118, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.02)
        if int(t * 5) % 4 == 0 and t < 1: c.set_source_rgba(1, 1, 1, .35); c.paint()
        tag(c, "Candidate moons: not confirmed yet · drawn", t, y=1366, x=70)
    elif t < TU:
        tt = t - TA; orion(c, t, dim=.3, fx=.3); cake(c, W / 2, 1060, 1.5, t); baby(c, W / 2, 560, 150, t, BC[1], 1)
        c.set_source_rgb(*PINK); c.move_to(W / 2 - 80, 440); c.line_to(W / 2 + 80, 440); c.line_to(W / 2, 290); c.close_path(); c.fill(); c.set_source_rgb(*YELLOW); c.arc(W / 2, 290, 24, 0, 2 * math.pi); c.fill()
        confetti(c, t); sticker(c, f"AGE: {counter(tt, 1, 1000000, .6)}", W / 2, 1262, 118, tt + .05, bg=YELLOW, fg=INK, outline=PINK, ang=-.03); tag(c, "Vanderburg et al. 2026: about 1 million years", tt, y=1366, x=70)
    else:
        tt = t - TU; background(c, t); r = 455; x, y = W / 2, 760
        baby(c, x, y, r * back(min(1, (tt + .1) / .25)), t * .4, BC[0], 1); er = r / 7
        for j in range(7):
            if t > T7 - .25 + j * .1: k = back(min(1, (t - T7 + .25 - j * .1) / .15)); ex = x - r + er * (2 * j + 1); c.set_source_rgb(*INK); c.arc(ex, y - 95, er * k + 5, 0, 2 * math.pi); c.fill(); disc_img(c, "earth.png", ex, y - 95, max(1, er * k))
        sticker(c, "UP TO 7× EARTH", W / 2, 1268, 122, t - T7 + .25, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Size 3-7× Earth: Center for Astrophysics, 2026 · Earth: NASA", tt, y=1366, x=60)


def s5(c, t, d):   # M A million, and still living at home?!
    TS = wt(5, "still", 1.13); c.set_source_rgb(*hexc("3F2A78")); c.paint(); c.set_source_rgba(*CYAN, .08)
    for j in range(0, 12, 2): c.rectangle(j * 95, 0, 60, 1130); c.fill()
    c.set_source_rgb(*hexc("5B3350")); c.rectangle(0, 1130, W, H); c.fill(); deco(c)
    c.set_source_rgba(0, 0, 0, .3); c.save(); c.translate(W / 2, 1180); c.scale(1, .12); c.arc(0, 0, 480, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*hexc("D02C7E")); rrect(c, 110, 620, 860, 330, 60); c.fill(); baby(c, W / 2, 760, 205, t, BC[2], 1); c.set_source_rgb(*PINK); rrect(c, 90, 900, 900, 240, 44); c.fill(); rrect(c, 50, 760, 150, 390, 50); c.fill(); rrect(c, 880, 760, 150, 390, 50); c.fill()
    c.save(); c.translate(W / 2, 985 + 8 * math.sin(t * 20)); c.set_source_rgb(*INK); rrect(c, -130, -50, 260, 110, 50); c.fill(); c.set_source_rgb(*CYAN); c.arc(70, 0, 20, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*YELLOW); c.rectangle(-95, -9, 60, 18); c.rectangle(-74, -30, 18, 60); c.fill(); c.restore()
    for j in range(3):     # pizza boxes
        c.set_source_rgb(*lerpc(hexc("E8C79A"), INK, .08 * j)); c.save(); c.translate(820 + 10 * (j % 2), 1215 - j * 44); rrect(c, -150, -20, 300, 40, 6); c.fill(); c.restore()
    if t > .75:
        k = back(min(1, (t - .75) / .2)); c.save(); c.translate(250, 520); c.rotate(-.1); c.scale(k, k); c.set_source_rgb(*PAPERC); c.rectangle(-190, -110, 380, 230); c.fill(); text(c, "RENT DUE", 0, -20, 76, col=RED); text(c, "1,000,000 YEARS", 0, 60, 42, col=INK); c.restore()
    if t > TS - .05: sticker(c, "STILL AT HOME?!", W / 2, 350, 116, t - TS + .05, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    else: sticker(c, "A MILLION?!", W / 2, 350, 116, t + .05, bg=PINK, ang=-.04)
    tag(c, "Joke: 1 million years is newborn for a moon", t - .2, y=1366, x=70)


LA, NY = (194, 797), (1775, 478)
def s6(c, t, d):   # F And they're quick. L.A. to New York in ninety seconds!
    TL = wt(6, "l.a", 1.38) - .1; TY = wt(6, "york", 1.94); T9 = wt(6, "ninety", 2.58)
    if t < TL:
        orion(c, t * 14, dim=.1, fx=.25); x, y = 600 + 16 * math.sin(t * 30), 720
        speed_lines(c, x - 210, y, 0, t, n=9, L=420, gap=44) ; baby(c, x, y, 190, t * 2, BC[0], 1)
        sticker(c, f"{counter(t, 0, 28, .7)} MILES A SECOND", W / 2, 1262, 108, t + .05, bg=YELLOW, fg=INK, outline=PINK, ang=-.03); chip(c, "ZOOM!", 230, 420, t - .3, size=80); tag(c, "Up to 28 mi/s (45 km/s): Center for Astrophysics, 2026", t, y=1366, x=60); return
    tt = t - TL; background(c, t); S = _img("us.png"); k = .535; x0, y0, w, h = 5, 430, 1070, 713
    c.save(); rrect(c, x0, y0, w, h, 26); c.clip(); c.translate(x0, y0); c.scale(k, k); c.set_source_surface(S, 0, 0); c.paint(); c.restore(); c.set_source_rgb(*CYAN); c.set_line_width(6); rrect(c, x0, y0, w, h, 26); c.stroke()
    a = (x0 + LA[0] * k, y0 + LA[1] * k); b = (x0 + NY[0] * k, y0 + NY[1] * k); q = ease(min(1, max(0, (t - TL - .15) / (T9 + .35 - TL)))); ctl = ((a[0] + b[0]) / 2, 420)
    f = lambda u: ((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * ctl[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * ctl[1] + u * u * b[1])
    c.set_source_rgb(*PINK); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(*a)
    for j in range(1, 41): c.line_to(*f(q * j / 40))
    c.stroke()
    for p, s_, dx, on in ((a, "L.A.", 70, 1), (b, "NEW YORK", -70, t > TY - .2)):
        if on: c.set_source_rgb(*YELLOW); c.arc(*p, 18, 0, 2 * math.pi); c.fill(); chip(c, s_, p[0] + dx, p[1] + 85, tt if p is a else t - TY + .2, size=54)
    m = f(q); baby(c, *m, 78, t, BC[0], 1)
    sticker(c, f"{int(90 * q)} SECONDS", W / 2, 1262, 124, tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
    sticker(c, "COAST TO COAST", W / 2, 340, 100, tt, bg=INK, fg=YELLOW, outline=PINK, ang=.02); tag(c, "About 2,450 mi (3,940 km) ÷ 28 mi/s ≈ 88 s · Map: NASA", tt, y=1366, x=60)


def s7(c, t, d):   # M My luggage would take three days.
    T3 = wt(7, "three", 1.09); c.set_source_rgb(*hexc("2B3F7A")); c.paint(); c.set_source_rgba(1, 1, 1, .06)
    for j in range(0, 12, 2): c.rectangle(j * 100, 0, 50, 1000); c.fill()
    c.set_source_rgb(*hexc("3A3F52")); c.rectangle(0, 960, W, 230); c.fill(); c.set_source_rgb(*hexc("20222E")); c.rectangle(0, 1190, W, H); c.fill()
    for j in range(-1, 12): x = j * 130 + (t * 120) % 130; c.set_source_rgb(*hexc("545B73")); c.move_to(x, 970); c.line_to(x + 100, 970); c.line_to(x + 60, 1180); c.line_to(x - 40, 1180); c.close_path(); c.fill()
    deco(c)
    suitcase(c, lerp(-200, 640, min(1, t / d)), 840, 1.0, t); chip(c, "BAGGAGE CLAIM", W / 2, 400, t + .1, size=60, fg=WHITE, edge=CYAN)
    if t > T3 - .1: sticker(c, "3 DAYS LATER...", W / 2, 1262, 124, t - T3 + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.04)
    else: sticker(c, "MY LUGGAGE", W / 2, 1262, 118, t + .05, bg=PINK, ang=.03)
    for j in range(2): c.set_source_rgba(*INK, .5); c.set_line_width(5); c.save(); c.translate(180 + j * 720, 600); c.set_source_rgba(1, 1, 1, .5); c.arc(0, 0, 70, 0, 2 * math.pi); c.stroke(); an = t * (7 + j); c.move_to(0, 0); c.line_to(50 * math.cos(an), 50 * math.sin(an)); c.move_to(0, 0); c.line_to(32 * math.cos(an / 6), 32 * math.sin(an / 6)); c.stroke(); c.restore()


def s8(c, t, d):   # F It's not proven yet, though. It could just be dust.
    TN = wt(8, "not", .45); TC = wt(8, "it", 1.92); TC = META[8]["words"][5][1] - .05; TD = wt(8, "dust", 2.57); orion(c, t, dim=.3, fx=.55)
    if t < TC:
        c.save(); c.translate(W / 2, 760); c.rotate(-.03); c.set_source_rgb(*hexc("E3B565")); rrect(c, -440, -400, 360, 120, 20); c.fill(); rrect(c, -440, -340, 880, 720, 20); c.fill(); c.set_source_rgb(*PAPERC); c.rectangle(-400, -290, 800, 620); c.fill()
        text(c, "CASE FILE: STORM 58", 0, -205, 70, col=INK)
        for j in range(3): baby(c, -255 + j * 255, 0, 95, t, BC[j], 1, ph=j); text(c, "MAYBE", -255 + j * 255, 175, 58, col=PURPLE)
        c.restore()
        if t > TN - .05: stamp(c, "NOT PROVEN", W / 2, 800, t - TN + .05, col=RED, size=150, ang=-.16)
        sticker(c, "MORE WATCHING NEEDED", W / 2, 1262, 100, t - .9, bg=INK, fg=YELLOW, outline=PINK, ang=.02)
    else:
        tt = t - TC; storm(c, W / 2, 620, 220, t); eyes(c, W / 2, 620, 220, math.sin(t * 7), .5); mouth(c, W / 2, 620, 220, "flat")
        for j in range(3):
            q = (tt - .1 - j * .12) / .2; x, y = 200 + j * 340, 1000
            if q < 0: baby(c, x, y, 110, t, BC[j], 1, ph=j)
            else: bunny(c, x, y, 135, t, seed=j + 2, k=q + .4)
        sticker(c, "JUST DUST?!", W / 2, 1262, 136, t - TD + .15, bg=hexc("8A745C"), outline=WHITE, ang=-.03)
    tag(c, "Dust clumps not ruled out: Vanderburg et al. 2026", t - .1, y=1366, x=60)


def s9(c, t, d):   # M Dust?! I already bought three strollers!
    TB = wt(9, "already", 1.2) - .25; T3 = wt(9, "three", 1.72); c.set_source_rgb(*hexc("FF8CC3")); c.paint(); c.set_source_rgba(1, 1, 1, .25)
    for j in range(40): c.arc((j * 271) % W, (j * 397) % 1150, 16, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hexc("6A4BC0")); c.rectangle(0, 1150, W, H); c.fill(); deco(c)
    if t < TB: bunny(c, W / 2, 760, 330, t * 2, seed=5, k=1); sticker(c, "DUST?!", W / 2, 1262, 150, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=-.04)
    else:
        tt = t - TB
        for j, (x, y, cc) in enumerate(((270, 640, CYAN), (800, 700, YELLOW), (510, 950, GREENB))):
            e = eout(min(1, max(0, (tt - j * .2) / .35)))
            if e > 0: stroller(c, lerp(1500 if j % 2 else -500, x, e), y, 1.25 if j == 2 else 1.05, t, cc, inside=lambda cc_, j=j: bunny(cc_, 25, -75, 92, t, seed=j + 2))
        if t > T3 - .1: sticker(c, "3 STROLLERS. NO REFUNDS.", W / 2, 1275, 104, t - T3 + .1, bg=YELLOW, fg=INK, outline=INK, ang=-.02)
        sticker(c, "ALREADY BOUGHT...", W / 2, 340, 96, tt, bg=INK, fg=WHITE, outline=YELLOW, ang=.03)


def s10(c, t, d):   # F Tomorrow on Space Scandals: the doomed moon of Mars.
    TD = wt(10, "doomed", 1.81); TM = wt(10, "mars", 2.85); background(c, t); e = ease((t - TD + .2) / .5)
    disc_img(c, "mars.png", W / 2 + 120, lerp(2100, 1330, e), 560); S = _img("phobos.png")
    q = max(0, t - TD); x, y, w = lerp(W / 2, 400, min(1, q / 1.6)), lerp(790, 860, min(1, q / 1.6)), lerp(760, 480, e) * min(1, .6 + t)
    if t > .3: k = w / S.get_width(); c.save(); c.translate(x, y); c.rotate(.12 * math.sin(t * 1.3) + .15 * q); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2); c.set_source_surface(S, 0, 0); c.paint(); c.restore()
    if t > TD: arrow(c, x + 200, y + 120, x + 330, y + 270, col=RED, w=22, k=eout(min(1, (t - TD) / .3))); sweat(c, x + 150, y - 180, 1.2, t)
    sticker(c, "TOMORROW", W / 2, 340, 110, t + .1, bg=PINK, ang=-.05); series_banner(c, t - .35, y=480, size=60)
    if t > TD - .1: sticker(c, "THIS MOON IS DOOMED", W / 2, 1262, 112, t - TD + .1, bg=RED, outline=YELLOW, ang=-.03)
    tag(c, "Phobos: NASA/JPL-Caltech/Univ. of Arizona · Mars: NASA/JPL/USGS", t - .2, y=1366, x=50)


def s11(c, t, d):   # M Meanwhile, the planet? No comment.
    TN = wt(11, "no", 1.35); orion(c, t)
    for j, an in enumerate((-2.5, -.62, -1.57)): baby(c, PX + math.cos(an) * (PR + 45), PY + math.sin(an) * (PR + 45), 125, t, BC[j], 1, ph=j * 2)
    storm(c, PX, PY, PR, t); eyes(c, PX, PY, PR, math.sin(t * 6), 0, brow=.5); mouth(c, PX, PY, PR, "flat")
    if t > TN - .2: sunglasses(c, PX, PY + 20, PR * 1.15, t - TN + .2)
    if t < TN + .35: mics(c, t, 1120)
    camera_flashes(c, t)
    if t > TN - .05: sticker(c, "NO COMMENT", W / 2, 1262, 136, t - TN + .05, bg=PINK, ang=-.04)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, y=1366, x=50)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the doomed moon of Mars", W / 2, 1200, 42, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, NSC: s_end})


def events():
    s = ST; w = lambda i, k, dflt, off=0.0: s[i] + wt(i, k, dflt) + off; a = lambda i, j, off=0.0: s[i] + META[i]["words"][j][1] + off
    ev = [("whoosh", .05), ("pop", .4), ("ding", w(0, "hiding", 1.75)), ("pop", w(0, "three", 2.18, -.08)), ("pop", w(0, "three", 2.18, .1)), ("boom", w(0, "babies", 2.42))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("thunk", w(1, "three", .1)), ("ding", w(1, "who", .98)), ("whoosh", s[2] + .05), ("tick", w(2, "thirty", 1.75)), ("ding", w(2, "hours", 2.67)), ("whoosh", w(2, "and", 3.11))]
    ev += [("tick", s[2] + wt(2, "and", 3.11) + x) for x in (.1, .36, .65, .9)] + [("tick", s[3] + x) for x in (.2, .46, .72, .98, 1.24, 1.5)] + [("thunk", w(3, "lamp", 1.87))]
    ev += [("ding", w(4, "newborn", 1.31)), ("pop", a(4, 4)), ("whoosh", w(4, "up", 3.99, -.1))] + [("tick", w(4, "seven", 4.39, -.25 + .1 * j)) for j in range(7)] + [("boom", w(4, "earth", 5.67))]
    ev += [("pop", s[5] + .75), ("thunk", w(5, "still", 1.13)), ("whoosh", s[6] + .2), ("whoosh", w(6, "l.a", 1.38)), ("pop", w(6, "york", 1.94)), ("ding", w(6, "seconds", 2.98))]
    ev += [("drill", s[7] + .05), ("trombone", w(7, "three", 1.09, .1)), ("thunk", w(8, "not", .45)), ("whoosh", a(8, 5)), ("pop", w(8, "dust", 2.57))]
    ev += [("trombone", s[9] + .2), ("whoosh", w(9, "already", 1.2, -.2)), ("whoosh", w(9, "bought", 1.44)), ("ding", w(9, "three", 1.72)), ("ding", s[10] + .1), ("boom", w(10, "doomed", 1.81)), ("whoosh", w(10, "mars", 2.85, -.2))]
    ev += [("whoosh", s[11] + .05), ("thunk", w(11, "no", 1.35)), ("pop", s[NSC] + .3)]
    return [e for e in ev if e[1] >= 0]


if __name__ == "__main__":
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    if sys.argv[1] == "stills":
        for x in sys.argv[3:]: R.frame(c, float(x), surf); surf.write_to_png(f"{sys.argv[2]}_{x}.png")
    else:
        json.dump({"total": TOTAL, "events": events(), "music_style": "default"}, open("events.json", "w"))
        a, b = (int(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, int(math.ceil(TOTAL * FPS)))
        out = sys.argv[4] if len(sys.argv) > 4 else "video.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for f in range(a, b): R.frame(c, f / FPS, surf); p.stdin.write(surf.get_data())
        p.stdin.close(); p.wait(); print("frames", a, b, "total", TOTAL)
