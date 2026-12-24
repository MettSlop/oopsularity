"""The Oopsularity theme. Climb (G C E A!), gasp, trip on a wrong note, recover, carry on.
Everything is written in C; each place transposes, re-harmonises and re-orchestrates it. (beat, dur, midi), 4 beats a bar."""
import re
G4, A4, B4, C5, D5, Eb5, E5, F5, Gb5, G5, Ab5, A5, Bb5, B5, C6 = 67, 69, 71, 72, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84
Ab4, Bb4, Db5 = 68, 70, 73


def bars(*bs, sig=4): return [(i * sig + b, d, m) for i, bar in enumerate(bs) for b, d, m in bar]


_a = [[(0, .5, G4), (.5, .5, C5), (1, .5, E5), (1.5, 1, A5), (2.5, .5, G5), (3.5, .5, Eb5)],
      [(0, 1.2, E5), (1.5, .5, Db5), (2, .5, E5), (2.5, .5, Db5), (3, .8, A4)],
      [(0, .5, A4), (.5, .5, D5), (1, .5, F5), (1.5, 1, B5), (2.5, .5, A5), (3.5, .5, E5)],
      [(0, 1.2, F5), (1.5, .5, D5), (2, .5, F5), (2.5, .5, D5), (3, .8, B4)],
      [(0, .5, G4), (.5, .5, C5), (1, .5, E5), (1.5, 1.4, C6), (3, .9, Bb5)],
      [(0, 1, A5), (1, .5, F5), (1.5, .4, C5), (2, 1, Ab5), (3, .5, F5), (3.5, .4, D5)],
      [(0, 1, G5), (1, .5, E5), (1.5, .4, C5), (2, .5, E5), (2.5, .5, Db5), (3, .5, A4), (3.5, .5, Db5)]]
A1 = bars(*_a, [(0, 1.2, D5), (1.5, .5, F5), (2, 1.2, B4)])
A2 = bars(*_a, [(0, .5, D5), (.5, .5, F5), (1, .5, B4), (1.5, .4, D5), (2, 1, C5), (3, .3, G4), (3.5, .3, C5)])
A_CH = 'C6 . | A7 . | Dm9 . | G7 . | C6 C7/E | F6 Fm6 | C6/G A7 | Dm7 G7'
A_CH2 = 'C6 . | A7 . | Dm9 . | G7 . | C6 C7/E | F6 Fm6 | C6/G A7 | G7 C6'

B = bars([(0, 1.5, E5), (1.5, .5, D5), (2, 1, C5), (3, .9, A4)],
         [(0, 1.5, B4), (1.5, .5, C5), (2, 1, D5), (3, .9, E5)],
         [(0, 1.5, C5), (1.5, .5, D5), (2, 1, E5), (3, .9, G5)],
         [(0, 2.6, Gb5), (3, .5, E5), (3.5, .5, D5)],
         [(0, 1.5, E5), (1.5, .5, F5), (2, 1, A5), (3, 1, C6)],
         [(0, 1.5, Ab5), (1.5, .5, G5), (2, 1, F5), (3, .9, D5)],
         [(0, 1, E5), (1, .5, G5), (1.5, .5, E5), (2, 1, Db5), (3, .9, E5)],
         [(0, 2, D5), (2, 1, B4), (3.5, .5, 66)])
B_CH = 'Am . | E7/G# . | Am/G . | D7/F# . | Fmaj7 . | Fm6 . | C/E A7 | Dm7 G7'

# minor cousin, for places with bad lighting
M1 = bars([(0, .5, G4), (.5, .5, C5), (1, .5, Eb5), (1.5, 1, Ab5), (2.5, .5, G5), (3.5, .5, D5)],
          [(0, 1.2, Eb5), (1.5, .5, C5), (2, .5, Eb5), (2.5, .5, C5), (3, .8, Ab4)],
          [(0, .5, Ab4), (.5, .5, C5), (1, .5, F5), (1.5, 1, Bb5), (2.5, .5, Ab5), (3.5, .5, E5)],
          [(0, 1.2, F5), (1.5, .5, D5), (2, .5, F5), (2.5, .5, D5), (3, .8, B4)],
          [(0, .5, G4), (.5, .5, C5), (1, .5, Eb5), (1.5, 1.4, C6), (3, .9, Bb5)],
          [(0, 1, Ab5), (1, .5, F5), (1.5, .4, C5), (2, 1, Ab5), (3, .5, F5), (3.5, .4, Db5)],
          [(0, 1, G5), (1, .5, Eb5), (1.5, .4, C5), (2, .5, Eb5), (2.5, .5, C5), (3, .5, Ab4), (3.5, .5, C5)],
          [(0, 1.2, D5), (1.5, .5, F5), (2, 1.2, B4)])
