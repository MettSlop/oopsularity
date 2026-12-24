"""Six places, six different records, one tune that keeps turning up in them uninvited, a race and a finale. python places.py [name...] renders wavs to $OUT and stems report."""
import sys, os
import numpy as np
from synth import *
import theme as T
from theme import tr, tune, chords, voicings, open_voicings, near, under, oops


def bassline(seq, lo=33):
    """[(beat, dur, Ch)] -> [(beat, dur, root midi, fifth midi, next root)]"""
    o = []; p = lo + 5
    for i, (b, d, c) in enumerate(seq):
        r = near(c.bass, p); r += 12 * (r < lo) - 12 * (r > lo + 13); p = r
        f = near(c.fifth if c.bass == c.root else c.root, r - 3); f += 12 * (f < lo - 2); o.append([b, d, r, f, None, c])
    for x, y in zip(o, o[1:] + o[:1]): x[4] = y[2]
    return o


# ---------------------------------------------------------------- 1. behind the kebab shop: trip hop, F minor, raining
def alley():
    s = Song(72, 18, swing=.6, sub=.25, seed=11); r = s.r; s.air = -1; old = tape(s.L, (.10, 29), (.05, 97))
    s.verbs = dict(room=room(.8, .010, 1.1, .4, 8, .014, lo=220, hi=5000, seed=2) * .2, street=room(2.6, .035, 1.0, .35, 6, .034, lo=300, hi=4500, seed=4) * .24, dly=echo(s.spb * .75, .42, 6, 450, 2000) * .5)
    s.trk('horn', -21, .14, 0, dict(street=-4, dly=-9), lag=.030, hum=.014, lo=260, fx=old)
    s.trk('keys', -24, -.12, 0, dict(room=-6, street=-14), lag=.020, hum=.008, velh=.1, lo=120, hi=3800, fx=lambda x: panner(s.L, 72, .28)(old(x)))
    s.trk('solo', -21.5, -.2, 0, dict(street=-6, dly=-7), lag=.022, hum=.012, hi=4500, fx=old)
    s.trk('str', -30, 0, .7, dict(street=-3), hum=.02, lo=260, hi=2600, fx=tape(s.L, (.16, 23), (.06, 71)))
    s.trk('bass', -21, 0, 0, dict(room=-15), lag=.018, hum=.008, eq=[(700, 3, .8), (60, -1.5, 1)])
    s.trk('kit', -21, 0, .04, dict(room=-9), lag=.004, hum=.004, velh=.06, fx=dusty)
    s.trk('hats', -31, .22, .06, dict(room=-10), lag=.008, hum=.006, velh=.16, fx=lambda x: dusty(x, 2, 9, 7500))
    s.trk('toy', -25, .3, .05, dict(street=-1, dly=-6), hum=.014, lo=350, hi=3200, fx=old)
    s.trk('dust', -36, 0, 0, {})
    A, B, X = 0, 32, 64
    form = [(A, chords('Fm9 . | Dbmaj7 . | Bbm9 . | C7b9 . | Fm9 . | Dbmaj7 . | Gm7b5 C7b9 | Fm9 .')), (B, chords('Dbmaj7 . | Cm7 . | Bbm9 . | Eb9 . | Abmaj7 . | Dbmaj7 . | Gm7b5 . | C7b9 .')), (X, chords('Fm9 . | Bbm9 C7b9'))]
    horn = tune('-:.5 C5:.25 Eb5:.25 C5 Ab4:.5 G4:1.5 | _:.5 F4:.5 Ab4:.5 C5:1.5 - | -:.5 Db5:.25 F5:.25 Db5 Bb4:.5 Ab4:1.5 | _:.5 G4:.5 Bb4:.5 Db5 C5:.5 - |'
                '-:.5 C5:.25 Eb5:.25 F5 Eb5:.5 C5:1.5 | _:.5 Ab4:.5 C5:.5 F5 Eb5:.25 Db5:.25 C5 | -:.5 Db5:.5 Bb4:.5 F4:.5 E4 G4:.5 Bb4:.5 | Ab4:.75 G4:.25 F4:2 -')
    keys = tune('F5:.5 Ab5:.25 C6:.75 Ab5:.5 F5:.5 Eb5:1.5 | -:.5 Eb5:.5 G5:.25 Bb5:.75 G5:.5 Eb5:1.5 | Db5:.5 F5:.25 Ab5:.75 F5:.5 Db5:.5 C5:1.5 | -:.5 Db5:.5 F5:.25 G5:.75 F5:.5 Db5:.5 -')
    high = tune('C5:1.5 Eb5:.5 G5:1.5 Eb5:.5 | F5:2.5 Eb5:.5 C5 | Db5:1.5 Bb4:.5 F5:1.5 Db5:.5 | E5:1.5 Db5:.5 C5 Bb4:.5 G4:.5')
    s.sing('horn', tr(horn, 0, A, .72) + tr(high, 0, B + 16, .78), 'harmon', legato=.96, port=.03)
    for b, d, m, v in tr(keys, 0, B, .7): s.note('solo', b, d * .95, m, epiano, v)
    for b, m in ((3, 72), (3.25, 77), (11.25, 80), (11.5, 77), (19, 75), (19.25, 80), (27.5, 79), (27.75, 76), (31, 72), (31.25, 75), (31.5, 79)): s.note('solo', A + b, .6, m, epiano, .5)
    for b, d, m in ((.5, .5, 72), (1, .5, 77), (1.5, .5, 80), (2, 1, 85), (3, .5, 84), (4, .5, 79), (4.75, 1.2, 80), (6.5, .5, 77), (7, .8, 76)): s.note('toy', X + b, d, m, toy, .6)      # the old tune, on a music box somebody threw out
    for o, seq in form:
        for b, d, c, v in open_voicings(seq, 61):
            hits = [(0, 1.6, .7), (1.75, .5, .42), (2.5, 1.4, .56)] if d == 4 else [(0, 1.4, .66), (1.5, .45, .42)]
            if o == X: hits = [(0, d - .2, .6)]
            for k, l, x in hits:
                for j, m in enumerate(v): s.note('keys', o + b + k + .025 * j, l, m, epiano, x)
            if o != A: s.note('str', o + b, d * .97, [x + 12 for x in v[1:]], strings, .5, att=.6, rel=.7)
        for b, d, rt, f, nx, c in bassline(seq, 28):
            up = nx + (1 if nx < rt else -1)
            pat = [(0, 1.3, rt, .95), (1.75, .25, rt, .55), (2.5, .8, f if b % 8 else near(c.third, rt + 3), .75), (3.5, .25, rt + 12 if rt < 34 else f, .5), (3.75, .25, up, .6)] if d == 4 else [(0, 1, rt, .9), (1.5, .4, f, .65)]
            if o == X: pat = [(0, d * .85, rt, .85)]
            for k, l, m, v in pat: s.note('bass', o + b + k, l, m, upright, v)
    for bar in range(18):
        o = bar * 4
        if bar == 16: s.hit('kit', o, kick, vel=.9, f=52, sweep=60, dec=.24, click=.12); continue
        if bar == 17:
            for k, v in ((2.5, .3), (2.75, .42), (3, .7), (3.5, .45), (3.75, .6)): s.hit('kit', o + k, snare, vel=v, dec=.12, tone=178, bright=5200)
            continue
        for k, v in (((0, .95), (1.75, .5), (2.5, .85)), ((0, .95), (.75, .45), (2.25, .7), (2.5, .8)))[bar % 2]: s.hit('kit', o + k, kick, vel=v, f=52, sweep=60, dec=.24, click=.12)
        for k in (1, 3): s.hit('kit', o + k, snare, vel=.85, dec=.17, tone=178, bright=5200); s.hit('kit', o + k, brushtap, vel=.4)
        for k in ((1.75,), (3.25, 3.75), (.75,), (1.75, 3.75))[bar % 4]: s.hit('kit', o + k, snare, vel=.2, dec=.08, tone=190, bright=4200)
        for k in range(8): s.hit('hats', o + k * .5, hat, vel=.5 if k % 2 == 0 else .34, dec=.12 if k == 7 and bar % 4 == 3 else .035)
        for k in ((.75,), (2.75, 1.25), (3.25,), (.25, 2.75))[bar % 4]: s.hit('hats', o + k, hat, vel=.2, dec=.025)
    s.pump(['keys', 'str', 'dust'], [b * 4 + k for b in range(16) for k in ((0, 2.5) if b % 2 == 0 else (0, 2.25))], -3.5, .5); s.put('dust', 0, crackle(s.L, 33))
    return s


