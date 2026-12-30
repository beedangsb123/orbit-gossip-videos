"""depth3d.py - turn ONE real photo into a moving 3-D camera shot. Free, no credits, CPU only.
Depth Anything V2 SMALL (Apache-2.0; the bigger sizes are non-commercial, never use them) gives a depth map, then every frame is re-projected:
near things slide more than far ones. Real photo stays the real photo: nothing is invented, so no AI label is needed for the move itself.
  python depth3d.py photo.jpg out.mp4 --move push|orbit|rise|slide --secs 4 --strength 1.0 [--focus 0.5,0.55]
In a render file: S = Shot("photo.jpg", move="push"); frame = S.frame(t01)   # numpy BGR 1920x1080, t01 = 0..1
Keep strength <= 1.2 (edges start to stretch above that); subjects cut by the frame edge and thin branches look worst, so always watch the clip."""
import argparse, os, subprocess, sys
import cv2, numpy as np
W, H = 1080, 1920
MODEL = os.environ.get("DAV2", os.path.expanduser("~/.cache/dav2s.onnx"))
URL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"
_s = None


def depth(img):
    """0 = far, 1 = near, same size as img."""
    global _s
    import onnxruntime as ort
    if not os.path.exists(MODEL):
        os.makedirs(os.path.dirname(MODEL), exist_ok=True); subprocess.run(["curl", "-sfL", "-o", MODEL, URL], check=True)
    if _s is None: _s = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    h, w = img.shape[:2]; k = 700 / min(h, w); nh, nw = (int(round(v * k / 14)) * 14 for v in (h, w))
    x = cv2.cvtColor(cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = _s.run(None, {_s.get_inputs()[0].name: x})[0].squeeze(); lo, hi = np.percentile(d, (1, 99)); d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
    d = cv2.resize(d.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    try: d = cv2.ximgproc.guidedFilter(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), d, 12, 60)
    except Exception: pass
    # grow near things a little so the stretch falls on the background, then soften
    d = cv2.dilate(d, np.ones((9, 9), np.uint8)); return np.clip(cv2.GaussianBlur(d, (0, 0), 4), 0, 1)


class Shot:
    def __init__(self, path, move="push", strength=1.0, focus=(.5, .5), margin=1.14):
        img = cv2.imread(path) if isinstance(path, str) else path
        h, w = img.shape[:2]; k = max(W * margin / w, H * margin / h); img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4)
        h, w = img.shape[:2]; cx = np.clip(int(focus[0] * w - W * margin / 2), 0, w - int(W * margin)); cy = np.clip(int(focus[1] * h - H * margin / 2), 0, h - int(H * margin))
        self.img = img[cy:cy + int(H * margin), cx:cx + int(W * margin)]; self.d = depth(self.img); self.move, self.s = move, strength
        self.gy, self.gx = np.mgrid[0:H, 0:W].astype(np.float32); self.ih, self.iw = self.img.shape[:2]

    def frame(self, t):
        e = t * t * (3 - 2 * t) * .6 + t * .4; u = 2 * e - 1; s = self.s  # eased, never quite stops at the ends
        zoom, px, py, z = 1.0, 0., 0., 0.
        if self.move == "push": z = .17 * s * e; px = 14 * s * u
        elif self.move == "orbit": px = 46 * s * u; z = .05 * s * e
        elif self.move == "rise": py = 44 * s * u; z = .07 * s * e
        elif self.move == "slide": px = 58 * s * u
        cx, cy = self.iw / 2, self.ih / 2; bx, by = self.gx - W / 2, self.gy - H / 2; sx, sy = bx + cx, by + cy
        for _ in range(5):  # solve where each output pixel comes from
            d = cv2.remap(self.d, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = 1 / (1 + z * (.25 + d))
            sx = bx * k + cx - px * (d - .35); sy = by * k + cy - py * (d - .35)
        return cv2.remap(self.img, sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def encoder(out, fps=30):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast", out], stdin=subprocess.PIPE)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("photo"); a.add_argument("out"); a.add_argument("--move", default="push"); a.add_argument("--secs", type=float, default=4)
    a.add_argument("--strength", type=float, default=1); a.add_argument("--focus", default="0.5,0.5"); a = a.parse_args()
    S = Shot(a.photo, a.move, a.strength, tuple(map(float, a.focus.split(",")))); n = int(a.secs * 30); p = encoder(a.out)
    for i in range(n): p.stdin.write(S.frame(i / (n - 1)).tobytes())
    p.stdin.close(); sys.exit(p.wait())
