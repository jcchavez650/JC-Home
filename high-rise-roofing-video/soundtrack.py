"""Synthesizes assets/soundtrack.wav (promo) or, with --ad, assets/soundtrack-ad.wav (15s ad),
timed to the hits in index.html.
Everything is generated from scratch (no samples), so it is royalty-free.
Requires numpy + scipy."""
import numpy as np
from scipy.signal import butter, sosfilt
import wave, os

SR, DUR = 44100, 32.0
N = int(SR * 64)  # buffer long enough for every cut; each is trimmed on export
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[:N - i] * gain
    L[i:i + len(sig)] += sig * (1 - pan) ** .5 * 1.0
    R[i:i + len(sig)] += sig * (1 + pan) ** .5 * 1.0


def env(n, a, d):  # attack / exponential decay
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-t / d)


def kick(g=1.0):
    n = int(.5 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .16) * g


def snare():
    n = int(.3 * SR); t = np.arange(n) / SR
    nz = filt(rng.standard_normal(n), 'bandpass', [1200, 7000]) * env(n, .001, .07)
    tone = np.sin(2 * np.pi * 190 * t) * env(n, .001, .05)
    return nz * .9 + tone * .5


def hat(open_=False):
    n = int(.25 * SR)
    return filt(rng.standard_normal(n), 'highpass', 8000) * env(n, .001, .09 if open_ else .025) * .35


def boom(size=1.0):  # cinematic impact
    n = int(3 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(32 + 60 * np.exp(-t * 6)) / SR) * env(n, .003, .9 * size)
    crack = filt(rng.standard_normal(n), 'lowpass', 3000) * env(n, .001, .25 * size)
    return (sub * 1.1 + crack * .7) * size


def thunder(d=3.0):
    n = int(d * SR)
    x = filt(rng.standard_normal(n), 'lowpass', 400, 4)
    rum = np.abs(filt(rng.standard_normal(n), 'lowpass', 6)) * 8
    return x * env(n, .02, d / 3) * (0.4 + rum) * 2.5


def whoosh(d=.6, up=True):
    n = int(d * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n); seg = 512
    for s in range(0, n, seg):  # sweeping band-pass
        p = s / n if up else 1 - s / n
        fc = 300 + 5000 * p ** 2
        out[s:s + seg] = filt(x[max(0, s - 2048):s + seg], 'bandpass', [fc * .6, fc * 1.6])[-len(x[s:s + seg]):]
    shape = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return out * shape * .8


def riser(d):
    n = int(d * SR); t = np.arange(n) / SR
    f = 120 * 2 ** (4 * t / d)
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .15
    nz = whoosh(d, True)
    return (filt(tone, 'lowpass', 2500) + nz) * (t / d) ** 2


def shimmer():
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) for f in (1760, 2637, 3520, 4186))
    return s * env(n, .01, .3) * .07


def pluck(freq, d=.45, g=.25):
    n = int(d * SR); t = np.arange(n) / SR
    saw = 2 * ((freq * t) % 1) - 1 + 2 * ((freq * 1.007 * t) % 1) - 1
    return filt(saw, 'lowpass', 900) * env(n, .003, .12) * g


def pad(freqs, d, g=.05):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(2 * ((f * k * t) % 1) - 1 for f in freqs for k in (1, 1.004, .996))
    x = filt(x, 'lowpass', 1400)
    fade = np.minimum(1, np.minimum(t / .4, (d - t) / .4))
    return x * fade * g


NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)

