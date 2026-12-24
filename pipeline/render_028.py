"""Orbit Gossip 028 — Space Scandals: "NIGHT ROUTINE" — Kepler-13Ab, the planet where it snows sunscreen (skincare-influencer format).
Facts: NASA Science / Hubble 26 Oct 2017 "Hubble Observes Exoplanet That Snows Sunscreen" (Beatty et al., Penn State): dayside "nearly 5,000 degrees
Fahrenheit"; tidally locked, "the other side is in permanent darkness"; "Powerful winds carry the titanium oxide gas around to the colder nighttime side",
where it condenses into flakes and "precipitates as snow"; "the sunscreen (titanium oxide) precipitation only happens on the planet's permanent nighttime
side"; "strong surface gravity — six times greater than Jupiter's" "pulls the titanium oxide snow out of the upper atmosphere and traps it in the lower
atmosphere"; 1,730 light-years away. Teaser: NASA "Valles Marineris: The Grand Canyon of Mars" (about 2,400 mi long vs the Grand Canyon's ~500 mi).
Images: k13.png + jup.png = cut from NASA/ESA/A. Feild (STScI) "Kepler-13Ab compared with five solar-system planets" (STScI hp1736b; NASA illustration,
Jupiter from Hubble); mars.png = PIA00003 Valles Marineris hemisphere (NASA/JPL-Caltech/USGS, Viking). Phone, bottle, routine card, faces = drawn.
usage (work dir with meta.json + script_el.json): python render_028.py stills <prefix> t1 t2 ... | python render_028.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag, sweat
from render_027 import bottle, flakes, RED2, GREEN2
_img = R._img
CRED = "Illustration: NASA, ESA & A. Feild (STScI)"
NIGHTC = hexc("0B0820"); WHITE2 = hexc("F7F7FF")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def k13(c, x, y, r, a=1.0, glow=.35, night=0.0):
    """NASA illustration of Kepler-13Ab (day side on the right). k13.png: centre (470, 470), radius 466"""
    if r < 6: return
    if glow:
        g = cairo.RadialGradient(x, y, r * .95, x, y, r * 1.28); g.add_color_stop_rgba(0, 1, .7, .35, glow * a); g.add_color_stop_rgba(1, 1, .5, .3, 0)
        c.set_source(g); c.arc(x, y, r * 1.28, 0, 2 * math.pi); c.fill()
    S = _img("k13.png"); k = r / 466
    c.save(); c.translate(x, y); c.scale(k, k); c.translate(-470, -470)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
    if night > 0:   # deepen the night half (left) — the side facing away from its star
        c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip()
        g = cairo.LinearGradient(x - r, 0, x + r * .2, 0); g.add_color_stop_rgba(0, *NIGHTC, .82 * night); g.add_color_stop_rgba(.75, *NIGHTC, .55 * night); g.add_color_stop_rgba(1, *NIGHTC, 0)
        c.set_source(g); c.rectangle(x - r, y - r, 2 * r, 2 * r); c.fill(); c.restore()


def jup(c, x, y, r, a=1.0):
    if r < 6: return
    S = _img("jup.png"); k = r / 298; c.save(); c.translate(x, y); c.scale(k, k); c.translate(-302, -302)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def night_flakes(c, t, x, y, r, n=34, seed=5, a=1.0):
    """snowflakes falling only over the left (night) half of the planet"""
    c.save(); c.arc(x, y, r * 1.02, 0, 2 * math.pi); c.clip(); c.rectangle(x - r, y - r, r * 1.05, 2 * r); c.clip()
    flakes(c, t, (x - r, y - r, r * 1.05, 2 * r), n=n, seed=seed); c.restore()


def moon_icon(c, x, y, r, a=1.0):
    c.save(); c.set_source_rgba(*YELLOW, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*NIGHTC, a); c.arc(x + r * .45, y - r * .25, r * .85, 0, 2 * math.pi); c.fill(); c.restore()


def sun_icon(c, x, y, r, t, a=1.0):
    c.save(); c.translate(x, y); c.rotate(t * .8); c.set_source_rgba(*YELLOW, a); c.set_line_width(r * .18); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(8): an = j * math.pi / 4; c.move_to(r * 1.3 * math.cos(an), r * 1.3 * math.sin(an)); c.line_to(r * 1.75 * math.cos(an), r * 1.75 * math.sin(an))
    c.stroke(); c.arc(0, 0, r, 0, 2 * math.pi); c.fill(); c.restore()


def phone(c, x, y, s, t, k=1.0):
    """original phone frame with a 'LIVE' skincare stream"""
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(s * e, s * e)
    c.set_source_rgba(0, 0, 0, .45); rrect(c, -330, -560, 680, 1140, 80); c.fill()
    c.set_source_rgb(*INK); rrect(c, -340, -580, 680, 1140, 80); c.fill()
    c.set_source_rgb(*hexc("2A1650")); rrect(c, -310, -550, 620, 1080, 60); c.fill()
    c.set_source_rgb(*INK); rrect(c, -80, -540, 160, 36, 18); c.fill()
    c.restore()


def live_ui(c, x, y, s, t, likes):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*RED2); rrect(c, -280, -500, 130, 56, 14); c.fill(); text(c, "LIVE", -215, -458, 38, col=WHITE)
    c.set_source_rgba(0, 0, 0, .5); rrect(c, -135, -500, 170, 56, 14); c.fill(); text(c, f"{likes:,}", -50, -458, 34, col=WHITE)
    c.restore()


def hearts_up(c, t, x, y, n=10, seed=2):
    rng = np.random.default_rng(seed)
    for j in range(n):
        q = (t * .7 + rng.random()) % 1; xx = x + 40 * math.sin(t * 3 + j) + rng.random() * 60; yy = y - 520 * q; r = 22 + 14 * rng.random()
        heart(c, xx, yy, r, PINK if j % 2 else hexc("FF7AB8"), a=1 - q)


def routine_card(c, x, y, s, t, k, step):
    """original 'NIGHT ROUTINE' checklist"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.rotate(-.04); c.scale(s * e, s * e)
    c.set_source_rgba(0, 0, 0, .4); rrect(c, -385, -305, 790, 630, 40); c.fill()
    c.set_source_rgb(*CREAM); rrect(c, -400, -320, 800, 630, 40); c.fill()
    c.set_source_rgb(*hexc("3B1C7A")); rrect(c, -400, -320, 800, 110, 40); c.fill(); c.rectangle(-400, -260, 800, 50); c.fill()
    moon_icon(c, -320, -265, 32); text(c, "MY NIGHT ROUTINE", 30, -245, 56, col=WHITE)
    rows = ("1. CLEANSER", "2. SERUM", "3. SUNSCREEN")
    for j, rw in enumerate(rows):
        yy = -120 + j * 135
        c.set_source_rgb(*INK); c.set_line_width(7); c.rectangle(-350, yy - 45, 64, 64); c.stroke()
        if step > j:
            c.set_source_rgb(*GREEN2 if j < 2 else RED2); c.set_line_width(12); c.move_to(-342, yy - 15); c.line_to(-322, yy + 8); c.line_to(-290, yy - 52); c.stroke()
        text(c, rw, -250, yy + 12, 62, col=RED2 if j == 2 and step > 2 else INK, align="left")
    if step > 2: text(c, "?!", 300, 160, 90, col=RED2, stroke=8)
    c.restore()


