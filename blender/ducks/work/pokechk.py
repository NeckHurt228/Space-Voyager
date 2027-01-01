"""measures where trousers and shirt go through each other: trousers as they were, and pulled in. Both ways: trouser points outside the shirt, shirt points inside the trousers"""
import sys, time, numpy as np, bpy, human
from mathutils.bvhtree import BVHTree
def run(step, lo=1, hi=None):
    sc = bpy.context.scene; NF = hi or sc.frame_end; t0 = time.time()
    for H in human.EXTRA["people"]:
        sh, tr = H.ob["cloth"], H.ob["outfit_male_casualsuit04"]; [setattr(m, "show_viewport", False) for o_ in (sh, tr) for m in o_.modifiers if m.type in ("SUBSURF", "SOLIDIFY")]; me = tr.data; new = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", new); idx = np.nonzero(H.under > .010)[0]; R = {}; dh = np.empty(len(sh.data.vertices), "f4"); sh.data.attributes["dhem"].data.foreach_get("value", dh)
        for name, co in (("before", H.pants0.ravel()), ("now", new)):
            me.vertices.foreach_set("co", co); me.update(); R[name] = {}
            for f in range(lo, NF + 1, step):
                sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); a = sh.evaluated_get(dg); b = tr.evaluated_get(dg); G = []
                for o in (a, b): m = o.to_mesh(); V = np.empty(len(m.vertices) * 3, "f4"); m.vertices.foreach_get("co", V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); V = V @ M[:3, :3].T + M[:3, 3]; G.append((V, BVHTree.FromPolygons(V.tolist(), [p.vertices[:] for p in m.polygons]))); o.to_mesh_clear()
                n = w = 0
                for P, t, sg in ((G[0][0], G[1][1], -1), (G[1][0][idx], G[0][1], 1)):
                    for p in P.tolist():
                        l, no, _, d = t.find_nearest(p, .04)
                        if l is None: continue
                        s = sg * sum((p[k] - l[k]) * no[k] for k in range(3))
                        if s > .0010: n += 1; w = max(w, s)
                if n: R[name][f] = (n, round(w * 1000, 1))
        print("KIT poke", H.name, *(f"{k}: {len(v)} of {len(range(lo, NF + 1, step))}, worst {max(v.values(), default=0)} at {dict(sorted(v.items(), key=lambda q: -q[1][0])[:8])};" for k, v in R.items()), round(time.time() - t0), "s")
