"""s6.py, 0:31.1 to 0:39.0: "So you hug a box of ducks, and it shoots you to the top like a rocket. But the wet boxes fall apart, and ten thousand ducks float away from you." - 238 pictures
This is the preview scene (scene_ducks.py) on the timing of the real voice: same picture, new clock."""
import os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path.insert(0, HERE); os.environ["DUCKCACHE"] = os.path.join(os.environ.get("DUCKCACHE", os.path.join(UP, "duck_cache")), "s6"); os.makedirs(os.environ["DUCKCACHE"], exist_ok=True)
def swap(t, *pairs):
    for x, y in pairs: assert x in t, x[:70]; t = t.replace(x, y)
    return t
S = swap(open(os.path.join(HERE, "sea.py")).read(), ("F0, OUT, APEX, IN, OPEN = 22, 93, 113, 133, 162", "F0, OUT, APEX, IN, OPEN = 26, 84, 102, 118, 138"), ("NF = 300", "NF = 238\nOLD, NEW = (1, 22, 93, 113, 133, 162, 300), (1, 26, 84, 102, 118, 138, 238)\nold = lambda f: np.interp(f, NEW, OLD)          # new clock -> preview clock\nnw = lambda f: np.interp(f, OLD, NEW)"),
         ("smooth(185, 330, f)", "smooth(185, 330, old(f))"), ("smooth(230, 320, f)", "smooth(230, 320, old(f))"), ("smooth(196, 320, f)", "smooth(196, 320, old(f))"), ("HITS = [(OUT, .16), (IN, .20)]", "HITS = [(OUT, .14), (IN, .085)]"), ("t0 = np.maximum(t0, 150)", "t0 = nw(np.maximum(t0, 150))"))
m = types.ModuleType("sea"); m.__file__ = os.path.join(HERE, "sea.py"); exec(compile(S, "sea_new_clock", "exec"), m.__dict__); sys.modules["sea"] = m
T = open(os.path.join(HERE, "scene_ducks.py")).read(); i, j = T.index("def camera(f):"), T.index("LENS = 30;"); c = T[i:j]
for x in ("smooth(90, 99, f)", "smooth(62, 92, f)", "smooth(60, 104, f)", "smooth(128, 158, f)", "smooth(136, 165, f)", "smooth(60, 95, f)", "smooth(126, 146, f)"): assert x in c; c = c.replace(x, x.replace(", f)", ", o)"))
c = swap(c, ("    c, lag = sea.chest(f)", "    o = float(sea.old(f)); c, lag = sea.chest(f)"), ("if f > 176:", "if o > 176:"), ("(f - 176) / (F_ + 16 - 176)", "(o - 176) / (316 - 176)"), ("(13.2 / r0) ** w", "(9.2 / r0) ** w"), ("math.radians(88.5)", "math.radians(80)")); T = T[:i] + c + T[j:]
i, j = T.index("turn = lambda f:"), T.index("def root(f):"); c = T[i:j]
for x in ("smooth(22, 60, f)", "smooth(98, 128, f)", "smooth(133, 150, f)", "smooth(50, 80, f)", "smooth(93, 100, f)", "smooth(130, 140, f)", "smooth(140, 150, f)", "smooth(180, 215, f)", "smooth(235, 270, f)"): c = swap(c, (x, x.replace(", f)", ", sea.old(f))")))
T = T[:i] + c + T[j:]; i, j = T.index("MOVES = ["), T.index("BH = (.205"); c = T[i:j]
T = T[:i] + "OUT, IN, OPEN, APEX = 93, 133, 162, 113; " + c.rstrip() + "\nOUT, IN, OPEN, APEX = sea.OUT, sea.IN, sea.OPEN, sea.APEX; MOVES = [(1 if s_ == 1 else int(round(float(sea.nw(s_)))), max(3, round(d_ * .85)) if d_ else 0, p_) for s_, d_, p_ in MOVES]\n" + T[j:]
T = swap(T, ("smooth(136, 146, f)", "smooth(136, 146, sea.old(f))"), ("IN + 9, 150, 205, 246)", "IN + 8, 133, 170, 200)"), ("for j, (x, y, up, op, ya) in enumerate(SPOTS):\n", "for j, (x, y, up, op, ya) in enumerate(SPOTS):\n    up, op = int(round(float(sea.nw(up)))), int(round(float(sea.nw(op))))\n"), ("smooth(170, 260, f)", "smooth(170, 260, sea.old(f))"), ("smooth(170, 300, f)", "smooth(170, 300, sea.old(f))"), ("(f - 158) * .09", "(f - 135) * .11"),
         ('kit.text("DUCKS"', 'kit.text("TOYS"'), ('"#B23A1E"', '"#22876C"'), ('"#7E2411"', '"#17604C"'), ("(F_, 6.)", "(F_, 4.8)"))
exec(compile(T, "scene_on_new_clock", "exec"), globals())
