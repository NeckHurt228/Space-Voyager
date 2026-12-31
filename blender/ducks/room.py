"""room.py: the container he sleeps in, with everything that is in it: net, boxes on pallets, film, lamp."""
from base import *
import models as md
L, W, H = md.L, md.W, md.H; BH = (.205, .155, .165)
LIE = Matrix.LocRotScale(Vector((-2.26, .13, .97)), (Matrix.Rotation(rad(40), 3, "X") @ Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0)))), None)      # lying in the net: feet left, head right, face turned to the camera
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
        s.lampbox = pr.empty((-.15, -.25, H - .04), par=s.root, name="LampHang"); b = md.Bld(); b.tube([(0, 0, 0), (0, 0, -.34)], .005, 6, 1); b.tube([(0, 0, -.33), (0, 0, -.36), (0, 0, -.37), (0, 0, -.40)], [.02, .05, .085, .09], 16, 1); b.obj("LampTop", [plain("LampA", "#C0392B", .4), plain("LampB", "#2B2D30", .45)], s.lampbox, 0, True); v, f = pr.ball((0, 0, -.44), (.052, .052, .062), seg=16, ring=12); o = pr.mesh("Bulb", v, f, kit.emission("#FFE0A0", 4.), s.lampbox); o.visible_shadow = False
    def swing(s, f, k, sp=.09): return Matrix.Translation((0, .13, s.z + 1.78)) @ Matrix.Rotation(rad(k * math.sin(f * sp)), 4, "X") @ Matrix.Translation((0, -.13, -s.z - 1.78)) @ Matrix.Translation((0, 0, s.z))
    def hammock(s, M=None, name="Hammock"):
        """the cargo net between two hooks; M(f) swings it"""
        def fn(u, v, f):
            x = -2.88 + 2.72 * u; k = np.sin(np.pi * np.clip(u, 0, 1)); wd = .10 + 1.0 * k ** .7; y = .13 + (v - .5) * wd; z = 1.80 - .98 * k ** .85 + np.where(v < .5, .02, .66) * k * (2 * np.abs(v - .5)) ** 2.4; P = np.stack([x, y, z], -1)
            if M: m = np.array(M(f)); P = P @ m[:3, :3].T + m[:3, 3]
            return P
        s.net = md.ropes(name, fn, 15, 9, NF if M else 1, CACHE, sea, md.rope_mat(), .010, 34, a.get("name", "shot"))
        if not M: s.net.parent = s.root          # hangs in the container, so it tips, slides and falls with it
        return s.net
    def lamp(s, energy, color="#FFC477", sw=None):
        o = lamp((0, 0, -.56), energy, color, .05, s.lampbox)
        if sw:
            for f in range(1, NF + 1, 2): s.lampbox.rotation_euler = [rad(v) for v in sw(f)]; s.lampbox.keyframe_insert("rotation_euler", frame=f)
        return o
def quay(edge=-2.5, y1=120., x=95.):
    """concrete quay with a steel edge, a wall down to the water, tyres as fenders and yellow line"""
    con = md.concrete(); b = md.Bld(); b.box((0, (edge + y1) / 2, -1.6), (x, (y1 - edge) / 2, 1.6)); b.obj("Quay", con); b = md.Bld(); b.box((0, edge + .10, .02), (x, .16, .05)); b.obj("QuayEdge", md.paint("EdgeSteel", "#6B7075", .6, .5), None, .015); b = md.Bld(); b.box((0, edge + .75, .004), (x, .09, .002)); b.obj("QuayLine", md.paint("LineY", "#E8B62C", .6, .7)); b = md.Bld()
    for i in range(-8, 9):
        c = np.array((i * 2.9 + .8, edge - .16, -.72)); b.tube([c + np.array((.36 * math.cos(t), 0, .36 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 29)], .14, 10, 0, False); b.tube([c + np.array((0, .02, .34)), c + np.array((0, .06, .75))], .02, 5, 1)
    b.obj("Tyres", [plain("Tyre", "#1E1F21", .8, .25), plain("Chain", "#7D8286", .4, .6)], None, 0, True)
