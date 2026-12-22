"""Builds the r3_ effects from the source recordings. Reference for how a cue is cut.
Download the preview mp3 of each source in ../credits.md to raw/freesound-<id>/<id>-hq.mp3, then:
    python3 tools/make_cues_reel3.py
It writes to out/cues/, never over sounds/. No sound is made by code: it cuts, pitches, filters, layers, shapes and times
real recordings. One-shot cues are trimmed so the hit sits about 10 ms into the file, so a cue time is a hit time."""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc_lib import *
CUE_DIR = os.path.join(OUT, 'cues')
MADE = {}


def put(name, x):
    p = os.path.join(CUE_DIR, 'r3_' + name + '.wav')
    if os.path.exists(p) and os.environ.get('R3_REBUILD') != '1':
        raise SystemExit(f'{p} exists; set R3_REBUILD=1 to rebuild')
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    save(p, x)
    m = x.mean(1); MADE[name] = x
    print(f'r3_{name:14s} {len(x)/SR:5.2f}s peak {peak_db(m):6.1f} rms {rms_db(m):6.1f}')


_SRC = {}
def fs(i):
    """one decode per source (dict cache: several cues share a source)"""
    if i not in _SRC:
        _SRC[i] = load(glob.glob(RAW + f'freesound-{i}/{i}-hq.mp3')[0])
    return _SRC[i]
def st(semi): return 2 ** (semi / 12)
def cut(x, a, b): return x[sec(a):sec(b)].copy()
def bell(fc, dbv, q=0.7): return lambda f: 10 ** (dbv * np.exp(-0.5 * (np.log2(f / fc) / q) ** 2) / 20)
def band(x, lo, hi): return spec(spec(x, hp(lo)), lp(hi))


def onset(x, thr=-20):
    """first sample above thr dB relative to the peak"""
    return int(np.argmax(np.abs(x) > np.abs(x).max() * db(thr)))


def hit(x, pre=0.01, length=None, thr=-20):
    """cut so the hit sits `pre` s into the file"""
    i = max(0, onset(x, thr) - sec(pre))
    y = x[i:] if length is None else x[i:i + sec(length)]
    return y.copy()


def tame(x, over_rms_db=14.0):
    """soft peak control: gain-reduce the few sharp spikes that sit more than over_rms_db above the clip's RMS
    (5 ms look, 60 ms release), so a quiet, even texture can be raised without its spikes poking out"""
    thr = np.sqrt((x ** 2).mean()) * db(over_rms_db); h = sec(0.005)
    n = len(x) // h; pk = np.abs(x[:n * h]).reshape(n, h).max(1)
    g = np.minimum(1.0, thr / (pk + 1e-12))
    for i in range(1, n):                                       # release: recover at most 1/12 of the gap per 5 ms
        g[i] = min(g[i], g[i - 1] + (1 - g[i - 1]) / 12)
    for i in range(n - 2, -1, -1):                              # look-ahead: start reducing one block early
        g[i] = min(g[i], g[i + 1] ** 0.5)
    gg = np.repeat(g, h); gg = np.r_[gg, np.full(len(x) - len(gg), gg[-1] if len(gg) else 1)]
    return x * gg


def mix(n, *parts):
    y = np.zeros(sec(n))
    for x, t, g in parts:
        place(y, x, t, db(g))
    return y


def glide(x, s0, s1):
    """tape-style pitch glide from s0 to s1 semitones over the clip (time-varying resample of the recording)"""
    n = len(x); r = st(np.linspace(s0, s1, n)); pos = np.cumsum(r); pos = pos[pos < n - 1]
    return np.interp(pos, np.arange(n), x)


def shape(x, pts):
    """piecewise-linear gain curve in dB: pts = [(t s, dB), ...]"""
    t = np.arange(len(x)) / SR; a, b = zip(*pts)
    return x * db(np.interp(t, a, b))


# ---------------------------------------------------------------- room air under the whole film
def room_tone(dur=30.0):
    a = cut(fs(146435), 30.0, 30.0 + dur); a = band(a, 40, 4000)
    b = cut(fs(274339), 12.0, 12.0 + dur); b = band(b, 200, 5000)
    a = a / (np.sqrt((a ** 2).mean()) + 1e-12); b = b / (np.sqrt((b ** 2).mean()) + 1e-12)
    m = a + b * db(-14)
    t = np.arange(len(m)) / SR
    m = m * db(-4 * np.clip((t - 0.9) / 0.6, 0, 1))          # fuller while the door opens, then 4 dB down under the music
    m = m * db(-44)
    m = fade(m, .05, 1.2)
    R = np.concatenate([np.zeros(sec(.011)), m[:-sec(.011)]])
    return np.stack([m, R], 1)