def crackle(L, turns):
    """run-out groove: hiss, dust, and one scratch that comes round every turn"""
    r = np.random.default_rng(5); y = np.zeros((L, 2)); X = np.fft.rfftfreq(L, 1 / SR); sh = np.exp(-(X / 7000) ** 2) / np.sqrt(np.maximum(X, 200))
    for c in (0, 1): n = irfft(sh * np.exp(1j * r.uniform(0, PI2, len(X))), L); y[:, c] = n / n.std() * .010
    def pop(t, g, f, p): x = np.exp(-np.arange(260) / SR * f) * r.standard_normal(260) * g; i = (int(t * L) + np.arange(260)) % L; y[i, 0] += x * (1 - p); y[i, 1] += x * p
    for _ in range(int(L / SR * 11)): pop(r.random(), .22 * r.random() ** 3 + .02, r.uniform(900, 5000), r.random())
    for k in range(turns): pop(k / turns + .003, .13, 1400, .5); pop(k / turns + .0052, .08, 2200, .5)
    return y


# ---------------------------------------------------------------- 2. laundromat: bossa nova, D major, half past eight, everything smells of soap
def laundry():
    s = Song(112, 28, swing=.52, seed=22); r = s.r
    s.verbs = dict(hall=room(1.5, .016, .7, .75, 7, .018, lo=350, hi=11000, seed=5) * .26)
    s.trk('vib', -21, .16, .05, dict(hall=-5), lag=.004, hum=.007)
    s.trk('flute', -21, -.16, 0, dict(hall=-3), lag=.012, hum=.010, lo=300)
    s.trk('gtr', -24, -.42, .03, dict(hall=-9), lag=.002, hum=.006, lo=130, eq=[(3200, 3, .8)])
    s.trk('bass', -23, 0, 0, dict(hall=-20), lag=.006, hum=.005, eq=[(800, 3, .8), (70, -3, 1)])
    s.trk('str', -28.5, 0, .7, dict(hall=-4), hum=.015, lo=280, hi=6500)
    s.trk('rim', -28, .3, 0, dict(hall=-6), hum=.004)
    s.trk('shk', -29, .5, .05, dict(hall=-12), hum=.004, velh=.1)
    s.trk('kit', -29, 0, .05, dict(hall=-14), hum=.004)
    s.trk('ting', -34, -.6, .1, dict(hall=-2), hum=.005)
    s.trk('soap', -33, 0, .9, dict(hall=-2), hum=.02)
    A, A2, B, C = 0, 32, 64, 96
    form = [(A, chords('Dmaj9 . | Dmaj9 . | Em9 . | A13 . | F#m7 . | B7b9 . | Em9 . | A13 .')), (A2, chords('Dmaj9 . | Dmaj9 . | Em9 . | A13 . | Gmaj7 . | Gm6 . | F#m7 B7b9 | Em9 A13')),
            (B, chords('Fmaj9 . | Fmaj9 . | Gm7 . | C13 . | Abmaj7 . | Abmaj7 . | Em7b5 . | A7b9 .')), (C, chords('Gmaj7 . | Gm6 . | D6 . | Em9 A13'))]
    seqs = [(o + b, d, c) for o, q in form for b, d, c in q]; at = lambda b: next(c for x, d, c in seqs if x <= b % s.beats < x + d)
    v1 = tune('F#5 A5:.5 F#5 E5:.5 C#5 | E5:1.5 D5:.5 -:.5 A4:.5 B4:.5 C#5:.5 | D5 F#5:.5 D5 B4:.5 G4 | B4:1.5 C#5:.5 -:.5 E5:.5 F#5:.5 G5:.5 | A5 C#6:.5 A5 E5:.5 C#5 | D#5:1.5 F#5:.5 -:.5 A5:.5 C6 | B5 G5:.5 F#5 E5:.5 D5 | C#5 F#5:1.5 E5:.5 -')
    v2 = [n for n in v1 if n[0] < 16] + [(b + 16, d, m) for b, d, m in tune('B5 D6:.5 B5 A5:.5 F#5 | Bb5:1.5 G5:.5 E5 D5 | C#5 E5:.5 A5 F#5:.5 D#5:.5 C5:.5 | B4 D5:.5 F#5 E5:.5 C#5:.5 -:.5')]
    br = tune('A5:3 G5:.5 E5:.5 | C5:2 -:.5 C5:.5 F5:.5 A5:.5 | Bb5:3 A5:.5 F5:.5 | D5:2 -:.5 E5:.5 G5:.5 Bb5:.5 | C6:3 Bb5:.5 G5:.5 | Eb5:2 -:.5 Eb5:.5 G5:.5 C6:.5 | Bb5:2 G5 E5 | C#5:1.5 E5:.5 G5:.5 Bb5:.5 C#6')
    end = tune('B5 D6:.5 B5 A5:.5 F#5 | Bb5:1.5 G5:.5 E5 D5')
    for b, d, m, v in tr(v1, 0, A, .8): s.note('vib', b, max(d, .8), m, vibes, v)
    s.sing('flute', tr(v2, 0, A2, .72), 'flute'); s.sing('flute', tr(br, 0, B, .74), 'flute', legato=.97)
    for b, d, m, v in tr([n for n in v2 if n[0] < 28], 0, A2, .5):
        if d >= 1: s.note('vib', b, d, under(m, at(b)), vibes, v)                              # stands half a step behind the flute and agrees
    for bar in range(8):                                                                        # vibes fill the long notes with bubbles
        c = at(B + bar * 4); lad = sorted({near(p, q) for p in (c.third, c.fifth, c.seventh) for q in (70, 80)})
        for j, k in enumerate((1, 1.5, 2, 2.5) if bar % 2 == 0 else (0, 1, 1.5)): s.note('vib', B + bar * 4 + k, 1.2, lad[(j * 2 + bar) % len(lad)], vibes, .5 + .06 * j)
    for b, d, m, v in tr(end, 0, C, .8): s.note('vib', b, max(d, .8), under(m, at(b)), vibes, v * .8)
    s.sing('flute', tr(end, 0, C, .74), 'flute')
    for i, (b, d, m) in enumerate(((8, .5, 69), (8.5, .5, 74), (9, .5, 78), (9.5, 1, 83), (10.5, .7, 81), (11.5, .4, 77), (12, 1.2, 78), (13.5, .5, 74), (14, 1, 73), (15, .8, 76))): s.note('vib', C + b, max(d, .7), m, vibes, .74)   # you know this one
    s.sing('flute', [(C + 12, 1.4, 83, .5), (C + 13.5, .5, 79, .5), (C + 14, 1.8, 78, .55)], 'flute')
    for o, seq in form:
        vs = open_voicings(seq, 60); va = lambda b: next(v for x, d, c, v in vs if x <= b < x + d)
        n = int(seq[-1][0] + seq[-1][1])
        for i in range(0, n, 8):
            for k, l, x in ((0, .9, .8), (1, .4, .55), (2.5, .8, .75), (3.5, 1.2, .7), (5, .8, .62), (6, .4, .55), (7, .45, .7)):
                if i + k >= n: continue
                b = i + k; v = va(min(b + .5 if k == 3.5 else b, n - .1))
                for j, m in enumerate(v): s.note('gtr', o + b + .012 * j, l, m, nylon, x * (1 if j else .85))
        for b, d, rt, f, nx, c in bassline(seq, 31):
            for k, l, m, v in ([(0, 1.35, rt, .9), (1.5, .45, f, .6), (2, 1.35, f, .8), (3.5, .45, nx, .62)] if d == 4 else [(0, 1.35, rt, .88), (1.5, .45, f, .6)]): s.note('bass', o + b + k, l, m, upright, v)
        if o in (B, C):
            for b, d, c, v in open_voicings(seq, 71, 3): s.note('str', o + b, d * .98, v, strings, .5, att=.35, rel=.5, hi=5000)
    for bar in range(28):
        o = bar * 4
        for k in ((0, 1.5, 3) if bar % 2 == 0 else (1, 2.5)): s.hit('rim', o + k, wood, 88, vel=.7, d=.035); s.hit('rim', o + k, brushtap, vel=.18)
        for k in range(8): s.hit('shk', o + k * .5, shaker, vel=(.5, .26, .36, .3)[k % 4], sec=.075); s.hit('shk', o + k * .5 + .25, shaker, vel=.14, sec=.05) if bar >= 8 else None
        for k, v in ((0, .6), (1.5, .35), (2, .62), (3.5, .35)): s.hit('kit', o + k, kick, vel=v, f=58, sweep=40, dec=.13, click=.08)
        if bar % 4 == 3: s.hit('ting', o + 3, metal, 'coin', vel=.6); s.hit('ting', o + 3.5, metal, 'coin', vel=.4)
        if bar in (0, 8, 16, 24): s.hit('ting', o, bell, 98, vel=.45, sec=1.6)
    for i in range(34):
        f = r.uniform(900, 2400); t = tt(.07); s.put('soap', s.t(round(r.uniform(0, s.beats) * 2) / 2), fade(np.sin(PI2 * np.cumsum(f * (1 + 1.1 * t / .07)) / SR) * np.exp(-t * 55), .001) * r.uniform(.2, .5))
    return s


