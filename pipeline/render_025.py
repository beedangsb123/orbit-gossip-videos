"""Orbit Gossip 025 — Space Scandals: "PULLED OVER" — Neptune, the windiest planet, gets a traffic stop.
Facts: NASA Science "Neptune: Facts" (windiest world; supersonic winds; frozen-methane clouds at more than 1,200 mph; "Great Dark Spot" of 1989 large enough
to contain Earth, "has since disappeared"); NASA SVS 11349 (faster than the speed of sound); WMO record gust 253 mph (Tropical Cyclone Olivia, Barrow Island,
1996); NASA/JPL PIA01492 + PIA01142 ("fast moving bright feature called Scooter"); JPL "Neptune's Stormy Disposition" (Great Dark Spot nearly the size of
Earth; Hubble found it had vanished). Teaser: Triton (NASA Science: only large moon that orbits opposite to its planet's rotation).
Images: nepd.png = PIA01492 (Voyager 2, disc, brightened, enhanced color); scoot.png = PIA01142; gds.png = PIA00052; hst.png = PIA01285 (Hubble, 1994);
hurr.png = ISS007-E-14883 Hurricane Isabel; earthd.png = GSFC e002131; triton.png = PIA00317. Cop, signs, scooter, posters = drawn.
usage (work dir with meta.json + script_el.json): python render_025.py stills <prefix> t1 t2 ... | python render_025.py full [a b out.mp4]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_019 as R
from render_019 import *
from render_021 import eyes, mouth, deco, sticker, tag
_img = R._img
CRED = "Neptune: NASA/JPL, Voyager 2 (enhanced color)"
RED2 = hexc("FF2F45"); BLUE2 = hexc("2F6BFF"); ASPH = hexc("2C2740"); SIGNY = hexc("FFC928"); NAVYC = hexc("1B2A5C")


def wi(i, j, dflt=0.0):
    try: return META[i]["words"][j][1]
    except Exception: return dflt


def pic(c, name, x, y, r, R0, rot=0.0, a=1.0):
    S = _img(name); k = r / R0; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2)
    c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()


def nept(c, x, y, r, rot=0.0, glow=.45):
    g = cairo.RadialGradient(x, y, r * .95, x, y, r * 1.28); g.add_color_stop_rgba(0, .3, .6, 1, glow); g.add_color_stop_rgba(1, .3, .6, 1, 0)
    c.set_source(g); c.arc(x, y, r * 1.28, 0, 2 * math.pi); c.fill(); pic(c, "nepd.png", x, y, r, 592, rot)


def lights(c, t, a=.28):
    """red / blue police wash from both sides"""
    ph = int(t * 5) % 2
    for s_, col in ((0, RED2 if ph else BLUE2), (W, BLUE2 if ph else RED2)):
        g = cairo.RadialGradient(s_, 760, 40, s_, 760, 760); g.add_color_stop_rgba(0, *col, a * 2); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.paint()


def cop(c, x, y, r, t, talk=False):
    """original character: a little gray moon in a police cap, sunglasses and mustache"""
    g = cairo.RadialGradient(x - r * .3, y - r * .3, r * .1, x, y, r); g.add_color_stop_rgb(0, *hexc("E4E2EA")); g.add_color_stop_rgb(1, *hexc("8A8798"))
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    for dx, dy, q in ((-.55, .4, .13), (.6, .35, .1), (.3, .72, .12), (-.2, .8, .07)): c.set_source_rgba(.35, .33, .42, .5); c.arc(x + dx * r, y + dy * r, q * r, 0, 2 * math.pi); c.fill()
    # sunglasses
    c.set_source_rgb(*INK); c.set_line_width(r * .06); c.move_to(x - r * .85, y - r * .22); c.line_to(x + r * .85, y - r * .22); c.stroke()
    for s_ in (-1, 1):
        c.save(); c.translate(x + s_ * r * .36, y - r * .1); c.scale(1.15, .9); c.arc(0, 0, r * .27, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*INK); c.fill()
        c.set_source_rgba(*(RED2 if (int(t * 5) + (s_ > 0)) % 2 else BLUE2), .75); c.arc(x + s_ * r * .36 - r * .08, y - r * .17, r * .08, 0, 2 * math.pi); c.fill()
    # mustache + mouth
    if talk: c.set_source_rgb(*INK); c.save(); c.translate(x, y + r * .5); c.scale(1, .5 + .5 * abs(math.sin(t * 14))); c.arc(0, 0, r * .13, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*hexc("5A3A28")); c.move_to(x, y + r * .2); c.curve_to(x + r * .3, y + r * .14, x + r * .45, y + r * .3, x + r * .55, y + r * .42); c.curve_to(x + r * .3, y + r * .46, x + r * .1, y + r * .42, x, y + r * .34)
    c.curve_to(x - r * .1, y + r * .42, x - r * .3, y + r * .46, x - r * .55, y + r * .42); c.curve_to(x - r * .45, y + r * .3, x - r * .3, y + r * .14, x, y + r * .2); c.fill()
    # cap
    c.save(); c.translate(x, y - r * .62); c.rotate(-.06)
    c.set_source_rgb(*NAVYC); c.move_to(-r * .78, 0); c.curve_to(-r * 1.15, -r * .5, -r * .5, -r * .68, 0, -r * .72); c.curve_to(r * .5, -r * .68, r * 1.15, -r * .5, r * .78, 0); c.close_path(); c.fill()
    c.set_source_rgb(*INK); rrect(c, -r * .8, -r * .1, r * 1.6, r * .2, r * .06); c.fill(); c.move_to(-r * .8, r * .06); c.curve_to(-r * .4, r * .34, r * .4, r * .34, r * .8, r * .06); c.close_path(); c.fill()
    c.set_source_rgb(*YELLOW); c.move_to(0, -r * .6)
    for j in range(1, 10): rr = r * (.17 if j % 2 == 0 else .08); an = -math.pi / 2 + j * math.pi / 5; c.line_to(math.cos(an) * rr, -r * .43 + math.sin(an) * rr)
    c.close_path(); c.fill(); c.restore()


def radar(c, x, y, v, t, size=130, col=None):
    """roadside radar speed display"""
    c.set_source_rgb(*hexc("55506A")); c.rectangle(x - 12, y + 80, 24, 190); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, x - 230, y - 165, 460, 300, 26); c.fill(); c.set_source_rgb(*INK); rrect(c, x - 205, y - 75, 410, 185, 14); c.fill()
    text(c, "YOUR SPEED", x, y - 100, 50, col=INK); text(c, f"{int(v):,}", x, y + 62, size, col=col or (RED2 if int(t * 6) % 2 or v < 1190 else YELLOW))


def road(c, t, y=1010, h=270, speed=1.0):
    c.set_source_rgb(*ASPH); c.rectangle(0, y, W, h); c.fill(); c.set_source_rgb(*hexc("4B4466")); c.rectangle(0, y, W, 12); c.fill()
    for j in range(-1, 7): c.set_source_rgb(*YELLOW); c.rectangle(j * 220 - (t * 900 * speed) % 220, y + h * .5, 120, 16); c.fill()


def sign_school(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*hexc("8D8AA0")); c.rectangle(-13, 100, 26, 420); c.fill()
    c.set_source_rgb(*SIGNY); c.move_to(0, -330); c.line_to(210, -190); c.line_to(210, 40); c.line_to(-210, 40); c.line_to(-210, -190); c.close_path(); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()
    text(c, "SCHOOL", 0, -110, 82, col=INK); text(c, "ZONE", 0, -20, 82, col=INK)
    c.set_source_rgb(1, 1, 1); rrect(c, -190, 65, 380, 250, 18); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    text(c, "SPEED LIMIT", 0, 125, 46, col=INK); text(c, "250", 0, 272, 160, col=INK)
    for s_ in (-1, 1):
        on = (int(t * 4) + (s_ > 0)) % 2; c.set_source_rgb(*(YELLOW if on else hexc("7A5A10"))); c.arc(s_ * 250, 0, 34, 0, 2 * math.pi); c.fill()
    c.restore()


def kid(c, x, y, r, t, col, ph):
    """tiny planet kid with a backpack, hopping over the crossing"""
    y -= abs(math.sin(t * 7 + ph)) * 34
    c.set_source_rgb(*PINK); rrect(c, x - r * 1.35, y - r * .5, r * .9, r * 1.2, r * .25); c.fill(); c.set_source_rgb(*col); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    eyes(c, x, y, r, .5, 0, wide=1.0); c.set_source_rgb(*INK); c.set_line_width(r * .08); c.arc(x, y + r * .25, r * .25, .2, math.pi - .2); c.stroke()


def scooter(c, x, y, s, t, scared=False):
    """the cloud Scooter on a kick scooter"""
    y += 6 * math.sin(t * 22); c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*PINK); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-190, 190); c.line_to(150, 190); c.line_to(205, -70); c.stroke(); c.set_line_width(14); c.move_to(165, -78); c.line_to(245, -62); c.stroke()
    for wx in (-190, 165):
        c.set_source_rgb(*INK); c.arc(wx, 222, 40, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*CYAN); c.arc(wx, 222, 18, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.move_to(wx, 222); c.line_to(wx + math.cos(t * 20) * 34, 222 + math.sin(t * 20) * 34); c.stroke()
    c.set_source_rgb(*hexc("CFE6FF")); c.set_line_width(16); c.move_to(-40, 90); c.line_to(-60, 180); c.move_to(20, 90); c.line_to(30, 180); c.move_to(90, 20); c.line_to(195, -65); c.stroke()
    cloud(c, 0, 10, 1.25, col=(.93, .97, 1.0)); eyes(c, 10, 20, 95, -.6 if scared else .5, 0, wide=1.15 if scared else .95); mouth(c, 10, 30, 95, "o" if scared else "flat"); c.restore()


def licence(c, x, y, k, t):
    if k <= 0: return
    e = back(min(1, k)); c.save(); c.translate(x, y); c.rotate(-.05); c.scale(e, e)
    c.set_source_rgba(0, 0, 0, .4); rrect(c, -390, -215, 800, 450, 30); c.fill(); c.set_source_rgb(*CREAM); rrect(c, -400, -230, 800, 450, 30); c.fill()
    c.set_source_rgb(*BLUE2); rrect(c, -400, -230, 800, 90, 30); c.fill(); c.rectangle(-400, -180, 800, 40); c.fill(); text(c, "NEPTUNE DRIVER LICENSE", 0, -165, 48, col=WHITE)
    c.set_source_rgb(*hexc("7FB2FF")); rrect(c, -370, -115, 260, 300, 18); c.fill(); cloud(c, -240, 50, .8, col=(.95, .98, 1)); eyes(c, -235, 55, 62, 0, 0)
    for j, (a_, b_) in enumerate((("NAME", "SCOOTER"), ("CLASS", "CLOUD"), ("HAIR", "FLUFFY"))):
        text(c, a_, -80, -70 + j * 98, 28, col=PURPLE, align="left"); text(c, b_, -80, -22 + j * 98, 52, col=INK, align="left")
    c.restore()


def hubble_t(c, x, y, s, t):
    """drawn space telescope with searching beam"""
    c.save(); c.translate(x, y); c.rotate(.5 + .12 * math.sin(t * 3)); c.scale(s, s)
    g = cairo.LinearGradient(150, 0, 700, 0); g.add_color_stop_rgba(0, 1, 1, .7, .5); g.add_color_stop_rgba(1, 1, 1, .7, 0); c.set_source(g); c.move_to(150, -60); c.line_to(700, -200); c.line_to(700, 200); c.line_to(150, 60); c.close_path(); c.fill()
    for s_ in (-1, 1): c.set_source_rgb(*hexc("2F6BFF")); rrect(c, -80, s_ * 150 - 55, 130, 110, 8); c.fill(); c.set_source_rgb(*hexc("AAB4D0")); c.set_line_width(8); c.move_to(-15, 0); c.line_to(-15, s_ * 100); c.stroke()
    c.set_source_rgb(*hexc("D5DAE6")); rrect(c, -150, -62, 300, 124, 18); c.fill(); c.set_source_rgb(*hexc("8E97AE")); c.rectangle(-60, -62, 14, 124); c.rectangle(40, -62, 14, 124); c.fill(); c.set_source_rgb(*INK); c.rectangle(138, -50, 14, 100); c.fill(); c.restore()


def poster(c, x, y, s, t):
    c.save(); c.translate(x, y); c.rotate(-.03); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, .45); c.rectangle(-300, -430, 630, 900); c.fill(); c.set_source_rgb(*hexc("F1DDB0")); c.rectangle(-315, -450, 630, 900); c.fill()
    text(c, "WANTED", 0, -325, 128, col=hexc("5A2A12")); img_box(c, "gds.png", -260, -280, 520, 440, fx=.5, fy=.47, zoom=1.0, r=8, edge=hexc("5A2A12"))
    text(c, "GREAT DARK SPOT", 0, 235, 58, col=hexc("5A2A12")); text(c, "SIZE: ABOUT ONE EARTH", 0, 305, 42, col=INK); text(c, "LAST SEEN: 1989", 0, 370, 48, col=RED2); c.restore()


HX, HY, HR = 540, 790, 440


def hook_shot(c, t, sp=1.0):
    background(c, t); nept(c, HX, HY + 8 * math.sin(t * 1.4), HR * (1 + .012 * t), rot=.02 * t)
    wind_streaks(c, t, region=(0, 430, W, 720), n=26, a=.85, speed=sp)


def s0(c, t, d):   # F This planet has winds over 1,200 miles an hour.
    TW = wi(0, 3, 1.05); TN = wi(0, 5, 1.97); TH = wi(0, 8, 3.53)
    hook_shot(c, t)
    if t < 1: ring_pulse(c, HX, HY, HR + 10, t, col=CYAN)
    if t > .2: chip(c, "REAL PHOTO", 200, 1105, t - .2, size=42, bg=INK, fg=CYAN, edge=CYAN)
    if t > .4:
        e = back(min(1, (t - .4) / .3)); c.save(); c.translate(815, 520); c.scale(.72 * e, .72 * e); radar(c, 0, 0, 1200 * ease((t - .4) / (TN - .1)), t); c.restore()
    if t > TW - .1 and t < TN: chip(c, "WINDIEST PLANET", 300, 480, t - TW + .1, size=46, bg=CYAN, fg=INK)
    if t > TN - .1: lights(c, t, .2 * min(1, (t - TN + .1) / .2)); stamp(c, "SPEEDING!", 300, 500, t - TN + .1, col=YELLOW, size=88)
    sticker(c, "1,200 MPH WINDS?!", W / 2, 1234, 122, t + .5, bg=PINK, ang=-.04)
    if t > .6: series_banner(c, t - .6, y=312)
    tag(c, CRED + " · NASA Science: over 1,200 mph", t - .2, x=40)


def s1(c, t, d):   # M Sir, do you know how fast you were going?
    TK = wi(1, 3, 1.19); TG = wi(1, 8, 2.31); background(c, t, dim=.8); road(c, t, speed=max(0, 1 - t / .6)); lights(c, t, .3)
    x = lerp(760, 330, eout(t / .5)); nept(c, x, 770, 285); eyes(c, x, 770, 285, .8, 0, wide=1.05, brow=-.2); mouth(c, x, 770, 285, "wavy")
    for j in range(3): q = (t * 1.3 + j / 3) % 1; c.set_source_rgba(.7, .9, 1, 1 - q); c.arc(x - 210 - 30 * j, 560 + 130 * q, 13, 0, 2 * math.pi); c.fill()
    e = eout((t - .1) / .35); cx = lerp(1300, 820, e)
    g = cairo.LinearGradient(cx - 100, 0, 380, 0); g.add_color_stop_rgba(0, 1, 1, .7, .55); g.add_color_stop_rgba(1, 1, 1, .7, .08); c.set_source(g); c.move_to(cx - 130, 960); c.line_to(280, 560); c.line_to(280, 1000); c.close_path(); c.fill()
    cop(c, cx, 870, 185, t, talk=True); c.set_source_rgb(*INK); c.save(); c.translate(cx - 165, 960); c.rotate(.25); rrect(c, -50, -24, 120, 48, 12); c.fill(); c.restore()
    if t > TK - .1: chip(c, "CLOCKED: 1,200+ MPH", W / 2, 420, t - TK + .1, size=60, bg=RED2, fg=WHITE, edge=YELLOW)
    sticker(c, "HOW FAST?!" if t > TG - .5 else "PULLED OVER!", W / 2, 1234, 128, t - TG + .5 if t > TG - .5 else t, bg=INK, fg=YELLOW, outline=PINK, ang=.03)


def s2(c, t, d):   # F Faster than sound! Earth's wildest hurricane gust was about 250.
    TS = wi(2, 2, .84); TE = wi(2, 3, 1.8) - .1; TN = wi(2, 8, 4.04)
    if t < TE:
        background(c, t, dim=.8); lx = 300 + 90 * t; bx = lerp(-200, 760, eout(t / .75))
        for j in range(5):                                          # sound waves crawling
            c.set_source_rgba(*CYAN, .9 - .15 * j); c.set_line_width(12); c.arc(lx - 90 - j * 46, 560, 60 + j * 12, -.8, .8); c.stroke()
        chip(c, "SOUND", lx + 90, 560, t + .1, size=56, bg=CYAN, fg=INK)
        wind_streaks(c, t, region=(0, 720, W, 340), n=22, a=.9, speed=1.6); nept(c, bx, 890, 190); eyes(c, bx, 890, 190, .8, 0, brow=.3)
        if t > TS - .1:
            for j in range(3): c.set_source_rgba(1, 1, 1, .8 - .2 * j); c.set_line_width(14); c.move_to(bx - 60 - j * 90, 640 + j * 20); c.line_to(bx + 220 - j * 70, 890); c.line_to(bx - 60 - j * 90, 1140 - j * 20); c.stroke()
            burst(c, "BOOM!", 250, 900, 150, t - TS + .1)
        sticker(c, "FASTER THAN SOUND!", W / 2, 1234, 116, t + .1, bg=PINK, ang=-.04); tag(c, "NASA: supersonic winds, faster than the speed of sound", t, x=50)
    else:
        tt = t - TE; background(c, t); img_box(c, "hurr.png", 40, 290, 1000, 1090, fx=.55 - .02 * tt, fy=.5, zoom=1.02 + .05 * tt, edge=CYAN)
        chip(c, "REAL HURRICANE, FROM SPACE", W / 2, 370, tt, size=46, bg=INK, fg=CYAN, edge=CYAN)
        v = 253 * ease((tt - .3) / max(.4, TN - TE - .3))
        if t > TN - .1:                                             # bars: Earth vs Neptune
            q = ease((t - TN + .1) / .35)
            for yy, lab, w_, col in ((620, "EARTH", 175, CYAN), (800, "NEPTUNE", 840, PINK)): c.set_source_rgba(*INK, .75); rrect(c, 110, yy, 860, 110, 20); c.fill(); c.set_source_rgb(*col); rrect(c, 120, yy + 10, max(40, w_ * q), 90, 14); c.fill(); text(c, lab, 140, yy - 14, 50, col=WHITE, align="left", stroke=8)
            text(c, "253", 320, 695, 64, col=WHITE, align="left", stroke=8); text(c, "1,200+", 700, 878, 72, col=WHITE, stroke=8)
        else: c.save(); c.translate(W / 2, 720); radar(c, 0, 0, v, t, size=150, col=CYAN); c.restore()
        sticker(c, "ABOUT 250 MPH" if t > TN - .1 else "EARTH'S RECORD...", W / 2, 1234, 122, t - TN + .1 if t > TN - .1 else tt, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        tag(c, "WMO: 253 mph gust, Cyclone Olivia, 1996 · Photo: NASA (Hurricane Isabel, 2003)", tt, x=40)


def s3(c, t, d):   # M 250? On Neptune, that's a school zone.
    TN = wi(3, 2, 1.56); TS = wi(3, 5, 2.6); background(c, t, dim=.8); nept(c, 880, 420, 250, glow=.3); road(c, t, y=1010, h=280, speed=0)
    for j in range(6): c.set_source_rgba(1, 1, 1, .9); c.rectangle(480 + j * 95, 1030, 52, 220); c.fill()
    if t < TN - .1:
        cop(c, 380, 790, 230, t, talk=True); bubble_text(c, "250?", 700, 560, t, size=120)
    else:
        tt = t - TN + .1; sign_school(c, 270, 700, .95 * back(min(1, tt / .3)), t)
        for j, col in enumerate((hexc("FF9A5A"), hexc("7FE0A0"), hexc("FFD75A"))): kid(c, lerp(1250, 560, min(1, tt / 1.5)) + j * 165, 1040, 62, t, col, j)
        cop(c, 900, 800, 120, t, talk=True)
    sticker(c, "THAT'S A SCHOOL ZONE!" if t > TS - .15 else "250?!", W / 2, 1234, 104 if t > TS - .15 else 130, t - TS + .15 if t > TS - .15 else t, bg=SIGNY, fg=INK, outline=PINK, ang=-.03)


SCX, SCY = 397 * 1.6, 620 * 1.6


def s4(c, t, d):   # F One speedy cloud is even nicknamed Scooter.
    TC = wi(4, 2, .79); TK = wi(4, 5, 1.59); TS = wi(4, 6, 2.15); background(c, t)
    z = 1 + .9 * ease((t - .1) / (TC + .2)); S = _img("scoot.png"); k = 1090 / S.get_height() * z; tx, ty = 400, 760      # keep Scooter at (tx,ty) once zoomed
    fx = lerp(.42, (SCX + (540 - tx) / k) / S.get_width(), min(1, (z - 1) / .9)); fy = lerp(.5, (SCY + (835 - ty) / k) / S.get_height(), min(1, (z - 1) / .9))
    img_box(c, "scoot.png", 40, 290, 1000, 1090, fx=fx, fy=fy, zoom=z, edge=CYAN)
    if t > TC - .05: q = eout((t - TC + .05) / .3); c.set_source_rgb(*YELLOW); c.set_line_width(12); c.arc(tx, ty, 200 - 70 * q, 0, 2 * math.pi * q); c.stroke(); chip(c, "REAL PHOTO, 1989", 285, 370, t - TC, size=42, bg=INK, fg=CYAN, edge=CYAN)
    if t > TK - .1: arrow(c, 640, 560, 510, 690, col=YELLOW, w=18, k=eout((t - TK + .1) / .25)); chip(c, "HI, I'M SCOOTER", 710, 520, t - TK + .1, size=56, bg=YELLOW, fg=INK)
    if t > TS - .25: scooter(c, lerp(-250, 790, eout((t - TS + .25) / .6)), 900, .95, t)
    sticker(c, "SCOOTER!" if t > TS - .1 else "ONE SPEEDY CLOUD...", W / 2, 1234, 134 if t > TS - .1 else 106, t - TS + .1 if t > TS - .1 else t, bg=PINK, ang=-.04)
    tag(c, "NASA/JPL, Voyager 2 (PIA01142 'Neptune Scooter')", t, x=50)


def s5(c, t, d):   # M Scooter?! License and registration!
    TL = wi(5, 1, 1.35); TR = wi(5, 3, 2.07); background(c, t, dim=.8); road(c, t, speed=0); lights(c, t, .3)
    if t < TL - .1: scooter(c, 340, 830, 1.05, t * .3, scared=True); cop(c, lerp(1250, 800, eout(t / .3)), 800, 210, t, talk=True); text(c, "?!", 575, 560, 150 * back(min(1, t / .3)), col=YELLOW, stroke=14)
    else:
        tt = t - TL + .1; scooter(c, 260, 1000, .7, t * .3, scared=True); cop(c, 850, 960, 165, t, talk=True); licence(c, W / 2, 610, tt / .3, t)
        if t > TR - .05: stamp(c, "EXPIRED: 1989", 640, 730, t - TR + .05, col=RED2, size=84)
    sticker(c, "LICENSE & REGISTRATION!" if t > TL - .1 else "SCOOTER?!", W / 2, 1234, 94 if t > TL - .1 else 134, t - TL + .1 if t > TL - .1 else t, bg=INK, fg=YELLOW, outline=PINK, ang=.03)


def s6(c, t, d):   # F Then there's a storm about as big as Earth. But when Hubble went looking, it was gone!
    TB = wi(6, 4, 1.29); TE = wi(6, 8, 2.44); TU = wi(6, 9, 3.01) - .05; TG = wi(6, 16, 4.85)
    if t < TU:
        background(c, t); img_box(c, "gds.png", 40, 290, 1000, 1090, fx=.5, fy=.47, zoom=1.0 + .06 * t, edge=PINK); chip(c, "REAL PHOTO, 1989", 285, 370, t - .1, size=42, bg=INK, fg=CYAN, edge=CYAN)
        if t > TB: e = ease((t - TB) / (TE - TB)); pic(c, "earthd.png", lerp(1250, 560, e), 765, 215, 300, rot=-.6 * (1 - e)); 
        if t > TE - .1: c.set_source_rgb(*YELLOW); c.set_line_width(12); c.arc(560, 765, 232, 0, 2 * math.pi * eout((t - TE + .1) / .3)); c.stroke()
        sticker(c, "AS BIG AS EARTH!" if t > TE - .1 else "THE GREAT DARK SPOT", W / 2, 1234, 122 if t > TE - .1 else 104, t - TE + .1 if t > TE - .1 else t, bg=PINK, ang=-.04)
        tag(c, "Storm: NASA/JPL, Voyager 2 · Earth: NASA · sizes approximate", t, x=50)
    else:
        tt = t - TU; background(c, t, dim=.85); r = 330; pic(c, "hst.png", 600, 810, r, 400); hubble_t(c, 190, 480, .8, t)
        chip(c, "REAL HUBBLE PHOTO, 1994", 700, 390, tt, size=46, bg=INK, fg=CYAN, edge=CYAN)
        if t < TG - .1: mx = 600 + 190 * math.cos(tt * 4); my = 810 + 130 * math.sin(tt * 5.3)
        else: mx, my = 600, 800
        c.set_source_rgba(1, 1, 1, .18); c.arc(mx, my, 105, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*YELLOW); c.set_line_width(16); c.arc(mx, my, 105, 0, 2 * math.pi); c.stroke(); c.set_line_width(26); c.move_to(mx + 76, my + 76); c.line_to(mx + 165, my + 165); c.stroke()
        if t > TG - .1: text(c, "?", mx, my + 60, 170 * back(min(1, (t - TG + .1) / .25)), col=RED2, stroke=12)
        sticker(c, "GONE!" if t > TG - .1 else "HUBBLE LOOKED...", W / 2, 1234, 150 if t > TG - .1 else 116, t - TG + .1 if t > TG - .1 else tt, bg=YELLOW, fg=INK, outline=PINK, ang=.03)
        tag(c, "NASA/JPL/STScI, Hubble, 1994: the Great Dark Spot had vanished", tt, x=50)


def s7(c, t, d):   # M It fled the scene?!
    TF = wi(7, 1, .25); background(c, t, dim=.8); deco(c, .06); lights(c, t, .3); poster(c, 400, 770, .92 * back(min(1, (t + .1) / .25)), t); cop(c, 860, 950, 165, t, talk=True)
    sticker(c, "FLED THE SCENE?!", W / 2, 1234, 126, t - TF + .1, bg=RED2, ang=-.04); tag(c, "Joke poster · storm photo: NASA/JPL, Voyager 2", t, x=60)


def wrong_way(c, x, y, s):
    c.save(); c.translate(x, y); c.rotate(.05); c.scale(s, s); c.set_source_rgb(*hexc("D31F33")); rrect(c, -230, -140, 460, 280, 24); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(12); c.stroke()
    text(c, "WRONG", 0, -15, 108, col=WHITE); text(c, "WAY", 0, 98, 108, col=WHITE); c.restore()


def s8(c, t, d):   # F Tomorrow on Space Scandals: the moon going the wrong way.
    TM = wi(8, 5, 2.18); TW = wi(8, 8, 3.06); background(c, t)
    c.set_source_rgba(1, 1, 1, .35); c.set_line_width(6); c.set_dash([26, 20]); c.save(); c.translate(W / 2, 830); c.scale(1, .3); c.arc(0, 0, 470, 0, 2 * math.pi); c.restore(); c.stroke(); c.set_dash([])
    nept(c, 300, 650, 120, glow=.4)
    if t < TM - .15:
        for j in range(3): x = (200 + j * 330 + t * 420) % (W + 200) - 100; arrow(c, x - 90, 1050, x + 90, 1050, col=CYAN, w=20)
        text(c, "?", W / 2 + 110, 930, 300 * back(min(1, t / .3)), col=CYAN, stroke=14)
    else:
        e = back(min(1, (t - TM + .15) / .35)); S = _img("triton.png"); k = .56 * e; tx = 640 - 26 * (t - TM); c.save(); c.translate(tx, 850); c.scale(k, k); c.translate(-S.get_width() / 2, -S.get_height() / 2); c.set_source_surface(S, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
        chip(c, "REAL PHOTO", 820, 1100, t - TM, size=40, bg=INK, fg=CYAN, edge=CYAN); arrow(c, 380, 1090, 150, 1090, col=PINK, w=26, k=eout((t - TM) / .4))
    if t > TW - .1: wrong_way(c, 820, 650, .8 * back(min(1, (t - TW + .1) / .25)))
    sticker(c, "TOMORROW", W / 2, 340, 110, t + .1, bg=PINK, ang=-.05); series_banner(c, t - .35, y=470, size=60)
    if t > TM - .1: sticker(c, "WRONG-WAY MOON?!", W / 2, 1234, 120, t - TM + .1, bg=CYAN, fg=INK, outline=PINK, ang=-.03)
    tag(c, "Next: Triton · Image: NASA/JPL/USGS (Voyager 2)", t - .2, x=60)


def s9(c, t, d):   # M Meanwhile, Neptune? Still speeding.
    TS = wi(9, 2, 1.86); hook_shot(c, t + 3, 1.6); lights(c, t, .28); yy = HY + 8 * math.sin((t + 3) * 1.4)
    eyes(c, HX, yy, HR * .9, .7, 0, wide=.9, lid=0, brow=.4 if t > TS else 0); cop(c, lerp(1300, 940, eout((t - .3) / .5)), 1040, 110, t, talk=True)
    if t > TS - .1: sticker(c, "STILL SPEEDING...", W / 2, 1234, 122, t - TS + .1, bg=PINK, ang=-.04)
    else: sticker(c, "MEANWHILE...", W / 2, 1234, 116, t + .05, bg=INK, fg=YELLOW, outline=PINK, ang=.03)
    series_banner(c, t - .1, y=312); tag(c, CRED, t - .2, x=40)


def s_end(c, t, d):
    background(c, t); end_card_logo(c, t, W / 2, 700, 250, LOGO); sticker(c, "FOLLOW", W / 2, 1060, 110, t - .3, ang=-.04)
    if t > .5: text(c, "Tomorrow: the moon going the wrong way", W / 2, 1200, 42, col=YELLOW, stroke=8, alpha=ease((t - .5) / .3))
    if t > .7: text(c, "@orbit.gossip · Space Scandals", W / 2, 1290, 40, col=WHITE, stroke=8, alpha=ease((t - .7) / .3))


R.NO_FLASH = (5,)
R.SCENES.clear(); R.SCENES.update({0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, NSC: s_end})


def events():
    s = ST; a = lambda i, j, off=0.0: s[i] + wi(i, j) + off
    ev = [("whoosh", .05), ("pop", .42), ("ding", .6), ("pop", a(0, 3)), ("thunk", a(0, 5))]
    ev += [("pop", ST[o]) for o in ORDER[1:]]
    ev += [("scratch", s[1] + .05), ("ding", a(1, 3)), ("thunk", a(1, 8, -.45))]
    ev += [("whoosh", s[2] + .1), ("boom", a(2, 2)), ("whoosh", a(2, 3, -.1)), ("tick", a(2, 5)), ("tick", a(2, 6)), ("ding", a(2, 8))]
    ev += [("pop", a(3, 2)), ("ding", a(3, 5)), ("ding", a(3, 5, .25))]
    ev += [("pop", a(4, 2)), ("pop", a(4, 5)), ("whoosh", a(4, 6, -.25)), ("ding", a(4, 6))]
    ev += [("scratch", s[5] + .1), ("pop", a(5, 1)), ("thunk", a(5, 3))]
    ev += [("whoosh", a(6, 4)), ("thunk", a(6, 8)), ("tick", a(6, 11)), ("tick", a(6, 13)), ("trombone", a(6, 16))]
    ev += [("thunk", a(7, 1)), ("ding", s[8] + .1), ("pop", a(8, 5)), ("clank", a(8, 8)), ("whoosh", s[9] + .05), ("thunk", a(9, 2)), ("pop", s[NSC] + .3)]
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
