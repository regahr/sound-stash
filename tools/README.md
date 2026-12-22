# Tools

The code I used to place the effects on a film, cut down so it runs from this repo. It needs Python 3, numpy and
ffmpeg.

## Render

From the repo root:

```sh
python3 tools/mix.py reel3_final                                      # effects only
python3 tools/mix.py reel3_final --music take.wav                     # your music under them
python3 tools/mix.py reel3_final --music take.wav --video film.mp4    # and put it on a film
```

Output lands in `out/`. With music, the mix is set to -14 LUFS. Without it, the effects keep the level they would
have under music, so they sound quiet on their own. That is on purpose.

No music and no film are in this repo, so the two `--` options need your own files.

## A cue

A cue list is a Python file in `cues/` with `LENGTH` (seconds) and `CUES`. One cue is one tuple:

```python
(4.50, 'r3_click_send', 0, 0.12, None, 0.06, 'C', 200, 'Send click')
```

| Slot | Meaning |
|---|---|
| 1 | Time in the film, in seconds. Short sounds are trimmed so the hit is about 10 ms in, so this is the hit time. |
| 2 | Sound name: the file name in `sounds/`, without `.wav`. |
| 3 | Gain in dB, on top of the file. |
| 4 | Pan, -1 left to +1 right. |
| 5 | Trim: keep only this many seconds, or `None`. |
| 6 | Fade out, in seconds. |
| 7 | Ducking: `'C'` or `'H'` dips the music a little (more between 1.5 and 6 kHz), `'F'` dips only that band, `None` leaves it. |
| 8 | High-pass in Hz, to keep the effect out of the music's low end. |
| 9 | A note to yourself: what happens on screen. |

A list can also set `MUSIC_START`, `MUSIC_FADE_OUT`, `TAIL` and a `music_shape(x, t)` function for the level moves
on the music. See `cues/reel3_final.py`.

## Files

| File | What it does |
|---|---|
| `mix.py` | Places the cues, ducks the music, sets loudness. |
| `cues/reel3_a.py` | The first cue list for the 30 s film. |
| `cues/reel3_final.py` | The one that shipped, with the review fixes. |
| `make_cues_reel3.py` | How the `r3_` sounds were cut. Reference: it needs the source previews in `raw/`, which you download yourself. It does not build `r3_pencil_lp7k` or `r3_snap_body`, the two small late edits. |
| `rc_lib.py` | Load, filter, fade, pitch, place. |
| `cuelevels.py` | How loud each effect sits against the music. |
| `onsets.py` | Where the hits are in a file. |
| `analyse.py`, `env.py` | Level curves. |

Only the Reel 3 list is here. The older films used made-in-code placeholders and a few sounds I left out, so their
lists would not run.

## Licence

MIT, see [LICENSE](LICENSE).
