"""Orbit Gossip 020 — Space Scandals: "TODAY'S SPECIAL" (restaurant menu) — Pan, the moon shaped like ravioli.
Facts: NASA Science "Pan" (mean radius 8.8 mi -> ~17.6 mi across; Encke Gap 200 mi / 325 km wide); NASA/JPL PIA21436 caption (dense icy core, softer mantle of ring
material; after Pan cleared its gap, ring material "raining down" on the equator built the thin ridge); JPL 2007 release (Porter et al. 2007, Science).
Manhattan = 13.4 mi long. Teaser: STORM 58, three CANDIDATE exomoons (Webb, ApJ Letters, Dec 2026).
Images: PIA21436 Pan (NASA/JPL-Caltech/Space Science Institute), PIA08317 Pan in the Encke Gap (NASA/JPL/SSI), PIA11141 Saturn (NASA/JPL/SSI), iss035e008051 New York (NASA).
Helpers are imported from render_019.py (shared library); work-dir images: pan_a/pan_w(arm tint)/gap/saturn/nyc .png (see prep notes in LOG 020).
usage (work dir with meta.json): python render_020.py stills <prefix> t1 t2 ... | python render_020.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
_img = R._img
CRED = "Image: NASA/JPL-Caltech/Space Science Institute (Cassini)"
SAUCE = hexc("D8402A"); CHEESE = hexc("FFE9A0"); BASIL = hexc("3FA34D"); CLOTH = hexc("E23B4E"); ICEW = hexc("E9F4FF"); DOUGH = hexc("E9CFA0")
PX, PY = W / 2, 760


def pan(c, x, y, w, rot=0.0, warm=0.0, sx=1.0, sy=1.0, glow=.3):
    """REAL Cassini Pan (PIA21436); warm 0..1 = pasta tint"""
    if w <= 4: return
    if glow:
        g = cairo.RadialGradient(x, y, w * .25, x, y, w * .75); g.add_color_stop_rgba(0, *YELLOW, glow); g.add_color_stop_rgba(1, *YELLOW, 0)
        c.set_source(g); c.arc(x, y, w * .75, 0, 2 * math.pi); c.fill()
    for nm, a in (("pan_a.png", 1), ("pan_w.png", warm)):
        if a <= 0: continue
        S = _img(nm); k = w / S.get_width(); c.save(); c.translate(x, y); c.rotate(rot); c.scale(k * sx, k * sy); c.translate(-S.get_width() / 2, -S.get_height() / 2)
        c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def dish(c, x, y, r, k=1.0, sauce=1.0):
    """plate with tomato sauce, seen at an angle"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(e, .42 * e)
    c.set_source_rgba(0, 0, 0, .4); c.arc(0, 50, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(.97, .97, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hexc("C7CCDA")); c.set_line_width(10); c.arc(0, 0, r * .8, 0, 2 * math.pi); c.stroke()
    if sauce > 0:
        c.set_source_rgba(*SAUCE, sauce)
        for j in range(73):
            an = j * math.pi / 36; rr = r * (.72 + .035 * math.sin(an * 7) + .03 * math.sin(an * 4 + 1))
            (c.move_to if j == 0 else c.line_to)(rr * math.cos(an), rr * math.sin(an))
        c.fill()
    c.restore()


def basil(c, x, y, s, ang, k=1.0):
    if k <= 0: return
    e = back(min(1, k)) * s; c.save(); c.translate(x, y); c.rotate(ang); c.scale(e, e)
    for a_, q in ((-.7, 1), (.7, 1), (0, 1.2)):
        c.save(); c.rotate(a_); c.scale(q, q); c.move_to(0, 0); c.curve_to(-60, -50, -45, -130, 0, -160); c.curve_to(45, -130, 60, -50, 0, 0)
        c.set_source_rgb(*BASIL); c.fill_preserve(); c.set_source_rgb(*hexc("1F6B30")); c.set_line_width(5); c.stroke(); c.move_to(0, -10); c.line_to(0, -125); c.stroke(); c.restore()
    c.restore()


def shaker(c, x, y, s, t, ang=2.5):
    """parmesan shaker, tipped over"""
    c.save(); c.translate(x, y + 16 * math.sin(t * 24)); c.rotate(ang); c.scale(s, s)
    c.set_source_rgb(*hexc("2FA35A")); rrect(c, -95, -190, 190, 90, 22); c.fill()
    c.set_source_rgb(*INK)
    for dx in (-50, -17, 17, 50): c.arc(dx, -188, 8, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*CHEESE); rrect(c, -105, -110, 210, 330, 30); c.fill()
    c.set_source_rgb(*RED); c.rectangle(-105, -20, 210, 130); c.fill()
    c.save(); c.translate(0, 45); c.rotate(math.pi if abs(ang) > 1.57 else 0); text(c, "PARM", 0, 22, 62, col=WHITE); c.restore()
    c.restore()


def crumbs(c, x, y, w, h, t, n=60, col=CHEESE, seed=2, size=11, speed=1.4):
    rg = np.random.default_rng(seed)
    for j in range(n):
        q = (t * speed * (.7 + .6 * rg.random()) + rg.random()) % 1; px = x + (rg.random() - .5) * w * (.35 + .65 * q); sz = size * (.5 + rg.random())
        c.save(); c.translate(px, y + h * q * q); c.rotate(t * 5 + j); c.set_source_rgba(*col, 1 - .35 * q); c.rectangle(-sz / 2, -sz / 4, sz * 1.5, sz * .75); c.fill(); c.restore()


def cloth(c, y=1150):
    """checked trattoria tablecloth along the bottom"""
    c.save(); c.rectangle(0, y, W, H - y); c.clip()
    c.set_source_rgb(*hexc("FFF3F0")); c.paint()
    for j in range(-1, 13):
        c.set_source_rgba(*CLOTH, .5); x0 = W / 2 + (j - 5.5) * 110; x1 = W / 2 + (j - 5.5) * 260
        if j % 2 == 0: c.move_to(x0, y); c.line_to(x0 + 110, y); c.line_to(x1 + 260, H); c.line_to(x1, H); c.close_path(); c.fill()
    yy = y; hh = 44; k = 0
    while yy < H:
        if k % 2 == 0: c.set_source_rgba(*CLOTH, .5); c.rectangle(0, yy, W, hh); c.fill()
        yy += hh; hh *= 1.22; k += 1
    g = cairo.LinearGradient(0, y, 0, H); g.add_color_stop_rgba(0, *SPACE, .25); g.add_color_stop_rgba(1, *SPACE, .6); c.set_source(g); c.paint()
    c.restore()


def satrn(c, x, y, r, ang=-.12):
    S = _img("saturn.png"); k = r / 322.6
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k); c.translate(-971.9, -471.6); c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()


