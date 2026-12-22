"""Orbit Gossip 026 — Space Scandals: "RECALCULATING" — Triton, Neptune's wrong-way moon, gets sat-nav directions (Christmas edition).
Facts: NASA Science "Triton" (only large moon in our solar system that orbits opposite to its planet's rotation; probably a captured Kuiper Belt object;
-391 F / -235 C; active geysers; most nitrogen condensed as frost); NASA Solar System "Neptune Moons: In Depth" (retrograde orbit makes Triton
"drop closer and closer to the planet"; "millions of years from now" gravity may break it apart, "possibly forming a ring"; a frosty plume
"shooting 5 miles (8 kilometers) into the sky"). Teaser: Europa (NASA Science "Europa: Water World": about twice the water of Earth's oceans).
Images (public domain): triton.png = PIA00317 (NASA/JPL/USGS, Voyager 2 global mosaic); nepd.png = PIA01492 (NASA/JPL, Voyager 2, brightened);
plumes.png = PIA00059 (NASA/JPL, Voyager 2, south polar terrain with dark plume streaks); europa.png = PIA19048 (NASA/JPL-Caltech/SETI Institute, Galileo).
GPS, signs, sleigh, snow globe, faces = drawn.
usage (work dir with meta.json + script_el.json): python render_026.py stills <prefix> t1 t2 ... | python render_026.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag
_img = R._img
CRED = "Triton: NASA/JPL/USGS, Voyager 2"
RED2 = hexc("E8213A"); GREEN2 = hexc("19B85A"); NAVYC = hexc("1B2A5C"); MAPC = hexc("23324F"); ROADC = hexc("6F86B8")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def pic(c, name, x, y, r, R0, rot=0.0, a=1.0):
    S = _img(name); k = r / R0; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def nept(c, x, y, r, rot=0.0, glow=.4):
    g = cairo.RadialGradient(x, y, r * .95, x, y, r * 1.3); g.add_color_stop_rgba(0, .3, .6, 1, glow); g.add_color_stop_rgba(1, .3, .6, 1, 0)
    c.set_source(g); c.arc(x, y, r * 1.3, 0, 2 * math.pi); c.fill(); pic(c, "nepd.png", x, y, r, 592, rot)


def tri(c, x, y, w, rot=0.0, a=1.0, glow=.35):
    """real Voyager 2 Triton mosaic (black sky removed with LIGHTEN); (x, y) = centre of the image, w = drawn width"""
    S = _img("triton.png"); k = w / S.get_width(); h = S.get_height() * k
    g = cairo.RadialGradient(x, y + h * .05, w * .2, x, y + h * .05, w * .62); g.add_color_stop_rgba(0, .55, .85, 1, glow * a); g.add_color_stop_rgba(1, .55, .85, 1, 0)
    c.set_source(g); c.arc(x, y + h * .05, w * .62, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def wrong_way(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.rotate(.05); c.scale(s, s); c.set_source_rgba(*RED2, a); rrect(c, -230, -140, 460, 280, 24); c.fill_preserve(); c.set_source_rgba(1, 1, 1, a); c.set_line_width(12); c.stroke()
    text(c, "WRONG", 0, -15, 108, col=WHITE, alpha=a); text(c, "WAY", 0, 98, 108, col=WHITE, alpha=a); c.restore()


def right_way(c, x, y, s):
    c.save(); c.translate(x, y); c.rotate(-.04); c.scale(s, s); c.set_source_rgb(*GREEN2); rrect(c, -230, -110, 460, 220, 24); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(12); c.stroke()
    text(c, "RIGHT WAY", 0, -10, 76, col=WHITE); arrow(c, -120, 55, 130, 55, col=WHITE, w=18); c.restore()


def circ_arrows(c, x, y, r, t, k, col, ccw=False, n=3, w=16):
    """arrows running around a circle (direction of travel)"""
    if k <= 0: return
    sgn = -1 if ccw else 1
    for j in range(n):
        a0 = j * 2 * math.pi / n + sgn * t * 1.6; a1 = a0 + sgn * 1.1 * k
        c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if ccw: c.arc_negative(x, y, r, a0, a1)
        else: c.arc(x, y, r, a0, a1)
        c.stroke(); hx, hy = x + r * math.cos(a1), y + r * math.sin(a1); d = a1 + sgn * math.pi / 2
        c.move_to(hx + math.cos(d) * w * 2.2, hy + math.sin(d) * w * 2.2); c.line_to(hx + math.cos(d + 2.4) * w * 2, hy + math.sin(d + 2.4) * w * 2)
        c.line_to(hx + math.cos(d - 2.4) * w * 2, hy + math.sin(d - 2.4) * w * 2); c.close_path(); c.fill()


def gps(c, x, y, s, t, mode="recalc", k=1.0):
    """original sat-nav screen. mode: recalc | uturn | ended"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(s * e, s * e)
    c.set_source_rgba(0, 0, 0, .45); rrect(c, -405, -285, 830, 610, 50); c.fill(); c.set_source_rgb(*hexc("15131E")); rrect(c, -420, -300, 840, 600, 50); c.fill()
    c.set_source_rgb(*MAPC); rrect(c, -380, -260, 760, 520, 26); c.fill()
    c.save(); rrect(c, -380, -260, 760, 520, 26); c.clip()
    c.set_source_rgba(1, 1, 1, .06); c.set_line_width(3)
    for j in range(-6, 7): c.move_to(j * 70, -260); c.line_to(j * 70 + 120, 260); c.move_to(-380, j * 50); c.line_to(380, j * 50 - 40)
    c.stroke(); c.set_source_rgb(*ROADC); c.set_line_width(30); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-380, 160); c.curve_to(-120, 140, 40, 60, 120, -60); c.curve_to(170, -140, 260, -180, 380, -190); c.stroke()
    c.set_source_rgba(*CYAN, .9); c.set_line_width(14); c.set_dash([30, 18], -t * 120); c.move_to(-380, 160); c.curve_to(-120, 140, 40, 60, 120, -60); c.curve_to(170, -140, 260, -180, 380, -190); c.stroke(); c.set_dash([])
    # Triton puck driving the wrong way (down-left)
    q = (t * .35) % 1; px, py = lerp(150, -260, q), lerp(-110, 150, q) if mode != "ended" else (0, 0)
    if mode == "ended":
        for j in range(26): an = j * 2 * math.pi / 26 + t; c.set_source_rgba(.85, .8, .78, .9); c.arc(70 + 190 * math.cos(an), -10 + 60 * math.sin(an), 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*hexc("3D6BE0")); c.arc(70, -10, 80, 0, 2 * math.pi); c.fill()
    else:
        c.set_source_rgb(*RED2); c.arc(px, py, 34, 0, 2 * math.pi); c.fill(); c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.arc(px, py, 34, 0, 2 * math.pi); c.stroke()
    c.restore()
    # top banner
    c.set_source_rgb(*(GREEN2 if mode != "ended" else RED2)); rrect(c, -380, -260, 760, 110, 26); c.fill(); c.rectangle(-380, -190, 760, 40); c.fill()
    if mode == "recalc":
        c.set_source_rgb(1, 1, 1); c.set_line_width(12)
        a0 = t * 7; c.arc(-300, -205, 30, a0, a0 + 4.4); c.stroke(); text(c, "RECALCULATING...", 40, -182, 56, col=WHITE)
    elif mode == "uturn":
        c.set_source_rgb(1, 1, 1); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-280, -170); c.line_to(-280, -220); c.arc(-310, -220, 30, 0, -math.pi); c.line_to(-340, -185); c.stroke()
        c.move_to(-358, -195); c.line_to(-340, -165); c.line_to(-322, -195); c.close_path(); c.fill(); text(c, "MAKE A U-TURN", 40, -182, 60, col=WHITE)
    else: text(c, "ROUTE ENDED: RING", 0, -182, 58, col=WHITE)
    c.restore()


