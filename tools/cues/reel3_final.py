"""The list that shipped: reel3_a with the review fixes, plus what the mix did to the music.
Fixes: pencil rolled off above 7 kHz and +1.5 dB; drain ticks +2 dB with the tail cut; snap +2.5 dB with more low body.
No music file is in this repo. Pass your own with --music and these moves are applied to it."""
import numpy as np
from mix import band, spec_filter
from cues.reel3_a import CUES as FIRST, SPLIT, LENGTH

_CHANGE = {
    'r3_pencil': lambda c: (c[0], 'r3_pencil_lp7k', c[2] + 1.5, c[3], c[4], c[5], c[6], c[7], c[8]),
    'r3_tick_roll': lambda c: (c[0], c[1], c[2] + 2.0, c[3], 14.68 - c[0], 0.04, c[6], c[7], c[8]),
    'r3_snap': lambda c: (c[0], 'r3_snap_body', c[2] + 2.5, c[3], c[4], c[5], c[6], 120, c[8]),
}
CUES = [_CHANGE[c[1]](c) if c[1] in _CHANGE else c for c in FIRST]

MUSIC_START = 0.06        # seconds into the music take, so its one lift lands on the split
MUSIC_FADE_OUT = 0.8      # the last chord decays by itself; this only closes the file
TAIL = (29.2, 30.0)       # whole mix fades to silence


def music_shape(x, t):
    """-2 dB under the opening, -2 dB at 2-4 kHz under the pencil, -3 dB under the drain, a breath before the split."""
    def cosr(a, b): return 0.5 - 0.5 * np.cos(np.pi * np.clip((t - a) / (b - a), 0, 1))
    g = (-2.0 * (1 - cosr(4.5, 4.8)) - 3.0 * cosr(13.82, 13.90) * (1 - cosr(14.5, 14.75))
         - 12.0 * cosr(24.26, 24.40) * (1 - cosr(25.00, 25.03)) - 3.0 * cosr(24.55, 24.85) * (1 - cosr(25.00, 25.03)))
    pencil = -2.0 * cosr(7.6, 7.8) * (1 - cosr(10.7, 10.9))
    x = x + spec_filter(x, band(2000, 4000)) * (10 ** (pencil / 20) - 1)[:, None]
    return x * (10 ** (g / 20))[:, None]
