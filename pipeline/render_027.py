"""Orbit Gossip 027 — Space Scandals: "UNBOXING" — Europa, the moon hiding more water than Earth (Christmas / Boxing Day unboxing).
Facts: NASA Science "Europa: Facts" (ice shell "10 to 15 miles (15 to 25 kilometers) thick"; ocean "40 to 100 miles (60 to 150 kilometers) deep";
"its ocean may contain twice as much water as Earth's global ocean"; salty water); JPL Europa Clipper press kit "Quick Facts" (launch October 2024 —
liftoff 14 Oct 2024 per NASA release; Jupiter orbit insertion April 2030; 1.8 billion miles; travel time 5 1/2 years; fully deployed "larger than a
basketball court"). Teaser: NASA Hubble 2017 "Hubble Observes Exoplanet That Snows Sunscreen" (Kepler-13Ab, titanium oxide snow).
Images (public domain): europa.png = PIA19048 (NASA/JPL-Caltech/SETI Institute, Galileo; alpha cutout); clipper.png = PIA26433 (NASA/JPL-Caltech,
artist's concept: Europa Clipper over a basketball court); earth.png = GSFC_20171208_Archive_e002131 (NASA). Cutaway layers, gift box, glacier,
socks, tracking card, teaser planet = drawn.
usage (work dir with meta.json + script_el.json): python render_027.py stills <prefix> t1 t2 ... | python render_027.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag
_img = R._img
CRED = "Europa: NASA/JPL-Caltech/SETI Institute (Galileo)"
RED2 = hexc("E8213A"); GREEN2 = hexc("19B85A"); ICE = hexc("DDF3FF"); OCEAN = hexc("1E6FE0"); ROCKC = hexc("8A6A52"); COREC = hexc("9AA0AA")
GOLDR = hexc("FFC83D")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def eur(c, x, y, r, rot=0.0, a=1.0, glow=.3):
    """REAL Galileo Europa (PIA19048 cutout): disc centre (700, 700), radius 697 in europa.png"""
    if r < 6: return
    S = _img("europa.png"); k = r / 697
    if glow:
        g = cairo.RadialGradient(x, y, r * .95, x, y, r * 1.25); g.add_color_stop_rgba(0, .7, .85, 1, glow * a); g.add_color_stop_rgba(1, .7, .85, 1, 0)
        c.set_source(g); c.arc(x, y, r * 1.25, math.pi, 2 * math.pi); c.fill()
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.translate(-700, -700)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def earth(c, x, y, r, a=1.0):
    if r < 6: return
    S = _img("earth.png"); k = r / 400; c.save(); c.translate(x, y); c.scale(k, k); c.translate(-400, -400)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def ribbon_bow(c, x, y, r, k=1.0, t=0.0):
    """red gift ribbon across the moon + a bow on top"""
    if k <= 0: return
    e = back(min(1, k))
    c.save(); c.rectangle(x - r, y - r, 2 * r, r * 1.4); c.clip(); c.arc(x, y, r, 0, 2 * math.pi); c.clip()
    c.set_source_rgba(*RED2, .92); c.rectangle(x - r * .09, y - r, r * .18 * e + .01, 2 * r); c.fill()
    c.rectangle(x - r, y - r * .38 - r * .09, 2 * r * min(1, k * 1.4), r * .18); c.fill()
    c.set_source_rgba(1, 1, 1, .35); c.rectangle(x - r * .05, y - r, r * .03, 2 * r); c.fill(); c.restore()
    bx, by = x, y - r * .98; s = r * .32 * e; wob = .08 * math.sin(t * 6)
    c.save(); c.translate(bx, by); c.rotate(wob)
    for sg in (-1, 1):
        c.set_source_rgb(*RED2); c.move_to(0, 0); c.curve_to(sg * s * 1.3, -s * 1.0, sg * s * 1.9, -s * .1, sg * s * 1.1, s * .35); c.close_path(); c.fill()
        c.set_source_rgba(.55, .05, .1, .6); c.set_line_width(s * .08); c.move_to(0, 0); c.curve_to(sg * s * .8, -s * .5, sg * s * 1.2, -s * .1, sg * s * .9, s * .2); c.stroke()
        c.set_source_rgb(*RED2); c.move_to(0, 0); c.line_to(sg * s * .7, s * 1.1); c.line_to(sg * s * .35, s * 1.0); c.close_path(); c.fill()
    c.set_source_rgb(*hexc("B3122A")); c.arc(0, 0, s * .28, 0, 2 * math.pi); c.fill(); c.restore()


def cutaway(c, x, y, r, k, t, hi=None, a0=-math.pi / 2, a1=0.0):
    """real Europa with a wedge cut open (exaggerated layer thickness): ice shell, ocean, rock, metal core"""
    eur(c, x, y, r, glow=.25)
    if k <= 0: return
    e = eout(min(1, k)); aa1 = a0 + (a1 - a0) * e
    layers = ((1.0, ICE, "ice"), (.86, OCEAN, "ocean"), (.66, ROCKC, "rock"), (.3, COREC, "core"))
    c.save(); c.set_source_rgb(*SPACE); c.move_to(x, y); c.arc(x, y, r + 2, a0, aa1); c.close_path(); c.fill()
    for f, col, nm in layers:
        c.move_to(x, y); c.arc(x, y, r * f, a0, aa1); c.close_path()
        lit = 1.0 if (hi is None or hi == nm) else .55
        c.set_source_rgb(*(v * lit + (1 - lit) * .1 for v in col)); c.fill()
        if nm == "ocean":   # moving waves inside the ocean band
            c.save(); c.move_to(x, y); c.arc(x, y, r * .86, a0, aa1); c.close_path(); c.clip()
            c.set_source_rgba(1, 1, 1, .18 * lit); c.set_line_width(5)
            for j in range(6):
                rr = r * (.68 + .03 * j); c.arc(x, y, rr, a0 + .05 * math.sin(t * 3 + j), aa1); c.new_sub_path()
            c.stroke(); c.restore()
    if hi:
        f0, f1 = {"ice": (.86, 1.0), "ocean": (.66, .86)}[hi]
        c.set_source_rgba(*YELLOW, .5 + .5 * abs(math.sin(t * 5))); c.set_line_width(8)
        c.arc(x, y, r * f1, a0, aa1); c.stroke(); c.arc(x, y, r * f0, a0, aa1); c.stroke()
    c.restore()


def gift_box(c, x, y, s, t, lid=0.0, shake=0.0):
    c.save(); c.translate(x + shake * 10 * math.sin(t * 40), y); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, .35); c.save(); c.scale(1, .2); c.arc(0, 1500, 300, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*hexc("2C8CFF")); c.rectangle(-240, -60, 480, 360); c.fill()
    for j in range(5):
        for i in range(4): c.set_source_rgba(1, 1, 1, .25); c.arc(-190 + j * 95 + (i % 2) * 45, -20 + i * 90, 12, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*RED2); c.rectangle(-30, -60, 60, 360); c.fill()
    ly = -60 - 260 * eout(lid); lr = .5 * eout(lid)
    c.save(); c.translate(-60 * eout(lid), ly); c.rotate(-lr)
    c.set_source_rgb(*hexc("1F6FE0")); c.rectangle(-270, -80, 540, 90); c.fill(); c.set_source_rgb(*RED2); c.rectangle(-30, -80, 60, 90); c.fill()
    for sg in (-1, 1):
        c.set_source_rgb(*RED2); c.move_to(0, -80); c.curve_to(sg * 110, -190, sg * 170, -90, sg * 90, -60); c.close_path(); c.fill()
    c.restore(); c.restore()


def glacier(c, x, y, s, t, k=1.0):
    """original glacier character wrapping with a tape dispenser"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y + 8 * math.sin(t * 4)); c.scale(s * e, s * e)
    c.set_source_rgb(*hexc("BFE9FF")); c.move_to(-230, 200); c.line_to(-260, -40); c.line_to(-120, -230); c.line_to(40, -260); c.line_to(220, -120); c.line_to(250, 200); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, .7); c.move_to(-120, -230); c.line_to(-60, -40); c.line_to(-260, -40); c.close_path(); c.fill()
    c.set_source_rgba(.55, .8, 1, .7); c.move_to(220, -120); c.line_to(80, 40); c.line_to(250, 200); c.close_path(); c.fill()
    c.restore()
    eyes(c, x - 10 * s, y - 40 * s, 120 * s * e, .5, 0, wide=1.0, brow=.5); mouth(c, x - 10 * s, y + 40 * s, 120 * s * e, "zig", t)
    # tape dispenser + tape strip
    c.save(); c.translate(x + 250 * s, y + 60 * s); c.rotate(-.3 + .1 * math.sin(t * 6)); c.scale(s * e, s * e)
    c.set_source_rgb(*PINK); rrect(c, -80, -50, 160, 100, 30); c.fill(); c.set_source_rgb(*hexc("F2E6C9")); c.arc(-10, -5, 38, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*SPACE); c.arc(-10, -5, 16, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, .97, .85, .85); c.rectangle(70, -20, 160 + 40 * math.sin(t * 5), 34); c.fill(); c.restore()


