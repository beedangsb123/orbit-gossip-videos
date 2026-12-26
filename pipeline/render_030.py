"""Orbit Gossip 030 — Space Scandals: "EYE EXAM" — Mimas, the moon with one giant eye.
Facts: NASA Science "Mimas" (mean diameter ~245 mi / 394 km; Herschel crater 80 mi / 130 km across, one third of the moon's diameter; walls ~3 mi high,
central peak 3.5 mi; "The impact that blasted this crater out of Mimas probably came close to breaking the moon apart"); Lainey et al., Nature, 7 Feb 2024
(Cassini orbit + libration data -> a young global ocean beneath 20-30 km / ~12-19 mi of ice). Teaser: NASA DART hit Dimorphos on purpose, 26 Sep 2022.
Images (public domain): mimas.png = PIA12570 (NASA/JPL-Caltech/Space Science Institute, Cassini, 2000 px, disc centre (996,996) r~790, Herschel
centre (1460,925) rx~220 ry~265); saturn.png = PIA12549 (Cassini); dimo.png = DART's last full view of Dimorphos (NASA/Johns Hopkins APL).
Eye overlays, glove, eye chart, cutaway, tears = drawn.
usage (work dir with meta.json + script_el.json): python render_030.py stills <prefix> t1 t2 ... | python render_030.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag, sweat
from render_027 import RED2
_img = R._img
CRED = "Cassini: NASA/JPL-Caltech/Space Science Institute (PIA12570)"
MC, MR = (996, 996), 790          # Mimas disc in mimas.png
HC, HRX, HRY = (1460, 925), 220, 265   # Herschel crater
ICE = hexc("DDF3FF"); OCEAN = hexc("1E6FD9"); CORE = hexc("8A6A4F"); GLOVE = hexc("E0303A")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def mimas(c, cx, cy, r, a=1.0, rot=0.0, bright=1.0):
    """REAL Cassini Mimas clipped to its disc; returns (img px -> screen) mapper"""
    k = r / MR
    if r < 6: return lambda px, py: (cx, cy)
    S = _img("mimas.png")
    c.save(); c.arc(cx, cy, r * 1.01, 0, 2 * math.pi); c.clip()
    c.translate(cx, cy); c.rotate(rot); c.scale(k, k); c.translate(-MC[0], -MC[1])
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a)
    c.restore()
    if bright > 1: c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(1, 1, 1, (bright - 1) * .25); c.paint(); c.restore()
    cs, sn = math.cos(rot), math.sin(rot)
    return lambda px, py: (cx + ((px - MC[0]) * cs - (py - MC[1]) * sn) * k, cy + ((px - MC[0]) * sn + (py - MC[1]) * cs) * k)


def crater_eye(c, m, k, look=(0.0, 0.0), lid=0.0, a=1.0, black=0.0, pupil=1.0, iris=True):
    """cartoon eye laid over the REAL Herschel crater (the crater stays visible as the iris)"""
    ex, ey = m(*HC); rx, ry = HRX * k, HRY * k
    if black > 0:   # bruise ring
        g = cairo.RadialGradient(ex, ey, rx * .9, ex, ey, rx * 1.7)
        g.add_color_stop_rgba(0, *hexc("2A0B3D"), .85 * black); g.add_color_stop_rgba(.6, *hexc("5B1A6E"), .55 * black); g.add_color_stop_rgba(1, *hexc("5B1A6E"), 0)
        c.set_source(g); c.save(); c.translate(ex, ey); c.scale(1, ry / rx); c.arc(0, 0, rx * 1.7, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(ex, ey); c.scale(1, ry / rx)
    if iris: c.set_source_rgba(*CYAN, .28 * a); c.arc(0, 0, rx * .95, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, .95 * a); c.set_line_width(rx * .09); c.arc(0, 0, rx * 1.0, 0, 2 * math.pi); c.stroke()
    px, py = look[0] * rx * .35, look[1] * rx * .3
    pr = rx * .36 * pupil
    c.set_source_rgba(*INK, .92 * a); c.arc(px, py, pr, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, .95 * a); c.arc(px - pr * .35, py - pr * .38, pr * .28, 0, 2 * math.pi); c.fill()
    if lid > 0:
        c.arc(0, 0, rx * 1.06, 0, 2 * math.pi); c.clip()
        c.set_source_rgba(*hexc("8D8A86"), a); c.rectangle(-rx * 1.2, -rx * 1.1, rx * 2.4, rx * 2.2 * lid); c.fill()
        c.set_source_rgba(*INK, a); c.set_line_width(rx * .06); c.move_to(-rx * 1.2, -rx * 1.1 + rx * 2.2 * lid); c.line_to(rx * 1.2, -rx * 1.1 + rx * 2.2 * lid); c.stroke()
    c.restore()
    return ex, ey, rx, ry


def blink(t, t0, dur=.22):
    u = (t - t0) / dur
    return 0.0 if u < 0 or u > 1 else math.sin(u * math.pi)


def glove(c, x, y, s, ang=0.0, a=1.0):
    """original cartoon boxing glove pointing right"""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgba(*hexc("F2F2F2"), a); rrect(c, -230, -70, 110, 140, 26); c.fill()
    c.set_source_rgba(*INK, a); c.set_line_width(8); rrect(c, -230, -70, 110, 140, 26); c.stroke()
    c.set_source_rgba(*GLOVE, a); c.save(); c.scale(1.15, 1); c.arc(0, 0, 120, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(*hexc("B01E2C"), a); c.save(); c.translate(-10, 70); c.scale(1.2, .5); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(*GLOVE, a); c.save(); c.translate(-30, 60); c.scale(1.1, .55); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(1, 1, 1, .35 * a); c.save(); c.translate(30, -55); c.scale(1.6, .6); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(*INK, a); c.set_line_width(8); c.save(); c.scale(1.15, 1); c.arc(0, 0, 120, 0, 2 * math.pi); c.restore(); c.stroke()
    c.restore()


def eye_chart(c, x, y, s, t, a=1.0, rows=("E", "M I", "M A S", "S T A R E")):
    """original optometrist eye chart"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, .35 * a); rrect(c, -205, -245, 420, 520, 18); c.fill()
    c.set_source_rgba(.97, .97, .95, a); rrect(c, -215, -255, 420, 520, 18); c.fill()
    c.set_source_rgba(*INK, a); c.set_line_width(6); rrect(c, -215, -255, 420, 520, 18); c.stroke()
    for j, row in enumerate(rows):
        sz = [130, 80, 60, 46][j]; yy = -150 + [0, 125, 215, 290][j]
        text(c, row, -5, yy + sz * .35, sz, col=INK if j < 3 else RED2, alpha=a)
    c.restore()


