"""act.py: turns a list of moves into acting. play(H, [(start, frames, pose), ...]) blends the poses, adds springy follow-through, breathing, small sways and blinks, and keys the rig."""
import math, numpy as np
from human import REST
GROUP = dict(hip=(3.8, .62), hipr=(3.6, .6), spine=(3.8, .55), neck=(4.2, .55), head=(4.4, .5), eye=(9, .9), shrug=(4.5, .6), g=(6.5, .7), t=None, y=None, kn=(4, .8), face=(8, .85))
def spring_of(k):
    if k in GROUP: return GROUP[k]
    return {"h": (5., .56), "e": (4.5, .7), "f": (5.2, .55), "m": (5.2, .6), "g": GROUP["g"], "t": None, "y": None}[k[0]]
def sm(t): t = min(1., max(0., t)); return t * t * t * (t * (6 * t - 15) + 10) * .45 + (1 - (1 - t) ** 2.2) * .55
def curves(moves, F, fps=30, sub=4):
    names = sorted({n for m in moves for n in m[2].get("face", {})} | {"eyeBlinkLeft", "eyeBlinkRight"}); ch = {k: [np.array(m[2][k], float) for m in moves] for k in REST}; ch["face"] = [np.array([m[2].get("face", {}).get(n, 0.) for n in names]) for m in moves]; out = {}
    for k, v in ch.items():
        def tgt(f):
            x = v[0]
            for (s, d, _), y in zip(moves[1:], v[1:]):
                if f <= s: break
                x = x + (y - x) * (sm((f - s) / d) if d else 1.)
            return x
        sp = spring_of(k); x = v[0].copy(); vel = np.zeros_like(x); r = []
        for f in range(1, F + 1):
            if sp is None: r.append(tgt(f)); continue
            if f > 1:
                w = 2 * math.pi * sp[0]; dt = 1 / fps / sub
                for j in range(sub): vel = vel + (w * w * (tgt(f - 1 + (j + 1) / sub + .6) - x) - 2 * sp[1] * w * vel) * dt; x = x + vel * dt
            r.append(x.copy())
        out[k] = r
    return names, out
def poses(moves, F, blinks=(), seed=0., life=1.):
    names, C = curves(moves, F); q = []
    for f in range(1, F + 1):
        t = f / 30; p = {k: tuple(float(z) for z in C[k][f - 1]) for k in REST}; n = lambda a, b: math.sin(t * a + seed * b) * .6 + math.sin(t * a * 1.73 + seed * 2.3 * b + 1) * .4; add = lambda k, *d: p.__setitem__(k, tuple(a + b * life for a, b in zip(p[k], d)))
        add("spine", .9 * n(4.2, 1), .7 * n(1.9, 3), 1.0 * n(1.6, 5)); add("head", 1.0 * n(3.1, 2), .9 * n(2.3, 4), 1.4 * n(2.0, 6)); add("hip", .006 * n(1.8, 7), 0, .003 * n(4.2, 1)); add("hL", .008 * n(2.7, 8), .008 * n(3.3, 9), .010 * n(4.2, 1)); add("hR", .008 * n(2.9, 5), .008 * n(3.1, 3), .010 * n(4.2, 2)); add("shrug", .05 * n(4.2, 1), .05 * n(4.2, 1))
        fc = {a: float(b) for a, b in zip(names, C["face"][f - 1])}
        for b in blinks:
            u = {0: .55, 1: 1., 2: .85, 3: .3}.get(f - b, 0.)
            for z in ("eyeBlinkLeft", "eyeBlinkRight"): fc[z] = max(fc[z], u)
        p["face"] = fc; q.append(p)
    return names, q
def play(H, moves, F, off=0, nout=None, blinks=(), seed=0., life=1., fixed=(), fix=None):
    """fixed = [(object, bone, rest place, turn)] things carried by a bone; fix(q, f) may change a pose (e.g. a hand on a prop)"""
    names, Q = poses(moves, F, blinks, seed, life); H.used = set(names)
    for o, *_ in fixed: o.animation_data_clear()
    span = range(1 + off, off + (nout or F) + 1)
    if hasattr(H, "settle"): Q = Q[:off] + H.settle([fix(Q[f - 1], f) if fix else Q[f - 1] for f in span])
    elif fix: Q = Q[:off] + [fix(Q[f - 1], f) for f in span]
    for f in span:
        q = Q[f - 1]; H.apply(q, f - off)
        for o, bone, rest, turn in fixed: H.place(o, bone, rest, turn); o.keyframe_insert("location", frame=f - off); o.keyframe_insert("rotation_euler", frame=f - off)