def iceball(c, x, y, r, t=0, mantle=0.0):
    g = cairo.RadialGradient(x - r * .35, y - r * .35, r * .1, x, y, r); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(.6, *hexc("BFE3FF")); g.add_color_stop_rgb(1, *hexc("5C8FC4"))
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, .7); c.set_line_width(r * .05); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx, dy, l in ((-.4, .1, .3), (.1, -.4, .25), (.2, .35, .35)): c.move_to(x + dx * r, y + dy * r); c.line_to(x + (dx + l) * r, y + (dy + l * .5) * r); c.stroke()


def bracket(c, x0, y0, x1, y1, k, col=YELLOW, w=12, cap=30):
    if k <= 0: return
    e = eout(min(1, k)); xe, ye = lerp(x0, x1, e), lerp(y0, y1, e); an = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    for lw, cc in ((w + 10, INK), (w, col)):
        c.set_source_rgb(*cc); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(x0, y0); c.line_to(xe, ye); c.stroke()
        for px, py in ((x0, y0), (xe, ye)): c.move_to(px - cap * math.cos(an), py - cap * math.sin(an)); c.line_to(px + cap * math.cos(an), py + cap * math.sin(an)); c.stroke()


def frypan(c, x, y, s, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgb(*hexc("3A3F4E")); rrect(c, 300, -28, 360, 56, 28); c.fill(); c.set_source_rgb(*PINK); rrect(c, 450, -32, 220, 64, 32); c.fill()
    c.save(); c.scale(1, .34); c.set_source_rgb(*hexc("2A2E3A")); c.arc(0, 60, 350, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*hexc("555C70")); c.arc(0, 0, 350, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*hexc("1E212B")); c.arc(0, 8, 310, 0, 2 * math.pi); c.fill(); c.restore(); c.restore()


def menu_card(c, t, x=W / 2, y=800, ticks=0):
    if t <= 0: return
    k = back(min(1, t / .28)); c.save(); c.translate(x, y); c.rotate(-.03); c.scale(k, k)
    c.set_source_rgba(0, 0, 0, .45); rrect(c, -396, -390, 820, 830, 20); c.fill(); c.set_source_rgb(*hexc("FFF9EC")); rrect(c, -410, -410, 820, 830, 20); c.fill()
    c.set_source_rgb(*SAUCE); rrect(c, -410, -410, 820, 150, 20); c.fill(); c.rectangle(-410, -300, 820, 40); c.fill()
    text(c, "MOON RAVIOLI", 0, -308, 88, col=WHITE); text(c, "SERVES: 1 PLANET", 0, -195, 46, col=SAUCE)
    for j, s in enumerate(("1 BALL OF ICE", "SATURN'S RINGS", "LOTS OF CRUMBS")):
        yy = -80 + j * 150; a = ease((t - .15 - j * .13) / .15)
        c.set_source_rgba(*SAUCE, a); c.arc(-320, yy, 34, 0, 2 * math.pi); c.fill(); text(c, str(j + 1), -320, yy + 17, 48, col=WHITE, alpha=a); text(c, s, -260, yy + 22, 64, col=INK, align="left", alpha=a)
    c.restore()


def s0(c, t, d):   # F This is a real moon, and it's shaped like ravioli.
    TR = wt(0, "real", .77); TS = wt(0, "shaped", 2.17); TV = wt(0, "ravioli", 2.61)
    background(c, t); z = 1 + .03 * t
    q = ease((t - TS + .1) / .4)
    if q > 0: cloth(c, lerp(H, 1060, q)); dish(c, W / 2, lerp(2200, 1010, q), 520)
    by = -14 * abs(math.sin((t - .55) * 9)) * math.exp(-(t - .55) * 4) if t > .55 else 0
    pan(c, PX, PY + by - 40 * q, 985 * z * lerp(1, .84, q), rot=.03 * math.sin(t * 1.6), warm=q * .9)
    if t < .9: ring_pulse(c, PX, PY, 470, t, a=.8)
    if .42 < t < TS + .1:     # fork pokes the moon (first change <0.6 s)
        e = eout(min(1, (t - .42) / .16)); fork(c, lerp(1250, 935, e), lerp(150, 420, e), 1.05, math.pi + .62 + .02 * math.sin(t * 9))
    if t > TV - .1: basil(c, 600, 640, 1.0, .25, (t - TV + .1) / .25); sparkle(c, 250, 480, 60, t); sparkle(c, 850, 520, 50, t, ph=1)
    if t < TV - .1: sticker(c, "RAVIOLI MOON?!", W / 2, 1245, 122, t + .5, bg=PINK, ang=-.04)
    else: sticker(c, "TODAY'S SPECIAL", W / 2, 1245, 112, t - TV + .1, bg=SAUCE, fg=WHITE, ang=.03)
    if TR - .05 < t < TS: chip(c, "REAL PHOTO", 290, 455, t - TR + .05, bg=INK, fg=CYAN, size=60, edge=CYAN)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED + " · table drawn", t - .4, y=1362, x=70)


