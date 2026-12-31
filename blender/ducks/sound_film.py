"""sound_film.py out.wav voice.wav : every sound of the film made from scratch, lowered under the voice. Times come from the pictures of the scenes."""
import sys, os, math, wave, json
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, "sound_ducks.py")).read(); src = src[:src.index("# under water\n")].replace("NF = 300", "NF = 2137"); exec(compile(src, "synth", "exec"))
ST = dict(s1=0, s2=88, s3=245, s4=387, s6=933, s7=1171, s8=1354, s9=1558, s10=1818); G = lambda s, f: at(ST[s] + f); sec = lambda i: i / SR
def norm(x): return x / max(1e-9, np.abs(x).max())
def boom(f0, f1, dur, d): n = int(dur * SR); t = np.arange(n) / SR; return np.sin(2 * math.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR) * np.minimum(t / .004, 1) * np.exp(-t / d)
def metal(f0, dur=1.1, d=.28, hard=1., seed=0):
    """a hit on a steel wall: crooked overtones that ring, with a dull thump"""
    n = int(dur * SR); t = np.arange(n) / SR; q = np.random.default_rng(seed); x = sum(np.sin(2 * math.pi * f0 * k * t + q.uniform(0, 6)) * np.exp(-t / (d / k ** .55)) * g for k, g in ((1, 1.), (1.47, .7), (2.09, .6), (2.56, .45), (3.42, .38), (4.8, .25), (6.6, .16))); c = band(q.normal(0, 1, n), 300, 5000) * np.exp(-t / .012) * hard; return norm(norm(x) * .8 + norm(c) * .35 + boom(120, 48, dur, .10) * .9)
def whoosh(dur=.42, lo=300, hi=4200, peak=.55): n = int(dur * SR); u = np.linspace(0, 1, n); x = noise(n); a_ = band(x, lo, hi * .35); b_ = band(x, lo * 2, hi); k = np.exp(-((u - peak) / .2) ** 2); return norm((a_ / a_.std() * (1 - k) + b_ / b_.std() * k) * k)
def creak(dur, f0, f1): n = int(dur * SR); t = np.arange(n) / SR; f = np.interp(t, (0, dur * .5, dur), (f0, f1, f0 * .9)) * (1 + .05 * band(noise(n), 0, 9) / .02 * .02); ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1; return norm(band(saw * np.sin(math.pi * t / dur) ** .7, 160, 2200))
def card(d=.030): n = int(.18 * SR); c = band(noise(n), 250, 3400) * env(n, .003, d); return norm(c)
def rip(dur=.35): n = int(dur * SR); k = np.interp(np.arange(n), np.arange(0, n, 160), r.uniform(.1, 1.2, len(np.arange(0, n, 160)))); return norm(band(noise(n), 700, 7000) * k * np.sin(math.pi * np.linspace(.05, 1, n)))
def pop(f0=300, f1=900, dur=.09): n = int(dur * SR); t = np.arange(n) / SR; return np.sin(2 * math.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR) * np.exp(-t / dur * 3) * np.minimum(t / .002, 1)
def bed(i0, i1, lo, hi, g, wob=0., fade=.25, sd=1):
    """a steady noise between two times: wind, sea, running water"""
    i0, i1 = int(i0), int(min(i1, N)); n = i1 - i0; x = band(noise(n), lo, hi); x /= x.std(); t = np.arange(n) / SR; k = np.minimum(1, np.minimum(t / fade, (n / SR - t) / fade)).clip(0) * (1 + wob * np.sin(2 * math.pi * t / 2.3 + sd)); x = x * k * g; put(mix, i0, x, .72, -.35); put(mix, i0 + 500, x, .72, .35)
def gull(t0, g):
    for i in range(3): n = int(.20 * SR); t = np.arange(n) / SR; f = 1500 + 700 * np.sin(math.pi * t / .20) - i * 90; put(mix, t0 + int(i * .27 * SR), (np.sin(2 * math.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * math.pi * np.cumsum(f) / SR)) * np.sin(math.pi * t / .20), g, .5)
