"""Orbit Gossip 032 — Space Scandals: "GHOST HUNT" — the Boomerang Nebula, the coldest place in the universe.
Facts: NASA JPL (24 Oct 2013) "Ghostly Specter Haunts the 'Coldest Place in the Universe'": one degree Kelvin (minus 458 degrees Fahrenheit), "colder,
in fact, than the faint afterglow of the Big Bang"; about 5,000 light-years away in Centaurus; ALMA + Hubble image looks like a ghost.
NASA JPL (20 Jun 1997) "Boomerang Nebula boasts the coolest spot in the universe": about 1 K; "a cosmic refrigerator, in which expanding gas cools very efficiently" (R. Sahai, JPL).
ESA "Coldest place in the Universe": -272 C, one degree above absolute zero; background (Big Bang) -270 C; "500 000 kilometre-per-hour wind" (= ~310,000 mph) of ultracold gas
blown from the dying central star; the rapid expansion made it the coldest known region.
Teaser: NASA Webb (Apr 2025) "NASA Webb's autopsy of planet swallowed by star yields surprise" (ZTF SLRN-2020) — drawn star + planet (no image used).
Images: boom.png = PIA17551 "Ghostly Boomerang" (NRAO/AUI/NSF/NASA/STScI/JPL-Caltech; ALMA + Hubble), brightened 12 %;
cmb.png = PIA16873 Planck map of the cosmic microwave background (ESA and the Planck Collaboration). Ghost face, thermometers, frost, fridge, hat, star = drawn.
usage (work dir with meta.json + script_el.json): python render_032.py stills <prefix> t1 t2 ... | python render_032.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag, sweat
from render_027 import RED2
from render_029 import photo
_img = R._img
CRED = "Image: NRAO/AUI/NSF/NASA/STScI/JPL-Caltech (ALMA + Hubble)"
GC = (723, 560)          # ghost "head" (dark hollow) in boom.png (1400 px)
ICE = hexc("BFEFFF"); FROST = hexc("E8FAFF"); RED3 = hexc("FF4A4A")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def neb(c, t, x=40, y=250, w=1000, h=1000, zoom=1.0, fx=.517, fy=.47, edge=CYAN, a=1.0):
    return photo(c, "boom.png", t, x, y, w, h, fx=fx, fy=fy, zoom=zoom, drift=.015, edge=edge, a=a)


def ghost_face(c, m, k=1.0, t=0.0, kind="o", look=(0, 0), scale=1.0):
    """cartoon eyes + mouth on the real nebula's ghost head (m = img->screen mapper)"""
    if k <= 0: return
    x0, y0 = m(*GC); x1, _ = m(GC[0] + 100, GC[1]); r = (x1 - x0) * 2.0 * scale * back(min(1, k))
    eyes(c, x0, y0, r, look[0], look[1], wide=1.15, brow=-.4)
    mouth(c, x0, y0 + r * .05, r, kind, t)


def therm(c, x, y, h, lvl, label="", t=0.0, col=None):
    """drawn thermometer (bulb at bottom); lvl 0..1 = mercury height"""
    col = col or (RED3 if lvl > .35 else hexc("4FA8FF"))
    c.set_source_rgba(*INK, .9); rrect(c, x - 52, y - h - 40, 104, h + 40, 52); c.fill(); c.arc(x, y + 30, 76, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, x - 30, y - h - 20, 60, h + 20, 30); c.fill(); c.arc(x, y + 30, 56, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*col); c.arc(x, y + 30, 44, 0, 2 * math.pi); c.fill()
    hh = max(0, min(1, lvl)) * (h - 10); rrect(c, x - 17, y - hh, 34, hh + 20, 17); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(4)
    for j in range(1, 9): yy = y - j * h / 9; c.move_to(x + 30, yy); c.line_to(x + 48, yy); c.stroke()
    if label: text(c, label, x, y + 150, 46, col=WHITE, stroke=8)


