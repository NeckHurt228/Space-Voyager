"""story3d.py: one command for the whole way from scene code to the finished Short. Works on Windows, Mac and Linux. Needs Blender 5, ffmpeg and Python 3.10+ with numpy, opencv-python, Pillow.

  doctor                      what is installed, what is missing and how to get it
  data                        fetches the free character data once (150 MB) and paints the surface pictures
  speed                       renders three real pictures of the duck film and says how long a film takes on this computer
  new NAME                    a new film folder with film.json and a first scene that already renders
  words [TRANSCRIPT.json] SCRIPT.txt   one caption per word, spelled like the script, timed like the voice
  draft [SCENE ...]           quick rough film, small pictures, every third one, with voice and captions: for the user to correct BEFORE the long render
  stills s4:300,320-330       test pictures, next to the old ones on one sheet
  render [s4 s7:1-90 ...]     all missing pictures in full quality, goes on where it stopped
  film                        puts everything together: only what changed is built again
  check                       reads the finished film: pictures, jumps, repeats, loudness, silence
  hands s4 | clothes s4       arms and hands that a real body cannot do, or that go through something | trousers through the shirt
  where 0:23                  which scene, which picture, which word; with a sheet of pictures
  fix s4:300-360              renders only these pictures again and says whether the change reaches further
  undo s4:300-360             brings the pictures from before the last fix back
  status                      how far a render is and how long it still takes
  parts [WORD]                every building block for scenes: people, containers, ship, sea, splashes, ducks, light, camera

Every command takes --film FOLDER (the folder with film.json). Without it: the current folder, or the only film in films/."""
import argparse, datetime, glob, hashlib, json, math, os, platform, re, shutil, subprocess, sys, tarfile, threading, time, urllib.request, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SKILL = os.path.dirname(HERE); WIN = os.name == "nt"; SET = os.path.join(os.path.expanduser("~"), ".story3d.json")
for s_ in (sys.stdout, sys.stderr):
    if hasattr(s_, "reconfigure"): s_.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
def stop(t): raise SystemExit("STOP: " + t)
def settings(): return json.load(open(SET, encoding="utf-8")) if os.path.exists(SET) else {}


# ---------------------------------------------------------------- where things are
def engine():
    """the folder with checkpoint/ (people, clothes, light), ducks/ (sea, props, example film) and fonts/"""
    up = [SKILL]
    while os.path.dirname(up[-1]) != up[-1]: up.append(os.path.dirname(up[-1]))
    for p in [os.environ.get("STORY3D_ENGINE", ""), os.path.join(SKILL, "engine")] + [os.path.join(u, "blender") for u in up]:
        if p and os.path.exists(os.path.join(p, "ducks", "base.py")): return p
    stop("the scene programs (folder blender/ with ducks/ and checkpoint/) are missing")
ENG = engine(); DATA = os.environ.get("STORY3D_DATA") or settings().get("data") or os.path.join(os.path.expanduser("~"), "story3d-data")


def find_blender():
    C = [os.environ.get("BLENDER", ""), settings().get("blender", ""), shutil.which("blender") or ""]
    if WIN:
        for base in {os.environ.get(v, "") for v in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)", "LOCALAPPDATA")} - {""}: C += sorted(glob.glob(os.path.join(base, "Blender Foundation", "Blender*", "blender.exe")) + glob.glob(os.path.join(base, "Programs", "Blender Foundation", "Blender*", "blender.exe")) + glob.glob(os.path.join(base, "Steam", "steamapps", "common", "Blender", "blender.exe")), key=lambda p: [int(v) for v in re.findall(r"\d+", p)], reverse=True)
    C += ["/Applications/Blender.app/Contents/MacOS/Blender"]
    for p in C:
        if p and os.path.exists(p):
            try: t = subprocess.run([p, "--version"], capture_output=True, text=True, errors="replace", timeout=60).stdout
            except (OSError, subprocess.TimeoutExpired): continue
            v = re.search(r"Blender (\d+)\.(\d+)(?:\.(\d+))?", t)
            if v: return p, tuple(int(q or 0) for q in v.groups())
    return None, None


def find_ffmpeg():
    C = [settings().get("ffmpeg", ""), shutil.which("ffmpeg") or ""]
    if WIN: b = os.environ.get("LOCALAPPDATA", ""); C += [os.path.join(b, "Microsoft", "WinGet", "Links", "ffmpeg.exe")] + glob.glob(os.path.join(b, "Microsoft", "WinGet", "Packages", "*FFmpeg*", "**", "ffmpeg.exe"), recursive=True)
    for p in C:
        if p and os.path.exists(p): return p
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return None


def tools():
    """loads the picture and sound programs; says clearly what is missing"""
    global F, K, FF
    try: import numpy, cv2, PIL
    except ImportError as e: stop(f"the Python package {e.name} is missing. With the user's yes: {sys.executable} -m pip install numpy opencv-python pillow")
    FF = find_ffmpeg()
    if not FF: stop("ffmpeg is missing. Run: story3d.py doctor")
    import finish as F, soundkit as K; F.FFMPEG = K.FFMPEG = FF; F.FONT = os.environ.get("CAPFONT") or os.path.join(ENG, "fonts", "Poppins-Bold.ttf")


def film(o):
    tools(); p = o.film or os.environ.get("STORY3D_FILM") or ("." if os.path.exists("film.json") else None)
    if not p:
        q = glob.glob(os.path.join("films", "*", "film.json"))
        if len(q) != 1: stop("which film? add --film FOLDER (the folder with film.json)" + (": " + ", ".join(os.path.dirname(v) for v in q) if q else ""))
        p = q[0]
    if not os.path.exists(p if p.endswith(".json") else os.path.join(p, "film.json")): stop("no film.json in " + p)
    f = F.Film(p); os.makedirs(f.work, exist_ok=True); return f


def numbers(t): return sorted({v for q in t.split(",") if q.strip() for i, _, j in [q.strip().partition("-")] for v in range(int(i), int(j or i) + 1)})
def places(f, L):
    """['s4:300-360', 's7'] -> [(scene, [pictures])]"""
    R = []
    for t in L or f.ids:
        i, _, q = t.partition(":")
        if i not in f.n: stop(f"there is no scene '{i}'. Scenes: " + ", ".join(f"{k} (1-{n})" for k, n in f.n.items()))
        w = [v for v in numbers(q or f"1-{f.n[i]}") if 1 <= v <= f.n[i]]
        if not w: stop(f"scene {i} has pictures 1 to {f.n[i]}")
        R.append((i, w))
    return R
