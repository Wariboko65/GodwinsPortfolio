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
S = Score(dur=38.4)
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

# A · hi (0-4.8): the room opens, the message is typed and sent, the line lands, "software" is underlined, the full stop opens
swell(0.0, 1.4, 0.08, 120, 600)
keys(0.18, 14, 0.075, 0.12, 640, 26)
chime(1.45, [1318.5, 1760.0], 0.045, 0.07); pop(1.6, 0.2, 520, 1250)
swell(2.15, 0.5, 0.05, 300, 1400)
swell(2.82, 0.5, 0.05, 600, 2200, 700, 1000); chime(3.05, [1174.7, 1568.0], 0.03, 0.06)
swell(3.95, 0.85, 0.16, 160, 2200, 1100, 960)                      # the iris opens on the dark
# B · wave (4.8-8.1): a breathing pad under the line, the title, the line flattens and brightens
W = 4.8
warm(W, 0.2, 55); pad(W, 3.4, [220.0, 329.6, 440.0], 0.045)
chime(W + 0.38, [1568.0], 0.035); swell(W + 0.7, 0.8, 0.04, 2000, 5000)
swell(W + 2.45, 0.9, 0.12, 200, 2400)
# C · screen (8.1-16.1): it opens wide, the work glides past, it recedes, the JOPAD cards rise, everything lifts away
C = 8.1
warm(C, 0.22, 58); swell(C, 0.8, 0.14, 180, 1600)
swell(C + 0.35, 4.6, 0.05, 250, 900, 1500, 400)
chime(C + 0.9, [1318.5], 0.03)
swell(C + 4.75, 0.7, 0.1, 1500, 300)
for i in range(4): pop(C + 5.1 + i * 0.14, 0.16, 420 + i * 60, 900 + i * 220)
chime(C + 5.4, [1174.7, 1568.0], 0.035, 0.05)
swell(C + 7.1, 0.7, 0.1, 250, 1800, 1300, 900)                     # the cards lift away
# D · Jason (16.1-25.6): the paper world, the page rises, progress fills, Donate -> the modal -> unlocked, Share -> one tap
J = 16.1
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
K = 25.6
for i in range(5): warm(K + 0.2 + i * 0.22, 0.1, 58 + i * 6); pop(K + 0.22 + i * 0.22, 0.12, 340 + i * 50, 960)
chime(K + 1.25, [880.0, 1108.7, 1318.5], 0.035, 0.05)
swell(K + 3.6, 0.7, 0.08, 900, 200)
# F · end (30-37.8): two glows breathe; the question, the line, the link is typed and sent; the name lands
E = 30.0
pad(E, 7.8, [196.0, 293.7, 392.0], 0.04)
chime(E + 0.25, [1046.5], 0.03); warm(E + 1.75, 0.16, 64); chime(E + 1.8, [1318.5, 1568.0], 0.035, 0.06)
swell(E + 2.2, 0.8, 0.04, 2500, 5000)
swell(E + 3.0, 0.55, 0.06, 300, 1200)
keys(E + 3.35, 37, 0.036, 0.075, 600, 18)
chime(E + 4.75, [1318.5, 1760.0], 0.045, 0.07); pop(E + 4.8, 0.16, 520)
warm(E + 5.1, 0.28, 52); chime(E + 5.12, [784.0, 987.8, 1174.7, 1568.0], 0.045, 0.05)
S.write(OUT)
# master: soft and warm, nothing bright pokes out
y, sr = sf.read(OUT, always_2d=True)
m = Pedalboard([LowShelfFilter(cutoff_frequency_hz=140, gain_db=2.0), HighShelfFilter(cutoff_frequency_hz=5500, gain_db=-5.0), LowpassFilter(11000),
                Compressor(threshold_db=-24, ratio=2.0, attack_ms=25, release_ms=250), Gain(2.0)])(y.T.astype(np.float32), sr).T
m = m / (np.abs(m).max() + 1e-9) * 10 ** (-8 / 20)
sf.write(OUT, m, sr, subtype="PCM_24"); print("mastered", OUT)
