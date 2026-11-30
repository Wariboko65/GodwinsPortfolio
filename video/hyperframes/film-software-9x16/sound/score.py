"""Buttery sound design for the software film (no music).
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
S = Score(dur=40.4)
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

# A · terminal (0-5.5): the window opens, two commands are typed, the answer becomes the title
swell(0.0, 1.2, 0.06, 120, 500)
pop(0.12, 0.1, 300, 960); swell(0.1, 0.5, 0.05, 300, 1200)
keys(0.7, 6, 0.07, 0.11, 700, 20); S.place(take("key", 2400), t=1.2, gain=0.1, send=0.25)
keys(1.85, 13, 0.055, 0.1, 700, 16); S.place(take("key", 2400), t=2.62, gain=0.1, send=0.25)
pop(2.8, 0.08, 520, 900); pop(2.92, 0.08, 560, 1000)
warm(3.55, 0.2, 55); swell(3.4, 0.6, 0.08, 300, 1800); chime(3.6, [1174.7, 1568.0], 0.035, 0.12)
swell(5.0, 0.5, 0.07, 1600, 300)
# B · wall (5.5-10.5): the browser windows pop open from the centre outward, the wall drifts, it tips away
W = 5.5
warm(W, 0.16, 58); swell(W, 1.6, 0.07, 160, 1200)
for i in range(10): pop(W + 0.12 + i * 0.12, 0.07 + 0.006 * (i % 3), 420 + (i * 53) % 260, 500 + (i * 197) % 920)
chime(W + 1.15, [1318.5, 1760.0], 0.03, 0.08)
swell(W + 1.5, 2.8, 0.04, 250, 800, 600, 1300)
pad(W + 1.2, 3.6, [220.0, 329.6, 440.0], 0.035)
swell(W + 4.3, 0.7, 0.09, 1400, 200)
# C · request (10.5-18.5): JOPAD appears, the booking leaves the browser and lands at each service, the log fills
R = 10.5
chime(R + 0.3, [1174.7, 1568.0], 0.03, 0.06)
for i in range(5): pop(R + 0.62 + i * 0.09, 0.1, 400 + i * 40, 260 + i * 350)
S.place(take("tap", 1800), t=R + 1.62, gain=0.11, pan=pan_of(260), send=0.3); chime(R + 1.68, [987.8], 0.03)
X = [260, 610, 960, 1310, 1660]
for i in range(4):
    t = R + 2.05 + i * 1.05
    S.place(air(0.6, 300, 1500, 1.1, 0.6), t=t, gain=0.06, pan=pan_of(X[i]), pan_to=pan_of(X[i + 1]), send=0.4)
    chime(t + 0.56, [[1046.5], [1174.7], [1318.5], [1568.0]][i], 0.035); pop(t + 0.58, 0.1, 480 + i * 40, X[i + 1])
warm(R + 5.8, 0.18, 60); chime(R + 5.85, [1318.5, 1760.0, 2093.0], 0.03, 0.06)
swell(R + 7.2, 0.6, 0.08, 1500, 250)
# D · Jason (16.1-25.6): the paper world, the page rises, progress fills, Donate -> the modal -> unlocked, Share -> one tap
J = 18.5
swell(J, 0.8, 0.12, 200, 1300); warm(J + 0.1, 0.14, 70)
swell(J + 0.35, 0.8, 0.05, 150, 700, 1300, 1300)
chime(J + 0.62, [987.8, 1318.5], 0.03, 0.06)
rise(J + 1.2, 1.3, 330, 523, 0.025)                                # the progress bar
S.place(take("tap", 1800), t=J + 3.1, gain=0.12, pan=pan_of(1160), send=0.3); pop(J + 3.12, 0.12, 400, 1160)
pop(J + 3.28, 0.18, 300, 1300); swell(J + 3.22, 0.45, 0.04, 400, 1200)     # the modal
S.place(take("tap", 1800), t=J + 4.4, gain=0.12, pan=pan_of(1485), send=0.3)
chime(J + 4.5, [1046.5, 1568.0], 0.045, 0.08)                     # unlocked
for i in range(3): pop(J + 5.15 + i * 0.12, 0.1, 500 + i * 70, 1300)
S.place(take("tap", 1800), t=J + 6.15, gain=0.12, pan=pan_of(1520), send=0.3)
for i in range(3): pop(J + 6.3 + i * 0.08, 0.14, 460 + i * 80, 1100 + i * 240)
S.place(take("tap", 1800), t=J + 7.15, gain=0.12, pan=pan_of(1100), send=0.3)
chime(J + 7.32, [1318.5, 1760.0], 0.045, 0.07)                     # the message is ready
swell(J + 8.5, 1.0, 0.07, 300, 900); swell(J + 8.85, 0.7, 0.12, 1400, 160)  # the dark comes up
# E · stack (25.6-30): the layers build from the bottom up, the title, they fold away
K = 28.0
for i in range(5): warm(K + 0.2 + i * 0.22, 0.1, 58 + i * 6); pop(K + 0.22 + i * 0.22, 0.12, 340 + i * 50, 960)
chime(K + 1.25, [880.0, 1108.7, 1318.5], 0.035, 0.05)
swell(K + 3.6, 0.7, 0.08, 900, 200)
# F · deploy (33.4-40.9): git push is typed, the build bar runs, it ships, the live page opens beside it
E = 32.4
pad(E, 7.5, [196.0, 293.7, 392.0], 0.04)
pop(E + 0.12, 0.1, 300, 600)
keys(E + 0.55, 8, 0.065, 0.1, 500, 18); S.place(take("key", 2400), t=E + 1.1, gain=0.1, send=0.25)
rise(E + 1.25, 1.0, 330, 523, 0.022)
chime(E + 2.3, [1046.5], 0.03); chime(E + 2.5, [1318.5], 0.03); chime(E + 2.76, [1568.0, 2093.0], 0.035, 0.06)
swell(E + 2.95, 0.8, 0.12, 200, 2000, 600, 1350)
warm(E + 3.55, 0.28, 52); chime(E + 3.58, [784.0, 987.8, 1174.7, 1568.0], 0.045, 0.05)
pop(E + 4.3, 0.14, 520, 1100)
S.write(OUT)
# master: soft and warm, nothing bright pokes out
y, sr = sf.read(OUT, always_2d=True)
m = Pedalboard([LowShelfFilter(cutoff_frequency_hz=140, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=5500, gain_db=-5.0), LowpassFilter(11000),
                Compressor(threshold_db=-24, ratio=2.0, attack_ms=25, release_ms=250), Gain(2.0)])(y.T.astype(np.float32), sr).T
m = m / (np.abs(m).max() + 1e-9) * 10 ** (-8 / 20)
sf.write(OUT, m, sr, subtype="PCM_24"); print("mastered", OUT)
