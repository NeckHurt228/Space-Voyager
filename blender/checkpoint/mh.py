"""mh.py: reads the CC0 MakeHuman data (body, shapes, skeleton, clothes, hair, 52 face controls) without running any of its code."""
import gzip, json, os, struct, numpy as np
ROOT = os.environ.get("MHDATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); A = os.path.join(ROOT, "x_ara/package/assets"); M = os.path.join(ROOT, "x_anny/anny/data/mpfb2"); FU = os.path.join(ROOT, "x_anny/anny/data/faceunits01/targets/faceunits")
def pack(p):
    b = gzip.decompress(open(os.path.join(A, p), "rb").read()); assert b[:4] == b"MHP1"; n = struct.unpack("<I", b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n; o += -o % 4
    T = {"Float32Array": "<f4", "Uint32Array": "<u4", "Uint16Array": "<u2", "Int16Array": "<i2", "Uint8Array": "u1", "Int8Array": "i1", "Int32Array": "<i4"}
    return h["meta"], {a["name"]: np.frombuffer(b, T[a["type"]], a["length"], o + a["offset"]) for a in h["arrays"]}
def target(p, n=19158):
    """one shape file: vertex number and how far it moves"""
    d = np.zeros((n, 3), "f4"); op = gzip.open if p.endswith(".gz") else open
    for l in op(p, "rt"):
        q = l.split()
        if len(q) == 4 and q[0].isdigit(): d[int(q[0])] = [float(v) for v in q[1:]]
    return d
_B = None
def base():
    global _B
    if _B is None:
        m, a = pack("base.pack"); _B = dict(meta=m, **{k: np.array(v) for k, v in a.items()}); _B["positions"] = _B["positions"].reshape(-1, 3).astype("f4"); _B["uvs"] = _B["uvs"].reshape(-1, 2); _B["faceVerts"] = _B["faceVerts"].reshape(-1, 4); _B["faceUVs"] = _B["faceUVs"].reshape(-1, 4)
    return _B
def macro(sex="male", age=.5, muscle=.5, weight=.5, height=.5, prop=.5, race=dict(caucasian=1.)):
    """MakeHuman's own mixing rule: age 0 baby, .19 child, .5 young adult, 1 old"""
    D = M + "/targets/macrodetails/"; d = np.zeros((19158, 3), "f4")
    def seg(v, pts, names): i = max(0, min(len(pts) - 2, int(np.searchsorted(pts, v, "right")) - 1)); t = float(np.clip((v - pts[i]) / (pts[i + 1] - pts[i]), 0, 1)); return {names[i]: 1 - t, names[i + 1]: t}
    A_ = seg(age, [0, .1875, .5, 1], ["baby", "child", "young", "old"]); U = seg(muscle, [0, .5, 1], ["minmuscle", "averagemuscle", "maxmuscle"]); W = seg(weight, [0, .5, 1], ["minweight", "averageweight", "maxweight"])
    H = {"minheight": max(0, 1 - 2 * height), "maxheight": max(0, 2 * height - 1)}; P = {"uncommonproportions": max(0, 1 - 2 * prop), "idealproportions": max(0, 2 * prop - 1)}
    for a_, wa in A_.items():
        if wa < 1e-4: continue
        for r_, wr in race.items(): d += wa * wr * target(f"{D}{r_}-{sex}-{a_}.target.gz")
        for u_, wu in U.items():
            for w_, ww in W.items():
                k = wa * wu * ww
                if k < 1e-4: continue
                d += k * target(f"{D}universal-{sex}-{a_}-{u_}-{w_}.target.gz")
                for sub, X in (("height", H), ("proportions", P)):
                    for x_, wx in X.items():
                        p = f"{D}{sub}/{sex}-{a_}-{u_}-{w_}-{x_}.target.gz"
                        if wx > 1e-4 and os.path.exists(p): d += k * wx * target(p)
    return d
def detail(name): return target(f"{M}/targets/{name}.target.gz")
def shape(details={}, **mac):
    v = base()["positions"] + macro(**mac)
    for n, k in details.items(): v = v + k * detail(n)
    return v
def fit(p, V):
    """dress: put a piece of clothing, hair, eyes or teeth on the shaped body V"""
    m, a = pack(p); r = a["refs"].reshape(-1, 3).astype(int); w = a["weights"].reshape(-1, 3); o = a["offsets"].reshape(-1, 3)
    s = np.array([abs(V[i][k] - V[j][k]) / q for k, (i, j, q) in enumerate(m["scale"])], "f4"); P = (V[r] * w[..., None]).sum(1) + o * s
    F = []; U = []; n = 0
    for c in a["faceSizes"].tolist(): F.append(tuple(int(x) for x in a["faceVerts"][n:n + c])); U += [int(x) for x in a["faceUVs"][n:n + c]]; n += c
    return dict(pos=P, faces=F, uv=a["uvs"].reshape(-1, 2)[U], refs=r, w=w, delete=set(int(x) for x in a["deleteVerts"]), mat=m.get("material", {}), id=m["id"])
def carry(piece, D):
    """how a clothing piece follows a change D of the body (face controls on lashes, brows, teeth)"""
    return (D[piece["refs"]] * piece["w"][..., None]).sum(1)
def bw(v): v = np.asarray(v, "f4"); return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1) * .1      # MakeHuman (dm, Y up) to Blender (m, Z up)