def frost(c, k, t=0.0):
    """white frost creeping in from the frame corners + edges"""
    if k <= 0: return
    q = eout(min(1, k)); rng = np.random.default_rng(7)
    for cx, cy in ((0, 0), (W, 0), (0, H), (W, H)):
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, 520 * q); g.add_color_stop_rgba(0, *FROST, .75); g.add_color_stop_rgba(.6, *ICE, .35); g.add_color_stop_rgba(1, *ICE, 0)
        c.set_source(g); c.arc(cx, cy, 520 * q, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, .85); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(26):
        cx, cy = [(0, 0), (W, 0), (0, H), (W, H)][rng.integers(4)]
        d = rng.uniform(60, 420) * q; an = math.atan2(H / 2 - cy, W / 2 - cx) + rng.uniform(-.8, .8)
        px, py = cx + d * math.cos(an), cy + d * math.sin(an); s = rng.uniform(14, 34) * q
        for j in range(3):
            a_ = j * math.pi / 3; c.move_to(px - s * math.cos(a_), py - s * math.sin(a_)); c.line_to(px + s * math.cos(a_), py + s * math.sin(a_)); c.stroke()


def icicles(c, k):
    if k <= 0: return
    q = eout(min(1, k)); rng = np.random.default_rng(11)
    for j in range(14):
        x = 30 + j * 77 + rng.uniform(-10, 10); L = rng.uniform(60, 170) * q
        g = cairo.LinearGradient(x, 0, x, L); g.add_color_stop_rgba(0, *FROST, .95); g.add_color_stop_rgba(1, *ICE, .6)
        c.set_source(g); c.move_to(x - 22, 0); c.line_to(x + 22, 0); c.line_to(x, L); c.close_path(); c.fill()


def breath(c, x, y, t, k=1.0):
    """breath fog puffs drifting from a mouth"""
    for j in range(3):
        u = ((t * 1.2) - j * .25) % 1.0
        if u < 0: continue
        c.set_source_rgba(1, 1, 1, .55 * (1 - u) * k); c.arc(x + 120 * u + 30 * j, y - 40 * u, 26 + 50 * u, 0, 2 * math.pi); c.fill()


def camcorder(c, t):
    """ghost-hunt camcorder overlay: REC dot + corner brackets + timecode"""
    c.set_source_rgba(1, 1, 1, .85); c.set_line_width(6)
    for (x, y, sx, sy) in ((70, 250, 1, 1), (1010, 250, -1, 1), (70, 1270, 1, -1), (1010, 1270, -1, -1)):
        c.move_to(x, y + sy * 70); c.line_to(x, y); c.line_to(x + sx * 70, y); c.stroke()
    if int(t * 2) % 2 == 0: c.set_source_rgb(*RED3); c.arc(118, 1120, 16, 0, 2 * math.pi); c.fill()
    text(c, "REC", 180, 1134, 40, col=WHITE, stroke=6)
    text(c, f"00:0{int(t) % 10}:{int(t * 30) % 30:02d}", 900, 1134, 34, col=WHITE, stroke=6)