def uturn_sign(c, x, y, s):
    c.save(); c.translate(x, y); c.rotate(-.05); c.scale(s, s)
    c.set_source_rgb(1, 1, 1); rrect(c, -170, -170, 340, 340, 30); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_BUTT); c.move_to(60, 110); c.line_to(60, -20); c.arc_negative(-10, -20, 70, 0, math.pi); c.line_to(-80, 40); c.stroke()
    c.move_to(-130, 30); c.line_to(-80, 120); c.line_to(-30, 30); c.close_path(); c.fill(); c.restore()


def sleigh(c, x, y, s, t):
    """generic flying sleigh with presents (no character)"""
    y += 10 * math.sin(t * 5); c.save(); c.translate(x, y); c.scale(s, s)
    for j in range(3):                                                      # sparkle trail
        q = (t * 2 + j / 3) % 1; c.set_source_rgba(1, .9, .4, 1 - q); c.arc(-260 - 200 * q, 40 + 30 * math.sin(j + t * 6), 12 * (1 - q) + 4, 0, 2 * math.pi); c.fill()
    for col, bx, by, bw, bh in ((hexc("2FBF71"), -120, -150, 110, 100), (CYAN, -10, -190, 120, 140), (YELLOW, 100, -140, 100, 90)):
        c.set_source_rgb(*col); c.rectangle(bx, by, bw, bh); c.fill(); c.set_source_rgb(*PINK); c.rectangle(bx + bw / 2 - 8, by, 16, bh); c.rectangle(bx, by + bh / 2 - 8, bw, 16); c.fill()
    c.set_source_rgb(*RED2); c.move_to(-200, -60); c.line_to(220, -60); c.curve_to(260, -60, 270, 40, 200, 60); c.line_to(-150, 60); c.curve_to(-230, 60, -240, -20, -200, -60); c.close_path(); c.fill()
    c.set_source_rgb(*YELLOW); c.set_line_width(10); c.move_to(-190, -40); c.line_to(215, -40); c.stroke()
    c.set_source_rgb(*hexc("C9A23A")); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-220, 120); c.line_to(250, 120); c.curve_to(320, 120, 330, 60, 290, 40); c.stroke()
    for sx in (-120, 140): c.move_to(sx, 60); c.line_to(sx, 120); c.stroke()
    c.restore()