# ---------------------------------------------------------------- 3. drained municipal pool: surf rock, E minor, no water whatsoever
def pool():
    s = Song(172, 44, seed=33); r = s.r
    s.verbs = dict(spring=spring(2.4, 3) * .42, tiles=room(1.5, .020, .8, .6, 9, .024, lo=300, hi=8000, seed=8) * .22)
    amp = lambda x: np.tanh(x * 2.2) / 1.6
    s.trk('gtr', -19, .10, .02, dict(spring=-1, tiles=-14), lag=.002, hum=.003, velh=.05, lo=95, eq=[(2700, 5, .9), (380, -2, 1)], fx=amp)
    s.trk('high', -22.5, -.24, .02, dict(spring=0, tiles=-12), lag=.004, hum=.004, lo=200, eq=[(3000, 4, .9)], fx=amp)
    s.trk('chop', -25.5, -.5, .02, dict(spring=-7), lag=.002, hum=.004, lo=220, eq=[(2400, 3, 1)])
    s.trk('wob', -26, .5, .02, dict(spring=-3), hum=.004, lo=200, fx=lambda x: shiver(s.L, 44 * 6, .75)(np.tanh(x * 1.6)))
    s.trk('org', -21, -.2, .05, dict(tiles=-7, spring=-14), hum=.004, lo=260)
    s.trk('bass', -21.5, 0, 0, dict(tiles=-18), lag=.002, hum=.003, eq=[(900, 4, .8), (60, -2, 1)])
    s.trk('kick', -24, 0, 0, dict(tiles=-14), hum=.002, velh=.05)
    s.trk('snare', -21.5, .06, .02, dict(tiles=-6, spring=-16), hum=.003, velh=.08)
    s.trk('toms', -21, 0, 0, dict(tiles=-6), hum=.003, velh=.08)
    s.trk('cym', -28, .3, .1, dict(tiles=-9), hum=.003, velh=.12)
    s.trk('tamb', -30, -.45, .03, dict(tiles=-9), hum=.004, velh=.1)
    I, A, B, C, X = 0, 16, 80, 112, 144
    a8 = 'Em . | Em . | C . | C . | Am . | Am . | '
    form = [(I, chords('Em . | Em . | Em . | B7 .')), (A, chords(a8 + 'B7 . | B7 .')), (A + 32, chords(a8 + 'B7 . | Em .')), (B, chords('G . | D . | C . | B7 . | G . | D . | Am B7 | Em .')), (C, chords(a8 + 'B7 . | Em .'))]
    a = 'E4:1.5 F#4:.5 G4 B4 | A4:1.5 G4:.5 F#4 G4 | E4:3 D4:.5 C4:.5 | E4:2 - B3:.5 D4:.5 | C4:1.5 D4:.5 E4 A4 | G4:1.5 F#4:.5 E4 C4 | '
    A1 = tune(a + 'D#4:3 E4:.5 F#4:.5 | B3:2 -:.5 B3:.5 C4:.5 D#4:.5'); A2 = tune(a + 'F#4 A4 G4 D#4 | E4:3 -')
    BB = tune('D5 B4:.5 D5 G5 F#5:.5 | A5:2 F#5 D5 | E5 C5:.5 E5 G5 E5:.5 | D#5:2 F#5 B4 | D5 B4:.5 D5 G5 A5:.5 | B5 A5 F#5 D5 | C5:.5 E5:.5 A5 F#5:.5 D#5:.5 B4 | E5:3 -')
    def pick(tk, mel, sh, o, vel):                                                              # long notes get the wrist
        for b, d, m, v in tr(mel, sh, o, vel):
            v = max(v, .5)
            if d < 1: s.note(tk, b, d * .95, m, twang, v); continue
            n = int(round((d - (.12 if d > 1.5 else 0)) / .25))
            for i in range(n): s.note(tk, b + i * .25, .25, m, twang, v * (1.0 if i == 0 else .78 if i % 2 == 0 else .62))
    def slide(tk, b, m0, m1, beats, v=.8):
        n = abs(m1 - m0)
        for i in range(n): s.note(tk, b + beats * i / n, beats / n * 1.1, m0 + (i if m1 > m0 else -i), twang, v * (.9 - .3 * i / n))
    pick('gtr', A1, 0, A, .95); pick('gtr', A2, 0, A + 32, .95); pick('gtr', A2, 0, C, .95); pick('high', A2, 12, C, .85)
    slide('gtr', I, 76, 40, 2); s.note('gtr', I + 2, 2, 40, twang, .9); slide('gtr', I + 8, 71, 40, 2); s.note('gtr', I + 10, 2, 40, twang, .9)
    for b, m in ((4, 40), (4.5, 40), (5, 43), (5.5, 45), (6, 46), (6.5, 45), (7, 43), (7.5, 40), (12, 47), (12.5, 47), (13, 51), (13.5, 54), (14, 57), (14.5, 54), (15, 51), (15.5, 47)): s.note('gtr', I + b, .48, m, twang, .85)
    for b, d, m, v in tr(BB, 0, B, .8): s.note('org', b, d * .94, m, combo, v)
    for b, m in ((4, 62), (5, 66), (12, 59), (13, 63), (14, 66), (20, 66), (21, 62), (28, 64), (28.5, 67), (29, 71), (29.5, 76)): s.note('high', B + b, .9, m, twang, .6)
    for o, seq in form:
        for b, d, c, v in voicings(seq, 62, 3):
            for k in np.arange(0, d, 1):
                if o == I: continue
                if o == B: s.note('chop', o + b + k + .5, .22, v, twang, .6)
                elif k % 2: s.note('chop', o + b + k, .16, v, twang, .72); s.note('chop', o + b + k + .5, .14, v, twang, .5)
            if o == B: s.note('wob', o + b, d * .97, [x - 12 for x in v] + [v[0]], twang, .7)
            if o == C: s.note('org', o + b, d * .92, v, combo, .4)
            if o == A + 32: s.note('org', o + b + 1, .3, v, combo, .38); s.note('org', o + b + 1.5, .2, v, combo, .3)
        for b, d, rt, f, nx, c in bassline(seq, 28):
            up = nx + (1 if nx < rt else -1); th = near(c.third, rt + 3); run = [rt, rt, th, f if f > rt else f + 12, rt + 12, f if f > rt else f + 12, th, up] if o == B else [rt, rt, rt, rt, f if f > rt else f + 12, rt, rt, up]
            if o == I and b % 8 == 0: run = [rt, None, None, None, None, None, None, None]
            for i, m in enumerate(run[:int(d * 2)]):
                if m: s.note('bass', o + b + i * .5, .44 if o != I or b % 8 else 3.4, m, ebass, .92 if i % 2 == 0 else .7)
    # drums do the talking for eight bars, everyone else shouts one note. somebody plays the old tune, very fast and very low
    acc = [47, 0, 0, 47, 0, 0, 47, 0, 45, 0, 0, 45, 0, 0, 41, 41]
    for bar in range(8):
        o = X + bar * 4
        for i in range(16):
            m = acc[i] - (5 if bar % 2 else 0) * (acc[i] > 0); s.hit('toms', o + i * .25, tom, m or 43, vel=.95 if m else .34, pan=(.4 if m > 45 else -.35 if 0 < m < 42 else 0))
            s.hit('snare', o + i * .25, snare, vel=.5 if m else .16, dec=.09, tone=215)                 # so a phone can hear the drum solo too
        s.hit('kick', o, kick, vel=.95, f=55, dec=.16); s.hit('kick', o + 2, kick, vel=.85, f=55, dec=.16)
        for k in range(4): s.hit('tamb', o + k, tamb, vel=.6 if k % 2 else .35)
        if bar in (0, 4): s.hit('cym', o, metal, 'cym', vel=.95)
        if bar in (0, 1, 4, 5): [s.note('chop', o, .3, m, twang, .9) for m in ((52, 59, 64, 67) if bar % 2 == 0 else (48, 55, 60, 64))]; s.note('bass', o, .9, 28 if bar % 2 == 0 else 36, ebass, .95)
    for o, sh in ((X + 8, 0), (X + 24, 12)):
        for b, d, m in ((0, .5, 47), (.5, .5, 52), (1, .5, 55), (1.5, 1, 60), (2.5, .75, 59), (3.5, .5, 54), (4, 1.5, 55), (5.5, .5, 52), (6, .5, 51), (6.5, .5, 47)): s.note('gtr', o + b, d, m + sh, twang, .95)
    for bar in range(36):
        o = bar * 4
        if bar in (0, 2):
            s.hit('cym', o, metal, 'cym', vel=.9); s.hit('kick', o, kick, vel=.95, f=55, dec=.16); s.hit('snare', o, snare, vel=.8, dec=.16, tone=205); continue
        if bar == 3 or bar in (11, 19, 27, 35):
            for i in range(16): s.hit('snare' if i < 8 else 'toms', o + i * .25, *((snare,) if i < 8 else (tom, (50, 47, 43, 40)[(i - 8) // 2])), vel=.5 + .4 * (i % 4 == 0) + .012 * i)
            s.hit('kick', o, kick, vel=.9, f=55, dec=.16); s.hit('kick', o + 2, kick, vel=.9, f=55, dec=.16); continue
        for k, v in ((0, .95), (2, .85), (2.5, .7) if bar % 2 else (3.5, .45)): s.hit('kick', o + k, kick, vel=v, f=55, dec=.16)
        for k, v in ((1, .9), (1.5, .72), (3, .92)): s.hit('snare', o + k, snare, vel=v, dec=.15, tone=205)
        for k in range(8): s.hit('cym', o + k * .5, hat, vel=.6 if k % 2 == 0 else .42, dec=.09 if 20 <= bar < 28 else .05, lo=5500)
        if bar >= 20: [s.hit('tamb', o + k, tamb, vel=.75) for k in (1, 3)]; [s.hit('tamb', o + k + .5, tamb, vel=.35) for k in range(4)]
        if 20 <= bar < 28: s.hit('snare', o + 1, clap, vel=.7); s.hit('snare', o + 3, clap, vel=.7)
        if bar in (4, 12, 20, 28): s.hit('cym', o, metal, 'cym', vel=.95)
    return s


# ---------------------------------------------------------------- 4. the ferry that has not moved since 1998: a slow waltz in G, with volunteers
def ferry():
    s = Song(84, 28, sig=3, swing=.56, seed=88); r = s.r
    q = np.arange(-6, s.beats + 24, .25); s.ntempo = (q, q * s.spb + .06 * np.sin(PI2 * q / 12))                 # one long wave every four bars: hurry down it, climb the next
    s.verbs = dict(cabin=room(1.2, .012, 1.0, .45, 9, .018, lo=240, hi=6000, seed=9) * .26, deck=room(2.8, .03, .9, .4, 5, .03, lo=300, hi=4500, seed=15) * .22)
    sea = tape(s.L, (.07, 7))
    s.trk('acc', -20, .16, 0, dict(cabin=-4, deck=-9), lag=.008, hum=.010, lo=180, hi=7500, fx=sea)
    s.trk('left', -25.5, .24, .03, dict(cabin=-4, deck=-12), lag=.012, hum=.010, velh=.1, lo=120, hi=4500, fx=sea)
    s.trk('fid', -24.5, -.3, 0, dict(cabin=-3, deck=-4), lag=.020, hum=.016, lo=220, fx=sea)
    s.trk('bass', -22.5, 0, 0, dict(cabin=-14), lag=.012, hum=.010, eq=[(700, 3, .8)])
    s.trk('boot', -24.5, 0, .1, dict(cabin=-6, deck=-8), hum=.012, velh=.12)
    s.trk('sq', -33, .4, .2, dict(cabin=-4), hum=.012, velh=.14)
    s.trk('bell', -33, -.4, .1, dict(deck=0), hum=.01)
    s.trk('horn', -29, -.7, 0, dict(deck=2), hum=0, hi=900)
    s.trk('whis', -26.5, -.12, 0, dict(deck=-1), lag=.02, hum=.02, fx=sea)
    V, W, C, E = 0, 24, 48, 72; s.ride('acc', (0, 0), (46, 0), (48, -3), (70, -3), (72, 0), (84, 0))            # nobody plays over the choir. nobody dares
    vc = 'G | C | G | F | G | C | F | G'
    form = [(V, chords(vc, 0, 3)), (W, chords(vc, 0, 3)), (C, chords('C | G | F | G | C | G | Dm | G', 0, 3)), (E, chords('G | C | G | D7', 0, 3))]
    at = lambda b: next(c for o, z in form for x, d, c in z if o + x <= b < o + x + d)
    verse = tune('G4 B4 D5 | E5:2 D5 | B4 D5 B4 | A4:2 F4 | G4 B4 D5 | G5:1.5 F5:.5 E5 | C5 A4 F4 | G4:2 -', 3)
    chor = tune('E5:2 D5:.5 C5:.5 | D5:2 B4 | C5:1.5 B4:.5 A4 | B4:3 | E5 F5 G5 | D5:2 B4 | A4 C5 A4 | G4:3', 3)
    for o, mel in ((V, verse), (C, chor)):
        for b, d, m, v in tr(mel, 0, o, .82, sig=3):
            s.note('acc', b, d * .97, m, accordion, v)
            if d >= 1 or o == C: s.note('acc', b, d * .95, under(m, at(b)), accordion, v * .55)
    for i, b in enumerate((22, 22.5, 23, 23.5)): s.note('acc', b, .45, (74, 76, 77, 78)[i], accordion, .55)
    # the crew: (size of head, how far off the note, how late, where they stand, how loud)
    crew = [(1.00, .06, .02, -.35, 0), (.93, -.24, .09, .45, -1.5), (1.09, .17, .05, -.7, -2.5), (.86, -.08, .13, .75, -2), (1.04, -.42, .17, .1, -5)]
    def shout(i, notes, vow, vel=.75, bend=-.9):
        size, off, late, pan, g = crew[i]; T = f'tar{i}'
        if T not in s.tr: s.trk(T, -25 + g, pan, 0, dict(cabin=-3, deck=-6), lag=late, hum=.035, velh=.12, lo=110, hi=6500)
        s.sing(T, [(b, d, m + off + r.normal(0, .10), vel * (.92 + .16 * (d >= 1.5)), bend * r.uniform(.6, 1.6)) for b, d, m in notes], sailor(vow, size), legato=.98 if i == 4 else .9, seed=i * 7 + ord(vow[0]))
    cut = lambda mel, o, a, z, sh: [(o + b, d, m + sh) for b, d, m in mel if a <= b < z]
    words = 'oaoaoaao'
    for j in range(8):                                                                         # verse two: two of them know it, the rest join when it sounds safe
        ph = cut(verse, W, j * 3, j * 3 + 3, -12)
        for i in ((0, 4), (0, 4), (0, 1, 4), (0, 1, 2, 4), (0, 1, 2, 3, 4), (0, 1, 2, 3, 4), (0, 1, 2, 4), (0, 1, 2, 3, 4))[j]: shout(i, ph if i != 3 else [(b, d, under(m, at(b))) for b, d, m in ph], words[j])
        ph = cut(chor, C, j * 3, j * 3 + 3, -12)                                               # chorus: everybody knows this bit, or thinks so
        for i in range(5): shout(i, ph if i not in (2, 3) else [(b, d, under(m, at(b))) for b, d, m in ph] if i == 3 else [(C + j * 3, 2.6, near(at(C + j * 3).root, 48))], 'aoaoaoao'[j], .9)
    shout(0, [(E + 9.4, .5, 55), (E + 10, 1.8, 57)], 'o', .6); shout(4, [(C + 24, 2.2, 55)], 'o', .8)                    # there is always one who holds it too long
    s.sing('fid', [(W + b, d, m, .55, -.3) for b, d, m in ((0, 3, 74), (3, 3, 72), (6, 3, 74), (9, 2, 72), (11, 1, 69), (12, 3, 71), (15, 3, 72), (18, 2, 69), (20, 1, 72), (21, 2.6, 71))] +
           [(C + b, d, m, .7, -.3) for b, d, m in ((0, 1.5, 79), (1.5, .5, 81), (2, 1, 79), (3, 2, 83), (5, 1, 79), (6, 1.5, 81), (7.5, .5, 79), (8, 1, 77), (9, 2.8, 79), (12, 1, 79), (13, 1, 81), (14, 1, 84), (15, 2, 83), (17, 1, 79), (18, 1, 77), (19, 1, 81), (20, 1, 77), (21, 2.8, 79))], 'violin', legato=.98)
    s.sing('whis', [(E + b, d, m, v) for b, d, m, v in ((0, 1, 74, .6), (1, 1, 79, .6), (2, 1, 83, .65), (3, 1.5, 88, .75), (4.5, 1, 86, .7), (5.5, .5, 82, .5), (6, 2, 83, .65), (8, .5, 80, .5), (8.5, .5, 79, .5), (9, 2, 78, .55))], 'whistle', legato=.95)    # the captain has another song in his head
    for o, seq in form:
        for b, d, c, v in voicings(seq, 57, 3):
            for k, l, x in (((1, .55, .55), (2, .5, .46)) if o != C else ((0, .9, .5), (1, .8, .6), (2, .7, .52))):
                if o != E: s.note('left', o + b + k, l, v, accordion, x, wide=.07, low=.1)
            if o == E: s.note('acc', o + b, d * .96, v, accordion, .42)
        for b, d, rt, f, nx, c in bassline(seq, 31):
            s.note('bass', o + b, 1.7, rt, upright, .88)
            if b % 6 == 3 or o == C: s.note('bass', o + b + 2, .8, f, upright, .55)
    for bar in range(24):
        o = bar * 3
        if bar >= 8: s.hit('boot', o, bucket, vel=.8 if bar >= 16 else .55); s.hit('boot', o, kick, vel=.6 if bar >= 16 else .35, f=50, sweep=50, dec=.18, click=.1)
        if bar >= 16: s.hit('boot', o + 1, clap, vel=.34); s.hit('boot', o + 2, clap, vel=.26); s.hit('boot', o + 1.02, brushtap, vel=.4)
        s.hit('sq', o + 1, swish, .3, vel=.5); s.hit('sq', o + 2, swish, .2, vel=.36)
    for b in (V, V + .6, C, E + 6): s.hit('bell', b, bell, 79, vel=.7)
    t = tt(4.2); f = hz(31) * (1 + .012 * np.exp(-t * 3) - .03 * np.clip(t - 3.4, 0, 1)); ph = np.cumsum(f) / SR
    s.put('horn', s.t(E + 3), sum(np.sin(PI2 * k * ph + k) * k ** -.7 for k in range(1, 9)) * np.clip(t / .3, 0, 1) * np.clip((4.2 - t) / .7, 0, 1) * .2)
    return s


# ---------------------------------------------------------------- 5. frontier lab: minimal techno, B lydian, nobody in it has a pulse except the machine
def lab():
    s = Song(126, 32, seed=44); r = s.r; s.air = 4
    s.verbs = dict(plate=room(1.9, .018, .55, 1.0, 4, .010, lo=500, hi=14000, seed=12) * .22, dly=echo(s.spb * .75, .5, 7, 600, 6000) * .5)
    k = dict(hum=0, velh=0)
    s.trk('kick', -21.5, 0, 0, {}, **k)
    s.trk('bass', -21.5, 0, 0, {}, eq=[(500, 2, .8)], **k)
    s.trk('arp', -24, 0, 0, dict(plate=-9, dly=-9), lo=180, fx=panner(s.L, 16, .5), **k)
    s.trk('lead', -21, .08, 0, dict(plate=-4, dly=-8), lo=300, **k)
    s.trk('stab', -26, 0, .6, dict(plate=-4, dly=-3), lo=300, **k)
    s.trk('pad', -27.5, 0, .7, dict(plate=-4), lo=250, hi=9000, hum=0, velh=0)
    s.trk('clap', -26, 0, 0, dict(plate=-3), lo=500, **k)
    s.trk('hats', -28.5, .12, 0, dict(plate=-14), **k)
    s.trk('tick', -32, 0, 0, dict(plate=-10), **k)
    s.trk('rise', -30, 0, 0, dict(plate=-2), **k)
    cyc8 = 'Badd9 . | Badd9 . | F#add9/A# . | F#add9/A# . | G#m7 . | G#m7 . | C#sus . | C#sus .'; seq = chords(' | '.join([cyc8] * 4)); vs = voicings(seq, 66, 4)
    mel = tune('F#5:.75 C#6:.75 A#5:.5 -:2 | F#5:.75 D#6:.75 C#6:.5 -:2 | F#5:.75 C#6:.75 A#5:.5 - G#5 | F#5:3 - | D#5:.75 B5:.75 A#5:.5 -:2 | F#5:.75 B5:.75 A#5:.5 -:2 | G#5:.75 C#6:.75 F#6:.5 - D#6 | C#6:3 -')
    for o, x in ((32, 0), (96, 12)):
        for b, d, m in mel:
            s.note('lead', o + b, d, m, glass, .8)
            if x: s.note('lead', o + b, d, m - 12, glass, .55); s.note('lead', o + b + .75, .25, m + 12, glass, .22)
    for b, d, m in ((0, 1, 78 - 12), (1, 1, 71), (2, 1, 75), (3, 2, 80), (5, 2, 78)): s.note('lead', 64 + b, d, m, glass, .75)       # the old tune, after legal had a look. the wrong note has been removed
    opening = lambda b: round((900 + 3600 * (.5 - .5 * np.cos(PI2 * (b - 12) / s.beats)) ** 1.0) / 150) * 150                         # one filter, one very slow hand
    for i in range(int(s.beats * 4)):
        b = i * .25; c, v = next((c, v) for x, d, c, v in vs if x <= b < x + d); lad = [v[0], v[2], v[1] + 12, v[3], v[2] + 12, v[0] + 12]      # six notes over four beats, so it never lands where you think
        s.note('arp', b, .2, lad[i % 6], blip, .85 if i % 6 == 0 else .55, cut=opening(b))
        if 64 <= b < 80: continue
        s.hit('hats', b, hat, vel=(.30, .14, 0.0, .18)[i % 4] or .08, dec=.022, lo=8000)
        if i % 4 == 2 and (b >= 16): s.hit('hats', b, hat, vel=.6, dec=.11, lo=7000)
    kicks = [b for b in range(128) if not 64 <= b < 80 and b != 127]
    for b in kicks: s.hit('kick', b, kick, vel=.95, f=49, sweep=130, dec=.17, click=.22)
    for b, d, rt, f, nx, c in bassline(seq, 30):
        for j in range(int(d)):
            if 64 <= b + j < 80: continue
            for q, m, v in ((.5, rt, .9), (.75, rt, .6)) if j % 4 != 3 else ((.25, rt, .55), (.5, rt + 12, .8), (.75, rt, .6)): s.note('bass', b + j + q, .2, m, pulsebass, v)
    for b, d, c, v in vs:
        s.note('pad', b, d, [x + (12 if x < 66 else 0) for x in v], pad, .55, att=.5, rel=.6, cut=3200)
        if b >= 16:
            for q in (1.75, 7.0): s.note('stab', b + q, .16, v[1:] + [v[0] + 12], blip, .8, cut=2600)
    for b in range(1, 128, 2):
        if b >= 16 and not 64 <= b < 80: s.hit('clap', b, clap, vel=.75)
    for i in range(96):                                                                         # data
        b = r.integers(0, 512) * .25 + .125; s.hit('tick', b, wood, int(r.choice([102, 107, 111, 114])), vel=float(r.choice([.3, .5, .7])), d=.012, pan=float(r.choice([-.8, -.4, .4, .8])))
    s.pump(['bass', 'pad', 'arp', 'stab'], kicks, -9, .8)
    s.put('rise', s.t(80) - 5.5, swell(5.5, .8, 2, .1)); s.put('rise', s.t(32) - 1.8, swell(1.8, .5, 3, .1)); s.put('rise', s.t(128) - 1.8, swell(1.8, .5, 4, .1))
    return s


# ---------------------------------------------------------------- 6. the moon: no beat, E flat lydian most of the time, nearest neighbour 384 400 km
def moon():
    s = Song(48, 12, seed=55, tail=14); r = s.r; s.air = 0
    s.verbs = dict(void=room(10.0, .09, 1.1, .35, 0, .12, lo=160, hi=6000, seed=21, sec=11) * .34, dly=echo(s.spb * 1.5, .6, 7, 500, 2200) * .5)
    s.trk('ther', -20, .05, 0, dict(void=0, dly=-12), hum=.03, velh=.05)
    s.trk('pad', -24, 0, .8, dict(void=-4), hum=.08, lo=90, hi=2400)
    s.trk('bowl', -26, 0, .8, dict(void=0), hum=.2, lo=250)
    s.trk('sub', -23, 0, 0, dict(void=-12), lo=30)
    s.trk('radio', -26, -.55, 0, dict(void=-2, dly=-4), hum=.01, lo=700, hi=2300, fx=lambda x: np.tanh(x * 3))
    s.trk('ping', -33, .6, .2, dict(void=2, dly=-2), hum=.05)
    s.trk('heart', -27, 0, 0, dict(void=-3), hum=0)
    seq = [(0, 8, T.Ch('Ebmaj9')), (8, 8, T.Ch('Bmaj7')), (16, 8, T.Ch('Gm9')), (24, 8, T.Ch('Ablyd')), (32, 8, T.Ch('Dbmaj9')), (40, 8, T.Ch('Bbsus'))]
    shine = [(79, 86), (78, 87), (77, 86), (75, 84), (80, 89), (77, 82)]                         # stays out of the theremin's way
    song = tune('Bb4:3 F5 | _:2 D5:2 | Eb5:4 | Bb4:2 -:2 | D5:2 A5:2 | _:2 F5:2 | G5:4 | -:4 | Eb5:3 F5 | Ab5:4 | F5:3 Eb5 | Bb4:2.5 -:1.5')
    s.sing('ther', [(b, d, m, .72 + .02 * (m - 74), -2.5 if i == 0 else 0) for i, (b, d, m) in enumerate(song)], 'theremin', legato=1.0, port=.22, vib_rate=4.6, vibd=.24)
    for i, m in enumerate((70, 75, 79, 84, 82)): s.note('radio', 28.5 + i * .5, .6 if i < 4 else 1, m, celesta, .7)     # somebody down there is still playing it
    for (b, d, c, v), (_, _, rt, f, nx, _) in zip(open_voicings(seq, 60), bassline(seq, 30)):
        s.note('pad', b, d, v, pad, .6, att=2.6, rel=4.0, cut=1300)
        for j, m in enumerate(shine[int(b // 8)]): s.note('bowl', b + 1 + 2.5 * j, 3.2, m, bowl, .55 - .15 * j)
        e = adsr(d * s.spb * .9, 2.5, 9, 1, 3.5); t = np.arange(len(e)) / SR; f0 = hz(rt + 12 if rt < 34 else rt)
        s.put('sub', s.t(b), (np.sin(PI2 * f0 * t) + .35 * np.sin(PI2 * 2 * f0 * t + 1) + .16 * np.sin(PI2 * 3 * f0 * t + 2)) * e * .3)
    for b in range(0, 48, 8):
        s.hit('heart', b, timp, 31, vel=.7); s.hit('heart', b + .55, timp, 31, vel=.35)
        s.hit('ping', b + 6, celesta, 99 if b % 16 else 94, 1.5, vel=.6)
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
    if name == 'm_pool': kw = dict(glue=(-18, 2.0))
    return s, s.render(l, report=report, **kw)


if __name__ == '__main__':
    from scipy.io import wavfile; out = os.environ.get('OUT', '.')
    for k in sys.argv[1:] or ALL:
        print(k); s, x = make(k, True); wavfile.write(f'{out}/{k}.wav', SR, (x * 32767).astype(np.int16))
