"""Orbit Gossip 029 — Space Scandals: "ROAD TRIP" — Valles Marineris, the canyon that makes the Grand Canyon look tiny.
Facts: NASA Science "10 Things: Grand Canyons" + NASA image article "Valles Marineris: The Grand Canyon of Mars": about 2,400 mi (3,870 km) long,
up to ~370 mi wide, about 5.8 mi (9.3 km) deep at its deepest; "If it were on Earth, it would stretch from New York to California"; Grand Canyon
277 mi long, 1 mi (1.6 km) deep; formed as molten rock lifted the Tharsis volcano region, causing faults and fractures that widened into the canyon.
Everest 29,032 ft (8,849 m) = 5.5 mi < 5.8 mi. Teaser: Mimas + Herschel crater (NASA/JPL-Caltech/Space Science Institute, Cassini PIA12570).
Images (public domain): mars_vm.png = PIA00003 Valles Marineris hemisphere (NASA/JPL-Caltech/USGS, Viking; 2400 px wide); gc.png = ISS074-E-0301902
Grand Canyon from the ISS (NASA); bm.png = Black Marble - Americas (NASA Earth Observatory/GSFC, GSFC_20171208_Archive_e001587); mimas.png = PIA12570.
Car, signs, cross-section, Everest, faces = drawn.
usage (work dir with meta.json + script_el.json): python render_029.py stills <prefix> t1 t2 ... | python render_029.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag, sweat
from render_027 import bottle, RED2, GREEN2
_img = R._img
CRED = "Viking: NASA/JPL-Caltech/USGS (PIA00003)"
RUST2 = hexc("B5552B"); RUSTD = hexc("6E2A17"); SIGNG = hexc("0F7A3D"); ASPH = hexc("2B2540"); CARC = hexc("3DD6FF")

# canyon centre line in mars_vm.png pixels (west -> east) and the Tharsis volcanoes
CANYON = [(480, 1300), (700, 1325), (950, 1345), (1150, 1375), (1350, 1440), (1560, 1490), (1800, 1525)]
VOLC = [(530, 950), (380, 1170), (285, 1380)]
NYC = (1083, 598); LA = (612, 672)      # bm.png pixels


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def photo(c, name, t, x=40, y=280, w=1000, h=1100, fx=.5, fy=.5, zoom=1.0, drift=.012, a=1.0, edge=YELLOW, r=30):
    """real image cover-fit into a rounded box with slow push-in; returns (img px -> screen) mapper"""
    S = _img(name); k = max(w / S.get_width(), h / S.get_height()) * zoom * (1 + drift * t)
    c.save(); rrect(c, x, y, w, h, r); c.clip()
    c.translate(x + w / 2, y + h / 2); c.scale(k, k); c.translate(-S.get_width() * fx, -S.get_height() * fy)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    if edge: c.set_source_rgba(*edge, a); c.set_line_width(6); rrect(c, x, y, w, h, r); c.stroke()
    return lambda px, py: (x + w / 2 + (px - S.get_width() * fx) * k, y + h / 2 + (py - S.get_height() * fy) * k)


def trace(c, pts, k, col=YELLOW, w=14, a=1.0, glow=True):
    """draw the polyline up to fraction k of its length"""
    if k <= 0: return
    L = [0.0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    tgt = L[-1] * min(1, k); c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, al in (((w * 2.6, .25), (w, 1.0)) if glow else ((w, 1.0),)):
        c.set_source_rgba(*col, al * a); c.set_line_width(lw); c.move_to(*pts[0])
        for j in range(1, len(pts)):
            if L[j] <= tgt: c.line_to(*pts[j])
            else:
                u = (tgt - L[j - 1]) / (L[j] - L[j - 1]); c.line_to(lerp(pts[j - 1][0], pts[j][0], u), lerp(pts[j - 1][1], pts[j][1], u)); break
        c.stroke()
    c.restore()


def crack(c, pts, k, t, w=10):
    """jagged white-hot crack following the canyon + side branches"""
    if k <= 0: return
    rng = np.random.default_rng(3); jag = []
    for p, q in zip(pts, pts[1:]):
        for s in range(6): u = s / 6; jag.append((lerp(p[0], q[0], u) + rng.normal(0, 6), lerp(p[1], q[1], u) + rng.normal(0, 14)))
    jag.append(pts[-1])
    trace(c, jag, k, col=hexc("FFF2B0"), w=w)
    for j in range(4, len(jag) - 2, 6):
        if j / len(jag) > k: break
        x0, y0 = jag[j]; sgn = 1 if j % 12 else -1
        trace(c, [(x0, y0), (x0 + 30, y0 + sgn * 50), (x0 + 20, y0 + sgn * 95)], min(1, (k - j / len(jag)) * 6), col=hexc("FFF2B0"), w=w * .6, glow=False)


def car(c, x, y, s, t, bounce=1.0, face=True):
    """original road-trip car with luggage on the roof"""
    by = -abs(math.sin(t * 9)) * 6 * bounce
    c.save(); c.translate(x, y + by); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, .35); rrect(c, -210, 62 - by / s, 430, 26, 13); c.fill()
    c.set_source_rgb(*hexc("FFB13D")); rrect(c, -120, -175, 150, 60, 10); c.fill(); c.set_source_rgb(*hexc("8A4FFF")); rrect(c, 40, -165, 90, 50, 10); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(-130, -115); c.line_to(140, -115); c.stroke()
    c.set_source_rgb(*CARC); rrect(c, -200, -40, 410, 100, 30); c.fill()
    c.move_to(-130, -40); c.line_to(-90, -115); c.line_to(100, -115); c.line_to(150, -40); c.close_path(); c.fill()
    c.set_source_rgb(*hexc("CFF6FF")); c.move_to(-105, -48); c.line_to(-78, -100); c.line_to(0, -100); c.line_to(0, -48); c.close_path(); c.fill()
    c.move_to(15, -48); c.line_to(15, -100); c.line_to(90, -100); c.line_to(128, -48); c.close_path(); c.fill()
    c.set_source_rgb(*PINK); c.rectangle(-200, 0, 410, 16); c.fill()
    c.set_source_rgb(*YELLOW); c.arc(196, -10, 14, 0, 2 * math.pi); c.fill()
    for wx in (-120, 125):
        c.set_source_rgb(.1, .1, .12); c.arc(wx, 60, 40, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(.72, .74, .8); c.arc(wx, 60, 17, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(.2, .2, .25); c.set_line_width(5); a_ = -t * 14; c.move_to(wx, 60); c.line_to(wx + 17 * math.cos(a_), 60 + 17 * math.sin(a_)); c.stroke()
    c.restore()


def hwy_sign(c, x, y, s, rows, k=1.0):
    """original green highway distance sign"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(s * e, s * e)
    c.set_source_rgb(*hexc("8C8C99")); c.rectangle(-150, 90, 18, 330); c.fill(); c.rectangle(132, 90, 18, 330); c.fill()
    c.set_source_rgba(0, 0, 0, .4); rrect(c, -305, -105, 620, 210, 22); c.fill()
    c.set_source_rgb(*SIGNG); rrect(c, -315, -115, 630, 220, 22); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(6); rrect(c, -302, -102, 604, 194, 16); c.stroke()
    for j, (a_, b_) in enumerate(rows):
        yy = -30 + j * 90; text(c, a_, -275, yy + 16, 44, col=WHITE, align="left"); text(c, b_, 275, yy + 16, 44, col=YELLOW, align="right")
    c.restore()


