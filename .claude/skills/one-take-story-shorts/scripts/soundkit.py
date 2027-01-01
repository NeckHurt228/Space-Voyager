"""soundkit.py: the sound of a film, made only from recordings, never from generated noise (that sounds like a broken TV).
The film's own sound.py is a list of cues and uses:
  ev(scene, picture, name, lev, a, d, at, lo, hi, pan, rate, fi, fo)   one sound: seconds a .. a+d of recording <name>, second 'at' of it lands on that picture, its loudest moment is lev dB
  bed(scene0, picture0, scene1, picture1, name, lev, a, b, lo, hi, fi, fo, curve)   a place or running water, looped without a seam; curve = [(scene, picture, dB), ...] makes it louder and quieter
  whoosh(scene, picture, lev)   the camera whip      r = random numbers that are the same every time      bus=water: dull, as heard under water
Rules: a sound only plays when its cause can be seen or was just seen; quiet places stay 20 dB under the voice; no hiss above 9 kHz from water."""
import math, os, subprocess, wave
import numpy as np
SR = 48000; FFMPEG = "ffmpeg"          # story3d.py fills in where ffmpeg is


def decode(file):
    p = subprocess.run([FFMPEG, "-v", "error", "-i", file, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if p.returncode: raise SystemExit(f"cannot read {file}: {p.stderr.decode(errors='replace')[:300]}")
    return np.frombuffer(p.stdout, "f4").astype(float)
def band(x, lo=None, hi=None):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones(len(f))
    if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6)
    if hi: g *= 1 / np.sqrt(1 + (f / hi) ** 6)
    return np.fft.irfft(X * (g if x.ndim == 1 else g[:, None]), len(x), axis=0)
def loud(x, w=.1): k = min(len(x), int(w * SR)); c = np.cumsum(np.r_[0, x * x]); return math.sqrt(max(1e-12, (c[k:] - c[:-k]).max() / k))


def save(out, x): w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()


def mix(film, out):
    """plays the cues of the film, puts the voice on top (the sounds step back while it talks) and writes out. Returns the list of cues [(second, recording, dB)]"""
    FPS = film.fps; N = film.total * SR // FPS; air, water = np.zeros((N, 2)), np.zeros((N, 2)); RAW, LOG = {}, []; folder = film.path(film.cfg.get("sounds", "sounds")); G = lambda s, f: int((film.start[s] + f - 1) * SR / FPS)
    def raw(n):
        if n not in RAW:
            p = next((q for q in (os.path.join(folder, n + e) for e in (".mp3", ".wav", ".m4a", ".ogg")) if os.path.exists(q)), None)
            if not p: raise SystemExit(f"the recording '{n}' is missing in {folder}")
            RAW[n] = decode(p)
        return RAW[n]
    def add(bus, i, x, pan):
        a, b = max(0, i), min(N, i + len(x))
        if b > a: x = x[a - i:b - i]; bus[a:b, 0] += x * math.cos((pan + 1) * math.pi / 4) * 1.414; bus[a:b, 1] += x * math.sin((pan + 1) * math.pi / 4) * 1.414
    def ev(s, f, n, lev, a=0., d=None, at=0., lo=60, hi=9000, pan=0., rate=1., fi=.004, fo=.12, bus=None):
        x = raw(n)[int(a * SR):None if d is None else int((a + d) * SR)]
        if rate != 1: m = int(len(x) / rate); x = np.interp(np.arange(m) * rate, np.arange(len(x)), x)
        x = band(x, lo, hi); k = len(x); t = np.arange(k) / SR; x = x * np.minimum(1, t / fi) * np.clip((k / SR - t) / fo, 0, 1); x *= 10 ** (lev / 20) / loud(x); add(air if bus is None else bus, G(s, f) - int((at - a) / rate * SR), x, pan); LOG.append((round((film.start[s] + f - 1) / FPS, 2), n, lev))
    def bed(s0, f0, s1, f1, n, lev, a, b, lo=60, hi=5000, fi=.3, fo=.4, curve=None, bus=None, xf=.45):
        i0, i1 = G(s0, f0), G(s1, f1); seg = band(raw(n)[int(a * SR):int(b * SR)], lo, hi); m = int(xf * SR); L = len(seg) - m; w = np.sin(np.linspace(0, math.pi / 2, m)) ** 2; one = seg.copy(); one[:m] *= w; one[-m:] *= 1 - w
        for ch, off in ((0, 0), (1, int(L * .37))):
            y = np.zeros(i1 - i0 + L + len(one)); j = 0
            while j < i1 - i0 + L: y[j:j + len(one)] += one; j += L
            y = y[off + m:off + m + i1 - i0]; t = np.arange(len(y)) / SR; y = y * np.clip(t / fi, 0, 1) * np.clip((len(y) / SR - t) / fo, 0, 1); y *= 10 ** (lev / 20) / (y.std() + 1e-9)
            if curve: y *= np.interp(np.arange(i0, i1), [G(s, f) for s, f, _ in curve], [10 ** (g / 20) for *_, g in curve])
            (air if bus is None else bus)[i0:i1, ch] += y
    def whoosh(s, f, lev=-27): ev(s, f, "whoosh", lev, .05, .75, .27, 110, 3800, 0, 1.25, .03, .2)
    cues = film.path(film.cfg.get("sound", "sound.py"))
    if os.path.exists(cues): exec(compile(open(cues, encoding="utf-8").read(), cues, "exec"), dict(ev=ev, bed=bed, whoosh=whoosh, add=add, raw=raw, band=band, loud=loud, air=air, water=water, G=G, SR=SR, FPS=FPS, np=np, math=math, film=film, r=np.random.default_rng(film.cfg.get("sound_seed", 4))))
    fx = air + band(water, 35, 1300); vp = film.path(film.cfg.get("voice", "voice.wav")); v = np.zeros(N)
    if os.path.exists(vp): v = decode(vp); v = np.pad(v, (0, max(0, N - len(v))))[:N]; k = np.abs(v) > .02; v = v * 10 ** (-17 / 20) / np.sqrt((v[k] ** 2).mean())
    else: print("no voice yet:", vp)
    talk = np.clip(np.sqrt(np.maximum(band(v * v, None, 5), 0)) / .05, 0, 1); x = band(fx * (1 - .45 * talk)[:, None], 32, 11000) + v[:, None]; T = np.arange(N) / SR; x *= (np.clip(T / .02, 0, 1) * np.clip((N / SR - T) / .05, 0, 1))[:, None]
    m = np.abs(x); knee = .7; save(out, np.where(m > knee, np.sign(x) * (knee + (1 - knee) * np.tanh((m - knee) / (1 - knee))), x) * .95); return sorted(LOG)