put('room', room_tone())


# ---------------------------------------------------------------- 0.0-0.8 door opens: low-mid air slide, peaks 0.6
def door_air():
    x = rs(fs(349698), st(-4))                                  # light slow swoosh, 4 semitones lower: peak about 1.15 s
    e = env(x, 20); pk = int(np.argmax(e)) * 0.02
    x = x[max(0, sec(pk - 0.6)):sec(pk + 0.25)]                 # 0.6 s of rise, 0.25 s of fall
    x = band(x, 120, 2400); x = spec(x, bell(400, 2.5, 0.8))
    return norm_peak(fade(x, .08, .2), -24)


put('door_air', door_air())


# ---------------------------------------------------------------- 1.6-3.8 MacBook typing, quiet and irregular
def typing():
    x = cut(fs(565645), 30.90, 33.15)                           # MacBook Pro 2018 keys: 15 strokes in 2.2 s, even level
    x = band(x, 150, 5500); x = spec(x, lp(6000, 4))            # nothing harsh above about 6 kHz
    x = spec(x, bell(3500, -3, 0.8)); x = tame(x, 16)
    return norm_peak(fade(x, .03, .15), -24)


put('typing', typing())


# ---------------------------------------------------------------- 4.50 Send, 22.50 New chat: one click family
def click(semi, g):
    x = hit(cut(fs(213004), 0.95, 1.40), 0.01, 0.16)            # one real mouse click (hit at 1.04 s in the source)
    x = rs(x, st(semi)); x = band(x, 200, 7000)
    return norm_peak(fade(x, .002, .06), g)


put('click_send', click(0, -22))
put('click_new', click(-1, -23))                                # same click, a semitone lower: same family, not a copy


# ---------------------------------------------------------------- 4.55-5.10 message rises: short soft air brush
def air_brush():
    x = fs(349698); e = env(x, 20); pk = int(np.argmax(e)) * 0.02
    x = x[sec(pk - 0.22):sec(pk + 0.36)]                        # 0.58 s around the swoosh peak
    x = band(x, 150, 5000)
    return norm_peak(fade(x, .1, .25), -27)


put('air_brush', air_brush())


# ---------------------------------------------------------------- 7.8-10.7 the bucket draws itself: pencil on paper
def pencil():
    x = cut(fs(455253), 6.40, 9.37)                             # one long real pencil stroke run, warm (centre near 1 kHz)
    x = band(x, 180, 7000); x = spec(x, bell(2500, 1.5, 0.8))   # close and warm; a little 2-3 kHz grain to read on a phone
    x = tame(x, 13)                                             # the paper's few tip clicks stay under the line itself
    return norm_peak(fade(x, .06, .3), -21)


put('pencil', pencil())


# ---------------------------------------------------------------- token taps: 10.42, 11.98, 13.18 and one more at 15.62
def tap(semi, g, seed):
    body = hit(fs(704935), 0.01, 0.30)                          # low wooden tap
    edge = hit(fs(692828), 0.01, 0.20)                          # soft woodblock: the part a phone speaker can play
    body = rs(body, st(semi - 1)); edge = rs(edge, st(semi - 5))
    body = band(body, 90, 3000); edge = band(edge, 300, 5000)
    y = mix(0.30, (norm_peak(body, -6), 0.0, 0), (norm_peak(edge, -6), 0.0, -7))
    return norm_peak(fade(y, .002, .12), g)


put('tap_1', tap(0.0, -24, 1))
put('tap_2', tap(-0.7, -24.5, 2))
put('tap_3', tap(0.5, -24, 3))
put('tap_4', tap(-1.2, -25, 4))                                 # 15.62: the first waiting request gets its token


# ---------------------------------------------------------------- drain: tight descending tick roll 13.98-14.64
DRAIN_EXITS = (14.07, 14.28, 14.50, 14.62)                      # the four tokens leave the bucket (frames 422, 428, 435, 439)
ROLL_START = 13.98


