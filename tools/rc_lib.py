"""Small helpers to cut, filter and place recordings. numpy + ffmpeg only."""
import os, subprocess
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')   # the repo
SOUNDS = os.path.join(ROOT, 'sounds')                                    # the finished effects
RAW = os.path.join(ROOT, 'raw') + os.sep                                 # your downloads of the sources (not in the repo)
OUT = os.path.join(ROOT, 'out')                                          # renders (ignored by git)
SR = 48000
def load(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(b, dtype=np.float32).astype(np.float64)
def sec(a): return int(round(a * SR))
def db(v): return 10 ** (v / 20)
def peak_db(x): return 20 * np.log10(np.abs(x).max() + 1e-12)
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
def norm_peak(x, pk): return x * db(pk) / (np.abs(x).max() + 1e-12)
def rs(x, ratio):
    """ratio > 1: shorter and higher (tape speed)"""
    n = int(len(x) / ratio); return np.interp(np.arange(n) * ratio, np.arange(len(x)), x)
def fade(x, a=0.005, b=0.02):
    x = x.copy(); na = min(sec(a), len(x) // 2); nb = min(sec(b), len(x) // 2)
    if na: x[:na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    if nb: x[-nb:] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(nb) / nb))[::-1]
    return x
def spec(x, fn):
    n = len(x); N = 1 << int(np.ceil(np.log2(n + 4096))); f = np.fft.rfftfreq(N, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, N) * fn(np.maximum(f, 1e-3)), N)[:n]
def hp(f0, o=2): return lambda f: 1 / np.sqrt(1 + (f0 / f) ** (2 * o))
def lp(f0, o=2): return lambda f: 1 / np.sqrt(1 + (f / f0) ** (2 * o))
def env(x, ms=10):
    h = sec(ms / 1000); n = len(x) // h
    return np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9
def place(buf, x, t, g=1.0):
    i = max(0, sec(t)); e = min(len(buf), i + len(x))
    if i < len(buf) and e > i: buf[i:e] += x[:e - i] * g
def stereo(x, pan=0.0, width=0.0, seed=0):
    """mono -> stereo with constant-power pan and a tiny decorrelation (Haas 0.3 ms) for width"""
    a = np.cos((pan + 1) * np.pi / 4); b = np.sin((pan + 1) * np.pi / 4)
    L = x * a * np.sqrt(2); R = x * b * np.sqrt(2)
    if width:
        d = sec(width); R = np.concatenate([np.zeros(d), R[:len(R) - d]])
    return np.stack([L, R], 1)
def save(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if x.ndim == 1: x = np.stack([x, x], 1)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-c:a', 'pcm_s24le', path],
                   input=x.astype(np.float32).tobytes(), check=True)
def segments(x, thr_db=-26, min_gap=0.12, min_len=0.12):
    """split on envelope valleys below thr_db (rel. to max); returns list of (t0,t1) in s"""
    e = env(x, 10); r = 20 * np.log10(e / e.max()); act = r > thr_db
    out = []; i = 0; n = len(act)
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]: j += 1
            out.append((i * .01, j * .01)); i = j
        else: i += 1
    m = []
    for a, b in out:
        if m and a - m[-1][1] < min_gap: m[-1] = (m[-1][0], b)
        else: m.append((a, b))
    return [(a, b) for a, b in m if b - a >= min_len]