def s1(c, t, d):   # M Somebody pass the parmesan!
    TP = wt(1, "parmesan!", .91); background(c, t); cloth(c, 1060); dish(c, W / 2, 1030, 520)
    pan(c, W / 2, 800, 780, rot=.03 * math.sin(t * 8), warm=.9)
    e = eout(min(1, (t - .1) / .4)); shx, shy = lerp(1300, 720, e), lerp(200, 470, e)
    if t > .4: crumbs(c, shx - 120, shy + 110, 560, 420, t, n=90, size=20)
    shaker(c, shx, shy, 1.0, t if t > .4 else 0, ang=-2.5)
    if t > TP - .1: sticker(c, "PARMESAN!!", W / 2, 1245, 130, t - TP + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.05)
    tag(c, CRED + " · cheese drawn", t - .2, y=1362, x=70)


def s2(c, t, d):   # F Its name is Pan. Yes, like the thing you cook in.
    TN = wt(2, "pan.", .99); TL = wt(2, "like", 2.39) - .1; TC = wt(2, "cook", 3.11); background(c, t)
    if t < TL:
        pan(c, W / 2, 660, 800 + 20 * t, rot=.03 * math.sin(t * 2))
        c.save(); c.translate(W / 2, 1060); c.rotate(-.04); k = back(min(1, t / .25)); c.scale(k, k)
        c.set_source_rgba(0, 0, 0, .45); rrect(c, -360, -150, 740, 330, 34); c.fill(); c.set_source_rgb(*RED); rrect(c, -370, -165, 740, 330, 34); c.fill(); c.set_source_rgb(1, 1, 1); rrect(c, -350, -50, 700, 190, 14); c.fill()
        text(c, "HELLO, MY NAME IS", 0, -80, 58, col=WHITE)
        if t > TN - .05: e = back(min(1, (t - TN + .05) / .2)); text(c, "PAN", 0, 105, 170 * max(.05, e), col=INK)
        c.restore()
        if t > wt(2, "yes", 1.79) - .05: burst(c, "YES,\nREALLY", 850, 420, 140, t - wt(2, "yes", 1.79) + .05)
    else:
        tt = t - TL; q = (tt * 1.25) % 1; h = 4 * q * (1 - q)
        for j in range(5):
            f = .8 + .25 * math.sin(t * 17 + j * 2); flame(c, 270 + j * 105, 1225, 1.1 * f, t + j)
        frypan(c, 480, 1080, 1.0, .05 * math.sin(tt * 7.8))
        pan(c, 480, 985 - 430 * h, 520, rot=2 * math.pi * q, warm=.9)
        sticker(c, "LIKE A FRYING PAN", W / 2, 350, 92, tt, bg=INK, fg=YELLOW, outline=PINK, ang=-.03)
    tag(c, CRED + (" · kitchen drawn" if t > TL else ""), t - .2, y=1362, x=70)