def tick_roll():
    src = fs(275802)                                            # dry stopwatch: real ticks every 0.25 s
    ticks = [hit(cut(src, a - 0.01, a + 0.06), 0.004, 0.05) for a in (0.50, 1.00, 1.50, 2.00, 2.49, 3.00, 3.50)]
    n = 13; times = ROLL_START + np.cumsum(np.r_[0, np.linspace(0.064, 0.044, n - 1)])   # tightening roll to 14.64
    y = np.zeros(sec(0.80))
    exits = np.array(DRAIN_EXITS)
    for k, t in enumerate(times):
        x = ticks[k % len(ticks)]
        x = rs(x, st(1.5 - 6.0 * k / (n - 1)))                  # pitch falls 1.5 -> -4.5 semitones: the level drains
        x = band(x, 400, 5500)
        acc = 2.5 if np.abs(exits - t).min() < 0.025 else 0.0   # a touch louder where a token leaves
        tail = -3.0 * max(0, (t - 14.45) / 0.2)                 # thins out under the first amber pops
        place(y, norm_peak(fade(x, .001, .02), -6), t - ROLL_START, db(acc + tail - 2.5 * (k % 2)))
    return norm_peak(y, -25), times


roll, ROLL_TIMES = tick_roll()
put('tick_roll', roll)


# ---------------------------------------------------------------- four amber requests: muted warm damped pops
AMBER = (14.50, 14.63, 14.75, 14.87)                            # each box lands in its slot (frames 435, 439, 442-443, 446)


def pop(src, semi, g):
    x = hit(fs(src), 0.008, 0.16)
    x = rs(x, st(semi)); x = band(x, 160, 2800); x = spec(x, bell(700, 2, 0.8))
    return norm_peak(fade(x, .002, .07), g)


put('pop_1', pop(691907, -1.0, -25))
put('pop_2', pop(721073, -2.0, -25.5))
put('pop_3', pop(691907, -0.3, -25))
put('pop_4', pop(721073, -1.2, -25))


# ---------------------------------------------------------------- 17.42-17.95 turned away: soft low air-out, sliding down
def air_out():
    x = cut(fs(275550), 0.35, 1.25)                             # soft swish air release (bright), its strong part
    x = glide(x, -6, -11)                                       # 6 to 11 semitones lower, falling: a calm deflection
    x = band(x, 90, 2600); x = spec(x, lp(3200, 4))
    x = x[:sec(0.55)]
    x = shape(x, [(0, -12), (0.12, 0), (0.30, -2), (0.55, -30)])
    return norm_peak(fade(x, .05, .12), -26)


put('air_out', air_out())


# ---------------------------------------------------------------- 18.76 a token lands on the bucket floor: warm clink
def clink():
    x = hit(fs(214193), 0.01, 0.45)                             # ceramic cup clink
    x = rs(x, st(-3)); x = band(x, 250, 6000); x = spec(x, bell(1200, 1.5, 0.9))
    return norm_peak(fade(x, .002, .25), -24)


put('clink', clink())


# ---------------------------------------------------------------- 18.6-21.2 camera slides to the saved chats: velvety whoosh
SLIDE_PEAK = 1.20                                               # seconds into the file: 18.60 + 1.20 = 19.80


def slide_whoosh():
    air = cut(fs(19317), 3.0, 6.6); air = rs(air, st(-3))[:sec(2.6)]   # floating slow whoosh, lower: the velvet
    air = band(air, 80, 3500); air = spec(air, bell(350, 3, 0.9))
    air = shape(air, [(0, -30), (0.5, -10), (SLIDE_PEAK, 0), (1.9, -9), (2.6, -40)])
    sw = rs(fs(349698), st(-5)); e = env(sw, 20); pk = int(np.argmax(e)) * 0.02   # swoosh body, its peak on 19.80
    sw = sw[max(0, sec(pk - SLIDE_PEAK)):]; sw = band(sw, 80, 2500)
    y = mix(2.6, (norm_peak(air, -6), 0.0, 0), (norm_peak(sw, -6), SLIDE_PEAK - min(pk, SLIDE_PEAK), -4))
    return norm_peak(fade(y, .2, .4), -22)


put('slide_whoosh', slide_whoosh())


# ---------------------------------------------------------------- 22.65-23.05 the new chat card opens: light paper swish
def paper():
    x = hit(fs(730078), 0.01, 0.42, thr=-12)                    # one real paper slide
    x = band(x, 300, 8000)
    return norm_peak(fade(x, .01, .12), -27)


put('paper', paper())


# ---------------------------------------------------------------- the split: one clean crisp snap, no shimmer
def snap():
    x = hit(fs(387082), 0.01, 0.12, thr=-12)                    # real finger snap, tail cut at 0.12 s
    x = band(x, 250, 9000)
    return norm_peak(fade(x, .001, .05), -19)


put('snap', snap())

if __name__ == '__main__':
    print('roll tick times:', ' '.join(f'{t:.3f}' for t in ROLL_TIMES))
