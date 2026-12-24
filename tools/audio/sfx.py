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


# ---------------------------------------------------------------- second sprite: the endgame megaprojects
def spin(L, partials, wob=0):
    """steady partials locked to the loop: (Hz, amp, tremolo turns, depth)"""
    return sum(a * cyc(L, round(f * L), i * 1.7) * (1 - d + d * (.5 + .5 * cyc(L, k, i))) for i, (f, a, k, d) in enumerate(partials))
def clank(m, seed, f):
    return verb(mix((0, ratchet(3, 78, seed)), (.17, kick(1, f, 170, .16, 1)), (.17, metal('pipe', .9, seed, 1.0)), (.172, metal('lid', .55, seed, .7)), (.175, modes(.8, hz(m) * np.array([1, 2.32, 4.25, 6.6]), [.5, .35, .2, .1], [.8, .5, .3, .15])), (.36, metal('pan', .25, seed, .3))), .9, .2)
def build_clank1(): return clank(43, 1, 58)
def build_clank2(): return clank(40, 2, 50)
def build_clank3(): return clank(46, 4, 64)
def build_done():
    p = [(0, metal('pipe', .5, 1, .5)), (.0, ratchet(4, 74, 3)), (.27, kick(1, 40, 240, .4, 1.2)), (.27, bucket(1)), (.27, metal('gong', .7, 1, 2.0) * .7), (.27, metal('lid', .8, 2, 1.)), (.27, upright(36, 1.2, .9))]
    for t, d, m in ((.55, .14, 67), (.69, .14, 72), (.83, .14, 76), (.97, .95, 81)): p += [(t, toy(m, d, .8)), (t, synbrass(m - 12, d, .6, .02, .3, 2600, .1) * .6)]
    p += [(.97, synbrass(m, .95, .6, .02, .3, 2600, .1) * .5) for m in (53, 60, 65, 72)] + [(.97, till(105, .3))]
    return verb(mix(*p), 1.2, .18)
def plasma_loop():
    L = loop_len(3); y = spin(L, [(55, .55, 1, .2), (82.5, .3, 2, .4), (110, .5, 1, .3), (110.67, .4, 3, .3), (165, .28, 2, .5), (220, .22, 3, .5), (221, .16, 1, .5), (330, .10, 4, .6), (440, .05, 5, .7)])
    y = np.tanh(1.2 * y) + .10 * cnoise(L, lambda f: np.exp(-((f - 420) / 260) ** 2), 1) * (1 + .5 * cyc(L, 6)); return y + .018 * cnoise(L, lambda f: np.exp(-((f - 3200) / 1500) ** 2), 2) * (1 + .7 * cyc(L, 12))
def plasma_charge():
    s = 2.0; f = 55 * 2 ** (curve(s, (0, 0), (1, 1)) ** 1.6 * 2.6); u = np.linspace(0, 1, n_(s)); ph = np.cumsum(f) / SR
    y = svf(saw(ph) + saw(ph * 1.503) * .6 + saw(ph * 2.007) * .4, 180 + 3800 * u ** 2.2, 1.6, 0) * (.2 + .8 * u) * (1 - .45 * u + .45 * u * np.sin(PI2 * np.cumsum(5 + 22 * u ** 2) / SR))
    return fade(.5 * y + .35 * svf(nz(s, 3), 400 + 5000 * u ** 2, 1.5, 1) * u ** 2, .03, .03)
def plasma_ignite():
    s = 2.6; t = tt(s); w = np.clip(t / .16, 0, 1) ** 2 * np.exp(-np.maximum(t - .16, 0) * 1.9)
    y = svf(nz(s, 8), 130 + 2200 * w ** 1.3, .7, 0) * w * 1.5 + np.sin(PI2 * np.cumsum(36 + 70 * np.exp(-t * 5)) / SR) * w * 1.1
    ch = sum(choir(m, 1.1, .6, 'a', .35, 1.1)[:len(t)] for m in (57, 64, 69, 73)) + sum(strings(m, 1.1, .6, .3, 1.1)[:len(t)] for m in (45, 52, 76, 81)) * .7
    return verb(np.tanh(mix(y, (.10, ch * .5), *[(.35 + .09 * i, celesta(float(m), 1.2, .4) * .35) for i, m in enumerate((81, 88, 93, 97, 100))])), 1.6, .22)