def wind_arrows(c, x, y, r, t, k=1.0):
    """curved wind streaks from the day side (right) round to the night side (left), carrying TiO 'sunscreen' grains"""
    if k <= 0: return
    for j, dy in enumerate((-.62, -.15, .32)):
        c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
        yy = y + dy * r; ph = (t * 1.2 + j * .33) % 1
        c.set_source_rgba(*CYAN, .9 * min(1, k * 2)); c.set_line_width(14)
        x0 = x + r * .75; x1 = x - r * .75 * min(1, k * 1.5)
        c.move_to(x0, yy); c.curve_to(x0 - r * .4, yy - 70, x1 + r * .4, yy - 70, x1, yy); c.stroke()
        c.move_to(x1 + 34, yy - 30); c.line_to(x1, yy); c.line_to(x1 + 34, yy + 26); c.stroke()
        for m in range(3):   # white grains riding the wind
            q = (ph + m / 3) % 1
            if q > min(1, k * 1.5): continue
            u = 1 - q; bx = (u ** 3) * x0 + 3 * u * u * q * (x0 - r * .4) + 3 * u * q * q * (x1 + r * .4) + q ** 3 * x1
            by = (u ** 3) * yy + 3 * u * u * q * (yy - 70) + 3 * u * q * q * (yy - 70) + q ** 3 * yy
            c.set_source_rgb(1, 1, 1); c.arc(bx, by, 12, 0, 2 * math.pi); c.fill()
        c.restore()


