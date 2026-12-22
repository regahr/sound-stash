"""Level curve of a file, one number per 0.1 s (dB). Handy for finding where a take swells or drops.
    python3 tools/analyse.py take.wav"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc_lib import SR, load

if __name__ == '__main__':
    for p in sys.argv[1:]:
        x = load(p); hop = int(.1 * SR)
        r = [20 * np.log10(np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(x) - hop, hop)]
        print(os.path.basename(p), ' '.join(f'{v:.0f}' for v in r))