def s3(c, t, d):   # F And this ravioli is longer than Manhattan. Seventeen miles wide!
    TL = wt(3, "longer", 1.37); TM = wt(3, "manhattan", 1.97); TS = wt(3, "seventeen", 2.97); TW = wt(3, "wide", 4.17); background(c, t)
    k = .62; x0, y0, w, h = 40, 520, 1000, 680; S = _img("nyc.png"); nx, ny = 800, 580    # native point at the panel centre
    cx, cy = x0 + w / 2, y0 + h / 2
    c.save(); rrect(c, x0, y0, w, h, 30); c.clip(); c.translate(cx, cy); c.scale(k, k); c.translate(-nx, -ny); c.set_source_surface(S, 0, 0); c.paint(); c.restore()
    c.set_source_rgba(*SPACE, .25); rrect(c, x0, y0, w, h, 30); c.fill(); c.set_source_rgb(*CYAN); c.set_line_width(6); rrect(c, x0, y0, w, h, 30); c.stroke()
    f = lambda px, py: (cx + (px - nx) * k, cy + (py - ny) * k)
    n0, n1 = f(189, 652), f(1048, 732)
    pw = 64 * 17.6 * k; e = eout(min(1, t / .5)); py_ = 555 + 8 * math.sin(t * 2)
    pan(c, lerp(1600, n0[0] + pw / 2 + 4, e), py_, pw, warm=.9, rot=lerp(1.5, 0, e), glow=.15)
    if t > TM - .25:
        bracket(c, n0[0], n0[1] + 45, n1[0], n1[1] + 45, (t - TM + .25) / .4, col=CYAN)
        chip(c, "MANHATTAN: 13 MILES", 430, 1085, t - TM, bg=INK, fg=CYAN, size=58, edge=CYAN)
    if t > TS - .1:
        bracket(c, n0[0] + 4, 852, n0[0] + 4 + pw, 852, (t - TS + .1) / .7)
        sticker(c, f"{counter(t - TS + .1, 0, 17, .9)} MILES WIDE", W / 2, 1255, 108, t - TS + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.02)
    elif t > TL - .1: sticker(c, "LONGER THAN...", W / 2, 1255, 104, t - TL + .1, bg=PINK, ang=.02)
    else: chip(c, "NEW YORK, FROM SPACE", W / 2, 1255, t + .1, bg=INK, fg=YELLOW, size=56)
    tag(c, "Size: NASA Science (avg 17.6 mi) · Photos: NASA, JPL-Caltech/SSI · rough scale", t - .2, y=1362, x=50)


def s4(c, t, d):   # M And I'd still order seconds!
    TS = wt(4, "order", 1.0); background(c, t); cloth(c, 1000)
    q = eout(min(1, t / .25)); dish(c, 330, 1010, 310); pan(c, 330, 890, 470, warm=.9, rot=.04 * math.sin(t * 9))
    if t > TS - .15:
        e = back(min(1, (t - TS + .15) / .25)); dish(c, 760, 1150, 310 * max(.05, e)); pan(c, 760, 1030 - 160 * (1 - min(1, (t - TS + .15) / .25)), 470, warm=.9, rot=-.1 + .04 * math.sin(t * 11))
    c.save(); c.translate(W / 2, 520); c.rotate(.03 + .01 * math.sin(t * 8)); k = back(min(1, (t + .1) / .25)); c.scale(k, k)     # order ticket
    c.set_source_rgba(0, 0, 0, .4); c.rectangle(-290, -190, 600, 380); c.fill(); c.set_source_rgb(*hexc("FFF9EC")); c.rectangle(-300, -200, 600, 380); c.fill()
    text(c, "ORDER #020", 0, -120, 58, col=SAUCE); c.set_source_rgb(*INK); c.set_line_width(4); c.set_dash([14, 10]); c.move_to(-260, -90); c.line_to(260, -90); c.stroke(); c.set_dash([])
    text(c, "RAVIOLI MOON", 0, -10, 70, col=INK); text(c, "x1" if t < TS - .05 else "x2", 0, 130, 130 * (1 + .25 * max(0, 1 - abs(t - TS) / .2)), col=PINK if t > TS - .05 else INK); c.restore()
    tag(c, CRED + " · table drawn", t - .2, y=1362, x=70)