def atmo_panel(c, x, y, w, h, t, k, drop=0.0, trap=0.0):
    """atmosphere cross-section: snow sinks from the upper atmosphere and gets trapped low down"""
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.scale(e, e); c.translate(-w / 2, -h / 2)
    g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, *hexc("1B1450")); g.add_color_stop_rgb(1, *hexc("7A2E3A"))
    c.set_source(g); rrect(c, 0, 0, w, h, 30); c.fill()
    c.set_source_rgba(1, 1, 1, .6); c.set_line_width(4); c.set_dash([18, 14]); c.move_to(20, h * .42); c.line_to(w - 20, h * .42); c.stroke(); c.set_dash([])
    text(c, "UPPER ATMOSPHERE", w / 2, 60, 40, col=WHITE, stroke=6); text(c, "LOWER ATMOSPHERE", w / 2, h - 30, 40, col=YELLOW, stroke=6)
    rng = np.random.default_rng(9)
    for j in range(26):
        x0 = 40 + rng.random() * (w - 80); y0 = 90 + rng.random() * h * .3; y1 = h * .62 + rng.random() * h * .25
        yy = lerp(y0, y1, eout(min(1, drop * (1 + .6 * rng.random())))) + 6 * math.sin(t * 3 + j)
        rr = 12 + 6 * rng.random(); c.set_source_rgb(1, 1, 1); c.set_line_width(4)
        for a_ in range(3): an = a_ * math.pi / 3 + t; c.move_to(x0 - rr * math.cos(an), yy - rr * math.sin(an)); c.line_to(x0 + rr * math.cos(an), yy + rr * math.sin(an))
        c.stroke()
    if trap > 0:   # cage bars drop over the lower layer
        q = eout(min(1, trap)); c.set_source_rgba(*hexc("C9CED8"), .95); c.set_line_width(14)
        for j in range(7): xx = 40 + j * (w - 80) / 6; c.move_to(xx, h * .5); c.line_to(xx, h * .5 + (h * .45) * q); c.stroke()
        c.move_to(30, h * .5); c.line_to(w - 30, h * .5); c.stroke()
    c.restore()


HX, HY, HR = 540, 900, 450


def hook_shot(c, t, face=False, night=0.0):
    background(c, t); y = HY + 6 * math.sin(t * 1.3); r = HR * (1 + .012 * t)
    k13(c, HX, y, r, night=night)
    night_flakes(c, t, HX, y, r)
    if face: eyes(c, HX - 20, y - 110, 180, -.3, .2, wide=1.0, lid=.35, brow=-.3); mouth(c, HX - 20, y - 10, 180, "flat", t)


def s0(c, t, d):   # F This planet has sunscreen snow... that only falls at night.
    TS = wi(0, 3, 1.2); TN = wi(0, 9, 3.9)
    nk = min(1, max(0, (t - TN + .2) / .4))
    background(c, t); y = HY + 6 * math.sin(t * 1.3); r = HR * (1 + .012 * t)
    k13(c, HX, y, r, night=nk)
    if t > TS - .2: night_flakes(c, t, HX, y, r, n=int(14 + 26 * min(1, (t - TS + .2) / .6)))
    if t < 1: ring_pulse(c, HX, y, 480, t, col=YELLOW)
    if t > .2: chip(c, "NASA ILLUSTRATION", 250, 1110, t - .2, size=40, bg=INK, fg=CYAN, edge=CYAN)
    if t > .4: bottle(c, 880, 560, .95 * back(min(1, (t - .4) / .3)), t)
    if t > TN - .2:
        moon_icon(c, 200, 560, 54); chip(c, "NIGHT SIDE ONLY", 300, 660, t - TN + .2, size=44, bg=NIGHTC, fg=YELLOW, edge=YELLOW)
    sticker(c, "IT SNOWS SUNSCREEN?!", W / 2, 1234, 108, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED, t - .2, x=40)


