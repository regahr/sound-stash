"""Level of each effect against the music under it, before the final gain.
    python3 tools/cuelevels.py reel3_final take.wav
It is a measurement, not a listen."""
import importlib, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mix

if __name__ == '__main__':
    name, music = sys.argv[1], sys.argv[2]
    mix.build(name, music)
    m = mix.DBG['music'].mean(1); s = mix.DBG['sfx'].mean(1)
    cues = importlib.import_module('cues.' + name).CUES
    for at, sound, *_ in cues:
        length = min(len(mix.load(mix.FILES[sound])) / mix.SR, 4.0)
        a, b = int(at * mix.SR), int((at + length) * mix.SR)
        def rms(v): return 20 * np.log10(np.sqrt((v[a:b] ** 2).mean()) + 1e-9)
        print(f'{at:6.2f} {sound:22s} effects {rms(s):6.1f} | music {rms(m):6.1f} | difference {rms(s) - rms(m):+5.1f} dB')
