"""dustdevil.py (photoreal sample, 2026-12-29) - a ray-marched dust devil to composite over a REAL Mars photo.
Swirling 3-D noise in a leaning, hollow-cored column with a skirt of kicked-up dust, lit from one side with self-shadowing.
It is a computer-made illustration: any shot that uses it needs the on-screen "Illustration" tag.
  D = Devil(seed); rgb, alpha = D.render(w, h, t, R=.., ...)  ->  premultiplied light + opacity, h = full column height in px"""
import numpy as np, numba as nb, cv2

N = 96


def _noise(seed):
    rng = np.random.default_rng(seed); out = np.zeros((N, N, N), np.float32); amp = 1.0
    for o in (3, 6, 12, 24, 48):                       # periodic value noise, 5 octaves
        g = rng.random((o, o, o)).astype(np.float32); x = np.arange(N) * o / N; i = x.astype(int); f = (x - i); f = f * f * (3 - 2 * f); j = (i + 1) % o
        a = g[i] * (1 - f)[:, None, None] + g[j] * f[:, None, None]
        a = a[:, i] * (1 - f)[None, :, None] + a[:, j] * f[None, :, None]
        a = a[:, :, i] * (1 - f)[None, None, :] + a[:, :, j] * f[None, None, :]
        out += amp * a; amp *= 0.62
    out -= out.mean(); out /= out.std(); return (0.5 + 0.2 * out).astype(np.float32)


@nb.njit(fastmath=True, cache=True)
def _s(v, x, y, z):
    x = x % N; y = y % N; z = z % N
    i = int(x); j = int(y); k = int(z); fx = x - i; fy = y - j; fz = z - k
    i %= N; j %= N; k %= N; i1 = (i + 1) % N; j1 = (j + 1) % N; k1 = (k + 1) % N
    a = v[i, j, k] * (1 - fz) + v[i, j, k1] * fz; b = v[i, j1, k] * (1 - fz) + v[i, j1, k1] * fz
    c = v[i1, j, k] * (1 - fz) + v[i1, j, k1] * fz; d = v[i1, j1, k] * (1 - fz) + v[i1, j1, k1] * fz
    return (a * (1 - fy) + b * fy) * (1 - fx) + (c * (1 - fy) + d * fy) * fx


@nb.njit(fastmath=True, cache=True)
def _axis(h, t, lean, sway, ph):
    return lean * h ** 1.25 + sway * (h ** 0.9) * (np.sin(h * 5.1 - t * 0.9 + ph) * 0.6 + np.sin(h * 11.0 - t * 1.7 + ph * 2) * 0.25)


M = 4096                                               # the column's bend, width and thinning by height, looked up instead of worked out for every sample


def _table(t, R, lean, sway, ph):
    h = np.arange(int(1.2 * M) + 2) / M
    return np.stack([_axis(h, t, lean, sway, ph), _axis(h, t * 0.9, 0.0, sway, ph + 1.7), R * (0.38 + 0.95 * h ** 0.55),
                     (1 - np.clip((h - 0.40) / 0.62, 0, 1)) ** 1.4 * (0.34 + 1.25 * np.exp(-h * 4.0))], 1)


@nb.njit(fastmath=True, cache=True)
def _dens(v, tb, x, z, h, t, R, ph, fq, spin, fade, coarse):
    """x across, z depth, h height, all in units of the column HEIGHT; h=0 ground"""
    if h < 0: return 0.0
    if h > 1.02 and coarse: return 0.0
    u = min(h, 1.19) * M; i = int(u); f = u - i; ax = tb[i, 0] * (1 - f) + tb[i + 1, 0] * f; az = tb[i, 1] * (1 - f) + tb[i + 1, 1] * f; Rh = tb[i, 2] * (1 - f) + tb[i + 1, 2] * f; top = tb[i, 3] * (1 - f) + tb[i + 1, 3] * f
    dx = x - ax; dz = z - az; r = np.sqrt(dx * dx + dz * dz); q = r / Rh
    sk = 0.0
    if h < 0.09:
        w = R * 1.75; e = q * Rh / w; sk = np.exp(-e * e * 2.0) * (1 - h / 0.09) ** 3.0
    if q > 1.8 and sk < 0.01: return 0.0
    wall = np.exp(-((q - 0.55) / 0.42) ** 2) + 0.45 * np.exp(-(q / 0.5) ** 2)
    if coarse: return (wall * top * 0.5 + sk * 0.4) * fade
    if (wall * top * 3.3 + sk * 4) * fade < 0.004: return 0.0          # too thin to count, whatever the noise says
    P = 2.6; n = 0.0; n2 = 0.0; n3 = 0.0
    for k in range(2):
        tt = t + k * P / 2; c = np.floor(tt / P); u = tt / P - c; wgt = 1 - abs(2 * u - 1)
        a = -(spin / (0.35 + q)) * (u - 0.5) * P; ca = np.cos(a); sa = np.sin(a); X = (dx * ca - dz * sa) * fq; Z = (dx * sa + dz * ca) * fq; off = c * 17.3 + k * 41.0 + ph * 9
        Y = (h * 0.48 - t * 0.05) * fq
        n += wgt * _s(v, X + off, Y, Z + off * 0.7); n2 += wgt * _s(v, X * 2.7 + off * 1.3, Y * 2.7, Z * 2.7 - off); n3 += wgt * _s(v, X * 7.1 - off, Y * 6.3, Z * 7.1 + off * 1.9)
    m = 0.47 * n + 0.33 * n2 + 0.20 * n3
    ero = 0.20 + 0.22 * q * q + 0.10 * h - 0.10 * np.exp(-h * 9.0)                  # noise eats the edge first: wisps, not a smooth tube
    foot = 1 - np.exp(-(h / (0.010 + 0.022 * max(0.0, n2 - 0.2))) ** 1.5)      # ragged foot, not a cut cylinder
    g = max(0.0, (m - ero) / 0.27) * foot; g = g * g * 0.9; g = g if g < 2.4 else 2.4
    gs = max(0.0, (m - 0.38) / 0.2)
    return (wall * top * g * 1.35 + sk * gs * 1.1) * fade


