"""photoplanet.py (2026-12-29) - photoreal planets: a REAL NASA surface map ray-traced on a sphere or stretched ellipsoid,
lit from one direction with limb darkening, soft terminator, atmosphere rim and self-rotation. No cartoon faces.
  P = Planet("jup.jpg"); frame = P.draw(frame, cx, cy, r, spin, light=(x, y, z), stretch=1.0, angle=0.0, tint=(1,1,1), rim=(255,170,90))
light: unit-ish vector in screen space (x right, y down, z towards the viewer). stretch: long axis / short axis, along `angle` (radians).
Maps are cylindrical (2:1). A map of one world used for another MUST carry an on-screen "Illustration" tag."""
import numpy as np, cv2


class Planet:
    def __init__(self, path, blur=0.0, trim=0.0):
        a = cv2.imdecode(np.fromfile(path, np.uint8), 1)[:, :, ::-1].astype(np.float32)
        if blur: a = cv2.GaussianBlur(a, (0, 0), blur)
        self.m = np.concatenate([a, a[:, :8]], 1); self.h, self.w = a.shape[:2]; self.trim = trim

    def draw(self, frame, cx, cy, r, spin, light=(-0.6, 0.3, 0.7), stretch=1.0, angle=0.0, tilt=0.12, tint=(1, 1, 1),
             rim=(255, 170, 90), ambient=0.03, gain=1.25, flow=0.0):
        H, W = frame.shape[:2]; R = r * stretch * 1.22
        x0, x1, y0, y1 = max(0, int(cx - R)), min(W, int(cx + R) + 1), max(0, int(cy - R)), min(H, int(cy + R) + 1)
        if x1 <= x0 or y1 <= y0: return frame
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); X, Y = xx - cx, yy - cy
        ca, sa = np.cos(angle), np.sin(angle)
        u, v = (X * ca + Y * sa) / (r * stretch), (-X * sa + Y * ca) / r           # u = long axis
        q = u * u + v * v; z = np.sqrt(np.clip(1 - q, 0, 1))
        nu, nv = u / stretch, v; n = np.sqrt(nu * nu + nv * nv + z * z) + 1e-6      # true ellipsoid normal
        nx, ny, nz = (nu * ca - nv * sa) / n, (nu * sa + nv * ca) / n, z / n
        L = np.float32(light); L = L / np.linalg.norm(L)
        mu = nx * L[0] + ny * L[1] + nz * L[2]
        ux, uy = u * ca - v * sa, u * sa + v * ca                                   # point on the unit sphere, screen axes
        yt, zt = uy * np.cos(tilt) - z * np.sin(tilt), uy * np.sin(tilt) + z * np.cos(tilt)
        lat = np.arcsin(np.clip(yt, -1, 1)); lon = np.arctan2(ux, zt) + spin + flow * np.sin(lat * 7)
        mx = ((lon / (2 * np.pi)) % 1.0) * self.w; my = np.clip((lat / np.pi + 0.5) * (1 - 2 * self.trim) + self.trim, 0, 1) * (self.h - 1)
        tex = cv2.remap(self.m, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC)
        day = np.clip((mu + 0.10) / 1.10, 0, 1) ** 1.15; limb = 0.45 + 0.55 * np.sqrt(np.clip(nz, 0, 1))
        col = tex * np.float32(tint) * ((day * limb * gain + ambient)[..., None])
        fres = (1 - np.clip(nz, 0, 1)) ** 3 * np.clip(mu + 0.35, 0, 1)
        col = col + fres[..., None] * np.float32(rim) * 0.9
        edge = np.sqrt(q); px = 1.3 / r
        al = np.clip((1 - edge) / px, 0, 1)[..., None]
        halo = np.exp(-np.clip(edge - 1, 0, 1) / 0.035) * (edge >= 1) * np.clip(mu_edge(X, Y, L) + 0.25, 0, 1)
        bg = frame[y0:y1, x0:x1] + halo[..., None] * np.float32(rim) * 0.55
        frame[y0:y1, x0:x1] = bg * (1 - al) + np.clip(col, 0, 255) * al
        return frame


def mu_edge(X, Y, L):
    d = np.sqrt(X * X + Y * Y) + 1e-6
    return (X * L[0] + Y * L[1]) / d / (np.hypot(L[0], L[1]) + 1e-6)