def s5(c, t, d):   # F The recipe? Take a ball of ice, park it in Saturn's rings, and let the crumbs rain down around its waist.
    TB = wt(5, "take", 1.2) - .1; TP = wt(5, "park", 2.5) - .1; TL = wt(5, "let", 4.2) - .1; TA = wt(5, "around", 5.9); TWA = wt(5, "waist", 6.35) - .1
    background(c, t); src = "NASA/JPL (PIA21436) · animation"
    if t < TB: cloth(c, 1150); menu_card(c, t + .05, y=800); src = "How Pan formed: " + src
    elif t < TP:
        tt = t - TB; q = min(1, tt / .35); y = lerp(380, 800, q * q) - (90 * abs(math.sin((tt - .35) * 8)) * math.exp(-(tt - .35) * 4) if tt > .35 else 0)
        cloth(c, 1060); c.save(); c.translate(W / 2, 1040); c.scale(1, .3); c.set_source_rgb(*DOUGH); c.arc(0, 0, 430, 0, 2 * math.pi); c.fill(); c.restore()
        iceball(c, W / 2, y, 215, t); sticker(c, "1 BALL OF ICE", W / 2, 350, 108, tt, bg=CYAN, fg=INK, outline=WHITE, ang=-.03); sparkle(c, 380, 640, 70, t); sparkle(c, 720, 560, 55, t, ph=1)
        chip(c, "STEP 1", W / 2, 1215, tt, size=60)
    elif t < TL:
        tt = t - TP; z = 1 + .05 * tt; satrn(c, W / 2, 800, 195 * z)
        e = ease(tt / .7); bx, by = lerp(1150, 790, e), lerp(520, 762, e) - 120 * math.sin(e * math.pi)
        iceball(c, bx, by, lerp(95, 34, e)); ring_marker(c, bx, by, tt - .7, col=YELLOW, r=60) if tt > .7 else None
        sticker(c, "PARK IN THE RINGS", W / 2, 350, 100, tt, bg=YELLOW, fg=INK, outline=PINK, ang=.03); chip(c, "STEP 2", W / 2, 1215, tt, size=60)
        if tt > .7: text(c, "P", bx, by - 85, 90, col=CYAN, stroke=12); 
        src = "Saturn: NASA/JPL/Space Science Institute · ice ball drawn, not to scale"
    elif t < TWA:
        tt = t - TL; g = ease((t - TL - .35) / (TWA - TL - .5)); x, y, r = W / 2, 800, 250
        rg = np.random.default_rng(4)
        c.set_source_rgba(*DOUGH, .18); c.rectangle(0, y - 26, W, 52); c.fill()
        for back_ in (1, 0):
            if not back_:
                iceball(c, x, y, r)
                if g > 0:     # the ridge grows round the waist
                    c.save(); c.translate(x, y + 12); c.scale(1, .17); c.arc(0, 0, r + 190 * g, 0, math.pi); c.arc_negative(0, -60, r * .985, math.pi, 0); c.close_path(); c.restore()
                    gr = cairo.LinearGradient(0, y - 30, 0, y + 90); gr.add_color_stop_rgb(0, *hexc("FFF1CF")); gr.add_color_stop_rgb(1, *hexc("B98E50")); c.set_source(gr); c.fill()
            elif g > 0:
                c.save(); c.translate(x, y + 2); c.scale(1, .17); c.arc(0, 0, r + 190 * g, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*hexc("C9A163")); c.fill()
            for j in range(70):
                s_ = 1 if j % 2 else -1; q = (tt * (.7 + .5 * rg.random()) + rg.random()) % 1; px = x + s_ * lerp(620, r + 150 * g, q); pz = y + (rg.random() - .5) * lerp(60, 30, q)
                c.set_source_rgba(*(CHEESE if j % 3 else ICEW), .95); sz = 7 + 9 * rg.random(); c.rectangle(px, pz, sz * 1.5, sz); c.fill()
        sticker(c, "LET IT RAIN CRUMBS", W / 2, 350, 94, tt, bg=PINK, ang=-.03); chip(c, "STEP 3", W / 2, 1215, tt, size=60)
        if t > TA - .1:
            for s_ in (-1, 1): arrow(c, x + s_ * 400, 1010, x + s_ * 330, 875, col=CYAN, w=16, k=eout(min(1, (t - TA + .1) / .25)))
    else:
        tt = t - TWA; cloth(c, 1060); dish(c, W / 2, 1010, 520); pan(c, W / 2, 775, 800 * (1.15 - .15 * eout(min(1, tt / .2))), warm=.9)
        sticker(c, "DING! DOUGH BELT", W / 2, 350, 104, tt, bg=SAUCE, fg=WHITE, ang=.03)
        for (ax, ay, bx, by) in ((250, 1190, 330, 1010), (930, 560, 900, 700)): arrow(c, ax, ay, bx, by, col=CYAN, w=18, k=eout(min(1, tt / .2)))
        src = CRED
    tag(c, src, t - .2, y=1362, x=60)