@nb.njit(fastmath=True, cache=True)
def _march(v, tb, w, hh, H, x0, t, R, lean, sway, ph, fq, spin, fade, k, lx, ly, lz, steps, hmax, pitch):
    out = np.zeros((hh, w, 2), np.float32); zr = R * 2.6 + abs(sway)
    dz = 2 * zr / steps
    for iy in range(hh):
        h0 = hmax - (iy + 0.5) / H
        for ix in range(w):
            x = (ix + 0.5) / H - x0; T = 1.0; L = 0.0; jit = ((ix * 73 + iy * 151) % 97) / 97.0
            ax = _axis(max(h0, 0.0), t, lean, sway, ph)
            if abs(x - ax) > R * 3.0: continue
            for s in range(steps):
                z = zr - (s + jit) * dz; h = h0 + z * pitch      # camera looks slightly down: the foot is an ellipse on the ground
                if h <= 0: continue
                d = _dens(v, tb, x, z, h, t, R, ph, fq, spin, fade, False)
                if d < 0.004: continue
                od = 0.0
                for q in range(1, 5):
                    l = R * 0.42 * q; od += _dens(v, tb, x + lx * l, z + lz * l, h + ly * l, t, R, ph, fq, spin, fade, True) * R * 0.42
                li = np.exp(-od * k * 1.15); a = 1 - np.exp(-d * k * dz)
                L += T * a * li; T *= 1 - a
                if T < 0.02: break
            out[iy, ix, 0] = L; out[iy, ix, 1] = 1 - T
    return out


class Devil:
    def __init__(self, seed=1): self.v = _noise(seed); self.ph = seed * 1.31

    def render(self, H, t, R=0.075, lean=0.16, sway=0.02, spin=3.2, fq=None, k=20.0, fade=1.0, light=(-0.75, 0.45, 0.35), q=0.62, steps=44, hmax=1.02, half=None, pitch=0.2,
               lit=(242, 196, 150), dark=(140, 90, 60)):
        """H = column height in px. returns (light rgb premultiplied, alpha, x of the foot, y of the foot) at full size"""
        fq = fq or 27.0 / R; half = half or (R * 3.0 + abs(lean) + abs(sway)); below = (R * 2.6 + abs(sway)) * pitch; Hq = H * q; w = int(2 * half * Hq); hh = int((hmax + below) * Hq)
        o = _march(self.v, _table(t, R, lean, sway, self.ph), w, hh, Hq, half, t, R, lean, sway, self.ph, fq, spin, fade, k, *light, steps, hmax, pitch)
        o = cv2.GaussianBlur(o, (0, 0), 0.7); o = o + 1.5 * (o - cv2.GaussianBlur(o, (0, 0), 3.0)) + 0.9 * (o - cv2.GaussianBlur(o, (0, 0), R * Hq * .30));      # bring back the wisps that thickness averages out
        W2, H2 = int(w / q), int(hh / q); o = cv2.resize(o, (W2, H2), interpolation=cv2.INTER_CUBIC); o = np.clip(o, 0, 1)
        L, A = o[..., 0:1], o[..., 1:2]; rgb = np.minimum(L, A) * np.float32(lit) + np.clip(A - L, 0, 1) * np.float32(dark)
        return rgb, A, half * H, hmax * H


def put(frame, layer, x, y, hazy=0.0, haze=(196, 160, 125), op=1.0):
    """paste so that the foot sits at frame (x, y); hazy mixes the dust towards the air colour (distance)"""
    rgb, A, fx, fy = layer; H, W = frame.shape[:2]; h, w = A.shape[:2]; X, Y = x - fx, y - fy; xi, yi = int(np.floor(X)), int(np.floor(Y))
    M = np.float32([[1, 0, X - xi], [0, 1, Y - yi]]); rgb = cv2.warpAffine(rgb, M, (w + 1, h + 1)); A = cv2.warpAffine(A, M, (w + 1, h + 1)); A = A[..., None] if A.ndim == 2 else A
    a0, b0, a1, b1 = max(0, xi), max(0, yi), min(W, xi + w + 1), min(H, yi + h + 1)
    if a1 <= a0 or b1 <= b0: return frame
    r = rgb[b0 - yi:b1 - yi, a0 - xi:a1 - xi] * op; a = A[b0 - yi:b1 - yi, a0 - xi:a1 - xi] * op
    r = r * (1 - hazy) + a * np.float32(haze) * hazy; frame[b0:b1, a0:a1] = frame[b0:b1, a0:a1] * (1 - a) + r; return frame


def shadow(frame, x, y, r, length, strength=0.35, slope=0.10):
    """soft shadow of the column, falling away from the light along the ground (to the right)"""
    H, W = frame.shape[:2]; y0, y1 = max(0, int(y - r)), min(H, int(y + r + length * slope)); yy, xx = np.mgrid[y0:y1, 0:W].astype(np.float32)
    u = (xx - x) / length; c = y + np.clip(u, 0, 1) * length * slope; v = (yy - c) / (r * (0.30 + 0.35 * np.clip(u, 0, 1)))
    m = np.exp(-v * v) * np.clip((u + 0.10) / 0.12, 0, 1) * np.clip(1 - u, 0, 1) ** 1.2 * strength
    frame[y0:y1] *= (1 - m)[..., None]; return frame
