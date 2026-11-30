"""Buttery sound design for the general portfolio film (no music).
Soft, low-weighted, filtered: air swells that rise into each move, gentle glass for UI, rounded pops, low-passed key taps
and pencil, a quiet pad under the glowing line, one warm room, then a soft master (highs rolled off, slow glue).
Times are the compositions' own (scene start + tween time). Usage: python3 score.py foley_dir out.wav"""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
from pedalboard import Pedalboard, HighShelfFilter, LowpassFilter, Compressor, LowShelfFilter, Gain
sys.path.insert(0, os.path.expanduser("~/.claude/skills/onetake/scripts"))
from sfx_palette import Score, air, sub, glass, bubble, pan_of, SR
FOLEY, OUT = sys.argv[1], sys.argv[2]
LIB = json.load(open(f"{FOLEY}/library.json")); rng = np.random.default_rng(51)
POOL = {k: sorted(n for n, v in LIB.items() if v["kind"] == k) for k in ("key", "tap", "slide")}
cache, turn = {}, {k: 0 for k in POOL}
def soft(x, f=2800):  # round off any recorded transient
    return sosfiltfilt(butter(2, f, fs=SR, output="sos"), x)
def L(n, f=2800):
    if (n, f) not in cache: cache[(n, f)] = soft(sf.read(f"{FOLEY}/{n}.wav")[0].astype(np.float64), f)
    return cache[(n, f)]
def take(k, f=2800): p = POOL[k]; turn[k] = (turn[k] + 1 + int(rng.integers(0, 2))) % len(p); return L(p[turn[k]], f)
S = Score(dur=38.2)
_place = S.place
def _warp(sig, t, *a, **k): return _place(sig, t if t < 4.9 else t + 1.65, *a, **k)
S.place = _warp  # the opening grew by 1.65 s at 4.9 s (the environmental step + its hold)
def swell(t, d, g, f0=180, f1=1800, x0=960, x1=960, send=0.6): S.place(air(d, f0, f1, 1.1, 0.6), t=t, gain=g, pan=pan_of(x0), pan_to=pan_of(x1), send=send)
def chime(t, notes, g=0.05, gap=0.06, send=0.65):
    for k, f in enumerate(notes): S.place(glass(f, 1.6, 0.35), t=t + k * gap, gain=g, send=send)
def pop(t, g=0.22, f=480, x=960): S.place(bubble(f, 0.26), t=t, gain=g, pan=pan_of(x), send=0.45)
def keys(t0, n, step, g=0.13, x0=560, dx=22):
    for i in range(n): S.place(take("key", 2400), t=t0 + i * step, gain=g * (0.8 + 0.4 * rng.random()), pan=pan_of(x0 + i * dx), send=0.25)
def warm(t, g=0.22, f=62): S.place(sub(f, 1.1), t=t, gain=g, send=0.35)
def pad(t, d, notes, g=0.03):
    n = int(d * SR); tt = np.arange(n) / SR
    env = np.minimum(1, tt / 0.9) * np.minimum(1, (d - tt) / 1.1)
    y = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.25 * tt)) * (0.6 ** k) for k, f in enumerate(notes))
    S.place(soft(y * env, 1400), t=t, gain=g, send=0.7)
def rise(t, d, f0, f1, g=0.025):  # the progress bar: one smooth tone gliding up
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / d)
    ph = 2 * np.pi * np.cumsum(f) / SR; env = np.minimum(1, tt / 0.25) * np.minimum(1, (d - tt) / 0.2)
    S.place((np.sin(ph) + 0.3 * np.sin(2 * ph)) * env, t=t, gain=g, send=0.5)
PEN = L("slide3", 2200)
def pencil(t, d, g=0.18, x=500):
    n = int(d * SR); s = PEN[:n] * np.minimum(1, np.minimum(np.arange(n) / (0.03 * SR), (n - np.arange(n)) / (0.06 * SR)))
    S.place(s, t=t, gain=g, pan=pan_of(x), send=0.3)