def horn(dur=1.5): n = int(dur * SR); t = np.arange(n) / SR; x = sum(np.tanh(2.2 * np.sin(2 * math.pi * f * t)) for f in (98, 123.5, 147)); return norm(band(x, 60, 900) * np.minimum(1, np.minimum(t / .08, (dur - t) / .25)))
def many(i0, i1, n, g0, g1, lo=800, hi=1700):
    for _ in range(n): put(mix, r.uniform(i0, i1), squeak(r.uniform(lo, hi), r.uniform(.07, .14)), r.uniform(g0, g1), r.uniform(-.9, .9))
W = lambda s, f, g=.32: put(mix, G(s, f) - int(.20 * SR), whoosh(), g)
# ---- the joins
for s, f, g in (("s2", 1, .30), ("s3", 1, .34), ("s7", 1, .32), ("s8", 1, .28), ("s9", 1, .28), ("s9", 60, .26), ("s9", 196, .26), ("s9", 226, .26), ("s10", 1, .30)): W(s, f, g)
# ---- s1 harbor, s2 at sea in the box
bed(0, G("s2", 1), 120, 900, .016, .3); gull(at(42), .035); gull(at(64), .028); put(mix, at(40), whoosh(.6), .14)
for f in (6, 28, 50): n = int(.62 * SR); t = np.arange(n) / SR; put(mix, at(f), norm(band(np.sign(np.sin(2 * math.pi * 62 * t)) * noise(n), 90, 800)) * np.sin(math.pi * t / .62), .075 if f < 40 else .03, -.2)      # snoring
bed(G("s2", 1), G("s3", 1), 90, 700, .030, .45, sd=2); put(mix, G("s2", 18), creak(1.0, 85, 130), .08)
for i, h in enumerate((84, 92, 100, 108, 117, 126)): put(mix, G("s2", h), metal(112 + 9 * (i % 3), seed=i), .46 if h < 105 else .36, .3)
# ---- s3 the giant wave
bed(G("s3", 1), G("s4", 1), 70, 900, .05, .3, sd=3); n = int(1.4 * SR); x = band(noise(n), 40, 420); put(mix, G("s3", 1), norm(x) * np.linspace(0, 1, n) ** 1.6, .55); put(mix, G("s3", 32), splash(1.8, 70, 6000, .45), .50); put(mix, G("s3", 32), boom(70, 30, .9, .3), .5); put(mix, G("s3", 34), creak(1.0, 60, 95), .26); put(mix, G("s3", 62), norm(band(noise(int(1.0 * SR)), 180, 1500)) * np.linspace(.2, 1, int(1.0 * SR)), .22)
for f, k in ((64, 1), (73, 2), (82, 3)): put(mix, G("s3", f), metal(80 + k * 6, .8, .2, seed=k), .26)
put(mix, G("s3", 92), whoosh(.5, 200, 2200, .6), .26); put(mix, G("s3", 106), splash(2.0, 60, 8000, .5), .85); put(mix, G("s3", 106), boom(85, 28, 1.1, .34), .8)
# ---- s4 the hole, the boxes, the plug, the doors
bed(G("s4", 1), G("s4", 58), 60, 500, .035, .4); put(mix, G("s4", 58), metal(140, .7, .16, seed=8), .30); i0 = G("s4", 60); bed(i0, G("s4", 337), 900, 7000, .050, .15, .05, 4); bed(i0, G("s4", 446), 120, 700, .045, .3, .3, 5); put(mix, G("s4", 66), splash(.9, 300, 7000, .25), .40)
for f, g in ((120, .3), (124, .4), (128, .28)): put(mix, G("s4", f), rip(.22), g)
many(G("s4", 196), G("s4", 214), 6, .06, .13)
for i, f in enumerate((250, 258, 266, 274, 282)): put(mix, G("s4", f), card(), .42); put(mix, G("s4", f) + 300, pop(260 + 60 * i, 700 + 90 * i), .20); many(G("s4", f), G("s4", f + 7), 4, .05, .12)
put(mix, G("s4", 322), squeak(700, .30), .22); put(mix, G("s4", 336), squeak(1150, .22), .26); put(mix, G("s4", 337), pop(700, 210, .12), .42)
for f0, k in ((352, .06), (380, .13), (402, .20)): put(mix, G("s4", f0), creak(.55, 70 + k * 200, 120 + k * 400), k)
put(mix, G("s4", 420), pop(240, 1500, .10), .55); put(mix, G("s4", 421), squeak(1500, .35), .28); put(mix, G("s4", 421), splash(.8, 700, 8000, .3), .26); put(mix, G("s4", 446), metal(70, 1.4, .4, seed=11), .75); put(mix, G("s4", 446), splash(2.2, 80, 7000, .6), .72); put(mix, G("s4", 446), boom(90, 26, 1.2, .4), .7); bed(G("s4", 448), G("s6", 1), 100, 2400, .075, .2, .1, 6); put(mix, G("s4", 484), creak(1.4, 48, 74), .22)
for _ in range(150): put(mix, r.uniform(G("s4", 470), G("s6", 4)), bubble(r.uniform(200, 800), r.uniform(.05, .13)), r.uniform(.03, .11), r.uniform(-.8, .8))
# ---- s6 the rocket: dull under water, open in the air
F0, OUT, IN, OPEN = 26, 84, 118, 138; TF = T * FPS - ST["s6"]; hum = band(noise(N), 30, 130); hum /= hum.std(); rush = band(noise(N), 90, 750); rush /= rush.std(); u = np.clip((TF - F0) / (OUT - F0), 0, 1); on = np.clip((TF + 2) / 4, 0, 1) / (1 + np.exp(np.clip((TF - OUT - 1) / .8, -60, 60))); q = (.075 * hum + rush * (.02 + .17 * u ** 1.7)) * on; under += np.stack([q, np.roll(q, 400)], 1)
for _ in range(190): f = r.uniform(1, OUT); put(under, G("s6", f), bubble(r.uniform(240, 900), r.uniform(.04, .13)), r.uniform(.03, .13), r.uniform(-.8, .8))
k = int((OUT - F0) / FPS * SR); put(under, G("s6", F0), np.sin(2 * math.pi * np.cumsum(np.geomspace(70, 360, k)) / SR) * np.linspace(0, 1, k) ** 2.2 * .16); put(mix, G("s6", OUT - 1), splash(1.6, 160, 9000, .34), .70); put(mix, G("s6", OUT - 1), boom(95, 40, .5, .10), .6); put(mix, G("s6", OUT + 2), norm(whoosh(1.0, 300, 2600)), .15)
for f in range(OUT + 10, IN, 3): put(mix, G("s6", f), splash(.10, 900, 7000, .02), r.uniform(.03, .08), r.uniform(-.7, .7))
put(mix, G("s6", IN), splash(1.5, 110, 7000, .30), .72); put(mix, G("s6", IN), boom(80, 34, .5, .13), .7); bed(G("s6", OUT), G("s7", 1), 250, 3000, .020, .5, .2, 7)
for f in (OPEN - 1, OPEN + 1, OPEN + 3, 142, 146, 149): put(mix, G("s6", f), card(), r.uniform(.25, .45), r.uniform(-.4, .4))
for _ in range(230): put(mix, G("s6", 142 + r.beta(1.2, 1.3) * 96), squeak(r.uniform(800, 1700), r.uniform(.07, .14)), r.uniform(.012, .060), r.uniform(-1, 1))
# ---- s7 net, circle, climb
bed(G("s7", 1), G("s8", 1), 250, 2600, .022, .5, .2, 8); put(mix, G("s7", 14), splash(.6, 400, 6000, .14), .22)
for f in range(50, 90, 5): put(mix, G("s7", f), splash(.42, 300, 6500, .10), .27, math.sin(f * .16) * .8)
bed(G("s7", 50), G("s7", 92), 500, 5000, .045, .2, .1, 9); put(mix, G("s7", 92), creak(.55, 180, 420), .24); many(G("s7", 94), G("s7", 112), 46, .02, .085); put(mix, G("s7", 110), splash(1.0, 200, 7000, .22), .36); put(mix, G("s7", 110), boom(110, 55, .3, .07), .35)
for i, f in enumerate((116, 121, 126, 131, 136, 141)): put(mix, G("s7", f), squeak(860 + 110 * i, .13), .20, (-1) ** i * .3)
for i, f in enumerate((160, 160, 160)): put(mix, G("s7", f), squeak((880, 1108, 1318)[i], .26), .11)
# ---- s8 the shark
bed(G("s8", 1), G("s9", 1), 250, 2600, .022, .5, .2, 10)
for f, h in ((1, 58), (7, 62), (11, 58), (14, 62)): n = int(.22 * SR); t = np.arange(n) / SR; put(mix, G("s8", f), np.tanh(2 * np.sin(2 * math.pi * h * t)) * np.sin(math.pi * t / .22), .30)
put(mix, G("s8", 15), splash(1.1, 150, 8000, .28), .55); put(mix, G("s8", 29), splash(1.4, 90, 8000, .35), .75); put(mix, G("s8", 29), boom(120, 40, .5, .10), .85); put(mix, G("s8", 29), card(.02), .6); many(G("s8", 29), G("s8", 44), 26, .04, .13)
many(G("s8", 58), G("s8", 152), 330, .03, .115, 900, 2100); put(mix, G("s8", 114), pop(300, 1400, .16), .26); put(mix, G("s8", 126), creak(.5, 240, 300), .05); put(mix, G("s8", 152), pop(180, 700, .16), .55); put(mix, G("s8", 152), splash(.9, 250, 7000, .22), .45); many(G("s8", 153), G("s8", 178), 44, .03, .12)
put(mix, G("s8", 173), splash(1.1, 120, 8000, .28), .5); bed(G("s8", 176), G("s9", 1), 400, 5200, .022, .2, .08, 11)
for f in range(178, 204, 3): put(mix, G("s8", f), splash(.25, 300, 5000, .06), .13 * (1 - (f - 178) / 50), .2 + (f - 178) / 40)
# ---- s9 pallet, mast, sheet, bed, throne
bed(G("s9", 1), G("s10", 1), 250, 2600, .022, .5, .2, 12)
for f, g in ((13, .3), (29, .4), (38, .5)): put(mix, G("s9", f), splash(.9, 250, 7000, .22), g)
put(mix, G("s9", 46), metal(210, .3, .05, .4, 21), .10)
def wood(f0, g, i): n = int(.25 * SR); t = np.arange(n) / SR; x = np.sin(2 * math.pi * f0 * t) * np.exp(-t / .035) + .5 * np.sin(2 * math.pi * f0 * 2.7 * t) * np.exp(-t / .015); c = band(noise(n), 400, 4000) * np.exp(-t / .006); put(mix, i, norm(x + .8 * norm(c) * .5), g)
wood(240, .42, G("s9", 45)); wood(190, .35, G("s9", 52)); put(mix, G("s9", 70), creak(.5, 120, 210), .10); wood(150, .75, G("s9", 98)); put(mix, G("s9", 98), boom(110, 50, .3, .08), .5); many(G("s9", 98), G("s9", 106), 14, .03, .09)
for f in (116, 121, 126, 131): put(mix, G("s9", f), creak(.16, 300, 460), .12)
n = int(.75 * SR); k = np.interp(np.arange(n), np.arange(0, n, 900), r.uniform(.2, 1.2, len(np.arange(0, n, 900)))); put(mix, G("s9", 122), norm(band(noise(n), 900, 8000) * k * np.sin(math.pi * np.linspace(0, 1, n))), .20); put(mix, G("s9", 151), whoosh(.7, 150, 2200, .4), .45); put(mix, G("s9", 157), boom(130, 52, .35, .09), .75); put(mix, G("s9", 157), rip(.12), .20)
for s0 in (197, 227):
    for i in range(22): put(mix, G("s9", s0 + i * .42), pop(320 + 26 * i, 620 + 40 * i, .06), .13, r.uniform(-.6, .6))
    many(G("s9", s0), G("s9", s0 + 11), 24, .03, .10)