def promo():
    # ---------- Intro: storm ----------
    add(thunder(3.5), 0.0, .6)
    add(thunder(2.5), 0.3, 1.0, -.3)
    add(thunder(2.5), 1.25, 1.0, .3)
    add(thunder(2.0), 2.5, .7)
    for t in (0.55, 1.35): add(boom(.8), t, .9)
    add(pad([NOTE(45), NOTE(52)], 3.3, .05), 0)

    # ---------- Problems ----------
    for t in (3.4, 4.4, 5.4): add(boom(.7), t, .85); add(whoosh(.35, True), t - .3, .6)
    for i in range(int((6.5 - 3.4) / .5)):  # heartbeat kicks
        t = 3.4 + i * .5
        add(kick(.8), t); add(kick(.45), t + .18)
    add(pad([NOTE(45), NOTE(48), NOTE(52)], 4.4, .045), 3.2)
    add(riser(1.6), 6.55, .9)
    add(whoosh(.7, True), 7.45, 1.0)
    add(boom(.7), 8.15, .7)

    # ---------- Logo reveal ----------
    add(riser(1.0), 8.3, .5)
    add(boom(1.4), 9.3, 1.2)
    add(snare(), 9.3, .6)
    for t in (10.0, 12.6): add(shimmer(), t, 1.0)
    add(whoosh(.5), 9.75, .5); add(whoosh(.9, False), 10.6, .35)

    # ---------- Main groove: 120 bpm from 9.3 to ~31 ----------
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]  # Am F C G
    bass = [45, 41, 36, 43]
    beat0, spb = 9.3, .5
    t = beat0; b = 0
    while t < 31.0:
        bar = (b // 4) % 4
        if t >= 10.3:  # let the logo breathe one bar, then drums
            add(kick(), t)
            if b % 2 == 1: add(snare(), t, .7)
            add(hat(), t + spb / 2, 1.0, .3)
            if b % 4 == 3: add(hat(True), t + spb * .75, .8, -.3)
        for k in (0, .75):  # bass on 1 and the "a"
            add(pluck(NOTE(bass[bar]), .35, .5), t + k * spb / 1.5 if k else t)
        if b % 4 == 0:
            add(pad([NOTE(m) for m in prog[bar]], 2.05, .04), t)
            if t > 14: add(pluck(NOTE(prog[bar][2] + 12), .6, .12), t, 1.0, .4)
        t += spb; b += 1

    # ---------- Services / why / CTA accents ----------
    add(whoosh(.5), 14.1, .7)
    for i in range(4): add(whoosh(.35), 14.45 + i * .32, .45, -.5 + i * .33)
    for i in range(4): add(shimmer(), 16.4 + i * 1.05, .5)
    add(whoosh(.6, False), 21.5, .8)
    for t in (22.3, 23.1, 23.9): add(boom(.45), t, .6); add(pluck(NOTE(81), .3, .2), t + .15)
    add(whoosh(.6), 25.7, .7)
    add(boom(1.2), 26.3, 1.1)
    add(boom(.9), 27.25, .9); add(shimmer(), 27.4, 1.2)
    add(riser(1.2), 30.0, .4)
    add(boom(1.3), 31.0, .9)



def ad():
    add(thunder(2.5), 0.0, 1.0)
    add(thunder(2.0), 1.05, .9, .3)
    for t, g in ((0.1, .9), (0.6, .7), (1.1, 1.0)): add(boom(.8), t, g)
    add(pad([NOTE(45), NOTE(52)], 2.9, .05), 0)
    add(kick(.6), 1.65); add(kick(.35), 1.83)
    add(riser(1.0), 1.85, .8)
    add(whoosh(.6, True), 2.25, 1.0)
    add(riser(.7), 2.85, .5)
    add(boom(1.4), 3.5, 1.2); add(snare(), 3.5, .6)
    add(shimmer(), 4.3, 1.0); add(whoosh(.5), 3.8, .5)
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    bass = [45, 41, 36, 43]
    t, b = 3.5, 0
    while t < 14.6:
        bar = (b // 4) % 4
        if t >= 4.0:
            add(kick(), t)
            if b % 2 == 1: add(snare(), t, .7)
            add(hat(), t + .25, 1.0, .3)
            if b % 4 == 3: add(hat(True), t + .375, .8, -.3)
        add(pluck(NOTE(bass[bar]), .35, .5), t)
        add(pluck(NOTE(bass[bar]), .35, .4), t + .25)
        if b % 4 == 0:
            add(pad([NOTE(m) for m in prog[bar]], 2.05, .04), t)
            add(pluck(NOTE(prog[bar][2] + 12), .6, .12), t, 1.0, .4)
        t += .5; b += 1
    add(whoosh(.4), 5.7, .6)
    for i in range(4): add(whoosh(.35), 6.25 + i * .3, .5, -.5 + i * .33)
    for i in range(4): add(shimmer(), 7.6 + i * .45, .5)
    add(whoosh(.5, False), 9.55, .8)
    add(boom(1.2), 10.1, 1.1)
    add(boom(.8), 10.75, .8); add(boom(.9), 11.0, .9); add(shimmer(), 11.1, 1.2)
    add(pluck(NOTE(81), .3, .25), 11.6); add(pluck(NOTE(88), .4, .25), 11.75)
    add(boom(1.1), 14.2, .7)


def dtmf(ch, d=.09):
    rows = {'1': 697, '2': 697, '3': 697, '4': 770, '5': 770, '6': 770, '7': 852, '8': 852, '9': 852, '0': 941}
    cols = {'1': 1209, '2': 1336, '3': 1477, '4': 1209, '5': 1336, '6': 1477, '7': 1209, '8': 1336, '9': 1477, '0': 1336}
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * rows[ch] * t) + np.sin(2 * np.pi * cols[ch] * t)) * env(n, .003, .2) * .12


