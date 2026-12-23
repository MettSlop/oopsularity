"""Every bonk, rip, honk and hum, plus the ambiences. SFX[name]() -> mono float at SR. Loops are circular."""
import numpy as np
from synth import *
from places import harp
import theme as T


def curve(sec, *pts):
    """piecewise curve through (time 0..1, value)"""
    x, y = zip(*pts); return np.interp(np.linspace(0, 1, n_(sec)), x, y)
def tone(f, shape=None):
    """phase-accumulated oscillator from a frequency curve; shape = harmonic amplitudes"""
    ph = np.cumsum(f) / SR; return sum(a * np.sin(PI2 * k * ph) for k, a in enumerate(shape or [1], 1))
def en(x, a=.003, d=8.): t = np.arange(len(x)) / SR; return x * np.clip(t / a, 0, 1) * np.exp(-t * d)
def nz(sec, seed): return np.random.default_rng(seed).standard_normal(n_(sec))
def verb(x, t60=.5, wet=.18, seed=1):
    ir = room(t60, .006, 1, .5, 6, .01, lo=250, seed=seed)[:, 0]; N = len(x) + len(ir); return np.pad(x, (0, len(ir))) + wet * conv(np.pad(x, (0, len(ir))), ir)[:N]
def cnoise(sec, shape, seed=0):
    """noise that is periodic over sec, spectrum drawn by shape(f)"""
    N = n_(sec); f = np.fft.rfftfreq(N, 1 / SR); r = np.random.default_rng(seed)
    x = np.fft.irfft(shape(f) * np.exp(1j * r.uniform(0, PI2, len(f))), N); return x / x.std()
def cyc(sec, k, ph=0): return np.sin(PI2 * k * np.arange(n_(sec)) / n_(sec) + ph)
def voice(f, vows, breath=.05, q=8, seed=1, rough=0.):
    """mouth: f0 curve + [(time 0..1, vowel)]"""
    n = len(f); r = np.random.default_rng(seed); u = np.linspace(0, 1, n)
    jit = f * (1 + .012 * filt(r.standard_normal(n), None, 40) * 12 + rough * .25 * np.sign(np.sin(PI2 * np.cumsum(f) / 2 / SR)))
    x = saw(np.cumsum(jit) / SR) + breath * r.standard_normal(n)
    tr = np.stack([np.interp(u, [v[0] for v in vows], [VOW[v[1]][i] for v in vows]) for i in range(3)], 1)
    return formant(x, tr, q)


# ---- interface: little wooden, plastic, paper things
def ui_tap(): return mix(wood(86, .7, 1, .04), (.0, en(nz(.03, 1), .001, 180) * .15))
def ui_open(): return verb(mix(marimba(72, .3, .6), (.055, marimba(79, .3, .7)), (0, fade(filt(nz(.16, 2), 900, 5000) * curve(.16, (0, 0), (.5, .25), (1, 0))))), .3, .12)
def ui_close(): return verb(mix(marimba(79, .3, .6), (.055, marimba(72, .3, .6)), (0, fade(filt(nz(.12, 3), 600, 3000) * curve(.12, (0, .2), (1, 0))))), .3, .12)
def ui_no():
    k = lambda f: en(np.tanh(3 * tone(np.full(n_(.16), f), [1, .5, .5, .3, .2])) * .4, .004, 14)
    return mix(filt(k(156), 120, 2600), (.13, filt(k(147), 120, 2200)), (0, bucket(.5)), (.13, bucket(.5, 1)))