def tape_strips(c, x, y, r, k):
    if k <= 0: return
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip()
    for j, (ang, off) in enumerate(((.5, -.3), (-.6, .1), (.3, .4), (-.2, -.55))):
        q = min(1, max(0, k * 4 - j));
        if q <= 0: continue
        c.save(); c.translate(x, y + off * r); c.rotate(ang); c.set_source_rgba(1, .97, .85, .8); c.rectangle(-r * 1.1, -26, 2.2 * r * q, 52); c.fill(); c.restore()
    c.restore()


def sock(c, x, y, s, ang, col):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.move_to(-60, -200); c.line_to(60, -200); c.line_to(60, 60); c.curve_to(60, 130, 120, 140, 180, 140); c.curve_to(240, 140, 240, 230, 180, 230)
    c.line_to(20, 230); c.curve_to(-50, 230, -60, 160, -60, 100); c.close_path()
    c.save(); c.clip(); c.set_source_rgb(*col); c.paint()
    for j in range(6): c.set_source_rgb(1, 1, 1); c.rectangle(-80, -200 + j * 55, 340, 22); c.fill()
    c.set_source_rgb(*RED2); c.rectangle(-80, 170, 340, 80); c.rectangle(-80, -210, 340, 40); c.fill(); c.restore(); c.restore()


