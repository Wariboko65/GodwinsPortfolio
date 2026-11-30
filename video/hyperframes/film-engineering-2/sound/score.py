"""Buttery sound design for the engineering film (no music): warmer and lower than the other two.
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
S = Score(dur=37.0)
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

# A · tape (0-5.6): the case slides in, the tape is pulled out and clicks at 1000 mm, the title, the tape snaps home
swell(0.0, 1.2, 0.07, 100, 500)
swell(0.1, 0.5, 0.06, 200, 900, 200, 300)
for i in range(3): S.place(take("slide", 2400), t=0.55 + i * 0.45, gain=0.11, pan=pan_of(500 + i * 450), send=0.3)
swell(0.55, 1.5, 0.06, 300, 1400, 300, 1700)
S.place(take("tap", 2000), t=2.05, gain=0.13, pan=pan_of(1700), send=0.3); pop(2.07, 0.12, 360, 1700)
warm(2.1, 0.16, 49); chime(2.15, [587.3, 880.0], 0.03, 0.12); pad(2.0, 3.0, [146.8, 220.0, 293.7], 0.04)
S.place(take("slide", 2400), t=4.75, gain=0.14, pan=pan_of(1000), send=0.3); swell(4.75, 0.45, 0.08, 1600, 300, 1700, 300)
S.place(take("tap", 2000), t=5.17, gain=0.16, pan=pan_of(200), send=0.3); warm(5.17, 0.2, 55)
# B · drawing (5.6-14.6): the pencil draws the elevation, each leader reaches a site photo, night falls, the lamp comes on
D = 5.6
pencil(D + 0.05, 0.7, 0.13, 700); pencil(D + 0.5, 0.55, 0.12, 730); pencil(D + 0.95, 0.6, 0.11, 720)
pencil(D + 1.3, 0.45, 0.1, 880); pencil(D + 1.75, 0.4, 0.1, 800)
chime(D + 0.6, [440.0, 659.3], 0.025, 0.1)
pad(D + 2.4, 5.4, [146.8, 220.0, 293.7], 0.035)
for i, t in enumerate([2.6, 3.35, 4.1, 4.85]):
    pencil(D + t, 0.3, 0.07, [1100, 1100, 400, 400][i]); pop(D + t + 0.32, 0.15, 420 + i * 40, [1130, 1130, 330, 330][i])
    chime(D + t + 0.36, [[880.0], [987.8], [1046.5], [1174.7]][i], 0.022)
swell(D + 7.35, 1.1, 0.08, 1200, 180)
warm(D + 8.1, 0.18, 52); chime(D + 8.12, [659.3, 987.8], 0.035, 0.1)
# C · night (14.6-19.6): the street lights switch on one by one, nearest first; the nearest blooms into the page
N = 14.6
swell(N, 1.0, 0.06, 90, 400)
for i in range(5):
    S.place(take("tap", 1400), t=N + 0.6 + i * 0.28, gain=0.07 - i * 0.008, pan=pan_of(380 + i * 80), send=0.5)
    chime(N + 0.62 + i * 0.28, [[587.3], [659.3], [740.0], [880.0], [987.8]][i], 0.026 - i * 0.003)
pad(N + 0.5, 4.2, [146.8, 220.0, 329.6], 0.04)
chime(N + 1.2, [1174.7], 0.025)
swell(N + 3.95, 1.0, 0.15, 160, 2600, 380, 960)
# D · study (19.6-29.6): the hostels, two bars rise as the kilograms count, the total, the plastic share fills, the sheet comes back
S0 = 19.6
chime(S0 + 0.4, [880.0, 1108.7], 0.025, 0.07); pencil(S0 + 0.6, 0.55, 0.08, 1300)
pop(S0 + 0.88, 0.13, 380, 1150); pop(S0 + 1.03, 0.13, 420, 1530)
rise(S0 + 1.5, 0.8, 196, 262, 0.022); warm(S0 + 2.3, 0.12, 62)
rise(S0 + 1.75, 1.6, 196, 392, 0.026); warm(S0 + 3.35, 0.2, 52)
chime(S0 + 3.25, [784.0, 987.8], 0.03, 0.06)
warm(S0 + 5.25, 0.22, 49); chime(S0 + 5.28, [587.3, 880.0, 1174.7], 0.035, 0.05)
swell(S0 + 7.0, 1.1, 0.07, 150, 900, 1150, 1530)
pop(S0 + 7.75, 0.12, 460, 1260); pop(S0 + 7.87, 0.12, 520, 1640); chime(S0 + 7.3, [1046.5, 1318.5], 0.03, 0.07)
swell(S0 + 9.3, 0.8, 0.12, 1500, 150)
# E · sign-off (29.6-36.4): the question, the title block draws, the address is typed, the stamp lands
E = 29.6
pad(E, 6.8, [146.8, 220.0, 293.7], 0.04)
chime(E + 0.3, [880.0], 0.025)
pencil(E + 0.5, 0.6, 0.1, 960); pencil(E + 0.75, 0.5, 0.08, 700)
chime(E + 1.25, [587.3, 880.0], 0.03, 0.08)
keys(E + 2.05, 41, 0.03, 0.065, 560, 18)
warm(E + 3.97, 0.34, 46); S.place(take("tap", 1600), t=E + 3.96, gain=0.22, pan=pan_of(1300), send=0.35); pop(E + 3.98, 0.16, 240, 1300)
chime(E + 4.15, [587.3, 740.0, 880.0, 1174.7], 0.035, 0.06)
S.write(OUT)
# master: soft and warm, nothing bright pokes out
y, sr = sf.read(OUT, always_2d=True)
m = Pedalboard([LowShelfFilter(cutoff_frequency_hz=140, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=5500, gain_db=-5.0), LowpassFilter(11000),
                Compressor(threshold_db=-24, ratio=2.0, attack_ms=25, release_ms=250), Gain(2.0)])(y.T.astype(np.float32), sr).T
m = m / (np.abs(m).max() + 1e-9) * 10 ** (-8 / 20)
sf.write(OUT, m, sr, subtype="PCM_24"); print("mastered", OUT)