def section(c, x, y, w, h, k, depth_k=0.0, label=True):
    """drawn canyon cross-section (not to scale left-right): rim at y, floor at y + h"""
    if k <= 0: return
    e = eout(min(1, k)); c.save(); c.translate(x, y); c.scale(1, e)
    g = cairo.LinearGradient(0, -120, 0, h + 80); g.add_color_stop_rgb(0, *RUST2); g.add_color_stop_rgb(1, *RUSTD)
    c.set_source(g); c.move_to(-w / 2 - 60, -120); c.line_to(-w * .36, -120); c.line_to(-w * .30, h * .35); c.line_to(-w * .24, h * .45); c.line_to(-w * .2, h)
    c.line_to(w * .2, h); c.line_to(w * .25, h * .5); c.line_to(w * .3, h * .38); c.line_to(w * .36, -120); c.line_to(w / 2 + 60, -120)
    c.line_to(w / 2 + 60, h + 80); c.line_to(-w / 2 - 60, h + 80); c.close_path(); c.fill()
    # fill rim height so the 'ground' is a thick slab
    c.set_source_rgba(1, 1, 1, .12); c.set_line_width(4)
    for j in range(1, 6): yy = -120 + j * (h + 200) / 6; c.move_to(-w / 2 - 60, yy); c.line_to(-w * .36 + .06 * w * j / 6, yy); c.move_to(w * .36 - .06 * w * j / 6, yy); c.line_to(w / 2 + 60, yy); c.stroke()
    c.restore()