def gift_tag(c, x, y, s, txt, t):
    c.save(); c.translate(x, y); c.rotate(.12 + .05 * math.sin(t * 3)); c.scale(s, s)
    c.set_source_rgb(*CREAM); c.move_to(-170, -70); c.line_to(130, -70); c.line_to(190, 0); c.line_to(130, 70); c.line_to(-170, 70); c.close_path(); c.fill()
    c.set_source_rgb(*SPACE); c.arc(140, 0, 14, 0, 2 * math.pi); c.fill(); text(c, txt, -20, 18, 54, col=RED2); c.restore()


def tracking(c, x, y, s, t, prog, k=1.0, status="IN TRANSIT"):
    """original parcel-tracking card for the Europa Clipper 'delivery'"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(s * e, s * e)
    c.set_source_rgba(0, 0, 0, .4); rrect(c, -425, -215, 870, 470, 40); c.fill()
    c.set_source_rgb(*CREAM); rrect(c, -440, -230, 880, 460, 40); c.fill()
    c.set_source_rgb(*GREEN2); rrect(c, -440, -230, 880, 100, 40); c.fill(); c.rectangle(-440, -170, 880, 40); c.fill()
    text(c, "TRACK YOUR ORDER", 0, -162, 52, col=WHITE)
    text(c, "ITEM: EUROPA CLIPPER", -400, -60, 44, col=INK, align="left")
    text(c, "STATUS: " + status, -400, 0, 44, col=RED2 if status != "ON THE WAY" else GREEN2, align="left")
    c.set_source_rgb(*hexc("D9CDB5")); rrect(c, -380, 60, 760, 34, 17); c.fill()
    c.set_source_rgb(*GREEN2); rrect(c, -380, 60, max(34, 760 * prog), 34, 17); c.fill()
    px = -380 + 760 * prog; c.set_source_rgb(*PINK); c.arc(px, 77, 30, 0, 2 * math.pi); c.fill(); c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.arc(px, 77, 30, 0, 2 * math.pi); c.stroke()
    text(c, "2024", -380, 160, 46, col=INK, align="left"); text(c, "ARRIVES 2030", 380, 160, 46, col=RED2, align="right")
    c.restore()


def cal_page(c, x, y, s, year, flip):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(1, 1, 1); rrect(c, -150, -150, 300, 300, 26); c.fill(); c.set_source_rgb(*RED2); rrect(c, -150, -150, 300, 90, 26); c.fill(); c.rectangle(-150, -100, 300, 40); c.fill()
    text(c, "YEAR", 0, -88, 44, col=WHITE); text(c, str(year), 0, 70, 104, col=INK)
    if flip > 0: c.set_source_rgba(1, 1, 1, 1 - flip); c.save(); c.translate(0, -60); c.scale(1, 1 - flip); rrect(c, -150, 0, 300, 210, 20); c.fill(); c.restore()
    c.restore()


def sun_planet(c, x, y, r, t, k=1.0):
    """drawn teaser planet (no photo exists) with sunscreen-snow"""
    if k <= 0: return
    e = back(min(1, k)); r *= e
    g = cairo.RadialGradient(x - r * .3, y - r * .3, r * .1, x, y, r); g.add_color_stop_rgb(0, 1, .75, .4); g.add_color_stop_rgb(1, .8, .3, .15)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip(); c.set_source_rgba(1, .9, .7, .25); c.set_line_width(r * .09)
    for j in range(-3, 4): c.move_to(x - r, y + j * r * .28); c.curve_to(x - r * .3, y + j * r * .28 - 20, x + r * .3, y + j * r * .28 + 20, x + r, y + j * r * .28); c.stroke()
    c.restore()


def bottle(c, x, y, s, t):
    c.save(); c.translate(x, y); c.rotate(-.2 + .06 * math.sin(t * 4)); c.scale(s, s)
    c.set_source_rgb(*YELLOW); rrect(c, -80, -140, 160, 280, 40); c.fill(); c.set_source_rgb(*PINK); rrect(c, -40, -200, 80, 70, 14); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -64, -50, 128, 110, 18); c.fill(); text(c, "SPF", 0, 25, 52, col=PINK); c.restore()


def flakes(c, t, region, n=40, seed=4, col=(1, 1, 1)):
    rng = np.random.default_rng(seed); x0, y0, w, h = region
    for j in range(n):
        q = (rng.random() + t * (.15 + .1 * rng.random())) % 1; xx = x0 + (rng.random() * w + 30 * math.sin(t * 2 + j)) % w; yy = y0 + q * h; rr = 6 + 8 * rng.random()
        c.set_source_rgba(*col, .9); c.set_line_width(3)
        for a in range(3): an = a * math.pi / 3 + t; c.move_to(xx - rr * math.cos(an), yy - rr * math.sin(an)); c.line_to(xx + rr * math.cos(an), yy + rr * math.sin(an))
        c.stroke()


HX, HY, HR = 540, 960, 520


def hook_shot(c, t, face=False, bow=1.0):
    background(c, t); eur(c, HX, HY + 6 * math.sin(t * 1.3), HR * (1 + .012 * t), rot=-.008 * t)
    if bow > 0: ribbon_bow(c, HX, HY + 6 * math.sin(t * 1.3), HR * (1 + .012 * t), bow, t)
    if face: eyes(c, HX - 30, HY - 150, 170, .6, 0, wide=1.0, brow=.5, lid=.3); mouth(c, HX - 30, HY - 30, 170, "flat", t)


def s0(c, t, d):   # F This moon is hiding more water than Earth.
    TH = wi(0, 3, .8); TW = wi(0, 5, 1.4); TE = wi(0, 7, 2.38)
    hook_shot(c, t, bow=(t - .35) / .3 if t > .35 else 0)
    if t < 1: ring_pulse(c, HX, HY, 560, t, col=CYAN)
    if t > .2: chip(c, "REAL PHOTO", 210, 1110, t - .2, size=42, bg=INK, fg=CYAN, edge=CYAN)
    if t > TW - .1:
        for j in range(10):
            q = (t * .8 + j / 10) % 1; c.set_source_rgba(.35, .7, 1, (1 - q) * .9); c.arc(HX - 380 + j * 85, HY - 200 + 380 * q, 14, 0, 2 * math.pi); c.fill()
        chip(c, "OCEAN INSIDE?!", 780, 1040, t - TW + .1, size=46, bg=OCEAN, fg=WHITE, edge=CYAN)
    if t > TE - .2: e = eout((t - TE + .2) / .4); earth(c, lerp(-150, 190, e), 520, 110); chip(c, "EARTH", lerp(-150, 190, e), 665, t - TE + .2, size=38, bg=CYAN, fg=INK)
    sticker(c, "MORE WATER THAN EARTH?!", W / 2, 1234, 104, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Unboxing time! It's... a giant ice ball.
    TI = wi(1, 2, 1.6); TC = wi(1, 5, 2.9); background(c, t, dim=.8); deco(c, .06)
    lid = (t - TI + .1) / .4 if t > TI - .1 else 0
    gift_box(c, W / 2, 1000, 1.25, t, lid=lid, shake=1.0 if t < TI - .1 else 0)
    if t > TI - .1:
        q = eout((t - TI + .1) / .6); eur(c, W / 2, lerp(1000, 700, q), lerp(80, 300, q), glow=.4)
        confetti(c, t - TI, seed=3, n=50) if t - TI < 1.2 else None
    if t > TC - .1: frost(c, t, min(1, (t - TC + .1) / .4) * .7)
    if t < TI - .1: sticker(c, "UNBOXING TIME!", W / 2, 1234, 128, t + .1, bg=GREEN2, fg=WHITE, outline=YELLOW, ang=.03)
    else: sticker(c, "A GIANT ICE BALL?!" if t > TC - .15 else "IT'S...", W / 2, 1234, 112 if t > TC - .15 else 130, t - TC + .15 if t > TC - .15 else t - TI + .1, bg=CYAN, fg=INK, outline=PINK, ang=-.03)


CX, CY, CR = 500, 860, 440


def s2(c, t, d):   # F That's just the wrapping. Europa's ice shell is up to fifteen miles thick.
    TE = wi(2, 4, 1.6); TF = wi(2, 10, 3.4); background(c, t, dim=.85)
    if t < TE - .15:
        eur(c, CX + 40, CY, CR, glow=.3); ribbon_bow(c, CX + 40, CY, CR, 1.0, t)
        arrow(c, 900, 470, 760, 600, col=YELLOW, w=16); chip(c, "THE WRAPPING", 760, 420, t, size=56, bg=YELLOW, fg=INK)
        sticker(c, "JUST THE WRAPPING!", W / 2, 1234, 116, t + .1, bg=PINK, ang=-.03)
    else:
        tt = t - TE + .15; cutaway(c, CX, CY, CR, tt / .5, t, hi="ice")
        chip(c, "ICE SHELL", 820, 470, tt - .2, size=56, bg=WHITE, fg=INK, edge=CYAN)
        if t > TF - .15:
            q = eout((t - TF + .15) / .5); height_bar(c, 990, 420, 720, q, t)
            text(c, f"{int(round(15 * q))} MILES", 900, 820, 70, col=YELLOW, stroke=10)
        sticker(c, "UP TO 15 MILES THICK!" if t > TF - .15 else "ICE SHELL", W / 2, 1234, 106 if t > TF - .15 else 130, t - TF + .15 if t > TF - .15 else tt, bg=CYAN, fg=INK, outline=PINK, ang=.03)
        tag(c, "NASA: ice shell 10-15 miles (15-25 km) thick · layers drawn, not to scale", tt, x=40)
        return
    tag(c, CRED, t, x=40)


def s3(c, t, d):   # M Who wrapped this, a glacier?
    TG = wi(3, 4, 1.21); background(c, t, dim=.8); deco(c, .05)
    ex = 540 if t < TG - .1 else lerp(540, 300, eout((t - TG + .1) / .4)); er = 380 if t < TG - .1 else lerp(380, 260, eout((t - TG + .1) / .4))
    eur(c, ex, 820, er, glow=.3); tape_strips(c, ex, 820, er, t / .9)
    if t > TG - .1: glacier(c, 760, 900, .85, t, k=(t - TG + .1) / .3)
    sticker(c, "A GLACIER?!" if t > TG - .1 else "WHO WRAPPED THIS?!", W / 2, 1234, 130 if t > TG - .1 else 112, t - TG + .1 if t > TG - .1 else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.04)


def s4(c, t, d):   # F Underneath: a salty ocean up to a hundred miles deep, with maybe twice the water of all Earth's oceans!
    TS = wi(4, 2, 1.0); TH = wi(4, 7, 2.6); TT = wi(4, 12, 4.4) - .1; TO = wi(4, 17, 5.6)
    background(c, t, dim=.85)
    if t < TT:
        cutaway(c, CX, CY, CR, 1.0, t, hi="ocean")
        chip(c, "SALTY OCEAN", 800, 470, t, size=56, bg=OCEAN, fg=WHITE, edge=CYAN)
        if t > TS - .1:   # salt shaker sprinkling into the ocean band
            sx, sy = 860, 610 + 10 * math.sin(t * 9); c.save(); c.translate(sx, sy); c.rotate(2.5)
            c.set_source_rgb(1, 1, 1); rrect(c, -40, -70, 80, 140, 20); c.fill(); c.set_source_rgb(*COREC); rrect(c, -44, -90, 88, 34, 12); c.fill(); c.restore()
            for j in range(12): q = (t * 1.5 + j / 12) % 1; c.set_source_rgba(1, 1, 1, 1 - q); c.arc(sx - 40 - 60 * q + 10 * (j % 3), sy + 40 + 140 * q, 5, 0, 2 * math.pi); c.fill()
        if t > TH - .15:
            q = eout((t - TH + .15) / .5); height_bar(c, 990, 420, 760, q, t)
            text(c, f"{int(round(100 * q))} MILES", 880, 860, 68, col=YELLOW, stroke=10)
        sticker(c, "UP TO 100 MILES DEEP!" if t > TH - .15 else "SALTY OCEAN!", W / 2, 1234, 106 if t > TH - .15 else 126, t - TH + .15 if t > TH - .15 else t + .1, bg=OCEAN, fg=WHITE, outline=YELLOW, ang=-.03)
        tag(c, "NASA: ocean 40-100 miles (60-150 km) deep · layers drawn, not to scale", t, x=40)
    else:
        tt = t - TT; k1 = back(min(1, tt / .35)); k2 = back(min(1, max(0, (tt - .35) / .35)))
        def drop(x, y, r, lab, k, col):
            if k <= 0: return
            r *= k; g = cairo.RadialGradient(x - r * .35, y - r * .35, r * .1, x, y, r); g.add_color_stop_rgb(0, .55, .85, 1); g.add_color_stop_rgb(1, *col)
            c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill(); c.set_source_rgba(1, 1, 1, .5); c.set_line_width(14); c.arc(x, y, r * .78, 3.7, 4.5); c.stroke()
            text(c, lab, x, y + r + 64, 42, col=WHITE, stroke=10)
        drop(700, 720, 260, "EUROPA'S OCEAN", k1, OCEAN)
        if k2 > 0: drop(280, 800, 206, "ALL EARTH'S OCEANS", k2, hexc("2A5FB8")); earth(c, 280, 520, 60 * k2)
        if tt > .1: burst(c, "2X!", 880, 420, 120, tt - .1)
        sticker(c, "MAYBE 2X EARTH'S OCEANS!", W / 2, 1234, 98, tt, bg=PINK, ang=.03)
        tag(c, "NASA: may hold twice as much water as Earth's global ocean · water volumes to scale", tt, x=40)


def s5(c, t, d):   # M Twice?! I got socks.
    TG = wi(5, 1, 1.1); background(c, t, dim=.8); deco(c, .06)
    if t < TG - .1:
        burst(c, "TWICE?!", W / 2, 800, 260, t + .1, bg=YELLOW, fg=INK)
        sticker(c, "TWICE?!", W / 2, 1234, 140, t + .1, bg=PINK, ang=-.04)
    else:
        tt = t - TG + .1; q = eout(tt / .45)
        sock(c, 380, lerp(-300, 760, q), 1.25, -.25, GREEN2); sock(c, 700, lerp(-500, 820, eout((tt - .1) / .45)), 1.25, .3, PINK)
        gift_tag(c, 760, 460, 1.0, "TO: ME", t)
        sticker(c, "I GOT SOCKS.", W / 2, 1234, 132, tt, bg=INK, fg=YELLOW, outline=PINK, ang=.03)


def s6(c, t, d):   # F And NASA's Europa Clipper is on the way. It arrives in twenty thirty.
    TC = wi(6, 2, .7); TA = wi(6, 9, 2.6) - .1; background(c, t, dim=.85)
    img_box(c, "clipper.png", 40, 330, 1000, 770, fx=.5, fy=.48, zoom=1.08 + .04 * t, edge=CYAN, a=1.0)
    chip(c, "NASA'S EUROPA CLIPPER", W / 2, 380, t, size=56, bg=INK, fg=CYAN, edge=CYAN)
    if t > TC - .1 and t < TA: chip(c, "BIGGER THAN A BASKETBALL COURT!", W / 2, 1040, t - TC + .1, size=44, bg=YELLOW, fg=INK)
    if t > TA: tracking(c, W / 2, 800, .98, t, .25, k=(t - TA) / .3, status="ON THE WAY")
    sticker(c, "ARRIVES IN 2030" if t > TA else "ON THE WAY!", W / 2, 1234, 122, t - TA if t > TA else t + .1, bg=GREEN2, fg=WHITE, outline=YELLOW, ang=-.03)
    tag(c, "JPL: launched Oct 2024, reaches Jupiter Apr 2030 · Art: NASA/JPL-Caltech" if t > TA else "Artist's concept: NASA/JPL-Caltech (PIA26433)", t, x=40)


def s7(c, t, d):   # M Five and a half years shipping?!
    TS = wi(7, 5, 1.27); background(c, t, dim=.8); deco(c, .05)
    q = ease(t / 1.6); tracking(c, W / 2, 640, .95, t, .25 + .05 * q, status="IN TRANSIT")
    yr = 2024 + int(min(6, t / 1.6 * 6)); fl = (t / 1.6 * 6) % 1 if t < 1.6 else 0
    cal_page(c, 300, 1050, .9, yr, fl); chip(c, "1.8 BILLION MILES", 740, 1000, t, size=46, bg=PINK, fg=WHITE)
    if t > TS - .1: stamp(c, "SLOW SHIPPING!", 600, 1110, t - TS + .1, col=RED2, size=96)
    sticker(c, "5½ YEARS SHIPPING?!", W / 2, 1234, 116, t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
    tag(c, "JPL: 1.8 billion miles, 5½ years to Jupiter", t, x=40)


def s8(c, t, d):   # F Follow Space Scandals! Tomorrow: the planet where it snows sunscreen.
    TT = wi(8, 3, 1.4); TP = wi(8, 5, 2.2); TS = wi(8, 8, 3.2); background(c, t)
    if t < TT - .1:
        eur(c, 540, 860, 380, glow=.3); ribbon_bow(c, 540, 860, 380, 1.0, t); eyes(c, 520, 780, 140, 0, 0, wide=1.0)
        sticker(c, "FOLLOW", W / 2, 1100, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t, y=470, size=70)
    else:
        tt = t - TT + .1; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        if t < TP - .1: text(c, "?", W / 2, 960, 320 * back(min(1, tt / .3)), col=CYAN, stroke=14)
        else:
            sun_planet(c, 540, 860, 300, t, k=(t - TP + .1) / .35); chip(c, "ILLUSTRATION", 220, 600, t - TP, size=36, bg=INK, fg=CYAN, edge=CYAN)
            if t > TS - .1: flakes(c, t, (140, 520, 800, 700), n=46); bottle(c, 860, 1000, .9 * back(min(1, (t - TS + .1) / .3)), t)
            sticker(c, "IT SNOWS SUNSCREEN?!" if t > TS - .1 else "A PLANET WHERE...", W / 2, 1234, 108, t - TS + .1 if t > TS - .1 else t - TP + .1, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Next: Kepler-13Ab (NASA Hubble, 2017) · drawn", tt, x=60)


def s9(c, t, d):   # M Meanwhile, Europa? Still hiding the good stuff.
    TS = wi(9, 2, 1.2); hook_shot(c, t + 3, face=True)
    if t > TS - .1:
        for j in range(10):
            q = (t * .8 + j / 10) % 1; c.set_source_rgba(.35, .7, 1, (1 - q) * .8); c.arc(HX - 380 + j * 85, HY - 200 + 380 * q, 12, 0, 2 * math.pi); c.fill()
        sticker(c, "STILL HIDING THE GOOD STUFF...", W / 2, 1234, 86, t - TS + .1, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the planet where it snows sunscreen", W / 2, 1200, 38, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = ()
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .35), ("ding", .6), ("bubble", a(0, 5)), ("whoosh", a(0, 7, -.2))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("tick", s[1] + .2), ("tick", s[1] + .5), ("tick", s[1] + .8), ("pop", a(1, 2)), ("ding", a(1, 2, .1)), ("hiss", a(1, 5))]
    ev += [("whoosh", a(2, 4, -.15)), ("tick", a(2, 10)), ("ding", a(2, 12))]
    ev += [("crack", s[3] + .1), ("pop", a(3, 4))]
    ev += [("bubble", a(4, 2)), ("tick", a(4, 7)), ("ding", a(4, 9)), ("boom", a(4, 12, -.1)), ("pop", a(4, 17))]
    ev += [("pop", s[5] + .05), ("whoosh", a(5, 1)), ("trombone", a(5, 3))]
    ev += [("whoosh", s[6] + .1), ("ding", a(6, 3)), ("pop", a(6, 9, -.1))]
    ev += [("tick", s[7] + .3), ("tick", s[7] + .6), ("tick", s[7] + .9), ("thunk", a(7, 5))]
    ev += [("pop", a(8, 0)), ("ding", a(8, 3)), ("pop", a(8, 5)), ("ding", a(8, 8))]
    ev += [("whoosh", s[9] + .05), ("bubble", a(9, 3)), ("pop", s[NSC] + .3)]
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
