"""One band, one tune, seven rooms and a finale. python places.py [name...] renders wavs to $OUT and stems report."""
import sys, os
import numpy as np
from synth import *
import theme as T
from theme import tr, chords, voicings, near, oops


def bassline(seq, lo=33):
    """[(beat, dur, Ch)] -> [(beat, dur, root midi, fifth midi, next root)]"""
    o = []; p = lo + 5
    for i, (b, d, c) in enumerate(seq):
        r = near(c.bass, p); r += 12 * (r < lo) - 12 * (r > lo + 13); p = r
        f = near(c.fifth if c.bass == c.root else c.root, r - 3); f += 12 * (f < lo - 2); o.append([b, d, r, f, None, c])
    for x, y in zip(o, o[1:] + o[:1]): x[4] = y[2]
    return o


# ---------------------------------------------------------------- 1. behind the kebab shop
def alley():
    s = Song(113, 28, swing=.62, seed=11); r = s.r
    s.verbs = dict(room=room(.75, .008, 1.1, .5, 8, .013, lo=220, hi=7000, seed=2) * .22, slap=echo(.137, .3, 3, 500, 3000) * .5)
    s.trk('toy', -21.5, .18, .06, dict(room=-3, slap=-9), lag=.004, hum=.010, hi=9000)
    s.trk('clar', -21, -.22, 0, dict(room=-3, slap=-12), lag=.012, hum=.012)
    s.trk('mute', -22.5, .12, 0, dict(room=-2, slap=-9), lag=.016, hum=.012, lo=250)
    s.trk('pizz', -25, -.38, .12, dict(room=-2), hum=.008)
    s.trk('pizz2', -26.5, .5, .1, dict(room=-1), hum=.009)
    s.trk('bass', -22, 0, 0, dict(room=-14), lag=.006, hum=.006, eq=[(750, 3, .8), (70, -2, 1)])
    s.trk('lids', -29.5, .32, .15, dict(room=-4), hum=.006, velh=.14, lo=500)
    s.trk('kit', -26.5, -.05, .1, dict(room=-6), hum=.005, velh=.1)
    s.trk('junk', -33, 0, .7, dict(room=0, slap=-4), hum=.012, velh=.15)
    s.trk('huff', -36, .1, .1, dict(room=-6))
    A1, A2, B, V = 0, 32, 64, 96
    vamp = 'C6 A7 | Dm7 G7 | C6 C7/E | F6 G7'
    form = [(A1, chords(T.A_CH)), (A2, chords(T.A_CH2)), (B, chords(T.B_CH)), (V, chords(vamp))]
    # tune: toy piano alone, then the clarinet turns up late, then a trumpet with a plunger has feelings
    for b, d, m, v in tr(T.A1, 0, A1, .82) + tr(T.A2, 0, A2, .72): s.note('toy', b, d, m, toy, v)
    for b, d, m, v in tr(T.A1, 12, A1, .5):
        if d >= 1: s.note('toy', b, d, m, toy, v * .8)
    s.sing('clar', oops(tr(T.A2, -12, A2, .72)), 'clarinet')
    s.sing('mute', oops(tr(T.B, -12, B, .74)), 'mute')
    for b, d, m, v in tr(T.B, 12, B, .5):
        if b % 4 == 0: s.note('toy', b + 2, .5, m - 12, toy, .45)
    fill = [(0, .5, 76), (.5, .5, 72), (1, .5, 69), (1.5, .5, 67), (3.5, .5, 66), (4, .7, 67), (5.5, .5, 71), (6, .5, 74), (6.5, .5, 77), (7.5, .5, 75), (8, 1, 76), (9.5, .5, 79), (10, .5, 76),
            (10.5, .5, 82), (11, .5, 81), (12, .33, 81), (12.33, .33, 77), (12.67, .33, 72), (13, .33, 74), (13.33, .33, 77), (13.67, .33, 81), (14, 1, 83)]
    for b, d, m in fill: s.note('toy', V + b, d, m, toy, .72)
    s.sing('clar', [(V + 14, .5, 55, .6), (V + 14.5, .5, 59, .6), (V + 15, .5, 62, .66), (V + 15.5, .45, 65, .7), (V + 2, 1, 57, .45), (V + 3, .4, 61, .5), (V + 6, 1, 53, .5), (V + 7, .5, 50, .5)], 'clarinet')
    for o, seq in form:
        sec = {A1: 0, A2: 1, B: 2, V: 3}[o]
        for b, d, c, v in voicings(seq, 62, 3):
            for k in np.arange(b, b + d):
                if sec != 2 and k % 2 == 1: s.note('pizz', o + k, .25, v, pizz, .8)
                if sec != 2 and k % 4 == 3: s.note('pizz', o + k + .5, .2, v[1:], pizz, .5)
                if sec == 2:
                    for j, x in enumerate((0, 1)): s.note('pizz', o + k + j * .5, .3, v[(int(k * 2) + j) % 3], pizz, .72 - .15 * j)
        for i, (b, d, rt, f, nx, c) in enumerate(bassline(seq, 33)):
            if d == 4:
                walk = [(0, rt, .92), (1, near(c.third, rt + 3), .7) if sec else (1.5, rt, .5), (2, f, .85), (3, nx + (1 if r.random() < .5 else -1) if sec else rt + (nx - rt) // 2, .72)]
                if sec == 1: walk.append((3.5, nx + 2 if walk[-1][1] > nx else nx - 2, .5))
            else: walk = [(0, rt, .9), (1, near(c.fifth, rt + 2) if r.random() < .5 else nx + (1 if rt > nx else -1), .72)]
            for k, m, v in walk: s.note('bass', o + b + k, .85, m if m > 27 else m + 12, upright, v)
    # A': pizzicato answers in the gaps
    ans = [(3, 76), (3.5, 79), (5, 73), (7, 69), (7.5, 73), (11, 77), (11.5, 81), (13, 74), (15, 71), (15.5, 74), (20, 79), (20.5, 76), (21, 72), (24.5, 77), (26, 80), (26.5, 77)]
    for b, m in ans: s.note('pizz2', A2 + b, .3, m, pizz, .7); s.note('pizz2', A1 + b, .3, m - 12, pizz, .4) if b % 4 >= 3 else None
    # lids, bucket, back-alley percussion
    for bar in range(28):
        o = bar * 4; last = bar in (7, 15, 23, 27)
        for k in range(4):
            s.hit('lids', o + k - .04, swish, .30 if k % 2 == 0 else .16, vel=.62 if k % 2 == 0 else .45)
            if k % 2: s.hit('kit', o + k, brushtap, vel=.75)
            if not (k == 0 and bar == 0): s.hit('lids', o + k + .5, swish, .07, vel=.35 + .15 * (k == 3))
        s.hit('kit', o, bucket, vel=.85); s.hit('kit', o + (2.5 if bar % 2 else 2), bucket, vel=.6)
        if bar >= 8 and bar % 2: s.hit('kit', o + 3.5, bucket, vel=.4)
        if last:
            for i, k in enumerate((2, 2.5, 3, 3.33, 3.67)): s.hit('kit', o + k, brushtap, vel=.4 + .1 * i)
            s.hit('junk', o + 3.67, metal, 'pan', vel=.8, pan=.4)
        if bar % 8 == 0: s.hit('junk', o, metal, 'lid', vel=.8, pan=.35)
        if bar % 4 == 1: s.hit('junk', o + 3, metal, 'bottle', vel=.6, pan=-.6)
        if bar in (5, 13, 19, 25): s.hit('junk', o + 1.5, metal, 'pipe', vel=.5, pan=.7)
        if bar % 4 in (0, 2) and bar < 16: s.put('huff', s.t(o + 3) - .02, huff(.6, .19, True, bar))
    s.put('huff', s.t(B - .9), huff(.9, .3, True, 3)); s.put('huff', s.t(V + 15.2), huff(.9, .3, True, 5)); s.put('huff', s.t(V + 2.6), huff(.8, .35, False, 6))
    return s


# ---------------------------------------------------------------- 2. laundromat
def laundry():
    s = Song(98, 24, swing=.665, seed=22); r = s.r; K = 3
    s.verbs = dict(room=room(1.15, .010, 1.0, .5, 9, .016, lo=260, hi=6500, seed=5) * .30)
    lz = lambda rate: (lambda x: leslie(np.tanh(1.3 * x.mean(1) / (np.abs(x).max() + 1e-9) * 2.2), rate, s.L))
    s.trk('lead', -21.5, .1, 0, dict(room=-4), lag=.004, hum=.008, fx=lz(6.4))
    s.trk('org', -25.5, -.1, 0, dict(room=-4), lag=.010, hum=.004, fx=lz(.8), lo=130)
    s.trk('whis', -23, .28, 0, dict(room=0), lag=.014, hum=.012)
    s.trk('mel', -22.5, -.12, 0, dict(room=-3), lag=.014, hum=.012, lo=200)
    s.trk('uke', -28, -.55, .08, dict(room=-4), lag=.004, hum=.007)
    s.trk('bass', -21.5, 0, 0, dict(), lag=.008, hum=.005, eq=[(800, 3, .8), (60, -2, 1)])
    s.trk('mach', -27, .45, .1, dict(room=-6), hum=.004, velh=.1, eq=[(420, 4, 1)])
    s.trk('kit', -24.5, 0, .08, dict(room=-8), hum=.004, velh=.09)
    s.trk('coin', -34, .2, .6, dict(room=0), hum=.01, velh=.2)
    A1, A2, B = 0, 32, 64
    form = [(A1, chords(T.A_CH, K)), (A2, chords(T.A_CH2, K)), (B, chords(T.B_CH, K))]
    for i, (b, d, m, v) in enumerate(tr(T.A1, K, A1, .8)):
        s.note('lead', b, d * .93, m, organ, v)
        if d >= 1: s.note('lead', b, d * .93, m - (9 if (m - K) % 12 in (9, 4) else 8 if (m - K) % 12 in (0, 7) else 9), organ, v * .4)
    s.sing('whis', oops(tr(T.A2, K, A2, .7)), 'whistle'); s.sing('mel', oops(tr(T.A2, K - 12, A2, .6)), 'melodica')
    for b, d, m, v in tr(T.B, K, B, .72): s.note('lead', b, d * .97, m, organ, v)
    s.sing('mel', [(B + b, d, m + K, .55) for b, d, m in [(0, 4, 60), (4, 3.6, 59), (8, 4, 60), (12, 3.6, 62), (16, 4, 64), (20, 3.6, 65), (24, 2, 64), (26, 2, 61), (28, 2, 62), (30, 1.4, 59)]], 'melodica')
    for o, seq in form:
        for b, d, c, v in voicings(seq, 60, 4 if o == B else 3):
            if o == A1:
                for k in np.arange(b, b + d): s.note('org', o + k + .5, .3, v, organ, .62 if k % 2 else .5)
            else:
                s.note('org', o + b, d - .3, v, organ, .5, perc=0)
                if o == A2: s.note('org', o + b + d - .5, .3, v, organ, .5)
            for k in np.arange(b, b + d):
                if o != B or k % 2: s.note('uke', o + k + (0 if k % 2 else .5), .22, [x + 12 for x in v[:3]], uke, .7 if k % 2 else .4)
        for b, d, rt, f, nx, c in bassline(seq, 34):
            ap = nx + (-1 if nx > rt else 1); o8 = rt + 12 if rt < 40 else rt
            pat = [(0, 1.1, rt, .95), (1.5, .4, rt, .6), (2, .9, f, .8), (3, .5, near(c.third, rt + 4), .7), (3.5, .45, ap, .65)] if d == 4 else [(0, .9, rt, .92), (1, .45, near(c.fifth, rt + 5), .7), (1.5, .45, ap, .6)]
            if d == 4 and int(o + b) // 4 % 2: pat[2:4] = [(2, .45, o8, .75), (2.5, .45, near(c.pcs[-1], o8 - 2), .6), (3, .5, f, .72)]
            for k, l, m, v in pat: s.note('bass', o + b + k, l, m, ebass, v)
    # the washing machine is the drummer: slosh in triplets, a loose button, an off-centre thump
    @lru_cache(None)
    def slosh(vel=.7, rr=0, sec=.34, f=520):
        t = np.linspace(0, 1, n_(sec)); q = np.random.default_rng(rr + 90).standard_normal(len(t))
        return fade(svf(q, f * (1 + 1.6 * np.sin(np.pi * t) ** 2), 1.6, 1) * np.sin(np.pi * t ** .6) ** 1.5 * vel * .8)
    for bar in range(24):
        o = bar * 4; br = bar in (7, 15, 23)
        s.hit('kit', o, kick, vel=.9); s.hit('kit', o + 2, kick, vel=.7); s.hit('kit', o + (3.5 if bar % 2 else 1.5), kick, vel=.5)
        for k in (1, 3): s.hit('kit', o + k, snare, vel=.62, dec=.12, tone=205); s.hit('kit', o + k + .02, bucket, vel=.3)
        for k in range(4):
            s.hit('mach', o + k, slosh, vel=.8 if k % 2 == 0 else .5, f=430 if k % 2 == 0 else 700)
            s.hit('mach', o + k + .5, slosh, vel=.36, sec=.16, f=900)
            s.hit('kit', o + k, hat, vel=.34 + .1 * (k % 2)); s.hit('kit', o + k + .5, hat, vel=.26 + .14 * (k == 3))
            if (bar + k) % 3 == 0: s.hit('mach', o + k + .5, wood, 66, vel=.5)                # the button
        if bar % 4 == 2: s.hit('coin', o + 1.5, metal, 'coin', vel=.7); s.hit('coin', o + 2, metal, 'coin', vel=.5)
        if br:
            for i, k in enumerate((2, 2.33, 2.67, 3, 3.33, 3.67)): s.put('kit', (o + k) * s.spb, snare(.25 + .08 * i, .1, 215 + 10 * i))
        if bar % 8 == 0: s.hit('coin', o, metal, 'pan', vel=.7)
    return s


# ---------------------------------------------------------------- 3. drained municipal pool
def pool():
    s = Song(76, 20, swing=.56, sub=.25, seed=33); r = s.r; K = 4      # E minor, where surf guitars live
    s.verbs = dict(hall=room(3.4, .034, .9, .55, 10, .031, lo=300, hi=6500, seed=8) * .26, spring=spring() * .4, dub=echo(s.spb * .75, .58, 9, 350, 2400) * .55)
    s.trk('gtr', -21.5, .14, .03, dict(spring=-3, hall=-6, dub=-13), lag=.004, hum=.007, eq=[(2600, 4, 1), (300, -2, 1)], fx=lambda x: np.tanh(x * 1.6) / 1.4)
    s.trk('melo', -22, -.18, 0, dict(hall=-3, dub=-5), lag=.018, hum=.012, lo=230)
    s.trk('skank', -26, .4, .05, dict(spring=-4, dub=-10), lag=.002, hum=.005, lo=350)
    s.trk('org', -28, -.42, .05, dict(hall=-5), hum=.005, lo=300)
    s.trk('bass', -21, 0, 0, dict(hall=-20), lag=.010, hum=.005, eq=[(260, 4, .7), (50, -4, 1)])
    s.trk('kit', -25, 0, .05, dict(hall=-10), eq=[(55, -3, 1)], hum=.004, velh=.08)
    s.trk('rim', -26, -.12, .05, dict(hall=-3, spring=-5, dub=-12), hum=.004)
    s.trk('hats', -31, .28, .1, dict(hall=-8), hum=.006, velh=.14)
    s.trk('fx', -30, 0, .8, dict(hall=2, dub=-2), hum=.02)
    A, D, B = 0, 32, 48
    dubc = 'Cm . | Ab7 . | Cm . | Dm7b5 G7'
    form = [(A, chords(T.M_CH, K)), (D, chords(dubc, K)), (B, chords(T.MB_CH, K))]
    def twang(m, dur, vel=.8, rr=0): return pluck(m, dur, vel, 2.4, .72, .11, None, .05, rr)
    for b, d, m, v in tr(T.M1, K - 12, A, .82):                         # long notes get the double-picked tremolo
        if d >= 1.2:
            n = int(d / .125)
            for i in range(n): s.note('gtr', b + i * .125, .125, m, twang, v * (.62 + .25 * (i / n) + .12 * (i % 2 == 0)))
        else: s.note('gtr', b, d * .95, m, twang, v)
    for b, d, m in [(0, 1.5, 48), (4, 1.5, 48), (8, .5, 48), (8.5, .5, 51), (9, .5, 55), (9.5, 1.5, 56), (15, .5, 50), (15.5, .5, 47)]: s.note('gtr', D + b, d, m + K, twang, .75)
    s.sing('melo', oops(tr(T.MB, K - 12, B, .75)), 'melodica')
    s.sing('melo', [(D + 1.5, .25, 67 + K, .5), (D + 1.75, .25, 72 + K, .55), (D + 2, .25, 75 + K, .6), (D + 2.25, .5, 80 + K, .7), (D + 2.75, .4, 79 + K, .5), (D + 6, .5, 75 + K, .5), (D + 6.5, .4, 72 + K, .45), (D + 11, .25, 74 + K, .5), (D + 11.25, .8, 75 + K, .6)], 'melodica')
    for b, d, m, v in tr(T.MB, K, B, .5):
        if b % 8 >= 4 and d <= 1: s.note('gtr', b, .4, m - 12, twang, v)
    for o, seq in form:
        for b, d, c, v in voicings(seq, 64, 3):
            for k in np.arange(b, b + d):
                if o == D and k % 4 > 1: continue
                s.note('skank', o + k + .5, .13, v, twang, .8 if k % 2 else .65)
                if o != D: [s.note('org', o + k + q, .15, v, organ, .5 if q == .5 else .36) for q in (.5, .75)]
        for b, d, rt, f, nx, c in bassline(seq, 31):
            th = near(c.third, rt + 3); fi = near(c.fifth, rt + 6)
            pat = [(0, .7, rt, .95), (.75, .25, rt, .6), (1.5, .45, th, .75), (2, .45, fi, .8), (2.5, .7, rt, .8), (3.5, .25, fi, .6), (3.75, .22, nx + (1 if nx < rt else -1), .55)]
            if d == 2: pat = [(0, .7, rt, .92), (.75, .25, fi, .6), (1.25, .3, rt, .7), (1.75, .22, nx + (1 if nx < rt else -1), .55)]
            if int(o + b) // 4 % 4 == 3 and d == 4: pat[4:] = [(2.5, .25, fi, .75), (2.75, .25, th, .7), (3, .25, rt, .75)]
            for k, l, m, v in pat: s.note('bass', o + b + k, l, m, dubbass, v)
    for bar in range(20):
        o = bar * 4; dub = 8 <= bar < 12
        s.hit('kit', o + 2, kick, vel=.95, f=48, dec=.28); s.hit('rim', o + 2, wood, 79, vel=.85, d=.05)
        if bar % 2: s.hit('kit', o + 3.75, kick, vel=.5, f=48)
        if bar % 4 == 0: s.hit('kit', o, kick, vel=.7, f=48)
        for k in range(8):
            if not dub or k % 2: s.hit('hats', o + k * .5, hat, vel=.5 if k % 2 else .3, dec=.09 if k in (3, 7) else .035)
            if not dub: s.hit('hats', o + k * .5 + .25, shaker, vel=.28)
        if bar % 4 == 3:
            for i, k in enumerate((3, 3.25, 3.5)): s.hit('rim', o + k, snare, vel=.5 + .12 * i, dec=.1, tone=240 - 30 * i)
        if bar % 8 == 0: s.hit('rim', o, snare, vel=.9, tone=170)
    drip = lambda f0: fade(np.sin(PI2 * np.cumsum(f0 * (1 + .9 * tt(.09) / .09)) / SR) * np.exp(-tt(.09) * 45) * .5, .001)
    for i in range(16): s.put('fx', r.uniform(0, s.len), drip(r.uniform(700, 1700)), gain=r.uniform(.4, 1))
    s.put('fx', s.t(D), metal('pipe', .9, 2), .5, .8); s.put('fx', s.t(D + 8), metal('gong', .6, 1), -.3, .5)
    return s


# ---------------------------------------------------------------- the ferry that has not moved since 1998, except up and down
def ferry():
    s = Song(104, 36, sig=3, swing=.58, seed=88); r = s.r; K = -2         # B flat, where brass bands come from
    q = np.arange(-6, s.beats + 24, .25); s.ntempo = (q, q * s.spb + .055 * np.sin(PI2 * q / 12))         # one long wave every four bars: hurry down it, climb the next
    s.verbs = dict(cabin=room(1.1, .012, 1.0, .45, 9, .017, lo=240, hi=6000, seed=9) * .28, deck=room(2.6, .03, .9, .4, 5, .03, lo=300, hi=4500, seed=15) * .2)
    def wow(x):                                                           # and the pitch goes with it, for the whole band together
        N = len(x); i = np.arange(N); d = 9e-3 * SR * .7 * (1 + np.sin(PI2 * 9 * i / s.L)); return np.stack([np.interp(i - d, i, x[:, c]) for c in (0, 1)], 1)
    s.trk('acc', -20, .12, 0, dict(cabin=-4, deck=-9), lag=.006, hum=.009, lo=180, hi=7000, fx=wow)
    s.trk('mel', -21, -.16, 0, dict(cabin=-4, deck=-7), lag=.014, hum=.012, lo=220, hi=7500, fx=wow)
    s.trk('whis', -25.5, .26, 0, dict(cabin=-3, deck=-4), lag=.016, hum=.014, fx=wow)
    s.trk('euph', -21.5, -.05, 0, dict(cabin=-4, deck=-9), lag=.018, hum=.012, lo=110, fx=wow, eq=[(1100, 2.5, .8)])
    s.trk('tuba', -21, 0, 0, dict(cabin=-14), lag=.012, hum=.008, fx=wow, eq=[(480, 3, .7)])
    s.trk('pah', -26.5, .34, .05, dict(cabin=-4), lag=.012, hum=.008, velh=.1, lo=230, hi=6000, fx=wow)
    s.trk('uke', -28.5, -.5, .06, dict(cabin=-4), lag=.008, hum=.008)
    s.trk('kit', -28, 0, .1, dict(cabin=-6), hum=.007, velh=.12)
    s.trk('comp', -31, .5, .25, dict(cabin=-4, deck=-3), hum=.004, lo=300, hi=6000)
    s.trk('bell', -34, -.4, .1, dict(deck=0), hum=.01)
    S, A, B, E = 0, 24, 72, 96
    form = [(S, chords(T.W_S_CH, K, 3)), (A, chords(T.W_A_CH, K, 3)), (B, chords(T.W_B_CH, K, 3)), (E, chords(T.W_T_CH, K, 3))]
    at = lambda seq, b: next(c for x, d, c in seq if x <= b < x + d)
    def under(m, c): return max(x for p in c.pcs for x in (near(p, m - 6), near(p, m - 6) - 12) if x <= m - 3)
    @lru_cache(None)
    def bleep(m, dur, vel=.6, rr=0):                                      # forty computers in the car deck, trying to join in
        t = tt(dur + .06); f = hz(m); return fade((np.sin(PI2 * f * t) + .22 * np.sin(PI2 * 3 * f * t) + .08 * np.sin(PI2 * 5 * f * t)) * np.exp(-t * 7) * vel * .4, .003, .03)
    # the shanty: squeezebox with a second voice below
    for b, d, m, v in tr(T.W_S, K, S, .8, sig=3):
        s.note('acc', b, d * .97, m, accordion, v)
        if d >= 1: s.note('acc', b, d * .95, under(m, at(form[0][1], b)), accordion, v * .5)
    s.sing('euph', [(b, d, m + K - 12, v) for b, d, m, v in [(4, .8, 67, .5), (5, .8, 64, .45), (10, .8, 67, .5), (11, .8, 69, .5), (16, 1, 72, .5), (17, .8, 69, .45), (22, .9, 67, .5), (23, .9, 65, .5)]], 'euph')
    # then somebody remembers how the other one went
    s.sing('mel', oops([n for n in tr(T.W_A, K, A, .72, sig=3) if n[0] < A + 24]), 'melodica', legato=.95)
    late = [n for n in tr(T.W_A, K, A, .74, sig=3) if n[0] >= A + 24]
    s.sing('whis', [(b, d, m + 12, v) for b, d, m, v in late], 'whistle', legato=.95)         # the captain, not looking at anyone
    for b, d, m, v in late: s.note('acc', b, d * .97, m, accordion, v * .9)
    s.sing('euph', [(A + 24 + b, d, m + K - 12, .5) for b, d, m in [(0, 3, 67), (3, 3, 70), (6, 3, 69), (9, 3, 68), (12, 3, 67), (15, 3, 67), (18, 2, 65), (20, 1, 65), (21, 2.4, 64)]], 'euph', legato=1)
    # low brass gets its turn and means every word
    s.sing('euph', oops(tr(T.W_B, K - 12, B, .82, sig=3)), 'euph', legato=.97)
    s.sing('mel', [(B + b, d, m + K, .42) for b, d, m in [(12, 3, 72), (15, 3, 72), (18, 2, 72), (20, 1, 69), (21, 2, 69), (23, 1, 71)]] +
           [(E + b, d, m + K, v) for b, d, m, v in [(0, 2.6, 72, .5), (6.5, .5, 74, .5), (7, .5, 77, .55), (7.5, 1.4, 81, .62), (9, 1, 79, .6), (10, 1, 77, .55), (11, .5, 74, .52), (11.5, .5, 75, .56)]], 'melodica')     # trips over the last note, straight into bar one
    # the tag: a very old foghorn, and the computers doing the tune in minor because nobody told them
    s.sing('euph', [(E + 3, 2.6, 56 + K - 12, .62, -1.2), (E + 9, 1.8, 55 + K - 12, .5)], 'euph')
    for i, m in enumerate((67, 72, 75, 80)): s.note('comp', E + 3 + i * .5, .3, m + K + 12, bleep, .6)
    for b, ms in ((11, (81, 76)), (23, (83, 77)), (29, (82, 79)), (35, (80, 74)), (41, (85, 81)), (46, (76, 79, 84))):
        for j, m in enumerate(ms): s.note('comp', A + b + .5 * j - .5 * (len(ms) - 2), .25, m + K, bleep, .55)
    for i in range(24):                                                   # an arpeggio they found in a manual
        b = B + 12 + i * .5; c = at(form[2][1], b - B); lad = sorted({near(p, x) for p in c.pcs for x in (74, 84)}); s.note('comp', b, .2, lad[(i * 2 + i // 6) % len(lad)], bleep, .34 if i % 2 else .44)
    for o, seq in form:
        for b, d, c, v in voicings(seq, 60, 3):
            if o == B: s.note('pah', o + b, d * .94, v, accordion, .42, wide=.07, low=.1)
            for k in np.arange(b, b + d):
                w = k % 3
                if o == B: s.note('uke', o + k, .4, v[int(w)] + 12, uke, .55); s.note('uke', o + k + .5, .3, v[(int(w) + 1) % 3] + 12, uke, .38)
                elif w: s.note('uke', o + k, .24, [x + 12 for x in v], uke, .66 if w == 1 else .5)
                if (o == E or o == A and b < 24) and w: s.note('pah', o + k, .34 if w == 1 else .28, v, accordion, .6 if w == 1 else .46, wide=.07, low=.1)
        bl = bassline(seq, 34)
        for i, (b, d, rt, f, nx, c) in enumerate(bl):
            again = i and bl[i - 1][5].name == c.name; ap = nx + (-1 if nx > rt else 1 if nx < rt else -5)
            if d < 3: s.note('tuba', o + b, d * .85, rt, tuba, .82); continue
            s.note('tuba', o + b, 1.0 if o != B else .85, f if again else rt, tuba, .9)
            if o == B: s.note('tuba', o + b + 1, .7, near(c.third, rt + 3), tuba, .6); s.note('tuba', o + b + 2, .8, ap, tuba, .66)
            elif i % 4 == 3 or (o == A and i % 2): s.note('tuba', o + b + 2, .8, ap, tuba, .62)
    # drummer: one bucket, one brush, one foot
    for bar in range(36):
        o = bar * 3; last = bar in (7, 15, 23, 31)
        s.hit('kit', o, bucket, vel=.72); s.hit('kit', o, kick, vel=.45, f=52, sweep=70, dec=.18, click=.1)
        s.hit('kit', o + 1, brushtap, vel=.55); s.hit('kit', o + 2, brushtap, vel=.42); s.hit('kit', o + 1 - .05, swish, .34, vel=.5)
        if bar % 2: s.hit('kit', o + 2.5, swish, .10, vel=.34)
        if 8 <= bar < 32: s.hit('kit', o + 1.5, shaker, vel=.26); s.hit('kit', o + 2.5, shaker, vel=.3)
        if last: [s.hit('kit', o + k, brushtap, vel=x) for k, x in ((1.5, .34), (2.25, .4), (2.5, .46), (2.75, .5))]
        if bar in (0, 8, 24): s.hit('bell', o, bell, 82 + K, vel=.7); s.hit('bell', o + .5, bell, 82 + K, vel=.45) if bar == 0 else None
        if bar % 8 == 5: s.hit('kit', o + 2, wood, 72, vel=.5)
    return s


# ---------------------------------------------------------------- 4. frontier lab
def lab():
    s = Song(116, 28, swing=.53, sub=.25, seed=44); r = s.r; K = -5     # G, then a shameless truck-driver key change
    s.verbs = dict(plate=room(1.7, .022, .8, .8, 5, .012, lo=350, hi=11000, seed=12) * .26, dly=echo(s.spb * .75, .42, 5, 400, 4500) * .45)
    s.trk('lead', -20, .05, 0, dict(plate=-4, dly=-8), lag=.002, hum=.004, hi=9500)
    s.trk('kazoo', -27.5, -.16, 0, dict(plate=-6), lag=.022, hum=.014, lo=250)
    s.trk('whis', -21.5, .1, 0, dict(plate=-1, dly=-8), lag=.010, hum=.010)
    s.trk('brass', -23.5, 0, .55, dict(plate=-5), hum=.003, lo=160)
    s.trk('marim', -27, 0, .6, dict(plate=-4, dly=-9), hum=.004, velh=.12)
    s.trk('ep', -27, -.3, .3, dict(plate=-4), hum=.005, lo=200)
    s.trk('bass', -20.5, 0, 0, {}, lag=.002, hum=.003, eq=[(900, 2, .8)])
    s.trk('kick', -23, 0, 0, {}, hum=.001, velh=.03)
    s.trk('snare', -24, .02, .02, dict(plate=-3), hum=.002, velh=.04)
    s.trk('hats', -30.5, .25, .2, dict(plate=-10), hum=.003, velh=.14)
    s.trk('fx', -28, 0, .3, dict(plate=0), hum=.003)
    A1, B, A2, V = 0, 32, 64, 96
    vamp = 'Bb C | Ab Bb | G5 . | D7 D7b9'                             # crawls back down to the old key, hopes nobody notices
    form = [(A1, chords(T.A_CH, K)), (B, chords(T.B_CH, K)), (A2, chords(T.A_CH2, K + 2)), (V, chords(vamp, 0))]
    hero = lambda m, dur, vel=.8, rr=0: synbrass(m, dur, vel, .008, .1, 4400, .13)
    for o, k_, mel in ((A1, K, T.A1), (A2, K + 2, T.A2)):
        for b, d, m, v in tr(mel, k_, o, .86): s.note('lead', b, d * .88, m, hero, v); s.note('lead', b, d * .8, m + 12, hero, v * .3) if o == A2 else None
    s.sing('kazoo', oops(tr(T.A2, K + 2, A2, .7)), 'kazoo')
    s.sing('whis', oops(tr(T.B, K + 12, B, .66)), 'whistle')
    for b, d, m, v in tr(T.B, K, B, .4): s.note('lead', b, d * .9, m, hero, v)
    for o, seq in form:
        vs = voicings(seq, 64, 4)
        for b, d, c, v in vs:
            if o in (A1, A2):
                stab = [(0, .4, .9), (.75, .2, .7), (1.5, .3, .8), (2.5, .2, .65), (3.25, .3, .85)] if d == 4 else [(0, .35, .9), (.75, .2, .7), (1.5, .3, .8)]
                for k, l, x in stab: s.note('brass', o + b + k, l, v, synbrass, x)
            elif o == B: s.note('brass', o + b, d * .95, v, synbrass, .55, att=.25, rel=.3, cut=1700)
            else:
                for k, l, x in [(0, .3, 1), (.75, .25, .8), (1.5, .3, .9)]: s.note('brass', o + b + k, l, v + [v[0] + 12], synbrass, x)
            ladder = sorted({near(p, q) for p in c.pcs for q in (68, 78)})
            for i in range(int(d * 4)):
                if (i % 16) in (2, 5, 9, 13) and o != B: continue
                s.note('marim', o + b + i * .25, .25, ladder[(i * 3 + int(b)) % len(ladder)], marimba, .7 if i % 4 == 0 else .42)
            s.note('ep', o + b, d * .9, v[:3], epiano, .55)
        for b, d, rt, f, nx, c in bassline(seq, 31):
            hi = rt + 12; ap = nx + (1 if nx < rt else -1)
            pat = [(0, .4, rt, .95), (.75, .2, hi, .75), (1, .2, rt, .6), (1.5, .4, rt, .85), (2.25, .2, hi, .7), (2.5, .4, near(c.fifth, rt + 5), .8), (3, .2, rt, .7), (3.5, .2, near(c.pcs[-1], hi), .7), (3.75, .2, ap, .7)]
            if d == 2: pat = [(0, .4, rt, .95), (.75, .2, hi, .75), (1, .3, near(c.fifth, rt + 5), .75), (1.5, .2, rt, .7), (1.75, .2, ap, .65)]
            if o == V and b == 8: pat = [(0, .3, rt, 1)]
            for k, l, m, v in pat: s.note('bass', o + b + k, l, m, synbass, v)
    for bar in range(28):
        o = bar * 4; brk = bar == 26
        for k in range(4):
            if not (brk and k): s.hit('kick', o + k, kick, vel=.95, f=52, sweep=120, dec=.16)
            if k % 2 and not brk: s.hit('snare', o + k, snare, vel=.85, gate=.17, tone=185); s.hit('snare', o + k, clap, vel=.7)
            if not brk:
                for q in range(4): s.hit('hats', o + k + q * .25, hat, vel=(.32, .2, .55, .24)[q], dec=.08 if q == 2 else .03)
                if q and bar >= 16: s.hit('hats', o + k + .5, shaker, vel=.5)
        if bar % 8 == 7:
            for i in range(8): s.hit('snare', o + 2 + i * .25, snare, vel=.35 + .07 * i, gate=.09, tone=200 + 18 * i)
            s.put('fx', s.t(o + 4) - 1.8, swell(1.8, .8, bar))
        if bar in (0, 8, 16, 24): s.hit('fx', o, metal, 'cym', vel=.8)
    # stop-time bar: everyone poses. somebody drops a pan.
    s.put('fx', s.t(V + 9.5), metal('pan', .9, 1), .5, .9); s.put('fx', s.t(V + 10), metal('pan', .6, 1), .55, .5); s.put('fx', s.t(V + 10.25), metal('pan', .4, 1), .6, .35)
    s.sing('kazoo', [(V + 11, .25, 74, .8), (V + 11.25, .25, 75, .8), (V + 11.5, .45, 74, .9)], 'kazoo')
    for i, m in enumerate((62, 66, 69, 72, 75, 78, 81)): s.note('lead', V + 14 + i * .25, .22, m, hero, .55 + .05 * i)
    return s


# ---------------------------------------------------------------- 5. the moon
def moon():
    s = Song(66, 16, seed=55, tail=9); r = s.r; K = -3
    s.verbs = dict(sky=room(6.0, .05, 1.0, .45, 3, .04, lo=220, hi=7000, seed=21) * .28, dly=echo(s.spb, .5, 6, 400, 2600) * .5)
    s.trk('ther', -19.5, .06, 0, dict(sky=-1, dly=-11), hum=.015)
    s.trk('vln', -22, -.15, 0, dict(sky=-1), hum=.015)
    s.trk('cel', -26, .3, .3, dict(sky=0, dly=-5), hum=.014, velh=.12)
    s.trk('toy', -28, -.35, .1, dict(sky=1, dly=-6), hum=.018, velh=.12)
    s.trk('str', -24.5, 0, .7, dict(sky=-3), hum=.03, lo=130)
    s.trk('pad', -26, 0, .5, dict(sky=-4), lo=90, hi=2600)
    s.trk('harp', -26, -.15, .35, dict(sky=-1, dly=-10), hum=.012, velh=.12)
    s.trk('bass', -23, 0, 0, dict(sky=-13), hum=.012, eq=[(700, 3, .8)])
    s.trk('sub', -27, 0, 0, {})
    s.trk('dust', -38, 0, .9, dict(sky=0))
    A, B = 0, 32
    BCH = 'Am9 . | E7/G# . | Am7/G . | D9/F# . | Fmaj7 . | Fm6 . | Em7 A7 | Dm9 G9'
    form = [(A, chords(T.MOON_CH, K)), (B, chords(BCH, K))]
    mel = [(b, d, m, v) for b, d, m, v in tr(T.MOON_A, K, A, .74)]
    mel = [(b, (mel[i + 1][0] - b if i + 1 < len(mel) and mel[i + 1][0] - b <= 1.0 else d), m, v) for i, (b, d, m, v) in enumerate(mel)]
    s.sing('ther', mel, 'theremin', legato=1.0, port=.085)
    s.sing('ther', tr(T.B, K, B, .8), 'theremin', legato=1.0, port=.085)
    low = [(0, 4, 72), (4, 4, 71), (8, 4, 67), (12, 4, 69), (16, 4, 69), (20, 4, 68), (24, 2, 67), (26, 2, 64), (28, 2, 65), (30, 1.8, 65)]
    s.sing('vln', [(B + b, d, m + K, .6) for b, d, m in low], 'violin', legato=1.0)
    for b, d, m in [(3, .5, 84), (3.25, .5, 88), (7, .5, 83), (7.25, .5, 88), (11, .5, 84), (11.25, .5, 91), (15, .5, 86), (15.25, .5, 89), (18.75, .5, 88), (23, .5, 87), (23.25, .5, 84), (27, .5, 88), (31, .5, 89), (31.25, .5, 95), (31.5, .5, 91)]:
        s.note('cel', A + b, 1.5, m + K, celesta, .6)
    for i, b in enumerate((B, B + 8, B + 16, B + 24)):                  # the toy piano made it to orbit
        for j, m in enumerate((67, 72, 76, 81)): s.note('toy', b + 2.5 + j * .25, .6, m + K + (0 if i in (0, 2) else [0, 0, 0, -2][j]), toy, .4 + .06 * j)
    for o, seq in form:
        for b, d, c, v in voicings(seq, 60, 4):
            s.note('pad', o + b, d, v, pad, .6)
            s.note('str', o + b, d * 1.02, [x + 12 for x in v[1:]] if o == B else v[1:], strings, .5 if o == A else .68, att=.7, rel=1.0)
            lad = sorted({near(p, q) for p in c.pcs for q in (55, 66, 76)})
            for i in range(int(d * 2)):
                j = i if i < len(lad) else 2 * len(lad) - 2 - i
                s.note('harp', o + b + i * .5, 1.4, lad[j % len(lad)], harp, .62 - .02 * i)
        for b, d, rt, f, nx, c in bassline(seq, 33):
            s.note('bass', o + b, min(d, 2.6), rt, upright, .8)
            if d == 4: s.note('bass', o + b + 2.5, 1.4, near(c.fifth, rt + 6), upright, .5)
            s.note('sub', o + b, d * .92, rt if rt > 33 else rt + 12, dubbass, .6)
    for i in range(14): s.put('dust', r.uniform(0, s.len), celesta(float(r.choice([93, 96, 100, 103])) + K, .5, .3), gain=r.uniform(.3, 1))
    return s


@lru_cache(None)
def harp(m, dur, vel=.7, rr=0): return pluck(m, dur, vel, 2.6, .38, .35, None, .25, rr)


# ---------------------------------------------------------------- 6. training run: 25.00 s to the top, twice
def training():
    s = Song(153.6, 32, seed=66); r = s.r
    s.verbs = dict(room=room(1.0, .010, .9, .55, 7, .014, lo=250, hi=8000, seed=31) * .28)
    s.trk('tick', -25.5, .35, 0, dict(room=-6), hum=.001, velh=.05)
    s.trk('pizz', -23, -.25, .1, dict(room=-4), hum=.004)
    s.trk('toy', -26, .3, .1, dict(room=-3), hum=.006)
    s.trk('mute', -20.5, .08, 0, dict(room=-3), lag=.006, hum=.007, lo=230)
    s.trk('str', -25, 0, .6, dict(room=-4), hum=.01, lo=170)
    s.trk('bass', -21.5, 0, 0, dict(room=-14), hum=.003, eq=[(750, 3, .8)])
    s.trk('timp', -25, 0, .1, dict(room=-5), hum=.004)
    s.trk('kit', -24.5, 0, .15, dict(room=-7), hum=.004, velh=.08)
    s.trk('alarm', -31, .5, 0, dict(room=-2), hum=.002)
    # bass climbs a step every two bars; the five-note theme cell runs over the barline so it never sits down
    P = 'Cm Cm/D Cm/Eb Fm Fm/G Ab G7/B Cm'.split(); P2 = 'Cm Db/F Ddim Eb Fm F#dim G7 G7b9'.split()
    for half, (prog, K) in enumerate(((P, 2), (P2, 3))):
        o = half * 64; seq = [(i * 8, 8, T.Ch(c, K)) for i, c in enumerate(prog)]
        cell = [67, 72, 75, 80, 79]
        for i in range(120):
            b = o + i * .5; c = seq[int(i * .5 // 8)][2]; inten = i / 120; m = cell[i % 5] + K - 12
            m = min((near(p, m) for p in (c.pcs if i % 5 != 3 else [(m) % 12])), key=lambda x: abs(x - m))
            if i % 5 < 2 or inten > .12 or half: s.note('pizz', b, .3, m, pizz, .5 + .35 * inten + .1 * (i % 5 == 3))
            if inten > .5: s.note('toy', b, .2, m + 24 if inten > .75 and i % 2 == 0 else m + 12, toy, .25 + .45 * inten)
        for (b, d, c, v), (_, _, rt, f, nx, _) in zip(voicings(seq, 63, 3), bassline(seq, 36)):
            q = b / 64
            rt = 36 + K + [0, 2, 3, 5, 7, 8, 11, 12][int(b / 8)] if not half else 36 + K + [0, 5, 2, 3, 5, 6, 7, 7][int(b / 8)]
            rt -= 12 * (rt > 47)
            step = 1 if q < .5 else .5
            for k in np.arange(0, 8 if b < 56 else 4, step): s.note('bass', o + b + k, step * .7, rt if (k / step) % 4 != 3 else rt + 12, upright, .65 + .3 * q)
            if b >= 8 or half: s.note('str', o + b, 7.8 if b < 56 else 3.8, v if q < .5 else [x + 12 for x in v], strings, .4 + .5 * q, att=.1, rel=.15, trem=10.24)
        for bar in range(16):
            q = bar / 16; bo = o + bar * 4
            for k in range(4):
                s.hit('tick', bo + k, wood, 91 if k % 2 == 0 else 86, vel=.75, d=.035)
                if q >= .5: s.hit('tick', bo + k + .5, wood, 98, vel=.4, d=.025)
                if bar < 15: s.hit('kit', bo + k, bucket, vel=.45 + .4 * q)
                if (q > .25 or half) and bar < 15: s.hit('kit', bo + k + .5, hat, vel=.3 + .3 * q)
                if (q >= .5) and k % 2 and bar < 14: s.hit('kit', bo + k, snare, vel=.6, tone=210, dec=.12)
            if bar % 2 == 0: s.hit('timp', bo, timp, 38 + K, vel=.7 + .25 * q)
            if q >= .5: s.hit('timp', bo + 3.5, timp, 45 + K - 2, vel=.6)
        for i in range(32 + 1):
            b = o + 52 + i * (.25 if i < 32 else 0)
            if b < o + 60: s.hit('kit', b, snare, vel=.2 + .022 * i, tone=200 + 3 * i, dec=.09)
        s.put('kit', s.t(o + 60) - 2.4, swell(2.4, .9, half, .3))
        # hit exactly on 23.44 s, tumble, then the clock alone for two beats: 25.00
        for f in (kick, bucket): s.hit('kit', o + 60, f, vel=1.0)
        s.hit('timp', o + 60, timp, 38 + K, vel=1); s.hit('kit', o + 60, metal, 'lid', vel=.8)
        for i, m in enumerate((80, 79, 75, 72, 68, 67)): s.note('toy', o + 60.5 + i * .5, .3, m + K, toy, .7 - .05 * i)
        s.note('bass', o + 60, 1, 31 + K, upright, 1.0)
        for i, b in enumerate((50, 54, 57, 58, 58.5, 59, 59.5)): s.hit('alarm', o + b, organ, 88 + K, .12, vel=.7)
    s.sing('mute', oops(tr([n for n in T.M1 if n[0] < 28], 3 - 12, 64 + 0, .6)) + [(64 + 28 + b, d, m + 3 - 12, v) for b, d, m, v in
           [(0, 2.6, 74, .7), (3, 1, 75, .7), (4, 3.6, 77, .75), (8, 3, 77, .75), (11, 1, 79, .8), (12, 3.6, 81, .8), (16, 1.5, 83, .85), (18, 1, 79, .8), (19, 1, 83, .85), (20, 3.8, 84, .9), (24, 3.8, 86, .95), (28, 3.9, 87, 1.0)]], 'mute')
    s.sing('mute', [(33 + b, d, m + 2 - 12, v) for b, d, m, v in [(0, 1, 67, .5), (3, 1, 68, .55), (4, 2, 67, .5), (8, 1, 68, .6), (11, 1, 70, .6), (12, 2, 68, .6), (16, 2, 74, .7), (19, 1, 71, .7), (20, 3, 74, .75), (23.2, 3.4, 79, .9)]], 'mute')
    return s


# ---------------------------------------------------------------- 7. oh no
def singularity():
    s = Song(120, 45, seed=77, loop=False, tail=.5); r = s.r             # tempo map below does the real work
    # beats -> seconds. chaos accelerates to beat 48, silence, then the slow half
    bt = [0]; bpm = []
    for b in range(180): bpm.append(np.interp(b, [0, 44, 47], [126, 208, 214]) if b < 48 else np.interp(b, [48, 112, 124, 140], [78, 86, 80, 56]))
    for x in bpm: bt.append(bt[-1] + 60 / x)
    s.ntempo = (np.arange(181), np.array(bt)); t48 = bt[48]; gap = 1.6
    s.ntempo = (np.concatenate([np.arange(48), [47.999], np.arange(48, 181)]), np.concatenate([bt[:48], [t48], np.array(bt[48:]) + gap]))
    end = s.warp(132) + 6.6; s.len = end; s.N = n_(end); s.L = s.N
    s.verbs = dict(sky=room(5.5, .04, 1.0, .5, 4, .035, lo=200, hi=8500, seed=41) * .28, room=room(.9, .01, 1, .5, 8, .014, lo=250, seed=42) * .3)
    dry = dict(room=-4); big = dict(sky=-3)
    for n, l, p, sp, sd, k in [
        ('c_toy', -25, .4, .2, dry, {}), ('c_brass', -25, -.3, .4, dry, dict(lo=180)), ('c_kaz', -25.5, .6, 0, dry, dict(lo=250)), ('c_gtr', -26, -.6, .1, dry, {}), ('c_org', -27, .1, .4, dry, dict(lo=180)),
        ('c_bass', -23, 0, 0, {}, {}), ('c_kit', -23.5, 0, .3, dry, {}), ('c_junk', -26, 0, .9, dry, {}), ('rise', -23, 0, 0, big, {}),
        ('toy', -23.5, .05, .05, dict(sky=-2), {}), ('hit', -20, 0, 0, dict(sky=0), {}), ('ther', -23, .12, 0, big, {}), ('str', -22, 0, .8, big, dict(lo=100)), ('hstr', -24, 0, .4, big, {}), ('choir', -23, 0, .8, big, dict(lo=150)),
        ('brass', -22.5, -.1, .4, big, {}), ('bass', -23, 0, 0, {}, dict(eq=[(700, 3, .8)])), ('timp', -23.5, 0, .1, big, {}), ('kit', -26, 0, .2, big, {}), ('cel', -26.5, 0, .6, dict(sky=-1), {}), ('pizz', -27, -.4, .2, big, {})]:
        s.trk(n, l, p, sp, sd, hum=.006 if n.startswith('c_') else .014, **k)
    # --- everyone plays the tune at once, in every key they ever learned
    keys = [0, 3, 4, -5, 6, 1]
    def bit(tk, b0, mel, sh, fn, vel): [s.note(tk, b, d * .9, m, fn, v) for b, d, m, v in tr(mel, sh, b0, vel) if b < 47.4]
    twang = lambda m, dur, vel=.8, rr=0: pluck(m, dur, vel, 2.0, .7, .11, None, .05, rr)
    half = [n for n in T.A1 if n[0] < 16]
    bit('c_toy', 0, half, 0, toy, .85); bit('c_gtr', 8, half, 3 - 12, twang, .8); bit('c_brass', 16, half, -5, synbrass, .85); bit('c_toy', 18, half, 6, toy, .8)
    bit('c_org', 24, half, 4, organ, .7); bit('c_gtr', 28, half, 1, twang, .85); bit('c_toy', 33, half, 9, toy, .9); bit('c_brass', 32, half, -4, synbrass, .9)
    s.sing('c_kaz', [n for n in tr(half, 4, 12, .8) + tr([n for n in half if n[0] < 11], 7, 29, .85) if n[0] < 46], 'kazoo')
    s.sing('c_kaz', [(40 + i * .5, .5, 72 + i * 1.5 + (i % 2) * 3, .9) for i in range(15)], 'kazoo')
    for i in range(96):
        b = i * .5; q = i / 96; k = keys[int(b // 8) % 6]
        s.note('c_bass', b, .35, 36 + k % 12 + (0, 7, 12, 7)[i % 4] - 12 * (k % 12 > 7) + int(q * 5), synbass if (i // 16) % 2 else upright, .85)
        s.hit('c_kit', b, bucket if i % 4 else kick, vel=.6 + .3 * q)
        if i % 4 == 2: s.hit('c_kit', b, snare, vel=.7, tone=200)
        if q > .4: s.hit('c_kit', b + .25, hat, vel=.3 + .4 * q)
        if q > .66:
            for j in range(4): s.hit('c_kit', b + j * .125, snare, vel=.2 + .5 * (q - .5), dec=.07, tone=200 + 160 * q)
        if r.random() < .16 + .4 * q: s.hit('c_junk', b, metal, str(r.choice(['lid', 'pan', 'bottle', 'pipe', 'coin'])), vel=.7)
        if q > .5 and i % 3 == 0: s.note('c_org', b, .3, [int(x) for x in 60 + int(q * 14) + np.array([0, 3, 6, 9])], organ, .6)
    N = n_(t48); t = np.arange(N) / SR; q = np.clip((t - t48 * .35) / (t48 * .65), 0, 1)       # a tone that rises for ever
    y = np.zeros(N)
    for i in range(7):
        x = (i / 7 + (t / t48) ** 1.7 * 1.6) % 1; y += np.sin(PI2 * np.cumsum(55 * 2 ** (x * 7)) / SR) * np.sin(np.pi * x) ** 2
    s.put('rise', 0, fade(y * .3 * q ** 1.6, .01, .003)); s.put('rise', t48 - 4, swell(4.0, 1.0, 3, .02))
    # --- silence. a toaster pops. then a very small piano.
    s.put('hit', t48, mix(kick(1.0, 38, 150, .9), timp(24, .9) * .8, metal('gong', .9, 1) * .5), 0)
    s.put('toy', t48 + gap - .05, mix(celesta(96, 1.5, .9), celesta(103, 1.2, .4)) * .5, .3)
    o = 52
    for b, d, m, v in tr([n for n in T.A1 if n[0] < 28], 0, o, .7): s.note('toy', b, d, m, toy, v)
    A = voicings(chords('Cmaj9 . | Am9 . | Dm9 . | G7 . | Cmaj7 C7/E | Fmaj7 Fm6 | C6/G A7'), 60, 4)
    for b, d, c, v in A:
        if b >= 8: s.note('str', o + b, d, v, strings, .28 + .02 * b, att=.9, rel=1.2)
        if b >= 16: s.note('choir', o + b, d, v[1:], choir, .3 + .02 * (b - 16), vow='u', att=.8)
        if b >= 4: s.note('cel', o + b + 3 if d == 4 else o + b + 1, 1, v[-1] + 24, celesta, .5)
    for b, d, rt, f, nx, c in bassline(chords('Cmaj9 . | Am9 . | Dm9 . | G7 . | Cmaj7 C7/E | Fmaj7 Fm6 | C6/G A7'), 33):
        if b >= 8: s.note('bass', o + b, d * .9, rt, upright, .6 + .01 * b)
    s.sing('ther', [(o + b, d, m, v) for b, d, m, v in [(16, 3, 67, .35), (19, 1, 70, .4), (20, 2, 72, .45), (22, 2, 72, .5), (24, 2, 76, .55), (26, 2, 81, .6)]], 'theremin', legato=1, port=.1)
    # bridge: the ground walks down while the tune walks up
    o = 80; seq = chords(T.B_CH)
    s.sing('ther', tr(T.B[:-1], 0, o, .82), 'theremin', legato=1, port=.09)
    for b, d, m, v in tr(T.B[:-1], 0, o, .62): s.note('hstr', b, d, m, strings, v, att=.12, rel=.35, hi=4500)
    for b, d, c, v in voicings(seq, 60, 4):
        q = b / 32; s.note('str', o + b, d, v + [v[0] + 12], strings, .55 + .3 * q, att=.35, rel=.8); s.note('choir', o + b, d, [x + 12 for x in v[:3]], choir, .45 + .3 * q, vow='o' if b < 16 else 'a', att=.4)
        lad = sorted({near(p, k) for p in c.pcs for k in (72, 84)})
        for i in range(int(d * 4)): s.note('pizz' if i % 2 else 'cel', o + b + i * .25, .4, lad[(i * 2 + i // 3) % len(lad)], pizz if i % 2 else celesta, .35 + .25 * q)
        if b >= 16: s.note('brass', o + b, d * .95, [x - 12 for x in v[1:]], synbrass, .5 + .2 * q, att=.12, rel=.3, cut=1800)
    for b, d, rt, f, nx, c in bassline(seq, 33): s.note('bass', o + b, d * .95, rt, upright, .85); s.note('str', o + b, d, rt, strings, .6, att=.2)
    for b in range(0, 32, 4): s.hit('timp', o + b, timp, 36 + (0, 4, 7, 6, 5, 5, 4, 2)[b // 4], vel=.5 + .012 * b)
    for i in range(24): s.hit('timp', o + 29 + i * .125, timp, 43, vel=.2 + .03 * i)
    s.put('kit', s.warp(112) - 3.0, swell(3.0, .9, 5, .3))
    # home: the four-note climb, enormous, and then it just keeps opening
    o = 112; s.hit('kit', o, metal, 'cym', vel=1.0); s.hit('timp', o, timp, 36, vel=1.0)
    tune = [(0, 1, 67), (1, 1, 72), (2, 1, 76), (3, 3, 81), (6, 1.6, 79), (8, 1, 77), (9, 1, 81), (10, 2, 86), (12, 2, 83), (14, 1.8, 79), (16, 8, 84)]
    s.sing('ther', [(o + b, d, m, .85) for b, d, m in tune[:-1]] + [(o + 16, 6, 84, .8)], 'theremin', legato=1, port=.1)
    for b, d, m in tune: s.note('hstr', o + b, d, [m, m - 12], strings, .75, att=.1, rel=1.2, hi=5200); s.note('brass', o + b, d * .96, m - 12, synbrass, .75, att=.06, rel=.4, cut=2400)
    fin = [(0, 3, 'Cadd9', 36), (3, 3, 'Fmaj7', 41), (6, 2, 'Em7', 40), (8, 2, 'Dm9', 38), (10, 2, 'F6', 41), (12, 4, 'G7', 43), (16, 7, 'Cmaj9', 36)]
    for (b, d, c, v), (_, _, _, rt) in zip(voicings([(b, d, T.Ch(c)) for b, d, c, _ in fin], 60, 4), fin):
        s.note('str', o + b, d, v + [x + 12 for x in v[:2]], strings, .8, att=.15, rel=1.8 if b == 16 else .7); s.note('choir', o + b, d, [x + 12 for x in v[:3]], choir, .8, vow='a', att=.25, rel=2 if b == 16 else .7)
        s.note('bass', o + b, d, rt, upright, .95); s.note('str', o + b, d, rt, strings, .7, att=.12, rel=1.5); s.hit('timp', o + b, timp, rt, vel=.85)
        lad = sorted({near(p, k) for p in T.Ch(c.name).pcs for k in (74, 86)})
        for i in range(int(d * 3)): s.note('cel', o + b + i / 3, .8, lad[(i * 3) % len(lad)], celesta, .55)
    # last word: the toy piano trips over its own feet, and the toast is done
    e = s.warp(o + 21)
    for i, (dt, m, v) in enumerate(((0, 67, .5), (.34, 72, .5), (.68, 76, .55), (1.05, 81, .65), (1.7, 75, .55), (2.15, 76, .6))): s.put('toy', e + dt, toy(m, .8, v, i), .1, 1.3)
    s.put('toy', e + 4.0, mix(celesta(96, 1.5, .9), celesta(103, 1.2, .4)) * .55, .3)
    return s


ALL = dict(m_alley=(alley, -18), m_laundry=(laundry, -18), m_pool=(pool, -18), m_ferry=(ferry, -18), m_lab=(lab, -18), m_moon=(moon, -18), m_training=(training, -18), m_singularity=(singularity, -17))


def make(name, report=False):
    import synth; synth.rng = np.random.default_rng(7); f, l = ALL[name]; s = f(); kw = {}
    if name == 'm_singularity': kw = dict(glue=(-14, 1.6), shape=([0, s.len - 1.2, s.len], [1, 1, 0]))
    if name == 'm_moon': kw = dict(glue=(-16, 1.5))
    return s, s.render(l, report=report, **kw)


if __name__ == '__main__':
    from scipy.io import wavfile; out = os.environ.get('OUT', '.')
    for k in sys.argv[1:] or ALL:
        print(k); s, x = make(k, True); wavfile.write(f'{out}/{k}.wav', SR, (x * 32767).astype(np.int16))
