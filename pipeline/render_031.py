"""Orbit Gossip 031 — Space Scandals: "CRIME SCENE" — DART / Dimorphos, the asteroid NASA punched on purpose (and ESA's Hera just reached the scene).
Facts: NASA news release (11 Oct 2022) "NASA Confirms DART Mission Impact Changed Asteroid's Motion in Space": impact 26 Sep 2022 at roughly 14,000 mph
(22,530 km/h); Dimorphos' orbit around Didymos went from 11 h 55 min to 11 h 23 min = 32 min shorter (+/- 2 min); "humanity's first time purposely
changing the motion of a celestial object". ESA (25 Nov 2026) "Hera reveals stadium-sized asteroid crater left after spacecraft impact": the struck face
"has been flattened into an impact crater the size of a sports stadium, which extends across the asteroid's entire width"; the 151-m Dimorphos "is tumbling
chaotically" / "tumbling wildly in its orbit"; hundreds of orbiting boulders. DLR 25 Nov 2026: Hera reached the Didymos system in November 2026.
Teaser: NASA JPL "Ghostly Specter Haunts the 'Coldest Place in the Universe'" (Boomerang Nebula).
Images: dimo.png = DART's last complete image of Dimorphos; pair.png = Didymos + Dimorphos from DART; surf.png = DART's penultimate image
(all NASA/Johns Hopkins APL, public domain); dart_ill.png = PIA25329 "NASA's DART at the Didymos System" (illustration, NASA/Johns Hopkins APL);
boom.png = Boomerang Nebula (NRAO/AUI/NSF/NASA/STScI/JPL-Caltech). Hera spacecraft, DART ship, tape, poster, clocks, stadium, crater shading = drawn
(no ESA imagery used: licence not stated).
usage (work dir with meta.json + script_el.json): python render_031.py stills <prefix> t1 t2 ... | python render_031.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag, sweat
from render_027 import RED2
from render_029 import photo, trace
from render_030 import dizzy, glove
_img = R._img
CRED = "DART images: NASA/Johns Hopkins APL"
DC = (500, 560)                 # Dimorphos centre in dimo.png (1041 px)
DIDY, DIDR = (190, 838), 125    # Didymos in pair.png
DIMO2, DIMR2 = (515, 528), 26   # Dimorphos in pair.png
GOLD = hexc("E8B53A"); PANEL = hexc("2B4FA8"); TAPE = hexc("FFD400"); CHALK = hexc("F4F1E8")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def dimo_disc(c, cx, cy, r, rot=0.0, a=1.0, glow=True):
    """REAL DART photo of Dimorphos, centred on the asteroid, clipped to a soft circle; returns img->screen mapper"""
    S = _img("dimo.png"); k = r / 470
    if glow:
        g = cairo.RadialGradient(cx, cy, r * .85, cx, cy, r * 1.25); g.add_color_stop_rgba(0, *CYAN, .22 * a); g.add_color_stop_rgba(1, *CYAN, 0)
        c.set_source(g); c.arc(cx, cy, r * 1.25, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(cx, cy, r * 1.08, 0, 2 * math.pi); c.clip()
    c.translate(cx, cy); c.rotate(rot); c.scale(k, k); c.translate(-DC[0], -DC[1])
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    cs, sn = math.cos(rot), math.sin(rot)
    return lambda px, py: (cx + ((px - DC[0]) * cs - (py - DC[1]) * sn) * k, cy + ((px - DC[0]) * sn + (py - DC[1]) * cs) * k)


def dart_ship(c, x, y, s, ang=0.0, a=1.0, trail=0.0):
    """drawn DART: gold box + two long roll-out solar arrays; flies along +x"""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    if trail > 0:
        g = cairo.LinearGradient(-420, 0, -40, 0); g.add_color_stop_rgba(0, 1, .7, .3, 0); g.add_color_stop_rgba(1, 1, .85, .5, .8 * trail * a)
        c.set_source(g); c.move_to(-420, -10); c.line_to(-40, -34); c.line_to(-40, 34); c.line_to(-420, 10); c.close_path(); c.fill()
    for sg in (-1, 1):
        c.set_source_rgba(*PANEL, a); c.rectangle(-30, sg * 40, 60, sg * 210); c.fill()
        c.set_source_rgba(1, 1, 1, .5 * a); c.set_line_width(3)
        for j in range(1, 6): c.move_to(-30, sg * (40 + j * 35)); c.line_to(30, sg * (40 + j * 35)); c.stroke()
    c.set_source_rgba(*GOLD, a); rrect(c, -48, -40, 96, 80, 8); c.fill()
    c.set_source_rgba(*INK, a); c.set_line_width(5); rrect(c, -48, -40, 96, 80, 8); c.stroke()
    c.set_source_rgba(.9, .9, .95, a); c.arc(60, 0, 16, 0, 2 * math.pi); c.fill()
    c.restore()


def hera_ship(c, x, y, s, t, a=1.0, lens=1.0):
    """drawn ESA Hera (not to scale): box + two square wings + a detective magnifying glass"""
    c.save(); c.translate(x, y + 8 * math.sin(t * 3)); c.scale(s, s)
    for sg in (-1, 1):
        c.set_source_rgba(*PANEL, a); rrect(c, sg * 60 - (150 if sg < 0 else 0), -60, 150, 120, 8); c.fill()
        c.set_source_rgba(1, 1, 1, .45 * a); c.set_line_width(3)
        for j in range(1, 4): xx = sg * 60 + sg * j * 37; c.move_to(xx, -60); c.line_to(xx, 60); c.stroke()
    c.set_source_rgba(.95, .95, .97, a); rrect(c, -60, -70, 120, 140, 10); c.fill()
    c.set_source_rgba(*GOLD, a); rrect(c, -60, 20, 120, 50, 8); c.fill()
    c.set_source_rgba(*INK, a); c.set_line_width(5); rrect(c, -60, -70, 120, 140, 10); c.stroke()
    text(c, "HERA", 0, -8, 34, col=INK, alpha=a)
    if lens > 0:   # magnifying glass held out front
        q = eout(lens); lx, ly = 150 + 60 * q, 120
        c.set_source_rgba(*hexc("6B4423"), a); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(50, 60); c.line_to(lx - 40, ly - 30); c.stroke()
        c.set_source_rgba(.7, .9, 1, .35 * a); c.arc(lx, ly, 70 * q, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*INK, a); c.set_line_width(12); c.arc(lx, ly, 70 * q, 0, 2 * math.pi); c.stroke()
    c.restore()


def crime_tape(c, y, ang, k, t, label="CRIME SCENE · DO NOT CROSS · "):
    """yellow police tape that unrolls from the left by k"""
    if k <= 0: return
    c.save(); c.translate(W / 2, y); c.rotate(ang)
    L = 1500 * eout(min(1, k)); c.rectangle(-750, -42, L, 84); c.clip()
    c.set_source_rgb(*TAPE); c.rectangle(-750, -42, 1500, 84); c.fill()
    c.set_source_rgb(*INK); c.rectangle(-750, -42, 1500, 6); c.fill(); c.rectangle(-750, 36, 1500, 6); c.fill()
    s = label * 4; c.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44)
    c.move_to(-750 - (t * 60) % 400, 16); c.show_text(s)
    c.restore()


def marker(c, x, y, n, k=1.0):
    """yellow evidence tent with a number"""
    if k <= 0: return
    q = back(min(1, k)); c.save(); c.translate(x, y); c.scale(q, q)
    c.set_source_rgb(*TAPE); c.move_to(-45, 40); c.line_to(-30, -40); c.line_to(30, -40); c.line_to(45, 40); c.close_path(); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(4); c.move_to(-45, 40); c.line_to(-30, -40); c.line_to(30, -40); c.line_to(45, 40); c.close_path(); c.stroke()
    text(c, str(n), 0, 22, 54, col=INK); c.restore()


def wanted(c, x, y, s, k, t):
    """WANTED poster with the real NASA illustration of DART"""
    if k <= 0: return
    q = back(min(1, k)); c.save(); c.translate(x, y); c.rotate(-.06 + .02 * math.sin(t * 2)); c.scale(s * q, s * q)
    c.set_source_rgba(0, 0, 0, .4); rrect(c, -275, -345, 560, 700, 10); c.fill()
    c.set_source_rgb(*hexc("F3E2B8")); rrect(c, -285, -355, 560, 700, 10); c.fill()
    c.set_source_rgb(*hexc("6B4423")); c.set_line_width(8); rrect(c, -285, -355, 560, 700, 10); c.stroke()
    text(c, "WANTED", -5, -265, 100, col=hexc("6B1A1A"))
    S = _img("dart_ill.png"); c.save(); rrect(c, -235, -220, 460, 380, 8); c.clip(); c.translate(-235, -220); c.scale(460 / 760, 380 / 625)
    c.translate(-720, -190); c.set_source_surface(S, 0, 0); c.paint(); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(5); rrect(c, -235, -220, 460, 380, 8); c.stroke()
    text(c, "D.A.R.T.", -5, 225, 70, col=INK)
    text(c, "FOR HITTING AN ASTEROID", -5, 290, 34, col=hexc("6B1A1A"))
    c.restore()


def clock_card(c, x, y, s, label, val, col=WHITE, a=1.0, strike=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*INK, .9 * a); rrect(c, -230, -95, 460, 190, 22); c.fill()
    c.set_source_rgba(*col, a); c.set_line_width(6); rrect(c, -230, -95, 460, 190, 22); c.stroke()
    text(c, label, 0, -42, 34, col=CYAN, alpha=a); text(c, val, 0, 52, 84, col=col, alpha=a)
    if strike > 0:
        c.set_source_rgba(*RED2, a); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-200, 20); c.line_to(-200 + 400 * eout(strike), 20); c.stroke()
    c.restore()


def alarm(c, x, y, s, t, ring=1.0):
    c.save(); c.translate(x + ring * 6 * math.sin(t * 50), y); c.scale(s, s)
    for sg in (-1, 1):
        c.set_source_rgb(*YELLOW); c.arc(sg * 70, -95, 40, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*RED2); c.arc(0, 0, 120, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(0, 0, 95, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(0, 0); c.line_to(0, -65); c.stroke(); c.move_to(0, 0); c.line_to(45, 20); c.stroke()
    if ring > 0:
        c.set_source_rgba(*YELLOW, .9); c.set_line_width(8)
        for sg in (-1, 1):
            for j in range(2): c.arc(0, 0, 150 + j * 30, math.pi * (1.5 + sg * .25) - .25, math.pi * (1.5 + sg * .25) + .25); c.stroke()
    c.restore()


def stadium(c, x, y, w, h, k, a=1.0):
    """simple drawn stadium outline (oval bowl + field) that pops in by k"""
    if k <= 0: return
    q = back(min(1, k)); c.save(); c.translate(x, y); c.scale(q, q)
    c.set_source_rgba(1, 1, 1, .9 * a); c.set_line_width(10); c.save(); c.scale(w / 2, h / 2); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.stroke()
    c.set_source_rgba(*hexc("2FBF71"), .45 * a); c.save(); c.scale(w * .33, h * .3); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(1, 1, 1, .9 * a); c.set_line_width(5); c.save(); c.scale(w * .33, h * .3); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.stroke()
    c.move_to(0, -h * .3); c.line_to(0, h * .3); c.stroke()
    c.set_source_rgba(1, 1, 1, .5 * a); c.set_line_width(4)
    for j in range(16): an = j * math.pi / 8; c.move_to(w * .36 * math.cos(an), h * .34 * math.sin(an)); c.line_to(w * .5 * math.cos(an), h * .5 * math.sin(an)); c.stroke()
    c.restore()


HX, HY, HRR = W / 2, 770, 450   # hook disc


def hook(c, t, aim=1.0, zoom=1.0):
    background(c, t)
    r = HRR * zoom * (1 + .015 * t)
    m = dimo_disc(c, HX, HY, r)
    if aim > 0:   # target crosshair on the asteroid
        rr = r * (1.15 - .1 * ease(t / .5)); c.set_source_rgba(*RED2, .9 * aim); c.set_line_width(8)
        c.arc(HX, HY, rr, 0, 2 * math.pi); c.stroke(); c.arc(HX, HY, rr * .25, 0, 2 * math.pi); c.stroke()
        for an in range(4):
            a_ = an * math.pi / 2; c.move_to(HX + rr * .35 * math.cos(a_), HY + rr * .35 * math.sin(a_)); c.line_to(HX + rr * 1.12 * math.cos(a_), HY + rr * 1.12 * math.sin(a_)); c.stroke()
    return r


def s0(c, t, d):   # F NASA crashed a spaceship into an asteroid. On purpose.
    TC = wi(0, 1, .53) - .1; TA = wi(0, 6, 2.13) - .1; TP = wi(0, 7, 3.25) - .1
    sh = 16 * math.exp(-(t - TA - .25) * 4) * math.sin(t * 60) if t > TA + .25 else 0
    c.save(); c.translate(sh, 0); r = hook(c, t, aim=1.0 if t < TA + .25 else max(0, 1 - (t - TA - .25) / .3)); c.restore()
    if t > .2: chip(c, "REAL PHOTO: DIMORPHOS", 300, 420, t - .2, size=40, bg=INK, fg=CYAN, edge=CYAN)
    if TC < t < TA + .3:   # DART flies in from the corner and hits
        u = eout(min(1, (t - TC) / (TA + .25 - TC))); sx, sy = lerp(980, HX + 40, u), lerp(1180, HY + 60, u)
        dart_ship(c, sx, sy, .9 - .5 * u, ang=math.atan2(HY - 1180, HX - 980), trail=1.0)
        if t > TC + .3 and t < TA: chip(c, "DART SPACECRAFT", 760, 1110, t - TC - .3, size=38, bg=INK, fg=GOLD, edge=GOLD)
    if t > TA + .25:   # impact flash
        f = max(0, 1 - (t - TA - .25) / .4); c.set_source_rgba(1, .95, .75, .95 * f); c.arc(HX, HY + 40, 60 + 600 * (1 - f), 0, 2 * math.pi); c.fill()
        burst(c, "BOOM!", 830, 520, 110, t - TA - .25, bg=hexc("FF6A1A"), fg=WHITE)
    if t > TP: stamp(c, "ON PURPOSE.", W / 2, 1050, t - TP, col=RED2, size=110)
    sticker(c, "CRASHED ON PURPOSE?!", W / 2, 1234, 108, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED + " (DART's last full view)", t - .2, x=40)


def s1(c, t, d):   # M On purpose?! That's a hit-and-run!
    TH = wi(1, 4, 1.7) - .15
    background(c, t, dim=.8); deco(c, .05)
    dimo_disc(c, W / 2 + 160, 700, 330)
    crime_tape(c, 520, -.18, t / .35, t)
    c.set_source_rgba(*INK, .85); rrect(c, 70, 820, 320, 280, 40); c.fill()
    eyes(c, 230, 960, 230, .3 * math.sin(t * 5), 0, wide=1.2, brow=.6); mouth(c, 230, 970, 230, "o", t)
    if t > TH:
        wanted(c, W / 2 + 170, 830, .78, (t - TH) / .3, t)
        burst(c, "HIT-AND-RUN!", 250, 690, 120, t - TH - .1, size=40)
    sticker(c, "HIT-AND-RUN!" if t > TH else "ON PURPOSE?!", W / 2, 1234, 120, t - TH if t > TH else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, "WANTED photo: NASA/Johns Hopkins APL illustration (PIA25329)" if t > TH else CRED, t, x=40)


def s2(c, t, d):   # F DART hit Dimorphos at 14,000 mph. Its orbit got 32 minutes shorter!
    TD = wi(2, 2, .58) - .1; TF = wi(2, 4, 1.42) - .1; TO = wi(2, 10, 3.82) - .15; TT = wi(2, 12, 4.42) - .1
    background(c, t, dim=.85)
    if t < TO:   # speed counter over the real Didymos+Dimorphos view
        m = photo(c, "pair.png", t, 60, 330, 960, 860, fx=.40, fy=.62, zoom=1.0, drift=.02, edge=CYAN)
        dx, dy = m(*DIMO2)
        if t > TD: ring_pulse(c, dx, dy, 90, (t - TD) % 1.0, col=YELLOW); chip(c, "DIMORPHOS", dx, dy - 130, t - TD, size=44, bg=INK, fg=YELLOW, edge=PINK)
        ex, ey = m(*DIDY); chip(c, "DIDYMOS", ex + 60, ey - 200, t - .3, size=34, bg=INK, fg=WHITE, edge=CYAN)
        if t > TF:
            v = int(14000 * eout((t - TF) / 1.1)); panel(c, 140, 960, 800, 170, t - TF, edge=YELLOW)
            text(c, f"{v:,} MPH", W / 2, 1075, 100, col=YELLOW, stroke=10)
    else:   # orbit diagram: 11h55 -> 11h23
        cx, cy = W / 2, 760; m = photo(c, "pair.png", 0, cx - 150, cy - 150, 300, 300, fx=DIDY[0] / 1041, fy=DIDY[1] / 1041, zoom=2.6, drift=0, edge=None, r=150)
        c.set_source_rgba(*CYAN, .8); c.set_line_width(5); c.set_dash([18, 14]); c.save(); c.translate(cx, cy); c.scale(1, .42); c.arc(0, 0, 400, 0, 2 * math.pi); c.restore(); c.stroke(); c.set_dash([])
        an = (t - TO) * 3.2 + 1.0; px, py = cx + 400 * math.cos(an), cy + 168 * math.sin(an)
        dimo_disc(c, px, py, 48, glow=False)
        clock_card(c, W / 2, 470, .9, "ONE ORBIT BEFORE", "11 H 55 MIN", strike=(t - TT) / .3 if t > TT else 0)
        if t > TT:
            clock_card(c, W / 2, 1060, .9, "AFTER DART", "11 H 23 MIN", col=YELLOW)
            burst(c, "-32 MIN!", 880, 760, 120, t - TT - .2)
    s = ("14,000 MPH!", YELLOW, INK, PINK, t - TF) if TF < t < TO else (("32 MINUTES SHORTER!", PINK, WHITE, YELLOW, t - TT) if t > TT else ("DART HIT DIMORPHOS", PINK, WHITE, YELLOW, t + .1))
    sticker(c, s[0], W / 2, 1234, 104, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.03)
    tag(c, "NASA: ~14,000 mph impact; orbit 11 h 55 min -> 11 h 23 min · " + CRED, t, x=40)


def s3(c, t, d):   # M So NASA bullied a rock into being early.
    TB = wi(3, 2, .98) - .1; TE = wi(3, 7, 2.34) - .1
    background(c, t, dim=.8); deco(c, .05)
    cx, cy, r = W / 2 - 120, 780, 320; jit = 6 * math.sin(t * 30) if t > TB else 0
    dimo_disc(c, cx + jit, cy, r)
    eyes(c, cx + jit, cy - 20, 300, -.6, .2, wide=1.1, brow=.5 if t > TB else 0); mouth(c, cx + jit, cy - 10, 300, "zig" if t > TB else "flat", t)
    if t > TB: sweat(c, cx + r * .6, cy - r * .5, 1.0, t - TB); stamp(c, "BULLIED.", 790, 470, t - TB, col=RED2, size=96)
    if t > TE: alarm(c, 840, 1010, .9, t); chip(c, "32 MIN EARLY", 840, 1180, t - TE, size=40, bg=INK, fg=YELLOW, edge=YELLOW)
    sticker(c, "BULLIED INTO BEING EARLY" if t > TE else "BULLIED?!", W / 2, 1234, 96 if t > TE else 128, t - TE if t > TE else t - TB, bg=PINK, ang=.03)
    tag(c, CRED + " · face + clock drawn", t, x=40)


def s4(c, t, d):   # F Now Europe's Hera reached the crime scene. The crater's the size of a stadium!
    TH = wi(4, 2, .76) - .15; TC = wi(4, 5, 1.52) - .1; TK = wi(4, 8, 2.64) - .1; TS = wi(4, 13, 3.84) - .15
    background(c, t, dim=.85)
    cx, cy, r = W / 2, 800, 420
    dimo_disc(c, cx, cy, r)
    if t > TK:   # crater shading across the whole width (drawn, schematic)
        q = eout((t - TK) / .5); c.save(); c.arc(cx, cy, r * 1.02, 0, 2 * math.pi); c.clip()
        g = cairo.RadialGradient(cx, cy + 40, 10, cx, cy + 40, r * .95 * q); g.add_color_stop_rgba(0, 0, 0, 0, .55); g.add_color_stop_rgba(.8, 0, 0, 0, .3); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.save(); c.translate(cx, cy + 40); c.scale(1, .7); c.arc(0, 0, r * .95 * q, 0, 2 * math.pi); c.restore(); c.fill(); c.restore()
        c.set_source_rgba(*YELLOW, 1); c.set_line_width(10); c.move_to(cx - r * .95, cy + r + 40); c.line_to(cx - r * .95 + 1.9 * r * q, cy + r + 40); c.stroke()
        chip(c, "WHOLE WIDTH!", cx, cy + r + 90, t - TK - .3, size=40, bg=INK, fg=YELLOW, edge=YELLOW)
    if t > TS: stadium(c, cx, cy + 40, r * 1.7, r * 1.05, (t - TS) / .35); burst(c, "STADIUM-SIZED!", 820, 440, 130, t - TS - .15, size=36)
    if t < TK + .3:   # Hera flies in with the magnifier, tape + evidence markers
        hx = lerp(-250, 300, eout((t - TH + .3) / .6)) if t > TH - .3 else -400
        hera_ship(c, hx, 440, 1.1, t, lens=(t - TH) / .4)
        if t > TH: chip(c, "ESA'S HERA · ARRIVED NOV 2026", W / 2, 1110, t - TH, size=36, bg=INK, fg=CYAN, edge=CYAN)
        crime_tape(c, 1010, .1, (t - TC) / .35, t)
        for j, (mx, my) in enumerate(((cx - 150, cy - 60), (cx + 120, cy + 40))): marker(c, mx, my, j + 1, (t - TC - .2 - .2 * j) / .25)
    if t < TC: s = ("ENTER: HERA", INK, YELLOW, PINK, t - TH)
    elif t < TK: s = ("THE CRIME SCENE", YELLOW, INK, PINK, t - TC)
    elif t < TS: s = ("THE CRATER...", PINK, WHITE, YELLOW, t - TK)
    else: s = ("SIZE OF A STADIUM!", PINK, WHITE, YELLOW, t - TS)
    sticker(c, s[0], W / 2, 1234, 112, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.03)
    tag(c, "ESA (25 Nov 2026): crater the size of a sports stadium, across the whole width · Hera, crater + stadium drawn", t, x=40)


def s5(c, t, d):   # M And the rock's still tumbling. It never recovered.
    TT = wi(5, 4, 1.14) - .1; TN = wi(5, 6, 2.18) - .1
    background(c, t, dim=.8)
    cx, cy, r = W / 2, 790, 380; rot = 2.4 * math.sin(t * 2.6) + t * 1.5 if t > TT - .4 else 0
    dimo_disc(c, cx, cy, r, rot=rot)
    eyes(c, cx, cy - 20, 330, .5 * math.sin(t * 7), .3 * math.cos(t * 7), wide=.9, lid=.25); mouth(c, cx, cy - 10, 330, "zig", t)
    if t > TT: dizzy(c, cx, cy - r - 40, 230, t); chip(c, "ESA: \"TUMBLING WILDLY\"", W / 2, 400, t - TT, size=40, bg=INK, fg=CYAN, edge=CYAN)
    if t > TN:   # bandage on the asteroid
        q = back(min(1, (t - TN) / .25)); c.save(); c.translate(cx + 120, cy + 110); c.rotate(-.6); c.scale(q, q)
        for an in (0, math.pi / 2):
            c.save(); c.rotate(an); c.set_source_rgb(*hexc("F2C9A0")); rrect(c, -110, -32, 220, 64, 30); c.fill(); c.set_source_rgb(*hexc("D9A877")); rrect(c, -36, -28, 72, 56, 10); c.fill(); c.restore()
        c.restore()
        stamp(c, "NEVER RECOVERED.", W / 2, 1090, t - TN, col=PINK, size=84)
    sticker(c, "NEVER RECOVERED." if t > TN else ("STILL TUMBLING!" if t > TT else "AND THE ROCK..."), W / 2, 1234, 112, t - TN if t > TN else (t - TT if t > TT else t + .1), bg=PINK, ang=.03)
    tag(c, CRED + " · spin exaggerated; face + bandage drawn", t, x=40)


def s6(c, t, d):   # F Follow Space Scandals! Tomorrow: the coldest place in the universe.
    TT = wi(6, 3, 1.86) - .1; TC = wi(6, 5, 2.66) - .1; background(c, t)
    if t < TT:
        dimo_disc(c, W / 2, 790, 300); sticker(c, "FOLLOW", W / 2, 1150, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t, y=420, size=70)
    else:
        tt = t - TT; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        S = _img("boom.png"); r = 340 * back(min(1, tt / .35)); kk = 2 * r / S.get_width() * 1.35
        if r > 6:
            c.save(); c.arc(W / 2, 880, r, 0, 2 * math.pi); c.clip(); c.translate(W / 2, 880); c.scale(kk, kk); c.translate(-S.get_width() / 2, -S.get_height() / 2)
            c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
            c.set_source_rgb(*CYAN); c.set_line_width(6); c.arc(W / 2, 880, r, 0, 2 * math.pi); c.stroke()
        chip(c, "REAL IMAGE: HUBBLE + ALMA", 300, 580, tt - .1, size=36, bg=INK, fg=CYAN, edge=CYAN)
        if t > TC: burst(c, "BRRR!", 840, 620, 110, t - TC, bg=CYAN, fg=INK)
        sticker(c, "COLDEST PLACE?!" if t > TC else "TOMORROW...", W / 2, 1234, 116, t - TC if t > TC else tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Next: the Boomerang Nebula · Image: NRAO/AUI/NSF/NASA/STScI/JPL-Caltech", tt, x=40)


def s7(c, t, d):   # M Still can't believe it was on purpose.
    TP = wi(7, 5, 1.45) - .1
    hook(c, t + 2, aim=ease(t / .4))
    if t > .3:
        u = ease((t - .3) / 1.4); dart_ship(c, lerp(1060, 820, u), lerp(1200, 1080, u), .7, ang=math.atan2(-1, -2), trail=.8)
    if t > TP: sticker(c, "STILL... ON PURPOSE.", W / 2, 1234, 108, t - TP, bg=PINK, ang=-.04)
    else: sticker(c, "STILL CAN'T BELIEVE IT", W / 2, 1234, 100, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the coldest place in the universe", W / 2, 1200, 38, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = ()
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .25), ("ding", .6), ("whoosh", a(0, 1, -.1)), ("boom", a(0, 6, .15)), ("crack", a(0, 6, .2)), ("thunk", a(0, 7, -.1))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("scratch", s[1] + .05), ("thunk", a(1, 4, -.15)), ("trombone", a(1, 4, .3))]
    ev += [("ding", a(2, 2, -.1)), ("tick", a(2, 4)), ("tick", a(2, 5)), ("ding", a(2, 6)), ("whoosh", a(2, 10, -.15)), ("crack", a(2, 12, -.1)), ("ding", a(2, 13))]
    ev += [("thunk", a(3, 2, -.1)), ("ding", a(3, 7)), ("tick", a(3, 7, .2)), ("tick", a(3, 7, .4))]
    ev += [("whoosh", a(4, 2, -.4)), ("pop", a(4, 5, -.1)), ("pop", a(4, 5, .2)), ("whoosh", a(4, 8, -.1)), ("boom", a(4, 13, -.15))]
    ev += [("whoosh", a(5, 4, -.2)), ("bubble", a(5, 4, .2)), ("thunk", a(5, 6, -.1))]
    ev += [("pop", s[6] + .05), ("ding", a(6, 3)), ("hiss", a(6, 5, -.1))]
    ev += [("whoosh", s[7] + .3), ("thunk", a(7, 5, -.1)), ("pop", s[NSC] + .3)]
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