def plasma_fail():
    s = 1.5; f = curve(s, (0, 310), (.15, 340), (.7, 150), (1, 62)) * (1 + .05 * np.sin(PI2 * np.cumsum(curve(s, (0, 24), (1, 9))) / SR)); fl = .55 + .45 * np.sign(np.sin(PI2 * np.cumsum(curve(s, (0, 46), (1, 13))) / SR)); fl = filt(fl, None, 160)
    y = voice(f, [(0, 'ae'), (.5, 'o'), (1, 'u')], .5, 4, 6) ; y = y / np.abs(y).max() * fl * curve(s, (0, 0), (.03, 1), (.6, .7), (1, 0))
    return mix(fade(y * .7), (0, fade(filt(nz(s, 5), 700, 4000) * curve(s, (0, .2), (.4, .1), (1, 0)))), (1.52, bucket(.6)), (1.60, fade(line([(0, .35, 58, .6, .8)], 'mute', .5) * .6)))
def quantum_loop():
    L = loop_len(3); y = np.zeros(n_(L))
    for i, m in enumerate((76, 76.13, 81, 81.1, 83, 88, 90, 95.1)): y += cyc(L, round(float(hz(m)) * L), i * 2.1) * (.5 + .5 * cyc(L, 1 + i % 5, i * 1.3)) ** 2 * .3 / (1 + i * .22)
    r = np.random.default_rng(4)
    for i in range(16):
        g = celesta(float(r.choice([88, 90, 93, 95, 100, 102])) + r.choice([0, .3]), .4, .4)[:n_(.7)]; g = fade(g[::-1] if i % 3 == 0 else g, .01, .1); np.add.at(y, (r.integers(len(y)) + np.arange(len(g))) % len(y), g * r.uniform(.15, .5))
    return y + .02 * cnoise(L, lambda f: np.exp(-((f - 6500) / 2000) ** 2), 6) * (1 + .8 * cyc(L, 7))
def quantum_flip():
    a = fade(celesta(88, .4, .8)[:n_(.16)][::-1], .02, .002); w = fade(tone(curve(.14, (0, 1300), (.5, 420), (1, 1900)), [1, .2]) * curve(.14, (0, .1), (.5, .4), (1, 0)))
    return verb(mix(a, (.10, w), (.22, wood(88, .8, 1, .03)), (.22, celesta(93, .6, .8)[:n_(.7)]), (.225, celesta(99, .6, .5)[:n_(.6)])), .6, .18)
def quantum_peek():
    g = lambda m: fade(celesta(m, .05, .6)[:n_(.055)], .001, .02)
    return mix(*[(.06 * i, g(m)) for i, m in enumerate((88, 95, 90, 97, 93))], (.32, fade(tone(curve(.13, (0, 900), (.3, 1500), (1, 1420)), [1, .15]) * curve(.13, (0, 0), (.15, .6), (.8, .5), (1, 0)))), (.32, wood(90, .7)), (.62, fade(tone(curve(.22, (0, 620), (1, 430)), [1, .1]) * curve(.22, (0, 0), (.2, .25), (1, 0)))))
def fling():
    s = .75; r = np.random.default_rng(2); ph = np.cumsum(curve(s, (0, 26), (.6, 60), (1, 95)) * (1 + .3 * drift(n_(s), 9))) / SR; c = np.zeros(n_(s)); c[np.where(np.diff(np.floor(ph)) > 0)[0]] = 1
    creak = conv(c, np.pad(modes(.05, [340, 710, 1180, 2300], [1, .8, .6, .3], [.04, .03, .02, .01]), (0, 50))) * curve(s, (0, .3), (1, 1)) * .4
    w = 1.5; u = np.linspace(0, 1, n_(w)); away = svf(nz(w, 9), 3200 * np.exp(-u * 2.6) + 200, 1.4, 1) * np.clip(u * 25, 0, 1) * np.exp(-u * 4.5) * .9 + tone(1250 * np.exp(-u * 1.1), [1, .1]) * np.exp(-u * 4) * np.clip(u * 12, 0, 1) * .16
    return verb(mix(creak, (.70, fade(svf(nz(.12, 4), curve(.12, (0, 500), (1, 6000)), 1.5, 1) * curve(.12, (0, 0), (1, .8)), .01, .002)), (.81, en(nz(.05, 5), .0004, 100)), (.81, wood(66, 1, 1, .06)), (.81, bucket(.9)), (.82, fade(away))), .8, .15)
def orbit_ping(): x = mix(celesta(100, .8, .5), (.004, till(112, .12))); return verb(filt(x, 700, 5000), 2.2, .7)
def hole_loop():
    L = loop_len(3); t = np.arange(n_(L)); r = 1 + .25 * cyc(L, 1); p = (.5 + .5 * np.sin(PI2 * (66 * t / n_(L)) + 1.6 * cyc(L, 2))) ** 3                  # purr: 22 flaps a second
    b = spin(L, [(41, .6, 1, .3), (61.67, .4, 2, .3), (82, .45, 1, .3), (123, .3, 2, .4), (185, .2, 3, .4), (246.67, .14, 2, .5)]) + .35 * cnoise(L, lambda f: np.exp(-((f - 260) / 170) ** 2), 3)
    return np.tanh(1.3 * b * (.22 + .9 * p) * r) + .05 * cnoise(L, lambda f: np.exp(-((f - 900) / 400) ** 2), 4) * (.5 + .5 * cyc(L, 1, 2)) ** 2