# A · hi (0-6.3): the room opens, a message is typed and sent, the words rearrange, the full stop opens
swell(0.0, 1.4, 0.08, 120, 600)
keys(0.18, 14, 0.075, 0.12, 640, 26)
chime(1.45, [1318.5, 1760.0], 0.045, 0.07); pop(1.6, 0.2, 520, 1250)
swell(1.7, 0.6, 0.07, 300, 900, 960, 960)
swell(2.15, 0.5, 0.05, 900, 3000)
swell(3.42, 0.5, 0.09, 2200, 500, 1200, 700)                       # the letters scatter...
chime(3.8, [1046.5, 1318.5, 1568.0, 2093.0], 0.03, 0.09)            # ...and reassemble
swell(4.6, 0.55, 0.05, 600, 1400, 600, 1300)                       # "civil" and "engineer" glide apart...
S.place = _place
chime(4.86, [1174.7, 1396.9, 1760.0], 0.03, 0.06)                  # ..."& environmental" arrives (unshifted times)
S.place = _warp
warm(4.95, 0.18); chime(4.97, [784.0, 987.8, 1174.7], 0.035, 0.03)  # "I'm both." (shifted to 6.6)
swell(5.5, 0.85, 0.16, 160, 2200, 1100, 960)                       # the iris opens on the dark
# B · wave (6.3-9.6): a breathing pad under the line, the title, the line flattens and brightens
warm(6.3, 0.2, 55); pad(6.3, 3.4, [220.0, 329.6, 440.0], 0.045)
chime(6.68, [1568.0], 0.035); swell(7.0, 0.8, 0.04, 2000, 5000)
swell(8.75, 0.9, 0.12, 200, 2400)
# C · devices (9.6-19.2, 3D): the lid opens out of the line, the work scrolls, the phone glides in, the flow ticks,
#   the notification buzzes on the phone, the camera dives into it and the screen turns to paper
D3 = 9.6
warm(D3, 0.22, 58); swell(D3 + 0.1, 1.3, 0.12, 140, 900)            # the lid swings up on its hinge
chime(D3 + 0.85, [1318.5, 1760.0], 0.03, 0.08)                       # the screen wakes
swell(D3 + 1.0, 3.6, 0.05, 250, 900, 1300, 600)                      # the work scrolls past
pop(D3 + 1.72, 0.12, 460, 960)                                       # "16 builds"
swell(D3 + 4.45, 1.15, 0.1, 300, 1400, 1700, 1200)                   # the phone glides in from the right
warm(D3 + 5.55, 0.16, 66)                                            # ...and settles
chime(D3 + 5.47, [1174.7, 1568.0], 0.03, 0.05)                       # JOPAD Advisory
for i in range(4): pop(D3 + 5.4 + i * 0.4, 0.15, 440 + i * 60, 1150)  # each step checks off
def buzz(t, d=0.5, g=0.09):
    n = int(d * SR); tt = np.arange(n) / SR
    env = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 4 * tt))) * np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.05)
    y = np.sin(2 * np.pi * 150 * tt) + 0.35 * np.sin(2 * np.pi * 300 * tt)
    S.place(soft(soft(y * env, 900), 900), t=t, gain=g, pan=pan_of(1200), send=0.2)
chime(D3 + 7.35, [1318.5, 1975.5], 0.06, 0.12); buzz(D3 + 7.4)      # the NDDC notification on the phone
swell(D3 + 8.45, 1.15, 0.13, 200, 1400)                              # the dive
S.place(take("slide", 2000), t=D3 + 8.95, gain=0.13, send=0.45)
# E · engineering (19.2-28.2): the pencil draws the plinth, the prints land, the study is weighed
D0 = 19.5  # the Manim clip's own beats (sources/manim/plinth.py)
pencil(D0 + 0.0, 0.7); pencil(D0 + 0.7, 0.4, 0.14, 470); pencil(D0 + 1.15, 0.4, 0.14, 640)
swell(D0 + 1.95, 0.9, 0.06, 200, 1100, 470, 470)
for j in range(6): pencil(D0 + 2.85 + j * 0.11, 0.1, 0.1, 440 + j * 10)
pop(D0 + 3.55, 0.15, 380, 470); swell(D0 + 3.85, 0.7, 0.05, 150, 700, 470, 470)
chime(20.05, [1174.7], 0.03)
for i in range(3): S.place(take("slide", 2200), t=22.5 + i * 0.28, gain=0.12, pan=pan_of(1100 + i * 250), send=0.4); pop(22.68 + i * 0.28, 0.12, 360, 1100 + i * 250)
swell(24.7, 0.45, 0.07, 1200, 400)
pop(25.05, 0.18, 440); rise(25.35, 1.3, 330, 660, 0.03)
warm(26.8, 0.22, 60); chime(26.82, [880.0, 1108.7, 1318.5], 0.045, 0.04)
swell(27.6, 0.7, 0.08, 900, 200)
# F · end (28.2-36): two glows breathe; the question, the line, the link is typed and sent; the name lands
pad(28.2, 7.8, [196.0, 293.7, 392.0], 0.04)
chime(28.45, [1046.5], 0.03); warm(29.95, 0.16, 64); chime(30.0, [1318.5, 1568.0], 0.035, 0.06)
swell(30.4, 0.8, 0.04, 2500, 5000)
swell(31.2, 0.55, 0.06, 300, 1200)
keys(31.55, 28, 0.045, 0.085, 620, 22)
chime(32.95, [1318.5, 1760.0], 0.045, 0.07); pop(33.0, 0.16, 520)
warm(33.3, 0.28, 52); chime(33.32, [784.0, 987.8, 1174.7, 1568.0], 0.045, 0.05)
S.write(OUT)
# master: soft and warm, nothing bright pokes out
y, sr = sf.read(OUT, always_2d=True)
m = Pedalboard([LowShelfFilter(cutoff_frequency_hz=140, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=5500, gain_db=-5.0), LowpassFilter(11000),
                Compressor(threshold_db=-24, ratio=2.0, attack_ms=25, release_ms=250), Gain(2.0)])(y.T.astype(np.float32), sr).T
m = m / (np.abs(m).max() + 1e-9) * 10 ** (-8 / 20)
sf.write(OUT, m, sr, subtype="PCM_24"); print("mastered", OUT)