def s1(c, t, d):   # M Oh great. A skincare influencer.
    TA = wi(1, 2, 1.19); background(c, t, dim=.8); deco(c, .06)
    phone(c, W / 2, 820, .92, t, k=t / .3)
    k13(c, W / 2, 800, 250, glow=.2); ring_light(c, W / 2, 800, 300, t, a=min(1, t / .3))
    live_ui(c, W / 2, 820, .92, t, int(1200 + t * 3100))
    hearts_up(c, t, 760, 1200)
    if t > TA - .1: chip(c, "GRWM: NIGHT ROUTINE", W / 2, 1075, t - TA + .1, size=46, bg=PINK, fg=WHITE, edge=YELLOW)
    sticker(c, "A SKINCARE INFLUENCER?!" if t > TA - .1 else "OH GREAT.", W / 2, 1234, 104 if t > TA - .1 else 130, t - TA + .1 if t > TA - .1 else t + .1, bg=YELLOW, fg=INK, outline=PINK, ang=.03)


def s2(c, t, d):   # F Kepler-thirteen-A-b. Its day side? Nearly five thousand degrees!
    TD = wi(2, 2, 2.17) - .1; TF = wi(2, 5, 3.0) - .1; background(c, t, dim=.85)
    x, y, r = 470, 820, 400
    k13(c, x, y, r, night=.6 if t > TD else 0)
    if t < TD:
        chip(c, "KEPLER-13Ab", W / 2, 360, t, size=64, bg=INK, fg=YELLOW, edge=PINK)
        chip(c, "1,730 LIGHT-YEARS AWAY", W / 2, 1050, t - .4, size=46, bg=PURPLE, fg=WHITE, edge=CYAN)
        sticker(c, "KEPLER-13Ab", W / 2, 1234, 120, t + .1, bg=PINK, ang=-.03)
    else:
        tt = t - TD; sun_icon(c, 980, 420, 46, t, a=min(1, tt / .3)); arrow(c, 930, 500, 800, 640, col=YELLOW, w=16, k=min(1, tt / .3))
        chip(c, "DAY SIDE", 830, 360, tt, size=56, bg=YELLOW, fg=INK); chip(c, "ALWAYS FACES ITS STAR", 300, 360, tt - .3, size=38, bg=INK, fg=WHITE, edge=YELLOW)
        if t > TF:
            v = min(5000, 5000 * eout((t - TF) / .8)); thermo(c, 930, 1000, 420, v / 5, t - TF)
            c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip(); c.set_source_rgba(1, .45, .1, .25 * min(1, (t - TF) / .6) * (.8 + .2 * math.sin(t * 9))); c.paint(); c.restore()
            text(c, f"{int(v):,}°F", 330, 1090, 84, col=YELLOW, stroke=12)
        sticker(c, "NEARLY 5,000°F!" if t > TF else "ITS DAY SIDE?", W / 2, 1234, 116, t - TF if t > TF else tt, bg=hexc("FF6A1A") if t > TF else YELLOW, fg=WHITE if t > TF else INK, outline=YELLOW if t > TF else PINK, ang=.03)
        tag(c, "NASA/Hubble: dayside nearly 5,000°F · " + CRED, tt, x=40)
        return
    tag(c, CRED, t, x=40)


def s3(c, t, d):   # M That's the side that needs sunscreen!
    TN = wi(3, 4, .95); background(c, t, dim=.8); deco(c, .05)
    x, y, r = 520, 820, 360; k13(c, x, y, r, night=.6)
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip(); c.set_source_rgba(1, .4, .1, .22 + .08 * math.sin(t * 10)); c.paint(); c.restore()
    eyes(c, x + 60, y - 70, 170, .4, -.2, wide=1.1, brow=.4); mouth(c, x + 60, y + 20, 170, "o", t)
    sweat(c, x + 250, y - 200, 1.0, t); sweat(c, x - 160, y - 240, .8, t + .4)
    if t > TN - .15:
        q = back(min(1, (t - TN + .15) / .3)); bottle(c, 900, 1050, 1.1 * q, t)
        for j in range(8):   # squirt arcing onto the day side
            p = (t * 2 + j / 8) % 1; c.set_source_rgba(1, 1, .95, .95 * (1 - p)); c.arc(lerp(860, 760, p), 960 - 260 * p + 200 * p * p, 16, 0, 2 * math.pi); c.fill()
    sticker(c, "NEEDS SUNSCREEN!" if t > TN - .15 else "THAT'S THE SIDE...", W / 2, 1234, 118, t - TN + .15 if t > TN - .15 else t + .1, bg=PINK, ang=-.04)


