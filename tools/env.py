"""Level per half second for several files, one line each. Handy for comparing the stems of a music take.
    python3 tools/env.py bass.m4a drums.m4a other.m4a"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc_lib import SR, load

if __name__ == '__main__':
    for p in sys.argv[1:]:
        x = load(p); h = int(.5 * SR)
        print(os.path.basename(p), ' '.join(f'{int(20 * np.log10(np.sqrt(np.mean(x[i:i + h] ** 2)) + 1e-6))}'
                                            for i in range(0, len(x) - h, h)))
