"""poke.py file.py first last step: where does the wide sea look out above the simulated water? Runs stormsea without Blender and compares heights"""
import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, importlib.util, numpy as np; from unittest.mock import MagicMock
sys.path.insert(0, DUCKS); sys.modules['bpy'] = MagicMock()
import types; b = types.ModuleType('base'); b.__dict__.update({k: MagicMock() for k in ('pr','nodes','attr','rng','ramp')}); sys.modules['base'] = b; sys.modules['models'] = MagicMock()
import storm
sp = importlib.util.spec_from_file_location('ss', sys.argv[1]); ss = importlib.util.module_from_spec(sp); sp.loader.exec_module(ss)
ss.storm_mat = ss.drop_mat = ss.air = lambda *a, **k: MagicMock(); G = {}; cnt = [0]
def fill(me, V, F, mat, **at): G[me] = (np.asarray(V, float), np.asarray(F))
ss.fill = fill
cam = lambda f: (lambda q: (q[:3], q[3:6], q[6]))(list(storm.spline(storm.CK, f)))
s = ss.StormSea(WORK + '/sim/fb', cam, 30.)
names = {}
for n, o in s.o.items(): names[n] = o
class D: pass
for n in s.o: d = D(); d.data = n; d.location = (0, 300, 0) if n == 'Sheet' else (0, 200, 0) if n == 'Mist' else (0, 0, 0); s.o[n] = d
import bpy
for f in range(int(sys.argv[2]), int(sys.argv[3]) + 1, int(sys.argv[4])):
    G.clear(); s.last = None; sc = MagicMock(); sc.frame_current = f; sc.frame_subframe = 0
    s.show(sc)
    V, F = G['Surf']; O, OF = G['Outer']; U = np.unique(F); V = V[U]; H = np.full((500, 400), -99.); np.maximum.at(H, (((V[:, 0] + 62) * 5).astype(int), ((V[:, 1] + 26) * 5).astype(int)), V[:, 2])
    Q = O[OF]; w = (np.arange(6) + .5) / 6; a, b_ = np.meshgrid(w, w); a, b_ = a.ravel(), b_.ravel(); P = (Q[:, None, 0] * ((1 - a) * (1 - b_))[None, :, None] + Q[:, None, 1] * (a * (1 - b_))[None, :, None] + Q[:, None, 2] * (a * b_)[None, :, None] + Q[:, None, 3] * ((1 - a) * b_)[None, :, None]).reshape(-1, 3)
    P = P[(P[:, 0] < 28.6) & (P[:, 0] > -56.6) & (P[:, 1] > -20.6) & (P[:, 1] < 40.6)]; h = H[((P[:, 0] + 62) * 5).astype(int), ((P[:, 1] + 26) * 5).astype(int)]; up = (h > -90) & (P[:, 2] > h + .03); q = np.array(storm.spline(storm.CK, f)); e, t, r = q[:3], q[3:6], np.radians(q[6]); fw = (t - e) / np.linalg.norm(t - e); ri = np.cross(fw, (0, 0, 1)); ri /= np.linalg.norm(ri); uu = np.cross(ri, fw); ri, uu = ri * np.cos(r) + uu * np.sin(r), uu * np.cos(r) - ri * np.sin(r); d = P - e; z = d @ fw; x = 540 + 1600 * (d @ ri) / z; y = 960 - 1600 * (d @ uu) / z; m = up & (z > 1) & (x > 0) & (x < 1080) & (y > 0) & (y < 1920)
    big = m & (P[:, 2] > h + .12); px = (1600 * .083 / np.maximum(z, 1)) ** 2 * .5; xs = np.round(x[big] / 120) * 120 if big.any() else []; print(f, int(big.sum()), 'points, about', int(px[big].sum()), 'px;', 'nearest %.0f m at x %d y %d, height %.1f' % ((lambda i: (z[i], x[i], y[i], (P[:, 2] - h)[i]))(np.nonzero(big)[0][np.argmin(z[big])])) if big.any() else '', flush=True)