def s4(c, t, d):   # F Winds blow the titanium oxide to the night side... and it snows.
    TT = wi(4, 3, 1.0) - .1; TN = wi(4, 6, 2.0) - .1; TS = wi(4, 10, 3.67) - .15
    background(c, t, dim=.85); x, y, r = 540, 820, 400
    k13(c, x, y, r, night=1.0)
    text(c, "NIGHT", x - 230, y - 300, 54, col=WHITE, stroke=10); text(c, "DAY", x + 240, y - 300, 54, col=YELLOW, stroke=10)
    wind_arrows(c, x, y, r, t, k=t / 1.2)
    chip(c, "WINDS!", 860, 400, t, size=56, bg=CYAN, fg=INK)
    if t > TT: chip(c, "TITANIUM OXIDE (THE SUNSCREEN STUFF)", W / 2, 1130, t - TT, size=40, bg=WHITE, fg=INK, edge=CYAN)
    if t > TN: moon_icon(c, x - 330, y - 360, 44, a=min(1, (t - TN) / .3))
    if t > TS: night_flakes(c, t, x, y, r, n=44); burst(c, "SNOW!", 220, 1000, 120, t - TS)
    sticker(c, "AND IT SNOWS!" if t > TS else ("TO THE NIGHT SIDE..." if t > TN else "WINDS BLOW IT..."), W / 2, 1234, 112, t - TS if t > TS else (t - TN if t > TN else t + .1), bg=PINK if t > TS else NIGHTC, fg=WHITE, outline=YELLOW, ang=-.03)
    tag(c, "NASA/Hubble: winds carry titanium oxide to the night side; it snows", t, x=40)


def s5(c, t, d):   # M Sunscreen at night. Bold routine.
    TB = wi(5, 3, 1.9) - .1; background(c, t, dim=.6); deco(c, .05)
    moon_icon(c, 900, 420, 70); k13(c, 230, 520, 150, night=1.0, glow=.15)
    eyes(c, 230, 480, 120, .5, .3, wide=1.0, lid=.45); mouth(c, 230, 540, 120, "flat", t)
    routine_card(c, 560, 900, 1.0, t, t / .3, step=min(3, int(t / .35) + 1))
    if t > TB: stamp(c, "BOLD.", 720, 1100, t - TB, col=RED2, size=120)
    sticker(c, "BOLD ROUTINE." if t > TB else "SUNSCREEN AT NIGHT?!", W / 2, 1234, 120, t - TB if t > TB else t + .1, bg=INK, fg=YELLOW, outline=PINK, ang=.03)


def s6(c, t, d):   # F Then gravity, six times Jupiter's, drags the snow down and traps it.
    TS = wi(6, 2, 1.35) - .1; TD = wi(6, 5, 2.9) - .1; TT = wi(6, 9, 4.5) - .1
    background(c, t, dim=.85)
    if t < TD:
        k13(c, 640, 760, 330, glow=.25)
        if t < TS:
            for j in range(3):   # gravity arrows pulling inwards
                an = j * 2 * math.pi / 3 + t; c.set_source_rgba(*YELLOW, .9); c.set_line_width(14)
                c.move_to(640 + 460 * math.cos(an), 760 + 460 * math.sin(an)); c.line_to(640 + 360 * math.cos(an), 760 + 360 * math.sin(an)); c.stroke()
            sticker(c, "GRAVITY...", W / 2, 1234, 130, t + .1, bg=PURPLE, fg=WHITE, outline=YELLOW, ang=-.03)
        else:
            tt = t - TS; jup(c, 230, 560, 140 * back(min(1, tt / .3))); chip(c, "JUPITER", 230, 760, tt, size=40, bg=INK, fg=WHITE, edge=CYAN)
            burst(c, "6X!", 880, 420, 130, tt - .2)
            sticker(c, "6X JUPITER'S GRAVITY!", W / 2, 1234, 108, tt, bg=PINK, ang=.03)
        tag(c, "NASA/Hubble: gravity 6x Jupiter's · " + CRED, t, x=40)
    else:
        tt = t - TD; atmo_panel(c, W / 2, 800, 900, 760, t, tt / .3, drop=tt / 1.0, trap=(t - TT) / .3 if t > TT else 0)
        arrow(c, 990, 520, 990, 980, col=YELLOW, w=18, k=min(1, tt / .4))
        if t > TT: stamp(c, "TRAPPED!", 560, 1060, t - TT, col=RED2, size=120)
        sticker(c, "AND TRAPS IT!" if t > TT else "DRAGS THE SNOW DOWN!", W / 2, 1234, 110, t - TT if t > TT else tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "NASA/Hubble: gravity pulls the snow down and traps it", tt, x=40)