def plink():
    n = int(.25 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(1500 - 700 * t / .25) / SR) * env(n, .001, .04) * .35


def clank():
    n = int(.8 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((523, .3), (1371, .25), (2210, .15), (3150, .1))) * env(n, .001, .12) * .8


def tap():
    n = int(.12 * SR)
    return filt(rng.standard_normal(n), 'bandpass', [1500, 5000]) * env(n, .001, .012) * .9 + kick(.25)[:n]


def story(phone='4085006871'):
    # rain ambience (0 – 11), quieter on the phone close-up
    n = int(11.2 * SR); rain_ = filt(rng.standard_normal(n), 'bandpass', [600, 9000]) * .09
    shape = np.ones(n); i6 = int(6 * SR); shape[i6:] = .45; shape[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))
    add(rain_ * shape, 0)
    add(thunder(2.2), 1.6, .7, -.4); add(thunder(1.8), 4.1, .6, -.4)
    for k in range(9): add(plink(), .35 + k * .62 + .42, .9, .25)
    add(pad([NOTE(45), NOTE(51)], 6.2, .035), 0)          # uneasy tritone pad
    add(boom(.6), 2.3, .7); add(pluck(NOTE(70), .5, .25), 2.3); add(pluck(NOTE(76), .5, .2), 2.3)
    # phone: dial tones, ring, connect
    for i, ch in enumerate(PHONE_FMT):
        if ch.isdigit(): add(dtmf(ch), 6.5 + i * .11, 1.0)
    for r0 in (8.3,):
        nn = int(.8 * SR); tt = np.arange(nn) / SR
        add((np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * .08 * np.minimum(1, (.8 - tt) / .05), r0)
    add(tap(), 9.1, .6)
    add(pluck(NOTE(76), .3, .2), 9.75); add(pluck(NOTE(81), .4, .2), 9.9)
    add(whoosh(.7, True), 10.55, 1.0)
    # drive
    add(boom(1.2), 11.35, 1.1)
    nn = int(4.8 * SR); tt = np.arange(nn) / SR
    eng = filt(np.sign(np.sin(2 * np.pi * np.cumsum(55 + 8 * np.sin(tt * 3)) / SR)), 'lowpass', 300) * .1
    add(eng * np.minimum(1, np.minimum(tt / .3, (4.8 - tt) / .4)), 11.1)
    add(whoosh(.5), 12.0, .6, .5); add(whoosh(.5), 14.2, .5, -.5); add(whoosh(.6), 15.7, .9)
    # arrival: brakes, thud, ladder
    nn = int(.85 * SR); tt = np.arange(nn) / SR
    add(filt(rng.standard_normal(nn), 'bandpass', [2500, 4500]) * np.sin(np.pi * tt / .85) * .25, 16.0)
    add(boom(.5), 16.85, .6)
    add(tap(), 17.25, .5)                                  # door
    for k in range(4): add(tap(), 17.35 + k * .22, .25)   # footsteps
    add(clank(), 18.75, 1.0)
    for k in range(5): add(clank(), 19.0 + k * .2, .25)
    # repair process
    add(shimmer(), 20.1, .6)
    add(boom(.5), 21.55, .6); add(pluck(NOTE(84), .3, .25), 21.6)
    for k in range(9): add(whoosh(.3), 22.5 + k * .14, .35, (-1) ** k * .4)
    add(boom(.4), 25.45, .7)
    for k in range(8): add(tap(), 25.5 + k * .05, .6)
    add(whoosh(1.0, False), 25.95, .5)
    for k in range(9): add(tap(), 27.35 + k * .2 + .3, 1.0)
    add(shimmer(), 30.05, 1.0)
    add(boom(1.1), 30.5, 1.0)
    add(whoosh(.5), 32.2, .7)
    add(pluck(NOTE(79), .4, .25), 33.1); add(pluck(NOTE(84), .5, .25), 33.8); add(shimmer(), 33.2, .6)
    # logo + CTA (promo timings shifted)
    add(whoosh(.7, True), 36.0, .7)
    add(riser(.9), 36.7, .5); add(boom(1.4), 37.7, 1.2); add(snare(), 37.7, .6); add(shimmer(), 38.4, 1.0)
    add(whoosh(.5), 40.3, .6)
    add(boom(1.2), 40.6, 1.1); add(boom(.9), 41.55, .9); add(shimmer(), 41.7, 1.2)
    add(boom(1.3), 45.3, .8)
    # groove 11.35 – 45.5
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    bass = [45, 41, 36, 43]
    t, b = 11.35, 0
    while t < 45.5:
        bar = (b // 4) % 4
        quiet = 32.5 < t < 36.5
        add(kick(.7 if quiet else 1.0), t)
        if b % 2 == 1: add(snare(), t, .45 if quiet else .65)
        add(hat(), t + .25, .8, .3)
        add(pluck(NOTE(bass[bar]), .35, .45), t); add(pluck(NOTE(bass[bar]), .35, .35), t + .375)
        if b % 4 == 0:
            add(pad([NOTE(m) for m in prog[bar]], 2.05, .035), t)
            add(pluck(NOTE(prog[bar][2] + 12), .6, .1), t, 1.0, .4)
        t += .5; b += 1


def game():
    story()
    add(boom(1.0), 0.2, .8); add(whoosh(.5, True), 0.0, .6)
    for t0 in (9.1, 16.9, 22.4, 24.8, 27.2, 30.0, 32.3):      # XP chimes
        for i, m in enumerate((76, 81, 88)): add(pluck(NOTE(m), .35, .22), t0 + i * .06, 1.0, .5)
        add(shimmer(), t0, .5)
    for i, m in enumerate((69, 73, 76, 81)):                   # job complete fanfare
        add(pluck(NOTE(m), .7, .3), 34.3 + i * .09); add(pluck(NOTE(m + 12), .7, .15), 34.3 + i * .09)
    add(boom(1.0), 34.3, .8); add(shimmer(), 34.4, 1.2)
    add(pad([NOTE(57), NOTE(61), NOTE(64), NOTE(69)], 1.8, .05), 34.3)


def real3d():
    n = int(12.4 * SR); rain_ = filt(rng.standard_normal(n), 'bandpass', [500, 9000]) * .11
    rain_[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); add(rain_, 0)
    for t0 in (1.15, 4.5, 9.3): add(thunder(2.6), t0, 1.0, -.3)
    add(pad([NOTE(45), NOTE(52)], 12.2, .04), 0)
    add(boom(.8), 1.0, .8); add(boom(.9), 3.3, .9)
    for k in range(9): add(plink(), 6.6 + k * .55, .6, .3)
    nn = int(.8 * SR); tt = np.arange(nn) / SR                 # phone ring
    for r0 in (8.2, 9.9):
        add((np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * .07 * np.minimum(1, (.8 - tt) / .05), r0)
    add(riser(1.4), 10.6, .7)
    for t0 in (12.0, 19.0, 33.0): add(whoosh(.6, True), t0 - .3, .9)
    nn = int(5.8 * SR); tt = np.arange(nn) / SR                # van engine approaching
    eng = filt(np.sign(np.sin(2 * np.pi * np.cumsum(50 + 10 * np.sin(tt * 2.5)) / SR)), 'lowpass', 320) * .12
    add(eng * np.minimum(1, np.minimum(tt / 1.5, (5.8 - tt) / .5)), 12.0)
    nn = int(.7 * SR); tt = np.arange(nn) / SR
    add(filt(rng.standard_normal(nn), 'bandpass', [2500, 4500]) * np.sin(np.pi * tt / .7) * .18, 16.9)
    add(boom(1.1), 13.0, 1.0)
    add(clank(), 19.1, .5)
    add(boom(.5), 19.4, .5); add(shimmer(), 19.5, .6)
    for k in range(20): add(whoosh(.3), 21.6 + k * .1, .25, (-1) ** k * .4)
    add(boom(.45), 24.9, .7); add(whoosh(1.2, False), 25.2, .5)
    for k in range(24): add(tap(), 27.0 + k * .14 + .35, 1.0, ((k % 4) - 1.5) * .2)
    add(boom(1.1), 31.2, 1.0); add(shimmer(), 31.3, .8)
    add(shimmer(), 34.0, 1.0); add(boom(.6), 34.0, .6)
    add(riser(.9), 38.3, .5); add(boom(1.4), 39.2, 1.2); add(snare(), 39.2, .6); add(shimmer(), 39.9, 1.0)
    add(whoosh(.5), 41.8, .6); add(boom(1.2), 42.1, 1.1); add(boom(.9), 43.05, .9); add(shimmer(), 43.2, 1.2)
    add(boom(1.3), 46.8, .8)
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    bass = [45, 41, 36, 43]
    t, b = 13.0, 0
    while t < 47.0:
        bar = (b // 4) % 4
        soft = 33 < t < 38
        add(kick(.6 if soft else .95), t)
        if b % 2 == 1: add(snare(), t, .4 if soft else .6)
        add(hat(), t + .25, .7, .3)
        add(pluck(NOTE(bass[bar]), .35, .45), t); add(pluck(NOTE(bass[bar]), .35, .32), t + .375)
        if b % 4 == 0:
            add(pad([NOTE(m) for m in prog[bar]], 2.05, .04), t)
            add(pluck(NOTE(prog[bar][2] + 12), .6, .1), t, 1.0, .4)
        t += .5; b += 1


def veo():
    # timeline: 0 leak · 8 discovery · 16.9 call · 25.3 van & arrival · 36.3 repair · 45.9 handshake · 54.4 end card
    add(pad([NOTE(45), NOTE(51)], 17, .04), 0)
    add(boom(.8), .6, .8); add(boom(1.0), 1.3, 1.0)
    for k in range(5): add(plink(), 3.6 + k * 1.0, .5, .2)
    for i in range(int((16.9 - 8.2) / .9)):                    # heartbeat as he discovers the leak
        t = 8.2 + i * .9; add(kick(.55), t); add(kick(.3), t + .2)
    add(whoosh(.5), 16.6, .6)
    add(pad([NOTE(45), NOTE(48), NOTE(52)], 8.4, .035), 16.9)
    add(pluck(NOTE(76), .3, .2), 17.5); add(pluck(NOTE(81), .4, .2), 17.65); add(shimmer(), 17.6, .6)
    add(riser(1.4), 24.0, .7); add(whoosh(.6), 25.0, .9)
    add(boom(1.2), 25.6, 1.1); add(boom(.8), 25.9, .8)
    add(whoosh(.5), 36.0, .6); add(shimmer(), 36.5, .5)
    add(boom(1.0), 43.9, .9); add(shimmer(), 44.0, .8)
    add(whoosh(.5), 45.6, .6); add(shimmer(), 46.6, .9); add(boom(.6), 46.6, .5)
    add(whoosh(.6, True), 53.8, .9)
    add(boom(1.2), 54.5, 1.1); add(boom(.8), 55.15, .8); add(boom(.9), 55.4, .9); add(shimmer(), 55.5, 1.2)
    add(pluck(NOTE(81), .3, .25), 56.0); add(pluck(NOTE(88), .4, .25), 56.15)
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    bass = [45, 41, 36, 43]
    t, b = 25.6, 0
    while t < 59.0:
        bar = (b // 4) % 4
        soft = 36.3 < t < 45.9                                  # let the nail gun be heard
        add(kick(.55 if soft else 1.0), t)
        if b % 2 == 1: add(snare(), t, .35 if soft else .65)
        add(hat(), t + .25, .6 if soft else .9, .3)
        if b % 4 == 3 and not soft: add(hat(True), t + .375, .7, -.3)
        add(pluck(NOTE(bass[bar]), .35, .45), t); add(pluck(NOTE(bass[bar]), .35, .35), t + .375)
        if b % 4 == 0:
            add(pad([NOTE(m) for m in prog[bar]], 2.05, .04), t)
            add(pluck(NOTE(prog[bar][2] + 12), .6, .12), t, 1.0, .4)
        t += .5; b += 1


def master(dur, name):
    n = int(dur * SR)
    mix = np.stack([L[:n], R[:n]], 1)
    fade = np.ones(n); fo = int(1.0 * SR); fade[-fo:] = np.linspace(1, 0, fo)
    mix *= fade[:, None]
    mix = np.tanh(mix * 1.1)  # soft-clip "glue"
    mix /= np.abs(mix).max() / .9
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', name)
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype('<i2').tobytes())
    print('wrote', out)


if __name__ == '__main__':
    import sys
    if '--veo' in sys.argv:
        veo(); master(59.4, 'soundtrack-veo-music.wav')
    elif '--real' in sys.argv:
        real3d(); master(47.8, 'soundtrack-3d.wav')
    elif '--game' in sys.argv:
        game(); master(46.3, 'soundtrack-game.wav')
    elif '--story' in sys.argv:
        story(); master(46.3, 'soundtrack-story.wav')
    elif '--ad' in sys.argv:
        ad(); master(15.0, 'soundtrack-ad.wav')
    else:
        promo(); master(DUR, 'soundtrack.wav')