for i, h in enumerate((784, 988, 1175, 1568)): put(mix, G("s9", 236 + 3 * i), squeak(h, .16 if i < 3 else .34), .15)
# ---- s10 wind, harbor, trash can, container
bed(G("s10", 1), G("s10", 40), 250, 1800, .020, .4, .2, 13); put(mix, G("s10", 36), whoosh(1.6, 120, 2600, .35), .50); bed(G("s10", 40), G("s10", 88), 260, 3600, .085, .25, .12, 14); put(mix, G("s10", 42), boom(130, 52, .35, .09), .6); bed(G("s10", 46), G("s10", 86), 900, 7000, .05, .1, .15, 15); gull(G("s10", 62), .05)
put(mix, G("s10", 86), boom(100, 34, .8, .2), .9); put(mix, G("s10", 86), splash(1.3, 120, 7000, .3), .6); many(G("s10", 86), G("s10", 104), 60, .03, .13); put(mix, G("s10", 88), whoosh(.55, 300, 3200, .5), .28); bed(G("s10", 90), G("s10", 300), 120, 900, .016, .3, .3, 16)
for f in range(100, 186, 7): put(mix, G("s10", f + r.uniform(-1.5, 1.5)), metal(r.uniform(330, 520), .35, .07, .8, f), r.uniform(.10, .19), r.uniform(-.2, .2))
for f in range(92, 186, 8): put(mix, G("s10", f), card(.012), .11)
put(mix, G("s10", 186), metal(300, .9, .22, 1., 31), .38); put(mix, G("s10", 187), whoosh(.35, 400, 3600), .24); put(mix, G("s10", 196), boom(150, 70, .2, .05), .45); put(mix, G("s10", 199), pop(300, 1300, .14), .24)
for i, f in enumerate((241, 246, 251, 256)): wood(120 + 20 * (i % 2), .20, G("s10", f))
for i, f in enumerate((262, 268, 273)): put(mix, G("s10", f), metal(95 + 8 * i, .5, .12, .5, 40 + i), .30)
put(mix, G("s10", 288), creak(.45, 150, 260), .16); put(mix, G("s10", 302), metal(66, 1.6, .42, 1.2, 51), 1.0); put(mix, G("s10", 302), boom(90, 30, .8, .2), .8); put(mix, G("s10", 308), metal(420, .4, .05, 1., 52), .22)
out = mix + band(under, 0, 1500)
# ---- s0 the opening: 35 pictures (74 to 108 of s3) before the story: a bang, steel that scrapes and groans, the fall, the crash. Quiet again when the foam opens
HOOK = 35; HN = HOOK * SR // FPS; story = out; N = N + HN; T = np.arange(N) / SR; mix = np.zeros((N, 2)); r = np.random.default_rng(77); H = lambda f: int((f - 74) / FPS * SR); n = int(.62 * SR); u = np.linspace(0, 1, n)
put(mix, H(74), metal(74, .9, .24, 1.1, 61), .80); put(mix, H(74), norm(band(noise(n), 180, 1900)) * (.45 + .55 * u) * np.minimum(1, (1 - u) / .15), .55); put(mix, H(75), creak(.62, 90, 58), .30); put(mix, H(82), metal(96, .6, .16, 1., 62), .42, .4)
n = int(.42 * SR); u = np.linspace(0, 1, n); put(mix, H(89), norm(band(noise(n), 350, 2600)) * (.25 + .75 * u), 1.0)
put(mix, H(100), splash(1.6, 60, 8000, .42), 1.0); put(mix, H(100), boom(92, 28, 1., .30), 1.0); put(mix, H(100), metal(66, .8, .2, .8, 63), .45)
for i in range(9): put(mix, H(101 + i * .8), squeak(r.uniform(900, 1700), r.uniform(.07, .13)), .16, r.uniform(-.8, .8))
q = HN - int(.02 * SR); mix *= np.interp(np.arange(N), (0, q, q + int(.34 * SR)), (1, 1, 0))[:, None]; mix[HN:] += story; out = mix
np.save(sys.argv[1] + ".fx.npy", out.astype("f4")) if "--keep" in sys.argv else None
w = wave.open(sys.argv[2]); v = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768.; assert w.getframerate() == SR; v = np.pad(v, (HN, max(0, N - HN - len(v))))[:N]; v = v / np.abs(v).max() * .80; e = np.sqrt(np.maximum(band(v * v, 0, 7), 0)); duck = 1 - .68 * np.clip(e / .07, 0, 1); out = np.tanh(out * 1.05) * duck[:, None] * .62 + v[:, None]
out = np.tanh(out * 1.05); fade = np.minimum(1, np.minimum(T / .02, ((NF + HOOK) / FPS - T) / .08)).clip(0); out = out * fade[:, None]; out = out / np.abs(out).max() * .89
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes()); w.close(); print("sound", round(len(out) / SR, 2), "s")