def hole_gulp():
    s = .34; suck = fade(svf(nz(s, 2), curve(s, (0, 2600), (1, 320)), 2.5, 1) * curve(s, (0, 0), (.9, 1), (1, 0)) ** 2); g = lambda a, b, d: fade(tone(curve(d, (0, a), (.35, b), (1, a * 1.7)), [1, .5, .25, .1]) * curve(d, (0, 0), (.2, 1), (1, 0)))
    return verb(mix(suck * .8, (.32, g(210, 75, .16)), (.33, kick(.9, 46, 90, .16, .2)), (.50, g(150, 62, .20) * .7), (.52, en(tone(curve(.07, (0, 300), (1, 760))), .003, 34) * .35)), .7, .18)
def hole_burp():
    s = .85; f = curve(s, (0, 72), (.25, 98), (.7, 84), (1, 52)) * (1 + .10 * drift(n_(s), 28)); y = voice(f, [(0, 'u'), (.2, 'a'), (.65, 'ae'), (1, 'o')], .3, 4, 7, .5); y = np.tanh(2.4 * y / np.abs(y).max()) * curve(s, (0, 0), (.06, 1), (.7, .8), (1, 0))
    return verb(mix(fade(y * .6, .004, .05), (.02, kick(.6, 44, 60, .2, 0)), (.98, metal('coin', .5, 2, .35) * .5), (1.10, metal('bottle', .3, 1, .3) * .5)), 1.5, .28)
def hole_hungry():
    s = 1.25; f = curve(s, (0, 250), (.25, 430), (.45, 390), (.65, 470), (1, 215)) * (1 + .03 * np.sin(PI2 * 6.5 * tt(s))); y = voice(f, [(0, 'u'), (.3, 'i'), (.6, 'e'), (1, 'u')], .08, 6, 8)
    return verb(mix(fade(y / np.abs(y).max() * curve(s, (0, 0), (.12, .8), (.65, 1), (1, 0)), .02, .08) * .6, (.75, fade(voice(curve(.7, (0, 62), (.5, 90), (1, 48)), [(0, 'w'), (.5, 'o'), (1, 'w')], .2, 4, 3, .4) * curve(.7, (0, 0), (.4, .5), (1, 0)) * .5))), 1.2, .22)


SFX2 = [(build_clank1, -18), (build_clank2, -18), (build_clank3, -18), (build_done, -15), (plasma_loop, -25), (plasma_charge, -19), (plasma_ignite, -14), (plasma_fail, -18), (quantum_loop, -28), (quantum_flip, -20), (quantum_peek, -20),
        (fling, -18), (orbit_ping, -28), (hole_loop, -25), (hole_gulp, -18), (hole_burp, -17), (hole_hungry, -19)]

# ---------------------------------------------------------------- third sprite: the app business, visitors, the fridge door and the sea
def creak(sec, r0, r1, res, seed=1):
    """something heavy leaning on something old: stick-slip clicks ringing in wood or iron"""
    r = np.random.default_rng(seed); N = n_(sec); ph = np.cumsum(curve(sec, (0, r0), (.55, r1), (1, r0 * .8)) * (1 + .16 * drift(N, 14))) / SR; c = np.zeros(N); i = np.where(np.diff(np.floor(ph)) > 0)[0]; c[i] = r.uniform(.6, 1.2, len(i))
    return fade(conv(c, np.pad(modes(.05, res, [1, .8, .5, .25][:len(res)], [.045, .03, .018, .01][:len(res)]), (0, 50))) * curve(sec, (0, 0), (.25, .8), (.6, 1), (1, 0)) * .4, .01, .04)
def kazoo(notes, sec, seed=0): return line(notes, 'kazoo', sec, seed=seed)
def pop(f0, f1, sec=.05, v=1.): return en(tone(curve(sec, (0, f0), (1, f1)), [1, .25]), .002, 60) * v
def knock():
    k = lambda v, i: mix(kick(.42 * v, 88, 120, .07, .5, i), en(filt(nz(.05, 20 + i), 300, 2200), .0006, 90) * .5 * v, modes(.45, [196, 311, 498, 742, 1180, 1710], np.array([.4, .55, .6, .42, .26, .12]) * v, [.30, .26, .2, .13, .08, .05]))
    return verb(mix((0, k(.85, 1)), (.21, k(.75, 2)), (.43, k(1, 3))), .7, .2)
