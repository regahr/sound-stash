"""Place a cue list on a timeline, duck the music under it, set the loudness. numpy + ffmpeg only.

    python3 tools/mix.py reel3_final                              effects only
    python3 tools/mix.py reel3_final --music take.wav             with your music under it
    python3 tools/mix.py reel3_final --music take.wav --video film.mp4

Writes out/<list>.wav, and out/<list>.mp4 with --video."""
import argparse, glob, importlib, os, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc_lib import OUT, SOUNDS, SR, sec

# one lookup table from sound name to file, built once
FILES = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob(os.path.join(SOUNDS, '*', '*.wav'))}
MUSIC_LUFS = -21.6      # the level the cue gains were written against
FINAL_LUFS = -14.0      # delivery level
DBG = {}                # music and effects buses before the final gain, for cuelevels.py


def load(p):
    """stereo decode"""
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def spec_filter(x, fn):
    n = len(x); N = 1 << int(np.ceil(np.log2(n + 8192)))
    f = np.fft.rfftfreq(N, 1 / SR); g = fn(np.maximum(f, 1e-3))
    X = np.fft.rfft(x, N, axis=0)
    X = X * (g[:, None] if x.ndim > 1 else g)
    return np.fft.irfft(X, N, axis=0)[:n]


def hp(f0, o=4): return lambda f: 1 / np.sqrt(1 + (f0 / f) ** (2 * o))
def lp(f0, o=4): return lambda f: 1 / np.sqrt(1 + (f / f0) ** (2 * o))
def band(f1, f2): return lambda f: hp(f1, 2)(f) * lp(f2, 2)(f)


def lufs(x):
    """integrated loudness, measured by ffmpeg"""
    r = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0',
                        '-af', 'ebur128', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    s = r.stderr.decode()
    s = s[s.rfind('Summary:'):]
    return float([l for l in s.splitlines() if l.strip().startswith('I:')][0].split()[1])


def env(m):
    """follower for the duck switch: 15 ms attack, 300 ms release"""
    out = np.zeros(len(m)); v = 0.0
    ac = np.exp(-1 / (0.015 * SR)); rc = np.exp(-1 / (0.3 * SR))
    for i in range(0, len(m), 64):
        top = m[i:i + 64].max(); c = ac if top > v else rc
        v = top + (v - top) * c ** 64; out[i:i + 64] = v
    return out


def build(listname, music=None):
    mod = importlib.import_module('cues.' + listname)
    dur = mod.LENGTH; N = sec(dur); t = np.arange(N) / SR
    x = np.zeros((N, 2))
    if music:
        i0 = sec(getattr(mod, 'MUSIC_START', 0.0))
        a = load(music)[i0:i0 + N]
        x = np.pad(a, ((0, N - len(a)), (0, 0)))
        if hasattr(mod, 'music_shape'):
            x = mod.music_shape(x, t)
        fout = getattr(mod, 'MUSIC_FADE_OUT', 0.3)
        fade = np.clip(t / 0.05, 0, 1) * np.clip((dur - t) / fout, 0, 1)
        x = spec_filter(x, hp(60)) * (0.5 - 0.5 * np.cos(np.pi * fade))[:, None]
        x = x * 10 ** ((MUSIC_LUFS - lufs(x)) / 20)
    sfx = np.zeros((N, 2)); duck = np.zeros(N); fire = np.zeros(N)
    cache = {}
    for at, name, gain, pan, trim, fade_s, pri, hpf, _note in mod.CUES:
        if name not in cache:
            cache[name] = load(FILES[name])
        s = cache[name][:sec(trim)].copy() if trim else cache[name].copy()
        s = spec_filter(spec_filter(s, hp(hpf)), lp(9000))
        nf = min(sec(fade_s), len(s) // 2)
        if nf:
            s[-nf:] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(nf) / nf))[::-1][:, None]
        s[:64] *= np.linspace(0, 1, 64)[:len(s[:64]), None]
        a = (pan + 1) * np.pi / 4
        s = s * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2) * 10 ** (gain / 20)
        i = sec(at); e = min(N, i + len(s)); sfx[i:e] += s[:e - i]
        if pri:
            (fire if pri == 'F' else duck)[max(0, i - sec(.02)):e] = 1
    d = env(duck); f = env(fire)
    mid = spec_filter(x, band(1500, 6000))                      # duck mostly where the effects need room
    x = (x - mid) * (10 ** (-1.5 * d / 20))[:, None] + mid * (10 ** ((-3.0 * d - 2.0 * f) / 20))[:, None]
    mixd = x + sfx
    tail = getattr(mod, 'TAIL', None)
    if tail:
        z = np.clip((tail[1] - t) / (tail[1] - tail[0]), 0, 1)
        mixd = mixd * (0.5 - 0.5 * np.cos(np.pi * z))[:, None]
    DBG['music'] = x; DBG['sfx'] = sfx
    return mixd


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('list', help='a file name in tools/cues/, without .py')
    ap.add_argument('--music')
    ap.add_argument('--video')
    a = ap.parse_args()
    y = build(a.list, a.music)
    # with music: -14 LUFS. Effects alone: the same gain a full mix gets, so they stay quiet.
    y = y * 10 ** (((FINAL_LUFS - lufs(y)) if a.music else (FINAL_LUFS - MUSIC_LUFS)) / 20)
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, a.list + '.wav')
    with tempfile.NamedTemporaryFile(suffix='.f32') as tmp:
        y.astype(np.float32).tofile(tmp.name)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp.name,
                        '-af', 'aresample=192000,alimiter=limit=0.85:attack=5:release=80:level=disabled,aresample=48000',
                        '-c:a', 'pcm_s24le', wav], check=True)
    print(os.path.relpath(wav))
    if a.video:
        mp4 = os.path.join(OUT, a.list + '.mp4')
        dur = importlib.import_module('cues.' + a.list).LENGTH
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.video, '-i', wav, '-map', '0:v:0', '-map', '1:a:0',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(dur), mp4], check=True)
        print(os.path.relpath(mp4))


if __name__ == '__main__':
    sys.modules.setdefault('mix', sys.modules[__name__])   # cue lists import helpers from "mix"
    main()