def santa_hat(c, x, y, r, rot=-.25):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.set_source_rgb(*RED2); c.move_to(-r, 0); c.curve_to(-r * .6, -r * 1.1, r * .4, -r * 1.5, r * 1.15, -r * .9); c.curve_to(r * .5, -r * .6, r * .7, -r * .2, r, 0); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -r * 1.1, -r * .12, r * 2.2, r * .34, r * .17); c.fill(); c.arc(r * 1.15, -r * .9, r * .22, 0, 2 * math.pi); c.fill(); c.restore()


def globe(c, x, y, r, t):
    """snow globe with the real Triton inside"""
    c.set_source_rgb(*hexc("7A3B1E")); c.move_to(x - r * .85, y + r * .78); c.line_to(x + r * .85, y + r * .78); c.line_to(x + r, y + r * 1.25); c.line_to(x - r, y + r * 1.25); c.close_path(); c.fill()
    c.set_source_rgb(*YELLOW); c.rectangle(x - r * .95, y + r * 1.0, r * 1.9, 14); c.fill()
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip(); c.set_source_rgba(.12, .2, .45, .9); c.paint()
    tri(c, x, y + r * .08, r * 1.55, glow=.2); santa_hat(c, x - r * .12, y - r * .5, r * .32)
    snow(c, t, region=(x - r, y - r, 2 * r, 2 * r), n=70)
    c.restore(); c.set_source_rgba(1, 1, 1, .5); c.set_line_width(10); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    c.set_source_rgba(1, 1, 1, .35); c.set_line_width(22); c.arc(x, y, r * .82, 3.6, 4.4); c.stroke()


def lights_string(c, t, y=420):
    c.set_source_rgba(.1, .25, .12, 1); c.set_line_width(5); c.move_to(0, y)
    for j in range(7): c.curve_to(j * 180 + 60, y + 60, j * 180 + 120, y + 60, (j + 1) * 180, y)
    c.stroke()
    cols = (RED2, GREEN2, YELLOW, CYAN, PINK)
    for j in range(13):
        xx = j * 90 + 45; yy = y + 40 - 18 * abs(math.cos(xx / 180 * math.pi)); on = (j + int(t * 4)) % 2
        c.set_source_rgba(*cols[j % 5], 1 if on else .45); c.save(); c.translate(xx, yy + 18); c.scale(.7, 1); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore(); c.fill()