def till(m, v=.8): return modes(1.0, hz(m) * np.array([1, 2.76, 5.4, 8.9]), np.array([1, .5, .3, .1]) * v * .4, [.9, .5, .25, .1])
def buy(): return mix(wood(74, .7, 1, .05), (.05, filt(nz(.05, 4), 1500, 7000) * .3 * np.exp(-tt(.05) * 50)), (.09, till(91)), (.095, till(98, .5)), (.09, metal('coin', .5, 2, .3)))
def place(): return mix(kick(.9, 75, 120, .09, .8), bucket(.9), (.012, wood(62, .5, 1, .08)), (.07, metal('pan', .16, 2, .25)), (.02, swish(.13, .35, 1, 700, 5000, .1)))
def pickup(): return mix(fade(tone(curve(.13, (0, 260), (1, 640)), [1, .3, .1]) * curve(.13, (0, .1), (.6, .45), (1, 0))), (.0, swish(.12, .4, 2, 1200, 7000)), (.10, wood(84, .5, 1, .04)))
def sell(): return mix(swish(.2, .5, 1, 700, 6000), (.10, till(86, .7)), (.19, till(79, .6)), *[(.24 + .07 * i, metal('coin', .5 - .08 * i, i, .3)) for i in range(4)])
# ---- cables and tape
def cable_grab(): return mix(fade(tone(curve(.11, (0, 170), (.6, 330), (1, 300)), [1, .5, .35, .15]) * curve(.11, (0, 0), (.2, .4), (1, 0))), (.0, filt(nz(.05, 5), 700, 4000) * np.exp(-tt(.05) * 70) * .4))
def cable_plug(): return mix((0, filt(nz(.07, 6), 1500, 8000) * curve(.07, (0, 0), (.8, .3), (1, 0))), (.065, wood(70, 1, 1, .035)), (.065, kick(.7, 110, 160, .05, 1)), (.075, tone(np.full(n_(.32), 120), [.3, .2, .3, .1, .2, .1]) * np.exp(-tt(.32) * 16) * .7), (.09, till(95, .35)))
def cable_pop(): return mix(en(tone(curve(.12, (0, 280), (.3, 900), (1, 1300))), .001, 34) * .9, (0, filt(nz(.03, 7), 900, 6000) * np.exp(-tt(.03) * 130) * .6), (.10, fade(tone(260 * (1 + .25 * np.sin(PI2 * 17 * tt(.28)) * np.exp(-tt(.28) * 8)), [1, .3]) * np.exp(-tt(.28) * 11) * .3)))
def coin(): return mix(metal('coin', .8, 3, .4) * .7, till(96, .45), (.06, till(103, .55)))
def coins_big():
    r = np.random.default_rng(5); return verb(mix(*[(.9 * (i / 26) ** 1.25 + r.uniform(0, .02), (metal('coin', .4 + .5 * r.random(), int(r.integers(9)), .35) if i % 3 else till(float([91, 96, 98, 103, 108][i // 3 % 5]), .45))) for i in range(26)], (.92, till(108, .8)), (0, swish(.3, .5, 3, 2500, 9000))), .5, .12)
def tape(sec, f0, f1, seed):
    """stick-slip: thousands of tiny glue snaps, speeding up, through a cardboard roll, then the SNAP"""
    r = np.random.default_rng(seed); N = n_(sec); u = np.linspace(0, 1, N); rate = (f0 + (f1 - f0) * u ** .8) * (1 + .35 * filt(r.standard_normal(N), None, 18) * 20)
    ph = np.cumsum(np.maximum(rate, 60)) / SR; clicks = np.zeros(N); clicks[np.where(np.diff(np.floor(ph)) > 0)[0]] = 1; clicks *= r.uniform(.3, 1.5, N)
    x = conv(clicks, np.pad(modes(.012, [1250, 2300, 3900, 6100], [1, .9, .8, .6], [.006, .005, .004, .003]), (0, 50))) * 1.2 + .55 * filt(r.standard_normal(N), 1800, 9000) * (.5 + .5 * (clicks > 0)) * .5
    fc = 900 + 3300 * u ** 1.4; y = .7 * svf(x, fc, 2.2, 1) + .5 * filt(x, 2500, 11000) + .35 * filt(x, 250, 900)
    y *= curve(sec, (0, 0), (.06, .75), (.8, 1), (.97, 1.1), (1, .3)) * (1 + .3 * filt(r.standard_normal(N), None, 25) * 15); y /= np.abs(y).max()
    snap = mix(en(nz(.05, seed + 1), .0005, 110) * .9, wood(80, .9, 1, .03), kick(.5, 140, 200, .04, 1))
    return mix(fade(y * .8), (sec - .008, snap), (sec + .05, swish(.08, .35, seed, 900, 4000, .2)))          # and pat it down
def tape1(): return tape(.30, 260, 900, 11)
def tape2(): return tape(.42, 180, 760, 22)
def tape3(): return mix(tape(.20, 340, 700, 33)[:n_(.2)], (.24, tape(.30, 300, 1200, 34)))
def ratchet(n, m, seed): return mix(*[(.048 * i + .004 * (i % 2), mix(wood(m + i * .4, .6, i % 5, .02), metal('pan', .28, 3, .12))) for i in range(n)])
def wrench1(): return mix(ratchet(5, 88, 1), (.27, metal('pipe', .5, 1, .4)), (.27, wood(72, .6, 1, .03)))
def wrench2(): return mix(metal('pan', .5, 4, .2), (.10, ratchet(4, 91, 2)), (.32, metal('pipe', .4, 3, .4)))
def fix_done(): return verb(mix(wood(79, .7), (.07, toy(79, .2, .7)), (.15, toy(84, .2, .8)), (.23, toy(88, .5, .9)), (.23, till(100, .35))), .5, .15)
# ---- things going wrong
def fire_loop():
    L = loop_len(2.4); y = .5 * cnoise(L, lambda f: (f > 60) / np.maximum(f, 80) ** .9 * np.exp(-f / 900), 1) * (1 + .35 * cyc(L, 7) + .25 * cyc(L, 16, 1)) * .4 + .10 * cnoise(L, lambda f: np.exp(-((f - 4000) / 3000) ** 2), 2) * (1 + .5 * cyc(L, 11))
    r = np.random.default_rng(3)
    for i in range(46):
        k = r.integers(len(y)); c = en(nz(.02, i), .0004, r.uniform(200, 500)) * r.uniform(.2, .9) ** 2 * 1.5; y[np.arange(k, k + len(c)) % len(y)] += c
    return y
def extinguish():
    x = nz(1.15, 4); u = np.linspace(0, 1, len(x)); y = svf(x, 5200 - 2600 * u, .8, 1) * .7 + .3 * filt(x, 300, 1500)
    return mix(y * curve(1.15, (0, 0), (.03, 1), (.55, .8), (.75, .25), (1, 0)) * (1 + .2 * np.sin(PI2 * 27 * tt(1.15))) * .5, wood(76, .5), (1.0, fade(tone(curve(.16, (0, 900), (1, 420)), [1, .3])) * curve(.16, (0, 0), (.3, .1), (1, 0))))
def zap():
    r = np.random.default_rng(9); sec = .38; N = n_(sec); g = np.repeat(r.random(N // 300 + 1) > .35, 300)[:N] * 1.0; b = np.tanh(4 * tone(100 * (1 + .1 * drift(N, 40)), [1, .7, .6, .5, .4, .4]))
    return fade((filt(b * nz(sec, 8), 900, 9000) * .5 + .4 * filt(b, 200, 5000)) * g * np.exp(-tt(sec) * 7) + en(nz(sec, 7), .0005, 60) * .7)
def breaker(): return mix(wood(58, 1, 1, .06), kick(1, 70, 190, .1, 1.2), metal('pipe', .5, 2, .5), (.05, fade(tone(curve(.7, (0, 118), (.3, 105), (1, 24)), [.5, .4, .35, .3, .2, .2]) * curve(.7, (0, .7), (1, 0)))))
def explosion_small():
    x = nz(1.2, 12); t = tt(1.2); y = svf(x, 180 + 5200 * np.exp(-t * 11), .8, 0) * np.exp(-t * 4.4) * 1.6
    return np.tanh(1.7 * mix(y, kick(1, 42, 220, .35, 1), *[(.3 + .13 * i + .02 * (i % 3), metal(['lid', 'pan', 'bottle', 'coin'][i % 4], .45 - .06 * i, i, .4)) for i in range(5)])) * .8
def alarm():
    y = np.concatenate([fade(np.tanh(2 * tone(np.full(n_(.21), f), [1, .1, .45, .05, .2])) * .5, .008, .03) for f in (740, 587) * 2]); return verb(filt(y, 400, 5000), .4, .15)
def ding_toast(): return mix(filt(nz(.02, 1), 800, 5000) * .3, (.0, metal('pipe', .45, 5, .25)), (.02, en(tone(curve(.2, (0, 160), (1, 420)), [1, .3]), .004, 14) * .4), (.09, till(100, 1.0)), (.09, till(100.08, .5)))
# ---- the cast
def blip(p0, p1, v0, v1, sec, seed):
    f = curve(sec, (0, p0), (.35, p1), (1, p1 * .94)); y = voice(f, [(0, v0), (.45, v1), (1, v1)], .03, 9, seed); y = .75 * y / np.abs(y).max() + .16 * np.sign(tone(f * 2)) * .6
    y = np.tanh(2.2 * peak(filt(y, 320, 4200), 1500, 5, 1)); return fade(y * curve(sec, (0, 0), (.1, 1), (.65, .85), (1, 0)), .003, .02) * .6            # through a toaster's speaker
def crumb_blip1(): return blip(300, 360, 'w', 'a', .105, 1)
def crumb_blip2(): return blip(400, 340, 'i', 'u', .095, 2)
def crumb_blip3(): return blip(330, 430, 'e', 'i', .10, 3)
def crumb_blip4(): return blip(380, 300, 'a', 'o', .12, 4)
def crumb_blip5(): return blip(350, 520, 'u', 'i', .13, 5)
def chitter(n, f0, seed, rate=.052):
    r = np.random.default_rng(seed); o = []
    for i in range(n):
        s = rate * r.uniform(.75, 1.15); f = f0 * (1 + .14 * np.sin(i * 1.3)) * r.uniform(.93, 1.07); c = curve(s, (0, f * .8), (.4, f * 1.3), (1, f * .85))
        o.append((i * rate * 1.25 + r.uniform(0, .008), fade(voice(c, [(0, 'u'), (.5, 'ae'), (1, 'u')], .35, 5, seed + i, .5) * curve(s, (0, 0), (.25, 1), (1, 0)) * r.uniform(.6, 1))))
    return filt(mix(*o), 350, 8000)
def rac_chitter1(): return chitter(5, 520, 1)
def rac_chitter2(): return mix(chitter(3, 600, 7), (.24, fade(voice(curve(.2, (0, 500), (.3, 980), (1, 700)), [(0, 'u'), (.4, 'i'), (1, 'e')], .2, 6, 3, .2) * curve(.2, (0, 0), (.2, 1), (1, 0)))))
def rac_chitter3(): return chitter(9, 430, 12, .043)
def pigeon_coo():
    def coo(sec, a, b, seed): f = curve(sec, (0, a), (.4, b), (1, a * .92)); return fade((tone(f, [1, .22, .06]) + .05 * filt(nz(sec, seed), 300, 900)) * (1 + .45 * np.sin(PI2 * 26 * tt(sec))) * curve(sec, (0, 0), (.25, 1), (.75, .8), (1, 0)), .01, .04) * .5
    return mix(coo(.17, 300, 345, 1), (.21, coo(.42, 330, 415, 2)), (.70, coo(.26, 320, 350, 3)))
def goose_honk():
    def h(sec, f, s): c = curve(sec, (0, f * .72), (.12, f), (.6, f * .97), (1, f * .66)); y = voice(c, [(0, 'o'), (.2, 'ae'), (1, 'o')], .12, 4, s, .35); return fade(np.tanh(2.5 * y / np.abs(y).max()) * curve(sec, (0, 0), (.08, 1), (.7, .8), (1, 0)), .003, .03) * .7
    return verb(mix(h(.20, 415, 1), (.27, h(.34, 450, 2))), .5, .14)
def capy_hum(): f = curve(1.0, (0, 118), (.3, 132), (.7, 126), (1, 98)); return fade(filt(voice(f, [(0, 'u'), (.5, 'o'), (1, 'u')], .05, 5, 4), 80, 1100) * curve(1.0, (0, 0), (.15, 1), (.7, .8), (1, 0)), .02, .1) * .8
def possum_scream():
    s = 1.0; f = curve(s, (0, 420), (.08, 900), (.3, 1120), (.75, 980), (.9, 700), (1, 380)) * (1 + .05 * np.sin(PI2 * 9 * tt(s)))
    y = voice(f, [(0, 'e'), (.15, 'a'), (.8, 'ae'), (1, 'o')], .45, 4, 9, .3); return verb(np.tanh(3 * y / np.abs(y).max()) * curve(s, (0, 0), (.04, .9), (.7, 1), (1, 0)) * .6, .8, .2)
def shark(seq, seed):                                   # smooth, moneyed, underwater
    o = []; t = 0
    for i, (sec, a, b, v0, v1) in enumerate(seq):
        y = voice(curve(sec, (0, a), (.5, b), (1, b * .85)), [(0, 'w'), (.3, v0), (.8, v1), (1, 'w')], .06, 7, seed + i); o.append((t, fade(y / np.abs(y).max() * curve(sec, (0, 0), (.2, 1), (.75, .8), (1, 0)), .01, .03))); t += sec * .92
    y = mix(*o); w = 1 + .22 * np.sin(PI2 * 6.5 * np.arange(len(y)) / SR); y = filt(y * w, 90, 2400)
    for i in range(4): b = .06 + i * t / 4; y = mix(y, (b, en(tone(curve(.07, (0, 380 + 90 * i), (1, 980 + 130 * i))), .004, 30) * .16))
    return y * .7
def shark_talk1(): return shark([(.20, 105, 120, 'a', 'o'), (.15, 122, 112, 'i', 'e'), (.34, 118, 88, 'a', 'u')], 1)
def shark_talk2(): return shark([(.16, 98, 110, 'o', 'e'), (.14, 118, 125, 'e', 'i'), (.17, 120, 105, 'a', 'a'), (.36, 112, 150, 'o', 'a')], 5)
def phone_ring():
    t = tt(.42); r = (modes(.42, [1480, 1871, 3920, 5210], [1, .8, .35, .2], [3, 3, 1, .6]) * (.35 + .65 * np.abs(np.sin(np.pi * 21 * t)) ** .6) + .1 * filt(nz(.42, 1), 2000, 6000) * (np.sin(PI2 * 21 * t) > .7)) * .35
    return verb(mix(fade(r, .003, .02), (.52, fade(r, .003, .05))), .5, .15)
# ---- hooray / oh no
def levelup(): return verb(mix(*[(.075 * i, mix(toy(m, .25, .7), pizz(m - 12, .25, .6) * .6)) for i, m in enumerate((67, 72, 76, 81))], (.33, toy(84, .7, .95)), (.33, toy(76, .7, .6)), (.33, till(108, .3)), (.33, swell(.01, .3, 1, .4))), .6, .15)
def stage_up():
    """climb, gasp, trip, ta-daaa"""
    b = lambda m, d, v=.85: synbrass(m, d, v, .012, .10, 3000, .10); p = []
    for t, d, m in [(0, .15, 67), (.17, .15, 72), (.34, .15, 76), (.51, .34, 81), (.87, .17, 79), (1.20, .13, 75)]: p += [(t, b(m, d)), (t, toy(m + 12, d, .5) * .6), (t, b(m - 12, d, .6) * .5)]
    p += [(1.34, b(m, 1.05, .8) * g) for m, g in ((76, .9), (72, .6), (67, .6), (84, .9), (60, .6))] + [(1.34, line([(0, 1.05, 84, .8)], 'brass', 1.3) * .8), (1.34, toy(96, .8, .7)), (1.34, kick(1, 50, 120, .3)), (1.34, metal('cym', .8, 1, 1.3) * .8), (1.34, upright(36, 1.0, .9))]
    p += [(.51, bucket(.9)), (0, bucket(.7)), (.51, metal('lid', .4, 1, .5)), (.87, bucket(.6)), (1.20, wood(80, .6)), (1.02, huff(1.0, .16))] + [(1.36 + .055 * i, till(float(x), .22)) for i, x in enumerate((84, 88, 91, 96, 100, 103))]
    return verb(mix(*p), 1.1, .16)
def train_good(): return verb(mix(marimba(76, .3, .7), (.07, marimba(81, .3, .8)), (.07, till(105, .3))), .4, .12)
def train_bad(): return mix(fade(np.concatenate([line([(0, .13, 70, .8)], 'mute', .16), line([(0, .30, 65.6, .8, 1.2)], 'mute', .42)]), .003, .03), (.0, bucket(.4)), (.16, bucket(.5, 1)))
def knob(): return mix(wood(94, .6, 1, .018), en(nz(.02, 1), .0004, 300) * .3)
def whoosh(): s = .42; return fade(svf(nz(s, 6), curve(s, (0, 350), (.55, 2600), (1, 500)), 1.3, 1) * curve(s, (0, 0), (.5, 1), (1, 0)) ** 1.5, .01, .05)
def pawstep(seed, f): return mix(kick(.6, f, 60, .035, .7, seed), en(filt(nz(.07, seed), 350, 2600), .003, 60) * .5, (.018, en(filt(nz(.03, seed + 9), 3000, 9000), .001, 170) * .18))
def step1(): return pawstep(1, 118)
def step2(): return pawstep(2, 104)
def step3(): return pawstep(3, 130)
def thunder():
    s = 3.0; t = tt(s); x = nz(s, 20); e = sum(a * np.exp(-np.maximum(t - o, 0) * d) * np.clip((t - o) / .05, 0, 1) for o, a, d in ((0, 1, 5), (.35, .8, 2.2), (.9, .6, 1.8), (1.5, .3, 2)))
    return fade(np.tanh(1.8 * (svf(x, 110 + 1500 * np.exp(-t * 3), .8, 0) * 2.6 * e + filt(x, 40, 300) * e)) * .8, .005, .6)
def hype(): return verb(mix(*[(.045 * i, synbrass(m, .10, .5 + .04 * i, .006, .05, 4200, .12) * .8) for i, m in enumerate((60, 64, 67, 72, 76, 79, 84, 88))], *[(.38, synbrass(m, .42, .85, .008, .12, 4500, .13) * .7) for m in (72, 76, 79, 84)], (.38, clap(.9)), (.38, kick(.9)), (0, swell(.38, .7, 2, .2))), .6, .13)
def wind_down():
    s = 1.7; f = curve(s, (0, 330), (.25, 270), (.6, 130), (1, 34)); y = svf(saw(np.cumsum(f) / SR) + .5 * saw(np.cumsum(f * 1.506) / SR), 300 + f * 6, 1.5, 0) * curve(s, (0, 0), (.02, .8), (.7, .7), (1, 0))
    k = np.cumsum(curve(s, (0, 26), (1, 3))) / SR; c = np.zeros(len(y)); c[np.where(np.diff(np.floor(k)) > 0)[0]] = 1; return fade(.45 * y + conv(c, np.pad(wood(74, .7, 1, .03), (0, len(c)))[:len(c)]) * .7, .01, .1)
def singularity_hit():
    s = 3.4; t = tt(s); r = np.random.default_rng(3); y = kick(1, 34, 320, 1.1, .8); y = np.pad(y, (0, max(0, len(t) - len(y))))[:len(t)]
    ch = sum(synbrass(m, 1.5, .8, .02, 1.4, 5200, .16)[:len(t)] for m in (48, 55, 60, 67, 74, 81)) / 3
    return np.tanh(1.3 * mix(y, ch, metal('gong', .8, 1, 3.3) * .8, timp(29, .9), en(filt(nz(1.2, 2), 200, 9000), .001, 5) * .5, *[(.15 + .1 * i, celesta(float(m), 1.4, .5) * .45) for i, m in enumerate((79, 84, 88, 93, 96, 100, 105))])) * .8


# (max momentary loudness target LUFS). quiet = constant company, loud = events
SFX = [(ui_tap, -26), (ui_open, -23), (ui_close, -24), (ui_no, -22), (buy, -19), (place, -18), (pickup, -22), (sell, -19), (cable_grab, -23), (cable_plug, -18), (cable_pop, -18), (coin, -22), (coins_big, -18),
       (tape1, -18), (tape2, -18), (tape3, -18), (wrench1, -20), (wrench2, -20), (fix_done, -18), (fire_loop, -23), (extinguish, -19), (zap, -18), (breaker, -17), (explosion_small, -15), (alarm, -19), (ding_toast, -18),
       (crumb_blip1, -22), (crumb_blip2, -22), (crumb_blip3, -22), (crumb_blip4, -22), (crumb_blip5, -22), (rac_chitter1, -21), (rac_chitter2, -21), (rac_chitter3, -21), (pigeon_coo, -21), (goose_honk, -16), (capy_hum, -21),
       (possum_scream, -16), (shark_talk1, -20), (shark_talk2, -20), (phone_ring, -20), (levelup, -17), (stage_up, -15), (train_good, -20), (train_bad, -19), (knob, -27), (whoosh, -22), (step1, -29), (step2, -29), (step3, -29),
       (thunder, -17), (hype, -17), (wind_down, -19), (singularity_hit, -13)]


# ---------------------------------------------------------------- ambiences: 20 s, circular, stereo
def bed(sec, *layers):
    """layers of (gain dB, spectrum fn, modulation array or 1), decorrelated left/right"""
    o = np.zeros((n_(sec), 2))
    for i, (g, sh, mod) in enumerate(layers):
        for c in (0, 1): o[:, c] += db(g) * cnoise(sec, sh, 100 + i * 2 + c) * mod
    return o
def drop(o, t, x, pan=0, g=1.):
    i = (int(t * SR) + np.arange(len(x))) % len(o); a = (pan + 1) * np.pi / 4; o[i, 0] += x * g * np.cos(a) * 1.41; o[i, 1] += x * g * np.sin(a) * 1.41
def wet(o, t60, amt, seed):
    ir = room(t60, .02, 1, .5, 6, .02, lo=200, hi=7000, seed=seed)[:len(o)]; w = np.zeros_like(o); w[:len(ir)] = ir
    return o + amt * np.stack([irfft(rfft(o[:, c]) * rfft(w[:, c]), len(o)) for c in (0, 1)], 1)
def pink(lo, hi): return lambda f: 1 / np.sqrt(np.maximum(f, 20)) * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * np.exp(-(f / hi) ** 2)
def plip(f0, sec=.05, up=.7): return fade(np.sin(PI2 * np.cumsum(f0 * (1 + up * tt(sec) / sec)) / SR) * np.exp(-tt(sec) * 70), .0008)


def amb_alley(L=loop_len(20)):
    r = np.random.default_rng(1)
    o = bed(L, (-30, pink(900, 9000), 1 + .12 * cyc(L, 3) + .08 * cyc(L, 7, 1)), (-31, pink(50, 260), 1 + .5 * cyc(L, 1) + .3 * cyc(L, 3, 2)), (-37, pink(300, 1100), np.clip(cyc(L, 2, 4), 0, 1) ** 2))
    for i in range(420): drop(o, r.uniform(0, L), en(nz(.012, i), .0004, r.uniform(300, 700)), r.uniform(-1, 1), .05 * r.uniform(.2, 1) ** 2)
    for i in range(70): drop(o, r.uniform(0, L), plip(r.uniform(900, 2600)), r.uniform(-.9, .9), .035 * r.uniform(.3, 1))
    for k in np.arange(0, L, L / 26): drop(o, k + r.uniform(-.04, .04), mix(plip(1150, .06), metal('lid', .25, 2, .3) * .25), .6, .09 * r.uniform(.6, 1))      # gutter onto a lid
    o += .007 * filt(np.sign(cyc(L, 2000)) * 1.0, 200, 1800)[:, None] * (1 + .3 * cyc(L, 40))[:, None]                                                         # kebab-shop sign, 100 Hz buzz
    return wet(o, .9, .10, 4)
def amb_laundry(L=loop_len(20)):
    o = bed(L, (-33, pink(60, 420), 1 + .25 * cyc(L, 36)), (-35, pink(300, 1400), .45 + .55 * np.clip(cyc(L, 18), 0, 1) ** 1.5), (-43, pink(1500, 6000), 1))
    o += (.010 * cyc(L, 2000) + .006 * cyc(L, 4000, 1) + .006 * cyc(L, 960) * (1 + .4 * cyc(L, 36)))[:, None]
    r = np.random.default_rng(2)
    for i in range(18): drop(o, i * L / 18 + .1, bucket(.6, i % 5), -.3, .045); drop(o, i * L / 18 + .1 + L / 36 * r.uniform(.8, 1.1), wood(64 + r.integers(4), .5, i % 5), -.35, .03 * r.uniform(.3, 1))
    for t in (3.1, 3.5, 12.7): drop(o, t, metal('coin', .5, int(t), .3), .5, .035)
    return wet(o, .8, .10, 5)
def amb_pool(L=loop_len(20)):
    r = np.random.default_rng(3); o = bed(L, (-36, pink(80, 500), 1 + .3 * cyc(L, 2)), (-41, pink(500, 2200), 1 + .4 * cyc(L, 3, 1))); o += (.006 * cyc(L, 1180) * (1 + .5 * cyc(L, 9)) + .004 * cyc(L, 2366))[:, None]
    for i in range(17): t = r.uniform(0, L); p = r.uniform(-.9, .9); f = r.uniform(700, 1900); drop(o, t, plip(f, .08, .9), p, .11 * r.uniform(.3, 1)); drop(o, t + .11, plip(f * 1.3, .05), p, .04)
    drop(o, 8.3, metal('pipe', .6, 2), -.7, .03); drop(o, 16.9, metal('gong', .5, 2, 2.), .6, .02)
    return wet(o, 3.6, .55, 6)
def amb_lab(L=loop_len(20)):
    o = bed(L, (-31, pink(120, 900), 1 + .05 * cyc(L, 2)), (-37, pink(900, 5000), 1), (-40, lambda f: np.exp(-((f - 1700) / 60) ** 2) + .6 * np.exp(-((f - 2560) / 60) ** 2), 1 + .3 * cyc(L, 5)))
    o += (.008 * cyc(L, 1000) + .005 * cyc(L, 2000) + .003 * cyc(L, 4002))[:, None]; r = np.random.default_rng(4)
    for t0 in (1.2, 6.4, 13.8):
        for j in range(r.integers(5, 10)): drop(o, t0 + j * .085 + r.uniform(0, .02), en(nz(.015, j), .0005, 280), .5, .05 * r.uniform(.4, 1))                    # disk having thoughts
    for t, m in ((4.6, 88), (4.72, 88), (11.2, 93), (17.5, 81), (17.62, 86)): drop(o, t, en(tone(np.full(n_(.07), float(hz(m))), [1, .1, .1]), .004, 24), -.6, .022)
    drop(o, 9.1, tape(.3, 260, 700, 3), .7, .012)
    return wet(o, .7, .12, 7)
def amb_moon(L=loop_len(20)):
    o = bed(L, (-33, pink(35, 170), 1 + .4 * cyc(L, 1)), (-44, lambda f: np.exp(-((f - 620) / 160) ** 2), .5 + .5 * cyc(L, 1, 2)), (-46, lambda f: np.exp(-((f - 1300) / 200) ** 2), .5 + .5 * cyc(L, 2, 1)))
    for k, a, m in ((1100, .010, 1), (1652, .006, 2), (2204, .004, 3), (3300, .0025, 2)): o += a * np.stack([cyc(L, k) * (.6 + .4 * cyc(L, m)), cyc(L, k + 2, 1) * (.6 + .4 * cyc(L, m, 2))], 1)
    r = np.random.default_rng(5)
    for t in (2.2, 7.9, 14.6): drop(o, t, celesta(float(r.choice([93, 98, 100])), 1.5, .4), r.uniform(-.8, .8), .02)
    for t in (5.0, 15.0):                                                                                                                                     # somebody breathing in a fishbowl
        for d, i in ((0, True), (1.5, False)): h = huff(.8, 1.2, i, int(t)); drop(o, t + d, filt(h, 200, 1500), .1, .10)
    return wet(o, 4.0, .3, 8)


AMB = dict(amb_alley=(amb_alley, -33), amb_laundry=(amb_laundry, -34), amb_pool=(amb_pool, -34), amb_lab=(amb_lab, -35), amb_moon=(amb_moon, -36))