M_CH = 'Cm . | Ab7 . | Fm7 . | G7 . | Cm C7/E | Fm Db | Cm/G Ab7 | Dm7b5 G7'
MB = bars([(0, 1.5, G5), (1.5, .5, F5), (2, 1, Eb5), (3, .9, Bb4)],
          [(0, 1.5, D5), (1.5, .5, Eb5), (2, 1, F5), (3, .9, D5)],
          [(0, 1.5, Eb5), (1.5, .5, F5), (2, 1, G5), (3, 1, C6)],
          [(0, 2.6, B5), (3, .5, G5), (3.5, .5, F5)],
          [(0, 1.5, Eb5), (1.5, .5, F5), (2, 1, Ab5), (3, 1, C6)],
          [(0, 1.5, Ab5), (1.5, .5, G5), (2, 1, F5), (3, .9, C5)],
          [(0, 1, Eb5), (1, 1, D5), (2, 1, C5), (3, .9, D5)],
          [(0, 2.4, B4), (3.5, .5, 66)])
MB_CH = 'Eb . | Bb/D . | Cm . | G/B . | Abmaj7 . | Fm7 . | Cm/G . | G7 .'

# moon: same tune, softer chords, no chromatic elbows
MOON_A = [(b, d, {Db5: C5, Eb5: D5}.get(m, m)) for b, d, m in A1]
MOON_CH = 'Cmaj9 . | Am9 . | Fmaj9 . | G6 . | Cmaj7 C7/E | Fmaj7 Fm6 | Em7 Am7 | Dm9 G9'

# ferry: the tune has gone to sea. three beats to a bar, every old bar takes two, and a shanty stands in front of it whistling innocently
W_S = bars([(0, 1.5, E5), (1.5, .5, D5), (2, 1, C5)], [(0, 1, E5), (1, 1.9, G5)], [(0, 1.5, A5), (1.5, .5, G5), (2, 1, F5)], [(0, 2, E5), (2, .9, C5)],
           [(0, 1, C5), (1, 1, E5), (2, 1, A5)], [(0, 1.5, A5), (1.5, .5, Gb5), (2, .9, D5)], [(0, 1, G5), (1, 1, F5), (2, 1, D5)], [(0, 1.8, B4)], sig=3)
W_S_CH = 'C6 | C6 | F6 | C/E | Am | D7/F# | G7 | G7'
W_A = bars([(0, 1, G4), (1, 1, C5), (2, 1, E5)], [(0, 1.5, A5), (1.5, .8, G5), (2.5, .5, Eb5)], [(0, 1.8, E5), (2, 1, Db5)], [(0, 1, E5), (1, 1, Db5), (2, .8, A4)],
           [(0, 1, A4), (1, 1, D5), (2, 1, F5)], [(0, 1.5, B5), (1.5, .8, A5), (2.5, .5, E5)], [(0, 1.8, F5), (2, 1, D5)], [(0, 1, F5), (1, 1, D5), (2, .8, B4)],
           [(0, 1, G4), (1, 1, C5), (2, 1, E5)], [(0, 1.9, C6), (2, .9, Bb5)], [(0, 1, A5), (1, 1, F5), (2, .8, C5)], [(0, 1.5, Ab5), (1.5, .5, F5), (2, .9, D5)],
           [(0, 1.5, G5), (1.5, .5, E5), (2, .8, C5)], [(0, 1, E5), (1, 1, Db5), (2, .8, A4)], [(0, 1, D5), (1, 1, F5), (2, 1, B4)], [(0, 2, C5)], sig=3)