def clock(t): return f"{int(t // 60)}:{t % 60:04.1f}"
def span(s): return f"{s:.0f} s" if s < 90 else f"{s / 60:.0f} min" if s < 5400 else f"{s / 3600:.1f} h"


# ---------------------------------------------------------------- Blender
BL = [None]
def blender():
    if not BL[0]:
        p, v = find_blender()
        if not p: stop("Blender is missing. Run: story3d.py doctor")
        if v < (5, 0, 0): stop(f"Blender {'.'.join(map(str, v))} is too old, the scenes need 5.0 or newer")
        BL[0] = p
    return BL[0]


def run(f, i, out, pictures=None, size=None, tag="", extra=(), args=(), samples=None, log=None, env=(), on=None, threads=0):
    """one scene in one Blender. Returns (finished without error, build seconds, [seconds per picture])"""
    q = next(s for s in f.scenes if s["id"] == i); W, H = size or f.size; path = os.path.join(f.dir, q["file"]); log = log or os.path.join(f.work, "logs", f"{tag}{i}.log"); os.makedirs(os.path.dirname(log), exist_ok=True); os.makedirs(out, exist_ok=True)
    if not os.path.exists(path): stop("the scene program is missing: " + path)
    c = [blender(), "-b", "--factory-startup", "--python-exit-code", "1"] + (["-t", str(threads)] if threads else []) + ["-P", os.path.join(HERE, "run_scene.py"), "--", "--scene", path, "--frames", str(q["pictures"]), "--fps", str(f.fps), "--size", f"{W}x{H}", "--samples", str(samples or f.cfg.get("samples", 1)), "--out-dir", out, *extra]
    for k, v in {"name": tag + i, **q.get("args", {}), **dict(a.split("=", 1) for a in args)}.items(): c += ["--arg", f"{k}={v}"]
    if pictures: t = log[:-4] + ".txt"; open(t, "w").write(",".join(map(str, pictures))); c += ["--list", t]
    e = dict(os.environ, PYTHONUTF8="1", MHDATA=os.path.join(DATA, "people"), DUCKSURF=os.path.join(DATA, "surfaces"), DUCKCACHE=os.path.join(f.work, "cache"), KITFONTS=os.path.join(ENG, "fonts"), STORY3D_PATH=os.pathsep.join((f.dir, os.path.join(ENG, "ducks"), os.path.join(ENG, "checkpoint"), os.path.join(ENG, "ducks", "work"))))
    for k, v in q.get("env", {}).items(): e[k] = f.path(v) if os.path.exists(f.path(v)) else v
    for k, v in dict(env).items(): e[k] = v
    for v in ("MHDATA", "DUCKSURF"):
        if v in os.environ: e[v] = os.environ[v]
    build, each = 0., []
    with open(log, "w", encoding="utf-8") as L:
        p = subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=e)
        try:
            for l in p.stdout:
                L.write(l)
                if l.startswith("BUILT"): build = float(l.split()[1])
                if l.startswith("PIC "): each.append(float(l.split()[2])); on and on(int(l.split()[1]), each[-1])
        except BaseException: p.kill(); raise
        ok = p.wait() == 0
    return ok, build, each


def why(f, i, tag=""):
    T = open(os.path.join(f.work, "logs", f"{tag}{i}.log"), encoding="utf-8", errors="replace").read().strip().split("\n"); return "\n".join("   " + l[:300] for l in T[-12:])


# ---------------------------------------------------------------- looking
def sheet(out, rows, width=300, columns=None, crop=None):
    """rows = [[(label, picture), ...], ...] on one sheet"""
    import numpy as np, cv2; R = []; n = columns or max(len(r) for r in rows)
    for r in rows:
        Q = []
        for t, im in r:
            if im is None: im = np.full((16, 9, 3), 40, "u1")
            h, w = im.shape[:2]
            if crop: x0, y0, x1, y1 = crop; im = im[int(y0 * h):max(int(y1 * h), int(y0 * h) + 1), int(x0 * w):max(int(x1 * w), int(x0 * w) + 1)]; h, w = im.shape[:2]
            im = cv2.resize(im[..., ::-1], (width, round(width * h / w)), interpolation=cv2.INTER_AREA if w > width else cv2.INTER_CUBIC); [cv2.putText(im, t, (6, 24), 0, .62, c, k, cv2.LINE_AA) for c, k in (((0, 0, 0), 4), ((60, 255, 255), 1))]; Q.append(im)
        h = max(q.shape[0] for q in Q); Q = [cv2.copyMakeBorder(q, 0, h - q.shape[0], 0, 3, cv2.BORDER_CONSTANT) for q in Q]; Q += [np.zeros_like(Q[0])] * (-len(Q) % n); R += [np.hstack(Q[k:k + n]) for k in range(0, len(Q), n)]
    os.makedirs(os.path.dirname(out), exist_ok=True); cv2.imencode(".jpg", np.vstack(R), [1, 90])[1].tofile(out); return out
def load(p): import numpy as np, cv2; im = cv2.imdecode(np.fromfile(p, "u1"), 1) if os.path.exists(p) else None; return None if im is None else im[..., ::-1]
def newest(f): return next((p for p in (os.path.join(f.work, f.name + ".mp4"), f.path(f.cfg.get("base") or "-"), os.path.join(f.work, f.name + "-draft.mp4")) if os.path.isfile(p)), None)
def grab(f, g, final=True):
    """picture g: from the finished film, else the raw one"""
    import cv2; p = newest(f) if final else None
    if p:
        c = cv2.VideoCapture(p); c.set(1, g - 1); ok, im = c.read(); c.release()
        if ok: return im[..., ::-1]
    k = f.source(g); r = F.Reader(f, *f.size); im = r.raw(g, k) if k else None; im = None if im is None else im.copy(); r.close(); return im
