"""leak.py: the water inside the container (scene 4), worked out in plain numbers, without Blender. Metres, seconds, places inside the container (middle of its floor = 0, 0, 0).
It shoots through the hole in pulses, tears into strings and drops, bursts on everything that stands in its way (body, arms, the duck), runs down, falls into the water on the floor,
throws drops up again, and makes waves and foam there. Legs that move push waves too.
run(...) -> folder with one file per picture: w0001.npz with liquid (place, speed, radius, white), fine drops, height, foam, depth and drifting texture places of the floor water"""
import math, os, numpy as np
L, W = 3.0, 1.22; DX, FX = .03, .015                                     # half length and half width of the box; cells of the waves and of the foam
GX, GY = np.arange(-L + DX / 2, L, DX), np.arange(-W + DX / 2, W, DX); MX, MY = np.arange(-L + .012, L - .01, FX), np.arange(-W + .012, W - .03, FX); G9 = 9.81
def sm(p, q, x): u = np.clip((np.asarray(x, float) - p) / (q - p), 0, 1); return u * u * (3 - 2 * u)
def bil(F, x, y, X0, Y0, d):
    """value of a grid at any place"""
    i = np.clip((x - X0) / d, 0, F.shape[0] - 1.001); j = np.clip((y - Y0) / d, 0, F.shape[1] - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
    if F.ndim == 3: u, v = u[..., None], v[..., None]
    return (F[a, b] * (1 - u) + F[a + 1, b] * u) * (1 - v) + (F[a, b + 1] * (1 - u) + F[a + 1, b + 1] * u) * v
def blur(F, n=1):
    for _ in range(n): P = np.pad(F, 1, mode="edge"); F = (4 * P[1:-1, 1:-1] + 2 * (P[2:, 1:-1] + P[:-2, 1:-1] + P[1:-1, 2:] + P[1:-1, :-2]) + P[2:, 2:] + P[:-2, :-2] + P[2:, :-2] + P[:-2, 2:]) / 16
    return F
def lumps(x, y, seed, k0=1.2, n=5):
    """soft irregular pattern, about -1..1"""
    r = np.random.default_rng(seed); s = 0.
    for i in range(n):                                                     # every size comes from four directions at once: one direction alone looks like a knitted pattern
        k = 2 * k0 * 1.8 ** i; t = r.uniform(0, 3.14) + np.arange(4) * .785 + r.uniform(-.25, .25, 4); ph = r.uniform(0, 6.28, 4); w = k * r.uniform(.72, 1.3, 4)
        s = s + .62 ** i * .62 * sum(np.sin(w[c] * (x * math.cos(t[c]) + y * math.sin(t[c])) + ph[c]) for c in range(4))
    return s / 1.9
def puddle(x, y, f, lv):
    """it starts as a puddle under the splash and creeps over the floor with a ragged edge, until the whole floor is under water"""
    q = np.hypot(x + 1.22, (y + .28) * .9) * (1 + .17 * lumps(x * 1.7, y * 1.7, 12)); own = float(np.interp(f, (68, 74, 82, 95, 108, 122), (0, .006, .015, .030, .055, .085))) - .022 * q; k = float(sm(104, 126, f)); return own * (1 - k) + lv * k if f >= 68 else q * 0 - 1.
def top(x, y, f, hh, lv, E):
    """height of the water on the floor. hh = its waves, E = the moments of the scene"""
    lo = puddle(x, y, f, lv) if f < 126 else lv; z = np.minimum(lo, max(lv, .012)) + hh * np.clip(lo / .05, 0, 1) + .005 * (np.sin(3.1 * x + .21 * f) + np.sin(4.3 * y - 2 * x + .17 * f + 1)) * min(1, max(0, lv) / .1)
    b = f - E["BURST"]; 
    if b > 0: z = z + .42 * float(sm(0, 6, b) * (1 - sm(14, 34, b))) * np.exp(-((x - (L - b * .20)) / .8) ** 2) + .030 * math.exp(-((b - 22) / 24.) ** 2) * (np.sin(5.1 * x + .5 * f) + np.sin(6.3 * y - 3 * x + .43 * f + 1) + lumps(x * 2 + f * .05, y * 2, 4, n=3)) * sm(0, .9, x - (L - b * .20 - .6))
    q = np.hypot(x - E["drip"][0], (y - E["drip"][1]) * 1.15); R = .09 + .040 * math.sqrt(max(0, f + 40)); return np.minimum(np.maximum(z, .0045 * (1 - (q / (R * (1 + .22 * lumps(x * 3, y * 3, 8)))) ** 2) if f < 110 else -1.), 2.585)
def stir(x, y, f, E):
    """foam the flood through the doors brings along"""
    b = f - E["BURST"]
    if b <= 0 or b > 44: return 0.
    return .55 * np.exp(-((x - (L - b * .20)) / .55) ** 2) * np.clip(.55 + .6 * lumps(x * 3 + .1 * f, y * 3, 6), 0, 1) + .10 * np.clip(lumps(x * 2.2, y * 2.2 + .06 * f, 7), 0, 1)
rr_ = lambda t: .5 + .5 * np.sin(t * 17.3 + 2 * np.sin(t * 7.1))                          # the force of the pulses comes and goes
def key(Q):
    """short name of one calculation: changes when a number or this file changes"""
    import hashlib; h = hashlib.sha1(open(__file__, "rb").read())
    def eat(q):
        if isinstance(q, dict): [(h.update(k.encode()), eat(q[k])) for k in sorted(q)]
        elif isinstance(q, np.ndarray): h.update(q.round(5).astype("f4").tobytes())
        elif isinstance(q, (list, tuple)): [eat(v) for v in q]
        else: h.update(f"{float(q):.5f}".encode())
    eat(Q); return h.hexdigest()[:10]
def run(out, Q, last=None, seed=5, log=print):
    """Q = dict(NF, hole, jets, BONES, JT, duck, level, E). jets: list of dict(f0, f1, v=table of speeds from picture -50 on, r=radius, n=parts of water per picture and metre a second, size=radius of one part, rough=how torn).
    BONES: (point, point, radius) into JT[picture]. duck[picture] = place of the duck he holds (far away = none). level[picture] = height of the water"""
    NF, hole, jets, BONES, JT, duck, E = [Q[k] for k in ("NF", "hole", "jets", "BONES", "JT", "duck", "E")]; NF = last or NF; LT = Q["level"]; level = lambda f: float(np.interp(f, np.arange(len(LT)), LT)); first = 1
    os.makedirs(out, exist_ok=True); r = np.random.default_rng(seed); SUB = 6; dt = 1 / 30 / SUB; N = lambda *s: r.normal(0, 1, s)
    X = np.zeros((0, 3)); V = np.zeros((0, 3)); R = np.zeros(0); C = np.zeros(0); O = np.zeros((0, 2)); S = np.zeros(0, int); T = np.zeros(0)      # place, speed, radius, white, place in the jet, state (0 flies out of the hole, 1 has hit something, 2 thrown up by the floor, 3 fine), age
    h = np.zeros((len(GX), len(GY))); w = h * 0; foam = np.zeros((len(MX), len(MY))); mx, my = np.meshgrid(MX, MY, indexing="ij"); gx, gy = np.meshgrid(GX, GY, indexing="ij"); ua, ub = [np.stack([mx, my], -1) for _ in range(2)]; cen = None; ph = r.uniform(0, 6.28, 12); rest = [0.] * len(jets); lg0 = None
    f = float(min(first, min(j["f0"] for j in jets))); wet = []
    while f < NF + .999:
        pic = int(round(f)); Lnd = []; flow = 0.
        for s in range(SUB):
            g = f + s / SUB; t = g / 30; k = int(np.clip(g, 0, len(JT) - 2)); u = np.clip(g - k, 0, 1); J = JT[k] * (1 - u) + JT[k + 1] * u; D = duck[k] * (1 - u) + duck[k + 1] * u; lv = level(g); a_ = [(X, V, R, C, O, S, T)]
            for q, j in enumerate(jets):                                  # new water out of the hole, in pulses
                if not j["f0"] <= g < j["f1"]: continue
                v0 = np.array([np.interp(g + .5 / SUB + 50, np.arange(len(j["v"])), j["v"][:, c_]) for c_ in range(3)]); rest[q] += j["n"] * np.linalg.norm(v0) / SUB; n = int(rest[q]); rest[q] -= n
                if not n: continue
                e = g + r.random(n) / SUB; te = e / 30; ro = j["rough"]; pu = 1 + ro * (.013 * np.sin(te * 61 + ph[0]) + .0075 * np.sin(te * 113 + ph[1]) + .0045 * np.sin(te * 197 + ph[2])) * (.6 + .8 * rr_(te)); th = r.uniform(0, 6.28, n); rr = np.sqrt(r.random(n)); o = np.c_[rr * np.cos(th), rr * np.sin(th)]; v = pu[:, None] * np.stack([np.interp(e + 50, np.arange(len(j["v"])), j["v"][:, c_]) for c_ in range(3)], 1); sp = np.linalg.norm(v0)
                side = lambda a, b: ro * sp * (.007 * np.sin(te * a * .5 + ph[3]) + .005 * np.sin(te * b * .6 + ph[4]) + .006 * np.sin(te * a + o[:, 0] * 2.5 + o[:, 1] * 1.7))
                shed = r.random(n) < .13 * ro; out_ = np.where(shed, r.uniform(.012, .080, n), .0075 * np.abs(N(n))) * sp * ro * (.3 + .7 * rr); v[:, 1] += side(53, 97) + o[:, 0] * out_; v[:, 2] += side(61, 83) + o[:, 1] * out_; rd = j["size"] * np.where(shed, r.uniform(.35, .7, n), r.uniform(.85, 1.15, n)); x = np.array(hole) + np.c_[np.zeros(n), o * (j["r"] - j["size"] * .6)]; ag = (g - e + 1 / SUB) / 30; x = x + v * ag[:, None]; x[:, 2] -= .5 * G9 * ag ** 2; v[:, 2] -= G9 * ag          # every drop falls for its own age, otherwise the jet gets grooves like a screw
                a_.append((x, v, rd, np.where(shed, .55, .10), o, np.zeros(n, int), np.zeros(n)))
            b = g - E["BURST"]
            if 0 <= b < 30:                                                # the doors are open: a wall of water, fastest at the bottom, with lumps and gaps
                zt = 2.15 * float(sm(-1, 5, b)); n = int(2900 * zt / 2.15 / SUB * float(1 - sm(20, 30, b))); y, z = r.uniform(-W + .05, W - .06, n), zt * r.random(n) ** 1.15; l = lumps(y * 2.2 + g * .31, z * 2.2, 21) + .6 * lumps(y * 5, z * 5 + g * .5, 22); v = np.sqrt(2 * G9 * np.maximum(2.28 - z, .05)) * (.80 + .20 * l) * r.uniform(.85, 1.1, n); ok = l > -.85 + .75 * (z / max(zt, .1)) ** 2; a_.append((np.c_[np.full(n, L - .06) - r.uniform(0, .18, n), y, z + .02][ok], np.c_[-v, .35 * l + .25 * N(n), .9 * l * (z / 1.7) + .3 * N(n) + .3][ok], r.uniform(.016, .036, n)[ok], r.uniform(.45, .95, n)[ok], np.zeros((ok.sum(), 2)), np.ones(ok.sum(), int), np.zeros(ok.sum())))
            X, V, R, C, O, S, T = [np.concatenate(z) for z in zip(*a_)]; V[:, 2] -= G9 * dt; drag = np.where(R < .004, 1.6, np.where(S > 0, .5, .12)); V *= np.exp(-drag * dt)[:, None]; X = X + V * dt; T = T + dt; C = np.where(S == 0, np.minimum(C + dt * .9, .55), np.minimum(C + dt * .35, np.maximum(C, .75))); new = []
            def hitting(d, n_, rad, soft):
                """water that is inside something: put outside, turned along its surface. The first time the whole force of the jet goes sideways, like water on a wall"""
                nonlocal X, V, S, C, O, new
                m = np.nonzero(d < rad)[0]
                if not len(m): return
                nn = n_[m]; X[m] += nn * (rad - d[m])[:, None]; vn = (V[m] * nn).sum(1); inn = np.minimum(vn, 0); V[m] -= nn * inn[:, None]; first_ = (S[m] == 0) & (inn < -.8); i = m[first_]
                V[m] *= np.where(first_, 1., soft)[:, None]
                if len(i):
                    p = -inn[first_]; q = nn[first_]; e = np.c_[np.zeros(len(i)), O[i]] + .25 * N(len(i), 3); e -= q * (e * q).sum(1, keepdims=True); e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-6; rho = np.hypot(*O[i].T); V[i] = V[i] * .55 + e * (p * (.16 + .46 * rho) * r.uniform(.6, 1.15, len(i)))[:, None] + q * (p * r.uniform(.02, .24, len(i)) ** 1.15)[:, None]; S[i] = 1; C[i] = np.maximum(C[i], r.uniform(.20, .55, len(i))); R[i] *= r.uniform(.55, .95, len(i)); K = 2; c = np.repeat(i, K); vv = np.repeat(e * (p * (.25 + .6 * rho))[:, None] + q * (p * .16)[:, None], K, 0) * r.uniform(.35, 1.5, (len(c), 1)) + .55 * N(len(c), 3)
                    new.append((X[c] + .006 * N(len(c), 3), vv, r.uniform(.0011, .0034, len(c)) * (1 + (r.random(len(c)) < .08)), np.full(len(c), .8), O[c], np.full(len(c), 3), np.zeros(len(c))))
            near = X[:, 0] < 9
            if J[0, 0] > -50:
                for a, b, rad in BONES:
                    p, q = J[a], J[b]; bb = q - p; c = (X - p) @ bb / max(bb @ bb, 1e-9); d = X - p - np.clip(c, 0, 1)[:, None] * bb; l = np.linalg.norm(d, axis=1); hitting(l, d / np.maximum(l, 1e-6)[:, None], rad, .965)
            if D[0] > -50: d = X - D; l = np.linalg.norm(d, axis=1); hitting(l, d / np.maximum(l, 1e-6)[:, None], .078, .97)
            m = np.abs(X[:, 1]) > W - .015; X[m, 1] = np.clip(X[m, 1], -W + .015, W - .015); V[m, 1] *= -.15; m = X[:, 0] < -L + .004; X[m, 0] = -L + .004; V[m, 0] = np.abs(V[m, 0]) * .12; m = X[:, 2] > 2.55; X[m, 2] = 2.55; V[m, 2] = -.1
            z = max(lv, 0.) + bil(h, X[:, 0], X[:, 1], GX[0], GY[0], DX) * min(1, max(0, lv) / .05); dn = (X[:, 2] < z) & (V[:, 2] < 0)
            if dn.any():
                i = np.nonzero(dn)[0]; big = R[i] > .0038; vol = R[i] ** 3 * 4.19; vz = -V[i, 2]; gi, gj = np.clip(((X[i, 0] + L) / DX).astype(int), 0, len(GX) - 1), np.clip(((X[i, 1] + W) / DX).astype(int), 0, len(GY) - 1); im = np.zeros_like(h); np.add.at(im, (gi, gj), vol * vz); w -= blur(im, 2) / (DX * DX * max(lv, .10)) * .20; Lnd.append(np.c_[X[i, :2], vol, vz, R[i]])
                up = i[big & (S[i] < 2) & (r.random(len(i)) < np.where(R[i] > .0145, .22, .42))]
                if len(up): k_ = len(up); a = r.uniform(0, 6.28, k_); p = -V[up, 2]; hv = V[up, :2] * .22; q = r.uniform(.10, .48, k_) ** 1.1 * p; new.append((np.c_[X[up, :2] + .02 * N(k_, 2), z[up] + .008], np.c_[hv[:, 0] + np.cos(a) * p * r.uniform(.05, .26, k_), hv[:, 1] + np.sin(a) * p * r.uniform(.05, .26, k_), q], R[up] * r.uniform(.45, .85, k_), np.full(k_, .7), O[up], np.full(k_, 2), np.zeros(k_)))
                fi = i[big & (S[i] < 2) & (r.random(len(i)) < np.where(R[i] > .0145, .35, .9))]
                if len(fi): k_ = len(fi); a = r.uniform(0, 6.28, k_); p = -V[fi, 2]; new.append((np.c_[X[fi, :2] + .03 * N(k_, 2), z[fi] + .01], np.c_[V[fi, 0] * .2 + np.cos(a) * p * r.uniform(.05, .42, k_), V[fi, 1] * .2 + np.sin(a) * p * r.uniform(.05, .42, k_), r.uniform(.12, .62, k_) * p], r.uniform(.0012, .0036, k_), np.full(k_, .85), O[fi], np.full(k_, 3), np.zeros(k_)))
            keep = ~dn & (T < np.where(S == 3, 1.1, 2.2)) & (X[:, 0] < L - .02); X, V, R, C, O, S, T = X[keep], V[keep], R[keep], C[keep], O[keep], S[keep], T[keep]
            if new: X, V, R, C, O, S, T = [np.concatenate(z_) for z_ in zip((X, V, R, C, O, S, T), *new)]
            # waves: height and its speed; faster in deeper water
            if lv > 0:
                c2 = G9 * min(max(lv, .035), .55); P = np.pad(h, 1, mode="edge"); lap = (P[2:, 1:-1] + P[:-2, 1:-1] + P[1:-1, 2:] + P[1:-1, :-2] - 4 * h) / DX ** 2; B_ = np.pad(w, 1, mode="edge"); lw = (B_[2:, 1:-1] + B_[:-2, 1:-1] + B_[1:-1, 2:] + B_[1:-1, :-2] - 4 * w) / DX ** 2
                if J[0, 0] > -50:                                          # legs wade: water piles up in front of them and drops behind
                    for a, b in legs_of(BONES):
                        p = leg_at(J[a], J[b], lv)
                        if p is None: continue
                        key = (a, b); old = (lg0 or {}).get(key); lg0 = lg0 or {}
                        if old is not None:
                            vl = np.clip((p - old) / dt, -3, 3); e = np.exp(-((gx - p[0]) ** 2 + (gy - p[1]) ** 2) / .0075); w += ((gx - p[0]) * vl[0] + (gy - p[1]) * vl[1]) / .08 * e * .9 * dt * 30 * min(1, lv / .05); sp = math.hypot(*vl)
                            if sp > .15: q_ = r.integers(0, 3) + int(sp * 2); wet.append(np.c_[p[0] + .07 * N(q_, 1)[:, 0], p[1] + .07 * N(q_, 1)[:, 0], np.full(q_, 6e-6), np.full(q_, sp), np.full(q_, .006)])
                        lg0[key] = p
                w += dt * (c2 * lap - 1.1 * w + .0035 * lw); h += dt * w; h -= h.mean() * .2; lim = min(.055, .5 * max(lv, .01)); h = lim * np.tanh(h / lim)
        # foam: born where water falls in, drifts outwards, bursts after a second or two
        Z = np.concatenate(Lnd + wet) if Lnd or wet else np.zeros((0, 5)); wet = []
        if len(Z):
            b = Z[:, 4] > .0038; c = (Z[b, :2] * Z[b, 2:3]).sum(0) / Z[b, 2].sum() if b.any() else None
            if c is not None: cen = c if cen is None else cen + (c - cen) * .35; flow = min(.035, Z[b, 2].sum() * 30)
            Z = np.where(np.arange(5) == 2, np.maximum(Z, 2e-7), Z); im = np.zeros_like(foam); i, j = np.clip(((Z[:, 0] - MX[0]) / FX).round().astype(int), 0, len(MX) - 1), np.clip(((Z[:, 1] - MY[0]) / FX).round().astype(int), 0, len(MY) - 1); np.add.at(im, (i, j), Z[:, 2] * Z[:, 3]); foam = foam + .55 * np.tanh(blur(im, 3) * 55000.)
        foam = np.maximum(foam, stir(mx, my, f, E))
        gxh, gyh = np.gradient(blur(h), DX); vx, vy = [-bil(q, mx, my, GX[0], GY[0], DX) * 1.1 for q in (gxh, gyh)]
        if cen is not None and lv > .004: dx_, dy_ = mx - cen[0], my - cen[1]; rr = dx_ ** 2 + dy_ ** 2 + .012; q = flow / (6.28 * max(lv, .05)) * 1.3 / rr; cap = 1.0 / np.maximum(np.sqrt(rr) * q, 1.); vx = vx + dx_ * q * cap; vy = vy + dy_ * q * cap
        bx, by = np.clip(mx - vx / 30, MX[0], MX[-1]), np.clip(my - vy / 30, MY[0], MY[-1]); foam = np.minimum(bil(foam, bx, by, MX[0], MY[0], FX), 1.25) * math.exp(-1 / 30 / 1.5); ua, ub = [bil(q, bx, by, MX[0], MY[0], FX) for q in (ua, ub)]
        if pic % 60 == 0: ua = np.stack([mx, my], -1)
        if pic % 60 == 30: ub = np.stack([mx, my], -1)
        if pic >= 1 and pic <= NF:
            lvl = level(pic); z = top(mx, my, pic, bil(h, mx, my, GX[0], GY[0], DX), lvl, E); m = S < 3; mist = S == 3
            np.savez(os.path.join(out, f"w{pic:04d}.npz"), P=np.c_[X[m], V[m], R[m], C[m]].astype("f4"), D=np.c_[X[mist], V[mist], R[mist], T[mist]].astype("f4"), z=z.astype("f4"), foam=foam.astype("f4"), ua=ua.astype("f4"), ub=ub.astype("f4"), h=h.astype("f4"))
            if pic % 60 == 0: log(f"KIT leak {pic}: {m.sum()} parts, {mist.sum()} fine, waves {h.std() * 100:.1f} cm, foam {foam.mean():.2f}")
        f += 1
def legs_of(B): return [(a, b) for a, b, rad in B if rad == .095]
def leg_at(p, q, z):
    """where a leg goes through the water surface"""
    if min(p[2], q[2]) > z or max(p[2], q[2]) < z: return None
    return (p + (q - p) * (z - p[2]) / (q[2] - p[2] + 1e-9))[:2]
if __name__ == "__main__":                                             # leak.py leak_tables.pkl : works it out into the folder where s4.py looks for it
    import pickle, sys, time; t0 = time.time(); Q = pickle.load(open(sys.argv[1], "rb")); d = sys.argv[1].replace("_tables.pkl", "_" + key(Q)); print(d, flush=True); run(d, Q, log=lambda *q: print(*q, flush=True)); print("KIT", round(time.time() - t0), "s")
