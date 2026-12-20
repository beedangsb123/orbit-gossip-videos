"""Orbit Gossip 024 — Space Scandals: "THE GOTH PHASE" — TrES-2b, the planet blacker than coal.
Facts: Harvard CfA "Alien world is blacker than coal" (Kipping & Spiegel 2011, MNRAS Letters; Kepler): reflects less than 1 percent of the light falling
on it; "considerably less reflective than black acrylic paint"; more than 1,800 F; "faint red glow, much like a burning ember or the coils on an
electric stove"; vaporized sodium/potassium or gaseous titanium oxide may absorb light but "none of these chemicals fully explain the extreme blackness";
~750 light-years away. NASA Science exoplanet catalog TrES-2 b: 1.49 Jupiter masses, orbit 2.5 days.
Teaser: Neptune, windiest planet (NASA Science Neptune: winds over 1,200 mph / 2,000 km/h).
Images: PIA11985 "Host to Hot Jupiter" — Kepler first-light zoom with TrES-2 at the centre (NASA/JPL-Caltech, 8 Apr 2009) = kep.png (1200 px, star at 597,592);
Neptune PIA01492 (NASA/JPL, Voyager 2) = nep.png (1200 px, radius ~592). The planet itself = drawn (no photo of TrES-2b exists).
usage (work dir with meta.json + script_el.json): python render_024.py stills <prefix> t1 t2 ... | python render_024.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag
_img = R._img
CRED = "Stars: NASA/JPL-Caltech (Kepler) · planet: illustration, no photo exists"
RED2 = hexc("E0303A"); EMBER = hexc("FF4A2A"); COALC = hexc("17141A"); PAINTC = hexc("2B2B30"); BLK = hexc("050407")
KX, KY = 803, 797      # TrES-2 in kep.png (1613 px crop of PIA11985)


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def _kfit(sx_t, sy_t, x, y, w, h, zoom, t):
    S = _img("kep.png"); n = S.get_width(); k = max(w / n, h / n) * zoom * (1 + .01 * t)
    fx = (KX - (sx_t - x - w / 2) / k) / n; fy = (KY - (sy_t - y - h / 2) / k) / n
    return fx, fy, k


def kepler(c, t, x=40, y=280, w=1000, h=1100, zoom=1.6, a=1.0, edge=YELLOW, star=(800, 560)):
    """REAL Kepler first-light zoom (PIA11985); TrES-2 = the star in the centre of the original, placed at `star`"""
    fx, fy, k = _kfit(star[0], star[1], x, y, w, h, zoom, t)
    img_box(c, "kep.png", x, y, w, h, fx=fx, fy=fy, zoom=zoom * (1 + .01 * t), a=a, edge=edge)


def kstar_xy(star=(800, 560), **kw):
    return star


def bp(c, x, y, r, t=0.0, glow=.35, rim=.5):
    """TrES-2b (drawn): near-black disc, faint ember-red glow"""
    if glow > 0:
        g = cairo.RadialGradient(x, y, r * .92, x, y, r * 1.35); g.add_color_stop_rgba(0, 1, .28, .14, glow); g.add_color_stop_rgba(1, 1, .2, .1, 0)
        c.set_source(g); c.arc(x, y, r * 1.35, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*BLK); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip()
    for j in range(7):                                   # barely-there bands
        yy = y - r + (j + .5) * 2 * r / 7 + 6 * math.sin(t * .7 + j)
        c.set_source_rgba(.2, .05, .04, .25); c.set_line_width(r * .09); c.move_to(x - r, yy); c.curve_to(x - r / 3, yy - 10, x + r / 3, yy + 10, x + r, yy); c.stroke()
    g = cairo.RadialGradient(x, y, r * .6, x, y, r); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 1, .25, .12, .5 * rim); c.set_source(g); c.paint()
    c.restore()
    c.set_source_rgba(1, .35, .2, .55 * rim); c.set_line_width(5); c.arc(x, y, r - 2, math.pi * .65, math.pi * 1.55); c.stroke()


def goth(c, x, y, r, t, k=1.0, lx=0.0):
    """goth makeover: eyeliner eyes, spiked choker"""
    eyes(c, x, y, r, lx, 0, wide=.9, lid=.42, brow=-.3)
    for s_ in (-1, 1):
        ex, ey, er = x + s_ * r * .34, y - r * .12, r * .23 * .9
        c.set_source_rgb(*INK); c.set_line_width(r * .045); c.move_to(ex - er * 1.1, ey); c.line_to(ex + s_ * er * 1.6, ey - er * .55 * (1 if s_ > 0 else 1)); c.stroke()
    if k > 0:
        cy = y + r * .78; c.set_source_rgb(*hexc("1A1A1F")); c.set_line_width(r * .09); c.arc(x, y, r * .86, math.pi * .3, math.pi * .7); c.stroke()
        for j in range(7):
            an = math.pi * (.32 + j * .06); px, py = x + math.cos(an) * r * .86, y + math.sin(an) * r * .86
            c.set_source_rgb(*hexc("C8CCD6")); c.move_to(px - 12, py); c.line_to(px + math.cos(an) * 40 * k, py + math.sin(an) * 40 * k); c.line_to(px + 12, py); c.close_path(); c.fill()
        mouth(c, x, y, r, "flat")


def coal(c, x, y, s, t=0.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    pts = [(-120, -20), (-70, -95), (20, -110), (105, -60), (125, 30), (60, 95), (-50, 100), (-115, 55)]
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); c.set_source_rgb(*COALC); c.fill_preserve(); c.set_source_rgb(*hexc("5A5466")); c.set_line_width(6); c.stroke()
    for (a, b) in ((-60, -60), (30, -70), (70, 10), (-30, 30)):
        c.set_source_rgba(1, 1, 1, .3 + .15 * math.sin(t * 5 + a)); c.move_to(a, b); c.line_to(a + 30, b - 12); c.line_to(a + 22, b + 10); c.close_path(); c.fill()
    c.restore()


def swatch(c, x, y, w, h, col, name, t, k=1.0, crown=False):
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(e, e)
    c.set_source_rgba(0, 0, 0, .4); rrect(c, -w / 2 + 8, -h / 2 + 10, w, h, 22); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -w / 2, -h / 2, w, h, 22); c.fill()
    c.set_source_rgb(*col); rrect(c, -w / 2 + 22, -h / 2 + 22, w - 44, h - 130, 14); c.fill()
    text(c, name, 0, h / 2 - 42, 44, col=INK)
    if crown:
        c.set_source_rgb(*YELLOW); c.move_to(-60, -h / 2 - 10); c.line_to(-60, -h / 2 - 80); c.line_to(-30, -h / 2 - 40); c.line_to(0, -h / 2 - 95); c.line_to(30, -h / 2 - 40); c.line_to(60, -h / 2 - 80); c.line_to(60, -h / 2 - 10); c.close_path(); c.fill()
    c.restore()


def paint_can(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("B9BEC9")); rrect(c, -110, -120, 220, 250, 20); c.fill(); c.set_source_rgb(*PAINTC); c.rectangle(-110, -60, 220, 110); c.fill()
    text(c, "BLACK", 0, -2, 46, col=WHITE); text(c, "PAINT", 0, 40, 34, col=WHITE)
    c.set_source_rgb(*hexc("8A909C")); c.set_line_width(10); c.arc(0, -120, 90, math.pi, 2 * math.pi); c.stroke(); c.restore()


def stove(c, x, y, s, t, heat=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("2A2A33")); rrect(c, -420, -330, 840, 660, 40); c.fill(); c.set_source_rgb(*hexc("4A4A58")); c.set_line_width(10); rrect(c, -420, -330, 840, 660, 40); c.stroke()
    col = lerpc(hexc("55505A"), EMBER, heat)
    g = cairo.RadialGradient(0, 0, 40, 0, 0, 300); g.add_color_stop_rgba(0, 1, .3, .15, .45 * heat); g.add_color_stop_rgba(1, 1, .3, .15, 0); c.set_source(g); c.arc(0, 0, 300, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*col); c.set_line_width(24); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for rr in (60, 120, 180, 240): c.arc(0, 0, rr, .25, 2 * math.pi - .25); c.stroke()
    c.restore()


def check_row(c, x, y, s, k, t, size=54):
    if k <= 0: return
    c.set_source_rgb(1, 1, 1); rrect(c, x, y - 40, 70, 70, 12); c.fill()
    e = min(1, k / .25); c.set_source_rgb(*hexc("2FBF71")); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x + 12, y - 5); c.line_to(x + 12 + 18 * min(1, e * 2), y - 5 + 20 * min(1, e * 2))
    if e > .5: c.line_to(x + 30 + 30 * (e - .5) * 2, y + 15 - 45 * (e - .5) * 2)
    c.stroke(); text(c, s, x + 100, y + 18, size, col=WHITE, align="left", stroke=8)


def element(c, x, y, sym, name, t, k=1.0, cross=0.0):
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(e, e)
    c.set_source_rgb(*CREAM); rrect(c, -130, -150, 260, 300, 20); c.fill(); c.set_source_rgb(*PURPLE); c.set_line_width(8); rrect(c, -130, -150, 260, 300, 20); c.stroke()
    text(c, sym, 0, 30, 120, col=PURPLE); text(c, name, 0, 115, 30, col=INK)
    text(c, "?", 95, -95, 60, col=PINK)
    if cross > 0:
        c.set_source_rgba(*RED2, .95); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); q = min(1, cross / .2)
        c.move_to(-110, -130); c.line_to(-110 + 220 * q, -130 + 260 * q); c.stroke()
    c.restore()


def door(c, t, close):
    """bedroom door slams shut: KEEP OUT"""
    wdt = 620 * close; c.set_source_rgb(*hexc("6B3A2A")); c.rectangle(W / 2 - 310, 360, wdt, 880); c.fill()
    if close > .6:
        c.set_source_rgb(*hexc("4A2618")); c.set_line_width(10)
        for (yy, hh) in ((420, 330), (800, 380)): c.rectangle(W / 2 - 260, yy, 520 * min(1, close), hh); c.stroke()
        c.set_source_rgb(*YELLOW); c.arc(W / 2 + 230, 820, 22, 0, 2 * math.pi); c.fill()
        c.save(); c.translate(W / 2, 600); c.rotate(-.06); c.set_source_rgb(1, 1, 1); rrect(c, -220, -70, 440, 140, 16); c.fill(); text(c, "KEEP OUT", 0, 22, 70, col=RED2); c.restore()
    c.set_source_rgb(*hexc("2A1A40")); c.set_line_width(30); c.rectangle(W / 2 - 325, 345, 650, 910); c.stroke()


HX, HY, HR = 430, 900, 290


def hook_shot(c, t, cap_t, face=False, label="BLACKER THAN COAL?!"):
    background(c, t)
    kepler(c, t, x=40, y=280, w=1000, h=1100)
    sx, sy = kstar_xy(t=t)
    ring_pulse(c, sx, sy, 60, (t % 1.2), col=CYAN)
    c.set_source_rgba(*CYAN, .9); c.set_line_width(6); c.arc(sx, sy, 46, 0, 2 * math.pi); c.stroke()
    bp(c, HX, HY + 10 * math.sin(t * 1.3), HR * (1 + .02 * t), t, glow=.45)
    if face: goth(c, HX, HY + 10 * math.sin(t * 1.3), HR, t)
    return sx, sy


def s0(c, t, d):   # F This planet is blacker than coal.
    TB = wi(0, 3, 1.13); TC = wi(0, 5, 1.93)
    sx, sy = hook_shot(c, t, t)
    if t < 1: ring_pulse(c, HX, HY, HR + 10, t, col=EMBER)
    if t > .2: chip(c, "REAL KEPLER PHOTO: ITS STAR", 640, 440, t - .2, size=40, bg=INK, fg=CYAN, edge=CYAN); arrow(c, 760, 470, 790, 520, col=CYAN, w=10, k=eout((t - .2) / .3))
    if t > .42: coal(c, 850, 975, .8 * back(min(1, (t - .42) / .3)), t, rot=.15)
    if t > TB - .1: stamp(c, "BLACKER", 830, 800, t - TB + .1, col=PINK, size=90)
    if t > TC - .1: arrow(c, 760, 1000, 640, 930, col=YELLOW, w=16, k=eout((t - TC + .1) / .3)); chip(c, "COAL LOOKS SHINY", 800, 1095, t - TC + .1, size=40, bg=YELLOW, fg=INK)
    sticker(c, "BLACKER THAN COAL?!", W / 2, 1234, 112, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M How black are we talking?
    TT = wi(1, 4, .91); background(c, t, dim=.8); c.set_source_rgba(1, 1, 1, .05); c.paint(); deco(c, .06)
    chip(c, "PAINT DEPT.", W / 2, 380, t + .1, size=60, bg=PINK, fg=WHITE, edge=YELLOW)
    cols = ["E8E8EC", "B8B8C0", "88888F", "5A5A62", "323238", "1A1A1E"]
    for j, h_ in enumerate(cols):
        yy = 450 + j * 112; c.set_source_rgb(*hexc(h_)); rrect(c, 330, yy, 420, 100, 12); c.fill()
    q = ease(t / (TT + .1)); ay = 500 + 560 * q + (60 * ease((t - TT) / .3) if t > TT else 0)
    arrow(c, 920, ay, 790, ay, col=YELLOW, w=22)
    if t > TT - .05:
        c.set_source_rgb(*BLK); rrect(c, 330, 1122, 420, 90, 12); c.fill(); c.set_source_rgb(*EMBER); c.set_line_width(4); rrect(c, 330, 1122, 420, 90, 12); c.stroke()
        text(c, "???", 540, 1188, 56, col=EMBER)
    sticker(c, "HOW BLACK?!", W / 2, 1234, 120, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)


def s2(c, t, d):   # F It reflects less than one percent of its starlight. Darker than black paint!
    TO = wi(2, 4, 1.37); TS = wi(2, 8, 2.49); TD = wi(2, 9, 3.33) - .08; TP = wi(2, 12, 4.33)
    if t < TD:
        background(c, t, dim=.85)
        # its star (left) -> rays -> planet (right); almost nothing bounces back
        g = cairo.RadialGradient(170, 760, 20, 170, 760, 260); g.add_color_stop_rgba(0, 1, 1, .9, 1); g.add_color_stop_rgba(.35, 1, .85, .4, .8); g.add_color_stop_rgba(1, 1, .6, .2, 0)
        c.set_source(g); c.arc(170, 760, 260, 0, 2 * math.pi); c.fill()
        bp(c, 760, 760, 260, t, glow=.3)
        for j in range(5):
            q = ((t * 1.4 + j * .2) % 1); yy = 600 + j * 80; xx = lerp(300, 500, q)
            c.set_source_rgba(1, .9, .4, .9); c.set_line_width(10); c.move_to(xx, yy); c.line_to(xx + 90, yy); c.stroke()
        pct = 100 - 99 * ease((t - .3) / max(.3, TO - .3)) if t > .3 else 100
        c.set_source_rgb(*INK); rrect(c, 190, 1000, 700, 120, 30); c.fill(); c.set_source_rgb(*YELLOW); c.set_line_width(6); rrect(c, 190, 1000, 700, 120, 30); c.stroke()
        text(c, "LIGHT BOUNCED BACK:", 430, 1078, 40, col=WHITE); text(c, ("<1%" if pct < 1.5 else f"{pct:.0f}%"), 780, 1082, 64, col=YELLOW)
        if t > TO:   # one lonely returning ray
            q = ((t - TO) * .9) % 1; c.set_source_rgba(1, .9, .4, .6); c.set_line_width(5); c.move_to(lerp(500, 330, q), 900); c.line_to(lerp(560, 390, q), 900); c.stroke()
        chip(c, "ITS STAR", 170, 470, t - .1, size=46, bg=INK, fg=YELLOW, edge=YELLOW)
        if t > TS - .1: chip(c, "STARLIGHT ABSORBED", 760, 440, t - TS + .1, size=44, bg=EMBER, fg=WHITE, edge=YELLOW)
        sticker(c, "LESS THAN 1%" if t > TO - .1 else "IT REFLECTS...", W / 2, 1234, 124, t - TO + .1 if t > TO - .1 else t, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Harvard CfA 2011 (Kepler): reflects less than 1% of the light that hits it", t, x=50)
    else:
        tt = t - TD; background(c, t, dim=.8); c.set_source_rgba(1, 1, 1, .05); c.paint(); deco(c, .06)
        swatch(c, 300, 760, 380, 560, COALC, "COAL", tt, k=tt / .3)
        swatch(c, 780, 760, 380, 560, PAINTC, "BLACK PAINT", tt, k=(tt - .25) / .3)
        if t > TP - .2:
            e = ease((t - TP + .2) / .35); c.save(); c.translate(W / 2, 1030 - 80 * e); c.scale(.6 + .4 * e, .6 + .4 * e)
            swatch(c, 0, 0, 440, 520, BLK, "TrES-2b", tt, k=1, crown=True); c.restore()
            bp(c, W / 2, 1030 - 80 * e - 40, 110 * e, t, glow=.4)
        if t > TP - .1: sticker(c, "DARKER THAN BLACK PAINT!", W / 2, 1234, 92, t - TP + .1, bg=PINK, ang=-.03)
        else: sticker(c, "DARKER THAN...", W / 2, 1234, 110, tt, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
        chip(c, "SWATCH TEST", W / 2, 390, tt, size=54, bg=PINK, fg=WHITE, edge=YELLOW)
        tag(c, "Harvard CfA: 'considerably less reflective than black acrylic paint'", tt, y=1352, x=50)


def s3(c, t, d):   # M So it's not a planet. It's a goth phase.
    TP = wi(3, 4, 1.17); TG = wi(3, 7, 2.06); background(c, t, dim=.75); c.set_source_rgba(*PURPLE, .15); c.paint(); deco(c, .07)
    bp(c, W / 2, 780, 340, t, glow=.45)
    if t < TG - .1:
        eyes(c, W / 2, 780, 340, .6 * math.sin(t * 3), 0, wide=1.0, brow=.2); mouth(c, W / 2, 780, 340, "o")
        if t > TP - .1: stamp(c, "NOT A PLANET?", W / 2, 420, t - TP + .1, col=PINK, size=86)
    else:
        goth(c, W / 2, 780, 340, t, k=ease((t - TG + .1) / .25))
        chip(c, "IT'S NOT A PHASE, MOM", W / 2, 400, t - TG + .1, size=50, bg=INK, fg=WHITE, edge=PINK)
        for j in range(6):
            an = j * math.pi / 3 + t; c.set_source_rgba(*EMBER, .7); c.arc(W / 2 + math.cos(an) * 470, 780 + math.sin(an) * 420, 14, 0, 2 * math.pi); c.fill()
    sticker(c, "GOTH PHASE" if t > TG - .1 else "SO IT'S NOT A PLANET...", W / 2, 1234, 128 if t > TG - .1 else 92, t - TG + .1 if t > TG - .1 else t + .05, bg=PINK if t > TG - .1 else INK, fg=WHITE if t > TG - .1 else YELLOW, outline=YELLOW if t > TG - .1 else PINK, ang=-.04)
    tag(c, "Joke · planet drawn, no photo exists", t - .2, x=60)


def s4(c, t, d):   # F It's over 1,800 degrees Fahrenheit, so it glows faint red, like a stove coil.
    TE = wi(4, 2, .72); TDg = wi(4, 3, 1.64); TG = wi(4, 7, 3.12); TR = wi(4, 9, 3.92); TS = wi(4, 12, 4.64) - .1
    if t < TS:
        background(c, t, dim=.85)
        heat = ease((t - TG + .1) / (TR - TG + .4)) if t > TG - .1 else 0
        bp(c, 420, 780, 300, t, glow=.35 + .5 * heat, rim=.5 + 1.2 * heat)
        if heat > 0:
            c.save(); c.arc(420, 780, 300, 0, 2 * math.pi); c.clip(); c.set_source_rgba(*EMBER, .22 * heat); c.paint(); c.restore()
        k = ease((t - .1) / (TE + .5)); val = int(1800 * k)
        thermometer(c, 880, 1050, 620, k, t)
        text(c, f"{val:,}°F", 880, 380, 78, col=YELLOW if val < 1800 else EMBER, stroke=10)
        if t > TDg - .1: text(c, "(OVER 1,000°C)", 880, 450, 40, col=WHITE, stroke=8, alpha=ease((t - TDg + .1) / .3))
        if t > TR - .1: sticker(c, "GLOWS FAINT RED", W / 2, 1234, 118, t - TR + .1, bg=EMBER, fg=WHITE, outline=YELLOW, ang=-.03)
        else: sticker(c, "1,800°F+", W / 2, 1234, 128, t - TDg + .1 if t > TDg - .1 else t, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        tag(c, "Harvard CfA: hotter than 1,800°F, emits a faint red glow", t, x=50)
    else:
        tt = t - TS; background(c, t, dim=.8)
        stove(c, W / 2, 790, 1.0, t, heat=min(1, tt / .5))
        bp(c, W / 2, 790, 90, t, glow=.6, rim=1.5)
        chip(c, "ELECTRIC STOVE", W / 2, 400, tt, size=52, bg=INK, fg=YELLOW)
        sticker(c, "LIKE A STOVE COIL", W / 2, 1234, 116, tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Harvard CfA: 'like a burning ember or the coils on an electric stove'", tt, x=50)


def s5(c, t, d):   # M All black, plus a red glow? Full goth starter pack!
    TB = wi(5, 1, .31); TR = wi(5, 4, 1.27); TF = wi(5, 6, 2.35); TS = wi(5, 8, 2.87)
    background(c, t, dim=.75); c.set_source_rgba(*PINK, .08); c.paint(); deco(c, .06)
    c.set_source_rgba(*INK, .85); rrect(c, 70, 330, 940, 860, 40); c.fill(); c.set_source_rgb(*PINK); c.set_line_width(8); rrect(c, 70, 330, 940, 860, 40); c.stroke()
    text(c, "GOTH STARTER PACK", W / 2, 420, 64, col=YELLOW if t > TF - .1 else WHITE, stroke=8)
    bp(c, 820, 650, 130, t, glow=.4 + .4 * (t > TR), rim=.6 + 1.0 * (t > TR))
    if t > TF: goth(c, 820, 650, 130, t, k=1)
    check_row(c, 130, 560, "ALL BLACK", (t - TB) if t > TB else 0, t)
    check_row(c, 130, 700, "RED GLOW", (t - TR) if t > TR else 0, t)
    check_row(c, 130, 840, "REFLECTS NOTHING", (t - TF) if t > TF else 0, t)
    check_row(c, 130, 980, "1,800°F ATTITUDE", (t - TS) if t > TS else 0, t)
    if t > TF - .1: confetti(c, t - TF + .1, n=30)
    sticker(c, "FULL GOTH STARTER PACK!" if t > TF - .1 else "ALL BLACK + RED GLOW?", W / 2, 1234, 92, t - TF + .1 if t > TF - .1 else t + .05, bg=PINK, ang=-.04)


def s6(c, t, d):   # F And scientists still can't fully explain why it's so dark.
    TC = wi(6, 3, 1.59); TE = wi(6, 5, 2.47); TW = wi(6, 6, 2.91)
    background(c, t, dim=.8); c.set_source_rgba(*CYAN, .05); c.paint(); deco(c, .05)
    chip(c, "SUSPECTS: LIGHT-EATING GASES", W / 2, 380, t + .1, size=44, bg=INK, fg=CYAN, edge=CYAN)
    element(c, 210, 640, "Na", "SODIUM", t, k=(t - .1) / .3, cross=t - TC if t > TC else 0)
    element(c, 540, 640, "K", "POTASSIUM", t, k=(t - .35) / .3, cross=t - TC - .15 if t > TC + .15 else 0)
    element(c, 870, 640, "TiO", "TITANIUM OXIDE", t, k=(t - .6) / .3, cross=t - TC - .3 if t > TC + .3 else 0)
    if t > TE - .1:
        bp(c, W / 2, 1000, 150, t, glow=.4)
        if t > TW - .1: text(c, "?", W / 2, 1060 - 20 * math.sin(t * 6), 200 * back(min(1, (t - TW + .1) / .3)), col=YELLOW, stroke=14)
    sticker(c, "STILL A MYSTERY" if t > TW - .1 else "NOT ENOUGH!" if t > TC - .1 else "SCIENTISTS...", W / 2, 1234, 112, t - (TW if t > TW - .1 else TC if t > TC - .1 else 0) + .1, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    tag(c, "Harvard CfA: sodium, potassium, titanium oxide absorb light, but none fully explain it", t, x=40)


def s7(c, t, d):   # M Classic goth. Won't explain itself.
    TW = wi(7, 2, 1.57); background(c, t, dim=.75); c.set_source_rgba(*PURPLE, .18); c.paint(); deco(c, .07)
    bp(c, W / 2, 800, 260, t, glow=.4); goth(c, W / 2, 800, 260, t, lx=-.7)
    if t < TW: bubble_text(c, "...", W / 2 + 230, 470, t, size=80)
    if t > TW - .15:
        q = eout(min(1, (t - TW + .15) / .22)); door(c, t, q)
        if q >= 1: burst(c, "SLAM!", 830, 450, 150, t - TW, bg=YELLOW, fg=INK)
    sticker(c, "WON'T EXPLAIN ITSELF" if t > TW - .1 else "CLASSIC GOTH.", W / 2, 1234, 104 if t > TW - .1 else 120, t - TW + .1 if t > TW - .1 else t + .05, bg=PINK, ang=-.04)


def nep(c, x, y, r, a=1.0):
    S = _img("nep.png"); k = r / 592
    c.save(); c.translate(x, y); c.scale(k, k); c.translate(-600, -600); c.set_operator(cairo.OPERATOR_LIGHTEN)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore(); c.set_operator(cairo.OPERATOR_OVER)


def s8(c, t, d):   # F Tomorrow on Space Scandals: the windiest planet in the solar system.
    TW = wi(8, 5, 2.23); background(c, t)
    e = back(min(1, (t - TW + .3) / .35))
    if t > .3 and e < .5:   # mystery silhouette until "windiest"
        c.set_source_rgba(*hexc("0E1A40"), .95); c.arc(W / 2, 820, 300 * back(min(1, (t - .3) / .3)), 0, 2 * math.pi); c.fill()
        text(c, "?", W / 2, 900, 240 * back(min(1, (t - .3) / .3)), col=CYAN, stroke=12); wind_streaks(c, t, region=(0, 600, W, 450), n=10, a=.5)
    if e > .03:
        nep(c, W / 2, 820, 330 * e); wind_streaks(c, t, region=(0, 520, W, 600), n=22, a=.8 * min(1, e))
        chip(c, "REAL PHOTO", 220, 1110, t - TW, size=40, bg=INK, fg=CYAN, edge=CYAN)
    sticker(c, "TOMORROW", W / 2, 340, 110, t + .1, bg=PINK, ang=-.05); series_banner(c, t - .35, y=470, size=60)
    if t > TW - .1: sticker(c, "WINDIEST PLANET?!", W / 2, 1234, 118, t - TW + .1, bg=CYAN, fg=INK, outline=PINK, ang=-.03)
    tag(c, "Next: Neptune · Image: NASA/JPL (Voyager 2)", t - .2, x=60)


def s9(c, t, d):   # M Meanwhile, TrES-2b? Still in its goth phase.
    TS = wi(9, 2, 2.0); hook_shot(c, t + 3, t, face=True)
    if t > TS - .1: sticker(c, "STILL GOTH...", W / 2, 1234, 124, t - TS + .1, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the windiest planet", W / 2, 1200, 42, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .42), ("ding", .6), ("thunk", a(0, 3)), ("pop", a(0, 5))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("tick", s[1] + .2), ("tick", s[1] + .5), ("thunk", a(1, 4))]
    ev += [("whoosh", s[2] + .2), ("tick", a(2, 4)), ("ding", a(2, 8)), ("whoosh", a(2, 9, -.08)), ("pop", a(2, 9, .2)), ("ding", a(2, 12))]
    ev += [("thunk", a(3, 4)), ("scratch", a(3, 7, -.1)), ("pop", a(3, 7))]
    ev += [("tick", a(4, 2)), ("ding", a(4, 3)), ("hiss", a(4, 7)), ("whoosh", a(4, 12, -.1)), ("hiss", a(4, 12))]
    ev += [("pop", a(5, 1)), ("pop", a(5, 4)), ("ding", a(5, 6)), ("pop", a(5, 8))]
    ev += [("crack", a(6, 3)), ("crack", a(6, 3, .15)), ("crack", a(6, 3, .3)), ("ding", a(6, 6))]
    ev += [("boom", a(7, 2)), ("trombone", a(7, 4, .2))]
    ev += [("ding", s[8] + .1), ("whoosh", a(8, 5, -.3)), ("whoosh", a(8, 6)), ("whoosh", s[9] + .05), ("thunk", a(9, 2)), ("pop", s[NSC] + .3)]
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
