"""room.py: the container he sleeps in, with everything that is in it: net, boxes on pallets, film, lamp."""
from base import *
import models as md
L, W, H = md.L, md.W, md.H; BH = (.205, .155, .165)
LIE = Matrix.LocRotScale(Vector((-2.26, .13, 1.0)), (Matrix.Rotation(rad(40), 3, "X") @ Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0)))), None)      # lying in the net: feet left, head right, face turned to the camera
SLEEP = dict(hip=(0, 0, 0), spine=(22, 0, 0), neck=(4, 0, 14), head=(-8, 6, 34), tL=(.16, .40, .20), tR=(.02, .20, .10), yL=(10, 20), yR=(6, 20), kn=(.5, .2), hL=(.55, .10, -.72), eL=(.6, -.5, 0), fL=(.3, -.35, -.9), mL=(-1, .2, 0), gL="relax", hR=(-.18, .40, -.30), eR=(1, -.2, -.5), fR=(-.9, .25, -.1), mR=(-.1, -1, 0), gR="relax", shrug=(.1, .1))
SHUT = (-91.2, -91.2, -88.6, -88.6)                              # lids of a closed box
class Room:
    def __init__(s, z=0., par=None, wrap=True, hole=None, open_=(), word="TOYS", low=()):
        """open_ = names of cartons that will be opened later: 'A12' = pallet A, column 1, layer 2 (front row). low = how many layers on pallet A and B"""
        s.root = pr.empty((0, 0, z), par=par, name="Room"); s.box = md.CutBox(s.root, hole); s.z = z; card = [pr.card_mat("Card", "#BD8A54", "#8F6238"), pr.plain("Tape", "#DDBB82", .35, .5)]; s.cart = {}; s.pal = {}; la, lb = low or (3, 4); film = md.plastic()
        solid = md.Bld()
        for nm, px, lay in (("A", .92, la), ("B", 1.98, lb)):
            p = md.pallet(s.root); p.location = (px, .62, 0); p.rotation_euler[2] = rad(1.5 if nm == "A" else -2); s.pal[nm] = p
            for k in range(lay):
                for i in range(2):
                    c = pr.Carton(BH, card, s.root, (lambda h, z_: md.stamp(h, z_, word)) if (i + k) % 3 != 1 or f"{nm}{i}{k}" in open_ else None); c.root.location = (px - .215 + .43 * i + .006 * math.sin(k * 5 + i), .43 + .008 * math.cos(k * 3 + i * 2), .142 + .336 * k); c.root.rotation_euler[2] = rad(1.6 * math.sin(k * 7 + i * 3)); c.key(1, (0, 0, 0, 0), SHUT); s.cart[f"{nm}{i}{k}"] = c
                    solid.box((px - .215 + .43 * i, .79, .142 + .336 * k + .165), (.205, .165, .165), 0, (0, 0, 1.2 * math.cos(k * 4 + i)))
            if wrap and nm == "B":
                hw, hd, zt = .455, .365, .142 + .336 * lay; b = md.Bld(); b.grid(lambda u, v: (px + hw * max(-1, min(1, 1.18 * math.copysign(abs(math.cos(u * 6.28318)) ** .22, math.cos(u * 6.28318)))) + .012 * math.sin(v * 31 + u * 40), .61 + hd * max(-1, min(1, 1.18 * math.copysign(abs(math.sin(u * 6.28318)) ** .22, math.sin(u * 6.28318)))) + .008 * math.sin(v * 23 + u * 60), .03 + v * (zt + .02)), 72, 26); s.film = b.obj("Wrap", film, s.root, 0, True); s.film.visible_shadow = False
        s.back = solid.obj("BackBoxes", card[0], s.root, .004); s.top = .142 + .336 * la
        s.lampbox = pr.empty((-.15, -.25, H - .04), par=s.root, name="LampHang"); b = md.Bld(); b.tube([(0, 0, 0), (0, 0, -.34)], .005, 6, 1); b.tube([(0, 0, -.33), (0, 0, -.36), (0, 0, -.37), (0, 0, -.40)], [.02, .05, .085, .09], 16, 1); b.obj("LampTop", [plain("LampA", "#C0392B", .4), plain("LampB", "#2B2D30", .45)], s.lampbox, 0, True).visible_shadow = False; v, f = pr.ball((0, 0, -.44), (.052, .052, .062), seg=16, ring=12); o = pr.mesh("Bulb", v, f, kit.emission("#FFE0A0", 4.), s.lampbox); o.visible_shadow = False
    def swing(s, f, k, sp=.09): return Matrix.Translation((0, .13, s.z + 1.78)) @ Matrix.Rotation(rad(k * math.sin(f * sp)), 4, "X") @ Matrix.Translation((0, -.13, -s.z - 1.78)) @ Matrix.Translation((0, 0, s.z))
    def hammock(s, M=None, name="Hammock", y=.13, full=lambda f: 1.):
        """the cargo net between two hooks; M(f) swings it. full(f) = 1: somebody lies in it, 0: empty, then it hangs narrow. y = how far back it hangs: he must be able to walk past it"""
        def fn(u, v, f):
            g = full(f); x = -2.88 + 2.72 * u; k = np.sin(np.pi * np.clip(u, 0, 1)); wd = .10 + (.42 + .58 * g) * k ** .7; y_ = y + (v - .5) * wd; z = 1.80 - .98 * k ** .85 + np.where(v < .5, -.09, .20 + .46 * g) * k * (2 * np.abs(v - .5)) ** 2.4; P = np.stack([x, y_, z], -1)
            if M: m = np.array(M(f)); P = P @ m[:3, :3].T + m[:3, 3]
            return P
        s.net = md.ropes(name, fn, 15, 9, NF if M else 1, CACHE, sea, md.rope_mat(), .010, 34, a.get("name", "shot"))
        s.ties(y)
        if not M: s.net.parent = s.root          # hangs in the container, so it tips, slides and falls with it
        return s.net
    def ties(s, y):
        """both ends of the net: a knot, a doubled rope and a steel eye, right up to the ceiling, left to the end wall"""
        b = md.Bld(); e = md.Bld()
        for (x0, z0), (x1, z1), up in (((-.16, 1.80), (.10, H - .07), True), ((-2.88, 1.80), (-L + .05, 1.98), False)):
            d = np.array([x1 - x0, 0, z1 - z0]); d = d / np.linalg.norm(d); q = np.array([-d[2], 0, d[0]]); w = np.array([0, 1., 0]); p0, p1 = np.array([x0, y, z0]), np.array([x1, y, z1]); n = 9
            for sg in (-1, 1): b.tube([tuple(p0 + (p1 - p0) * t + w * sg * (.016 + .010 * math.sin(math.pi * t)) + q * .004 * math.sin(t * 9 + sg)) for t in np.linspace(0, 1, n)], .0105, 7, 0)
            for k in range(5): b.tube([tuple(p0 - d * (.055 - .021 * k) + (q * math.cos(t) + w * math.sin(t)) * (.036 - .003 * abs(k - 2))) for t in np.linspace(0, 2 * math.pi, 15)], .0115, 6, 0, False)
            b.tube([tuple(p0 + d * .03), tuple(p0 + d * .01 - np.array([0, .03, .05])), tuple(p0 - np.array([0, .035, .13]))], .010, 6, 0)
            e.tube([tuple(p1 + (d * math.cos(t) + w * math.sin(t)) * .030) for t in np.linspace(0, 2 * math.pi, 19)], .007, 6, 0, False); e.box(tuple((p1 + (np.array([0, 0, .045]) if up else np.array([-.040, 0, 0]))).tolist()), (.055, .045, .008) if up else (.008, .045, .055))
        b.obj("HammockTies", md.rope_mat(), s.root, 0, True); e.obj("HammockEyes", md.paint("EyeSteel", "#8A8F93", .8, .5, .6, .5, 5.), s.root, .002)
    def lamp(s, energy, color="#FFC477", sw=None):
        o = lamp((0, 0, -.56), energy, color, .05, s.lampbox)
        if sw:
            for f in range(1, NF + 1, 2): s.lampbox.rotation_euler = [rad(v) for v in sw(f)]; s.lampbox.keyframe_insert("rotation_euler", frame=f)
        return o