def geyser(c, x, y, t, k):
    """drawn nitrogen geyser: rising column of frosty puffs + dark plume drifting sideways"""
    if k <= 0: return
    top = lerp(y, 560, eout(k)); rng = np.random.default_rng(3)
    for j in range(46):
        q = (rng.random() + t * .9) % 1; yy = lerp(y, top, q); xx = x + (rng.random() - .5) * 60 * (.4 + q) + (q ** 2) * 160
        rr = 18 + 34 * q * rng.random() + 10; c.set_source_rgba(.95, .97, 1, .85 * (1 - .5 * q)); c.arc(xx, yy, rr, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(.15, .12, .14, .55); c.save(); c.translate(x + 200, top + 10); c.scale(2.6, .5); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(1, 1, 1, .9); c.save(); c.translate(x, y); c.scale(1.6, .5); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore(); c.fill()


HX, HY, HW = 540, 790, 1000


def hook_shot(c, t, face=False):
    background(c, t); tri(c, HX, HY + 8 * math.sin(t * 1.3), HW * (1 + .012 * t), rot=-.01 * t)
    if face: eyes(c, HX + 20, HY + 60, 330, -.8, 0, wide=.9, brow=.3); mouth(c, HX + 20, HY + 60, 330, "flat")


def s0(c, t, d):   # F This moon drives the wrong way around its planet.
    TD = wi(0, 2, .89); TW = wi(0, 4, 1.45); TP = wi(0, 8, 2.73)
    hook_shot(c, t)
    if t < 1: ring_pulse(c, HX, HY + 40, 470, t, col=RED2)
    if t > .2: chip(c, "REAL PHOTO", 210, 1110, t - .2, size=42, bg=INK, fg=CYAN, edge=CYAN)
    if t > .35: wrong_way(c, 820, 540, .62 * back(min(1, (t - .35) / .25)))
    if t > TW - .1: circ_arrows(c, HX, HY + 40, 520, t, min(1, (t - TW + .1) / .3), RED2, ccw=True)
    if t > TP - .2: e = eout((t - TP + .2) / .4); nept(c, lerp(-200, 170, e), 560, 120, glow=.5); chip(c, "NEPTUNE", lerp(-200, 170, e), 720, t - TP + .2, size=40, bg=CYAN, fg=INK)
    sticker(c, "WRONG-WAY MOON?!", W / 2, 1234, 124, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Recalculating! Please make a U-turn.
    TP = wi(1, 1, 1.16); TU = wi(1, 4, 1.96); background(c, t, dim=.8); deco(c, .06)
    gps(c, W / 2, 760, 1.12, t, "uturn" if t > TP - .1 else "recalc", k=(t + .15) / .3)
    if t > TU - .1: uturn_sign(c, 830, 1050, .75 * back(min(1, (t - TU + .1) / .25)))
    sticker(c, "MAKE A U-TURN!" if t > TU - .1 else "RECALCULATING...", W / 2, 1234, 120 if t > TU - .1 else 112, t - TU + .1 if t > TU - .1 else t + .1, bg=GREEN2, fg=WHITE, outline=YELLOW, ang=.03)


OX, OY = 540, 800


def orbit_diag(c, t, back_k=1.0, r=430, sy=.42, spin=True):
    c.set_source_rgba(1, 1, 1, .35); c.set_line_width(6); c.set_dash([26, 20]); c.save(); c.translate(OX, OY); c.scale(1, sy); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); c.stroke(); c.set_dash([])
    nept(c, OX, OY, 190, rot=.25 * t)
    if spin:   # rotation arrow across Neptune's face (left -> right in front = counter-clockwise from above)
        c.set_source_rgba(*CYAN, .95); c.set_line_width(14); c.save(); c.translate(OX, OY); c.scale(1, .28); c.arc(0, 0, 250, .25, math.pi - .25); c.restore(); c.stroke()
        hx, hy = OX + 250 * math.cos(.25), OY + 250 * .28 * math.sin(.25); c.move_to(hx + 34, hy - 8); c.line_to(hx - 4, hy - 26); c.line_to(hx + 2, hy + 18); c.close_path(); c.fill()


def s2(c, t, d):   # F Triton is the only big moon in our solar system that orbits backwards.
    TO = wi(2, 3, .77); TS = wi(2, 8, 1.85); TB = wi(2, 12, 3.33); background(c, t, dim=.85)
    orbit_diag(c, t)
    a = math.pi * .5 + t * 1.3                                    # Triton moves the opposite way (right -> left in front)
    tx, ty = OX + 430 * math.cos(a), OY + 430 * .42 * math.sin(a)
    if t < TB - .1: chip(c, "NEPTUNE SPINS THIS WAY", OX, OY + 310, t, size=42, bg=CYAN, fg=INK)
    tri(c, tx, ty, 190, glow=.4); eyes(c, tx + 4, ty + 10, 70, -.8, 0, wide=1.1, brow=.4)
    for j in range(1, 4): aa = a - j * .22; c.set_source_rgba(*RED2, .8 - .2 * j); c.arc(OX + 430 * math.cos(aa), OY + 430 * .42 * math.sin(aa), 12, 0, 2 * math.pi); c.fill()
    if t > TO - .1: chip(c, "THE ONLY BIG ONE!", W / 2, 420, t - TO + .1, size=60, bg=YELLOW, fg=INK)
    if t > TB - .1: stamp(c, "BACKWARDS!", W / 2, 1060, t - TB + .1, col=RED2, size=104)
    sticker(c, "ONLY BIG MOON GOING BACKWARDS" if t > TS - .2 else "TRITON", W / 2, 1234, 82 if t > TS - .2 else 130, t - TS + .2 if t > TS - .2 else t + .1, bg=PINK, ang=-.03)
    tag(c, "NASA Science: the only large moon that orbits opposite to its planet's rotation", t, x=40)


def s3(c, t, d):   # M Even Santa goes the right way!
    TS = wi(3, 1, .49); TR = wi(3, 4, 1.41); background(c, t, dim=.8); lights_string(c, t)
    sleigh(c, lerp(-300, 640, eout((t - TS + .3) / .7)), 760, .9, t)
    tri(c, lerp(1200, 260, ease(t / 2.2)), 1050, 230, glow=.3)
    if t > .1: chip(c, "TRITON", lerp(1200, 260, ease(t / 2.2)), 1190, t, size=38, bg=RED2, fg=WHITE)
    if t > TR - .1: right_way(c, 700, 560 + 0 * t, .75 * back(min(1, (t - TR + .1) / .25)))
    sticker(c, "EVEN SANTA!" if t < TR - .1 else "RIGHT WAY!", W / 2, 1234, 132, t if t < TR - .1 else t - TR + .1, bg=GREEN2, fg=WHITE, outline=YELLOW, ang=-.04)


def s4(c, t, d):   # F It's minus 391 degrees, with ice volcanoes shooting five miles high.
    TM = wi(4, 1, .38); TN = wi(4, 2, .66); TI = wi(4, 5, 2.43) - .1; TF = wi(4, 8, 3.7)
    if t < TI:
        background(c, t, dim=.85); tri(c, 600, 800, 1150 * (1 + .03 * t), glow=.25); frost(c, t, min(1, t / .5))
        k = ease((t - TN + .1) / .8); cold_thermo(c, 180, 1000, 520, k, t + .5)
        if t > TN - .1: text(c, f"{-int(391 * k)}°F", 210, 400 + 0 * t, 110, col=CYAN, stroke=12, align="left")
        sticker(c, "-391°F!" if t > TN else "SO COLD...", W / 2, 1234, 140, t - TN if t > TN else t + .1, bg=CYAN, fg=INK, outline=PINK, ang=-.04)
        tag(c, "NASA Science: surface -391°F (-235°C) · " + CRED, t, x=40)
    else:
        tt = t - TI; background(c, t); img_box(c, "plumes.png", 40, 290, 1000, 1090, fx=.42, fy=.62, zoom=1.0 + .05 * tt, edge=CYAN)
        chip(c, "REAL PHOTO: PLUME STREAKS", W / 2, 370, tt, size=44, bg=INK, fg=CYAN, edge=CYAN)
        bx, by = 470, 1040; kk = min(1, tt / .5)
        geyser(c, bx, by, t, kk)
        if t > TF - .15:
            q = eout((t - TF + .15) / .5); height_bar(c, 820, 560, by, q, t); text(c, "5 MILES", 820, lerp(by, 560, q) - 24, 76, col=YELLOW, stroke=10)
        sticker(c, "5 MILES HIGH!" if t > TF - .1 else "ICE VOLCANOES!", W / 2, 1234, 130, t - TF + .1 if t > TF - .1 else tt, bg=PINK, ang=.03)
        tag(c, "NASA: a frosty plume shot 5 miles (8 km) up · Photo: NASA/JPL, Voyager 2", tt, x=40)


def s5(c, t, d):   # M Now that's a white Christmas.
    TW = wi(5, 3, 1.12); background(c, t, dim=.8); lights_string(c, t, y=330); snow(c, t, region=(0, 300, W, 1000), n=60, a=.8)
    globe(c, W / 2, 760, 330 * back(min(1, (t + .12) / .3)) if t < .2 else 330, t)
    sticker(c, "WHITE CHRISTMAS!" if t > TW - .15 else "NOW THAT'S...", W / 2, 1234, 122, t - TW + .15 if t > TW - .15 else t + .1, bg=WHITE, fg=RED2, outline=GREEN2, ang=-.04)
    tag(c, "NASA: most of Triton's nitrogen is frozen as frost", t, x=60)


def s6(c, t, d):   # F And going backwards drags it closer. In millions of years, Neptune may rip it into a ring!
    TC = wi(6, 5, 1.84); TMi = wi(6, 7, 3.2); TN = wi(6, 10, 4.32); TR = wi(6, 12, 5.12); TG = wi(6, 16, 5.84)
    background(c, t, dim=.85); orbit_diag(c, t, spin=False, r=430 - 0 * t)
    if t < TR - .05:
        q = ease(t / (TR - .1)); rr = lerp(440, 255, q); a = math.pi * .5 + t * 2.2
        c.set_source_rgba(*RED2, .6); c.set_line_width(6); c.set_dash([14, 12]); c.save(); c.translate(OX, OY); c.scale(1, .42); c.arc(0, 0, rr, 0, 2 * math.pi); c.restore(); c.stroke(); c.set_dash([])
        tx, ty = OX + rr * math.cos(a), OY + rr * .42 * math.sin(a); tri(c, tx, ty, lerp(170, 120, q), glow=.35); eyes(c, tx, ty + 6, lerp(62, 44, q), 0, 0, wide=1.0 + .25 * q, brow=-.2)
        if t > TC - .15: chip(c, "CLOSER... CLOSER...", W / 2, 1060, t - TC + .15, size=56, bg=RED2, fg=WHITE)
        if t > TMi - .1: clock(c, 870, 430, 90, t * 8); chip(c, "MILLIONS OF YEARS", 700, 560, t - TMi + .1, size=46, bg=YELLOW, fg=INK)
        sticker(c, "DRAGGED CLOSER!" if t > TC - .2 else "GOING BACKWARDS...", W / 2, 1234, 118, t - TC + .2 if t > TC - .2 else t + .1, bg=PINK, ang=-.03)
    else:
        tt = t - TR + .05; q = eout(tt / .6)
        rng = np.random.default_rng(5)
        for j in range(140):                                          # debris spreading into a ring
            a0 = rng.random() * 2 * math.pi; spread = q * (a0 - math.pi * .5); aa = math.pi * .5 + 2.2 * t + spread * (0.2 + .8 * rng.random())
            rr = 255 + 70 * rng.random() * q; x = OX + rr * math.cos(aa if q < .95 else a0 + t * .4); y = OY + rr * .42 * math.sin(aa if q < .95 else a0 + t * .4)
            c.set_source_rgba(.92, .86, .82, .9); c.arc(x, y, 5 + 6 * rng.random(), 0, 2 * math.pi); c.fill()
        nept(c, OX, OY, 190, rot=.25 * t, glow=0)
        if tt < .3: burst(c, "RIP!", 300, 640, 140, tt)
        if t > TG - .1: stamp(c, "A RING?!", W / 2, 520, t - TG + .1, col=YELLOW, size=110)
        sticker(c, "RIPPED INTO A RING!", W / 2, 1234, 118, tt, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, "NASA: millions of years from now, Triton may break apart, possibly forming a ring · diagram", t, x=40)


def s7(c, t, d):   # M Should've followed the GPS!
    TG = wi(7, 3, .74); background(c, t, dim=.8); deco(c, .06); gps(c, W / 2, 760, 1.12, t, "ended", k=(t + .15) / .3)
    sticker(c, "SHOULD'VE FOLLOWED THE GPS!", W / 2, 1234, 92, t - TG + .5, bg=GREEN2, fg=WHITE, outline=YELLOW, ang=-.03)


def s8(c, t, d):   # F Follow Space Scandals! Tomorrow: the moon hiding more water than Earth.
    TT = wi(8, 3, 1.91); TM = wi(8, 5, 2.66); TW = wi(8, 8, 3.78); background(c, t)
    if t < TT - .1:
        tri(c, 540, 820, 700, glow=.3); eyes(c, 560, 870, 230, 0, 0, wide=1.0); santa_hat(c, 470, 610, 120)
        sticker(c, "FOLLOW", W / 2, 1060, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t, y=470, size=70)
    else:
        tt = t - TT + .1; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        if t < TM - .1: text(c, "?", W / 2, 960, 320 * back(min(1, tt / .3)), col=CYAN, stroke=14)
        else:
            e = back(min(1, (t - TM + .1) / .35)); img_box(c, "europa.png", 90, 560, 900, 620, fx=.5, fy=.42, zoom=1.0 + .04 * (t - TM), edge=CYAN, a=min(1, e))
            chip(c, "REAL PHOTO", 220, 600, t - TM, size=40, bg=INK, fg=CYAN, edge=CYAN)
            if t > TW - .1:
                for j in range(9): q = (t * .9 + j / 9) % 1; xx = 160 + j * 95; c.set_source_rgba(.4, .75, 1, 1 - q); c.arc(xx, 600 + 520 * q, 14, 0, 2 * math.pi); c.fill()
                chip(c, "2X EARTH'S OCEANS?", 640, 1120, t - TW + .1, size=50, bg=CYAN, fg=INK)
            sticker(c, "MORE WATER THAN EARTH?!", W / 2, 1234, 106, t - TM + .1, bg=CYAN, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Next: Europa · Image: NASA/JPL-Caltech/SETI Institute (Galileo)", tt, x=60)


def s9(c, t, d):   # M Meanwhile, Triton? Still going the wrong way.
    TS = wi(9, 2, 1.49); hook_shot(c, t + 3, face=True); circ_arrows(c, HX, HY + 40, 520, t, 1, RED2, ccw=True)
    wrong_way(c, 820, 540, .62); santa_hat(c, 380, 520, 110)
    if t > TS - .1: sticker(c, "STILL GOING THE WRONG WAY...", W / 2, 1234, 88, t - TS + .1, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the moon hiding more water than Earth", W / 2, 1200, 38, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = (6,)
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("clank", .35), ("ding", .6), ("whoosh", a(0, 4)), ("pop", a(0, 8, -.2))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("tick", s[1] + .2), ("tick", s[1] + .5), ("ding", a(1, 1)), ("thunk", a(1, 4))]
    ev += [("pop", a(2, 3)), ("whoosh", a(2, 8)), ("thunk", a(2, 12))]
    ev += [("whoosh", a(3, 1, -.3)), ("ding", a(3, 4)), ("ding", a(3, 4, .2))]
    ev += [("whoosh", a(4, 2)), ("hiss", a(4, 5, -.1)), ("ding", a(4, 8))]
    ev += [("ding", a(5, 3)), ("ding", a(5, 3, .25))]
    ev += [("whoosh", a(6, 3)), ("tick", a(6, 7)), ("tick", a(6, 9)), ("boom", a(6, 12)), ("crack", a(6, 12)), ("ding", a(6, 16))]
    ev += [("trombone", a(7, 3)), ("pop", a(8, 0)), ("ding", a(8, 3)), ("pop", a(8, 5)), ("bubble", a(8, 8))]
    ev += [("whoosh", s[9] + .05), ("clank", a(9, 5)), ("pop", s[NSC] + .3)]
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
