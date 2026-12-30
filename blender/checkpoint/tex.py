"""tex.py SRC OUT : turns the tree kit's pictures (@dgreenheck/ez-tree, MIT) into the textures world.py uses"""
import sys, os, cv2, numpy as np
S, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
def leaf(name, out, n=512, hue=None, sat=1., val=1., grow=1):
    im = cv2.imread(f"{S}/lib/assets/leaves/{name}_color.png", -1).astype("f4") / 255; a = im[..., 3]; c = im[..., :3]
    if hue is not None:
        h = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); m = (h[..., 0] > 15) & (h[..., 0] < 75); h[..., 0] = np.where(m, h[..., 0] + hue, h[..., 0]); h[..., 1] = np.clip(h[..., 1] * sat, 0, 1); h[..., 2] = np.clip(h[..., 2] * val, 0, 1); c = cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
    if grow: a = cv2.dilate(a, np.ones((3, 3)), iterations=grow)      # thin needles survive at a distance
    w = im[..., 3:]; f = c * w; q = w.copy(); out_c = f.copy(); have = q.copy()
    for s in (2, 5, 12, 30, 80):                                       # bleed the colour outwards: no dark or white halo
        fb = cv2.GaussianBlur(f, (0, 0), s); wb = cv2.GaussianBlur(w, (0, 0), s)[..., None] if w.ndim == 2 else cv2.GaussianBlur(w, (0, 0), s).reshape(*a.shape, 1); g = fb / np.maximum(wb, 1e-5); k = (1 - have) * np.clip(wb * 40, 0, 1); out_c += g * k; have += k
    out_c = np.where(have > .02, out_c / np.maximum(have, 1e-5), c); r = np.dstack([out_c, a]); r = cv2.resize(r, (n, n), interpolation=cv2.INTER_AREA); cv2.imwrite(f"{O}/{out}.png", (np.clip(r, 0, 1) * 255).astype("u1"))
leaf("pine", "pine", 512, 4, 1.0, 1.12, 2); leaf("oak", "oak", 512, 0, 1., 1.05, 1); leaf("ash", "ash", 512, 0, 1., 1.1, 1); leaf("aspen", "birch", 512, 42, .85, .82, 1)
for n in ("pine", "birch"):
    im = cv2.imread(f"{S}/lib/assets/bark/{n}_color_1k.jpg"); cv2.imwrite(f"{O}/bark_{n}.jpg", cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA), [1, 92])
def tile(p, out, gain, sat):
    im = cv2.imread(p).astype("f4") / 255; low = cv2.GaussianBlur(np.tile(im, (3, 3, 1)), (0, 0), 90)[1024:2048, 1024:2048]; im = im / low * low.mean((0, 1)); g = im.mean(2, keepdims=True); im = np.clip((g + (im - g) * sat) * gain, 0, 1); cv2.imwrite(f"{O}/{out}.jpg", (im * 255).astype("u1"), [1, 93])
tile(f"{S}/app/public/grass.jpg", "grass", 1.9, 1.25); tile(f"{S}/app/public/dirt_color.jpg", "dirt", 2.0, .8)
print(sorted(os.listdir(O)))
# outlines: each branch picture as a cut-out polygon, in three levels of detail (solid geometry renders far faster than see-through cards)
OUT = {}
for n in ("pine", "oak", "ash", "birch"):
    a = cv2.imread(f"{O}/{n}.png", -1)[..., 3]; a = cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_CUBIC)
    for lod, (blur, th, eps) in enumerate(((4, 85, 8.5), (8, 76, 17.), (15, 68, 34.))):
        m = (cv2.GaussianBlur(a, (0, 0), blur) > th).astype("u1"); cs = [c for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c) > 900]; pts, edges = [], []
        for c in cs:
            q = cv2.approxPolyDP(c, eps, True)[:, 0]
            if len(q) < 3: continue
            o = len(pts); pts += [(x / 1024, 1 - y / 1024) for x, y in q]; edges += [(o + i, o + (i + 1) % len(q)) for i in range(len(q))]
        OUT[f"{n}{lod}_p"] = np.array(pts, "f4"); OUT[f"{n}{lod}_e"] = np.array(edges, "i4"); print(n, lod, len(cs), "pieces", len(pts), "points")
np.savez(f"{O}/outline.npz", **OUT)
