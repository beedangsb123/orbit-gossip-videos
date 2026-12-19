"""Orbit Gossip 023 — Space Scandals: "MY GOOD SIDE" (celebrity photo shoot) — Iapetus, Saturn's two-faced moon.
Facts: NASA Science "Iapetus" (leading hemisphere albedo 0.03-0.05, "as dark as coal"; trailing hemisphere 0.5-0.6 -> over 10x brighter;
Giovanni Cassini discovered it on 25 Oct 1671 and "could only see Iapetus on the west side of Saturn"; may be sweeping up particles from Phoebe);
NASA/JPL "Cassini is on the trail of a runaway mystery" (2009, Denk: "Dusty material spiraling in from outer moons hits Iapetus head-on").
Teaser: TrES-2b, "Alien world is blacker than coal" (Harvard CfA, 2011: reflects less than 1 percent of light) — drawn, no photo exists.
Images: Iapetus PIA08384 (NASA/JPL/Space Science Institute, Cassini, 10 Sep 2007, cut out as disc), Cassini Regio close-up PIA06167 (NASA/JPL/SSI),
Saturn PIA11141 (NASA/JPL/Space Science Institute). Coal, spray gun, windshield, bugs, faces, sponge = drawn.
Work-dir images: iap.png (1400 px, moon radius ~694), dark.png, saturn.png, logo_og.png, hd_disc.png.
usage (work dir with meta.json + script_el.json): python render_023.py stills <prefix> t1 t2 ... | python render_023.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, sweat, deco, sticker, tag
_img = R._img
CRED = "Iapetus: NASA/JPL/Space Science Institute (Cassini)"
RED2 = hexc("E0303A"); TAN = hexc("C8783A"); COALC = hexc("17141A"); BUG = hexc("B8D23A"); GLASS = hexc("9FD8FF"); WHITEC = (1, 1, 1)


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def iap(c, x, y, r, rot=0.0, a=1.0, glow=0.0, sx=1.0):
    """REAL Cassini Iapetus (PIA08384): bright trailing side left, dark Cassini Regio upper right"""
    if glow:
        g = cairo.RadialGradient(x, y, r * .9, x, y, r * 1.25); g.add_color_stop_rgba(0, 1, .95, .85, glow); g.add_color_stop_rgba(1, 1, .9, .8, 0); c.set_source(g); c.arc(x, y, r * 1.25, 0, 2 * math.pi); c.fill()
    S = _img("iap.png"); k = 2 * r / (S.get_width() * 694 / 700)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k * sx, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def half_glow(c, x, y, r, side, col, a):
    """tint one half of the moon (side=-1 left/bright, +1 right/dark)"""
    if a <= 0: return
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip(); c.set_source_rgba(*col, a)
    c.rectangle(x if side > 0 else x - r, y - r, r, 2 * r); c.fill(); c.restore()


def coal(c, x, y, s, t=0.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    pts = [(-120, -20), (-70, -95), (20, -110), (105, -60), (125, 30), (60, 95), (-50, 100), (-115, 55)]
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); c.set_source_rgb(*COALC); c.fill_preserve(); c.set_source_rgb(*hexc("3A3542")); c.set_line_width(5); c.stroke()
    for (a, b, d) in ((-60, -60, 1), (30, -70, 1), (70, 10, 1), (-30, 30, 1)):
        c.set_source_rgba(1, 1, 1, .25 + .15 * math.sin(t * 5 + a)); c.move_to(a, b); c.line_to(a + 30 * d, b - 12); c.line_to(a + 22, b + 10); c.close_path(); c.fill()
    c.restore()


def spray_gun(c, x, y, s, t, on=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("FF8A3D")); rrect(c, -40, -30, 220, 80, 24); c.fill()
    c.set_source_rgb(*INK); c.rectangle(-90, -8, 60, 26); c.fill()
    c.set_source_rgb(*hexc("FFB36B")); rrect(c, 120, 40, 50, 150, 16); c.fill()
    c.set_source_rgb(*hexc("E8D5B0")); rrect(c, 20, -120, 90, 95, 14); c.fill(); text(c, "TAN", 65, -60, 34, col=TAN)
    c.restore()
    if on > 0:
        rg = np.random.default_rng(int(t * 30))
        for j in range(int(90 * on)):
            q = rg.random(); px = x - 90 * s - q * 330 + rg.normal(0, 8); py = y + rg.normal(0, 40 + 120 * q)
            c.set_source_rgba(*TAN, .7 * (1 - q * .6)); c.arc(px, py, 4 + 6 * rg.random(), 0, 2 * math.pi); c.fill()


def bug_splat(c, x, y, s, seed=0, k=1.0):
    if k <= 0: return
    rg = np.random.default_rng(seed); e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(s * e, s * e)
    c.set_source_rgba(*BUG, .92); c.arc(0, 0, 34, 0, 2 * math.pi); c.fill()
    for j in range(9):
        an = rg.random() * 2 * math.pi; L = 40 + 50 * rg.random(); c.arc(math.cos(an) * L, math.sin(an) * L, 6 + 9 * rg.random(), 0, 2 * math.pi); c.fill()
        c.set_line_width(7); c.move_to(0, 0); c.line_to(math.cos(an) * L, math.sin(an) * L); c.stroke()
    c.set_source_rgb(*INK); c.arc(-8, -6, 7, 0, 2 * math.pi); c.fill(); c.arc(12, -4, 7, 0, 2 * math.pi); c.fill()
    c.restore()


def windshield(c, t, k_bugs, wipe):
    """car windshield in front of the REAL Iapetus; bugs splat on the glass"""
    iap(c, W / 2, 720, 400, rot=.02 * t)
    c.save(); c.move_to(80, 330); c.line_to(1000, 330); c.line_to(1060, 1120); c.line_to(20, 1120); c.close_path(); c.set_source_rgba(*GLASS, .12); c.fill_preserve()
    c.set_source_rgb(*hexc("2A2A33")); c.set_line_width(46); c.stroke(); c.restore()
    for j, (bx, by, s_) in enumerate(((700, 560, 1.1), (840, 820, .9), (600, 900, .8), (900, 470, .7), (480, 640, .75), (760, 690, .6))):
        bug_splat(c, bx, by, s_, seed=j, k=(k_bugs - j * .18) / .2)
    # wiper
    an = -1.3 + 1.0 * math.sin(wipe * math.pi) if wipe > 0 else -1.3
    c.save(); c.translate(300, 1110); c.rotate(an); c.set_source_rgb(*INK); rrect(c, -10, -12, 620, 24, 10); c.fill(); c.restore()
    c.set_source_rgb(*hexc("22202A")); c.rectangle(0, 1130, W, 260); c.fill(); deco(c, .06)
    c.set_source_rgb(*hexc("3A3744")); c.arc(250, 1300, 150, math.pi, 2 * math.pi); c.set_line_width(30); c.stroke()


def dust_stream(c, t, x, y, r, k=1.0, seed=4):
    rg = np.random.default_rng(seed)
    for j in range(int(70 * k)):
        ph = rg.random(); q = (t * .9 + ph) % 1; yy = y - r * .8 + rg.random() * r * 1.4
        x0 = W + 80; x1 = x + math.sqrt(max(0, r * r - (yy - y) ** 2)) * .95
        px = lerp(x0, x1, q); L = 50 + 40 * rg.random()
        c.set_source_rgba(*hexc("C9A58A"), .85 * min(1, (1 - q) * 4)); c.set_line_width(5); c.move_to(px, yy); c.line_to(px + L, yy); c.stroke()


def sponge(c, x, y, s, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgb(*hexc("FFE14D")); rrect(c, -110, -60, 220, 120, 26); c.fill(); c.set_source_rgb(*hexc("2FBF71")); rrect(c, -110, -90, 220, 40, 14); c.fill()
    c.set_source_rgba(*hexc("D9B42E"), 1)
    for (a, b) in ((-60, -10), (-10, 20), (40, -5), (75, 30), (-80, 30)): c.arc(a, b, 9, 0, 2 * math.pi); c.fill()
    c.restore()


def bubbles(c, x, y, t, n=10, seed=8, a=1.0):
    rg = np.random.default_rng(seed)
    for j in range(n):
        ph = rg.random(); q = (t * .6 + ph) % 1; bx = x + (rg.random() - .5) * 500 + 20 * math.sin(t * 3 + j); by = y - q * 400; br = 14 + 22 * rg.random()
        c.set_source_rgba(1, 1, 1, .7 * a * (1 - q)); c.set_line_width(4); c.arc(bx, by, br, 0, 2 * math.pi); c.stroke()


def eyepiece(c, t, cx, cy, R0):
    """old telescope view: dark vignette with a round field"""
    c.save(); c.rectangle(0, 0, W, H); c.arc_negative(cx, cy, R0, 2 * math.pi, 0); c.set_source_rgba(*hexc("0A0614"), .5); c.fill_preserve(); c.clip(); deco(c, .1); c.restore()
    c.set_source_rgb(*hexc("B8893A")); c.set_line_width(26); c.arc(cx, cy, R0 + 12, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*hexc("7A5A22")); c.set_line_width(8); c.arc(cx, cy, R0 + 30, 0, 2 * math.pi); c.stroke()


HX, HY, HR = W / 2, 760, 430      # hook: Iapetus big in the middle


def s0(c, t, d):   # F This moon has a good side... and a really bad side.
    TG = wi(0, 4, 1.18); TA = wi(0, 6, 2.46); TB = wi(0, 9, 3.94); background(c, t)
    pan = 60 * ease((t - TA) / 1.4) if t > TA else 0
    iap(c, HX - pan, HY, HR * (1 + .025 * t), rot=.03 * math.sin(t * .8), glow=.25)
    if t < 1: ring_pulse(c, HX, HY, HR + 10, t)
    if t > .35 and t < 1.0: camera_flashes(c, t - .35)
    if t > TG - .1:
        half_glow(c, HX - pan, HY, HR, -1, YELLOW, .12 * min(1, (t - TG + .1) / .3))
        chip(c, "GOOD SIDE", 270, 560, t - TG + .1, size=56, bg=WHITE, fg=INK, edge=YELLOW)
        for j in range(3): sparkle(c, 220 + j * 90, 420 + 60 * j, 34, t, ph=j)
    if t > TB - .12:
        half_glow(c, HX - pan, HY, HR, 1, RED2, .22 * min(1, (t - TB + .12) / .25))
        chip(c, "BAD SIDE", 800, 1010, t - TB + .12, size=60, bg=RED2, fg=WHITE, edge=YELLOW)
    sticker(c, "TWO-FACED MOON?!", W / 2, 1234, 118, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    if t > .2: chip(c, "REAL PHOTO", 210, 430, t - .2, size=46, bg=INK, fg=CYAN, edge=CYAN)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Ooh. Show me the bad side.
    TS = wi(1, 1, 1.06); TB = wi(1, 4, 1.5); background(c, t, dim=.6)
    z = 1 + .35 * eout(min(1, t / .5)) + .5 * ease((t - TS) / .6)
    iap(c, W / 2 - 330 * (z - 1), 760 + 220 * (z - 1), 520 * z)
    # viewfinder
    c.set_source_rgb(1, 1, 1); c.set_line_width(10)
    for (x, y, dx, dy) in ((90, 320, 1, 1), (990, 320, -1, 1), (90, 1130, 1, -1), (990, 1130, -1, -1)):
        c.move_to(x, y + 90 * dy); c.line_to(x, y); c.line_to(x + 90 * dx, y); c.stroke()
    if int(t * 3) % 2 == 0: c.set_source_rgb(*RED2); c.arc(150, 400, 20, 0, 2 * math.pi); c.fill()
    text(c, "REC", 230, 415, 44, col=WHITE, stroke=6)
    text(c, f"ZOOM {z * 2:.1f}X", 860, 415, 44, col=WHITE, stroke=6)
    if t > TB - .1: sticker(c, "THE BAD SIDE", W / 2, 1234, 128, t - TB + .1, bg=RED2, outline=YELLOW, ang=-.03)
    else: sticker(c, "OOH...", W / 2, 1234, 130, t + .05, bg=PINK, ang=.04)
    tag(c, CRED, t - .2, x=40)


def s2(c, t, d):   # F Dark as coal! And the other half? Over ten times brighter.
    TC = wi(2, 2, .79); TA = wi(2, 3, 1.63) - .05; TO = wi(2, 7, 2.91); TT = wi(2, 8, 3.27); TBr = wi(2, 10, 3.99)
    if t < TA:
        background(c, t, dim=.7)
        photo_panel(c, "dark.png", t, x=60, y=300, w=960, h=820, zoom=1.05, fx=.45, fy=.55, edge=RED2)
        chip(c, "REAL CASSINI CLOSE-UP", W / 2, 360, t - .1, size=46, bg=INK, fg=CYAN, edge=CYAN)
        if t > TC - .2: coal(c, 800, 960, .9 * back(min(1, (t - TC + .2) / .3)), t, rot=.1)
        sticker(c, "DARK AS COAL!" if t > TC - .1 else "THE DARK SIDE", W / 2, 1234, 124, t + .05 if t < TC - .1 else t - TC + .1, bg=INK, fg=YELLOW, outline=PINK, ang=-.03)
        tag(c, "NASA Science: dark side reflects only ~3-5% of sunlight", t, x=50)
    else:
        tt = t - TA; background(c, t)
        iap(c, 430, 760, 330, rot=.02 * t, glow=.2 + .5 * ease((t - TO) / .6))
        half_glow(c, 430, 760, 330, 1, INK, .35)
        # brightness meter
        lvl = 1 + 9 * ease((t - TO) / (TT - TO + .35)) if t > TO else 1
        c.set_source_rgb(*INK); rrect(c, 840, 380, 130, 760, 30); c.fill(); c.set_source_rgb(*YELLOW); c.set_line_width(6); rrect(c, 840, 380, 130, 760, 30); c.stroke()
        hh = 720 * lvl / 10; c.set_source_rgb(*lerpc(hexc("6F6690"), YELLOW, lvl / 10)); rrect(c, 860, 1120 - hh, 90, hh, 22); c.fill()
        text(c, f"{lvl:.0f}X" + ("+" if lvl > 9.95 else ""), 905, 340, 70, col=YELLOW, stroke=10)
        chip(c, "BRIGHT SIDE", 330, 1050, tt - .1, size=50, bg=WHITE, fg=INK, edge=YELLOW)
        if t > TBr - .1:
            for j in range(5): sparkle(c, 200 + j * 70, 520 + 50 * math.sin(j), 40, t, ph=j)
        if t > TT - .1: sticker(c, "10X BRIGHTER", W / 2, 1234, 128, t - TT + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        else: sticker(c, "THE OTHER HALF?", W / 2, 1234, 116, tt, bg=PINK, ang=-.03)
        tag(c, "NASA Science: bright side reflects ~50-60% -> over 10x more", tt, x=50)


def s3(c, t, d):   # M So Iapetus got half a spray tan.
    TH = wi(3, 3, 1.51); TS = wi(3, 5, 1.91); background(c, t, dim=.8); c.set_source_rgba(*hexc("FF8A3D"), .08); c.paint(); deco(c, .06)
    chip(c, "SPACE TANNING SALON", W / 2, 360, t + .1, size=54, bg=PINK, fg=WHITE, edge=YELLOW)
    iap(c, 430, 780, 330)
    half_glow(c, 430, 780, 330, 1, TAN, .25 * ease((t - .2) / 1.2))
    eyes(c, 400, 760, 300, .8, 0, wide=1.0, brow=.3); mouth(c, 400, 780, 300, "o")
    spray_gun(c, 900, 780, 1.0, t, on=min(1, max(0, t - .15) / .2))
    if t > TH - .1:
        c.set_source_rgba(*YELLOW, .9); c.set_line_width(8); c.set_dash([22, 16]); c.move_to(430, 420); c.line_to(430, 1140); c.stroke(); c.set_dash([])
    if t > TS - .1: sticker(c, "HALF A SPRAY TAN", W / 2, 1234, 122, t - TS + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.04)
    else: sticker(c, "IAPETUS", W / 2, 1234, 128, t + .05, bg=PINK, ang=.03)
    tag(c, "Joke · moon = real Cassini photo, spray gun drawn", t - .2, x=60)


def s4(c, t, d):   # F In sixteen seventy-one, astronomers could only spot it on one side of Saturn.
    T16 = wi(4, 1, .34); TA = wi(4, 3, 1.82); TO = wi(4, 5, 2.7); T1 = wi(4, 9, 3.9); TS = wi(4, 12, 4.66)
    background(c, t); cx, cy, R0 = W / 2, 760, 450
    c.set_source_rgb(*hexc("05030A")); c.arc(cx, cy, R0, 0, 2 * math.pi); c.fill()
    rg = np.random.default_rng(12)
    for j in range(40): c.set_source_rgba(1, 1, 1, .3 + .5 * rg.random()); c.arc(cx + (rg.random() - .5) * 2 * R0 * .9, cy + (rg.random() - .5) * 2 * R0 * .9, 1.5 + 2 * rg.random(), 0, 2 * math.pi); c.fill()
    S = _img("saturn.png"); k = 520 / S.get_width(); c.save(); c.translate(cx, cy); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_operator(cairo.OPERATOR_LIGHTEN); c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore(); c.set_operator(cairo.OPERATOR_OVER)
    # Iapetus as a dot: visible on the west (left), fades on the east (right)
    q = ((t - TA) / 2.2) if t > TA else 0
    an = math.pi * min(1, q) if q < 1 else math.pi
    dx = cx - 360 * math.cos(an); dy = cy + 40 * math.sin(an)
    bright = 1 - .9 * ease((dx - cx + 60) / 240)
    c.set_source_rgba(1, 1, .9, bright); c.arc(dx, dy, 14, 0, 2 * math.pi); c.fill()
    if bright > .5: ring_pulse(c, dx, dy, 34, t, col=YELLOW, a=bright)
    eyepiece(c, t, cx, cy, R0)
    text(c, "WEST", 250, 920, 46, col=WHITE, stroke=8); text(c, "EAST", 830, 920, 46, col=WHITE, stroke=8)
    if t > T16 - .1: stamp(c, "1671", 830, 380, t - T16 + .1, col=PINK, size=110)
    if t > TA - .1: chip(c, "ASTRONOMERS' VIEW", 330, 360, t - TA + .1, size=46)
    if dx > cx + 150 and t > TA: text(c, "?!", dx, dy - 40, 90, col=PINK, stroke=10)
    if t > T1 - .1:
        c.set_source_rgba(*YELLOW, .9); c.set_line_width(8); c.arc(cx - 360, cy, 80, 0, 2 * math.pi); c.stroke(); chip(c, "ONLY HERE", cx - 300, cy - 140, t - T1 + .1, size=46, bg=YELLOW, fg=INK)
    if t > TO - .1: sticker(c, "ONLY ON ONE SIDE?!", W / 2, 1234, 112, t - TO + .1, bg=PINK, ang=-.03)
    else: sticker(c, "THE YEAR 1671", W / 2, 1234, 116, t, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    tag(c, "NASA Science: Cassini could only see Iapetus on Saturn's west side · Saturn: NASA/JPL/SSI", t, x=40)


def s5(c, t, d):   # M Because it only posed from its good side!
    TP = wi(5, 3, .97); TG = wi(5, 6, 1.61); background(c, t, dim=.8); c.set_source_rgba(*PINK, .1); c.paint(); deco(c, .07)
    # red carpet
    c.set_source_rgb(*hexc("B0102E")); c.move_to(380, 1150); c.line_to(700, 1150); c.line_to(900, 1400); c.line_to(180, 1400); c.close_path(); c.fill()
    flip = math.cos(math.pi * ease((t - TP + .2) / .4)) if t > TP - .2 else 1.0
    iap(c, W / 2, 740, 340, sx=max(.03, abs(flip)) * (1 if flip >= 0 else -1))
    if t > TP + .2:
        half_glow(c, W / 2, 740, 340, -1, YELLOW, 0); eyes(c, W / 2 - 60, 700, 280, -.9, 0, lid=.35, brow=-.2); mouth(c, W / 2 - 60, 720, 280, "flat")
    if t > TP - .15: camera_flashes(c, t - TP + .15)
    if t > TG - .1: sticker(c, "GOOD SIDE ONLY!", W / 2, 1234, 128, t - TG + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.04)
    else: sticker(c, "POSING!", W / 2, 1234, 132, t + .05, bg=PINK, ang=.04)
    chip(c, "NO PHOTOS OF MY DARK SIDE", W / 2, 360, t - .1, size=46, bg=INK, fg=YELLOW)
    tag(c, "Joke · from Earth, the bright side faced us when it was west of Saturn", t - .2, x=50)


def s6(c, t, d):   # F Its dark side? Dust from other moons hits it head-on, like bugs on a windshield.
    TD = wi(6, 3, 1.46) - .1; TH = wi(6, 9, 3.14); TL = wi(6, 10, 3.95) - .1; TBg = wi(6, 11, 4.22)
    if t < TD:
        background(c, t); iap(c, HX, HY, 400); half_glow(c, HX, HY, 400, 1, RED2, .18)
        arrow(c, 900, 420, 760, 560, col=YELLOW, w=20, k=eout(t / .3)); chip(c, "THE DARK SIDE", W / 2, 360, t, size=56, bg=INK, fg=YELLOW)
        sticker(c, "ITS DARK SIDE?", W / 2, 1234, 120, t, bg=INK, fg=YELLOW, outline=PINK, ang=.03); tag(c, CRED, t, x=40)
    elif t < TL:
        tt = t - TD; background(c, t); iap(c, 470, 780, 360, rot=.01 * t)
        dust_stream(c, t, 470, 780, 360, k=min(1, tt / .4))
        chip(c, "DUST FROM OTHER MOONS", W / 2, 360, tt, size=50)
        if t > TH - .05: burst(c, "SPLAT!", 760, 560, max(20, 150 * eout((t - TH + .05) / .2)), t - TH + .05, bg=YELLOW, fg=INK)
        sticker(c, "HEAD-ON!", W / 2, 1234, 130, t - TH + .1 if t > TH - .1 else tt, bg=PINK, ang=-.03)
        tag(c, "NASA/JPL: dust spiraling in from outer moons hits Iapetus head-on", tt, x=50)
    else:
        tt = t - TL; background(c, t); windshield(c, t, k_bugs=(t - TBg + .1) / .8, wipe=max(0, min(1, (tt - 1.0) / .8)))
        sticker(c, "BUGS ON A WINDSHIELD", W / 2, 1234, 106, tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)


def s7(c, t, d):   # M So it just never washes its face.
    TN = wi(7, 3, .91); TF = wi(7, 6, 1.87); background(c, t, dim=.8); c.set_source_rgba(*CYAN, .06); c.paint(); deco(c, .05)
    iap(c, W / 2, 760, 370); half_glow(c, W / 2, 760, 370, 1, INK, .3)
    eyes(c, W / 2, 720, 320, -.6, 0, lid=.45, brow=-.5); mouth(c, W / 2, 740, 320, "wavy")
    sx = lerp(1180, 860, eout(min(1, t / .4))); bounce = 40 * abs(math.sin(t * 7)) if t > TN else 0
    sponge(c, sx + bounce, 560, .9, ang=-.3); bubbles(c, W / 2, 1100, t, a=.8)
    if t > TN - .1: chip(c, "NOPE.", 860, 420, t - TN + .1, size=60, bg=RED2, fg=WHITE, edge=YELLOW)
    sticker(c, "NEVER WASHES ITS FACE", W / 2, 1234, 104, t - TN + .1 if t > TN - .1 else t, bg=PINK, ang=-.04)
    tag(c, "Joke · moon = real Cassini photo", t - .2, x=60)


def s8(c, t, d):   # F Tomorrow on Space Scandals: the planet darker than coal.
    TP = wi(8, 5, 2.36); TD = wi(8, 6, 2.84); background(c, t)
    e = back(min(1, (t - TP + .3) / .35))
    if e > .03:
        r = 300 * e; g = cairo.RadialGradient(W / 2, 800, r * .95, W / 2, 800, r * 1.3); g.add_color_stop_rgba(0, 1, .3, .2, .55); g.add_color_stop_rgba(1, 1, .2, .2, 0)
        c.set_source(g); c.arc(W / 2, 800, r * 1.3, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*hexc("0B090D")); c.arc(W / 2, 800, r, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, .45, .3, .5); c.set_line_width(6); c.arc(W / 2, 800, r - 3, math.pi * .7, math.pi * 1.6); c.stroke()
        chip(c, "ILLUSTRATION", 260, 1080, t - TP, size=40, bg=INK, fg=WHITE, edge=CYAN)
    if t > TD - .1: coal(c, 830, 1040, .7, t, rot=-.2)
    sticker(c, "TOMORROW", W / 2, 340, 110, t + .1, bg=PINK, ang=-.05); series_banner(c, t - .35, y=470, size=60)
    if t > TD - .1: sticker(c, "DARKER THAN COAL?!", W / 2, 1234, 118, t - TD + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
    tag(c, "Next: TrES-2b (Harvard CfA, 2011) · drawn, no photo exists", t - .2, x=60)


def s9(c, t, d):   # M Meanwhile, Iapetus? Still posing from its good side.
    TS = wi(9, 2, 1.91); background(c, t)
    iap(c, HX, HY, HR * (1 + .02 * t), rot=.03 * math.sin(t * .8), glow=.25)
    if t > TS - .15: camera_flashes(c, t - TS + .15)
    if t > TS - .1: sticker(c, "STILL POSING...", W / 2, 1234, 124, t - TS + .1, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the planet darker than coal", W / 2, 1200, 42, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = (9,)
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .35), ("ding", .6), ("ding", a(0, 4)), ("thunk", a(0, 9))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("whoosh", s[1] + .1), ("whoosh", a(1, 1)), ("thunk", a(1, 4))]
    ev += [("thunk", a(2, 2)), ("whoosh", a(2, 3, -.05)), ("tick", a(2, 7)), ("tick", a(2, 8)), ("ding", a(2, 10))]
    ev += [("hiss", s[3] + .15), ("pop", a(3, 3)), ("ding", a(3, 5))]
    ev += [("thunk", a(4, 1)), ("whoosh", a(4, 3)), ("ding", a(4, 5)), ("pop", a(4, 9))]
    ev += [("whoosh", a(5, 3, -.2)), ("ding", a(5, 6)), ("trombone", a(5, 7, .3))]
    ev += [("whoosh", a(6, 3, -.1)), ("crack", a(6, 9)), ("whoosh", a(6, 10, -.1)), ("pop", a(6, 11)), ("pop", a(6, 11, .2)), ("pop", a(6, 11, .4))]
    ev += [("whoosh", s[7] + .05), ("thunk", a(7, 3)), ("trombone", a(7, 6, .3))]
    ev += [("ding", s[8] + .1), ("whoosh", a(8, 5, -.3)), ("ding", a(8, 6)), ("whoosh", s[9] + .05), ("thunk", a(9, 2)), ("pop", s[NSC] + .3)]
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