def moment(f, t):
    """'0:23', '23.5', '23s', 'g690' or 's4:300' -> picture of the film"""
    t = t.strip().lower()
    if t[:1] == "g" and t[1:].isdigit(): g = int(t[1:])
    elif re.match(r"^s\w*:\d+$", t) or t.split(":")[0] in f.n: g = f.place(t if ":" in t else t + ":1")
    else: m = re.match(r"^(?:(\d+):)?(\d+(?:[.,]\d+)?)s?$", t) or stop(f"cannot read the time '{t}'. Use 0:23, 23.5, g690 or s4:300"); g = int((int(m[1] or 0) * 60 + float(m[2].replace(",", "."))) * f.fps) + 1
    return min(max(1, g), f.total)


def c_where(o):
    f = film(o)
    for t in o.what or stop("which moment? For example: where 0:23"):
        g = moment(f, t); i, n = f.scene(g); s = (g - 1) / f.fps; k = [w for w in f.words if w[0] <= s]; j = len(k); q = next(v for v in f.scenes if v["id"] == i)
        print(f"{clock(s)} = picture {g} of the film = {i}:{n}   (scene {i} runs from {clock(f.start[i] / f.fps)} to {clock((f.start[i] + f.n[i]) / f.fps)}, program {os.path.join(f.dir, q['file'])})"); print("  scene:", q.get("note", ""))
        if f.words: print("  words:", " ".join(w[1] for w in f.words[max(0, j - 7):max(0, j - 1)]), ">>", k[-1][1] if k else "", "<<", " ".join(w[1] for w in f.words[j:j + 6]))
        G = [v for v in range(g - 4 * o.step, g + 5 * o.step, o.step) if 1 <= v <= f.total]; p = sheet(os.path.join(f.work, "look", f"where-{i}-{n}.jpg"), [[(f"{f.scene(v)[0]}:{f.scene(v)[1]}" + (" <" if v == g else ""), grab(f, v)) for v in G]], columns=5, crop=o.crop); print("  sheet:", p)


# ---------------------------------------------------------------- pictures
def tests(f, i): return os.path.join(f.work, "tests", i)
def c_stills(o):
    f = film(o); import numpy as np
    if not o.what: stop("which pictures? For example: stills s4:300,320-330")
    for i, w in places(f, o.what):
        if len(w) > 60: stop("more than 60 test pictures: use draft or fix")
        d = tests(f, i); ok, b, e = run(f, i, d, w, size=o.size, tag="t_", extra=["--again"], args=o.arg, samples=o.samples)
        if not ok: stop(f"{i} did not work:\n" + why(f, i, "t_"))
        R = []
        for n in w:
            a = load(os.path.join(d, f"{n:05d}.png")); old = grab(f, f.start[i] + n, False) if f.source(f.start[i] + n) else None; a = F.smooth(np.ascontiguousarray(a)); R += [(f"{i}:{n} old", old)] * (old is not None and not o.alone) + [(f"{i}:{n}" + (" NEW" if old is not None and not o.alone else ""), a)]
        p = sheet(os.path.join(f.work, "look", f"stills-{i}-{w[0]}.jpg"), [R], width=o.width, columns=min(len(R), 6 if len(R) % 2 == 0 else 5), crop=o.crop); print(f"{i}: {len(w)} pictures, scene built in {b:.0f} s, {np.mean(e):.1f} s per picture. Sheet: {p}   single pictures: {d}")


def c_render(o):
    f = film(o); J = [(i, [n for n in w if not (os.path.exists(f.png(i, n)) or (f.source(f.start[i] + n) == "scene"))]) for i, w in places(f, o.what)]; J = [q for q in J if q[1]]; todo = sum(len(w) for _, w in J); T0 = time.time(); done = [0]; bad = []; lock = threading.Lock(); said = [0.]
    if not J: print("nothing to do: every picture is there. Next: film"); return
    print(f"{todo} pictures in {len(J)} scenes, {o.lanes} at a time")
    def on(n, s):
        with lock:
            done[0] += 1; t = time.time() - T0
            if t - said[0] > 60: said[0] = t; print(f"  {done[0]} of {todo}, still about {span(t / done[0] * (todo - done[0]))}")
    def lane():
        while True:
            with lock:
                if not J: return
                i, w = J.pop(0)
            t = time.time(); tries = 0
            while w:
                n0 = len(w); ok, *_ = run(f, i, os.path.join(f.work, "pictures", i), w, args=o.arg, samples=o.samples, on=on); w = [n for n in w if not os.path.exists(f.png(i, n))]; tries = 0 if len(w) < n0 - 20 else tries + 1
                if w and tries >= 3: bad.append(i); print(f"  {i} stops at picture {w[0]}:\n" + why(f, i)); break
                if w: print(f"  {i}: Blender stopped, {len(w)} pictures left, starting again")
            else: print(f"  {i} finished in {span(time.time() - t)}")
    L = [threading.Thread(target=lane) for _ in range(max(1, o.lanes))]; [q.start() for q in L]; [q.join() for q in L]; print(f"{done[0]} pictures in {span(time.time() - T0)}" + (f", NOT finished: {', '.join(bad)}" if bad else ". Next: film")); sys.exit(bool(bad))


