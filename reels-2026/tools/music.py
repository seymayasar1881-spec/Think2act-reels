"""Synthesise the soundtrack: 160 BPM electronic bed + accents on every cut
+ 50 ms ticks on number hits. Usage: python3 music.py timeline.json out.wav"""
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
tl = json.load(open(sys.argv[1]))
FPS, BPM = tl['fps'], tl['bpm']
DUR = tl['frames'] / FPS
N = int(DUR * SR)
BEAT = 60 / BPM
S16 = BEAT / 4
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)


def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)


def add(sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * gain * (1 - max(0, pan))
    R[i:i + len(sig)] += sig * gain * (1 + min(0, pan))


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)


def saw(freq, n, detune=0.0):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for dt in (-detune, 0, detune):
        ph = (t * freq * (1 + dt)) % 1
        out += 2 * ph - 1
    return out / 3


# --- drums -------------------------------------------------------------
def kick():
    n = int(0.32 * SR); t = np.arange(n) / SR
    f = 45 + 95 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.16) + 0.25 * np.sin(ph * 2) * np.exp(-t / 0.02)

def clap():
    n = int(0.22 * SR)
    x = bp(rng.standard_normal(n), 900, 4500)
    e = np.zeros(n)
    for o in (0, 0.009, 0.018):
        i = int(o * SR); e[i:] += np.exp(-np.arange(n - i) / SR / (0.012 if o < 0.018 else 0.09))
    return x * e * 0.8

def hat(open_=False):
    n = int((0.12 if open_ else 0.035) * SR)
    return hp(rng.standard_normal(n), 7000) * env(n, 0.0005, 0.05 if open_ else 0.012)

K, C = kick(), clap()
nbeats = int(DUR / BEAT) + 1
sidechain = np.ones(N)
for b in range(nbeats):
    t = b * BEAT
    add(K, t, 0.95)
    i = int(t * SR); n = min(int(0.22 * SR), N - i)
    if n > 0: sidechain[i:i + n] = np.minimum(sidechain[i:i + n], 0.35 + 0.65 * (np.arange(n) / n) ** 0.7)
    if b % 4 in (1, 3): add(C, t, 0.55)
for s in range(int(DUR / S16) + 1):
    t = s * S16
    vel = [0.25, 0.12, 0.45, 0.14][s % 4]
    add(hat(open_=(s % 8 == 6)), t, vel, pan=0.25 if s % 2 else -0.15)

# --- harmony: Am - F - C - G, one chord per bar ---------------------------
CHORDS = [(110.0, [220.0, 261.63, 329.63]), (87.31, [174.61, 220.0, 261.63]),
          (130.81, [261.63, 329.63, 392.0]), (98.0, [196.0, 246.94, 293.66])]
bass = np.zeros(N); stab = np.zeros(N); arp = np.zeros(N)
bar = 4 * BEAT
for bi in range(int(DUR / bar) + 1):
    root, tri = CHORDS[bi % 4]
    for e8 in range(8):
        t = bi * bar + e8 * BEAT / 2
        i = int(t * SR); n = min(int(BEAT / 2 * SR), N - i)
        if n <= 0: continue
        f = root * (2 if e8 % 4 == 3 else 1)
        bass[i:i + n] += saw(f, n, 0.004) * env(n, 0.003, 0.12)
        if e8 % 2 == 1:  # off-beat chord stabs
            m = min(int(0.16 * SR), N - i)
            stab[i:i + m] += sum(saw(x, m, 0.006) for x in tri) / 3 * env(m, 0.002, 0.07)
    for s in range(16):
        t = bi * bar + s * S16
        i = int(t * SR); n = min(int(S16 * SR), N - i)
        if n <= 0: continue
        f = tri[[0, 1, 2, 1][s % 4]] * 2 * (2 if s % 8 == 7 else 1)
        tt = np.arange(n) / SR
        arp[i:i + n] += (np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt)) * env(n, 0.001, 0.045)

bass = lp(bass, 380) * sidechain
stab = lp(stab, 2400) * sidechain
arp = lp(arp, 3500)
# arp enters after the intro, grows toward the end
arp_gain = np.clip((np.arange(N) / SR - 6.0) / 8.0, 0, 1) * 0.22
L += bass * 0.55 + stab * 0.28 + arp * arp_gain * 0.8
R += bass * 0.55 + stab * 0.28 * 0.9 + arp * arp_gain

# --- cut accents ---------------------------------------------------------
def boom():
    n = int(0.45 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (52 + 30 * np.exp(-t / 0.05)) * t) * np.exp(-t / 0.2)

def crash():
    n = int(0.5 * SR)
    return hp(rng.standard_normal(n), 3500) * env(n, 0.001, 0.14)

def riser(length):
    n = int(length * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n)
    seg = n // 16
    for k in range(16):  # stepped sweep upward
        a, b = k * seg, (k + 1) * seg if k < 15 else n
        f = 400 * (2 ** (k / 3.2))
        out[a:b] = bp(x[a:b], f, min(f * 2.2, 20000))
    return out * (t / length) ** 2

BOOM, CRASH = boom(), crash()
for b in tl['beats']:
    t = b['t0']
    if t > 0:
        add(BOOM, t, 0.55)
        add(CRASH, t, 0.22 if b['section'] else 0.1)
    if b['section'] and t > 0.6:
        add(riser(0.55), t - 0.55, 0.16)

# --- number hits: 50 ms tick ---------------------------------------------
def tick():
    n = int(0.05 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1850 * t) * 0.7 + hp(rng.standard_normal(n), 5000) * 0.5) * np.exp(-t / 0.012)

T = tick()
for b in tl['beats']:
    for h in b['hits']:
        add(T, h, 0.5)

# --- master --------------------------------------------------------------
mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.1)
fade = int(0.06 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.abs(mix).max() / 0.89
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print('wrote', sys.argv[2], '%.2fs' % (N / SR))
