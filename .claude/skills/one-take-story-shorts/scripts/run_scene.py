"""run_scene.py: runs inside Blender. Builds one scene and saves the wanted pictures one by one, so a stopped render goes on where it was.
blender -b --factory-startup --python-exit-code 1 -P run_scene.py -- --scene s4.py --frames 546 --size 1080x1920 --out-dir pictures/s4 (--pictures 300-360,400 | --list file.txt | --poses file.pkl | --tool name:args)
Extra folders for imports come in the environment variable STORY3D_PATH. Prints  PIC <picture> <seconds>  for every picture."""
import argparse, os, sys, time, traceback
T0 = time.time(); import bpy
p = argparse.ArgumentParser(); [p.add_argument(n, default="") for n in ("--scene", "--out-dir", "--pictures", "--list", "--poses", "--tool")]; p.add_argument("--frames", type=int); p.add_argument("--again", action="store_true")
o, _ = p.parse_known_args(sys.argv[sys.argv.index("--") + 1:]); sys.path[:0] = [q for q in os.environ.get("STORY3D_PATH", "").split(os.pathsep) if q]
def numbers(t):
    R = []
    for q in t.replace("\n", ",").split(","):
        if q.strip(): i, _, j = q.strip().partition("-"); R += range(int(i), int(j or i) + 1)
    return sorted(set(R))
path = os.path.abspath(o.scene); G = {"__name__": "__main__", "__file__": path, "__builtins__": __builtins__}; sys.path.insert(0, os.path.dirname(path))
exec(compile(open(path, encoding="utf-8").read(), path, "exec"), G); import kit3d; sc = bpy.context.scene; print(f"BUILT {time.time() - T0:.1f}", flush=True)
if sc.camera is None: raise SystemExit("the scene has no camera")
if o.poses: import human; human.dump(o.poses); print("POSES", o.poses)
elif o.tool: n, _, q = o.tool.partition(":"); __import__(n).run(*[int(v) for v in q.split(",") if v])
else:
    want = numbers(open(o.list).read() if o.list else o.pictures or f"1-{o.frames}"); os.makedirs(o.out_dir, exist_ok=True); name = lambda f: os.path.join(o.out_dir, f"{f:05d}.png"); kit3d.quality(sc)
    r = sc.render; r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth, r.image_settings.compression = "PNG", "RGB", "8", 15; r.use_file_extension = True
    for f in want:
        if not 1 <= f <= sc.frame_end: print("no picture", f, "in this scene"); continue
        if os.path.exists(name(f)) and not o.again: continue
        t = time.time(); part = name(f)[:-4] + ".part"; sc.frame_set(f); r.filepath = part; bpy.ops.render.render(write_still=True); os.replace(part + ".png", name(f)); print(f"PIC {f} {time.time() - t:.2f}", flush=True)
print("DONE", flush=True)