def s6(c, t, d):   # M So Saturn's rings are just parmesan?!
    TS = wt(6, "saturn", .6); TP = wt(6, "just", 1.66); background(c, t); cloth(c, 1100)
    if t < TP - .1:
        dish(c, W / 2, 1060, 480); satrn(c, W / 2, 800 + 8 * math.sin(t * 3), 180 + 14 * t, ang=-.12 + .04 * math.sin(t * 5))
        sticker(c, "SO THE RINGS ARE...", W / 2, 370, 92, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=-.03)
    else:
        tt = t - TP + .1; crumbs(c, W / 2, 560, 900, 560, t, n=130, size=24); dish(c, W / 2, 1130, 480, sauce=0); satrn(c, W / 2, 850, 200, ang=-.12 + .05 * math.sin(t * 14))
        crumbs(c, W / 2, 900, 700, 260, t + 3, n=60, size=20, seed=8)
        shaker(c, lerp(1300, 760, eout(min(1, tt / .2))), 520, .95, t, ang=-2.5)
        sticker(c, "JUST PARMESAN?!", W / 2, 1235, 112, t - wt(6, "parmesan", 1.89) + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.04)
    tag(c, "Saturn: NASA/JPL/Space Science Institute · joke: rings are mostly water ice", t - .2, y=1362, x=60)


def s7(c, t, d):   # F And Pan licked its plate clean. It left a gap two hundred miles wide!
    TL = wt(7, "licked", .8); TC = wt(7, "clean", 1.6); TG = wt(7, "it", 2.4) - .1 if "it" else 2.3
    TG = next((w[1] for w in META[7]["words"] if w[0] == "It"), 2.43) - .1; TA = wt(7, "gap", 2.99); TT = wt(7, "two", 3.2); TW = wt(7, "wide", 4.2); background(c, t)
    if t < TG:
        cloth(c, 1060); q = min(1, max(0, (t - TL + .1) / .7)); dish(c, W / 2, 1060, 480, sauce=1 - ease(q))
        x = W / 2 + 190 * math.sin(q * 2 * math.pi); y = 780 + 8 * math.sin(t * 9); pan(c, x, y, 560, warm=.9, rot=.12 * math.sin(q * 6.3))
        if q > 0:   # tongue + eyes
            c.set_source_rgb(*PINK); ln = 130 + 35 * math.sin(t * 22); rrect(c, x - 45, y + 120, 110, ln, 52); c.fill(); c.set_source_rgba(.6, 0, .25, .6); c.set_line_width(6); c.move_to(x + 10, y + 125); c.line_to(x + 10, y + 70 + ln); c.stroke()
        for s_ in (-1, 1):
            c.set_source_rgb(1, 1, 1); c.arc(x + 10 + s_ * 75, y - 20, 48, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*INK); c.arc(x + 10 + s_ * 75, y + 2, 24, 0, 2 * math.pi); c.fill()
        if t > TC - .1: stamp(c, "LICKED CLEAN", W / 2, 420, t - TC + .1, col=YELLOW, size=110, ang=-.08); sparkle(c, 250, 1080, 70, t); sparkle(c, 840, 1050, 60, t, ph=1)
        else: sticker(c, "PAN ATE...", W / 2, 370, 104, t + .05, bg=PINK, ang=-.03)
        tag(c, CRED + " · face drawn", t - .2, y=1362, x=70)
    else:
        tt = t - TG; S = _img("gap.png"); z = lerp(1.15, .78, eout(min(1, tt / 1.2))); x0, y0, w, h = 40, 430, 1000, 870; cx, cy = x0 + w / 2, y0 + h / 2; mx, my = 986, 880
        c.save(); rrect(c, x0, y0, w, h, 30); c.clip(); c.translate(cx, cy); c.scale(z, z); c.translate(-1000, -my - 40); c.set_source_surface(S, 0, 0); c.paint(); c.restore()
        c.set_source_rgb(*YELLOW); c.set_line_width(6); rrect(c, x0, y0, w, h, 30); c.stroke()
        f = lambda px, py: (cx + (px - 1000) * z, cy + (py - my - 40) * z)
        px, py = f(mx, my); c.set_source_rgb(*PINK); c.set_line_width(8); c.arc(px, py, 34 + 5 * math.sin(t * 9), 0, 2 * math.pi); c.stroke(); chip(c, "PAN", px + 0, py - 100, tt - .15, size=50)
        if t > TA - .1: a0, a1 = f(*R020_GAP[0]), f(*R020_GAP[1]); bracket(c, *a0, *a1, (t - TA + .1) / .3, w=14, cap=34)
        if t > TT - .1: sticker(c, f"{counter(t - TT + .1, 0, 200, .7)} MILES WIDE", W / 2, 345, 112, t - TT + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.02)
        else: sticker(c, "THE GAP IT LEFT", W / 2, 345, 104, tt, bg=PINK, ang=.02)
        if t > TW - .35: chip(c, "≈ NEW YORK TO D.C.", W / 2, 1215, t - TW + .35, bg=INK, fg=CYAN, size=62, edge=CYAN)
        tag(c, "Real photo: NASA/JPL/Space Science Institute · Encke Gap: NASA Science", tt, y=1362, x=60)