W_A_CH = 'C6 | C6 | A7 | A7 | Dm7 | Dm7 | G7 | G7 | C6 | C7/E | F6 | Fm6 | C6/G | A7 | Dm7 . G7 | C6'
W_B = bars([(0, 1, E5), (1, .5, D5), (1.5, .5, C5), (2, .9, A4)], [(0, 1, B4), (1, .5, C5), (1.5, .5, D5), (2, .9, E5)], [(0, 1, C5), (1, .5, D5), (1.5, .5, E5), (2, .9, G5)], [(0, 1.9, Gb5), (2, .5, E5), (2.5, .5, D5)],
           [(0, 1, E5), (1, .5, F5), (1.5, .5, A5), (2, 1, C6)], [(0, 1.5, Ab5), (1.5, .5, G5), (2, .5, F5), (2.5, .4, D5)], [(0, 1, E5), (1, .5, G5), (1.5, .5, E5), (2, .9, Db5)], [(0, 1.9, D5), (2, .8, B4)], sig=3)
W_B_CH = 'Am | E7/G# | Am/G | D7/F# | Fmaj7 | Fm6 | C/E . A7 | Dm7 . G7'
W_T_CH = 'C6 | Ab7 | Dm7 | G7'

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), '9': (0, 4, 10, 2),
        'm9': (0, 3, 10, 2), 'maj9': (0, 4, 11, 2), 'sus': (0, 5, 7, 10), 'm7b5': (0, 3, 6, 10), 'dim': (0, 3, 6, 9), 'add9': (0, 4, 7, 2), '7b9': (0, 4, 10, 1), '5': (0, 7)}


def _pc(s): return (NOTE[s[0]] + s.count('#') - s[1:].count('b')) % 12


class Ch:
    def __init__(s, name, key=0):
        s.name = name; body, _, bass = name.partition('/'); r = re.match(r'[A-G][#b]?', body).group()
        s.root = (_pc(r) + key) % 12; s.q = QUAL[body[len(r):]]; s.pcs = [(s.root + i) % 12 for i in s.q]
        s.bass = (_pc(bass) + key) % 12 if bass else s.root
        s.third = (s.root + s.q[1]) % 12; s.fifth = (s.root + (s.q[2] if len(s.q) > 2 and s.q[2] in (6, 7) else 7)) % 12


def chords(txt, key=0, sig=4):
    """[(beat, dur, Ch)] ; '.' keeps the previous chord going"""
    o = []
    for i, bar in enumerate(txt.split('|')):
        c = bar.split(); w = sig / len(c)
        for j, x in enumerate(c):
            if x == '.': o[-1] = (o[-1][0], o[-1][1] + w, o[-1][2])
            else: o.append((i * sig + j * w, w, Ch(x, key)))
    return o


def near(pc, m):
    """octave of pc closest to m"""
    return m + ((pc - m + 6) % 12) - 6


def voicings(seq, centre, n=3):
    """smooth voice-leading: each chord takes the inversion that moves least. drops the fifth first"""
    out = []; prev = None
    for b, d, c in seq:
        p = c.pcs if len(c.pcs) <= n else ([x for x in c.pcs if x not in (c.fifth, c.root)] + [c.fifth, c.root])[:n]
        best = None
        for lo in range(centre - 9, centre + 4):
            v = sorted(lo + (x - lo) % 12 for x in p)
            cost = abs(sum(v) / n - centre) * .6 + (sum(abs(a - b_) for a, b_ in zip(v, prev)) if prev else 0) + 6 * any(y - x < 2 for x, y in zip(v, v[1:]))
            if best is None or cost < best[0]: best = (cost, v)
        prev = best[1]; out.append((b, d, c, prev))
    return out


def tr(mel, semis, beat=0, vel=.8, r=None, sig=4):
    """melody -> sing()/note() tuples with phrasing: tops lean, tails relax"""
    o = []
    for i, (b, d, m) in enumerate(mel):
        v = vel * (.86 + .14 * (d >= 1) + .012 * (m - 76) + (.05 if b % sig == 0 else 0)); o.append((b + beat, d, m + semis, min(v, 1.0)))
    return o


def oops(notes):
    """scoop hard into the note after a wrong one"""
    return [(*n[:4], -.9) if i and 0 < n[2] - notes[i - 1][2] <= 1 and n[1] >= 1 else n for i, n in enumerate(notes)]
