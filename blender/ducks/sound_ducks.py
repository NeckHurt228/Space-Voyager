"""sound_ducks.py out.wav [voice.wav] : water sounds made from scratch: deep hum, bubbles, rising rush, splash, plunge, cardboard, squeaks, wind.
Under water everything is dull; the moment the camera breaks the surface it opens up."""
import sys, os, json, math, wave
import numpy as np
SR = 48000; FPS = 30; NF = 300; N = NF * SR // FPS; r = np.random.default_rng(3); T = np.arange(N) / SR
CROSS, OUT, IN, OPEN = 96, 93, 133, 162; at = lambda f: int((f - 1) / FPS * SR); mix = np.zeros((N, 2)); under = np.zeros((N, 2))


def band(x, lo, hi):
    """keeps the sound between two pitches"""
    X = np.fft.rfft(x, axis=0); fr = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / (1 + (fr / hi) ** 4) * (1 - 1 / (1 + (fr / max(lo, 1)) ** 4)) if lo else 1 / (1 + (fr / hi) ** 4); return np.fft.irfft(X * (g if x.ndim == 1 else g[:, None]), len(x), axis=0)
def noise(n): return r.normal(0, 1, n)
def put(buf, i, x, g=1., pan=0.):
    i = int(i)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; a = (pan + 1) * math.pi / 4; buf[i:i + len(x), 0] += x * g * math.cos(a) * 1.414; buf[i:i + len(x), 1] += x * g * math.sin(a) * 1.414
def env(n, a, d, p=1.): t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d) ** p
def bubble(f0, dur): n = int(dur * SR); t = np.arange(n) / SR; return np.sin(2 * math.pi * (f0 * t + f0 * .55 * t * t / dur * .5)) * np.exp(-t / dur * 4.5) * np.minimum(t / .003, 1)
def squeak(f0, dur=.13):
    """the noise a rubber duck makes"""
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 * (1 + .30 * np.sin(math.pi * t / dur) + .015 * np.sin(2 * math.pi * 38 * t)); ph = 2 * math.pi * np.cumsum(f) / SR; return (np.sin(ph) + .45 * np.sin(2 * ph) + .22 * np.sin(3 * ph)) * np.sin(math.pi * np.clip(t / dur, 0, 1)) ** .6
def splash(dur, lo, hi, d): n = int(dur * SR); x = band(noise(n), lo, hi) * env(n, .012, d); k = np.interp(np.arange(n), np.arange(0, n, 240), r.uniform(.45, 1.2, len(np.arange(0, n, 240)))); return x / np.abs(x).max() * k


# under water
hum = band(noise(N), 30, 130); hum /= hum.std(); rush = band(noise(N), 90, 750); rush /= rush.std(); u = np.clip((T * FPS - 22) / (OUT - 22), 0, 1); gone = 1 / (1 + np.exp((T * FPS - (CROSS - 1)) / .8)); g = (.075 * hum + rush * (.012 + .15 * u ** 1.7)) * gone; under += np.stack([g, np.roll(g, 400)], 1)
for _ in range(230): f = r.uniform(1, OUT) ** 1. ; put(under, at(f), bubble(r.uniform(240, 900) * (1 + .5 * u[at(f)]), r.uniform(.04, .13)), r.uniform(.03, .13), r.uniform(-.8, .8))
n = int(1.6 * SR); t = np.arange(n) / SR; put(under, at(26), np.sin(2 * math.pi * np.cumsum(np.linspace(46, 34, n)) / SR) * np.sin(math.pi * t / 1.6) * .16)                              # the container groans as it goes down
k = int((OUT - 24) / FPS * SR); ph = 2 * math.pi * np.cumsum(np.geomspace(70, 340, k)) / SR; put(under, at(24), np.sin(ph) * np.linspace(0, 1, k) ** 2.2 * .13)                                          # rising tone
under = band(under, 0, 1500)
# in the air
amb = band(noise(N), 180, 1500); amb /= amb.std(); sw = .75 + .25 * np.sin(2 * math.pi * T / 3.1); lap = band(noise(N), 300, 3800); lap /= lap.std(); air = 1 - gone; a = (.026 * amb + .050 * lap * np.clip(np.sin(2 * math.pi * T / 1.9), 0, 1) ** 2) * sw * air; mix += np.stack([a, np.roll(a, 700)], 1)
put(mix, at(OUT - 1), splash(1.6, 160, 9000, .34), .62); put(mix, at(OUT - 1), splash(1.2, 60, 420, .20), .55); n = int(.4 * SR); t = np.arange(n) / SR; put(mix, at(OUT - 1), np.sin(2 * math.pi * (95 * t - 70 * t * t)) * np.exp(-t / .10), .55)
k = int(1.2 * SR); w = band(noise(k), 400, 2600); w /= np.abs(w).max(); put(mix, at(OUT + 3), w * np.sin(math.pi * np.linspace(0, 1, k)) ** 1.3, .13)
for q in range(70): f = OUT + 12 + r.gamma(2.2, 11); put(mix, at(min(f, 290)), splash(.10, 900, 7000, .02), r.uniform(.02, .07), r.uniform(-.7, .7))        # drops and ducks that fall back
put(mix, at(IN - 1), splash(1.5, 110, 7000, .30), .70); n = int(.5 * SR); t = np.arange(n) / SR; put(mix, at(IN - 1), np.sin(2 * math.pi * (80 * t - 45 * t * t)) * np.exp(-t / .13), .70)
for _ in range(30): put(mix, at(IN + 3 + r.uniform(0, 16)), bubble(r.uniform(260, 800), r.uniform(.05, .11)), r.uniform(.03, .10), r.uniform(-.5, .5))
for f in (143, 147, 149, 151, 154, 156, 158): put(mix, at(f), splash(.35, 140, 2600, .07), .20, r.uniform(-.7, .7)); put(mix, at(f), bubble(190, .12), .16)
for f, g in ((OPEN - 1, .55), (OPEN + 1, .45), (OPEN + 3, .4), (166, .22), (168, .25), (171, .25), (172, .2), (176, .2)): n = int(.16 * SR); c = band(noise(n), 250, 3200) * env(n, .003, .030); put(mix, at(f), c / np.abs(c).max(), g, r.uniform(-.4, .4))          # wet cardboard
for f in (OUT + 6, OUT + 13, 141, OPEN + 5, OPEN + 9, OPEN + 12): put(mix, at(f), squeak(r.uniform(880, 1250)), .13, r.uniform(-.5, .5))
for _ in range(260): f = 170 + r.beta(1.2, 1.25) * 128; put(mix, at(f), squeak(r.uniform(800, 1700), r.uniform(.07, .14)), r.uniform(.010, .060), r.uniform(-1, 1))
n = int(3.2 * SR); w = band(noise(n), 200, 1100); w /= w.std(); put(mix, at(196), w * np.sin(math.pi * np.linspace(0, 1, n)) ** 2, .060)               # the camera climbs
out = mix + under
if len(sys.argv) > 2:
    w = wave.open(sys.argv[2]); v = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768.; assert w.getframerate() == SR; v = np.pad(v, (0, max(0, N - len(v))))[:N]; e = np.sqrt(np.maximum(band(v * v, 0, 6), 0)); duck = 1 - .55 * np.clip(e / .06, 0, 1); out = out * duck[:, None] * .8 + v[:, None] * .9
out = np.tanh(out * 1.15); fade = np.minimum(1, np.minimum(T / .03, (NF / FPS - T) / .18)).clip(0); out = out * fade[:, None]; out = out / np.abs(out).max() * .89
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes()); w.close(); print("sound", len(out) / SR, "s")
