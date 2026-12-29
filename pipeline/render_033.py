"""Orbit Gossip 033 — Space Scandals: "MIDNIGHT SNACK" — ZTF SLRN-2020, the star that ate its own planet (New Year's Day post).
Facts: NASA/JPL (Apr 2025) "NASA Webb's Autopsy of Planet Swallowed by Star Yields Surprise": ~12,000 light-years away; planet about Jupiter-sized; the star did NOT swell up to
envelop it, the planet's orbit shrank over millions of years until it was engulfed; Webb NIRSpec found a hot disk (ring) of molecular gas close to the star + colder dust cloud.
MIT News (3 May 2023, De et al., Nature): star "became more than 100 times brighter over just 10 days". Webb result: Lau et al. 2025, ApJ.
Teaser: ESA Cheops (Jan 2022): WASP-103b is deformed "more like a rugby ball than a sphere" (= football), almost twice Jupiter's size.
Images: star.png = NASA, ESA, CSA, R. Crawford (STScI) ARTIST'S CONCEPT (dark sky made transparent; labelled as illustration on screen); planet.png = Hubble Jupiter 2017
(NASA/ESA, GSFC e000103) as a labelled STAND-IN for the planet (no photo of it exists). Faces, mouth, Webb, phone, football = drawn.
usage (work dir with meta.json + script_el.json): python render_033.py stills <prefix> t1 t2 ... | python render_033.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag, sweat, webb_tel
_img = R._img
CRED = "Star art: NASA, ESA, CSA, R. Crawford (STScI)"
CRED2 = CRED + " · planet stand-in: Hubble's Jupiter"
LIGHT = hexc("FFE9C9"); RED3 = hexc("FF4A4A"); GREEN = hexc("7BE07B"); MAW = hexc("6A1230")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def disc(c, name, x, y, r, rot=0.0, a=1.0, sx=1.0):
    S = _img(name); k = 2 * r / S.get_width(); c.save(); c.translate(x, y); c.rotate(rot); c.scale(k * sx, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def glow(c, x, y, r, col=(1, .75, .35), a=.7):
    g = cairo.RadialGradient(x, y, r * .1, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def star(c, x, y, r, rot=0.0):
    """NASA's illustrated star + ring; r = radius of the star's disc"""
    glow(c, x, y, r * 2.3); disc(c, "star.png", x, y, r * 870 / 330, rot)


def maw(c, x, y, r, op):
    """big cartoon mouth, op 0..1"""
    op = max(.03, op); c.save(); c.translate(x, y + r * .36); c.scale(r * .58, r * .56 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*MAW); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(r * .05); c.stroke()
    if op > .25:
        c.save(); c.translate(x, y + r * .36); c.scale(r * .55, r * .53 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.clip()
        c.set_source_rgb(1, 1, 1)
        for s_ in (-1, 1):
            for j in range(-3, 3): rrect(c, x + j * r * .19 + 2, y + r * .36 + s_ * r * .53 * op - r * .1, r * .18, r * .2, r * .04); c.fill()
        c.set_source_rgb(*hexc("FF6F91")); c.save(); c.translate(x, y + r * .36 + r * .42 * op); c.scale(r * .3, r * .22 * op); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill(); c.reset_clip()


def planet_f(c, x, y, r, t, face=True, look=(0, 0), rot=0.0):
    disc(c, "planet.png", x, y, r, rot)
    if face: eyes(c, x, y - r * .05, r * 1.15, *look, wide=1.15, brow=-.8); mouth(c, x, y + r * .02, r * 1.1, "o", t)


def reactor(c, x, y, t, kind="o", look=(0, 0), jit=0, w=400, h=400, **kw):
    x += jit * math.sin(t * 45); c.set_source_rgba(*hexc("BFEFFF"), .96); rrect(c, x - w / 2, y - h / 2, w, h, 50); c.fill_preserve(); c.set_source_rgb(*PINK); c.set_line_width(7); c.stroke()
    eyes(c, x, y - 10, w * .72, *look, **kw); mouth(c, x, y + 10, w * .72, kind, t)


def bits(c, x, y, t, n=26, seed=4, col=("E9B48A", "FFF1D8", "C96A4A")):
    if t <= 0 or t > 1.4: return
    rng = np.random.default_rng(seed)
    for j in range(n):
        an = rng.uniform(0, 2 * math.pi); v = rng.uniform(250, 750); px = x + v * t * math.cos(an); py = y + v * t * math.sin(an) + 500 * t * t
        c.set_source_rgba(*hexc(col[j % len(col)]), max(0, 1 - t / 1.4)); c.arc(px, py, rng.uniform(7, 20), 0, 2 * math.pi); c.fill()


def hook(c, t, eat):
    """eat 0: planet in front of the open mouth ... 1: gone"""
    background(c, t); x, y, r = W / 2, 740 + 6 * math.sin(t * 3), 335
    chew = eat >= 1; star(c, x, y, r * (1.03 + .02 * math.sin(t * 14) if chew else 1), .03 * math.sin(t))
    eyes(c, x, y - r * .2, r * 1.25, .1 if chew else .45, -.1 if chew else .6, wide=1.05, brow=.5)
    maw(c, x, y, r, .1 + .22 * abs(math.sin(t * 11)) if chew else 1.0)
    if eat < 1:
        e = ease(eat); pr = lerp(165, 40, e); planet_f(c, lerp(x + 225, x, e), lerp(y + 245, y + r * .4, e), pr, t, look=(-.6, -.8))
    return x, y, r


def s0(c, t, d):   # F This star ate its own planet! The whole planet!
    TA = wi(0, 2, .85) - .05; TW = wi(0, 7, 2.8) - .1; TP = wi(0, 5, 1.57)
    x, y, r = hook(c, t, 0 if t < .5 else min(1, (t - .5) / (TA - .2)))
    TE = .5 + TA - .2
    if t > TE: bits(c, x, y + 130, t - TE)
    if t > .15: chip(c, "NASA ILLUSTRATION", 250, 400, t - .15, size=36, bg=INK, fg=CYAN, edge=CYAN)
    if t > .6: series_banner(c, t - .6, y=305)
    if t > TE: burst(c, "CHOMP!", 855, 480, 130, t - TE)
    if TP < t < TW + .1: chip(c, "ITS OWN PLANET!", W / 2, 1100, t - TP, size=46, bg=RED3, fg=WHITE)
    s = ("THE WHOLE PLANET!", YELLOW, INK, PINK, t - TW) if t > TW else ("ATE A PLANET?!", PINK, WHITE, YELLOW, t + .5)
    sticker(c, s[0], W / 2, 1234, 122, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.04); tag(c, CRED2, t - .2, x=40)


def s1(c, t, d):   # M Without even chewing?!
    TC = wi(1, 2, .8) - .1
    background(c, t, dim=.85); star(c, 760, 560, 190); eyes(c, 760, 520, 230, -.5, .3, lid=.35); maw(c, 760, 560, 190, .05)
    # gulp lump travelling down
    reactor(c, 300, 850, t, "o", (.7, -.6), jit=6, w=440, h=440, wide=1.25, brow=-.8); sweat(c, 460, 700, 1.1, t)
    if t > TC: stamp(c, "0 CHEWS", 770, 950, t - TC, col=YELLOW, size=100)
    sticker(c, "NO CHEWING?!" if t > TC else "WITHOUT EVEN...", W / 2, 1234, 118, t - TC if t > TC else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03); tag(c, CRED, t, x=40)


def s2(c, t, d):   # F One Jupiter-sized gulp. And the star got a hundred times brighter in ten days!
    TJ = wi(2, 1, .63) - .1; TG = wi(2, 2, 1.67) - .1; TS = wi(2, 5, 2.75) - .3; TH = wi(2, 8, 3.4) - .1; TD = wi(2, 12, 4.87) - .1
    background(c, t)
    if t < TS:
        e = ease((t - TG + .25) / .45) if t > TG - .25 else 0
        x, y, r = 760, 620, 210; star(c, x, y, r); eyes(c, x, y - 40, 260, -.6, .5, brow=.5); maw(c, x, y, r, 1 if e < 1 else .06)
        if e < 1: planet_f(c, lerp(330, x, e), lerp(850, y + 80, e), lerp(230, 30, e), t, look=(.7, -.8))
        if t > TJ and e < .5: chip(c, "JUPITER-SIZED", 330, 1120, t - TJ, size=46, bg=INK, fg=YELLOW)
        if e >= 1: burst(c, "GULP!", 330, 820, 170, t - TG - .2)
        s = ("ONE GULP!", PINK, WHITE, YELLOW, t - TG) if t > TG else ("ONE JUPITER-SIZED...", PINK, WHITE, YELLOW, t + .1)
    else:
        k = eout((t - TH) / 1.4) if t > TH else 0; x, y = W / 2, 640
        for j in range(16):
            an = j * math.pi / 8 + t * .35; L = 330 + 520 * k; c.set_source_rgba(1, .9, .5, .12 + .33 * k); c.move_to(x + 200 * math.cos(an - .09), y + 200 * math.sin(an - .09)); c.line_to(x + L * math.cos(an - .05), y + L * math.sin(an - .05)); c.line_to(x + L * math.cos(an + .05), y + L * math.sin(an + .05)); c.line_to(x + 200 * math.cos(an + .09), y + 200 * math.sin(an + .09)); c.fill()
        glow(c, x, y, 420 + 380 * k, (1, .95, .7), .35 + .5 * k); rr = 200 + 45 * k; star(c, x, y, rr); eyes(c, x, y - 30, rr * 1.25, 0, 0, wide=1 + .3 * k, brow=-.3); mouth(c, x, y, rr * 1.2, "o", t)
        if t > TH:
            panel(c, 90, 960, 430, 170, t - TH, edge=YELLOW); text(c, f"{max(1, int(round(100 * k)))}x", 305, 1082, 118, col=YELLOW, stroke=10)
            dy = max(1, min(10, int(1 + 9 * (t - TH) / max(.5, TD + .15 - TH))))
            c.set_source_rgb(1, 1, 1); rrect(c, 580, 950, 390, 190, 24); c.fill(); c.set_source_rgb(*RED3); rrect(c, 580, 950, 390, 58, 24); c.fill(); text(c, "CALENDAR", 775, 994, 36, col=WHITE); text(c, f"DAY {dy}", 775, 1108, 92, col=INK)
        s = ("IN JUST 10 DAYS!", PINK, WHITE, YELLOW, t - TD) if t > TD else (("100x BRIGHTER!", YELLOW, INK, PINK, t - TH) if t > TH else ("THEN THE STAR...", PINK, WHITE, YELLOW, t - TS))
    sticker(c, s[0], W / 2, 1234, 112, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.03)
    tag(c, CRED2 if t < TS else "MIT / Nature 2023: 100+ times brighter in 10 days · " + CRED, t, x=40)


def s3(c, t, d):   # M That's not a glow-up. That's heartburn!
    TG = wi(3, 3, .66) - .1; TH = wi(3, 5, 1.86) - .15
    background(c, t, dim=.9); x, y, r = W / 2, 690, 260
    if t < TH:
        star(c, x, y, r); mouth(c, x, y - 10, r * 1.2, "flat"); sunglasses(c, x, y, r, t + .05)
        for j, (sx, sy) in enumerate(((180, 480), (900, 520), (860, 940), (230, 930))): R.star(c, sx, sy, 34 + 10 * math.sin(t * 7 + j), t)
        chip(c, "GLOW-UP?", W / 2, 1090, t + .1, size=52, bg=INK, fg=YELLOW)
        if t > TG: stamp(c, "NOPE", 700, 860, t - TG, col=RED3, size=170)
        s = ("NOT A GLOW-UP", PINK, WHITE, YELLOW, t + .1)
    else:
        tt = t - TH; jx = 9 * math.sin(t * 50); star(c, x + jx, y, r); c.set_source_rgba(.55, .85, .35, .28); c.arc(x + jx, y, r, 0, 2 * math.pi); c.fill()
        eyes(c, x + jx, y - 30, r * 1.2, 0, .6, wide=1, brow=-1.1); mouth(c, x + jx, y, r * 1.2, "zig", t); sweat(c, x + 200, y - 180, 1.4, t)
        for j in range(5):
            q = (t * 1.6 + j * .2) % 1; fx = x - 200 + j * 100; h = 150 * (1 - q); c.set_source_rgba(1, .45 + .3 * q, .15, 1 - q); c.move_to(fx - 34, 1010 - 90 * q); c.curve_to(fx - 40, 940 - 90 * q, fx, 940 - h - 90 * q, fx, 860 - 90 * q); c.curve_to(fx + 10, 930 - 90 * q, fx + 40, 950 - 90 * q, fx + 34, 1010 - 90 * q); c.fill()
        burst(c, "OOF!", 200, 450, 120, tt)
        s = ("HEARTBURN!", RED3, WHITE, YELLOW, tt)
    sticker(c, s[0], W / 2, 1234, 128, s[4], bg=s[1], fg=s[2], outline=s[3], ang=.03); tag(c, CRED + " · faces drawn", t, x=40)


def takeout(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgb(1, 1, 1); c.move_to(-120, -80); c.line_to(120, -80); c.line_to(90, 110); c.line_to(-90, 110); c.close_path(); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    c.arc(0, -80, 80, math.pi, 2 * math.pi); c.stroke(); text(c, "LEFTOVERS", 0, 30, 34, col=RED3); c.restore()


def spiral_xy(u, x, y, r0=430, r1=150, turns=3.2):
    an = -.6 + u * turns * 2 * math.pi; rr = lerp(r0, r1, u); return x + rr * math.cos(an), y + rr * .8 * math.sin(an)


def spiral(c, x, y, u, turns=3.2):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, a in ((22, .25), (8, .95)):
        c.set_source_rgba(*CYAN, a); c.set_line_width(lw); c.move_to(*spiral_xy(0, x, y, turns=turns))
        for j in range(1, 200):
            if j / 199 > u: break
            c.line_to(*spiral_xy(j / 199, x, y, turns=turns))
        c.stroke()


def s4(c, t, d):   # F Then the Webb telescope checked the leftovers. The star never grabbed it. The planet spiraled in for millions of years!
    TL = wi(4, 6, 1.86) - .15; TS = wi(4, 7, 3.14) - .1; TN = wi(4, 9, 3.62) - .1; TP = wi(4, 12, 4.9) - .1; TM = wi(4, 17, 6.66) - .1
    background(c, t)
    if t < TS:
        star(c, 800, 460, 130); c.save(); x0 = lerp(-300, 380, eout(t / .5)); webb_tel(c, x0, 720, 1.25, t); c.restore()
        if t > wi(4, 2, .5): chip(c, "WEBB TELESCOPE", 380, 1100, t - wi(4, 2, .5), size=44, bg=INK, fg=CYAN, edge=CYAN)
        if t > TL: takeout(c, 830, 900, 1.35 * back(min(1, (t - TL) / .3)))
        s = ("CHECKED THE LEFTOVERS", YELLOW, INK, PINK, t - TL) if t > TL else ("THEN WEBB SHOWED UP", PINK, WHITE, YELLOW, t + .1)
    elif t < TP:
        x, y, r = W / 2, 680, 250; star(c, x, y, r); eyes(c, x, y - 30, r * 1.2, .4 * math.sin(t * 4), -.3, wide=1.15, brow=-.9); mouth(c, x, y, r * 1.2, "o")
        for s_ in (-1, 1):   # hands up
            hx, hy = x + s_ * 370, 480 + 10 * math.sin(t * 9); c.set_source_rgb(*hexc("FFC43A")); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(38); c.move_to(x + s_ * 235, 720); c.line_to(hx, hy); c.stroke()
            c.set_line_width(20)
            for f in (-1, 0, 1): c.move_to(hx, hy); c.line_to(hx + f * 34, hy - 72); c.stroke()
            c.arc(hx, hy, 36, 0, 2 * math.pi); c.fill()
        if t > TN: stamp(c, "NEVER GRABBED IT", W / 2, 1040, t - TN, col=YELLOW, size=92, ang=-.06)
        s = ("THE STAR DIDN'T DO IT?!", PINK, WHITE, YELLOW, t - TS)
    else:
        x, y = W / 2, 720; u = min(1, (t - TP) / max(1, d - TP - .1)); spiral(c, x, y, u); star(c, x, y, 105); px, py = spiral_xy(u, x, y); planet_f(c, px, py, 74, t, look=(0, 0))
        if t > TM: panel(c, 190, 1015, 700, 110, t - TM, edge=YELLOW); text(c, "FOR MILLIONS OF YEARS", W / 2, 1089, 56, col=YELLOW, stroke=8)
        s = ("IT SPIRALED IN!", YELLOW, INK, PINK, t - TP)
    sticker(c, s[0], W / 2, 1234, 108, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.03)
    tag(c, CRED if t < TP else "NASA Webb: orbit shrank over millions of years · " + CRED, t, x=40)


def s5(c, t, d):   # M Millions of years? Slowest food delivery ever!
    TS = wi(5, 3, 1.78) - .1; TD = wi(5, 5, 2.5) - .1; TE = wi(5, 6, 3.06) - .1
    background(c, t, dim=.85); reactor(c, 255, 800, t, "flat" if t < TS else "zig", (.7, 0), w=370, h=400, lid=.3, wide=1.05)
    px, py, pw, ph = 500, 290, 500, 850; c.set_source_rgb(*INK); rrect(c, px, py, pw, ph, 54); c.fill(); c.set_source_rgb(*hexc("F7F3FF")); rrect(c, px + 18, py + 18, pw - 36, ph - 36, 40); c.fill()
    text(c, "YOUR ORDER", px + pw / 2, py + 90, 46, col=INK); c.save(); rrect(c, px + 40, py + 120, pw - 80, 340, 24); c.clip(); c.set_source_rgb(*SPACE); c.paint()
    c.save(); c.translate(px + pw / 2, py + 290); c.scale(.40, .40); spiral(c, 0, 0, 1); star(c, 0, 0, 110); u = .15 + .1 * t; qx, qy = spiral_xy(u, 0, 0); planet_f(c, qx, qy, 80, t); c.restore(); c.restore()
    text(c, "1 x PLANET (LARGE)", px + pw / 2, py + 525, 38, col=INK); text(c, "ARRIVING IN", px + pw / 2, py + 590, 34, col=PURPLE); text(c, "MILLIONS OF YEARS", px + pw / 2, py + 648, 44, col=RED3)
    c.set_source_rgb(.85, .82, .92); rrect(c, px + 50, py + 680, pw - 100, 24, 12); c.fill(); c.set_source_rgb(*GREEN); rrect(c, px + 50, py + 680, 30 + 14 * t, 24, 12); c.fill()
    if t > TD:
        for j in range(5):
            c.set_source_rgb(*(YELLOW if j == 0 else (.8, .77, .87))); cx, cy = px + 90 + j * 80, py + 768; c.move_to(cx, cy - 32)
            for q in range(1, 10): rr = 32 if q % 2 == 0 else 14; c.line_to(cx + rr * math.sin(q * math.pi / 5), cy - rr * math.cos(q * math.pi / 5))
            c.close_path(); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    if t > TS: burst(c, "SLOWEST\nEVER!", 235, 470, 150, t - TS, size=46)
    sticker(c, "SLOWEST DELIVERY EVER!" if t > TS else "MILLIONS OF YEARS?!", W / 2, 1234, 104, t - TS if t > TS else t + .1, bg=YELLOW if t > TS else PINK, fg=INK if t > TS else WHITE, outline=PINK if t > TS else YELLOW, ang=.03)
    tag(c, "Joke app, real timescale (NASA Webb 2025) · " + CRED, t, x=40)


def s6(c, t, d):   # F And it left a ring of hot gas behind.
    TR = wi(6, 4, .77) - .1; TH = wi(6, 6, 1.17) - .1
    background(c, t); r = 200 * (1 + .05 * t); x, y = W / 2, 700; star(c, x, y, r)
    if t > TR:   # trace the illustrated ring
        k = eout((t - TR) / .8); c.save(); c.translate(x - r * .01, y + r * .04); c.rotate(-.31); c.scale(r * 2.02, r * .67); c.arc(0, 0, 1.0, .3, .3 + 2 * math.pi * k); c.restore(); c.set_source_rgba(*CYAN, .9); c.set_line_width(9); c.set_dash([26, 16]); c.stroke(); c.set_dash([])
    if t > TH: chip(c, "HOT GAS", 830, 1010, t - TH, size=54, bg=RED3, fg=WHITE, edge=YELLOW)
    chip(c, "FOUND BY WEBB · NASA ILLUSTRATION", W / 2, 370, t + .05, size=42, bg=INK, fg=CYAN, edge=CYAN)
    sticker(c, "A RING OF HOT GAS!" if t > TR else "IT LEFT...", W / 2, 1234, 116, t - TR if t > TR else t + .1, bg=PINK, ang=-.03)
    tag(c, "NASA Webb: hot disk of molecular gas · " + CRED, t, x=40)


def s7(c, t, d):   # M Hot gas. After dinner. Classy.
    TA = wi(7, 2, 1.22) - .1; TC = wi(7, 4, 2.5) - .1
    background(c, t, dim=.9); x, y, r = 700, 560, 200; star(c, x, y, r); eyes(c, x, y - 25, r * 1.2, .6, -.7, lid=.2); maw(c, x, y, r, .25 if t > TA else .06)
    if t > .15:
        for j in range(5):
            q = ((t - .15) * .7 + j * .2) % 1; cloud(c, x - 40 - 330 * q, y + 110 + 180 * q, .5 + .9 * q, col=hexc("FFB36B"), a=.75 * (1 - q))
    reactor(c, 280, 940, t, "flat", (.6, -.7), w=360, h=340, lid=.4)
    if t > TA: burst(c, "BUUURP!", 270, 480, 150, t - TA, size=48)
    if t > TC: stamp(c, "CLASSY.", 690, 1060, t - TC, col=YELLOW, size=130)
    sticker(c, "AFTER DINNER..." if t > TA else "HOT GAS.", W / 2, 1234, 120, t - TA if t > TA else t + .1, bg=PINK, ang=.03); tag(c, CRED + " · faces + clouds drawn", t, x=40)


def football(c, x, y, r, t, k=1.0):
    """Hubble's Jupiter squeezed into a football (stand-in for WASP-103b) with drawn laces"""
    c.save(); c.translate(x, y); c.rotate(-.25 + .06 * math.sin(t * 3)); w = lerp(r, r * 1.5, k)
    c.move_to(-w, 0); c.curve_to(-w * .55, -r * 1.15, w * .55, -r * 1.15, w, 0); c.curve_to(w * .55, r * 1.15, -w * .55, r * 1.15, -w, 0); c.close_path(); p = c.copy_path(); c.save(); c.clip()
    disc(c, "planet.png", 0, 0, r * 1.05, sx=1.55); c.set_source_rgba(.75, .3, .08, .3); c.paint(); c.restore(); c.append_path(p); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
    c.set_source_rgb(1, 1, 1); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-w * .3, -r * .42); c.line_to(w * .3, -r * .42); c.stroke()
    for j in range(-2, 3): c.move_to(j * w * .13, -r * .54); c.line_to(j * w * .13, -r * .30); c.stroke()
    eyes(c, 0, r * .15, r * 1.0, .3, 0, wide=1.1, brow=.4); mouth(c, 0, r * .17, r, "flat"); c.restore()


