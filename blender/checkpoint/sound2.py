"""sound2.py silent.mp4 vo.wav out.mp4: synthesised whooshes, pops and the slam under the voice line, levelled to -14 LUFS"""
import sys, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; clip, vo, out = sys.argv[1:4]; D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip], capture_output=True, text=True).stdout); N = int(D * SR); r = np.random.default_rng(3); mix = np.zeros(N)
def add(x, t, g): i = int(t * SR); n = min(len(x), N - i); mix[i:i + n] += x[:n] * g if n > 0 else 0
def bp(x, lo, hi): return sosfilt(butter(2, (lo, hi), "band", fs=SR, output="sos"), x)
def whoosh(d, up=True):
    n = int(d * SR); x = r.standard_normal(n); t = np.linspace(0, 1, n); o = np.zeros(n)
    for k, (lo, hi) in enumerate(((180, 500), (450, 1200), (1000, 2800), (2400, 6000))): c = .25 + .17 * k; o += bp(x, lo, hi) * np.exp(-((t - (c if up else 1 - c)) / .20) ** 2)
    o *= np.sin(np.pi * t) ** 1.3; return o / np.abs(o).max()
def pop(f0=420, f1=980, d=.07): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t * t / (2 * d))) * np.exp(-t * 48) * np.minimum(1, t * 900)
def slam():
    t = np.arange(int(.55 * SR)) / SR; n = r.standard_normal(len(t)); o = 1.0 * np.sin(2 * np.pi * (48 * t + 3.2 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9); o += .55 * bp(n, 90, 900) * np.exp(-t * 22) * 2; o += .40 * bp(n, 1500, 6500) * np.exp(-t * 48) * 2
    for q in (.035, .06, .095, .15): k = int(q * SR); o[k:] += .30 * bp(r.standard_normal(len(t) - k), 900, 4200) * np.exp(-t[:len(t) - k] * 70)   # cardboard crunch
    return np.tanh(o * 1.5)
add(whoosh(.34), .80, .34); add(whoosh(.34, False), 1.80, .34); add(whoosh(.24), 1.99, .26); add(slam(), 66 / 30, .85); add(pop(), .27, .20); add(pop(620, 420), 1.40, .20); add(pop(360, 1150, .09), 2.33, .20)
w = wave.open(vo); v = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; v = v / np.abs(v).max(); add(v, 0, .95); mix = np.tanh(mix * 1.05)
f = np.minimum(1, np.arange(N)[::-1] / (SR * .02)); y = (np.clip(mix * f, -1, 1) * 32767 * .9).astype("<i2"); o = wave.open("mix.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes(y.tobytes()); o.close()
import re
L = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", "mix.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={-14 - L:.2f}dB,alimiter=limit=0.70:level=false,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True); print("loudness before", L, "gain", round(-14 - L, 1))
