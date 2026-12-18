"""Orbit Gossip 022 — Space Scandals: "LOVE IN ORBIT" (reality dating show) — Phobos, the moon that is literally falling for Mars.
Facts: NASA Goddard "Phobos is Falling Apart" (2015): orbits ~3,700 mi (6,000 km) above Mars, pulled ~6.6 ft (2 m) closer every 100 years, expected to be pulled
apart in 30-50 million years; grooves may be "stretch marks" from tidal forces. NASA Science "Mars Moons: Facts": whips around Mars three times a day; within
50 million years it will either crash into Mars or break up and form a ring; Phobos means fear. Teaser: Iapetus, Saturn's two-faced moon (NASA/JPL Cassini).
Images: Phobos PIA10368 (NASA/JPL-Caltech/University of Arizona, MRO HiRISE); Mars PIA00407 (NASA/JPL/USGS, Viking); Iapetus PIA12604 (NASA/JPL/Space Science Institute).
Work-dir images: phobos.png (cut out), mars.png (disc), iapetus.png (disc), logo_og.png, hd_disc.png. Helpers from render_019/020/021.
usage (work dir with meta.json + script_el.json): python render_022.py stills <prefix> t1 t2 ... | python render_022.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R, render_021 as Q
from render_019 import *
from render_021 import eyes, mouth, sweat, deco, sticker, tag
_img = R._img
CRED = "Phobos: NASA/JPL-Caltech/Univ. of Arizona · Mars: NASA/JPL/USGS"
ROSE = hexc("FF5C8A"); RED2 = hexc("E0303A"); GOLDR = hexc("FFD45C"); PAPERC = hexc("FFF4E0"); BLUED = hexc("2B3F7A")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def phobos(c, x, y, w, rot=0.0, sx=1.0, sy=1.0, a=1.0, glow=.0):
    """REAL HiRISE Phobos (PIA10368), cut out"""
    S = _img("phobos.png"); k = w / S.get_width()
    if glow:
        g = cairo.RadialGradient(x, y, w * .3, x, y, w * .75); g.add_color_stop_rgba(0, *ROSE, glow); g.add_color_stop_rgba(1, *ROSE, 0); c.set_source(g); c.arc(x, y, w * .75, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k * sx, k * sy); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def mars(c, x, y, r, rot=0.0, blush=0.0):
    g = cairo.RadialGradient(x, y, r * .95, x, y, r * 1.18); g.add_color_stop_rgba(0, 1, .45, .25, .45); g.add_color_stop_rgba(1, 1, .3, .2, 0); c.set_source(g); c.arc(x, y, r * 1.18, 0, 2 * math.pi); c.fill()
    disc_img(c, "mars.png", x, y, r, rot=rot)
    if blush:
        for s_ in (-1, 1): c.set_source_rgba(*ROSE, .55 * blush); c.save(); c.translate(x + s_ * r * .45, y + r * .18); c.scale(1, .55); c.arc(0, 0, r * .17, 0, 2 * math.pi); c.restore(); c.fill()


def heart_eyes(c, x, y, r, t, k=1.0):
    """cartoon eyes whose pupils are hearts"""
    if k <= .03: return
    e = back(min(1, k))
    for s_ in (-1, 1):
        ex, ey, er = x + s_ * r * .3, y - r * .1, r * .21 * e
        c.set_source_rgb(*INK); c.arc(ex, ey, er + r * .025, 0, 2 * math.pi); c.fill(); c.set_source_rgb(1, 1, 1); c.arc(ex, ey, er, 0, 2 * math.pi); c.fill()
        heart(c, ex, ey + er * .05, er * .55 * (1 + .12 * math.sin(t * 12)), RED2)


def hearts_float(c, x, y, t, n=7, spread=260, rise=420, seed=3, a=1.0):
    rg = np.random.default_rng(seed)
    for j in range(n):
        ph = rg.random(); q = (t * .7 + ph) % 1; hx = x + (rg.random() - .5) * spread + 30 * math.sin(t * 3 + j)
        heart(c, hx, y - q * rise, 22 + 26 * rg.random(), ROSE if j % 2 else PINK, a * (1 - q) ** .7)


def show_logo(c, x, y, t, s=1.0):
    """LOVE IN ORBIT dating-show logo (drawn)"""
    k = back(min(1, t / .3)) * s
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(-.04); c.scale(k, k)
    heart(c, 0, 10, 120, PINK); c.set_source_rgba(1, 1, 1, .9); c.set_line_width(6); c.save(); c.scale(1, .32); c.arc(0, 0, 230, 0, 2 * math.pi); c.restore(); c.stroke()
    text(c, "LOVE IN ORBIT", 0, 25, 70, col=YELLOW, stroke=10); c.restore()


def ring_box(c, x, y, s, t, open_=1.0, debris=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("7A1838")); rrect(c, -150, 0, 300, 150, 22); c.fill(); c.set_source_rgb(*hexc("A82050")); rrect(c, -150, 0, 300, 40, 14); c.fill()
    c.save(); c.translate(0, 0); c.rotate(-1.9 * open_); c.set_source_rgb(*hexc("8E1E44")); rrect(c, -150, -110, 300, 110, 22); c.fill(); c.restore()
    if open_ > .3:
        c.set_source_rgb(*INK); c.save(); c.scale(1, .5); c.arc(0, 0, 95, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*GOLDR); c.set_line_width(16); c.save(); c.translate(0, -60); c.scale(1, .42); c.arc(0, 0, 80, 0, 2 * math.pi); c.restore(); c.stroke()
        phobos(c, 0, -130, 120, rot=.3 * math.sin(t * 3))       # the "diamond" is Phobos
        for j in range(5): q = (t * 1.5 + j * .2) % 1; sparkle(c, -120 + j * 60, -200 - 40 * q, 18, t, a=1 - q, ph=j)
    c.restore()


def debris_ring(c, x, y, r, t, k=1.0, front=None, seed=7):
    """Phobos crumbs spread into a ring around Mars (drawn)"""
    rg = np.random.default_rng(seed)
    for j in range(int(260 * k)):
        an = rg.random() * 2 * math.pi + t * .25; rr = r * (1.25 + .35 * rg.random()); px, py = x + math.cos(an) * rr, y + math.sin(an) * rr * .28
        if front is not None and (math.sin(an) > 0) != front: continue
        c.set_source_rgba(*lerpc(hexc("C9A58A"), hexc("7A604E"), rg.random()), .9); c.arc(px, py, 3 + 5 * rg.random(), 0, 2 * math.pi); c.fill()


def phone(c, x, y, t, msgs, k=1.0):
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(e, e); c.rotate(.03)
    c.set_source_rgb(*INK); rrect(c, -300, -470, 600, 940, 60); c.fill(); c.set_source_rgb(*hexc("F3EEFF")); rrect(c, -270, -420, 540, 840, 34); c.fill()
    c.set_source_rgb(*hexc("E3D9FF")); c.rectangle(-270, -420, 540, 120); c.fill(); disc_img(c, "mars.png", -190, -360, 40); text(c, "Mars", -130, -345, 46, col=INK, align="left")
    for j, (s_, tt) in enumerate(msgs):
        if t < tt: continue
        q = back(min(1, (t - tt) / .18)); yy = -230 + j * 150; c.save(); c.translate(60, yy); c.scale(q, q)
        c.set_source_rgb(*PINK); rrect(c, -170, -50, 360, 100, 40); c.fill(); text(c, s_, 10, 16, 44, col=WHITE); c.restore()
        phobos(c, -195, yy, 80)
    c.restore()


PX, PY, PW = W / 2, 680, 760          # hook: Phobos big, Mars rising at the bottom


def s0(c, t, d):   # F This moon is literally falling for Mars.
    TF = wi(0, 4, 1.89); TM = wi(0, 6, 2.64); background(c, t)
    drop = 60 * ease((t - TF) / 1.2) if t > TF else 0
    mars(c, W / 2, 1720 - 70 * eout(min(1, t / 1.2)), 640, rot=.02 * t)
    phobos(c, PX + 10 * math.sin(t * 2), PY + drop, PW * (1 + .03 * t), rot=-.05 + .02 * math.sin(t), glow=.35)
    heart_eyes(c, PX - 20, PY + drop - 20, 330, t, k=(t - .35) / .25)
    if t > .4: hearts_float(c, PX, PY - 100 + drop, t, n=8, spread=600, rise=380)
    if t < 1: ring_pulse(c, PX, PY, 380, t)
    if t > TF - .1: arrow(c, 900, 520, 900, 900, col=YELLOW, w=22, k=eout((t - TF + .1) / .3))
    sticker(c, "FALLING FOR MARS?!", W / 2, 1234, 120, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    if t > .25: chip(c, "REAL PHOTO", 210, 430, t - .25, size=48, bg=INK, fg=CYAN, edge=CYAN)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Aww! Phobos has a crush?!
    TP = wi(1, 1, 1.08); TC = wi(1, 4, 1.88); background(c, t, dim=.8)
    c.set_source_rgba(*PINK, .12); c.paint(); deco(c, .08)
    show_logo(c, W / 2, 430, t + .1)
    e = eout(min(1, (t + .1) / .4)); mars(c, lerp(1400, 760, e), 860, 230, blush=.6)
    phobos(c, lerp(-400, 290, e), 860, 300, rot=.1 * math.sin(t * 4))
    heart_eyes(c, lerp(-400, 290, e) - 10, 850, 150, t)
    heart(c, W / 2 - 10, 860, 50 + 10 * math.sin(t * 10), RED2)
    if t > TP - .1: chip(c, "CONTESTANT: PHOBOS", 300, 1110, t - TP + .1, size=46); chip(c, "MARS", 780, 1110, t - TP + .1, size=46, fg=WHITE)
    if t > TC - .1: sticker(c, "CRUSH ALERT!", W / 2, 1234, 128, t - TC + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.04)
    else: sticker(c, "AWW!", W / 2, 1234, 140, t + .05, bg=PINK, ang=-.05)
    tag(c, "Phobos = Mars's bigger moon · show logo drawn", t - .2, x=60)


def s2(c, t, d):   # F It circles Mars three times a day, and slips six and a half feet closer every century.
    T3 = wi(2, 3, 1.21); TA = wi(2, 7, 2.33) - .05; T6 = wi(2, 9, 2.93); TC = wi(2, 15, 4.41); background(c, t)
    if t < TA:
        mx, my, r = W / 2, 790, 300; laps = min(3, t / (T3 + .7) * 3)
        c.set_source_rgba(*CYAN, .5); c.set_line_width(5); c.set_dash([18, 14]); c.save(); c.translate(mx, my); c.scale(1, .45); c.arc(0, 0, 430, 0, 2 * math.pi); c.restore(); c.stroke(); c.set_dash([])
        an = laps * 2 * math.pi + math.pi / 2; px, py = mx + 430 * math.cos(an), my + 430 * .45 * math.sin(an)
        if math.sin(an) < 0: phobos(c, px, py, 150, rot=an)
        mars(c, mx, my, r, rot=.1 * t)
        if math.sin(an) >= 0: phobos(c, px, py, 150, rot=an)
        n = min(3, int(laps + .02))
        sticker(c, f"LAPS TODAY: {n}", W / 2, 400, 96, t, bg=INK, fg=YELLOW, outline=PINK, ang=-.03)
        if t > T3 - .1: sticker(c, "3 TIMES A DAY", W / 2, 1234, 120, t - T3 + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        tag(c, "NASA Science: Phobos whips around Mars three times a day", t, x=50)
    else:
        tt = t - TA; mars(c, W / 2, 1700, 760, rot=.02 * t)
        y0 = 1000; drop = 120 * ease((t - T6) / (TC - T6 + .4)); py = 520 + drop
        phobos(c, W / 2, py, 330, rot=-.1); heart_eyes(c, W / 2 - 10, py - 10, 160, t)
        # measuring tape from the old spot to the new one
        c.set_source_rgba(1, 1, 1, .6); c.set_line_width(4); c.set_dash([12, 10]); c.move_to(150, 520); c.line_to(930, 520); c.stroke(); c.set_dash([])
        if t > T6 - .1:
            c.set_source_rgb(*YELLOW); rrect(c, 820, 520, 90, max(2, drop), 8); c.fill()
            for j in range(int(drop / 18)): c.set_source_rgb(*INK); c.rectangle(820, 520 + j * 18, 30 if j % 3 else 50, 4); c.fill()
            text(c, f"{6.5 * eout(min(1, max(0, t - T6) / .7)):.1f} FT", 865, 470, 64, col=YELLOW, stroke=10)
        if t > TC - .1: sticker(c, "EVERY 100 YEARS", W / 2, 1234, 116, t - TC + .1, bg=PINK, ang=-.03)
        else: sticker(c, "SLIPPING CLOSER...", W / 2, 1234, 110, tt, bg=INK, fg=YELLOW, outline=PINK, ang=.02)
        tag(c, "NASA Goddard: about 6.6 ft (2 m) closer every 100 years", tt, x=50)


def s3(c, t, d):   # M Three dates a day? Clingy.
    TC = wi(3, 4, 1.75); background(c, t, dim=.7); c.set_source_rgba(*PURPLE, .35); c.paint(); deco(c, .07)
    phone(c, W / 2, 720, t, [("hi again", .1), ("hi again!!", .45), ("me again :)", .8)], k=(t + .1) / .25)
    if t > 1.15: text(c, "Seen", 690, 1150, 40, col=hexc("6F6690"))
    if t > TC - .1: sticker(c, "CLINGY.", W / 2, 1234, 150, t - TC + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.05)
    else: sticker(c, "3 DATES A DAY?", W / 2, 1234, 120, t + .05, bg=PINK, ang=.03)


def s4(c, t, d):   # F And Mars pulls so hard, Phobos is getting stretch marks! Within fifty million years, it crashes into Mars, or breaks up into a ring.
    TP = wi(4, 2, .65); TS = wi(4, 8, 2.93) - .15; TW = wi(4, 10, 4.25) - .1; TCr = wi(4, 15, 5.85) - .1; TO = wi(4, 18, 7.33) - .1; TR = wi(4, 23, 8.33)
    if t < TS:      # tug of gravity: Phobos gets stretched
        background(c, t); mars(c, W / 2, 1650, 620)
        st = ease((t - TP) / 1.2); phobos(c, W / 2, 640 + 40 * st, 560, sx=1 - .12 * st, sy=1 + .28 * st)
        eyes(c, W / 2, 620 + 40 * st, 260, 0, .7, wide=1.2, brow=.4); mouth(c, W / 2, 640 + 40 * st, 260, "wavy")
        for j in range(3):
            if t > TP + j * .12: arrow(c, 300 + j * 240, 980, 300 + j * 240, 1100 + 20 * math.sin(t * 10 + j), col=YELLOW, w=20, k=eout((t - TP - j * .12) / .25))
        chip(c, "MARS'S GRAVITY", W / 2, 1100, t - TP, size=54); sticker(c, "PULLING HARD", W / 2, 1234, 112, t - .1, bg=PINK, ang=-.03)
        tag(c, CRED, t, x=40)
    elif t < TW:    # real grooves = stretch marks
        tt = t - TS; c.set_source_rgb(*SPACE); c.paint(); background(c, t, dim=.6)
        z = 1 + .5 * eout(min(1, tt / 1.0)); phobos(c, W / 2 + 120 * (z - 1), 760 + 60 * (z - 1), 980 * z)
        if tt > .35:
            c.set_source_rgba(*PINK, .85 * min(1, (tt - .35) / .3)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
            for j in range(5): y = 600 + j * 55; c.move_to(380, y); c.curve_to(520, y - 40, 700, y - 30, 900, y - 90); c.stroke()
        sticker(c, "STRETCH MARKS?!", W / 2, 1234, 126, tt, bg=PINK, ang=-.04); chip(c, "THE GROOVES", 260, 420, tt - .2, size=54)
        tag(c, "NASA Goddard: the grooves may be 'stretch marks' · HiRISE photo", tt, x=50)
    elif t < TCr:   # countdown
        tt = t - TW; background(c, t); mars(c, W / 2, 1650, 620); phobos(c, W / 2, 640, 360, rot=.05 * math.sin(t * 8)); sweat(c, W / 2 + 200, 480, 1.0, t)
        sticker(c, f"{counter(tt, 0, 50000000, .9)} YEARS", W / 2, 1234, 100, tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.02)
        chip(c, "WITHIN...", W / 2, 360, tt, size=70); tag(c, "NASA Science: within about 50 million years", tt, x=60)
    elif t < TO:    # option A: crash
        tt = t - TCr; background(c, t); sh = 14 * max(0, 1 - abs(tt - .55) / .4)
        mars(c, W / 2 + sh * math.sin(t * 60), 1450, 640)
        q = ease(tt / .55); phobos(c, W / 2, lerp(560, 860, q), lerp(330, 220, q), rot=tt * 3)
        if tt > .5: burst(c, "BOOM!", W / 2, 840, max(20, 220 * eout((tt - .5) / .2)), tt - .5, bg=ORANGE, fg=WHITE)
        chip(c, "OPTION A", W / 2, 360, tt, size=66); sticker(c, "CRASH INTO MARS", W / 2, 1234, 112, tt, bg=RED2, outline=YELLOW, ang=-.03)
        tag(c, "NASA Science: crash into Mars, or break up into a ring", tt, x=50)
    else:           # option B: ring
        tt = t - TO; background(c, t); k = ease(tt / .8)
        debris_ring(c, W / 2, 820, 320, t, k=k, front=False); mars(c, W / 2, 820, 320, blush=k); debris_ring(c, W / 2, 820, 320, t, k=k, front=True)
        if k < 1: phobos(c, W / 2 + 420, 760, 240 * (1 - k), a=1 - k)
        if t > TR - .15: sparkle(c, 880, 650, 50, t); sparkle(c, 200, 900, 40, t, ph=1)
        chip(c, "OPTION B", W / 2, 360, tt, size=66); sticker(c, "A RING!", W / 2, 1234, 140, t - TR + .3, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        tag(c, "NASA Science: crash into Mars, or break up into a ring", tt, x=50)


def s5(c, t, d):   # M A ring?! Is Phobos proposing?!
    TP = wi(5, 4, 1.74); background(c, t, dim=.8); c.set_source_rgba(*PINK, .1); c.paint()
    mars(c, 760, 560, 280, blush=1); hearts_float(c, 760, 560, t, n=6, spread=400, rise=300)
    e = back(min(1, (t + .05) / .3)); ring_box(c, 330, 930, 1.1 * e, t, open_=min(1, (t - .1) / .3))
    if t > TP - .2: camera_flashes(c, t - TP + .2)
    if t > TP - .1: sticker(c, "PROPOSING?!", W / 2, 1234, 140, t - TP + .1, bg=PINK, ang=-.04)
    else: sticker(c, "A RING?!", W / 2, 1234, 140, t + .05, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, "Joke · ring box drawn, Phobos + Mars real photos", t - .2, x=60)


def s6(c, t, d):   # F Fun fact: Phobos means fear.
    TP = wi(6, 2, .98); TF = wi(6, 4, 2.08); background(c, t)
    c.save(); c.translate(W / 2, 760); c.rotate(-.03); k = back(min(1, (t + .1) / .25)); c.scale(k, k)
    c.set_source_rgba(0, 0, 0, .4); rrect(c, -400, -330, 820, 680, 18); c.fill(); c.set_source_rgb(*PAPERC); rrect(c, -420, -350, 840, 680, 18); c.fill()
    text(c, "DICTIONARY", 0, -260, 54, col=BLUED)
    text(c, "Phobos", -360, -150, 100, col=INK, align="left"); text(c, "(Greek, noun)", -360, -80, 44, col=hexc("6F6690"), align="left")
    if t > TF - .05: text(c, "= FEAR", -360, 60, 130 * (1 + .06 * math.sin(t * 20)), col=RED2, align="left")
    phobos(c, 250, 150, 230 + 0 * t, rot=.08 * math.sin(t * 40) if t > TF else 0)
    if t > TF: eyes(c, 250, 140, 110, math.sin(t * 30) * .5, 0, wide=1.3, brow=-.6)
    c.restore()
    if t > TP - .1: chip(c, "FUN FACT", W / 2, 330, t - TP + .1, size=64)
    sticker(c, "PHOBOS = FEAR", W / 2, 1234, 128, t - TF + .1, bg=PINK, ang=-.03); tag(c, "NASA Science: Phobos means fear, Deimos means dread", t - .2, x=50)


def s7(c, t, d):   # M Fear of commitment!
    TC = wi(7, 2, .51); background(c, t * 6, drift=3)
    ring_box(c, 760, 980, .9, t, open_=1); x = lerp(480, -300, eout(min(1, t / 1.1)))
    speed_lines(c, x + 220, 640, math.pi, t, n=8, L=360, gap=40); phobos(c, x, 640, 380, rot=-.3); eyes(c, x, 630, 180, -1, 0, wide=1.3, brow=-.5); sweat(c, x + 150, 500, 1, t)
    sticker(c, "FEAR OF COMMITMENT!", W / 2, 1234, 110, t - TC + .2, bg=YELLOW, fg=INK, outline=PINK, ang=-.04)
    chip(c, "RUNAWAY MOON", W / 2, 360, t - .1, size=60)


def s8(c, t, d):   # F Tomorrow on Space Scandals: Saturn's two-faced moon.
    TS = wi(8, 4, 1.65); TT = wi(8, 5, 2.29); background(c, t); e = back(min(1, (t - TS + .2) / .35))
    if e > .03:
        r = 330 * e; disc_img(c, "iapetus.png", W / 2, 800, r, rot=.05 * math.sin(t))
        if t > TT - .1:
            for s_, lab, col in ((-1, "DARK SIDE", INK), (1, "BRIGHT SIDE", WHITE)): chip(c, lab, W / 2 + s_ * 260, 1150 - 40, t - TT + .1, size=48, bg=col, fg=YELLOW if col == INK else INK, edge=PINK)
    sticker(c, "TOMORROW", W / 2, 340, 110, t + .1, bg=PINK, ang=-.05); series_banner(c, t - .35, y=470, size=60)
    if t > TT - .1: sticker(c, "TWO-FACED MOON?!", W / 2, 1234, 120, t - TT + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
    tag(c, "Iapetus: NASA/JPL/Space Science Institute (Cassini)", t - .2, x=60)


def s9(c, t, d):   # M Meanwhile, Phobos? Still falling.
    TS = wi(9, 2, 1.44); background(c, t)
    mars(c, W / 2, 1650, 640); drop = 50 * ease((t - TS) / 1.0) if t > TS else 0
    phobos(c, PX, PY + drop, PW, rot=-.05, glow=.35); heart_eyes(c, PX - 20, PY - 20 + drop, 330, t); hearts_float(c, PX, PY - 100 + drop, t, n=8, spread=600, rise=380)
    if t > TS - .1: sticker(c, "STILL FALLING...", W / 2, 1234, 124, t - TS + .1, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: Saturn's two-faced moon", W / 2, 1200, 42, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .35), ("ding", .6), ("whoosh", a(0, 4)), ("ding", a(0, 6))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("ding", a(1, 1)), ("boom", a(1, 4))]
    ev += [("whoosh", s[2] + .2), ("tick", a(2, 3)), ("tick", a(2, 3, .35)), ("tick", a(2, 3, .7)), ("whoosh", a(2, 7)), ("tick", a(2, 9)), ("ding", a(2, 15))]
    ev += [("pop", s[3] + .1), ("pop", s[3] + .45), ("pop", s[3] + .8), ("trombone", a(3, 4))]
    ev += [("drill", a(4, 2)), ("crack", a(4, 8, -.15)), ("whoosh", a(4, 10, -.1)), ("tick", a(4, 11)), ("whoosh", a(4, 15, -.1)), ("boom", a(4, 15, .45)), ("whoosh", a(4, 18, -.1)), ("ding", a(4, 23))]
    ev += [("pop", s[5] + .1), ("ding", a(5, 4)), ("thunk", a(6, 4)), ("whoosh", s[7] + .05), ("trombone", a(7, 2, .3))]
    ev += [("ding", s[8] + .1), ("whoosh", a(8, 4, -.2)), ("ding", a(8, 5)), ("whoosh", s[9] + .05), ("thunk", a(9, 2)), ("pop", s[NSC] + .3)]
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