def door_open():
    f = curve(.62, (0, 330), (.3, 470), (.55, 420), (.85, 690), (1, 610)); hinge = fade(filt(tone(f * (1 + .012 * drift(n_(.62), 30)), [1, .5, .4, .22, .12]) * (.6 + .4 * np.sin(PI2 * np.cumsum(curve(.62, (0, 34), (1, 58))) / SR)), 250, 3200) * curve(.62, (0, 0), (.15, .5), (.4, .3), (.8, .65), (1, 0))) * .45
    return verb(mix((0, wood(60, .8, 1, .04)), (.01, metal('pipe', .35, 1, .25)), (.09, kick(.6, 85, 90, .06, .5)), (.14, hinge), (.16, creak(.55, 30, 52, [260, 540, 910, 1500], 4) * .5), (.45, swish(.5, .35, 3, 300, 2600, .4))), .8, .16)
def app_drum():
    r = np.random.default_rng(6); p = []; t = 0.; i = 0
    while t < 1.57: u = t / 1.57; p.append((t, snare(round(.16 + .62 * u ** 1.5 + .07 * (i % 2), 2), .11, 262, 4300, rr=i % 5) * .8)); t += .047 + r.normal(0, .0028); i += 1
    x = mix(*p, (0, swell(1.55, .35, 4, .03)), *[(.1 * j, bucket(.05 + .014 * j, j % 5)) for j in range(16)]); return fade(filt(x[:n_(1.6)], 150), .002, .035)
def star(i):                                              # the climb again: G C E A! and then one more, for five
    m = (67, 72, 76, 81, 84)[i]; x = mix(marimba(m, .3, .55), toy(m, .35, .62 + .05 * i), (.004, till(m + 12, .22 + .04 * i)), (0, wood(82 + 2 * i, .35, i, .02)))
    if i == 4: x = mix(x, *[(.07 + .05 * j, celesta(float(q), .4, .4 - .05 * j) * .5) for j, q in enumerate((88, 91, 96))])
    return verb(fade(x[:n_(.6 if i < 4 else .95)], .0005, .3), .45, .12)
def star1(): return star(0)
def star2(): return star(1)
def star3(): return star(2)
def star4(): return star(3)
def star5(): return star(4)
def app_hit():
    r = np.random.default_rng(8); b = lambda m, d, v: synbrass(m, d, v, .01, .14, 3000, .1)
    p = [(.07 * i, mix(toy(m, .2, .6), pizz(m - 12, .2, .6) * .6)) for i, m in enumerate((67, 69, 72, 74, 76))] + [(.36, b(m, .16, .8) * .6) for m in (64, 69, 72, 77)] + [(.60, b(m, .85, .8) * .62) for m in (60, 67, 72, 76, 81)]
    p += [(.36, kazoo([(0, .16, 77, .7), (.24, .9, 81, .85, -1.5)], 1.3) * .55), (.36, bucket(.8)), (.60, bucket(1)), (.60, kick(.9, 50, 110, .25)), (.60, metal('cym', .55, 1, 1.0) * .7), (.60, upright(41, .8, .8))]
    p += [(.72 + .9 * r.random() ** 1.2, clap(round(.22 + .2 * r.random(), 2), i) * .55) for i in range(16)] + [(.66 + .06 * i, till(float(m), .18)) for i, m in enumerate((84, 88, 93, 96))]     # small paws, clapping
    return verb(mix(*p), .9, .15)
def app_flop():
    """sets off up the famous climb, lets go of the last note, and the air comes out of it"""
    s = .95; f = hz(curve(s, (0, 80), (.12, 79.4), (.5, 74), (1, 57))) * (1 + .022 * np.sin(PI2 * np.cumsum(curve(s, (0, 15), (1, 8))) / SR)); u = np.linspace(0, 1, n_(s))
    air = svf(tone(f, [1, .55, .5, .3, .24, .15, .1]) + .25 * nz(s, 3), 2300 - 1500 * u, .9, 0) * curve(s, (0, 0), (.04, .8), (.6, .6), (1, 0)) * (.7 + .3 * np.sin(PI2 * np.cumsum(curve(s, (0, 27), (1, 11))) / SR))
    return verb(mix(*[(.15 * i, mix(tuba(m - 24, .11, .8), toy(m, .14, .5))) for i, m in enumerate((67, 72, 76))], (.46, fade(air * .42, .01, .05)), (1.43, bucket(.75)), (1.43, wood(55, .6, 1, .07)), (1.60, bucket(.35, 2)), (1.62, metal('pan', .16, 2, .3))), .6, .14)
