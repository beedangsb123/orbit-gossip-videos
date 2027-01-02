"""Orbit Gossip profile, YouTube banner, Facebook cover. python make_brand.py jupiter_map.jpg carina.png outdir
Planet surface: NASA/JPL/Space Science Institute Cassini map (PIA07782), recoloured blue (logo art, not a real planet). Sky: Webb Carina Nebula, NASA, ESA, CSA, STScI."""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pipeline')); from photoplanet import Planet
jm, sky, out = sys.argv[1:4]; F = '/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
a = cv2.imread(jm)[:, :, ::-1].astype(np.float32); g = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32); lo, hi = np.percentile(g, (3, 99)); k = np.clip((g - lo) / (hi - lo), 0, 1) ** .9
ramp = np.array([(10, 36, 120), (22, 96, 214), (62, 176, 255), (226, 248, 255)], np.float32); x = k * 3; i = np.minimum(x.astype(int), 2); f = (x - i)[..., None]; cv2.imwrite(out + '/_map.png', (ramp[i] * (1 - f) + ramp[i + 1] * f)[:, :, ::-1]); P = Planet(out + '/_map.png')
SKY = cv2.imread(sky)[:, :, ::-1]


def bg(w, h, y0, zoom, dark):
    W = int(SKY.shape[1] / zoom); H = int(W * h / w); b = SKY[int(y0):int(y0) + H, (SKY.shape[1] - W) // 2:(SKY.shape[1] - W) // 2 + W]; assert b.shape[0] == H, b.shape
    b = cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32); l = b.mean(2, keepdims=True); b = l + (b - l) * 1.1; b = b * np.array([.86, .62, 1.12], np.float32) + np.array([14, 0, 34], np.float32); return np.clip(b * dark, 0, 255)


def ring(fr, cx, cy, r, front):
    """glossy pink ring; the back half is drawn before the planet, the front half after"""
    H, W = fr.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); an = np.radians(-24); X, Y = xx - cx, yy - cy; u = X * np.cos(an) + Y * np.sin(an); v = (-X * np.sin(an) + Y * np.cos(an)) / .30; d = np.hypot(u, v) / r
    c, hw = 1.60, .135; t = (d - c) / hw; aa = np.clip((1 - np.abs(t)) * hw * r * .30, 0, 1); side = (v > 0) if front else (v <= 0); m = (aa * side)[..., None]
    sh = .74 + .30 * np.cos(t * 1.9 + .5) + .28 * np.exp(-((t + .35) / .22) ** 2); 
    if not front: sh = sh * .62
    col = np.stack([255 * sh, 62 * sh + 70 * np.clip(sh - 1, 0, 1), 158 * sh + 60 * np.clip(sh - 1, 0, 1)], -1); gl = np.exp(-np.clip(np.abs(d - c) - hw, 0, 9) / .10)[..., None] * side[..., None] * .33
    fr = fr + np.array([255, 50, 160], np.float32) * gl * (1 - m); return np.clip(fr * (1 - m) + np.clip(col, 0, 255) * m, 0, 255)


def mark(fr, cx, cy, r, spin=2.2):
    H, W = fr.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); fr = fr + np.array([40, 110, 255], np.float32) * (np.exp(-np.clip(np.hypot(xx - cx, yy - cy) / r - 1, 0, 9) / .28) * .55)[..., None]
    fr = ring(np.clip(fr, 0, 255), cx, cy, r, False); fr = P.draw(fr.astype(np.float32), cx, cy, r, spin, light=(-.55, -.45, .72), rim=(120, 200, 255), ambient=.10, gain=1.5); fr = ring(np.asarray(fr, np.float32), cx, cy, r, True)
    im = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)); S = 3; L = Image.new('RGBA', (W * S, H * S)) if W <= 1100 else None; S = S if L else 1; L = L or Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    R = r * S; x0, y0, x1, y1 = cx * S + .12 * R, cy * S - 1.62 * R, cx * S + 1.42 * R, cy * S - .74 * R; tail = [(x0 + .34 * R, y1 - .12 * R), (x0 + .74 * R, y1 - .12 * R), (x0 + .24 * R, y1 + .34 * R)]; o = .055 * R
    d.rounded_rectangle((x0 - o, y0 - o, x1 + o, y1 + o), .34 * R + o, (18, 8, 40, 255)); d.polygon([(tail[0][0] - o * 1.2, tail[0][1]), (tail[1][0] + o * 1.6, tail[1][1]), (tail[2][0] - o, tail[2][1] + o * 1.8)], (18, 8, 40, 255))
    d.polygon(tail, (255, 62, 158, 255)); d.rounded_rectangle((x0, y0, x1, y1), .34 * R, (255, 62, 158, 255)); d.rounded_rectangle((x0 + .1 * R, y0 + .06 * R, x1 - .1 * R, y0 + .26 * R), .1 * R, (255, 128, 194, 255))
    for j in (-1, 0, 1): q = (x0 + x1) / 2 + j * .36 * R; w = .115 * R; yc = (y0 + y1) / 2 + .04 * R; d.ellipse((q - w, yc - w, q + w, yc + w), (255, 255, 255, 255))
    im.paste(L.resize((W, H), Image.LANCZOS), (0, 0), L.resize((W, H), Image.LANCZOS)); return im


def words(im, x, y, size, sub, anchor='l'):
    d = ImageDraw.Draw(im); f1, f2 = ImageFont.truetype(F % 'Bold', size), ImageFont.truetype(F % 'Bold', sub); st = max(3, size // 11)
    for j, (t, c) in enumerate((('ORBIT', (255, 255, 255)), ('GOSSIP', (255, 92, 176)))): d.text((x, y + j * size * .95), t, c, f1, stroke_width=st, stroke_fill=(18, 8, 40))
    t = 'True space stories. Told like gossip.'; b = d.textbbox((x, y + size * 2.28), t, f2); p = sub * .5; d.rounded_rectangle((b[0] - p, b[1] - p * .8, b[2] + p, b[3] + p * .8), sub * .7, (18, 8, 40)); d.text((x, y + size * 2.28), t, (255, 255, 255), f2); return im


w = 1080; fr = bg(w, w, 0, 2000 / 1158, .62); im = mark(fr, 500, 612, 262); im.save(out + '/orbit-gossip-profile.png')
fr = bg(2560, 1440, 20, 1.0, .80); im = mark(fr, 870, 745, 108); words(im, 1120, 558, 128, 37).save(out + '/orbit-gossip-youtube-banner.jpg', quality=93)
fr = bg(1640, 720, 230, 1.0, .80); im = mark(fr, 470, 385, 138); words(im, 800, 165, 150, 38).save(out + '/orbit-gossip-facebook-cover.jpg', quality=94)
os.remove(out + '/_map.png')