def peek_peak(c, x, base, w, h, rise, t, face=1.0):
    """Everest hiding in the canyon: rise = 0 (hidden) .. 1 (peeking eyes over the rim)"""
    peak(c, x, base, w, h, k=1.0)
    if face > 0:
        ey = base - h * .58; c.set_source_rgb(1, 1, 1)
        for sx in (-1, 1): c.arc(x + sx * w * .09, ey, w * .05, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*INK)
        for sx in (-1, 1): c.arc(x + sx * w * .09 + 5 * math.sin(t * 3), ey + 2, w * .025, 0, 2 * math.pi); c.fill()


HX0, HY0, HW, HH = 40, 280, 1000, 1100


def hook_bg(c, t, zoom=1.7, fx=.48, fy=.58):
    background(c, t)
    return photo(c, "mars_vm.png", t, HX0, HY0, HW, HH, fx=fx, fy=fy, zoom=zoom, drift=.015)


def s0(c, t, d):   # F Mars has a canyon that makes the Grand Canyon look tiny.
    TC = wi(0, 3, .84); TG = wi(0, 7, 2.12) - .1; TT = wi(0, 10, 3.56) - .1
    m = hook_bg(c, t); pts = [m(*p) for p in CANYON]
    trace(c, pts, (t - .3) / .9, col=YELLOW, w=12, a=.85)
    if t < 1.2: ring_pulse(c, *m(1150, 1390), 520, t, col=YELLOW)
    if t > .2: chip(c, "REAL PHOTO: MARS", 270, 360 if t < .6 else 420, t - .2, size=40, bg=INK, fg=CYAN, edge=CYAN)
    if t > TG:   # the real Grand Canyon pops in... then shrinks to tiny
        q = min(1, (t - TG) / .3); sh = 1 - .78 * eout((t - TT) / .45) if t > TT else 1
        wb = 420 * back(q) * sh; hb = 280 * back(q) * sh; cx, cy = 790, 640
        photo(c, "gc.png", t, cx - wb / 2, cy - hb / 2, wb, hb, fx=.55, fy=.5, zoom=1.0, drift=0, edge=WHITE, r=18)
        chip(c, "GRAND CANYON (EARTH)" if t < TT else "TINY!", cx, cy + hb / 2 + 40, t - TG, size=36 if t < TT else 44, bg=INK, fg=WHITE, edge=YELLOW)
        if t > TT: burst(c, "TINY?!", 270, 980, 110, t - TT)
    sticker(c, "GRAND CANYON = TINY?!", W / 2, 1234, 106, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Tiny? That thing's a mile deep!
    TM = wi(1, 4, 1.56) - .1; background(c, t, dim=.85); deco(c, .05)
    photo(c, "gc.png", t, 60, 330, 960, 720, fx=.6, fy=.5, zoom=1.15, edge=CYAN)
    chip(c, "REAL PHOTO: GRAND CANYON FROM THE ISS", W / 2, 1000, t - .05, size=34, bg=INK, fg=CYAN, edge=CYAN)
    eyes(c, 560, 640, 150, -.3, 0, wide=1.0, brow=.5); mouth(c, 560, 730, 140, "o" if t < TM else "flat", t)
    if t > TM:
        height_bar(c, 930, 420, 900, (t - TM) / .4, t); text(c, "1 MILE", 860, 680, 64, col=YELLOW, stroke=10, align="right")
    sticker(c, "A MILE DEEP!" if t > TM else "TINY?!", W / 2, 1234, 124, t - TM if t > TM else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, "NASA: Grand Canyon ~1 mi deep · ISS photo: NASA", t, x=40)


def s2(c, t, d):   # F Valles Marineris: about 2,400 miles long. New York to California!
    TA = wi(2, 2, 1.63) - .1; TN = wi(2, 9, 4.27) - .15; TC = wi(2, 12, 5.23) - .1
    background(c, t, dim=.85)
    if t < TN:
        m = photo(c, "mars_vm.png", t, HX0, HY0, HW, HH, fx=.48, fy=.6, zoom=1.45, drift=.01)
        pts = [m(*p) for p in CANYON]; trace(c, pts, 1.0, col=YELLOW, w=12, a=.85)
        chip(c, "VALLES MARINERIS", W / 2, 400, t, size=64, bg=INK, fg=YELLOW, edge=PINK)
        if t > TA:
            v = 2400 * eout((t - TA) / 1.6); trace(c, pts, (t - TA) / 1.6, col=PINK, w=16)
            text(c, f"{int(v):,} MILES", W / 2, 1100, 96, col=WHITE, stroke=14)
        sticker(c, "2,400 MILES LONG!" if t > TA + .8 else "VALLES MARINERIS", W / 2, 1234, 110, t - TA - .8 if t > TA + .8 else t + .1, bg=PINK, ang=-.03)
        tag(c, "NASA: about 2,400 mi long · " + CRED, t, x=40)
    else:
        tt = t - TN; m = photo(c, "bm.png", tt, HX0, HY0, HW, HH, fx=.44, fy=.33, zoom=2.2, drift=.01, edge=CYAN)
        a_, b_ = m(*NYC), m(*LA)
        trace(c, [a_, b_], tt / .8, col=PINK, w=16)
        for p, lab, dx in ((a_, "NEW YORK", -40), (b_, "CALIFORNIA", 60)):
            c.set_source_rgb(*YELLOW); c.arc(p[0], p[1], 18, 0, 2 * math.pi); c.fill()
        chip(c, "NEW YORK", a_[0] - 60, a_[1] - 70, tt, size=44, bg=INK, fg=WHITE, edge=YELLOW)
        if t > TC: chip(c, "CALIFORNIA", b_[0] + 90, b_[1] + 80, t - TC, size=44, bg=INK, fg=WHITE, edge=YELLOW)
        chip(c, "REAL PHOTO: USA AT NIGHT", W / 2, 360, tt, size=38, bg=INK, fg=CYAN, edge=CYAN)
        sticker(c, "NEW YORK TO CALIFORNIA!", W / 2, 1234, 100, tt, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        tag(c, "NASA: on Earth it would stretch NY to California · Black Marble: NASA", tt, x=40)


def s3(c, t, d):   # M So it's not a canyon. It's a road trip.
    TR = wi(3, 5, 1.75) - .1; background(c, t, dim=.75); deco(c, .05)
    c.set_source_rgb(*ASPH); c.rectangle(0, 940, W, 230); c.fill(); c.set_source_rgb(*hexc("4B4466")); c.rectangle(0, 940, W, 12); c.fill()
    for j in range(-1, 7): c.set_source_rgb(*YELLOW); c.rectangle(j * 220 - (t * 700) % 220, 1050, 120, 14); c.fill()
    hwy_sign(c, 700, 560, .95, [("CALIFORNIA", "2,400 MI"), ("MARS EXIT", "1")], k=t / .3)
    car(c, 330, 950, 1.05, t)
    if t > TR:
        bubble_text(c, "ARE WE THERE YET?", 380, 760, t - TR, size=50, col=INK, bg=WHITE)
    sticker(c, "IT'S A ROAD TRIP!" if t > TR else "NOT A CANYON?", W / 2, 1234, 118, t - TR if t > TR else t + .1, bg=PINK, ang=-.04)


def s4(c, t, d):   # F And almost six miles deep. Mount Everest could hide inside!
    TS = wi(4, 2, .92) - .1; TE = wi(4, 5, 2.34) - .1; TH = wi(4, 8, 3.18) - .1
    background(c, t, dim=.8)
    RIM, FLOOR = 520, 1080
    section(c, W / 2, RIM, 900, FLOOR - RIM, t / .4)
    text(c, "MARS", 130, RIM - 150, 48, col=WHITE, stroke=8, align="left")
    if t > TS:
        v = 5.8 * eout((t - TS) / .9); height_bar(c, 960, RIM, FLOOR, (t - TS) / .9, t)
        text(c, f"{v:.1f} MI", 945, RIM - 30, 60, col=YELLOW, stroke=10, align="right")
    if t > TE:
        q = min(1, (t - TE) / .5); hpx = (FLOOR - RIM) * 5.5 / 5.8
        peak(c, W / 2, FLOOR + (1 - eout(q)) * 400, 520, hpx, k=1.0, label=None)
        chip(c, "EVEREST: 5.5 MI", W / 2 - 220, FLOOR - 120, t - TE, size=40, bg=INK, fg=WHITE, edge=CYAN)
        if t > TH: c.set_source_rgba(*YELLOW, .9); c.set_line_width(6); c.set_dash([20, 12]); c.move_to(60, RIM); c.line_to(W - 60, RIM); c.stroke(); c.set_dash([])
    sticker(c, "EVEREST FITS INSIDE!" if t > TH else ("ALMOST 6 MILES DEEP" if t > TS else "AND DEEP..."), W / 2, 1234, 106, t - TH if t > TH else (t - TS if t > TS else t + .1), bg=YELLOW if t > TH else PINK, fg=INK if t > TH else WHITE, outline=PINK if t > TH else YELLOW, ang=-.03)
    tag(c, "NASA: up to ~5.8 mi deep · Everest 29,032 ft (5.5 mi) · cross-section drawn", t, x=40)


def s5(c, t, d):   # M Everest, playing hide-and-seek. Adorable.
    TH = wi(5, 2, 1.19) - .1; TA = wi(5, 3, 2.47) - .1
    background(c, t, dim=.8); RIM, FLOOR = 620, 1140
    section(c, W / 2, RIM, 900, FLOOR - RIM, 1.0)
    rise = .5 + .5 * math.sin(min(t, TH) * 2.2) if t < TH else 1.0
    hpx = (FLOOR - RIM) * 5.5 / 5.8
    peek_peak(c, W / 2, FLOOR + 20 - 60 * rise, 520, hpx, rise, t)
    if t < TH: bubble_text(c, "COUNT TO TEN!", 300, 420, t, size=52, col=INK, bg=WHITE)
    else: bubble_text(c, "READY OR NOT...", 300, 420, t - TH, size=52, col=INK, bg=WHITE)
    if t > TA:
        stamp(c, "ADORABLE.", 700, 470, t - TA, col=PINK, size=110)
        for j in range(5): heart(c, 160 + j * 190, 380 - 60 * ((t * 1.2 + j * .3) % 1), 26, PINK, a=1 - ((t * 1.2 + j * .3) % 1))
    sticker(c, "ADORABLE." if t > TA else "HIDE-AND-SEEK!", W / 2, 1234, 120, t - TA if t > TA else t + .1, bg=PINK, ang=.03)


def s6(c, t, d):   # F No river carved it, either. Volcanoes pushed the ground up, and Mars cracked.
    TV = wi(6, 5, 2.25) - .15; TU = wi(6, 9, 3.81) - .2; TC = wi(6, 11, 4.45) - .1
    background(c, t, dim=.85)
    if t < TV:
        photo(c, "gc.png", t, 60, 380, 960, 640, fx=.6, fy=.5, zoom=1.3, edge=CYAN, a=.9)
        text(c, "RIVER?", W / 2, 760, 110, col=CYAN, stroke=12)
        if t > .4:
            k = min(1, (t - .4) / .35); c.set_source_rgb(*RED2); c.set_line_width(28); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(200, 520); c.line_to(200 + 680 * k, 520 + 380 * k); c.stroke()
            if t > .75: c.move_to(880, 520); c.line_to(880 - 680 * min(1, (t - .75) / .3), 520 + 380 * min(1, (t - .75) / .3)); c.stroke()
        sticker(c, "NO RIVER!", W / 2, 1234, 130, t - .4, bg=RED2, fg=WHITE, outline=YELLOW, ang=-.04)
        tag(c, "Grand Canyon: carved by the Colorado River · ISS photo: NASA", t, x=40)
    else:
        tt = t - TV; m = photo(c, "mars_vm.png", t, HX0, HY0, HW, HH, fx=.4, fy=.5, zoom=1.6, drift=.01)
        for j, p in enumerate(VOLC):
            x, y = m(*p); q = min(1, max(0, (tt - j * .15) / .35))
            if q <= 0: continue
            c.set_source_rgba(*hexc("FF6A1A"), .9 * q); c.set_line_width(9); c.arc(x, y, 60 + 6 * math.sin(t * 6 + j), 0, 2 * math.pi); c.stroke()
            arrow(c, x + 80, y + 60, x + 80, y - 70, col=YELLOW, w=14, k=q)
        if tt > .2: chip(c, "REAL VOLCANOES (THARSIS)", 330, 420, tt - .2, size=38, bg=INK, fg=YELLOW, edge=PINK)
        if t > TU:
            pts = [m(*p) for p in CANYON]; crack(c, pts, (t - TU) / .7, t)
        if t > TC: burst(c, "CRACK!", 820, 560, 120, t - TC, bg=hexc("FF6A1A"), fg=WHITE)
        sticker(c, "AND MARS CRACKED!" if t > TC else "VOLCANOES PUSHED UP...", W / 2, 1234, 104, t - TC if t > TC else tt, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        tag(c, "NASA: rising Tharsis region caused faults that widened into the canyon", tt, x=40)


def s7(c, t, d):   # M So it's basically Mars's stretch marks.
    TS = wi(7, 4, 1.83) - .1; background(c, t, dim=.8); deco(c, .05)
    m = photo(c, "mars_vm.png", t, 90, 360, 900, 820, fx=.48, fy=.55, zoom=1.7, drift=.01, edge=PINK)
    pts = [m(*p) for p in CANYON]
    if t > TS:
        for j, off in enumerate((-50, 0, 50)):
            q = min(1, (t - TS - j * .08) / .35)
            if q > 0: trace(c, [(x, y + off + 10 * math.sin(x / 40 + j)) for x, y in pts], q, col=hexc("FF8FC4"), w=12, glow=False)
        bottle(c, 860, 520, .9 * back(min(1, (t - TS) / .3)), t)
    eyes(c, 380, 640, 140, .3, .3, wide=1.0, lid=.4, brow=-.3); mouth(c, 380, 730, 130, "flat", t)
    sticker(c, "MARS'S STRETCH MARKS" if t > TS else "SO BASICALLY...", W / 2, 1234, 104 if t > TS else 120, t - TS if t > TS else t + .1, bg=PINK, ang=-.03)


def s8(c, t, d):   # F Follow Space Scandals! Tomorrow: the moon with one giant eye.
    TT = wi(8, 3, 1.62) - .1; TE = wi(8, 7, 3.22) - .1; background(c, t)
    if t < TT:
        photo(c, "mars_vm.png", t, 140, 520, 800, 520, fx=.48, fy=.6, zoom=1.6, edge=YELLOW)
        sticker(c, "FOLLOW", W / 2, 1110, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t, y=420, size=70)
    else:
        tt = t - TT; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        S = _img("mimas.png"); r = 340 * back(min(1, tt / .35)); k = r / 476
        if r > 6:
            c.save(); c.arc(W / 2, 870, r * 1.01, 0, 2 * math.pi); c.clip(); c.translate(W / 2, 870); c.scale(k, k); c.translate(-600, -600)
            c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
        chip(c, "REAL PHOTO: CASSINI", 250, 580, tt - .1, size=38, bg=INK, fg=CYAN, edge=CYAN)
        if t > TE:
            ex, ey = W / 2 + (874 - 600) * k, 870 + (531 - 600) * k
            c.set_source_rgba(*YELLOW, .95); c.set_line_width(10); c.arc(ex, ey, 140 * k * eout(min(1, (t - TE) / .4)), 0, 2 * math.pi); c.stroke()
            eyes(c, ex, ey + 4, 70 * k * 2.2, .2, 0, wide=1.0)
        sticker(c, "ONE GIANT EYE?!" if t > TE else "A MOON WITH...", W / 2, 1234, 116, t - TE if t > TE else tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Next: Mimas · Cassini: NASA/JPL-Caltech/Space Science Institute (PIA12570)", tt, x=40)


def s9(c, t, d):   # M Meanwhile, Mars? Still on that road trip.
    TS = wi(9, 2, 1.75) - .1; m = hook_bg(c, t + 3)
    pts = [m(*p) for p in CANYON]; trace(c, pts, 1.0, col=YELLOW, w=10, a=.6)
    u = min(1, t / d); idx = u * (len(pts) - 1); j = min(len(pts) - 2, int(idx)); f = idx - j
    cx, cy = lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)
    car(c, cx, cy - 50, .45, t)
    if t > TS: sticker(c, "STILL ON THAT ROAD TRIP...", W / 2, 1234, 92, t - TS, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the moon with one giant eye", W / 2, 1200, 40, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = ()
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .25), ("ding", .6), ("pop", a(0, 7, -.1)), ("whoosh", a(0, 10, -.1)), ("trombone", a(0, 10, .1))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("thunk", a(1, 4, -.1))]
    ev += [("tick", a(2, 2)), ("tick", a(2, 2, .5)), ("ding", a(2, 2, 1.6)), ("whoosh", a(2, 9, -.15)), ("ding", a(2, 12))]
    ev += [("pop", s[3] + .1), ("ding", a(3, 5))]
    ev += [("whoosh", a(4, 2, -.1)), ("boom", a(4, 5, -.1)), ("ding", a(4, 8))]
    ev += [("tick", s[5] + .3), ("tick", s[5] + .6), ("pop", a(5, 2)), ("bubble", a(5, 3, -.1))]
    ev += [("scratch", s[6] + .4), ("whoosh", a(6, 5, -.15)), ("boom", a(6, 9, -.2)), ("crack", a(6, 11, -.1))]
    ev += [("pop", a(7, 4, -.1)), ("splash", a(7, 4, .1))]
    ev += [("pop", s[8] + .05), ("ding", a(8, 3)), ("pop", a(8, 7))]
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
