"""where can the camera look into the shirt and see its inside at the height of the white band? run(step)"""
import time, numpy as np, bpy, human
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def run(step, lo=1, hi=None):
    sc = bpy.context.scene; NF = hi or sc.frame_end; t0 = time.time()
    for H in human.EXTRA["people"]:
        sh = H.ob["cloth"]; out = {}; q_ = sh.data.materials[0].node_tree.nodes["Stripe"]; q_ = q_.inputs[0].links[0].from_node; ZB = [q_.inputs[i].links[0].from_node.inputs[1].default_value + .001 for i in (0, 1)]
        for f in range(lo, NF + 1, step):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera.evaluated_get(dg); C = cam.matrix_world.translation; Pm = cam.calc_matrix_camera(dg, x=1080, y=1920) @ cam.matrix_world.inverted(); V, F, mi, rz, rx = [], [], [], None, None
            for k, o in H.ob.items():
                if o.type != "MESH" or k.split("_")[0] not in ("cloth", "body", "outfit"): continue
                e = o.evaluated_get(dg); m = e.to_mesh(); n = len(m.vertices); q = np.empty(n * 3, "f4"); m.vertices.foreach_get("co", q); M = np.array(e.matrix_world); q = q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; b = sum(map(len, V)); V.append(q); F += [tuple(b + i for i in p.vertices) for p in m.polygons]
                if o is sh:
                    nb = len(m.polygons); mi = np.empty(nb, int); m.polygons.foreach_get("material_index", mi); at = next((m.attributes[a] for a in ("rest", "Rest", "rest_position") if a in m.attributes), None); r = np.empty(n * 3, "f4"); at.data.foreach_get("vector", r); r = r.reshape(-1, 3); first = len(F) - nb; no = np.empty(nb * 3, "f4"); m.polygons.foreach_get("normal", no); no = no.reshape(-1, 3) @ M[:3, :3].T; pv = [p.vertices[:] for p in m.polygons]
                e.to_mesh_clear()
            V = np.concatenate(V); T = BVHTree.FromPolygons(V.tolist(), F); c = np.array([V[list(F[first + i])].mean(0) for i in range(nb)]); rc = np.array([r[list(p)].mean(0) for p in pv]); z0, z1 = ZB; idx = np.nonzero((mi == mi.max()) & (rc[:, 2] > z0) & (rc[:, 2] < z1) & (np.abs(rc[:, 0]) < .158) & (((np.array(C) - c) * no).sum(1) > 0))[0]; s = 0
            for i in idx:
                p = Vector(c[i]); w = Pm @ p.to_4d()
                if w.w <= 0 or abs(w.x / w.w) > 1 or abs(w.y / w.w) > 1: continue
                d = p - C; h = T.ray_cast(C, d.normalized(), d.length + .01)
                if h[2] is not None and h[2] == first + i: a = np.array([(lambda q: (q.x / q.w * 540, q.y / q.w * 960))(Pm @ Vector(V[j]).to_4d()) for j in F[first + i]]); s += .5 * abs(np.dot(a[:, 0], np.roll(a[:, 1], 1)) - np.dot(a[:, 1], np.roll(a[:, 0], 1)))
            if s > 60: out[f] = int(s)
        print("KIT inside", H.name, "pixels of white seen inside the shirt:", out, round(time.time() - t0), "s")
