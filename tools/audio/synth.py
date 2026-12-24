"""Oopsularity's instrument cupboard: every sound is made here from maths, no samples.
Notes are mono float arrays at SR; Song mixes them onto a circular timeline so loops have no seam."""
import numpy as np
from functools import lru_cache
from numba import njit
from scipy.signal import butter, sosfilt, lfilter
from scipy.fft import rfft, irfft, next_fast_len

SR = 44100
PI2 = 2 * np.pi
rng = np.random.default_rng(7)


def hz(m): return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
def db(x): return 10 ** (x / 20)
def n_(sec): return max(1, int(round(sec * SR)))
def tt(sec): return np.arange(n_(sec)) / SR
def loop_len(sec): return round(sec * SR / 1152) * 1152 / SR     # whole mp3 frames, so both ends of a loop encode alike
def noise(sec): return rng.standard_normal(n_(sec))


def filt(x, lo=None, hi=None, order=2):
    """lo = highpass corner, hi = lowpass corner"""
    if lo and hi: s = butter(order, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos')
    elif lo: s = butter(order, lo, 'high', fs=SR, output='sos')
    else: s = butter(order, min(hi, SR * .49), 'low', fs=SR, output='sos')
    return sosfilt(s, x, axis=0)


def peak(x, f, gain_db, q=1.0):
    A = 10 ** (gain_db / 40); w = PI2 * f / SR; al = np.sin(w) / (2 * q); c = -2 * np.cos(w)
    b = np.array([1 + al * A, c, 1 - al * A]); a = np.array([1 + al / A, c, 1 - al / A])
    return lfilter(b / a[0], a / a[0], x, axis=0)


def fade(x, a=.002, r=.01):
    x = np.array(x, float); na, nr = min(n_(a), len(x)), min(n_(r), len(x))
    x[:na] = (x[:na].T * np.linspace(0, 1, na)).T
    x[-nr:] = (x[-nr:].T * np.linspace(1, 0, nr) ** 2).T
    return x


def adsr(dur, a, d, s, r):
    """length dur + r; exponential-ish segments"""
    N = n_(dur + r); t = np.arange(N) / SR
    e = np.where(t < a, 1 - np.exp(-4 * t / max(a, 1e-4)), 1.0) / (1 - np.exp(-4))
    e = np.minimum(e, 1) * np.where(t < a, 1, s + (1 - s) * np.exp(-np.maximum(t - a, 0) / max(d, 1e-4)))
    return e * np.where(t < dur, 1, np.exp(-5 * np.maximum(t - dur, 0) / r)) * np.clip((dur + r - t) / .004, 0, 1)


def mix(*parts):
    """mix((t0, sig), ...) or bare sigs at 0"""
    ps = [p if isinstance(p, tuple) else (0, p) for p in parts]
    N = max(int(t * SR) + len(s) for t, s in ps); o = np.zeros(N)
    for t, s in ps: i = int(t * SR); o[i:i + len(s)] += s
    return o


def modes(sec, freqs, amps, t60s, phase=None):
    t = tt(sec); o = np.zeros(len(t))
    for i, (f, a, d) in enumerate(zip(freqs, amps, t60s)):
        if f < SR * .45: o += a * np.sin(PI2 * f * t + (0 if phase is None else phase[i])) * np.exp(-6.9 * t / d)
    return o


# ------------------------------------------------------------------ strings that are plucked
@njit(cache=True)
def _ks(exc, N, D, g, b):
    di = int(D); fr = D - di
    if fr < .1: fr += 1; di -= 1
    c = (1 - fr) / (1 + fr)
    M = di + 2; buf = np.zeros(M); y = np.zeros(N); lp = 0.; ax = 0.; ay = 0.; p = 0
    for i in range(N):
        d = buf[(p - di) % M]
        lp = (1 - b) * d + b * lp
        a = c * lp + ax - c * ay; ax = lp; ay = a
        v = g * a + (exc[i] if i < len(exc) else 0.)
        buf[p] = v; y[i] = v; p = (p + 1) % M
    return y


BODY = {
    'violin': ([275, 460, 540, 1050, 2300], [.5, .5, .4, .35, .25], [.12, .09, .07, .04, .02]),
    'bass': ([62, 98, 190, 390, 800], [.15, .7, .6, .4, .2], [.2, .18, .12, .06, .03]),
    'uke': ([240, 410, 730, 1500], [.5, .5, .4, .3], [.1, .08, .05, .03]),
    'gtr': ([98, 205, 390, 640, 1150], [.35, .6, .5, .35, .25], [.16, .12, .08, .05, .03]),
}


@lru_cache(None)
def _body(kind):
    f, a, d = BODY[kind]; ir = modes(.25, f, a, d); ir /= np.sqrt((ir ** 2).sum()); return ir


def conv(x, ir):
    N = next_fast_len(len(x) + len(ir)); return irfft(rfft(x, N) * rfft(ir, N), N)[:len(x)]


@lru_cache(None)
def pluck(m, dur, vel=.8, t60=1.2, bright=.5, pick=.18, body=None, damp=.05, rr=0):
    """Karplus-Strong. bright 0..1. damp = release seconds after dur."""
    f = float(hz(m)); D = SR / f; b = .78 * (1 - bright) ** 1.3
    w = PI2 * f / SR
    pd = np.arctan2(b * np.sin(w), 1 - b * np.cos(w)) / w       # phase delay of loop filter
    mag = (1 - b) / np.sqrt(1 + b * b - 2 * b * np.cos(w))
    g = min(10 ** (-3 / (f * t60)) / mag, .99999 / max(mag, 1 - 1e-9) if b == 0 else 1.0)
    r = np.random.default_rng(int(m * 100) + rr * 7919)
    P = max(4, int(D)); e = r.standard_normal(P); e -= e.mean()
    e = lfilter([1], [1, -(.85 - .7 * vel * (.35 + .65 * bright))], e)
    e -= e.mean()
    k = max(1, int(pick * P)); e2 = np.zeros(P + k); e2[:P] += e; e2[k:] -= e
    e2 /= np.abs(e2).max() + 1e-9
    N = n_(min(dur + damp * 3, t60 * 1.4) + .02)
    y = _ks(e2, N, D - pd, g, b)
    t = np.arange(N) / SR
    y *= np.where(t < dur, 1, np.exp(-(t - dur) / damp))
    if body: y = .55 * y + .8 * conv(y, _body(body))
    y = filt(y, 25 if m < 45 else 90)
    return fade(y / (np.abs(y).max() + 1e-9) * vel, .0004, .01)


def pizz(m, dur=.3, vel=.8, rr=0): return pluck(m, min(dur, .35), vel, .55, .42, .22, 'violin', .06, rr)
def uke(m, dur=.5, vel=.8, rr=0): return pluck(m, dur, vel, .9, .55, .2, 'uke', .05, rr)
def nylon(m, dur=.5, vel=.8, rr=0): return pluck(m, dur, vel, 1.7, .33, .32, 'gtr', .06, rr)
def twang(m, dur=.5, vel=.8, rr=0): return pluck(m, dur, vel, 2.6, .74, .09, None, .05, rr)


@lru_cache(None)
def upright(m, dur, vel=.8, rr=0):
    y = pluck(m, dur, vel, 1.7, .3, .3, 'bass', .07, rr)
    t = np.arange(len(y)) / SR
    thump = .35 * np.sin(PI2 * (55 * t + 1.1 * (1 - np.exp(-t * 60)))) * np.exp(-t * 38)
    fing = filt(noise(len(y) / SR)[:len(y)], 700, 2500) * np.exp(-t * 160) * .12
    # round fundamental, plus growl so a phone speaker can still find the note
    s = np.sin(PI2 * hz(m) * t) * np.exp(-t * 2.2) * np.clip(1 - (t - dur) / .06, 0, 1) * .4
    y = np.tanh(1.8 * (y + s)) * .6 + (thump + fing) * vel
    return fade(y * vel, .001, .02)


@lru_cache(None)
def ebass(m, dur, vel=.8, rr=0):
    y = pluck(m, dur, vel, 2.6, .36, .12, None, .04, rr)
    t = np.arange(len(y)) / SR; e = np.clip(1 - (t - dur) / .05, 0, 1)
    s = (np.sin(PI2 * hz(m) * t) * .55 + .12 * np.sin(PI2 * 2 * hz(m) * t)) * np.exp(-t * 1.0) * np.clip(t / .006, 0, 1) * e
    return fade(np.tanh(1.7 * (.7 * y + s)) * .7 * vel, .001, .02)


@lru_cache(None)
def dubbass(m, dur, vel=.8, rr=0):
    f = hz(m); e = adsr(dur, .008, .5, .75, .07); t = np.arange(len(e)) / SR
    ph = PI2 * f * t; y = np.sin(ph) + .45 * np.sin(2 * ph + .3) * np.exp(-t * 1.5) + .3 * np.sin(3 * ph) * np.exp(-t * 2.5) + .12 * np.sin(5 * ph) * np.exp(-t * 6)
    return np.tanh(2.0 * y * e) * .6 * vel


# ------------------------------------------------------------------ things that are hit
@lru_cache(None)
def toy(m, dur=.6, vel=.8, rr=0):
    """wonky toy piano: tuned rods, plastic hammer, each key out in its own way"""
    r = np.random.default_rng(int(m) * 31); f = hz(m + r.normal(0, .07)); q = np.random.default_rng(rr + int(m))
    d = 1.5 * 2 ** (-(m - 72) / 26)
    fr = f * np.array([1, 1.003, 2.0 + r.normal(0, .012), 3.02, 4.16, 5.43, 6.8, 8.9])
    am = np.array([1, .45, .34, .3 * vel, .2 * vel, .22 * vel, .12 * vel, .08 * vel])
    y = modes(1.6, fr, am, d * np.array([1, .8, .55, .4, .28, .2, .14, .08]))
    t = np.arange(len(y)) / SR
    y *= 1 + .05 * np.sin(PI2 * (5 + q.random()) * t)
    y += filt(q.standard_normal(len(y)), 900, 4200) * np.exp(-t * 260) * .5 * vel     # clack
    y += np.sin(PI2 * 190 * t) * np.exp(-t * 70) * .18                                 # little wooden box
    y *= np.where(t < dur + .15, 1, np.exp(-(t - dur - .15) / .12))
    return fade(y * vel * .5, .0006, .05)


@lru_cache(None)
def celesta(m, dur=1, vel=.8, rr=0):
    f = hz(m); d = 2.6 * 2 ** (-(m - 72) / 24)
    y = modes(d * 1.0 + .3, f * np.array([1, 2.0, 3.0, 4.01, 6.7]), [1, .2, .06, .16 * vel, .05 * vel], d * np.array([1, .6, .4, .3, .1]))
    return fade(y * vel * .5, .002, .1)


@lru_cache(None)
def vibes(m, dur=1, vel=.8, rr=0, motor=5.2):
    """aluminium bars, a felt mallet and a little fan going round underneath"""
    f = hz(m); d = 5.0 * 2 ** (-(m - 65) / 20); sec = min(dur + .5, d); y = modes(sec, f * np.array([1, 3.99, 10.1]), [1, .22 * vel, .05 * vel], d * np.array([1, .28, .06])); t = np.arange(len(y)) / SR
    y *= 1 - .22 * (1 + np.sin(PI2 * motor * t + rr)) * np.clip(t / .15, 0, 1); y += filt(np.random.default_rng(rr).standard_normal(len(y)), 250, 1500) * np.exp(-t * 170) * .16 * vel
    return fade(y * np.where(t < dur, 1, np.exp(-(t - dur) / .11)) * vel * .55, .0015, .04)


@lru_cache(None)
def marimba(m, dur=1, vel=.8, rr=0):
    f = hz(m); d = 1.0 * 2 ** (-(m - 60) / 20)
    y = modes(d + .1, f * np.array([1, 3.93, 9.6]), [1, .28 * vel, .1 * vel], d * np.array([1, .3, .1]))
    t = np.arange(len(y)) / SR; y += filt(noise(d + .1), 300, 1800)[:len(y)] * np.exp(-t * 200) * .3
    return fade(y * vel * .6, .001, .03)


@lru_cache(None)
def metal(kind='lid', vel=.8, rr=0, sec=None):
    """bin lids, pans, bottles, coins: clusters of inharmonic modes"""
    r = np.random.default_rng(sum(map(ord, kind)) * 101 + rr)
    lo, hi, n, d, br = {'lid': (260, 5200, 34, .9, .8), 'pan': (520, 6500, 16, .5, .5), 'bottle': (1900, 9000, 5, .35, .15),
                        'coin': (3300, 13000, 7, .5, .1), 'pipe': (180, 3000, 9, 1.4, .3), 'gong': (70, 2600, 46, 4.5, .6),
                        'cym': (380, 14000, 90, 2.0, 1.4)}[kind]
    sec = sec or d * 1.2; f = np.sort(lo * (hi / lo) ** r.random(n)); f[0] = lo * (1 + .1 * r.random())
    a = r.random(n) * (f / lo) ** (-.45 + .3 * vel); dd = d * (.3 + .7 * r.random(n)) * (f / lo) ** -.3
    y = modes(sec, f, a, dd, r.random(n) * PI2); y /= np.abs(y).max()
    t = np.arange(len(y)) / SR
    y += br * filt(r.standard_normal(len(y)), lo * 2, 9000) * np.exp(-t * 9 / d) * .2
    return fade(y * vel * .5, .0006, .08)


@lru_cache(None)
def swish(sec=.22, vel=.6, rr=0, lo=1800, hi=9000, shape=.35):
    """brush dragged over a lid"""
    t = np.linspace(0, 1, n_(sec)); e = np.where(t < shape, t / shape, 1 - (t - shape) / (1 - shape)) ** 1.6
    r = np.random.default_rng(rr); x = r.standard_normal(len(t)); g = 1 + .5 * filt(r.standard_normal(len(t)), None, 60) * 6
    y = filt(x * g, lo, hi) + .3 * filt(x, 380, 900)
    return fade(y * e * vel * .4, .002, .01)


@lru_cache(None)
def brushtap(vel=.7, rr=0):
    t = tt(.16); r = np.random.default_rng(rr + 50)
    y = filt(r.standard_normal(len(t)), 900, 8000) * np.exp(-t * 42) * .5 + np.sin(PI2 * (185 * t + .4 * (1 - np.exp(-t * 80)))) * np.exp(-t * 40) * .5
    return fade(y * vel, .001, .02)


@lru_cache(None)
def kick(vel=.8, f=50, sweep=95, dec=.22, click=.3, rr=0):
    t = tt(dec * 2.2); ph = f * t + sweep / 45 * (1 - np.exp(-t * 45))
    y = np.sin(PI2 * ph) * np.exp(-t * 3.2 / dec) + click * filt(np.random.default_rng(rr).standard_normal(len(t)), 800, 4500) * np.exp(-t * 220)
    return fade(np.tanh(1.6 * y) * .7 * vel, .001, .03)


@lru_cache(None)
def bucket(vel=.8, rr=0):
    t = tt(.3); y = modes(.3, [92, 168, 247, 410], [1, .5, .35, .2], [.22, .16, .12, .06])
    y += filt(np.random.default_rng(rr).standard_normal(len(t)), 200, 1600) * np.exp(-t * 70) * .5
    return fade(y * vel * .6, .001, .03)


@lru_cache(None)
def snare(vel=.8, dec=.16, tone=190, bright=8500, gate=None, rr=0):
    sec = gate or dec * 2.4; t = tt(sec); r = np.random.default_rng(rr + 9)
    nz = filt(r.standard_normal(len(t)), 1100, bright) * (np.exp(-t * 3.5 / dec) if not gate else .35 + .65 * np.exp(-t * 14))
    y = .75 * nz * .6 + modes(sec, [tone, tone * 1.78], [.8, .4], [.12, .08])
    return fade(y * vel * .7, .0008, .012 if gate else .04)


@lru_cache(None)
def clap(vel=.8, rr=0):
    r = np.random.default_rng(rr + 3); y = np.zeros(n_(.3)); t = np.arange(len(y)) / SR
    for i, d in enumerate([0, .011, .021, .032 + .004 * r.random()]):
        k = n_(d); y[k:] += (np.exp(-(t[:len(y) - k]) * (170 if i < 3 else 24))) * r.standard_normal(len(y) - k)
    return fade(filt(y, 850, 5200) * vel * .8, .0005, .03)


@lru_cache(None)
def tom(m=45, vel=.8, rr=0, dec=.32):
    t = tt(dec * 2.2); f = hz(m); r = np.random.default_rng(rr + 70); ph = f * t + f * .5 / 26 * (1 - np.exp(-t * 26))
    y = np.sin(PI2 * ph) * np.exp(-t * 3.4 / dec) + .3 * np.sin(PI2 * 1.59 * ph) * np.exp(-t * 7 / dec) + .45 * filt(r.standard_normal(len(t)), 300, 5000) * np.exp(-t * 90)
    return fade(np.tanh(1.5 * y) * .6 * vel, .0008, .03)


@lru_cache(None)
def tamb(vel=.6, rr=0, dec=.10):
    t = tt(dec * 2.6); r = np.random.default_rng(rr + 210); y = modes(dec * 2.6, r.uniform(5200, 12500, 14), r.uniform(.3, 1, 14), r.uniform(.5, 1, 14) * dec * 2, r.random(14) * PI2) / 5
    return fade((y * (.6 + .4 * np.sin(PI2 * 34 * t)) + .35 * filt(r.standard_normal(len(t)), 6000, 14000) * np.exp(-t * 4 / dec)) * vel * .6, .002, .02)


@lru_cache(None)
def hat(vel=.6, dec=.04, rr=0, lo=6500):
    t = tt(dec * 4 + .01); r = np.random.default_rng(rr)
    m = sum(np.sign(np.sin(PI2 * f * t + i)) for i, f in enumerate([2113, 3191, 3967, 4933, 5477, 6521])) / 6
    return fade(filt(.6 * m + .7 * r.standard_normal(len(t)), lo, 15000) * np.exp(-t * 3.2 / dec) * vel * .6, .0005, .01)


@lru_cache(None)
def shaker(vel=.6, rr=0, sec=.09):
    t = np.linspace(0, 1, n_(sec)); return fade(filt(np.random.default_rng(rr).standard_normal(len(t)), 4200, 12000) * np.sin(np.pi * t ** .7) ** 2 * vel * .5)


@lru_cache(None)
def wood(m=84, vel=.8, rr=0, d=.07):
    f = hz(m); y = modes(.2, [f, f * 2.41, f * 3.9], [1, .4, .15], [d, d * .5, d * .25]); t = np.arange(len(y)) / SR
    y += np.random.default_rng(rr).standard_normal(len(y)) * np.exp(-t * 700) * .3
    return fade(y * vel * .6, .0004, .02)


@lru_cache(None)
def timp(m, vel=.8, rr=0):
    f = hz(m); y = modes(1.6, f * np.array([1, 1.5, 1.98, 2.44, .52]), [1, .55, .35, .2, .3], [1.4, .9, .6, .4, .2])
    t = np.arange(len(y)) / SR; y += filt(np.random.default_rng(rr).standard_normal(len(y)), 60, 900) * np.exp(-t * 45) * .8
    return fade(y * vel * .5, .002, .2)


@lru_cache(None)
def swell(sec=2.0, vel=.7, rr=0, tail=.4):
    """cymbal swell / reverse"""
    t = tt(sec + tail); r = np.random.default_rng(rr); e = np.where(t < sec, (t / sec) ** 2.6, np.exp(-np.maximum(t - sec, 0) * 9 / tail))
    x = r.standard_normal(len(t)); y = filt(x, 2500, 11000) * e + .5 * filt(x, 700, 3000) * e ** 1.6
    return fade(y * vel * .4, .01, .05)


def huff(vel=.5, sec=.2, inn=True, rr=0):
    """somebody in this band needs a sit down"""
    t = np.linspace(0, 1, n_(sec)); r = np.random.default_rng(rr + 400); x = r.standard_normal(len(t))
    e = (t ** 1.5 if inn else (1 - t) ** 1.2 * np.clip(t * 12, 0, 1)) * np.clip((1 - t) * 14, 0, 1)
    f1, f2 = (1500, 3100) if inn else (900, 2100)
    y = peak(peak(filt(x, 500, 6500), f1, 14, 3), f2, 11, 4)
    return fade(y * e * vel * .22)


# ------------------------------------------------------------------ synths
def saw(ph):
    """band-limited saw from a phase track in cycles (polyBLEP)"""
    dt = np.gradient(ph); p = ph % 1.0; y = 2 * p - 1
    a = p < dt; x = p[a] / dt[a]; y[a] -= 2 * x - x * x - 1
    a = p > 1 - dt; x = (p[a] - 1) / dt[a]; y[a] -= x * x + 2 * x + 1
    return y


@njit(cache=True)
def svf(x, fc, q, mode):
    """state-variable filter, per-sample cutoff. mode 0 low 1 band 2 high"""
    y = np.zeros(len(x)); a = 0.; b = 0.
    for i in range(len(x)):
        g = np.tan(np.pi * min(fc[i], 20000.) / 44100.); k = 1. / q
        a1 = 1. / (1. + g * (g + k)); a2 = g * a1; a3 = g * a2
        v3 = x[i] - b; v1 = a1 * a + a2 * v3; v2 = b + a2 * a + a3 * v3
        a = 2 * v1 - a; b = 2 * v2 - b
        y[i] = v2 if mode == 0 else (v1 * k if mode == 1 else x[i] - k * v1 - v2)
    return y


def drift(N, rate=.6, amt=1.0):
    """slow random wander, unit-ish"""
    k = max(4, int(N / SR * rate) + 4); return np.interp(np.linspace(0, k - 1, N), np.arange(k), rng.normal(0, amt, k))


@lru_cache(None)
def strings(m, dur, vel=.7, att=.25, rel=.5, hi=3200, trem=0, rr=0):
    e = adsr(dur, att, 5, .95, rel); N = len(e); t = np.arange(N) / SR; f = hz(m); y = np.zeros(N)
    for i in range(6):
        vib = np.sin(PI2 * (4.6 + .25 * i) * t + i * 1.7) * .11 * np.clip(t / .7, 0, 1) + rng.normal(0, .075) + drift(N, 1.5, .035)
        y += saw(np.cumsum(f * 2 ** (vib / 12)) / SR + rng.random())
    y = svf(y / 6, np.minimum(hi * (.45 + .55 * e) * (.6 + .5 * vel), 12000), .6, 0)
    y = peak(peak(filt(y, 110 if m > 50 else 40), 420, 2.5, 1), 2600, 3, 1.2)
    if trem: y *= .55 + .45 * np.abs(np.sin(np.pi * (trem + drift(N, 2, .4)) * t))
    return y * e * vel * .6


@lru_cache(None)
def synbrass(m, dur, vel=.8, att=.015, rel=.09, cut=2600, det=.09, rr=0):
    e = adsr(dur, att, .18, .7, rel); N = len(e); t = np.arange(N) / SR; f = hz(m); y = np.zeros(N)
    for i, d in enumerate([-1, -.35, .4, 1]):
        y += saw(np.cumsum(f * 2 ** ((d * det - .35 * np.exp(-t * 55)) / 12)) / SR + rng.random())
    c = 250 + cut * vel * (np.exp(-t * 6) * .75 + .3) * np.clip(t / .02, 0, 1)
    return svf(y / 4, c * e ** .3, .9, 0) * e * vel * .7


@lru_cache(None)
def synbass(m, dur, vel=.8, rr=0):
    e = adsr(dur, .003, .22, .6, .04); t = np.arange(len(e)) / SR; f = hz(m); ph = f * t
    fm = np.sin(PI2 * ph + 2.4 * vel * np.exp(-t * 16) * np.sin(PI2 * ph * 3) + .9 * np.sin(PI2 * ph))
    s = svf(saw(ph + .001), 200 + 2300 * vel * np.exp(-t * 14), 1.8, 0)
    return np.tanh(1.5 * (.6 * fm + .5 * s + .3 * np.sin(PI2 * ph)) * e) * .6 * vel


@lru_cache(None)
def epiano(m, dur, vel=.7, rr=0):
    e = adsr(dur, .002, 1.4, .12, .18); t = np.arange(len(e)) / SR; f = hz(m)
    y = np.sin(PI2 * f * t + (1.1 * vel) * np.exp(-t * 3) * np.sin(PI2 * f * t)) + .25 * vel * np.exp(-t * 9) * np.sin(PI2 * f * t + .8 * np.sin(PI2 * f * 14 * t))
    return y * e * vel * .5


@lru_cache(None)
def organ(m, dur, vel=.7, bars=(.55, .35, 1, .6, .12, .3, .05, .08), perc=.35, rr=0):
    """eight drawbars, key click, a bit of percussion"""
    e = adsr(dur, .006, 9, 1, .035); t = np.arange(len(e)) / SR; f = hz(m); y = np.zeros(len(t))
    for r, a in zip((.5, 1.498, 1, 2, 2.997, 4, 5.04, 6), bars):
        if f * r < 9000: y += a * np.sin(PI2 * f * r * t + r * 3)
    y = y / 2.4 * e + perc * np.sin(PI2 * f * 3 * t) * np.exp(-t * 14) * .4
    y += filt(noise(len(t) / SR)[:len(t)], 1500, 6000) * np.exp(-t * 300) * .10
    return fade(y * vel * .6, .001, .01)


@lru_cache(None)
def combo(m, dur, vel=.7, rr=0):
    """the red organ everybody's cousin had in the garage: reedy, thin, trembling"""
    e = adsr(dur, .005, 9, 1, .025); N = len(e); t = np.arange(N) / SR; f = hz(m); y = np.zeros(N); ph = f * t + f * .0045 / (PI2 * 6.6) * np.sin(PI2 * 6.6 * t)
    for r, a in ((1, 1), (2, .75), (4, .4)):
        for k in range(1, 12):
            if f * r * k < 7000: y += a * k ** -1.05 * (1 if k % 2 else .3) * np.sin(PI2 * r * k * ph + k)
    return fade(y * e * vel * .22, .001, .01)


@lru_cache(None)
def blip(m, dur, vel=.7, cut=2000, rr=0):
    """one sequencer step: two oscillators, a filter that shuts straight away"""
    e = adsr(dur, .002, .10, .25, .05); t = np.arange(len(e)) / SR; f = hz(m); y = .6 * saw(f * t + .3) + .5 * np.sign(np.sin(PI2 * f * 1.002 * t)) * .6
    return svf(y, 180 + cut * vel * np.exp(-t * 15), 1.7, 0) * e * vel * .5


@lru_cache(None)
def glass(m, dur=1, vel=.7, rr=0):
    """very expensive bell. nobody has ever touched it"""
    d = 2.2 * 2 ** (-(m - 72) / 30); t = tt(min(dur + .6, d)); f = hz(m); y = np.sin(PI2 * f * t + 1.3 * vel * np.exp(-t * 9) * np.sin(PI2 * f * 3.5 * t)) + .3 * np.sin(PI2 * 2 * f * t + .8 * np.exp(-t * 14) * np.sin(PI2 * f * 7 * t)) * np.exp(-t * 4)
    return fade(y * np.exp(-6.9 * t / d) * np.where(t < dur, 1, np.exp(-(t - dur) / .16)) * vel * .45, .001, .05)


@lru_cache(None)
def pulsebass(m, dur, vel=.8, rr=0):
    e = adsr(dur, .003, .3, .7, .03); t = np.arange(len(e)) / SR; f = hz(m)
    return np.tanh(1.3 * (.8 * np.sin(PI2 * f * t) + .55 * svf(saw(f * t + .01) + .5 * saw(2.003 * f * t), 160 + 1100 * vel * np.exp(-t * 11), 1.1, 0)) * e) * .6 * vel


@lru_cache(None)
def bowl(m, dur, vel=.6, att=2.5, rel=3.0, rr=0):
    """wet finger on a wine glass, in a very large kitchen"""
    e = adsr(dur, att, 9, 1, rel); N = len(e); t = np.arange(N) / SR; r = np.random.default_rng(int(m * 10) + rr); y = np.zeros(N)
    for k, a in ((1, 1), (2.0, .16), (2.76, .12), (5.4, .03)):
        for c in (-1, 1): y += a * np.sin(PI2 * hz(m) * k * (1 + c * .0007 * r.uniform(.6, 1.4)) * t + r.uniform(0, 6))
    return y * e * (1 + .12 * drift(N, 1.2)) * vel * .25


@lru_cache(None)
def pad(m, dur, vel=.6, att=1.2, rel=1.8, cut=1500, rr=0):
    e = adsr(dur, att, 9, 1, rel); N = len(e); t = np.arange(N) / SR; f = hz(m); y = np.zeros(N)
    for i in range(4): y += saw(np.cumsum(f * 2 ** ((rng.normal(0, .06) + drift(N, .7, .05)) / 12)) / SR + rng.random())
    y = y / 4 + .5 * np.sin(PI2 * f * t)
    return svf(y, cut * (.4 + .6 * e) * (1 + .25 * np.sin(PI2 * .13 * t + m)), .7, 0) * e * vel * .55


@lru_cache(None)
def accordion(m, dur, vel=.7, wide=.12, low=.3, rr=0):
    """musette: three free reeds that disagree by a few cents, one an octave down, and bellows that need a moment"""
    e = adsr(dur, .04, 1.6, .84, .08); N = len(e); t = np.arange(N) / SR; r = np.random.default_rng(int(m * 100) + rr); y = np.zeros(N); z = np.zeros(N)
    for d, a in ((0, 1), (wide, .75), (-.8 * wide, .6), (-12, low)):
        f = hz(m + d + r.normal(0, .012))
        for k in range(1, 23):
            g = k * f
            if g > 7500: break
            h = a * k ** -.7 * (1 if k % 2 else .75) * (.4 + np.exp(-((g - 650) / 450) ** 2) + .4 * np.exp(-((g - 1800) / 700) ** 2)) * np.exp(-g / (1500 + 1900 * vel)); s = h * np.sin(PI2 * g * t + k * k * .37 + r.uniform(0, 6))
            if k < 4: y += s
            else: z += s                                                         # the upper partials only speak once there is air
    y = (y + z * e ** 1.5) * e + filt(r.standard_normal(N), 700, 4000) * (np.exp(-t * 220) * .10 + .004 * e)
    return fade(y * vel * .28, .002, .01)


@lru_cache(None)
def tuba(m, dur, vel=.8, rr=0): return line([(0, dur, m, vel, -.5)], 'tuba', dur + .2, seed=int(m) * 7 + rr)


@lru_cache(None)
def bell(m, vel=.8, rr=0, sec=3.0):
    """cast bronze, been outside a lot"""
    f = hz(m); r = np.random.default_rng(int(m) + rr); y = modes(sec, f * np.array([.5, 1, 1.183, 1.506, 2, 2.53, 3.01, 4.1]) * (1 + r.normal(0, .003, 8)), np.array([.3, .8, .4, .25, .6, .22, .2, .12]) * np.array([1, 1, 1, 1, 1, vel, vel, vel]), sec * np.array([1, .8, .55, .4, .4, .22, .18, .1]))
    return fade(y * vel * .35, .0015, .2)


# formants for choir, Crumb and assorted animals: (F1,F2,F3)
VOW = {'a': (760, 1250, 2600), 'e': (480, 1900, 2550), 'i': (300, 2300, 3000), 'o': (450, 820, 2500), 'u': (330, 720, 2300), 'w': (280, 600, 2200), 'ae': (680, 1700, 2500)}


def formant(x, tr, q=7, amps=(1, .7, .35)):
    """tr: (N,3) formant tracks"""
    return sum(a * svf(x, tr[:, i].astype(float), q * (1 + .4 * i), 1) for i, a in enumerate(amps))


@lru_cache(None)
def choir(m, dur, vel=.6, vow='a', att=.5, rel=.9, rr=0):
    e = adsr(dur, att, 9, 1, rel); N = len(e); t = np.arange(N) / SR; f = hz(m); y = np.zeros(N)
    for i in range(6):
        v = .16 * np.sin(PI2 * (4.9 + .3 * rng.random()) * t + i) * np.clip(t / .8, 0, 1) + rng.normal(0, .09) + drift(N, 2, .05)
        y += saw(np.cumsum(f * 2 ** (v / 12)) / SR + rng.random())
    y = y / 6 + .02 * rng.standard_normal(N)
    y = formant(filt(y, None, 5000), np.tile(np.array(VOW[vow], float), (N, 1)), 4) + .12 * filt(y, None, 900)
    return y * e * vel * 1.3


# ------------------------------------------------------------------ one-breath-at-a-time lead voices
def hump(f, c, w): return np.exp(-((f - c) / w) ** 2)
def clarinet_s(k, f, a, t): return (1.0 if k % 2 else .07 + .05 * (k > 5)) * k ** -(1.75 - .75 * a) * (1 + .5 * hump(f, 1500, 500))
def theremin_s(k, f, a, t): return [0, 1, .2, .09, .03, .015][k] if k < 6 else 0 * f
def whistle_s(k, f, a, t): return [0, 1, .035, .012][k] if k < 4 else 0 * f
def melodica_s(k, f, a, t): return k ** -(1.15 - .3 * a) * (.4 + hump(f, 900, 500) + .6 * hump(f, 2700, 800)) * (1.2 if k % 2 else .8)
def kazoo_s(k, f, a, t): return k ** -.45 * (.1 + 1.0 * hump(f, 800, 330) + .7 * hump(f, 2500, 700))
def violin_s(k, f, a, t): return k ** -(1.15 - .2 * a) * (.5 + .8 * hump(f, 500, 250) + .8 * hump(f, 2800, 1100))
def brass_s(k, f, a, t): return k ** -.35 * np.exp(-(f / (700 + 2600 * a ** 1.5))) * (.6 + .6 * hump(f, 1200, 700))
def tuba_s(k, f, a, t): return k ** -.2 * np.exp(-(f / (170 + 420 * a))) * (.7 + .6 * hump(f, 380, 260)) * (2.6 if k == 1 else 1.5 if k == 2 else 1)
def euph_s(k, f, a, t): return k ** -.3 * np.exp(-(f / (380 + 1150 * a ** 1.3))) * (.6 + .6 * hump(f, 900, 500))
def mute_s(k, f, a, t):
    """plunger-mute trumpet: a = wah position too"""
    c = 650 + 1500 * a; return k ** -.35 * (.1 + 1.3 * hump(f, c, 420) + .35 * hump(f, 3200, 900))

def harmon_s(k, f, a, t):
    """trumpet with a tin can in it, standing under a street lamp"""
    return k ** -.4 * (.30 * (k == 1) + .16 + 1.2 * hump(f, 1650, 480) * (.5 + .7 * a) + .5 * hump(f, 3300, 800) * a + .35 * hump(f, 620, 260))
def flute_s(k, f, a, t): return [0, 1, .30 + .25 * a, .20 * a, .07 * a, .03 * a][k] if k < 6 else 0 * f


def sailor(vow='o', size=1.):
    """a voice for line(). size = how big a head it comes out of"""
    F1, F2, F3 = (x * size for x in VOW[vow])
    return lambda k, f, a, t: k ** -.65 * (.10 + 1.2 * hump(f, F1, 150) + .75 * hump(f, F2, 190) + .5 * hump(f, F3, 420) * a), 24, .055, .28, .022


VOICES = {'clarinet': (clarinet_s, 15, .018, .10, .012), 'theremin': (theremin_s, 5, .07, .32, .002), 'whistle': (whistle_s, 3, .03, .18, .035),
          'melodica': (melodica_s, 18, .015, .09, .012), 'kazoo': (kazoo_s, 22, .012, .16, .02), 'violin': (violin_s, 20, .035, .2, .012),
          'brass': (brass_s, 20, .015, .10, .008), 'mute': (mute_s, 20, .015, .12, .01),
          'tuba': (tuba_s, 14, .018, .05, .008), 'euph': (euph_s, 18, .022, .13, .008),
          'harmon': (harmon_s, 22, .022, .10, .016), 'flute': (flute_s, 5, .022, .16, .035)}


def line(notes, voice, total, vib_rate=5.3, port=None, vibd=None, seed=0):
    """notes: [(t0, dur, midi, vel[, scoop])] seconds, monophonic. Continuous pitch and breath, so it phrases."""
    H, K, g0, v0, br = VOICES[voice] if isinstance(voice, str) else voice; g = port or g0; vd = v0 if vibd is None else vibd
    r = np.random.default_rng(seed); N = n_(total); out = np.zeros(N)
    notes = sorted(notes); groups = [[notes[0]]]
    for a, b in zip(notes, notes[1:]):
        (groups[-1].append(b) if b[0] - (a[0] + a[1]) < .10 else groups.append([b]))
    for G in groups:
        t0, t1 = G[0][0], G[-1][0] + G[-1][1] + .14; n = n_(t1 - t0); t = np.arange(n) / SR + t0
        p = np.full(n, float(G[0][2])); amp = np.zeros(n); vib = np.zeros(n)
        for i, nt in enumerate(G):
            a, d, m, v = nt[:4]; sc = nt[4] if len(nt) > 4 else (-.55 if i == 0 else 0)
            end = G[i + 1][0] if i + 1 < len(G) else t1
            s = (t >= a) & (t < end if i + 1 < len(G) else True); u = t[s] - a
            prev = G[i - 1][2] if i else m + sc
            glide = (g if i else .035) * (1 + min(abs(m - prev), 12) / 14)
            x = np.clip(u / (2.2 * glide), 0, 1); p[s] = prev + (m - prev) * (x * x * (3 - 2 * x)) + r.normal(0, .03)
            if i and nt[4:] and sc: p[s] += sc * np.exp(-u * 14)
            rel = np.clip(1 - (u - d) / .06, 0, 1)
            att = np.clip(u / (.03 if voice not in ('theremin', 'violin') else .11), 0, 1) if i == 0 else 1 - .35 * np.exp(-u * 45) * (voice != 'theremin')
            amp[s] = v * rel * att * (1 - .22 * np.clip(u / max(d, .3), 0, 1) + .16 * np.sin(np.pi * np.clip(u / d, 0, 1)))
            vib[s] = np.clip((u - .16) / .3, 0, 1) * np.clip(d / .35, .0, 1)
        amp = filt(np.concatenate([np.zeros(200), amp, np.zeros(400)]), None, 45, 1)[200 + 60:][:n]
        amp = np.clip(np.pad(amp, (0, n - len(amp))), 0, None)
        amp *= 1 + .05 * drift(n, 7); vr = vib_rate * (1 + .05 * drift(n, 2))
        vph = np.cumsum(vr) / SR * PI2
        p = p + vd * vib * np.sin(vph) + .02 * drift(n, 5)
        f = hz(p); ph = np.cumsum(f) / SR * PI2; a = np.clip(amp, 0, 1.1) * (1 + .1 * vib * np.sin(vph)); y = np.zeros(n)
        for k in range(1, K + 1):
            fk = k * f; y += H(k, fk, a, t) * np.where(fk < 14000, 1, 0) * np.sin(k * ph + (k * k * .37 if voice != 'theremin' else 0))
        nz = filt(r.standard_normal(n), 900, 7000)
        y = y * a + br * nz * (a ** .6) * (1 + 1.5 * np.exp(-(t - t0) * 25))
        i0 = int(t0 * SR); m_ = min(n, N - i0)
        if m_ > 0: out[i0:i0 + m_] += fade(y, .002, .02)[:m_] * .5
    return out


# ------------------------------------------------------------------ rooms
def room(t60=1.2, pre=.012, lowx=1.2, hix=.45, er=6, size=.02, lo=140, hi=9000, seed=1, sec=None):
    """stereo reverb impulse: early reflections then noise whose highs die first"""
    r = np.random.default_rng(seed); sec = sec or t60 * 1.15; N = n_(sec); t = np.arange(N) / SR; ir = np.zeros((N, 2))
    edges = [60, 250, 700, 1800, 4000, 8000, 16000]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        tb = t60 * np.interp(i, [0, 1, 5], [lowx, 1, hix])
        ir += (filt(r.standard_normal((N, 2)), a, b) / np.sqrt(b - a) * 40).astype(float) * np.exp(-6.9 * t / tb)[:, None]
    ir *= np.clip(t / (.004 + size), 0, 1)[:, None] ** 1.3
    ir = np.concatenate([np.zeros((n_(pre), 2)), ir])
    for i in range(er):
        k = n_(pre * .5 + size * (i + 1) * (.6 + .5 * r.random())); s = r.random()
        ir[k] += np.array([1 - s * .7, .3 + s * .7]) * 9 * .75 ** i * r.choice([-1, 1])
    ir = filt(filt(ir, lo), None, hi)
    ir[-n_(.05):] *= np.linspace(1, 0, n_(.05))[:, None]
    return ir / np.sqrt((ir ** 2).sum() / 2)


def spring(sec=2.2, seed=3):
    """dispersive spring tank: every echo is a little chirp"""
    N = n_(sec); f = np.fft.rfftfreq(N, 1 / SR); ir = np.zeros((N, 2))
    for ch, (Td, D) in enumerate([(.0437, .016), (.0491, .018)]):
        S = np.zeros(len(f), complex)
        for n in range(1, 32):
            tau = n * Td + n * D * np.minimum(f / 4200, 1) ** 2.4
            S += (-.86) ** n * np.exp(-1j * PI2 * np.cumsum(np.gradient(f) * tau))
        S *= hump(f, 1400, 2100) * (f > 130) * np.exp(-(f / 4300) ** 8); ir[:, ch] = np.fft.irfft(S, N)
    ir *= np.linspace(1, 0, N)[:, None] ** .5
    return ir / np.sqrt((ir ** 2).sum() / 2)


def echo(dt, fb=.55, taps=9, lo=300, hi=2600, ping=True):
    """dub delay as an impulse response; each repeat gets darker"""
    N = n_(dt * (taps + 1)); ir = np.zeros((N, 2)); x = np.zeros(1200); x[0] = 1
    for i in range(1, taps + 1):
        x = filt(x, lo, hi, 1); k = n_(dt * i); w = min(1200, N - k)
        p = (.85 if i % 2 else .25) if ping else .5
        ir[k:k + w, 0] += x[:w] * fb ** (i - 1) * 2 * p; ir[k:k + w, 1] += x[:w] * fb ** (i - 1) * 2 * (1 - p)
    return ir


# ------------------------------------------------------------------ loudness and dynamics
def _kw(x):
    x = lfilter([1.5308412300503476, -2.6509799951547293, 1.1690790799215869], [1.0, -1.6636551132560202, .7125954280732254], x, axis=0)
    return lfilter([1.0, -2.0, 1.0], [1.0, -1.9891696736297957, .9891990357870394], x, axis=0)


def lufs(x):
    """BS.1770 gated loudness, mono counted as dual mono"""
    if x.ndim == 1: x = np.stack([x, x], 1)
    k = _kw(np.asarray(x, float)) ** 2; w, h = n_(.4), n_(.1); c = np.concatenate([np.zeros((1, 2)), np.cumsum(k, 0)])
    if len(x) < w: return -.691 + 10 * np.log10(k.mean(0).sum() + 1e-12)
    i = np.arange(0, len(x) - w + 1, h); p = ((c[i + w] - c[i]) / w).sum(1); l = -.691 + 10 * np.log10(p + 1e-12)
    g = p[l > -70]
    if not len(g): return -99.
    g2 = p[(l > -70) & (l > -.691 + 10 * np.log10(g.mean()) - 10)]; return -.691 + 10 * np.log10(g2.mean())


@njit(cache=True)
def _comp(det, thr, ratio, at, rl):
    g = np.zeros(len(det)); e = 0.
    for i in range(len(det)):
        e += (det[i] - e) * (at if det[i] > e else rl)
        l = 20 * np.log10(e + 1e-9); g[i] = 10 ** (-(max(0., l - thr) * (1 - 1 / ratio)) / 20)
    return g


def comp(x, thr=-18, ratio=2.5, at=.012, rl=.16):
    """run twice round the loop so the gain at the seam matches"""
    d = np.abs(x).max(1); g = _comp(np.concatenate([d, d]), thr, ratio, 1 - np.exp(-1 / (at * SR)), 1 - np.exp(-1 / (rl * SR)))
    return x * g[len(d):, None]


def limit(x, ceil_db=-2.0, loop=True):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    c = db(ceil_db); g = np.minimum(1, c / (np.abs(x).max(1) + 1e-9)); w = n_(.006); m = 'wrap' if loop else 'nearest'
    g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1, mode=m), w, mode=m)
    g = np.minimum(g, uniform_filter1d(minimum_filter1d(g, 2 * n_(.03) + 1, mode=m), n_(.03), mode=m))
    return x * g[:, None]


