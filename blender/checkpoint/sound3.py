"""sound3.py silent.mp4 vo.wav out.mp4: made-from-scratch effects under the voice for the 10 s preview, -14 LUFS"""
import sys, re, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; clip, vo, out = sys.argv[1:4]; N = 10 * SR; r = np.random.default_rng(3); mix = np.zeros(N); fr = lambda g: g / 30
def add(x, t, g):
    i = max(0, int(t * SR)); n = min(len(x), N - i)
    if n > 0: mix[i:i + n] += x[:n] * g
def bp(x, lo, hi): return sosfilt(butter(2, (lo, hi), "band", fs=SR, output="sos"), x)
def whoosh(d, up=True, lowcut=0):
    n = int(d * SR); x = r.standard_normal(n); t = np.linspace(0, 1, n); o = np.zeros(n)
    for k, (lo, hi) in enumerate(((180, 500), (450, 1200), (1000, 2800), (2400, 6000))[lowcut:]): c = .25 + .17 * k; o += bp(x, lo, hi) * np.exp(-((t - (c if up else 1 - c)) / .20) ** 2)
    o *= np.sin(np.pi * t) ** 1.3; return o / np.abs(o).max()
def pop(f0=420, f1=980, d=.07): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t * t / (2 * d))) * np.exp(-t * 48) * np.minimum(1, t * 900)
def slam(f=48, d=.55, crunch=True, body=1.):
    t = np.arange(int(d * SR)) / SR; n = r.standard_normal(len(t)); o = body * np.sin(2 * np.pi * (f * t + 3.2 * (1 - np.exp(-t * 26)))) * np.exp(-t * 5 / d); o += 1.1 * bp(n, 90, 900) * np.exp(-t * 22) + .8 * bp(n, 1500, 6500) * np.exp(-t * 48)
    for q in (.035, .06, .095, .15) if crunch else (): k = int(q * SR); o[k:] += .30 * bp(r.standard_normal(len(t) - k), 900, 4200) * np.exp(-t[:len(t) - k] * 70)
    return np.tanh(o * 1.5)
def thud(f=95): t = np.arange(int(.16 * SR)) / SR; return np.tanh((np.sin(2 * np.pi * (f * t + 1.1 * (1 - np.exp(-t * 40)))) * np.exp(-t * 28) + .5 * bp(r.standard_normal(len(t)), 300, 2500) * np.exp(-t * 55)) * 1.3)
def clang():
    t = np.arange(int(.7 * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for a, f, d in ((.5, 311, 7), (.35, 497, 9), (.3, 883, 12), (.2, 1471, 16), (.15, 2213, 22)))
def ting(f=2100): t = np.arange(int(.35 * SR)) / SR; return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 13) * np.minimum(1, t * 600)
for t, d in ((.80, .34), (1.80, .34), (2.62, .36), (4.74, .32), (5.17, .30), (6.54, .34), (7.92, .34)): add(whoosh(d), t, .32)
add(whoosh(.24), 1.99, .25); add(slam(), fr(66), .62); add(whoosh(.24), fr(84 + 4), .22); add(slam(60, .4, False), fr(84 + 10), .55)
for i in range(18): add(thud(80 + 9 * (i % 5)), fr(84 + 11 + int(i * 2 * .45)), .17)
for i in range(4): add(thud(190), fr(84 + 28 + i), .20)
add(thud(120), fr(84 + 36), .40); add(thud(150), fr(84 + 42), .45); add(ting(), fr(84 + 44), .13); add(ting(2600), fr(84 + 47), .10)
add(whoosh(.42, True), fr(147 + 14), .34); add(slam(38, .95, True, 1.3), fr(147 + 26), .80); add(clang(), fr(147 + 26), .30)
add(clang()[: int(.3 * SR)], fr(201 + 6), .16); add(ting(), fr(201 + 13), .12); add(slam(70, .30, False), fr(201 + 25), .45); add(whoosh(.30, True, 2), fr(201 + 26), .22)
add(whoosh(.22), fr(242 + 25), .24); add(thud(130), fr(242 + 32), .60); add(ting(1700), fr(242 + 34), .12)
for t, f0, f1 in ((.27, 420, 980), (1.40, 620, 420), (2.30, 360, 1150), (2.87, 700, 1400), (4.32, 420, 980), (4.96, 500, 380), (5.45, 360, 1150), (6.06, 520, 300), (7.18, 500, 1250), (8.37, 620, 420), (9.25, 520, 300)): add(pop(f0, f1, .08), t, .17)
w = wave.open(vo); v = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; v = v / np.abs(v).max(); env = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, "same"))[:N]; mix *= 1 - .35 * np.clip(env / .12, 0, 1) ** .5; add(v, 0, .95); mix = np.tanh(mix * 1.05)
f = np.minimum(1, np.arange(N)[::-1] / (SR * .02)); y = (np.clip(mix * f, -1, 1) * 32767 * .9).astype("<i2"); o = wave.open("mix3.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes(y.tobytes()); o.close()
lufs = lambda p: float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]); L = lufs("mix3.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-i", "mix3.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={-14 - L + .9:.2f}dB,alimiter=limit=0.72:level=false,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True); print("loudness", L, "->", lufs(out))