def c_draft(o):
    """small pictures, every third one, without the slow cloth: the user looks at story, timing, camera and actions, not at details"""
    f = film(o); S = o.size or (f.size[0] // 2, f.size[1] // 2); pics = os.path.join(f.work, "draft"); T0 = time.time(); J = [(i, w[::o.step3]) for i, w in places(f, o.what)]; bad = []; lock = threading.Lock()
    def lane():
        while True:
            with lock:
                if not J: return
                i, w = J.pop(0)
            ok, b, e = run(f, i, os.path.join(pics, i), w, size=S, tag="d_", extra=["--again"], args=["cloth=0", "draft=1", *o.arg]); print(f"  {i}: {len(e)} pictures" + ("" if ok else " FAILED:\n" + why(f, i, "d_"))); ok or bad.append(i)
    L = [threading.Thread(target=lane) for _ in range(max(1, o.lanes))]; [q.start() for q in L]; [q.join() for q in L]
    f.png = lambda i, n: os.path.join(pics, i, f"{n:05d}.png"); f.cfg = {**f.cfg, "base": None}; v = os.path.join(f.work, "draft-silent.mp4"); m = F.build(f, 1, f.total, v, size=S, draft=True); never = [i for i in f.ids if not any(f.source(f.start[i] + n) for n in range(1, f.n[i] + 1))]
    out = os.path.join(f.work, f.name + "-draft.mp4"); a = audio(f); subprocess.run([FF, "-v", "error", "-y", "-i", v, *(["-i", a] if a else []), "-c:v", "copy", *(["-c:a", "aac", "-b:a", "160k", "-t", f"{f.total / f.fps:.3f}"] if a else []), "-movflags", "+faststart", out], check=True); print(f"rough draft in {span(time.time() - T0)}: {out}" + (f"   (no pictures yet of {', '.join(never)})" if never else "")); sys.exit(bool(bad))


# ---------------------------------------------------------------- repairs
def differ(a, b):
    """how much two pictures differ for the eye: soft little versions, so that fine grain and video compression do not count. Also says where the most"""
    import numpy as np, cv2; s = [cv2.GaussianBlur(cv2.resize(np.ascontiguousarray(v), (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 2.5).astype("f4") for v in (a, b)]; d = np.abs(s[0] - s[1]).max(2); y, x = np.unravel_index(d.argmax(), d.shape)
    return float(np.percentile(d, 99.7)), ("top", "middle", "bottom")[min(2, 3 * y // 480)] + " " + ("left", "centre", "right")[min(2, 3 * x // 270)]


def c_fix(o):
    f = film(o); import numpy as np
    for i, w in places(f, o.what or stop("which pictures? For example: fix s4:300-360")):
        a, b = w[0], w[-1]; w = list(range(a, b + 1)); edge = [n for n in (a - 1, b + 1) if 1 <= n <= f.n[i] and f.source(f.start[i] + n)]; more = [b + 2] if b + 2 <= f.n[i] and b + 1 in edge else []; d = os.path.join(f.work, "fix", i); shutil.rmtree(d, ignore_errors=True); print(f"{i}: pictures {a} to {b}" + (", plus the neighbours " + " and ".join(map(str, edge)) + " as a test" if edge else ""))
        ok, bt, e = run(f, i, d, sorted(set(w + edge + more)), extra=["--again"], args=o.arg, samples=o.samples)
        if not ok: stop(f"{i} did not work:\n" + why(f, i))
        new = lambda n: load(os.path.join(d, f"{n:05d}.png")); wide = []
        def ready(n): q = new(n); x = new(n + 1); return F.frame(f, np.ascontiguousarray(q), None if x is None else np.ascontiguousarray(x), f.start[i] + n) if f.source(f.start[i] + n) == "base" else q          # beside a finished film the new pictures are finished too, otherwise they look paler
        for n in edge:
            g = f.start[i] + n; k = f.source(g); old = grab(f, g, k == "base"); q = new(n)
            if k == "base": q = ready(n)
            v, at = differ(q, old); print(f"   picture {n} beside the repair: difference {v:.1f} " + ("(the same)" if v < 9 else f"(nearly the same, most at the {at}: look there in the film, a wider range is cleaner)" if v < 15 else f"(NOT the same, most at the {at})")); v < 15 or wide.append(n)          # a moved arm gives 30 to 100
        show = sorted({a, b, *np.linspace(a, b, min(6, len(w))).round().astype(int).tolist()}); print("   before and after:", sheet(os.path.join(f.work, "look", f"fix-{i}-{a}-{b}.jpg"), [[(f"{i}:{n} before", grab(f, f.start[i] + n, f.source(f.start[i] + n) == "base") if f.source(f.start[i] + n) else None) for n in show], [(f"{i}:{n} after", ready(n)) for n in show]], crop=o.crop))
        if wide and not o.anyway: print(f"   NOT put into the film: the change reaches further than {a}-{b}, there would be a jump. Take a wider range on the side of picture {' and '.join(map(str, wide))} (a pose lasts until the next one in the beats list), or the whole scene: fix {i}. If the jump is hidden by a join: --anyway"); continue
        keep = os.path.join(f.work, "before", i); os.makedirs(keep, exist_ok=True); home = os.path.dirname(f.png(i, 1)); os.makedirs(home, exist_ok=True)
        for n in w + ([b + 1] if b + 1 in edge and f.source(f.start[i] + b) == "base" else []):
            q = f"{n:05d}.png"; [os.remove(os.path.join(keep, v)) for v in (q, q + ".none") if os.path.exists(os.path.join(keep, v))]
            if os.path.exists(f.png(i, n)): os.replace(f.png(i, n), os.path.join(keep, q))
            else: open(os.path.join(keep, q + ".none"), "w").close()
            os.replace(os.path.join(d, q), f.png(i, n))
        shutil.rmtree(d, ignore_errors=True); print("   put into the film. Next: film   (not better? undo " + f"{i}:{a}-{b})")


def c_undo(o):
    f = film(o)
    for i, w in places(f, o.what or stop("which pictures? For example: undo s4:300-360")):
        keep = os.path.join(f.work, "before", i); n = 0
        for v in sorted({*w, w[-1] + 1}):
            q = os.path.join(keep, f"{v:05d}.png")
            if os.path.exists(q): os.replace(q, f.png(i, v)); n += 1
            elif os.path.exists(q + ".none"):
                os.remove(q + ".none"); n += 1
                if os.path.exists(f.png(i, v)): os.remove(f.png(i, v))
        print(f"{i}: {n} pictures are back as they were. Next: film. The scene program itself is not changed back")


# ---------------------------------------------------------------- the film
def digest(*q): return hashlib.sha1(repr(q).encode()).hexdigest()
def stamp(p): s = os.stat(p); return os.path.basename(p), s.st_size, s.st_mtime_ns
def audio(f):
    """the mixed sound, made again only when voice, cues or timing changed. Without own voice and cues: the sound of the finished film"""
    v, c, d = f.path(f.cfg.get("voice", "voice.wav")), f.path(f.cfg.get("sound", "sound.py")), f.path(f.cfg.get("sounds", "sounds"))
    if os.path.exists(v) or (os.path.exists(c) and os.path.isdir(d)):
        out = os.path.join(f.work, "mix.wav"); k = digest(f.start, f.total, [stamp(p) for p in [v, c, *sorted(glob.glob(os.path.join(d, "*")))] if os.path.exists(p)], open(K.__file__, encoding="utf-8").read())
        if not (os.path.exists(out) and os.path.exists(out + ".key") and open(out + ".key").read() == k): L = K.mix(f, out); open(out + ".key", "w").write(k); print(f"sound: {len(L)} effects")
        return out
    b = f.cfg.get("base") and f.path(f.cfg["base"]); return b if b and os.path.exists(b) else None


def part_build(q):
    """one piece of the film in a program of its own: several at once keep the whole processor busy"""
    d, a, b, p, k = q; tools(); F.build(F.Film(d), a, b, p, workers=3); open(p + ".key", "w").write(k); return a, b


def c_film(o):
    f = film(o); T0 = time.time(); miss = [g for g in range(1, f.total + 1) if not f.source(g)]; code = digest(open(F.__file__, encoding="utf-8").read(), [open(p, encoding="utf-8").read() for p in [os.path.join(f.dir, "effects.py")] if os.path.exists(p)], f.size, f.joins, f.cfg.get("end_dark"), f.total)
    if miss: q = {}; [q.setdefault(f.scene(g)[0], []).append(f.scene(g)[1]) for g in miss]; stop(f"{len(miss)} pictures are missing: " + ", ".join(f"{i} ({len(n)}, first {n[0]})" for i, n in q.items()) + ". Run render first")
    d = os.path.join(f.work, "pieces"); os.makedirs(d, exist_ok=True); L, J = [], []; made = 0
    for a, b in f.pieces():
        S = []
        for g in range(max(1, a - 1), min(b + 1, f.total) + 1): k = f.source(g); i, n = f.scene(g); S.append(stamp(f.png(i, n)) if k == "png" else (k, n if k == "scene" else g, stamp(os.path.join(f.work, "scenes", i + ".mp4") if k == "scene" else f.path(f.cfg["base"]))))
        W = [w for w in f.words if (a - 90) / f.fps <= w[0] <= (b + 1) / f.fps]; k = digest(code, S, W, a, b); p = os.path.join(d, f"p{a:05d}.mp4"); L.append(p)
        if os.path.exists(p) and os.path.exists(p + ".key") and open(p + ".key").read() == k: continue
        J.append((f.dir, a, b, p, k))
    if J:
        from concurrent.futures import ProcessPoolExecutor, as_completed; print(f"putting {len(J)} of {len(L)} pieces together")
        with ProcessPoolExecutor(min(len(J), 8, max(1, (os.cpu_count() or 2) // 2))) as ex:
            for q in as_completed([ex.submit(part_build, j) for j in J]): a, b = q.result(); made += 1; print(f"  {f.scene(a)[0]}:{f.scene(a)[1]}-{f.scene(b)[1]} done, {span(time.time() - T0)}")
    print(f"{made} of {len(L)} pieces were new"); t = os.path.join(d, "list.txt"); open(t, "w", encoding="utf-8").write("".join("file '" + p.replace("\\", "/").replace("'", "'\\''") + "'\n" for p in L)); a = audio(f); T = f.total / f.fps; s = os.path.join(f.work, "sound.wav")
    if a:
        j = subprocess.run([FF, "-nostats", "-hide_banner", "-i", a, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr; q = json.loads(j[j.rindex("{"):j.rindex("}") + 1])
        quiet = not math.isfinite(float(q["input_i"])); af = "" if quiet else f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true,"; subprocess.run([FF, "-v", "error", "-y", "-i", a, "-vn", "-af", af + f"aresample=48000,asetpts=N/SR/TB,apad,atrim=0:{T:.6f}", "-c:a", "pcm_s16le", s], check=True)
    out = os.path.join(f.work, f.name + ".mp4"); part = out[:-4] + ".part.mp4"
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, *(["-i", s, "-map", "0:v", "-map", "1:a"] if a else []), "-c:v", "copy", *(["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"] if a else []), "-movflags", "+faststart", part], check=True)
    if os.path.exists(out): os.replace(out, out[:-4] + "-before.mp4")
    os.replace(part, out); print(f"film in {span(time.time() - T0)}: {out}   {os.path.getsize(out) / 1e6:.0f} MB, {T:.1f} s, {f.size[0]}x{f.size[1]}" + ("" if a else "   WITHOUT SOUND") + "\nNext: check, then look at the pictures around every repair")


def part_check(q):
    import cv2, numpy as np; p, a, b = q; c = cv2.VideoCapture(p); c.set(1, max(a - 1, 0)); D, M, last = {}, {}, None
    for g in range(max(a - 1, 0), b):
        ok, im = c.read()
        if not ok: return D, M, g
        s = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (135, 240), interpolation=cv2.INTER_AREA).astype("f4"); M[g] = float(s.mean())
        if last is not None: D[g] = float(np.abs(s - last).mean())
        last = s
    return D, M, None


def c_check(o):
    f = film(o); import cv2; from concurrent.futures import ProcessPoolExecutor; p = o.what[0] if o.what else os.path.join(f.work, f.name + ".mp4"); os.path.exists(p) or stop("no finished film yet: " + p); c = cv2.VideoCapture(p); N, W, H = int(c.get(7)), int(c.get(3)), int(c.get(4)); c.release(); n = min(8, os.cpu_count() or 2); bad = []
    with ProcessPoolExecutor(n) as ex: R = list(ex.map(part_check, [(p, N * k // n, N * (k + 1) // n) for k in range(n)]))
    D, M = {}, {}; [(D.update(d), M.update(m), q is None or bad.append(f"picture {q + 1} cannot be read")) for d, m, q in R]; name = lambda g: "{}:{}".format(*f.scene(min(g + 1, f.total))); near = lambda g: any(abs(g - j) <= 3 for j in f.cut)
    if N != f.total: bad.append(f"{N} pictures instead of {f.total}")
    if min(W, H) < 1080: bad.append(f"only {W}x{H}, the user wants 1080x1920 or more")
    still = [g for g in D if D[g] < .05 and g < f.total - 5]; jump = [g for g in D if not near(g) and D[g] > 3 * max(D.get(g - 1, 99), D.get(g + 1, 99), 2)]
    if still: bad.append("repeated pictures at " + ", ".join(map(name, still[:12])))
    if jump: bad.append("sudden jumps at " + ", ".join(f"{name(g)} ({D[g]:.0f})" for g in jump[:12]) + "   (fine only if something really bangs there)")
    t = subprocess.run([FF, "-nostats", "-hide_banner", "-i", p, "-map", "0:a?", "-af", "ebur128=peak=true,silencedetect=n=-50dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr; I, P = re.findall(r"I:\s+(-?[\d.]+) LUFS", t), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t); q = re.findall(r"silence_start: (-?[\d.]+)", t); q = [v for v in q if float(v) < N / f.fps - .5]
    if not I: bad.append("no sound" if "Audio:" not in t else "the sound could not be measured: " + t.strip().split("\n")[-1][:200])
    elif not -16 < float(I[-1]) < -12.5: bad.append(f"loudness {I[-1]} LUFS, wanted about -14")
    if q: bad.append("silence at " + ", ".join(clock(float(v)) for v in q[:8]))
    rate = os.path.getsize(p) * 8e-6 / max(.1, N / f.fps); rate > 18 and bad.append(f"{rate:.0f} Mb/s, wanted at most 16: some phones lose the sound")
    if f.words: late = [w[1] for w in f.words if w[0] > f.total / f.fps]; late and bad.append("captions after the end: " + " ".join(late))
    print(f"{p}\n  {N} pictures, {W}x{H}, {N / f.fps:.1f} s, {os.path.getsize(p) / 1e6:.0f} MB, brightness {min(M.values()):.0f} to {max(M.values()):.0f}" + (f", {I[-1]} LUFS, peak {P[-1]} dBFS" if I else "") + ("".join("\n  PROBLEM: " + v for v in bad) if bad else "\n  all checks fine. These checks cannot see whether a hand or a face looks wrong: look at the pictures too")); sys.exit(bool(bad))


def c_hands(o):
    f = film(o)
    for i, _ in places(f, o.what or stop("which scene? For example: hands s4")):
        p = os.path.join(f.work, "poses", i + ".pkl"); os.makedirs(os.path.dirname(p), exist_ok=True); ok, *_ = run(f, i, os.path.join(f.work, "poses"), tag="p_", size=(360, 640), extra=["--poses", p], args=["cloth=0", *o.arg], env={"POSELOG": "1"})
        if not ok: stop(f"{i} did not work:\n" + why(f, i, "p_"))
        r = subprocess.run([sys.executable, os.path.join(ENG, "ducks", "joints.py"), p], capture_output=True, text=True, errors="replace", env=dict(os.environ, PYTHONUTF8="1")); print((r.stdout.strip() or "nobody with arms in this scene") if r.returncode == 0 else "the check broke:\n" + r.stderr[-800:])


def c_clothes(o):
    f = film(o)
    for i, w in places(f, o.what or stop("which scene? For example: clothes s4:1-100")):
        print("poke: trousers through the shirt, {picture: (points, millimetres)}. Under 5 points are mostly hidden, look at them: stills. inside: white band seen through the sleeve, should be empty")
        for t in ("pokechk", "inside"): ok, *_ = run(f, i, os.path.join(f.work, "poses"), tag="k_", size=(360, 640), extra=["--tool", f"{t}:{o.step},{w[0]},{w[-1]}"], args=o.arg); print("\n".join(l.strip() for l in open(os.path.join(f.work, "logs", f"k_{i}.log"), encoding="utf-8", errors="replace") if l.startswith("KIT " + ("poke" if t == "pokechk" else "inside"))) if ok else why(f, i, "k_"))


def c_sound(o): f = film(o); p = audio(f); print("sound:", p or "no voice and no sounds yet")
def c_status(o):
    f = film(o); now = time.time(); A = []
    for i in f.ids: k = [f.source(f.start[i] + n) for n in range(1, f.n[i] + 1)]; t = [os.path.getmtime(p) for p in glob.glob(os.path.join(f.work, "pictures", i, "*.png"))]; A += t; left = sum(v is None for v in k); print(f"  {i:5s} {f.n[i] - left:4d} of {f.n[i]:4d}" + ("" if left else "  ready") + (f"  ({k.count('png')} fresh)" if k.count("png") else ""))
    left = sum(f.source(g) is None for g in range(1, f.total + 1)); r = [t for t in A if now - t < 1200]; print(f"{f.total - left} of {f.total} pictures" + (f", about {span(left * (now - min(r)) / len(r))} left at the speed of the last 20 minutes" if left and len(r) > 3 else ""))


# ---------------------------------------------------------------- captions
def listen(f):
    """speech recognition on this computer: when is which word said?"""
    v = f.path(f.cfg.get("voice", "voice.wav")); os.path.exists(v) or stop("no voice file yet: " + v)
    try: from faster_whisper import WhisperModel
    except ImportError: stop(f'speech recognition is missing. With the user\'s yes: "{sys.executable}" -m pip install faster-whisper   (it fetches about 500 MB the first time). Or give a transcript with word times: words TRANSCRIPT.json SCRIPT.txt')
    own = os.path.join(os.path.expanduser("~"), ".cache", "clip-coach", "whisper-small-ct2"); m = WhisperModel(own if os.path.exists(os.path.join(own, "model.bin")) else "small", device="cpu", compute_type="int8"); x = K.decode(v); import numpy as np; n = int(len(x) / 3); S, _ = m.transcribe(np.interp(np.arange(n) * 3., np.arange(len(x)), K.band(x, None, 7000)).astype("f4"), language=f.cfg.get("language", "en"), beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    R = [dict(word=w.word.strip(), start=w.start, end=w.end) for s in S for w in s.words]; json.dump(R, open(os.path.join(f.work, "transcript.json"), "w", encoding="utf-8")); return R
def c_words(o):
    """spelling from the script, time from the speech recognition, start of a word after a pause from the voice itself"""
    from difflib import SequenceMatcher; import numpy as np; f = film(o); 1 <= len(o.what) <= 2 or stop("words SCRIPT.txt   or, with a transcript that has a time for every word: words TRANSCRIPT.json SCRIPT.txt")
    J = json.load(open(o.what[0], encoding="utf-8")) if len(o.what) == 2 else listen(f); J = J["words"] if isinstance(J, dict) and "words" in J else [w for s in J.get("segments", []) for w in s["words"]] if isinstance(J, dict) else J
    H = [((w.get("word") or w.get("text") or w.get("w") or "").strip(), float(w["start"]), float(w["end"])) for w in J if w.get("type", "word") == "word"]; S = open(o.what[-1], encoding="utf-8").read().split(); S = [w for w in S if re.search(r"\w", w)]; n = lambda w: re.sub(r"\W", "", w).lower(); M = SequenceMatcher(None, [n(w) for w in S], [n(w) for w, *_ in H], False); T = [None] * len(S); odd = []
    if M.ratio() < .6: stop(f"only {M.ratio():.0%} of the transcript fits this script: wrong file, or a transcript without a time for every word")
    for t, a, b, c, d in M.get_opcodes():
        if t == "equal": T[a:b] = [H[c + k][1:] for k in range(b - a)]
        elif b > a:
            x0, x1 = (H[c][1], H[d - 1][2]) if d > c else (H[c - 1][2] if c else 0., H[c][1] if c < len(H) else H[-1][2]); L = np.cumsum([0] + [len(w) + 1 for w in S[a:b]]); T[a:b] = [(x0 + (x1 - x0) * L[k] / L[-1], x0 + (x1 - x0) * L[k + 1] / L[-1]) for k in range(b - a)]; odd.append(f"{clock(x0)} script '{' '.join(S[a:b])}', heard '{' '.join(w for w, *_ in H[c:d])}'")
    v = f.path(f.cfg.get("voice", "voice.wav")); moved = 0; E = None
    if os.path.exists(v): x = K.decode(v); h = K.SR // 100; E = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); E = E > .06 * np.percentile(E, 95)
    R = []
    for w, (a, b) in zip(S, T):
        if E is not None:
            i = int(a * 100); j = i
            while j < min(len(E) - 3, int(b * 100) + 60) and not E[j:j + 3].all(): j += 1
            if j - i >= 8 and E[j:j + 3].all(): a = j / 100; moved += 1          # recognition starts a word inside the pause before it: wait until the voice really starts
        R.append([round(max(a, R[-1][0] + .06 if R else 0), 2), re.sub(r"[.,!?;:\"“”]", "", w)])
    p = os.path.join(f.dir, f.cfg.get("words", "words.json")); json.dump(R, open(p, "w", encoding="utf-8"), ensure_ascii=False); print(f"{len(R)} captions: {p}\n  {moved} moved to where the voice starts" + "".join("\n  DIFFERENT, listen: " + q for q in odd))


# ---------------------------------------------------------------- this computer
ARA = ("https://registry.npmjs.org/ara3d-data/-/ara3d-data-1.4.0.tgz", "31493adf286a733f5c066eef152b1ce3c6e616f2e6a99041e69ab7a33caabb1e", "x_ara", "package/assets/base.pack"); ANNY = ("https://files.pythonhosted.org/packages/5d/da/f0c21b55e0880e19dc109fc7f414447e2e78101068ebf6368ede77b1c958/anny-0.6.2-py3-none-any.whl", "bad70bdc2be0dfa9880d60129c3a1339678f08f493184f637dc2825c3e27b8d2", "x_anny", "anny/data/mpfb2/targets/macrodetails/universal-male-young-averagemuscle-averageweight.target.gz")
def have_people(): return all(os.path.exists(os.path.join(DATA, "people", d, *t.split("/"))) for _, _, d, t in (ARA, ANNY))
def have_surfaces(): return len(glob.glob(os.path.join(DATA, "surfaces", "*.png"))) >= 30
def c_data(o):
    tools(); P = os.path.join(DATA, "people"); os.makedirs(P, exist_ok=True)
    for url, sha, d, test in (ARA, ANNY):
        if os.path.exists(os.path.join(P, d, *test.split("/"))): continue
        t = os.path.join(P, d + ".part"); print("fetching", url); h = hashlib.sha256()
        with urllib.request.urlopen(url, timeout=60) as r, open(t, "wb") as w:
            while True:
                b = r.read(1 << 20)
                if not b: break
                h.update(b); w.write(b)
        if h.hexdigest() != sha: os.remove(t); stop("the download is damaged or was changed, nothing unpacked")
        x = os.path.join(P, d); os.makedirs(x, exist_ok=True)
        if url.endswith("tgz"):
            with tarfile.open(t) as q: q.extractall(x, filter="data")
        else:
            with zipfile.ZipFile(t) as q: q.extractall(x)
        os.remove(t)
    print("characters: ready (MakeHuman data, CC0, free for everything)"); T = time.time()
    if not have_surfaces(): subprocess.run([sys.executable, os.path.join(ENG, "ducks", "surfaces.py"), os.path.join(DATA, "surfaces")], check=True, env=dict(os.environ, PYTHONUTF8="1", KITFONTS=os.path.join(ENG, "fonts")))
    print(f"surfaces: ready ({span(time.time() - T)})   folder: {DATA}")


GPU = "import bpy\ntry:\n import gpu\n try: gpu.init()\n except Exception: pass\n print('CARD', gpu.platform.renderer_get(), '|', gpu.platform.backend_type_get())\nexcept Exception as e: print('CARD unknown', e)"
def c_doctor(o):
    S = settings()
    for q in o.set: k, v = q.split("=", 1); S[k] = v
    if o.set: json.dump(S, open(SET, "w", encoding="utf-8"), indent=1); print("saved in", SET)
    todo = []; line = lambda ok, n, t, fix="": (print(("  ok       " if ok else "  MISSING  ") + f"{n}: {t}"), ok or todo.append(fix)); print(f"{platform.system()} {platform.release()}, {os.cpu_count()} processor threads, Python {platform.python_version()}"); line(sys.version_info >= (3, 10), "Python", platform.python_version(), "winget install -e --id Python.Python.3.13")
    p, v = find_blender(); line(bool(p) and v >= (5, 0, 0), "Blender", f"{'.'.join(map(str, v))} at {p}" if p else "not found", "winget install -e --id BlenderFoundation.Blender" if WIN else "https://www.blender.org/download/")
    if p and v >= (5, 0, 0): r = subprocess.run([p, "-b", "--factory-startup", "--python-expr", GPU], capture_output=True, text=True, errors="replace", timeout=180); c = re.search(r"^CARD (.*)$", r.stdout, re.M); c = c[1] if c else "could not ask"; print("           graphics card Blender uses:", c, "  <- this is the processor, not a card: everything will be slow" if re.search("llvmpipe|softpipe|Basic Render|SwiftShader", c) else ""); v[:2] == (5, 2) or print(f"           note: built and tested with Blender 5.2, this is {v[0]}.{v[1]}")
    f = find_ffmpeg(); line(bool(f), "ffmpeg", f or "not found", "winget install -e --id Gyan.FFmpeg" if WIN else "install ffmpeg"); miss = []
    for m, n in (("numpy", "numpy"), ("cv2", "opencv-python"), ("PIL", "pillow")):
        try: __import__(m)
        except ImportError: miss.append(n)
    line(not miss, "Python packages", "missing " + ", ".join(miss) if miss else "numpy, opencv, pillow", f'"{sys.executable}" -m pip install ' + " ".join(miss)); d = DATA
    while not os.path.isdir(d): d = os.path.dirname(d)
    for n, q in (("this folder", os.getcwd()), ("data folder", d)): g = shutil.disk_usage(q).free / 1e9; line(g > 30, "free disk, " + n, f"{g:.0f} GB" + ("" if g > 30 else ", a film needs about 30"), "free some space, or: doctor --set data=D:\\story3d-data")
    line(have_people(), "character data", os.path.join(DATA, "people"), "story3d.py data"); line(have_surfaces(), "surface pictures", os.path.join(DATA, "surfaces"), "story3d.py data")
    if todo: print("To do (ask the user before installing anything):"); [print("   ", t) for t in dict.fromkeys(todo)]
    else: print("everything is there. First time on this computer: story3d.py speed")
    sys.exit(bool(todo))


def c_speed(o):
    """three real pictures of the duck film: harbor, two people, cloth"""
    o.film = os.path.join(ENG, "ducks"); os.environ["STORY3D_WORK"] = os.path.join(DATA, "speed"); f = film(o); T = []
    for k in ([o.samples] if o.samples else [1, 16]):
        if T and T[0][2] > 5: print("  16 samples are left out: without a fast graphics card they would take many times as long. To see them anyway: speed --samples 16"); break
        t = time.time(); ok, b, e = run(f, "s1", os.path.join(f.work, f"samples{k}"), [30, 45, 60, 75, 88], tag=f"v{k}_", extra=["--again"], samples=k)
        if not ok: stop("the test scene did not work:\n" + why(f, "s1", f"v{k}_"))
        s = sum(e[1:]) / len(e[1:]); T.append((k, b, s)); print(f"  {k} sample{'s' * (k > 1)} per point: scene built in {b:.0f} s, then {s:.1f} s per picture at {f.size[0]}x{f.size[1]}")
    for k, b, s in T: print(f"  a 60 second film (1800 pictures, 9 scenes) with {k}: about {span(1800 * s + 9 * b)} plus 10 minutes for sound and joining. Big water scenes are slower, so count on up to twice that")
    R = [[(f"{k} samples, {n}", load(os.path.join(f.work, f"samples{k}", f"{n:05d}.png"))) for n in (30, 60, 88)] for k, *_ in T]; print("  pictures side by side:", sheet(os.path.join(f.work, "look", "speed.jpg"), R, width=420))


def c_parts(o):
    """the building blocks scenes can use, read straight from the programs"""
    import ast
    for m in ("base", "models", "props", "room", "raft", "sea", "leak", "cast", "looks", "act", "human", "cloth", "kit3d"):
        p = next((q for q in (os.path.join(ENG, d, m + ".py") for d in ("ducks", "checkpoint")) if os.path.exists(q)), None); R = []
        for n in ast.parse(open(p, encoding="utf-8").read()).body:
            if not isinstance(n, (ast.FunctionDef, ast.ClassDef)) or n.name.startswith("_"): continue
            d = (ast.get_docstring(n) or "").split("\n")[0]; s = f"{m}.{n.name}" + (f"({ast.unparse(n.args)})" if isinstance(n, ast.FunctionDef) else "  [class: " + ", ".join(q.name for q in n.body if isinstance(q, ast.FunctionDef) and q.name[0] != "_") + "]"); R += [s + ("   " + d if d else "")]
        R = [r for r in R if all(w.lower() in r.lower() for w in o.what)]; R and print(f"== {p}\n" + "\n".join("  " + r[:330] for r in R))


def c_new(o):
    o.what or stop("give the film a short name, for example: new volcano-slide"); n = re.sub(r"[^a-z0-9]+", "-", o.what[0].lower()).strip("-"); d = os.path.join("films", n); os.path.exists(d) and stop(d + " exists already"); shutil.copytree(os.path.join(SKILL, "template"), d); p = os.path.join(d, "film.json"); t = open(p, encoding="utf-8").read().replace("NAME", n); open(p, "w", encoding="utf-8").write(t); print(f"{d}: film.json, s1.py (a small scene that renders), sound.py. Try: stills s1:1,30,60 --film {d}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="story3d.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("command", choices=sorted(k[2:] for k in globals() if k.startswith("c_"))); p.add_argument("what", nargs="*"); p.add_argument("--film"); p.add_argument("--arg", action="append", default=[], help="name=value for the scene program"); p.add_argument("--set", action="append", default=[], help="doctor: blender=PATH, ffmpeg=PATH or data=FOLDER")
    p.add_argument("--size", type=lambda t: tuple(int(v) for v in t.lower().split("x"))); p.add_argument("--samples", type=int); p.add_argument("--lanes", type=int, default=1, help="scenes at the same time"); p.add_argument("--step", type=int, help="where: pictures between two on the sheet, clothes: test every n-th, draft: render every n-th"); p.add_argument("--width", type=int, default=420, help="width of one picture on a sheet")
    p.add_argument("--crop", type=lambda t: [float(v) for v in t.split(",")], help="left,top,right,bottom in parts of the picture, for example .3,.4,.7,.6"); p.add_argument("--alone", action="store_true", help="stills: without the old pictures"); p.add_argument("--anyway", action="store_true", help="fix: put it in although the neighbours differ"); o = p.parse_intermixed_args(); o.step3 = o.step or 3; o.step = o.step or (6 if o.command == "clothes" else 3)
    sys.stdout.reconfigure(line_buffering=True, errors="replace")          # progress is readable at once, also in the background
    import multiprocessing; multiprocessing.set_start_method("spawn"); globals()["c_" + o.command](o)          # spawn is what Windows does: the same way everywhere, so it is tested everywhere