def quay(edge=-2.5, y1=120., x=95., clutter=True):
    """concrete quay with a steel edge, a wall down to the water, tyres as fenders, painted lines, crane rails, drains and the usual harbor clutter"""
    con = md.concrete(); b = md.Bld(); b.box((0, (edge + y1) / 2, -1.6), (x, (y1 - edge) / 2, 1.6)); b.obj("Quay", con); b = md.Bld(); b.box((0, edge + .10, .02), (x, .16, .05)); b.obj("QuayEdge", md.paint("EdgeSteel", "#6B7075", .8, .5, .7, .5, 2.), None, .015); b = md.Bld(); b.box((0, edge + .75, .004), (x, .09, .002)); [b.box((q, 4.9, .004), (.06, 1.2, .002)) for q in np.arange(-30, 31, 6.7)]; b.obj("QuayLine", md.paint("LineY", "#E8B62C", 1., .7, .3, .3, 2.2)); b = md.Bld()
    for i in range(-8, 9):
        c = np.array((i * 2.9 + .8, edge - .16, -.72)); b.tube([c + np.array((.36 * math.cos(t), 0, .36 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 41)], .14, 12, 0, False); [b.tube([c + np.array((.43 * math.cos(t), -.11, .43 * math.sin(t))), c + np.array((.50 * math.cos(t), 0, .50 * math.sin(t))), c + np.array((.43 * math.cos(t), .11, .43 * math.sin(t)))], .014, 5, 0) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]
        for k in range(9): z = .36 + .055 * k; b.tube([c + np.array((.018 * math.cos(t) * (k % 2 == 0), .04 + .018 * math.cos(t) * (k % 2 == 1), z + .034 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 11)], .007, 5, 1, False)
    b.obj("Tyres", [plain("Tyre", "#1A1B1D", .8, .25), md.paint("Chain", "#6E6A66", .9, .5, .6, .5, 5.)], None, 0, True); b = md.Bld()
    for y in (10.9, 23.1) if False else (4.05, 4.25): b.box((0, y, .008), (x, .022, .012))
    b.obj("Rails", md.paint("RailSteel", "#7A7672", .9, .35, .6, .6, 3.)); b = md.Bld()
    for gx in (-9.6, 1.6, 11.):                                   # drain grates and a manhole
        b.box((gx, 3.2, .003), (.42, .20, .004), 1); [b.box((gx - .36 + .09 * i, 3.2, .010), (.022, .18, .008), 0) for i in range(9)]; [b.box((gx, 3.2 + q, .012), (.42, .02, .010), 0) for q in (-.19, .19)]
    b.tube([(-7.2, 2.8, .0), (-7.2, 2.8, .012)], .34, 28, 0); [b.box((-7.2 + .13 * i, 2.8 + .13 * j, .014), (.045, .012, .004), 0, (0, 0, 45 if (i + j) % 2 else -45)) for i in range(-2, 3) for j in range(-2, 3) if i * i + j * j < 6]; b.obj("Drains", [md.paint("Iron", "#4A4C4E", .7, .55, .5, .4, 4.), plain("Slot2", "#090A0B", .9, .1)]); r = random.Random(12)
    if clutter:
        for k in range(5): p = md.pallet(None, (.60, .50), k == 4); p.location = (-10.3 + r.uniform(-.04, .04), 2.5 + r.uniform(-.04, .04), .142 * k); p.rotation_euler[2] = rad(8 + r.uniform(-5, 5))
        b = md.Bld(); [md.barrel(b, q, m) for q, m in (((4.45, 1.3, 0), 0), ((5.12, 1.45, 0), 1), ((4.75, 1.95, 0), 0), ((-11.9, 2.7, 0), 1))]; md.coil(b, (-9.0, 1.9, 0), .26, 2, 4, .042, 3); b.obj("Barrels", [md.paint("BarrelB", "#2A5FA0", .6, .4, .6, .5, 4.), md.paint("BarrelR", "#B23B2A", .7, .4, .6, .5, 4.), md.rope_mat("QuayRope", "#A9976B")], None, 0, True); b = md.Bld()
        for cx, cy in ((-8.6, 3.3), (-6.1, 3.2), (3.7, 2.3)): b.box((cx, cy, .016), (.17, .17, .016), 0); b.tube([(cx, cy, .03), (cx, cy, .22)], [.125, .092], 24, 0); b.tube([(cx, cy, .22), (cx, cy, .36)], [.0925, .063], 24, 1); b.tube([(cx, cy, .36), (cx, cy, .46)], [.063, .042], 24, 0); b.tube([(cx, cy, .46), (cx, cy, .53)], [.0425, .025], 24, 1)
        b.obj("Cones", [md.paint("ConeO", "#E8551C", .15, .5, .5, .4, 5.), md.paint("ConeW", "#EDEBE4", .15, .45, .5, .4, 5.)], None, 0, True)