def users_up():
    r = np.random.default_rng(12); t = 0; p = []
    for i in range(15): f = float(hz([60, 64, 67, 69, 72, 76][int(r.integers(6))] + 5 + i // 6 * 2)); p += [(t, pop(f, f * 1.9, .06, .55 + .4 * r.random())), (t, marimba(round(69 + 12 * np.log2(f / 440)) + 12, .15, .22))]; t += (.085 - .0045 * i if i < 10 else .045 + .008 * (i - 9)) * r.uniform(.75, 1.2)
    return verb(mix(*p), .35, .12)
def rank_up():
    a = [(0, .10, 67, .8), (.14, .10, 67, .7), (.28, .10, 72, .8), (.42, .22, 76, .85), (.70, .10, 74, .75), (.84, .50, 79, .95, -.8)]
    p = [(t, bucket(.6)) for t in (0, .28, .42, .84)] + [(.84, metal('pan', .3, 1, .4)), (.56, snare(.35, .08, 210)), (.63, snare(.4, .08, 210)), (.70, snare(.45, .08, 210)), (.84, snare(.6, .12, 200)), (.84, upright(36, .45, .8))]
    return verb(mix(kazoo(a, 1.5), kazoo([(t, d, {67: 64, 72: 67, 76: 72, 74: 71, 79: 76}[m], v * .7) for t, d, m, v, *_ in a], 1.5, 4) * .7, *p), .6, .14)
def rank_down(): return verb(mix(kazoo([(0, .13, 76, .75), (.19, .13, 72, .7), (.38, .42, 67.6, .75, 1.4)], .95), (0, bucket(.4)), (.19, bucket(.4, 1)), (.38, bucket(.6, 2)), (.72, huff(.7, .2, False, 2))), .5, .12)
def magnet():
    d = modes(.5, [128, 214, 367, 590, 1010], [.5, .6, .6, .4, .2], [.30, .28, .22, .15, .08])
    return mix(swish(.07, .3, 2, 900, 5000, .8), (.062, wood(83, .6, 1, .03)), (.062, en(nz(.02, 3), .0004, 260) * .14), (.064, d * .55), (.115, wood(80, .3, 2, .025)), (.117, d * .2))
def hat():
    td = lambda ms, d, v: mix(*[mix(toy(m, d, v), pizz(m - 12, min(d, .3), v) * .5) for m in ms])
    return verb(mix(swish(.13, .55, 4, 350, 3200, .7), (.11, kick(.75, 80, 70, .08, .15)), (.11, en(filt(nz(.12, 6), 200, 1500), .002, 40) * .6), (.32, td((67, 71), .08, .42)), (.46, td((67, 72, 76), .35, .62)), (.46, till(100, .12))), .5, .14)
def googly():
    r = np.random.default_rng(3); p = []; t = 0; i = 0
    while t < .62: v = (1 - t / .75) ** .8; p += [(t, wood(float(86 + r.uniform(-3, 5)), round(.8 * v * r.uniform(.6, 1), 2), i % 5, .014)), (t + .004, en(nz(.012, i), .0004, 420) * .25 * v)]; t += (.030 + .05 * t) * r.uniform(.7, 1.35); i += 1
    return mix(*p, (0, fade(tone(480 * (1 + .30 * np.sin(PI2 * np.cumsum(curve(.6, (0, 13), (1, 7))) / SR)), [1, .2]) * curve(.6, (0, 0), (.05, .12), (1, 0)))))
def upgrade():
    s = .5; w = fade(svf(tone(curve(s, (0, 131), (1, 392)), [1, .5, .34, .25, .2, .16]), curve(s, (0, 500), (1, 3000)), 1.1, 0) * curve(s, (0, 0), (.15, .25), (.95, .5), (1, 0)))
    return verb(mix(ratchet(4, 80, 6), (.10, w), (.60, wood(76, .8, 1, .03)), (.60, bucket(.7)), (.60, toy(79, .3, .7)), (.605, toy(84, .35, .75)), (.61, till(91, .25))), .5, .14)
def skill_up():
    return verb(mix(page()[:n_(.2)] * .5, *[(.12 + .085 * i, mix(marimba(m, .3, .5 + .08 * i), pizz(m, .2, .4) * .4)) for i, m in enumerate((69, 74, 76))], (.40, marimba(81, .4, .85)), (.40, celesta(93, .5, .45)), (.40, wood(88, .4, 1, .025)), (.52, celesta(98, .5, .3))), .5, .14)
def page():
    s = .30; r = np.random.default_rng(5); x = nz(s, 15); u = np.linspace(0, 1, len(x)); g = np.clip(1 + .9 * filt(r.standard_normal(len(x)), None, 90) * 14, .1, 3)
    return mix(fade((svf(x, 900 + 2600 * np.sin(np.pi * u) ** 2, .9, 1) + .35 * filt(x, 2500, 7000)) * g * curve(s, (0, 0), (.2, .45), (.5, .3), (.78, .8), (1, 0)) * .4), (.25, en(filt(nz(.05, 2), 250, 2400), .001, 80) * .5))
def register():
    key = lambda i, v: mix(wood(71 + 3 * i, v, i, .03), metal('pan', .22 * v, i, .12), en(nz(.02, i), .0005, 200) * .2 * v); s = .30; roll = fade(filt(nz(s, 9), 150, 1500) * (1 + .5 * np.sin(PI2 * 46 * tt(s))) * curve(s, (0, .15), (.8, .3), (1, .1)))
    return verb(mix((0, key(0, .7)), (.10, key(1, .8)), (.23, key(2, 1.)), (.24, till(93, .75)), (.243, till(93.1, .35)), (.30, roll), (.60, bucket(.9)), (.60, wood(62, .6, 1, .05)), (.605, metal('coin', .4, 5, .3) * .5)), .4, .12)
def cry(sec, f0, f1, f2, seed):
    f = curve(sec, (0, f0), (.22, f1), (.55, f1 * .94), (1, f2)); y = voice(f, [(0, 'i'), (.3, 'ae'), (.8, 'a'), (1, 'o')], .12, 4, seed, .1); return fade(y / np.abs(y).max() * curve(sec, (0, 0), (.12, .9), (.6, 1), (1, 0)), .006, .05)
def gull(): return verb(filt(np.tanh(1.3 * mix((0, cry(.42, 640, 980, 600, 3) * .8), (.52, cry(.24, 700, 1010, 740, 4) * .9), (.80, cry(.21, 690, 960, 700, 5) * .75), (1.05, cry(.19, 660, 880, 640, 6) * .55))) * .6, 350, 3400), 1.0, .2)
def foghorn():
    h = lambda m, d, seed: (lambda f: fade(np.tanh(1.5 * filt(tone(f, [.6, .7, .85, .8, .7, .6, .45, .34, .24, .15, .1]), 60, 1700)) * curve(d, (0, 0), (.10, .8), (.2, 1), (.85, .9), (1, 0)), .02, .08))(float(hz(m)) * curve(d, (0, .955), (.10, 1), (.88, 1), (1, .93)) * (1 + .004 * drift(n_(d), 12)))
    return verb(mix((0, mix(h(46, 1.0, 1), h(46.14, 1.0, 2) * .5)), (.98, mix(h(41, 1.1, 3), h(41.12, 1.1, 4) * .5) * .9), (1.0, filt(nz(1.0, 5), 300, 1600) * curve(1., (0, .05), (1, 0)))), 1.5, .2)
def unlock(): return verb(mix((0, wood(70, .7, 1, .03)), (.03, metal('pan', .18, 1, .15)), (.0, swish(.24, .3, 5, 1200, 6500, .8)), (.13, pop(330, 760, .07, .5)), (.20, toy(76, .3, .5)), (.20, celesta(88, .5, .5)), (.32, toy(83, .4, .6)), (.32, celesta(95, .6, .45)), (.33, till(107, .10))), .7, .2)
def reel(s, k0, k1, f0, f1, seed):
    """tape chatter and whatever was on it"""
    c = np.zeros(n_(s)); c[np.where(np.diff(np.floor(np.cumsum(curve(s, (0, k0), (1, k1))) / SR)) > 0)[0]] = 1; f = curve(s, (0, f0), (1, f1)); g = np.sin(PI2 * np.cumsum(f / 42) / SR)
    return conv(c, np.pad(wood(80, .7, seed, .014), (0, len(c)))[:len(c)]) * .5 + tone(f * 2 ** (np.round(g * 1.5) * 4 / 12), [1, .3, .2, .1]) * .22 + filt(nz(s, seed), 900, 4500) * .05
def speed(): s = .46; return mix(knob() * .4, (.02, fade(reel(s, 14, 62, 210, 820, 3) * curve(s, (0, .3), (.8, 1), (1, 0)), .008, .04)), (.47, wood(88, .28, 1, .03)))
def pause(): s = .30; return mix(fade(reel(s, 46, 9, 520, 90, 4) * curve(s, (0, .9), (.7, .7), (1, 0)), .004, .04), (.27, wood(66, .9, 1, .035)), (.27, kick(.45, 95, 60, .05, .3)))


SFX3 = [(knock, -18), (door_open, -20), (app_drum, -20), (star1, -21), (star2, -21), (star3, -20.5), (star4, -20), (star5, -19), (app_hit, -16), (app_flop, -18), (users_up, -22), (rank_up, -17), (rank_down, -19), (magnet, -20), (hat, -19), (googly, -22),
        (upgrade, -18), (skill_up, -18), (page, -25), (register, -19), (gull, -20), (foghorn, -17), (unlock, -20), (speed, -23), (pause, -23)]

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


def swell_(L, k, ph, p): return np.clip(.5 + .5 * cyc(L, k, ph), 0, 1) ** p
def amb_alley(L=loop_len(20)):                             # proper rain, and it is not going to stop
    r = np.random.default_rng(1)
    o = bed(L, (-25, pink(1100, 9000), 1 + .14 * cyc(L, 3) + .08 * cyc(L, 7, 1)), (-29, pink(350, 1500), 1 + .2 * cyc(L, 2, 4)), (-33, pink(50, 220), 1 + .4 * cyc(L, 1)))
    for i in range(1100): drop(o, r.uniform(0, L), en(nz(.010, i), .0004, r.uniform(300, 900)), r.uniform(-1, 1), .10 * r.uniform(.2, 1) ** 2)
    for i in range(130): drop(o, r.uniform(0, L), plip(r.uniform(900, 2800)), r.uniform(-.9, .9), .05 * r.uniform(.3, 1))
    for k in np.arange(0, L, L / 26): drop(o, k + r.uniform(-.04, .04), mix(plip(1150, .06), metal('lid', .25, 2, .3) * .25), .6, .13 * r.uniform(.6, 1))      # gutter onto a lid
    t = tt(6.0); roll = filt(nz(6.0, 77), 35, 170) * sum(g * np.clip((t - a) / .25, 0, 1) * np.exp(-np.maximum(t - a, 0) * d) for a, g, d in ((0, .5, 1.6), (.9, 1, 1.1), (2.1, .6, .9))); drop(o, 11.5, fade(roll, .05, 1.0), -.3, .6)      # somebody else's thunder
    o += .007 * filt(np.sign(cyc(L, 2000)) * 1.0, 200, 1800)[:, None] * (1 + .3 * cyc(L, 40))[:, None]                                                         # kebab-shop sign, 100 Hz buzz
    return wet(o, .9, .10, 4)
def chirp(kind, seed):
    """three neighbours: 0 says it twice, 1 has a rattle, 2 asks a question"""
    r = np.random.default_rng(seed); j = lambda: r.uniform(.96, 1.04); n = lambda d, *p: en(tone(curve(d, *p) * j(), [1, .08]), .006, 2) * curve(d, (0, 1), (.8, 1), (1, 0))
    if kind == 0: return mix(*[(i * .19, n(.11, (0, 3300), (.4, 4300), (1, 3700))) for i in range(4)])
    if kind == 1: return mix(*[(i * .062, n(.045, (0, 5600), (1, 4500)) * (.5 + .06 * i)) for i in range(9)])
    return mix((0, n(.16, (0, 2700), (1, 2900))), (.24, n(.30, (0, 2500), (.5, 2700), (1, 3800))))
def amb_laundry(L=loop_len(20)):                           # window open, birds out there, one machine in here doing its best
    o = bed(L, (-36, pink(60, 420), 1 + .25 * cyc(L, 36)), (-38, pink(300, 1400), .45 + .55 * np.clip(cyc(L, 18), 0, 1) ** 1.5), (-44, pink(1500, 8000), 1 + .3 * cyc(L, 2)))
    o += (.006 * cyc(L, 2000) + .004 * cyc(L, 960) * (1 + .4 * cyc(L, 36)))[:, None]
    r = np.random.default_rng(2)
    for i in range(18): drop(o, i * L / 18 + .1, bucket(.6, i % 5), -.3, .035); drop(o, i * L / 18 + .1 + L / 36 * r.uniform(.8, 1.1), wood(64 + r.integers(4), .5, i % 5), -.35, .025 * r.uniform(.3, 1))
    for i, (t, k, p, g) in enumerate(((.6, 0, .75, 1), (2.9, 2, .3, .7), (4.6, 1, .95, .55), (6.2, 0, .75, .9), (8.8, 2, .35, .8), (9.7, 2, .9, .35), (11.3, 0, .7, 1), (13.4, 1, .95, .6), (14.2, 0, .8, .5), (16.4, 2, .3, .75), (18.1, 1, .5, .4))): drop(o, t, chirp(k, i), p, .055 * g)
    for t in (3.5, 12.7): drop(o, t, metal('coin', .5, int(t), .3), -.5, .025)
    return wet(o, 1.1, .16, 5)
def amb_pool(L=loop_len(20)):                              # noon, the lawn, nobody about
    r = np.random.default_rng(3); o = bed(L, (-41, pink(90, 600), 1 + .3 * cyc(L, 2)), (-45, pink(900, 6000), 1 + .5 * cyc(L, 3, 1)))
    for k, (f, w, am, ph, p, g) in enumerate(((5200, 260, 2300, 0, -.7, .030), (6100, 300, 2740, 2.2, .75, .024), (4500, 200, 1980, 4.1, .2, .014))):                    # cicadas, in shifts
        c = cnoise(L, lambda q: np.exp(-((q - f) / w) ** 2), 200 + k) * (.5 + .5 * cyc(L, am)) ** 2 * (.12 + swell_(L, 2 + k % 2, ph, 1.6)); a = (p + 1) * np.pi / 4; o += g * np.stack([c * np.cos(a), c * np.sin(a)], 1) * 1.4
    P = L / 3                                                                                                                                                     # sprinkler: tsk tsk tsk tsk, then all the way back in one go
    for j in range(3):
        for i in range(26): u = i / 25; drop(o, j * P + .1 + i * .19, mix(en(filt(nz(.17, i + 40 * j), 2200, 9000), .004, 26), wood(97, .35, i % 5, .02) * .5), -.75 + 1.3 * u, .16 * (.75 + .25 * r.random()))
        for i in range(17): drop(o, j * P + 5.15 + i * .075, en(filt(nz(.06, i + 900 + 40 * j), 1800, 7000), .003, 50), .55 - 1.3 * i / 16, .11)
    for t, f in ((3.7, 1200), (10.9, 900), (17.2, 1500)): drop(o, t, plip(f, .08, .9), -.2, .04); drop(o, t + .11, plip(f * 1.3, .05), -.2, .015)                    # the last of the water
    drop(o, 8.3, metal('pipe', .6, 2), -.7, .014)
    return wet(o, 1.3, .16, 6)
def amb_ferry(L=loop_len(30)):                             # half as long again: a gull you hear every twenty seconds is a clock
    up = lambda k, ph, p: np.clip(.5 + .5 * cyc(L, k, ph), 0, 1) ** p
    o = bed(L, (-31, pink(45, 330), .55 + .6 * up(4, 0, 1.5)), (-36, pink(250, 1300), .25 + 1.0 * up(4, -.9, 3) + .35 * up(7, 2, 3)), (-44, pink(1200, 5000), .15 + 1.0 * up(4, -1.5, 5)), (-42, pink(120, 700), 1))
    o += (.004 * cyc(L, 3000) + .0025 * cyc(L, 6000, 1))[:, None]; r = np.random.default_rng(6)                                                             # car deck full of fans
    for i in range(26): t = L / 4 * (r.integers(4) + .42 + r.normal(0, .10)); drop(o, t, plip(r.uniform(380, 1000), .09, r.uniform(.5, 1)), r.uniform(-.9, .9), .05 * r.uniform(.3, 1))   # water slapping about under the ramp
    for t, d, a, b, res, p, g in ((3.4, 1.5, 17, 31, [174, 352, 690, 1130], -.6, .16), (11.2, .9, 24, 38, [228, 471, 840, 1400], .5, .10), (18.6, 1.8, 14, 27, [151, 318, 604, 990], -.2, .16), (25.9, 1.1, 21, 34, [205, 430, 770, 1280], .7, .11)):
        drop(o, t, creak(d, a, b, res, int(t)), p, g); drop(o, t + d * .9, bucket(.5, 2), p, .05)
    for t, v in ((1.3, .7), (2.35, .4), (8.9, .6), (15.8, .75), (16.7, .5), (17.9, .3), (23.8, .55)): drop(o, t, filt(bell(74, v, 0, 3.5), 200, 2400), .65, .034)                               # buoy, a long way out
    drop(o, 21.2, filt(mix((0, cry(.42, 640, 940, 600, 13)), (.55, cry(.25, 680, 960, 700, 14) * .8), (.86, cry(.22, 660, 900, 650, 15) * .5)), 400, 2200), -.75, .016)
    for t, m in ((6.6, 81), (6.74, 86), (13.9, 79), (28.2, 84), (28.34, 84)): drop(o, t, en(tone(np.full(n_(.07), float(hz(m))), [1, .1, .1]), .004, 24), -.35, .012)
    return wet(o, 2.4, .35, 9)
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


AMB = dict(amb_alley=(amb_alley, -33), amb_laundry=(amb_laundry, -34), amb_pool=(amb_pool, -34), amb_ferry=(amb_ferry, -34), amb_lab=(amb_lab, -35), amb_moon=(amb_moon, -36))
