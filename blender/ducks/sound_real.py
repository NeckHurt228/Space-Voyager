"""sound_real.py out.wav voice.wav folder : the sound of the film from recordings only, no generated noise.
folder holds the effects as .mp3 (names below, prompts in README.md). Every effect is put on the picture where it happens; its own loudest moment is what 'lev' sets.
Rules: a sound only plays when its cause can be seen or was just seen, quiet beds stay 20 dB under the voice, hiss above 9 kHz is cut from water, everything is dull while the camera is under water."""
import sys, os, subprocess, math, wave
import numpy as np
SR, FPS = 48000, 30; ST = dict(s1=0, s2=88, s3=245, s4=387, s6=933, s7=1171, s8=1354, s9=1594, s10=1872); NF = 2191; N = NF * SR // FPS; DIR = sys.argv[3]; r = np.random.default_rng(4); RAW = {}; LOG = []
def band(x, lo=None, hi=None):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones(len(f))
    if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6)
    if hi: g *= 1 / np.sqrt(1 + (f / hi) ** 6)
    return np.fft.irfft(X * (g if x.ndim == 1 else g[:, None]), len(x), axis=0)
def raw(n):
    if n not in RAW: RAW[n] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(DIR, n + ".mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").astype(float)
    return RAW[n]
def loud(x, w=.1): k = min(len(x), int(w * SR)); c = np.cumsum(np.r_[0, x * x]); return math.sqrt(max(1e-12, (c[k:] - c[:-k]).max() / k))
air, water = np.zeros((N, 2)), np.zeros((N, 2)); G = lambda s, f: int((ST[s] + f - 1) * SR / FPS)
def add(bus, i, x, pan):
    a, b = max(0, i), min(N, i + len(x))
    if b > a: x = x[a - i:b - i]; bus[a:b, 0] += x * math.cos((pan + 1) * math.pi / 4) * 1.414; bus[a:b, 1] += x * math.sin((pan + 1) * math.pi / 4) * 1.414
def ev(s, f, n, lev, a=0., d=None, at=0., lo=60, hi=9000, pan=0., rate=1., fi=.004, fo=.12, bus=None):
    """one sound: seconds a .. a+d of recording n, so that second 'at' of it lands on picture f"""
    x = raw(n)[int(a * SR):None if d is None else int((a + d) * SR)]
    if rate != 1: m = int(len(x) / rate); x = np.interp(np.arange(m) * rate, np.arange(len(x)), x)
    x = band(x, lo, hi); k = len(x); t = np.arange(k) / SR; x = x * np.minimum(1, t / fi) * np.clip((k / SR - t) / fo, 0, 1); x *= 10 ** (lev / 20) / loud(x); add(air if bus is None else bus, G(s, f) - int((at - a) / rate * SR), x, pan); LOG.append((round((ST[s] + f - 1) / FPS, 2), n, lev))
def bed(s0, f0, s1, f1, n, lev, a, b, lo=60, hi=5000, fi=.3, fo=.4, curve=None, bus=None, xf=.45):
    """a place or running water: part a..b of a recording, looped with long crossfades, one side a little later than the other"""
    i0, i1 = G(s0, f0), G(s1, f1); seg = band(raw(n)[int(a * SR):int(b * SR)], lo, hi); m = int(xf * SR); L = len(seg) - m; w = np.sin(np.linspace(0, math.pi / 2, m)) ** 2; one = seg.copy(); one[:m] *= w; one[-m:] *= 1 - w
    for ch, off in ((0, 0), (1, int(L * .37))):
        y = np.zeros(i1 - i0 + L + len(one)); j = 0
        while j < i1 - i0 + L: y[j:j + len(one)] += one; j += L
        y = y[off + m:off + m + i1 - i0]; t = np.arange(len(y)) / SR; y = y * np.clip(t / fi, 0, 1) * np.clip((len(y) / SR - t) / fo, 0, 1); y *= 10 ** (lev / 20) / (y.std() + 1e-9)
        if curve: y *= np.interp(np.arange(i0, i1), [G(s, f) for s, f, _ in curve], [10 ** (g / 20) for *_, g in curve])
        (air if bus is None else bus)[i0:i1, ch] += y