def leslie(x, rate, L=None):
    """rotating horn; x mono -> stereo. rate gets rounded to whole turns per loop"""
    N = len(x); L = L or N; w = round(rate * L / SR) / L * np.arange(N) * PI2; o = np.zeros((N, 2)); i = np.arange(N)
    hi = filt(x, 700); lo = x - hi
    for ch, ph in enumerate((0, 1.9)):
        s = np.sin(w + ph); o[:, ch] = np.interp(i - (18 + 14 * s), i, hi) * (.72 + .28 * np.cos(w + ph)) + lo * .95
    return o


def tape(L, *ws):
    """fx: a tape machine with a tired motor. ws = (depth in semitones, whole wobbles per loop of L samples)"""
    def f(x):
        i = np.arange(len(x)); d = sum(s / 12 * np.log(2) * L / (PI2 * k) * (1 + np.sin(PI2 * k * i / L + k)) for s, k in ws); return np.stack([np.interp(i - d, i, x[:, c]) for c in (0, 1)], 1)
    return f


def dusty(x, hold=2, bits=9, hi=6500, drive=2.2):
    """fx: sampled off a record by somebody with a very old sampler"""
    x = x / (np.abs(x).max() + 1e-9); y = np.tanh(drive * x); y = y[np.arange(len(y)) // hold * hold]; q = 2 ** (bits - 1); return filt(np.round(y * q) / q, 40, hi)


def panner(L, turns, depth=.5):
    """fx: left, right, left, right. whole turns per loop"""
    def f(x): s = depth * np.sin(PI2 * turns * np.arange(len(x)) / L); return x * np.stack([1 + s, 1 - s], 1)
    return f


def shiver(L, beats, depth=.6):
    """fx: the tremolo knob on a guitar amp. whole shivers per loop"""
    return lambda x: x * (1 - depth * (.5 - .5 * np.cos(PI2 * beats * np.arange(len(x)) / L)))[:, None]


# ------------------------------------------------------------------ the desk
class Song:
    def __init__(s, bpm, bars, sig=4, swing=.5, sub=.5, seed=1, loop=True, tail=6.0):
        s.beats = bars * sig; s.sig = sig; s.len = loop_len(s.beats * 60 / bpm)
        s.spb = s.len / s.beats; s.bpm = 60 / s.spb; s.swing = swing; s.sub = sub; s.loop = loop
        s.L = n_(s.len); s.N = s.L + n_(tail); s.tail = tail; s.tr = {}; s.r = np.random.default_rng(seed); s.verbs = {}; s.ntempo = None; s.air = 3

    def t(s, beat):
        """beat to seconds, with swing"""
        u = 2 * s.sub; q = np.floor(beat / u); x = beat / u - q; w = s.swing
        x = x * 2 * w if x < .5 else w + (x - .5) * 2 * (1 - w)
        b = (q + x) * u
        return s.warp(b) if s.ntempo else b * s.spb

    def warp(s, b): return np.interp(b, *s.ntempo)

    def trk(s, name, level=-24, pan=0., spread=0., sends=None, lag=0., hum=.007, velh=.08, lo=None, hi=None, eq=(), fx=None):
        s.tr[name] = dict(buf=np.zeros((s.N, 2)), level=level, pan=pan, spread=spread, sends=sends or {}, lag=lag, hum=hum, velh=velh, lo=lo, hi=hi, eq=eq, fx=fx, rr=0, auto=None)
        return name

    def put(s, tk, sec, sig, pan=None, gain=1.):
        T = s.tr[tk]; i = int(round(sec * SR))
        if i < 0: i += s.L if s.loop else -i
        if s.loop and i >= s.L: i -= s.L
        if sig.ndim == 1:
            p = np.clip(T['pan'] + s.r.uniform(-1, 1) * T['spread'] if pan is None else pan, -1, 1); a = (p + 1) * np.pi / 4
            sig = np.outer(sig, (np.cos(a) * 1.414, np.sin(a) * 1.414))
        k = min(len(sig), s.N - i); T['buf'][i:i + k] += sig[:k] * gain

    def hit(s, tk, beat, fn, *a, vel=.8, pan=None, **k):
        """one humanised note: fn(*a, vel=, rr=)"""
        T = s.tr[tk]; T['rr'] = (T['rr'] + 1) % 5
        v = float(np.round(np.clip(vel * (1 + s.r.normal(0, T['velh'])), .08, 1.1), 2))
        s.put(tk, s.t(beat) + T['lag'] + s.r.normal(0, T['hum']), fn(*a, vel=v, rr=T['rr'], **k), pan)

    def note(s, tk, beat, dur, m, fn, vel=.8, pan=None, **k):
        d = float(np.round(max(.04, s.t(beat + dur) - s.t(beat)), 2))
        ms = m if isinstance(m, (list, tuple)) else [m]
        for i, x in enumerate(ms): s.hit(tk, beat, fn, x, d, vel=vel, pan=pan, **k)

    def sing(s, tk, notes, voice, pan=None, legato=.92, seed=0, **k):
        """notes [(beat, dur, midi, vel, [scoop])] as one breath-shaped line"""
        T = s.tr[tk]; o = []
        for n in notes:
            a = s.t(n[0]) + T['lag'] + s.r.normal(0, T['hum']); e = s.t(n[0] + n[1]) + T['lag']
            o.append((max(a, 0), max(.06, (e - a) * legato), n[2], n[3] * (1 + s.r.normal(0, T['velh'])), *n[4:]))
        y = line(o, voice, s.N / SR, seed=seed, **k); s.put(tk, 0, y, pan)

    def pump(s, names, beats, depth=-8, rel=.6):
        """everybody ducks when the kick comes through. rel in beats"""
        t = np.arange(0, s.len, .002); g = np.zeros(len(t)); r = rel * s.spb
        for b in beats:
            u = (t - s.t(b) + .006) % s.len; g = np.minimum(g, depth * np.clip(u / .006, 0, 1) * np.clip(1 - (u - .03) / r, 0, 1) ** 1.5)
        for n in names: s.tr[n]['auto'] = (t, db(g) * (np.interp(t, *s.tr[n]['auto']) if s.tr[n]['auto'] else 1))

    def ride(s, name, *pts):
        """hand on the fader: (beat, dB) points"""
        s.tr[name]['auto'] = ([s.t(b) for b, _ in pts], [db(g) for _, g in pts])

    def render(s, target=-18., ceil=-2.0, glue=(-20, 2.0), report=False, shape=None):
        out = np.zeros((s.L if s.loop else s.N, 2)); bus = {k: np.zeros_like(out) for k in s.verbs}; s.stems = {}
        for name, T in s.tr.items():
            x = T['buf']
            if not np.abs(x).max(): continue
            if s.loop: y = x[:s.L].copy(); y[:s.N - s.L] += x[s.L:]
            else: y = x
            two = (lambda f: f(np.concatenate([y, y]))[len(y):]) if s.loop else (lambda f: f(y))
            if T['fx']: y = two(T['fx'])
            if T['lo']: y = two(lambda z: filt(z, T['lo']))
            if T['hi']: y = two(lambda z: filt(z, None, T['hi']))
            for e in T['eq']: y = two(lambda z: peak(z, *e))
            y = y * db(T['level'] - lufs(y))
            if T['auto'] is not None: y = y * np.interp(np.arange(len(y)) / SR, *T['auto'])[:, None]
            out += y; s.stems[name] = y
            for k, g in T['sends'].items(): bus[k] += y * db(g)
        for k, x in bus.items():
            ir = s.verbs[k]
            if s.loop:       # circular convolution: the tail comes back round to bar one
                w = np.zeros((s.L, 2)); q = ir[:s.L]; w[:len(q)] = q
                N = s.L; wet = np.stack([irfft(rfft(x[:, c]) * rfft(w[:, c]), N) for c in (0, 1)], 1)
            else:
                N = next_fast_len(len(x) + len(ir)); wet = np.stack([irfft(rfft(x[:, c], N) * rfft(ir[:, c], N), N)[:len(x)] for c in (0, 1)], 1)
            out += wet; s.stems['~' + k] = wet
        if shape is not None: out = out * np.interp(np.arange(len(out)) / SR, *shape)[:, None]
        out = filt(np.concatenate([out, out]) if s.loop else out, 32)[-len(out):]
        out = peak(out, 6500, s.air, .5) if not s.loop else peak(np.concatenate([out, out]), 6500, s.air, .5)[-len(out):]      # a little daylight for phone speakers
        out *= db(-18 - lufs(out)); out = comp(out, *glue); out = np.tanh(out * 1.15) / 1.15
        for _ in range(3): out *= db(target - lufs(out)); out = limit(out, ceil, s.loop)
        if report:
            print(f'  {s.len}s bpm {s.bpm:.2f}  LUFS {lufs(out):.1f}  peak {20*np.log10(np.abs(out).max()):.1f}')
            for k, v in s.stems.items(): print(f'    {k:10s} {lufs(v):6.1f}')
        return out