def baby(c, x, y, r, t, col, k=1.0, ph=0.0):
    """cartoon baby moon with a pacifier"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y + 10 * math.sin(t * 5 + ph)); c.rotate(.12 * math.sin(t * 4 + ph)); c.scale(e, e)
    g = cairo.RadialGradient(-r * .35, -r * .35, r * .1, 0, 0, r); g.add_color_stop_rgb(0, *lerpc(col, WHITE, .5)); g.add_color_stop_rgb(1, *lerpc(col, INK, .3)); c.set_source(g); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*INK, .18)
    for dx, dy, q in ((-.5, -.5, .14), (.55, -.35, .18), (.45, .6, .12)): c.arc(dx * r, dy * r, q * r, 0, 2 * math.pi); c.fill()
    for s_ in (-1, 1):
        c.set_source_rgb(1, 1, 1); c.arc(s_ * r * .33, -r * .12, r * .2, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*INK); c.arc(s_ * r * .33, -r * .08, r * .11, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*PINK); c.save(); c.translate(0, r * .42); c.scale(1, .65); c.arc(0, 0, r * .3, 0, 2 * math.pi); c.fill(); c.restore(); c.set_source_rgb(*YELLOW); c.set_line_width(r * .08); c.arc(0, r * .55, r * .16, 0, 2 * math.pi); c.stroke(); c.restore()


def s8(c, t, d):   # M Tomorrow on Space Scandals: a planet hiding three baby moons?!
    TP = wt(8, "planet", 1.98); TH = wt(8, "hiding", 2.38); T3 = wt(8, "three", 2.86); TM = wt(8, "moons", 3.66); background(c, t)
    sticker(c, "TOMORROW", W / 2, 340, 110, t + .1, bg=PINK, ang=-.05); series_banner(c, t - .4, y=480, size=60)
    if t > .3:
        tt = t - .3; r = 235 * back(min(1, tt / .3)); x, y = W / 2, 810
        g = cairo.RadialGradient(x - r * .3, y - r * .4, r * .1, x, y, max(1, r)); g.add_color_stop_rgb(0, *hexc("FFB36B")); g.add_color_stop_rgb(.6, *hexc("C2448F")); g.add_color_stop_rgb(1, *hexc("3B1C7A")); c.set_source(g); c.arc(x, y, max(1, r), 0, 2 * math.pi); c.fill()
        c.save(); c.arc(x, y, max(1, r), 0, 2 * math.pi); c.clip(); c.set_source_rgba(1, .85, .7, .25); c.set_line_width(24)
        for j in (-120, -30, 70, 150): c.move_to(x - 260, y + j); c.curve_to(x - 90, y + j - 26, x + 90, y + j + 26, x + 260, y + j); c.stroke()
        c.restore()
        lx = 12 * math.sin(t * 6)
        for s_ in (-1, 1):
            c.set_source_rgb(1, 1, 1); c.arc(x + s_ * 80, y - 40, 50, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*INK); c.arc(x + s_ * 80 + lx, y - 36, 25, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(x, y + 120, 34, math.pi + .4, -.4); c.stroke()
        for j, (bx, by, cc) in enumerate(((215, 1010, "9DE6FF"), (540, 1090, "FFE14D"), (865, 1010, "B9F2A0"))):
            baby(c, bx, by, 98, t, hexc(cc), (t - T3 - j * .18 + .1) / .22, ph=j * 2)
        if TH - .1 < t < T3 - .1: chip(c, "HIDING SOMETHING...", W / 2, 1150, t - TH + .1, size=58)
        if t > TM - .15: sticker(c, "3 BABY MOONS?!", W / 2, 1282, 96, t - TM + .15, bg=INK, fg=YELLOW, outline=PINK, ang=-.03)
        tag(c, "Moon candidates seen by NASA's Webb telescope · drawn", tt - .2, y=1372, x=70)


def s9(c, t, d):   # F Meanwhile, Pan? Still al dente.
    TP = wt(9, "pan", .95); TS = wt(9, "still", 1.83); background(c, t); hit = t - TS
    pan(c, PX, PY - (18 * abs(math.sin(hit * 14)) * math.exp(-hit * 5) if hit > 0 else 0), 985, rot=.03 * math.sin(t * 1.6 + .5), warm=max(0, .9 * (1 - max(0, t - TS) / .6)))
    q = min(1, max(0, (t - TS + .25) / .25)); e = q * q if hit < 0 else 1 - .35 * eout(min(1, hit / .3))
    if t > .3: fork(c, lerp(1080, 935, e), lerp(230, 420, e), 1.05, math.pi + .62)
    pow_(c, "CLINK!", 790, 560, 130, hit)
    if t < TS - .1: sticker(c, "MEANWHILE...", W / 2, 1245, 104, t + .05, bg=PURPLE, outline=CYAN, ang=-.04)
    else: sticker(c, "STILL AL DENTE", W / 2, 1245, 122, hit + .1, bg=PINK, ang=-.04)
    if t > TP - .1: chip(c, "PAN", 200, 450, t - TP + .1, size=64)
    series_banner(c, t, y=312); tag(c, CRED, t - .2, y=1362, x=70)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the planet with 3 baby moons?", W / 2, 1200, 42, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R020_GAP = ((0, 0), (0, 0))
if os.path.exists("gap.json"): R020_GAP = json.load(open("gap.json"))
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; w = lambda i, k, dflt, off=0.0: s[i] + wt(i, k, dflt) + off; gi = s[7] + next((x[1] for x in META[7]["words"] if x[0] == "It"), 2.4)
    ev = [("whoosh", .1), ("thunk", .56), ("tick", w(0, "real", .77)), ("whoosh", w(0, "shaped", 2.17, -.1)), ("ding", w(0, "ravioli", 2.61))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("whoosh", s[1] + .15), ("tick", s[1] + .5), ("tick", s[1] + .65), ("thunk", w(1, "parmesan", .91))]
    ev += [("pop", w(2, "pan", .99)), ("ding", w(2, "yes", 1.79)), ("hiss", w(2, "like", 2.39, -.1)), ("whoosh", w(2, "thing", 2.67))]
    ev += [("whoosh", s[3] + .1), ("pop", w(3, "manhattan", 1.97)), ("tick", w(3, "seventeen", 2.97)), ("ding", w(3, "wide", 4.17))]
    ev += [("ding", w(4, "order", 1.0)), ("thunk", w(4, "seconds", 1.2))]
    ev += [("thunk", w(5, "take", 1.2, .25)), ("whoosh", w(5, "park", 2.5)), ("pop", w(5, "rings", 3.4, -.15)), ("bubble", w(5, "crumbs", 4.5)), ("ding", w(5, "waist", 6.35))]
    ev += [("whoosh", w(6, "just", 1.66, -.1)), ("thunk", w(6, "parmesan", 1.89)), ("trombone", w(6, "parmesan", 1.89, .25))]
    ev += [("whoosh", w(7, "licked", .8)), ("thunk", w(7, "clean", 1.6)), ("whoosh", gi), ("tick", w(7, "two", 3.2)), ("ding", w(7, "wide", 4.2))]
    ev += [("ding", s[8] + .1), ("whoosh", s[8] + .3), ("pop", w(8, "three", 2.86)), ("pop", w(8, "three", 2.86, .18)), ("pop", w(8, "three", 2.86, .36)), ("ding", w(8, "moons", 3.66))]
    ev += [("whoosh", w(9, "pan", .95)), ("clank", w(9, "still", 1.83)), ("pop", s[NSC] + .3)]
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