SQ = [(.66, .17), (.98, .15), (1.36, .20), (1.71, .11), (2.04, .11), (2.35, .22)]          # single squeaks inside ducks40
def ducks(s, f0, f1, n, lev, hi=6500):
    for i in range(n): a, d = SQ[int(r.integers(len(SQ)))]; ev(s, f0 + (f1 - f0) * (i + r.uniform(0, .9)) / n, "ducks40", lev + r.uniform(-7, 0), a, d, a, 300, hi, r.uniform(-.8, .8), r.uniform(.72, 1.12), .004, .05)
def squeak(s, f, lev, rate=.8, pan=0.): ev(s, f, "duck1", lev, 2.40, .36, 2.41, 300, 6000, pan, rate, .004, .08)
def whoosh(s, f, lev=-27): ev(s, f, "whoosh", lev, .05, .75, .27, 110, 3800, 0, 1.25, .03, .2)
def knock(s, f, lev, i=0, pan=0., rate=1.): a, d = ((.17, .42), (.59, .45), (1.04, 1.3))[i]; ev(s, f, "knock", lev, a, d, a + .02, 45, 7000, pan, rate, .003, .15)
# ---- s1 the harbor, he snores, the friend counts outside
bed("s1", 1, "s2", 2, "harbor", -37, .3, 9.7, 70, 6000, .05, .15)
for f, g in ((3, -21), (40, -27)): ev("s1", f, "snore", g, .80, 1.35, .82, 70, 4500, -.15, 1., .06, .25)
whoosh("s1", 21, -32); whoosh("s1", 49, -31)
for i, f in enumerate((28, 40, 52)): ev("s1", f + 1, "pop", -25, .05, .30, .07, 90, 6000, -.25, (1.25, 1.4, 1.58)[i], .004, .08)          # 8, 9, 10 pop up over the friend (COUNT in s1.py)
for f, a in ((64, .18), (70, .88)): ev("s1", f, "steps", -31, a, .30, a + .07, 70, 5000, -.2, 1., .01, .1)          # he turns round on the concrete
# ---- s2 inside the box at sea, the ship from outside, his fists on the steel
bed("s2", 1, "s3", 1, "ocean", -37, 0, 12, 45, 700, .1, .1); bed("s2", 24, "s2", 78, "ocean", -35, 0, 12, 80, 4000, .3, .4); ev("s2", 12, "creak", -25, 1.4, 1.7, 1.9, 60, 3000, .2, 1., .2, .5)
for f in (1, 28, 66): whoosh("s2", f)
for i, f in enumerate((84, 92, 100, 108, 117, 126)): knock("s2", f, (-13, -14.5, -14, -16, -15, -15)[i], (0, 1, 0, 1, 0, 2)[i], .15 * (-1) ** i, (.84, .81, .86, .80, .85, .83)[i])          # the side of a fist: deeper than knuckles
# ---- s3 the wave comes, breaks on the ship, the box slides over the edge and falls
bed("s3", 1, "s4", 1, "ocean", -36, 0, 12, 60, 4000, .1, .1); ev("s3", 34, "wave", -13, 0, 3.4, 1.35, 35, 8000, -.2, 1., .3, 1.2); ev("s3", 31, "crash", -13, .1, 2.6, .20, 35, 8500, -.2, .92, .004, 1.); ev("s3", 40, "creak", -21, 1.5, 1.6, 1.6, 45, 3000, .1, .72, .05, .5); ev("s3", 78, "scrape", -18, .35, 1.6, 1.0, 50, 5500, .2, .85, .12, .35)
for f, i in ((64, 0), (74, 1)): knock("s3", f, -23, i, .2, .55)
ev("s3", 53, "wave", -18, .6, 2.6, 1.2, 40, 7000, .2, 1.08, .25, 1.); ev("s3", 91, "gust", -24, .5, 1.0, 1.1, 90, 2500, .1, 1.3, .15, .25); ev("s3", 97, "burst", -11, .22, 2.4, .28, 35, 8500, .1, .82, .004, 1.); ev("s3", 97, "doors", -17, .05, 1.2, .07, 35, 900, .1, .6, .004, .5)      # 53: the water that went over the ship lands on it (second peak of the force in the simulation), 97: the container hits the sea (storm.FI)
# ---- s4 water shoots in, boxes, the plug, the doors give way
bed("s4", 1, "s4", 470, "ocean", -36, 0, 12, 45, 700, .3, .5); ev("s4", 20, "creak", -27, 3.9, 1.6, 4.3, 60, 2200, .2, .8, .1, .5); ev("s4", 58, "pop", -19, .05, .35, .07, 60, 5000, -.3, .8); ev("s4", 60, "swim", -21, .2, .9, .62, 120, 6000, -.2, 1.15, .02, .4); ev("s4", 67, "swim", -20, .45, .7, .62, 200, 6000, 0, 1.35, .01, .3)
RUN = [("s4", 58, -30), ("s4", 61, 0), ("s4", 150, 0), ("s4", 180, -3), ("s4", 322, -3), ("s4", 336, 0), ("s4", 341, -9), ("s4", 349, -40)]; bed("s4", 58, "s4", 352, "flood", -30, .85, 2.75, 130, 4200, .06, .1, RUN); bed("s4", 60, "s4", 352, "swim", -36, .3, 1.15, 250, 4500, .1, .1, RUN, xf=.35)
for f, a, d in ((112, .55, .30), (120, 1.42, .28), (127, 1.88, .34)): ev("s4", f, "card", -19, a, d, a + .06, 120, 6500, .1, 1., .005, .08)
ducks("s4", 128, 166, 12, -30); ev("s4", 172, "creak", -27, 3.9, 1.5, 4.3, 60, 2500, -.2, .9, .05, .4)
for i, f in enumerate((250, 258, 266, 274, 282)): ev("s4", f, "card", -19 - .5 * i, (1.44, 1.68, 1.88, 2.08, .68)[i], .22, (1.47, 1.71, 1.92, 2.11, .71)[i], 120, 6500, .3 - .15 * i, 1.05, .004, .06); squeak("s4", f + 3, -25, .74 + .05 * i, .3 - .15 * i)
ev("s4", 338, "plug", -19, .25, .75, .48, 200, 7000, -.2, .9, .01, .1); squeak("s4", 346, -23, .66, -.2)
for f, g in ((362, -31), (379, -29), (394, -27), (404, -25), (411, -23)): ev("s4", f, "swim", g, 1.12, .28, 1.16, 300, 5000, -.2, 1.5, .01, .1)
for f, g in ((372, -28), (398, -24), (430, -21)): ev("s4", f, "creak", g, 1.5, 1.1, 1.6, 45, 2600, .1, 1.05 - (f - 372) * .003, .05, .3)
ev("s4", 420, "pop", -14, .05, .45, .07, 60, 7000, -.25, 1.); squeak("s4", 422, -20, 1.); ev("s4", 422, "swim", -20, .45, .8, .62, 200, 6000, -.2, 1.2, .01, .3); bed("s4", 420, "s4", 450, "flood", -27, .85, 2.75, 130, 4200, .05, .2)
ev("s4", 446, "doors", -13, .04, 1.8, .07, 35, 5000, .4, .8, .004, .8); ev("s4", 446, "crash", -12, .1, 3.0, .20, 40, 8000, .3, .95, .004, 1.); ev("s4", 456, "wave", -17, .6, 2.6, 1.2, 40, 6000, .1, 1.05, .2, 1.)
bed("s4", 474, "s6", 86, "under", -27, .7, 5.4, 40, 1600, .5, .05, bus=water); ev("s4", 486, "creak", -21, 1.5, 1.7, 1.6, 40, 1200, .1, .6, .1, .6, water)
# ---- s6 up like a rocket, out of the water, back in, the boxes open
ev("s6", 40, "under", -16, 1.75, 1.7, 1.85, 60, 1800, 0, 1.15, .1, .1, water); ev("s6", 83, "burst", -11, .22, 2.0, .28, 40, 8500, 0, 1., .004, .9); whoosh("s6", 98, -27); ev("s6", 118, "burst", -13, .24, 1.8, .28, 40, 8000, 0, .86, .004, .8); bed("s6", 86, "s7", 1, "ocean", -37, 0, 12, 80, 3800, .3, .1)
for i, f in enumerate((137, 141, 146)): ev("s6", f, "card", -20, (1.44, 1.88, 2.08)[i], .26, (1.47, 1.92, 2.11)[i], 120, 6500, .2 - .2 * i)
ducks("s6", 140, 236, 46, -26)
# ---- s7 the net, he swims a circle, pulls it tight, climbs up
bed("s7", 1, "s8", 1, "ocean", -37, 0, 12, 80, 3800, .1, .1); ev("s7", 14, "swim", -24, .45, .9, .62, 90, 6000, 0, 1.1)
for i, f in enumerate((50, 58, 66, 74, 82)): ev("s7", f, "swim", -20, .28, .62, .60, 90, 6000, math.sin(f * .16) * .7, (1.1, 1.22, 1.05, 1.18, 1.12)[i], .03, .2)
ev("s7", 94, "scrape", -30, .5, .9, .9, 300, 5000, 0, 1.5, .1, .3); ducks("s7", 94, 113, 20, -24); ev("s7", 110, "swim", -19, .3, 1.2, .62, 70, 6000, 0, .85)
for i, f in enumerate((116, 121, 126, 131, 136, 141)): squeak("s7", f, -25, .70 + .05 * i, (-1) ** i * .3)
ev("s7", 164, "flee", -25, .5, 1.6, .95, 60, 3500, .5, .8, .3, .6)
# ---- s8 the shark bites, chews, spits, swims away
bed("s8", 1, "s9", 1, "ocean", -37, 0, 12, 80, 3800, .1, .1); ev("s8", 3, "flee", -23, .3, .9, .95, 45, 2500, .4, .75, .1, .3); ev("s8", 15, "shark", -15, 0, 1.4, .05, 45, 8000, .3, .95); ev("s8", 29, "burst", -15, .22, 1.6, .28, 40, 8000, .2, .95, .004, .7); ev("s8", 29, "card", -19, 2.05, .4, 2.11, 70, 4500, .2, .7); ducks("s8", 29, 46, 12, -23); ducks("s8", 58, 150, 44, -25)
ev("s8", 152, "pop", -17, .05, .4, .07, 50, 6000, .2, .62); ev("s8", 152, "swim", -18, .4, 1.1, .62, 90, 7000, .1, 1.); ducks("s8", 153, 180, 22, -23); ev("s8", 178, "shark", -21, .5, 1.2, .75, 45, 6000, .2, .9, .08, .5); ev("s8", 184, "flee", -18, .45, 2.2, .62, 45, 6500, .35, .95, .1, .9)
for f, g in ((196, -23), (206, -26), (216, -30)): ev("s8", f, "swim", g, .4, .7, .62, 70, 3500, .5, .8, .05, .3)
# ---- s9 pallet, board, sheet, bed, throne
bed("s9", 1, "s10", 1, "ocean", -37, 0, 12, 80, 3800, .1, .1)
for f, g in ((13, -23), (29, -21), (38, -19)): ev("s9", f, "swim", g, .3, 1.0, .62, 80, 6500, .1, .95)
ev("s9", 45, "wood", -18, .24, .36, .29, 60, 6500, .1, 1.); ev("s9", 53, "wood", -21, .64, .5, .68, 60, 6500, 0, .92)
for f in (1, 61, 196, 226): whoosh("s9", f, -28)
ev("s9", 72, "creak", -29, 1.5, .8, 1.6, 90, 3000, 0, 1.6, .05, .3); ev("s9", 98, "wood", -13, .24, 1.0, .29, 45, 6500, 0, .78); ducks("s9", 98, 106, 6, -28)
for i, f in enumerate((116, 121, 126, 131)): ev("s9", f, "scrape", -32, .8, .16, .85, 400, 5000, (-1) ** i * .2, 1.6, .02, .05)
ev("s9", 126, "sail", -26, .85, .5, 1.0, 120, 6000, 0, 1.1); ev("s9", 151, "gust", -23, .5, 1.4, 1.05, 70, 3500, 0, 1.2, .2, .5); ev("s9", 157, "sail", -15, 2.95, .8, 3.12, 60, 6000, 0, .9)
for f in (197, 227): ducks("s9", f, f + 15, 22, -22)
squeak("s9", 243, -21, .9)
# ---- s10 the wind takes him home, trash can, the friend hides
bed("s10", 1, "s10", 92, "ocean", -37, 0, 12, 80, 3800, .1, .5); ev("s10", 40, "gust", -15, .1, 2.8, 1.0, 45, 4500, -.2, .9, .3, .8); ev("s10", 42, "sail", -16, 1.55, 1.2, 1.80, 60, 6000, 0, 1.); ev("s10", 62, "sail", -20, 2.9, 1.0, 3.12, 60, 6000, 0, 1.05); bed("s10", 46, "s10", 87, "swim", -31, .3, 1.15, 70, 4500, .4, .1, xf=.35)
bed("s10", 60, "s10", 320, "harbor", -36, .3, 9.7, 70, 6000, 1., .1); ev("s10", 86, "wood", -14, .24, .9, .29, 40, 5000, -.1, .62); ev("s10", 86, "burst", -15, .24, 1.6, .28, 45, 8000, -.1, .9, .004, .7); ducks("s10", 86, 106, 20, -23); whoosh("s10", 91, -28)
for i, f in enumerate((103, 122, 143, 163)): ev("s10", f, "trash", -20 - (i % 2) * 2, (.92, 1.50, .92, 1.18)[i], (.55, .4, .3, .5)[i], (.96, 1.58, .96, 1.21)[i], 90, 6500, (-1) ** i * .1, (1., 1.1, .94, 1.05)[i])
ev("s10", 187, "trash", -15, .92, 1.0, .96, 70, 7000, 0, .8); ev("s10", 197, "steps", -21, 1.22, .28, 1.26, 60, 6000, 0, .85)
for i, f in enumerate((238, 243, 248, 253, 258)): ev("s10", f, "steps", -22, (.18, .55, .88, .18, .55)[i], .28, (.22, .59, .92, .22, .59)[i], 70, 6000, -.2 + .1 * i, 1.1)
for i, f in enumerate((263, 269, 275)): ev("s10", f, "steps", -19, (1.87, 2.16, 2.49)[i], .29, (1.91, 2.20, 2.53)[i], 50, 6000, .1, .9); knock("s10", f, -29, i % 2, .1, .7)
ev("s10", 291, "creak", -24, 1.5, .7, 1.6, 80, 4000, .1, 1.5, .05, .2); ev("s10", 301, "doors", -9, .02, .62, .07, 35, 8000, .05, 1., .003, .10)
# ---- together: under water dull, quieter under the voice, no hiss
wet = band(water, 35, 1300); fx = air + wet; w = wave.open(sys.argv[2]); v = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768.; assert w.getframerate() == SR; v = np.pad(v, (0, max(0, N - len(v))))[:N]; k = np.abs(v) > .02; v *= 10 ** (-17 / 20) / np.sqrt((v[k] ** 2).mean())
e = np.sqrt(np.maximum(band(v * v, None, 5), 0)); talk = np.clip(e / .05, 0, 1); out = band(fx * (1 - .45 * talk)[:, None], 32, 11000) + v[:, None]; T = np.arange(N) / SR; out *= (np.clip(T / .02, 0, 1) * np.clip((N / SR - T) / .05, 0, 1))[:, None]
pk = np.abs(out).max(); knee = .7; m = np.abs(out); out = np.where(m > knee, np.sign(out) * (knee + (1 - knee) * np.tanh((m - knee) / (1 - knee))), out) * .95
if "--keep" in sys.argv: np.save(sys.argv[1] + ".fx.npy", (fx * (1 - .45 * talk)[:, None]).astype("f4"))
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes()); w.close(); print("sound", round(N / SR, 2), "s,", len(LOG), "effects, peak before the limiter", round(pk, 2), ", pictures over the limit", int((m.max(1) > 1).sum() / SR * 1000), "ms")