def fridge(c, x, y, s, door, t):
    """drawn fridge whose interior shows the REAL nebula; door swings open by door 0..1"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("DDE6EE")); rrect(c, -230, -330, 460, 660, 34); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(10); rrect(c, -230, -330, 460, 660, 34); c.stroke()
    c.save(); rrect(c, -200, -300, 400, 600, 20); c.clip()
    S = _img("boom.png"); k = 640 / 700; c.translate(0, 0); c.scale(k, k); c.translate(-GC[0], -GC[1] - 120)
    c.set_source_surface(S, 0, 0); c.paint(); c.restore()
    c.set_source_rgba(1, 1, 1, .5); c.set_line_width(6)
    for yy in (-100, 100): c.move_to(-200, yy); c.line_to(200, yy); c.stroke()
    if door < 1:   # door panel (closing over the interior, hinged on the left)
        wdt = 460 * (1 - eout(door)); c.set_source_rgb(*hexc("F2F6FA")); rrect(c, -230, -330, max(8, wdt), 660, 34); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(10); rrect(c, -230, -330, max(8, wdt), 660, 34); c.stroke()
        if wdt > 80: c.set_line_width(16); c.move_to(-230 + wdt - 50, -120); c.line_to(-230 + wdt - 50, 40); c.stroke()
    else:
        c.set_source_rgba(.95, .97, 1, .9); c.move_to(-230, -330); c.line_to(-330, -380); c.line_to(-330, 380); c.line_to(-230, 330); c.close_path(); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    c.restore()


def beanie(c, x, y, r):
    c.set_source_rgb(*PINK); c.arc(x, y, r * .62, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(*YELLOW); rrect(c, x - r * .68, y - r * .08, r * 1.36, r * .2, r * .08); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(x, y - r * .66, r * .13, 0, 2 * math.pi); c.fill()


def chomp_star(c, x, y, r, t, bite=1.0):
    """drawn hungry star (round face, drooling grin) eyeing a small planet (tomorrow's teaser)"""
    g = cairo.RadialGradient(x, y, r * .2, x, y, r * 1.6); g.add_color_stop_rgba(0, 1, .85, .4, .9); g.add_color_stop_rgba(1, 1, .4, .1, 0)
    c.set_source(g); c.arc(x, y, r * 1.6, 0, 2 * math.pi); c.fill()
    for j in range(12):   # flame spikes
        an = j * math.pi / 6 + t * .6; c.set_source_rgb(*hexc("FF9A2A"))
        c.move_to(x + r * .9 * math.cos(an - .2), y + r * .9 * math.sin(an - .2)); c.line_to(x + r * 1.25 * math.cos(an), y + r * 1.25 * math.sin(an)); c.line_to(x + r * .9 * math.cos(an + .2), y + r * .9 * math.sin(an + .2)); c.fill()
    c.set_source_rgb(*hexc("FFC43A")); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    eyes(c, x, y - r * .05, r * 1.1, .9, .1, wide=.9, brow=.5)
    op = .25 + .25 * abs(math.sin(t * 6)) * bite
    c.set_source_rgb(*hexc("7A1530")); c.save(); c.translate(x + r * .05, y + r * .42); c.scale(r * .5, r * op); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.fill()
    c.set_source_rgb(1, 1, 1); c.rectangle(x - r * .3, y + r * .42, r * .7, r * .08); c.fill()
    px = x + r * (2.0 - .3 * math.sin(t * 2)); c.set_source_rgb(*hexc("4FA8FF")); c.arc(px, y + r * .2, r * .26, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, .5); c.arc(px - r * .08, y + r * .12, r * .08, 0, 2 * math.pi); c.fill()
    eyes(c, px, y + r * .25, r * .3, -.8, 0, wide=1.2, brow=.6)


def hook(c, t, face=0.0, cold=0.0):
    background(c, t)
    m = neb(c, t, zoom=1.18)
    if face > 0: ghost_face(c, m, face, t, look=(.4 * math.sin(t * 2), .2))
    therm(c, 930, 1050, 330, max(.05, .85 - cold), "", t)
    camcorder(c, t)
    return m


def s0(c, t, d):   # F We found the coldest place in the universe. And it looks like a ghost.
    TC = wi(0, 3, 1.0) - .1; TG = wi(0, 13, 3.9) - .15
    cold = min(.8, .3 + .5 * ease((t - TC) / 1.2)) if t > TC else .3 * ease(t / .5)
    m = hook(c, t, face=(t - TG) / .3 if t > TG else 0, cold=cold)
    if t > .2: chip(c, "REAL IMAGE: HUBBLE + ALMA", 330, 430, t - .2, size=38, bg=INK, fg=CYAN, edge=CYAN)
    if t > .6: series_banner(c, t - .6, y=312)
    if t > TC: chip(c, "COLD SPOT DETECTED", 480, 1010, t - TC, size=44, bg=RED3, fg=WHITE, edge=YELLOW)
    if t > TG: burst(c, "BOO!", 250, 640, 110, t - TG, bg=WHITE, fg=INK)
    sticker(c, "IT'S A GHOST?!" if t > TG else "COLDEST PLACE EVER?!", W / 2, 1234, 108, t - TG if t > TG else t + .5, bg=PINK, ang=-.04)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Why is it always a ghost?!
    background(c, t, dim=.8); deco(c, .05)
    m = neb(c, t + 4, 420, 300, 600, 760, zoom=1.15, edge=CYAN)
    ghost_face(c, m, 1, t, kind="o", look=(-.8, .3), scale=1.2)
    jit = 8 * math.sin(t * 40)
    c.set_source_rgba(*ICE, .95); rrect(c, 50 + jit, 680, 420, 400, 50); c.fill()
    eyes(c, 260 + jit, 860, 240, .6, 0, wide=1.3, brow=.7); mouth(c, 260 + jit, 880, 240, "o", t); sweat(c, 400, 740, 1.0, t)
    if t > .5: burst(c, "ALWAYS!", 260, 560, 100, t - .5, size=40)
    sticker(c, "WHY ALWAYS A GHOST?!", W / 2, 1234, 104, t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, CRED + " · faces drawn", t, x=40)


def s2(c, t, d):   # F The Boomerang Nebula: minus 458 Fahrenheit. One degree above absolute zero!
    TB = wi(2, 1, .27) - .1; TM = wi(2, 3, 1.6) - .1; TO = wi(2, 6, 3.6) - .15; TZ = wi(2, 9, 4.6) - .1
    background(c, t, dim=.85)
    if t < TO:
        m = neb(c, t + 1, 40, 250, 640, 900, zoom=1.0, edge=CYAN)
        if t > TB: chip(c, "BOOMERANG NEBULA", 360, 1100, t - TB, size=44, bg=INK, fg=YELLOW, edge=PINK)
        lvl = .85 - .8 * eout((t - TM) / 1.2) if t > TM else .85
        therm(c, 860, 1000, 560, lvl, "", t)
        v = int(round(70 - 528 * eout((t - TM) / 1.2))) if t > TM else 70
        panel(c, 700, 300, 340, 150, 1, edge=CYAN); text(c, f"{v}°F", 870, 405, 84, col=YELLOW if v > 0 else ICE, stroke=8)
        frost(c, (t - TM - .6) / 1.0 if t > TM + .6 else 0)
    else:   # absolute-zero scale: one degree above it
        frost(c, 1)
        x0, x1 = 160, 920; y = 760
        c.set_source_rgba(*INK, .9); rrect(c, 100, 420, 880, 640, 30); c.fill()
        c.set_source_rgb(*ICE); c.set_line_width(8); c.move_to(x0, y); c.line_to(x1, y); c.stroke()
        text(c, "KELVIN", W / 2, 500, 48, col=CYAN)
        for j, lab in enumerate(("0", "1", "2", "3")):
            xx = x0 + j * (x1 - x0) / 3; c.move_to(xx, y - 30); c.line_to(xx, y + 30); c.stroke(); text(c, lab, xx, y + 100, 60, col=WHITE)
        xb = x0 + (x1 - x0) / 3 * eout((t - TO) / .5)
        c.set_source_rgb(*YELLOW); c.arc(xb, y, 30, 0, 2 * math.pi); c.fill()
        text(c, "BOOMERANG", xb, y - 70, 40, col=YELLOW, stroke=6)
        if t > TZ:
            c.set_source_rgba(*RED3, 1); c.set_line_width(10); c.move_to(x0, y - 140); c.line_to(x0, y + 200); c.stroke()
            chip(c, "ABSOLUTE ZERO", x0 + 150, 1000, t - TZ, size=40, bg=RED3, fg=WHITE, edge=YELLOW)
    if t < TM: s = ("BOOMERANG NEBULA", PINK, WHITE, YELLOW, t - TB)
    elif t < TO: s = ("MINUS 458°F!", YELLOW, INK, PINK, t - TM)
    else: s = ("1° ABOVE ABSOLUTE ZERO!", PINK, WHITE, YELLOW, t - TO)
    sticker(c, s[0], W / 2, 1234, 104 if t > TO else 112, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.03)
    tag(c, "NASA JPL: about 1 K = -458 °F · " + CRED, t, x=40)


def s3(c, t, d):   # M Classic ghost move. The room gets cold.
    TR = wi(3, 4, 1.6) - .1
    background(c, t, dim=.8)
    m = neb(c, t + 6, 40, 250, 1000, 1000, zoom=1.1, edge=CYAN)
    ghost_face(c, m, 1, t, kind="zig", look=(.5, 0))
    if t > .3: stamp(c, "CLASSIC.", 760, 1020, t - .3, col=PINK, size=110)
    if t > TR:
        icicles(c, (t - TR) / .5); frost(c, (t - TR) / .6)
        c.set_source_rgba(*ICE, .95); rrect(c, 70, 880, 330, 300, 46); c.fill()
        eyes(c, 235, 1020, 240, 0, 0, wide=1.0, lid=.35); mouth(c, 235, 1030, 240, "zig", t); breath(c, 300, 1110, t - TR)
    sticker(c, "THE ROOM GETS COLD..." if t > TR else "CLASSIC GHOST MOVE", W / 2, 1234, 104, t - TR if t > TR else t + .1, bg=ICE if t > TR else PINK, fg=INK if t > TR else WHITE, outline=PINK if t > TR else YELLOW, ang=.03)
    tag(c, CRED + " · face, frost + icicles drawn", t, x=40)


def s4(c, t, d):   # F Even the Big Bang's leftover glow is warmer!
    TW = wi(4, 7, 1.9) - .1
    background(c, t, dim=.85)
    photo(c, "cmb.png", t, 60, 300, 960, 480, fx=.5, fy=.5, zoom=1.02, drift=.01, edge=YELLOW)
    chip(c, "BIG BANG'S LEFTOVER GLOW", W / 2, 840, t - .1, size=40, bg=INK, fg=YELLOW, edge=YELLOW)
    lv = ease(t / .6)
    therm(c, 200, 1080, 160, .14 + .04 * lv, "", t, col=hexc("FF8A3A")); therm(c, 620, 1080, 160, .12 * (1 - .9 * lv) + .02, "", t, col=hexc("4FA8FF"))
    text(c, "~2.7 K", 390, 990, 52, col=hexc("FF8A3A"), stroke=8); text(c, "BIG BANG", 390, 1050, 34, col=WHITE, stroke=6)
    text(c, "~1 K", 800, 990, 52, col=ICE, stroke=8); text(c, "BOOMERANG", 830, 1050, 34, col=WHITE, stroke=6)
    if t > TW: burst(c, "WARMER!", 880, 860, 110, t - TW, bg=hexc("FF8A3A"), fg=WHITE, size=38)
    sticker(c, "THE BIG BANG IS WARMER!" if t > TW else "EVEN THE BIG BANG'S GLOW...", W / 2, 1234, 96, t - TW if t > TW else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
    tag(c, "Planck map: ESA and the Planck Collaboration · NASA JPL: colder than the Big Bang's afterglow", t, x=40)


def s5(c, t, d):   # F A dying star is blasting out gas at 300,000 mph. Cosmic refrigerator!
    TS = wi(5, 1, .22) - .1; TB = wi(5, 4, 1.0) - .1; TN = wi(5, 8, 2.6) - .1; TF = wi(5, 12, 4.9) - .15
    background(c, t, dim=.85)
    if t < TF:
        m = neb(c, t, 40, 250, 1000, 1000, zoom=1.0 + .6 * ease(t / 1.2), fy=.5, edge=CYAN)
        sx, sy = m(723, 690)
        pul = 1 + .15 * math.sin(t * 9)
        g = cairo.RadialGradient(sx, sy, 0, sx, sy, 120 * pul); g.add_color_stop_rgba(0, 1, 1, .9, 1); g.add_color_stop_rgba(.3, 1, .85, .5, .8); g.add_color_stop_rgba(1, 1, .5, .3, 0)
        c.set_source(g); c.arc(sx, sy, 120 * pul, 0, 2 * math.pi); c.fill()
        if t > TS: chip(c, "DYING STAR", sx, sy + 170, t - TS, size=42, bg=INK, fg=YELLOW, edge=PINK)
        if t > TB:   # gas streaming out in an hourglass
            rng = np.random.default_rng(3)
            for _ in range(70):
                an = rng.choice([-1, 1]) * math.pi / 2 + rng.uniform(-.5, .5); sp = rng.uniform(.4, 1); ph = rng.uniform(0, 1)
                u = ((t - TB) * .9 * sp + ph) % 1.0; dd = 40 + 520 * u
                c.set_source_rgba(*ICE, .8 * (1 - u)); c.arc(sx + dd * math.cos(an), sy + dd * math.sin(an), 7 + 6 * u, 0, 2 * math.pi); c.fill()
        if t > TN:
            v = int(300000 * eout((t - TN) / 1.0)); panel(c, 140, 1000, 800, 160, t - TN, edge=YELLOW)
            text(c, f"{v:,} MPH", W / 2, 1112, 96, col=YELLOW, stroke=10)
    else:
        frost(c, .6)
        fridge(c, W / 2, 760, 1.05, (t - TF) / .45, t)
        if t > TF + .3: burst(c, "FRIDGE!", 850, 400, 100, t - TF - .3, bg=ICE, fg=INK, size=38)
    if t < TB: s = ("A DYING STAR...", PINK, WHITE, YELLOW, t - TS)
    elif t < TN: s = ("BLASTING OUT GAS", PINK, WHITE, YELLOW, t - TB)
    elif t < TF: s = ("300,000 MPH!", YELLOW, INK, PINK, t - TN)
    else: s = ("COSMIC REFRIGERATOR!", ICE, INK, PINK, t - TF)
    sticker(c, s[0], W / 2, 1234, 108, s[4], bg=s[1], fg=s[2], outline=s[3], ang=.03)
    tag(c, "ESA: ~500,000 km/h wind (~310,000 mph); NASA JPL: \"a cosmic refrigerator\" · star glow, gas + fridge drawn", t, x=40)


def s6(c, t, d):   # M A ghost with a fridge. 5,000 light-years away, and I need a jacket.
    TL = wi(6, 5, 1.4) - .1; TJ = wi(6, 9, 3.2) - .15
    background(c, t, dim=.8); frost(c, .5 + .3 * ease((t - TJ) / .5) if t > TJ else .5)
    if t < TL:
        fridge(c, 760, 760, .8, 1, t)
        m = neb(c, t + 3, 70, 420, 420, 520, zoom=1.2, edge=CYAN); ghost_face(c, m, 1, t, kind="o", look=(1, 0), scale=1.3)
        if t > .3: burst(c, "ROOMMATES?!", 300, 340, 110, t - .3, size=34)
    else:
        m = neb(c, t + 3, 560, 300, 460, 560, zoom=1.0, edge=CYAN); ghost_face(c, m, 1, t, kind="o", look=(-1, .2), scale=.9)
        chip(c, "5,000 LIGHT-YEARS AWAY", W / 2, 940, t - TL, size=44, bg=INK, fg=CYAN, edge=CYAN)
        jit = 7 * math.sin(t * 55) if t > TJ else 0
        c.set_source_rgba(*ICE, .95); rrect(c, 80 + jit, 320, 400, 400, 56); c.fill()
        eyes(c, 280 + jit, 530, 300, 0, -.2, wide=.95, lid=.25); mouth(c, 280 + jit, 540, 300, "zig", t)
        if t > TJ: beanie(c, 280 + jit, 400, 300 * back(min(1, (t - TJ) / .3))); breath(c, 360, 640, t)
        if t > TJ: burst(c, "BRRR!", 880, 1080, 100, t - TJ, bg=ICE, fg=INK, size=40)
    s = ("A GHOST WITH A FRIDGE", PINK, WHITE, YELLOW, t + .1) if t < TL else (("I NEED A JACKET!", ICE, INK, PINK, t - TJ) if t > TJ else ("5,000 LIGHT-YEARS AWAY", YELLOW, INK, PINK, t - TL))
    sticker(c, s[0], W / 2, 1234, 100, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.03)
    tag(c, "NASA JPL: about 5,000 light-years away, in Centaurus · " + CRED, t, x=40)


def s7(c, t, d):   # F Follow Space Scandals! Tomorrow: the star that ate its own planet.
    TT = wi(7, 3, 1.5) - .1; TA = wi(7, 7, 2.6) - .1
    background(c, t)
    if t < TT:
        m = neb(c, t, 190, 400, 700, 620, edge=CYAN); ghost_face(c, m, 1, t, kind="o")
        sticker(c, "FOLLOW", W / 2, 1120, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t, y=300, size=70)
    else:
        tt = t - TT; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        chomp_star(c, W / 2 - 140, 860, 210 * back(min(1, tt / .35)), t, bite=1.0 if t > TA else .3)
        if t > TA: burst(c, "YUM?!", 850, 600, 100, t - TA, bg=YELLOW, fg=INK)
        sticker(c, "STAR ATE A PLANET?!" if t > TA else "TOMORROW...", W / 2, 1234, 112, t - TA if t > TA else tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Next: NASA Webb's planet-swallowing star · drawn illustration", tt, x=40)


def s8(c, t, d):   # M Is it getting colder in here?
    TC = wi(8, 3, .9) - .1
    m = hook(c, t + 3, face=1.0, cold=.3 + .5 * ease(t / 1.6))
    frost(c, .3 + .4 * ease(t / 1.5))
    sticker(c, "GETTING COLDER...?" if t > TC else "IS IT...", W / 2, 1234, 108, t - TC if t > TC else t + .05, bg=ICE, fg=INK, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the star that ate its own planet", W / 2, 1200, 38, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = ()
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .25), ("ding", .6), ("tick", a(0, 3, -.1)), ("hiss", a(0, 3, .1)), ("thunk", a(0, 13, -.15)), ("pop", a(0, 13, 0))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("scratch", s[1] + .05), ("trombone", s[1] + .5)]
    ev += [("ding", a(2, 1, -.1)), ("whoosh", a(2, 3, -.1)), ("hiss", a(2, 3, .3)), ("crack", a(2, 6, -.15)), ("thunk", a(2, 9, -.1))]
    ev += [("thunk", s[3] + .3), ("crack", a(3, 4, -.1)), ("hiss", a(3, 4, 0))]
    ev += [("whoosh", s[4] + .05), ("ding", a(4, 7, -.1))]
    ev += [("bubble", a(5, 1, -.1)), ("whoosh", a(5, 3, -.1)), ("tick", a(5, 8)), ("tick", a(5, 8, .2)), ("ding", a(5, 9)), ("clank", a(5, 12, -.1))]
    ev += [("pop", s[6] + .3), ("whoosh", a(6, 5, -.1)), ("thunk", a(6, 9, -.15)), ("hiss", a(6, 9, 0))]
    ev += [("pop", s[7] + .05), ("ding", a(7, 3)), ("thunk", a(7, 7, -.1))]
    ev += [("hiss", s[8] + .2), ("crack", a(8, 3, -.1)), ("pop", s[NSC] + .3)]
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
