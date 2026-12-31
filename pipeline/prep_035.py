"""prep for render_035: split Rubin's 3I/ATLAS photo (img/rubin.jpg, noirlab iotw2628a) into a clean comet layer + a star layer, and make the Gemini South star field (img/noirlab2525a.jpg) tile."""
import cv2, numpy as np
a = cv2.imread("img/rubin.jpg"); a = cv2.resize(a, None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA); H, W = a.shape[:2]
s = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); md = cv2.medianBlur(cv2.medianBlur(s, 41), 21); bg = np.percentile(md.reshape(-1, 3), 30, axis=0)
c = cv2.GaussianBlur(np.clip(md.astype(np.float32) - bg - 3, 0, None), (0, 0), 3); C = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC)
core = np.clip((C.max(2) - 70) / 60, 0, 1)[..., None]; af = a.astype(np.float32); C = C * (1 - core) + np.clip(af - bg, 0, None) * core
st = np.clip(af - bg - C, 0, None) * (1 - core)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); fade = np.clip((W - xx) / 170, 0, 1) * np.clip(yy / 130, 0, 1); C *= (fade * fade * (3 - 2 * fade))[..., None]
lum = np.clip((C.max(2) - 6) / 12, 0, 1)       # drop faint leftovers, then fill the comet-shaped hole with real sky from lower down the same photo
C *= lum[..., None]
hole = np.clip(cv2.GaussianBlur((cv2.dilate((core[..., 0] > .02).astype(np.uint8), np.ones((41, 41), np.uint8))).astype(np.float32), (0, 0), 14), 0, 1)[..., None]
st = st * (1 - hole) + np.roll(st, -1350, 0) * hole
cv2.imwrite("comet_layer.png", np.clip(C, 0, 255).astype(np.uint8)); cv2.imwrite("star_layer.png", np.clip(st, 0, 255).astype(np.uint8))