def tear(c, x, y, r, a=1.0):
    c.set_source_rgba(*hexc("8FE3FF"), a); c.move_to(x, y - r * 1.8); c.curve_to(x + r * .9, y - r * .5, x + r, y + r * .2, x, y + r)
    c.curve_to(x - r, y + r * .2, x - r * .9, y - r * .5, x, y - r * 1.8); c.fill()
    c.set_source_rgba(1, 1, 1, .7 * a); c.arc(x - r * .3, y - r * .1, r * .22, 0, 2 * math.pi); c.fill()


def cutaway(c, cx, cy, r, k, t, ocean_k=1.0):
    """drawn interior of Mimas (not to scale): rocky core, global ocean, ice shell; a quarter wedge is opened by k"""
    m = mimas(c, cx, cy, r)
    if k <= 0: return m
    a0, a1 = -math.pi / 2, -math.pi / 2 + math.pi / 2 * eout(min(1, k))
    c.save(); c.move_to(cx, cy); c.arc(cx, cy, r + 2, a0, a1); c.close_path(); c.clip()
    c.set_source_rgb(*ICE); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    oc = OCEAN; c.set_source_rgba(*oc, ocean_k); c.arc(cx, cy, r * .84, 0, 2 * math.pi); c.fill()
    for j in range(5):   # waves
        rr = r * (.66 + j * .035); c.set_source_rgba(1, 1, 1, .25 * ocean_k); c.set_line_width(4)
        c.arc(cx, cy, rr, a0 + .1 + .05 * math.sin(t * 3 + j), a0 + .5 + .05 * math.sin(t * 3 + j)); c.stroke()
    c.set_source_rgb(*CORE); c.arc(cx, cy, r * .55, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(*WHITE); c.set_line_width(6); c.move_to(cx, cy - r); c.line_to(cx, cy); c.line_to(cx + r * math.cos(a1), cy + r * math.sin(a1)); c.stroke()
    return m


def dizzy(c, x, y, rad, t, n=4):
    for j in range(n):
        a_ = t * 4 + j * 2 * math.pi / n; px, py = x + rad * math.cos(a_), y + rad * .35 * math.sin(a_)
        c.save(); c.translate(px, py); c.rotate(t * 5); c.set_source_rgb(*YELLOW); c.move_to(0, -26)
        for s_ in range(1, 10): rr = 26 if s_ % 2 == 0 else 11; c.line_to(rr * math.sin(s_ * math.pi / 5), -rr * math.cos(s_ * math.pi / 5))
        c.close_path(); c.fill(); c.restore()


HX, HY, HRR = W / 2 - 60, 760, 560   # hook disc (big; centred so Herschel sits mid-frame)


def hook(c, t, look=(-.2, .1), lid=0.0, eye_a=0.0, zoom=1.0):
    background(c, t)
    r = HRR * zoom * (1 + .012 * t)
    g = cairo.RadialGradient(HX, HY, r * .9, HX, HY, r * 1.25); g.add_color_stop_rgba(0, *CYAN, .25); g.add_color_stop_rgba(1, *CYAN, 0)
    c.set_source(g); c.arc(HX, HY, r * 1.25, 0, 2 * math.pi); c.fill()
    m = mimas(c, HX - (HC[0] - MC[0]) * (r / MR) * .35, HY, r, bright=1.15)
    if eye_a > 0: crater_eye(c, m, r / MR, look=look, lid=lid, a=eye_a)
    return m, r / MR


def s0(c, t, d):   # F Saturn has a moon that's basically one giant eye.
    TS = wi(0, 0, .13); TE = wi(0, 8, 3.33) - .15
    ea = ease((t - TE) / .2) if t > TE else 0.0
    m, k = hook(c, t, look=(-.3 + .3 * ease((t - TE - .2) / .3), .1), eye_a=ea)
    ex, ey = m(*HC)
    if t < TE: ring_pulse(c, ex, ey, HRX * k * 1.4, t % 1.3, col=YELLOW)
    if t > .2: chip(c, "REAL PHOTO: CASSINI", 250, 420, t - .2, size=40, bg=INK, fg=CYAN, edge=CYAN)
    if .35 < t < TE + .2:   # Saturn inset on "Saturn"
        S = _img("saturn.png"); q = back(min(1, (t - .35) / .3)); w_, h_ = 330 * q, 290 * q
        if w_ > 8:
            c.save(); rrect(c, 700, 380, w_, h_, 18); c.clip(); c.translate(700, 380); c.scale(w_ / 640, h_ / 560); c.translate(-180, -170)
            c.set_source_surface(S, 0, 0); c.paint(); c.restore()
            c.set_source_rgb(*YELLOW); c.set_line_width(5); rrect(c, 700, 380, w_, h_, 18); c.stroke()
            chip(c, "SATURN", 700 + w_ / 2, 380 + h_ + 30, t - .5, size=34, bg=INK, fg=WHITE, edge=YELLOW)
            if t > 1.0: arrow(c, 760, 760, ex + 40, ey - HRY * k * 1.1 + 40, col=YELLOW, w=12, k=(t - 1.0) / .4)
    if t > 1.7 and t < TE: chip(c, "ITS MOON...", W / 2 + 180, 1080, t - 1.7, size=44, bg=PINK, fg=WHITE, edge=YELLOW)
    sticker(c, "ONE GIANT EYE?!", W / 2, 1234, 120, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Great. Now space is staring at me.
    TN = wi(1, 1, 1.0) - .1; TS = wi(1, 4, 2.04) - .1
    zoom = 1.0 + .2 * eout((t - TN) / .8) if t > TN else 1.0
    look = (.0, .0) if t > TS else (.8 * math.sin(t * 3), .2)
    m, k = hook(c, t, look=look, eye_a=1.0, zoom=zoom, lid=blink(t, .5))
    if t > TS:   # pupil dilates + stare lines
        ex, ey = m(*HC); crater_eye(c, m, k, look=(0, 0), pupil=1 + .25 * ease((t - TS) / .3))
        for j in range(6):
            a_ = j * math.pi / 3 + .3; c.set_source_rgba(*YELLOW, .9); c.set_line_width(10)
            r0 = HRX * k * 1.25 + 10 * math.sin(t * 12); c.move_to(ex + r0 * math.cos(a_), ey + r0 * math.sin(a_)); c.line_to(ex + (r0 + 70) * math.cos(a_), ey + (r0 + 70) * math.sin(a_)); c.stroke()
    # reactor face, nervous
    c.set_source_rgba(*INK, .85); rrect(c, 60, 860, 300, 260, 40); c.fill()
    eyes(c, 210, 990, 210, .4 * math.sin(t * 6), 0, wide=1.0 if t > TS else .8, brow=.4); mouth(c, 210, 1000, 210, "flat" if t < TS else "zig", t)
    if t > TS: sweat(c, 320, 930, .8, t - TS)
    sticker(c, "IT'S STARING AT ME!" if t > TS else "GREAT.", W / 2, 1234, 110 if t > TS else 130, t - TS if t > TS else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, CRED, t, x=40)


def s2(c, t, d):   # F It's Mimas! That eye is a crater eighty miles wide. A third of the whole moon!
    TM = wi(2, 1, .35) - .1; TC = wi(2, 6, 2.23) - .1; TE = wi(2, 7, 2.79) - .1; TT = wi(2, 11, 4.63) - .15
    background(c, t, dim=.85)
    cx, cy, r = W / 2, 790, 450 * (1 + .01 * t)
    m = mimas(c, cx, cy, r, bright=1.1); k = r / MR
    chip(c, "MIMAS", W / 2, 400, t - TM, size=80, bg=INK, fg=YELLOW, edge=PINK)
    ex, ey = m(*HC); rx = HRX * k
    if TC < t < TT:   # crater width counter
        q = eout((t - TC) / .6); c.set_source_rgba(*YELLOW, 1); c.set_line_width(10)
        c.arc(ex, ey, rx * 1.05, 0, 2 * math.pi * q); c.stroke()
        if t > TE:
            q2 = eout((t - TE) / .7); c.set_line_width(12); c.set_source_rgb(*PINK)
            c.move_to(ex - rx, ey); c.line_to(ex - rx + 2 * rx * q2, ey); c.stroke()
            text(c, f"{int(80 * q2)} MILES", ex - 40, ey - HRY * k - 40, 70, col=WHITE, stroke=12)
        chip(c, "CRATER: HERSCHEL", 300, 1080, t - TC, size=40, bg=INK, fg=CYAN, edge=CYAN)
    if t > TT:   # thirds of the diameter
        q = eout((t - TT) / .5); y0 = cy + r + 40
        for j in range(3):
            x0 = cx - r + j * 2 * r / 3; c.set_source_rgba(*(PINK if j == 2 else WHITE), .95); c.set_line_width(14)
            c.move_to(x0 + 8, y0); c.line_to(x0 + (2 * r / 3 - 8) * q, y0); c.stroke()
        c.set_source_rgba(*PINK, .9); c.set_line_width(8)
        for j in (1, 2): xx = cx - r + j * 2 * r / 3; c.move_to(xx, cy - r * .9); c.line_to(xx, cy + r * .9); c.stroke()
        c.set_source_rgba(*PINK, .22); c.rectangle(cx + r / 3, cy - r, 2 * r / 3, 2 * r); c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.fill(); c.restore()
        burst(c, "1/3!", 870, 470, 110, t - TT - .2)
    if t < TC:   s = ("IT'S MIMAS!", PINK, WHITE, YELLOW, t + .1)
    elif t < TT: s = ("80 MILES WIDE!", YELLOW, INK, PINK, t - TE)
    else:        s = ("A THIRD OF THE MOON!", PINK, WHITE, YELLOW, t - TT)
    sticker(c, s[0], W / 2, 1234, 110, s[4], bg=s[1], fg=s[2], outline=s[3], ang=-.03)
    tag(c, "NASA: Herschel 80 mi (130 km) wide, 1/3 of Mimas · " + CRED, t, x=40)


def s3(c, t, d):   # M A third?! That's not a crater, that's a whole face.
    TN = wi(3, 3, 1.44) - .1; TF = wi(3, 8, 2.8) - .1
    background(c, t, dim=.8); deco(c, .05)
    eye_chart(c, 880, 600, .75, t, a=1.0 if t < TF else .5)
    cx, cy, r = 400, 780, 340; m = mimas(c, cx, cy, r, bright=1.1); k = r / MR
    ex, ey, rx, ry = crater_eye(c, m, k, look=(.6, -.2), lid=blink(t, .3))
    if TN < t < TF:
        c.set_source_rgb(*RED2); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); q = min(1, (t - TN) / .3)
        c.move_to(ex - rx, ey - ry); c.line_to(ex - rx + 2 * rx * q, ey - ry + 2 * ry * q); c.stroke()
        chip(c, "NOT A CRATER", cx, 1100, t - TN, size=44, bg=INK, fg=WHITE, edge=RED2)
    if t > TF:   # a whole face: second (drawn) eye + mouth on the moon
        q = back(min(1, (t - TF) / .3))
        c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
        c.set_source_rgba(1, 1, 1, .95); c.arc(cx - r * .45, ey, rx * .55 * q, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*INK); c.arc(cx - r * .4, ey - 4, rx * .25 * q, 0, 2 * math.pi); c.fill()
        c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(cx - r * .05, cy + r * .35, r * .3 * q, .3, math.pi - .3); c.stroke()
        c.restore()
    sticker(c, "IT'S A WHOLE FACE!" if t > TF else "A THIRD?!", W / 2, 1234, 112 if t > TF else 130, t - TF if t > TF else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, "Second eye + smile = drawn · " + CRED, t, x=40)


def s4(c, t, d):   # F The hit almost broke Mimas apart.
    TH = wi(4, 1, .42) - .1; TB = wi(4, 3, 1.18) - .1
    background(c, t, dim=.85)
    cx, cy, r = W / 2, 790, 440; sh = 0
    if t > TH: sh = 18 * math.exp(-(t - TH) * 3) * math.sin(t * 60)
    m = mimas(c, cx + sh, cy, r, bright=1.1); k = r / MR; ex, ey = m(*HC)
    if t < TH + .05:   # incoming impactor
        u = min(1, t / (TH + .05)); ix, iy = lerp(W + 80, ex, u), lerp(260, ey, u)
        for j in range(8): c.set_source_rgba(1, .6, .2, .5 * (1 - j / 8)); c.arc(ix + j * 26, iy - j * 11, 26 - j * 2, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*hexc("B9A58E")); c.arc(ix, iy, 30, 0, 2 * math.pi); c.fill()
    else:
        f = max(0, 1 - (t - TH) / .35); c.set_source_rgba(1, .95, .7, .9 * f); c.arc(ex + sh, ey, 60 + 500 * (1 - f), 0, 2 * math.pi); c.fill()
        burst(c, "BOOM!", 830, 450, 120, t - TH, bg=hexc("FF6A1A"), fg=WHITE)
    if t > TB:   # cracks spreading across the moon (drawn)
        q = eout((t - TB) / .5); rng = np.random.default_rng(7)
        c.save(); c.arc(cx + sh, cy, r, 0, 2 * math.pi); c.clip(); c.set_source_rgba(*hexc("FFF2B0"), .95); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(6):
            a_ = math.pi * (.75 + j * .1) + rng.normal(0, .05); x, y = ex + sh, ey; c.set_line_width(9); c.move_to(x, y)
            for s_ in range(int(7 * q) + 1): x += math.cos(a_) * 70 + rng.normal(0, 18); y += math.sin(a_) * 70 + rng.normal(0, 18); c.line_to(x, y)
            c.stroke()
        c.restore()
        stamp(c, "ALMOST!", 280, 1080, t - TB - .2, col=RED2, size=100)
    sticker(c, "ALMOST BROKE APART!" if t > TB else "THE HIT...", W / 2, 1234, 108 if t > TB else 130, t - TB if t > TB else t + .1, bg=RED2, fg=WHITE, outline=YELLOW, ang=-.04)
    tag(c, "NASA: the impact probably came close to breaking Mimas apart · impact + cracks drawn", t, x=40)


def s5(c, t, d):   # M So it took one punch and kept the black eye.
    TP = wi(5, 4, .98) - .15; TK = wi(5, 8, 2.14) - .15
    background(c, t, dim=.8); deco(c, .05)
    cx, cy, r = W / 2 + 60, 800, 430; sh = 14 * math.exp(-(t - TP) * 4) * math.sin(t * 55) if t > TP else 0
    m = mimas(c, cx + sh, cy, r, bright=1.1); k = r / MR
    crater_eye(c, m, k, look=(-.5, 0), lid=.35 if t > TP else 0, black=ease((t - TK) / .3) if t > TK else 0)
    gx = lerp(-120, cx - r - 40, eout(min(1, t / TP))) if t < TP + .15 else cx - r - 40 - 160 * eout((t - TP - .15) / .4)
    glove(c, gx, cy - 60, 1.0, a=1.0 if t < TP + .6 else max(0, 1 - (t - TP - .6) / .3))
    if t > TP: burst(c, "POW!", 300, 500, 110, t - TP)
    if t > TP + .3: dizzy(c, cx, cy - r - 30, 200, t)
    if t > TK: chip(c, "BLACK EYE", cx + 150, 1120, t - TK, size=48, bg=INK, fg=WHITE, edge=PINK)
    sticker(c, "KEPT THE BLACK EYE" if t > TK else "ONE PUNCH!", W / 2, 1234, 108 if t > TK else 130, t - TK if t > TK else t - TP, bg=PINK, ang=.03)
    tag(c, CRED + " · glove + bruise drawn", t, x=40)


def s6(c, t, d):   # F And in 2024, scientists found a hidden ocean under miles of ice!
    TY = wi(6, 2, .39) - .1; TO = wi(6, 7, 2.83) - .15; TI = wi(6, 10, 4.03) - .15
    background(c, t, dim=.85)
    cx, cy, r = W / 2, 800, 440
    m = cutaway(c, cx, cy, r, (t - TO) / .5, t)
    if t > TY and t < TO + .3: chip(c, "2024", 270, 430, t - TY, size=90, bg=PINK, fg=WHITE, edge=YELLOW)
    if t > .9 and t < TO: chip(c, "NATURE STUDY · CASSINI DATA", W / 2, 1110, t - .9, size=36, bg=INK, fg=CYAN, edge=CYAN)
    if t > TO:
        chip(c, "OCEAN", cx + r * .42, cy - r * .3, t - TO - .3, size=44, bg=OCEAN, fg=WHITE, edge=WHITE)
    if t > TI:
        chip(c, "ICE: ~12-19 MILES", cx + r * .2, cy - r - 60, t - TI, size=40, bg=INK, fg=ICE, edge=ICE)
    sticker(c, "HIDDEN OCEAN!" if t > TO else "SCIENTISTS FOUND...", W / 2, 1234, 120 if t > TO else 104, t - TO if t > TO else t - .1, bg=OCEAN if t > TO else PINK, fg=WHITE, outline=YELLOW, ang=-.03)
    tag(c, "Lainey et al., Nature 2024: young ocean 20-30 km under the ice · cutaway drawn, not to scale", t, x=40)


def s7(c, t, d):   # M So it's crying on the inside. Relatable.
    TC = wi(7, 2, .54) - .1; TR = wi(7, 6, 2.22) - .1
    background(c, t, dim=.8)
    cx, cy, r = W / 2, 790, 430
    m = cutaway(c, cx, cy, r, 1.0, t, ocean_k=1.0)
    k = r / MR; ex, ey, rx, ry = crater_eye(c, m, k, look=(0, .5), lid=.3)
    if t > TC:   # tears fall INTO the ocean (inside)
        for j in range(5):
            u = ((t - TC) * 1.1 + j * .2) % 1; tx = ex - rx * .3 + j * 14; ty = ey + ry * .7 + u * 260
            tear(c, tx - 60 * u, ty, 18, a=1 - u * .6)
    if t > TR:
        stamp(c, "RELATABLE.", W / 2 + 120, 470, t - TR, col=PINK, size=110)
    sticker(c, "RELATABLE." if t > TR else "CRYING ON THE INSIDE", W / 2, 1234, 120 if t > TR else 100, t - TR if t > TR else t - TC, bg=PINK, ang=.03)
    tag(c, CRED + " · tears + cutaway drawn", t, x=40)


def s8(c, t, d):   # F Follow Space Scandals! Tomorrow: the asteroid NASA punched on purpose.
    TT = wi(8, 3, 2.02) - .1; TP = wi(8, 7, 3.94) - .1; background(c, t)
    if t < TT:
        m = mimas(c, W / 2, 790, 300, bright=1.1); crater_eye(c, m, 300 / MR, look=(0, 0), lid=blink(t, .9))
        sticker(c, "FOLLOW", W / 2, 1150, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t, y=420, size=70)
    else:
        tt = t - TT; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        S = _img("dimo.png"); r = 330 * back(min(1, tt / .35)); kk = r / 470
        if r > 6:
            c.save(); c.arc(W / 2, 870, r, 0, 2 * math.pi); c.clip(); c.translate(W / 2, 870); c.scale(kk, kk); c.translate(-520, -520)
            c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
            c.set_source_rgb(*CYAN); c.set_line_width(6); c.arc(W / 2, 870, r, 0, 2 * math.pi); c.stroke()
        chip(c, "REAL PHOTO: NASA DART", 270, 580, tt - .1, size=38, bg=INK, fg=CYAN, edge=CYAN)
        if t > TP:
            gx = lerp(-150, W / 2 - 360, eout(min(1, (t - TP) / .25))); glove(c, gx, 900, .8)
            burst(c, "ON PURPOSE!", 820, 600, 120, t - TP - .15, size=40)
        sticker(c, "NASA PUNCHED IT?!" if t > TP else "AN ASTEROID...", W / 2, 1234, 112, t - TP if t > TP else tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Next: DART vs Dimorphos · Image: NASA/Johns Hopkins APL", tt, x=40)


def s9(c, t, d):   # M Meanwhile, Mimas? Still staring at you.
    TS = wi(9, 2, 1.7) - .1
    m, k = hook(c, t + 3, look=(0, 0) if t > TS else (-.6 + .6 * ease(t / TS), .1), eye_a=1.0, lid=blink(t, 1.0), zoom=1.0 + .15 * ease((t - TS) / 1.0))
    if t > TS: sticker(c, "STILL STARING AT YOU...", W / 2, 1234, 100, t - TS, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the asteroid NASA punched on purpose", W / 2, 1200, 38, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = ()
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .25), ("pop", .4), ("ding", .6), ("ding", a(0, 8, -.1)), ("bubble", a(0, 8, .3))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("whoosh", a(1, 1, -.1)), ("thunk", a(1, 4, -.1))]
    ev += [("ding", a(2, 1, -.1)), ("tick", a(2, 6)), ("tick", a(2, 7, .3)), ("ding", a(2, 9)), ("whoosh", a(2, 11, -.15)), ("ding", a(2, 11, .2))]
    ev += [("scratch", a(3, 3, -.1)), ("pop", a(3, 8, -.1))]
    ev += [("whoosh", s[4] + .05), ("boom", a(4, 1, -.1)), ("crack", a(4, 3, -.1))]
    ev += [("whoosh", s[5] + .1), ("thunk", a(5, 4, -.15)), ("boom", a(5, 4, -.12)), ("trombone", a(5, 8, -.1))]
    ev += [("ding", a(6, 2, -.1)), ("whoosh", a(6, 7, -.15)), ("splash", a(6, 8)), ("tick", a(6, 10, -.1))]
    ev += [("bubble", a(7, 2, -.1)), ("thunk", a(7, 6, -.1))]
    ev += [("pop", s[8] + .05), ("ding", a(8, 3)), ("whoosh", a(8, 7, -.15)), ("boom", a(8, 7, .05))]
    ev += [("whoosh", s[9] + .05), ("bubble", a(9, 2)), ("pop", s[NSC] + .3)]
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