def s8(c, t, d):   # F Follow Space Scandals! Tomorrow: the planet shaped like a football.
    TT = wi(8, 3, 1.84) - .1; TF = wi(8, 6, 3.04) - .1
    background(c, t)
    if t < TT:
        star(c, W / 2, 730, 220); eyes(c, W / 2, 700, 265, 0, 0, wide=1.1, brow=-.3); maw(c, W / 2, 730, 220, .4); sticker(c, "FOLLOW", W / 2, 1120, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t + .1, y=330, size=74)
    else:
        tt = t - TT; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        football(c, W / 2, 830, 240 * back(min(1, tt / .35)), t, eout((t - TF) / .5) if t > TF else 0)
        sticker(c, "FOOTBALL PLANET?!" if t > TF else "THE PLANET...", W / 2, 1234, 116, t - TF if t > TF else tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03); tag(c, "Next: ESA Cheops' stretched planet · Hubble's Jupiter used as a stand-in", tt, x=40)


def s9(c, t, d):   # M Sorry, that star ate what?!
    TW = wi(9, 4, 1.62) - .1
    hook(c, t, 0); reactor(c, 190, 1010, t, "o", (.7, -.7), jit=4 if t > TW else 0, w=270, h=270, wide=1.3, brow=-.8)
    if t > TW: burst(c, "WHAT?!", 850, 440, 130, t - TW)
    series_banner(c, t, y=305); sticker(c, "ATE WHAT?!" if t > TW else "SORRY...", W / 2, 1234, 122, t - TW if t > TW else t + .1, bg=PINK, ang=-.04); tag(c, CRED2, t, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the planet shaped like a football", W / 2, 1200, 38, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = ()
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .2), ("ding", .6), ("whoosh", .7), ("crack", a(0, 3, 0)), ("thunk", a(0, 7, -.1))] + [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("scratch", s[1] + .05), ("thunk", a(1, 2, -.1)), ("ding", a(2, 1, -.1)), ("bubble", a(2, 2, 0)), ("whoosh", a(2, 5, -.3)), ("tick", a(2, 8)), ("tick", a(2, 9)), ("tick", a(2, 10)), ("ding", a(2, 12))]
    ev += [("ding", s[3] + .1), ("thunk", a(3, 3, -.1)), ("hiss", a(3, 5, -.1)), ("trombone", a(3, 5, .1))]
    ev += [("whoosh", s[4] + .05), ("ding", a(4, 2)), ("pop", a(4, 6, -.1)), ("thunk", a(4, 9, -.1)), ("whoosh", a(4, 12, -.1)), ("ding", a(4, 17, -.1))]
    ev += [("tick", s[5] + .3), ("tick", s[5] + .8), ("thunk", a(5, 3, -.1)), ("scratch", a(5, 5, -.1)), ("whoosh", a(6, 4, -.1)), ("hiss", a(6, 6, 0)), ("hiss", s[7] + .1), ("bubble", a(7, 2, -.1)), ("thunk", a(7, 4, -.1))]
    ev += [("pop", s[8] + .05), ("ding", a(8, 3)), ("whoosh", a(8, 6, -.1)), ("scratch", s[9] + .05), ("thunk", a(9, 4, -.1)), ("pop", s[NSC] + .3)]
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