def s8(c, t, d):   # F Follow Space Scandals! Tomorrow: the canyon that makes the Grand Canyon look tiny.
    TT = wi(8, 3, 1.4) - .1; TG = wi(8, 9, 3.2) - .1; background(c, t)
    if t < TT:
        k13(c, 540, 860, 360, glow=.3); night_flakes(c, t, 540, 860, 360); eyes(c, 560, 780, 150, 0, 0, wide=1.0)
        sticker(c, "FOLLOW", W / 2, 1100, 140, t + .1, bg=PINK, ang=-.04); series_banner(c, t, y=470, size=70)
    else:
        tt = t - TT; sticker(c, "TOMORROW", W / 2, 340, 110, tt, bg=PINK, ang=-.05); series_banner(c, tt - .25, y=470, size=60)
        img_box(c, "mars.png", 60, 540, 960, 600, fx=.44, fy=.6, zoom=1.6 + .05 * tt, edge=CYAN, a=min(1, tt / .3))
        chip(c, "REAL PHOTO: MARS", 260, 590, tt - .1, size=38, bg=INK, fg=CYAN, edge=CYAN)
        if t > TG:
            c.set_source_rgba(*YELLOW, .9); c.set_line_width(10); c.save(); c.translate(560, 870); c.rotate(.08); c.scale(1, .22); c.arc(0, 0, 330 * eout(min(1, (t - TG) / .4)), 0, 2 * math.pi); c.restore(); c.stroke()
        sticker(c, "GRAND CANYON = TINY?!" if t > TG else "A CANYON THAT...", W / 2, 1234, 106, t - TG if t > TG else tt, bg=YELLOW, fg=INK, outline=PINK, ang=-.03)
        tag(c, "Next: Valles Marineris · Viking: NASA/JPL-Caltech/USGS (PIA00003)", tt, x=60)


def s9(c, t, d):   # M Meanwhile, Kepler-thirteen-A-b? Still snowing sunscreen in the dark.
    TS = wi(9, 2, 2.52) - .1; hook_shot(c, t + 3, face=True, night=1.0)
    moon_icon(c, 200, 560, 54)
    if t > TS: sticker(c, "STILL SNOWING SUNSCREEN...", W / 2, 1234, 92, t - TS, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the canyon that makes the Grand Canyon look tiny", W / 2, 1200, 31, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = ()
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .4), ("ding", .6), ("bubble", a(0, 3)), ("pop", a(0, 9, -.2))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("ding", a(1, 2)), ("pop", s[1] + .5)]
    ev += [("whoosh", a(2, 2, -.1)), ("tick", a(2, 5)), ("hiss", a(2, 5, .2)), ("ding", a(2, 5, .8))]
    ev += [("pop", a(3, 4, -.15)), ("splash", a(3, 4))]
    ev += [("whoosh", s[4] + .1), ("whoosh", a(4, 6, -.1)), ("bubble", a(4, 10, -.15))]
    ev += [("tick", s[5] + .35), ("tick", s[5] + .7), ("trombone", s[5] + 1.05), ("thunk", a(5, 3, -.1))]
    ev += [("whoosh", s[6] + .1), ("boom", a(6, 2, -.1)), ("whoosh", a(6, 5, -.1)), ("clank", a(6, 9, -.1))]
    ev += [("pop", s[8] + .05), ("ding", a(8, 3)), ("pop", a(8, 9))]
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
