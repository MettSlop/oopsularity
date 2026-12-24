"""The Oopsularity theme. Climb (G C E A!), gasp, trip on a wrong note, recover, carry on.
Written in C, (beat, dur, midi), 4 beats a bar. The race and the finale play it properly. The six places each have a song of their own
(in places.py) and only let the climb in for a bar or two, so it still belongs together."""
import re
from itertools import product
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

# minor cousin, for the race
M1 = bars([(0, .5, G4), (.5, .5, C5), (1, .5, Eb5), (1.5, 1, Ab5), (2.5, .5, G5), (3.5, .5, D5)],
          [(0, 1.2, Eb5), (1.5, .5, C5), (2, .5, Eb5), (2.5, .5, C5), (3, .8, Ab4)],
          [(0, .5, Ab4), (.5, .5, C5), (1, .5, F5), (1.5, 1, Bb5), (2.5, .5, Ab5), (3.5, .5, E5)],
          [(0, 1.2, F5), (1.5, .5, D5), (2, .5, F5), (2.5, .5, D5), (3, .8, B4)],
          [(0, .5, G4), (.5, .5, C5), (1, .5, Eb5), (1.5, 1.4, C6), (3, .9, Bb5)],
          [(0, 1, Ab5), (1, .5, F5), (1.5, .4, C5), (2, 1, Ab5), (3, .5, F5), (3.5, .4, Db5)],
          [(0, 1, G5), (1, .5, Eb5), (1.5, .4, C5), (2, .5, Eb5), (2.5, .5, C5), (3, .5, Ab4), (3.5, .5, C5)],
          [(0, 1.2, D5), (1.5, .5, F5), (2, 1.2, B4)])

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), '9': (0, 4, 10, 2),
        'm9': (0, 3, 10, 2), 'maj9': (0, 4, 11, 2), 'sus': (0, 5, 7, 10), 'm7b5': (0, 3, 6, 10), 'dim': (0, 3, 6, 9), 'add9': (0, 4, 7, 2), '7b9': (0, 4, 10, 1), '5': (0, 7), '13': (0, 4, 10, 9), 'lyd': (0, 4, 11, 6)}


def _pc(s): return (NOTE[s[0]] + s.count('#') - s[1:].count('b')) % 12


class Ch:
    def __init__(s, name, key=0):
        s.name = name; body, _, bass = name.partition('/'); r = re.match(r'[A-G][#b]?', body).group()
        s.root = (_pc(r) + key) % 12; s.q = QUAL[body[len(r):]]; s.pcs = [(s.root + i) % 12 for i in s.q]
        s.bass = (_pc(bass) + key) % 12 if bass else s.root
        s.seventh = next((p for p, i in zip(s.pcs, s.q) if i in (10, 11)), s.root)
        s.third = (s.root + s.q[1]) % 12; s.fifth = (s.root + (s.q[2] if len(s.q) > 2 and s.q[2] in (6, 7) else 7)) % 12


def tune(txt, sig=4):
    """'C5:1.5 Eb5 -:.5 | ...' -> [(beat, dur, midi)]. '-' rests, '_' holds the last note on, no number means one beat"""
    o = []; b = 0
    for i, bar in enumerate(txt.split('|')):
        for x in bar.split():
            p, _, d = x.partition(':'); d = float(d or 1)
            if p == '_': o[-1] = (o[-1][0], o[-1][1] + d, o[-1][2])
            elif p != '-': o.append((b, d, _pc(p[:-1]) + 12 * int(p[-1]) + 12))
            b += d
        assert abs(b - (i + 1) * sig) < 1e-6, f'bar {i + 1} does not add up: {bar}'
    return o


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


def open_voicings(seq, centre, n=4):
    """like voicings, but free to spread out: semitones and minor ninths are kept apart, which long soft chords need"""
    out = []; prev = None
    for b, d, c in seq:
        p = c.pcs if len(c.pcs) <= n else ([x for x in c.pcs if x not in (c.fifth, c.root)] + [c.fifth, c.root])[:n]; best = None
        for pick in product(*[[m for m in range(centre - 12, centre + 13) if m % 12 == x] for x in p]):
            v = sorted(pick); iv = [y - x for i, x in enumerate(v) for y in v[i + 1:]]
            cost = abs(sum(v) / len(v) - centre) * .8 + 40 * iv.count(1) + 22 * iv.count(13) + .5 * max(0, v[-1] - v[0] - 13) + 2 * max(0, 8 - v[-1] + v[0]) + (sum(abs(a - b_) for a, b_ in zip(v, prev)) if prev else 0)
            if best is None or cost < best[0]: best = (cost, v)
        prev = best[1]; out.append((b, d, c, prev))
    return out


def under(m, c):
    """a second voice below m: the nicest chord note within reach, thirds and sixths first"""
    nice = {3: 0, 4: 0, 8: 1, 9: 1, 5: 2, 7: 2.5, 6: 3, 10: 4, 12: 5}; ps = [p for p in c.pcs if not (p == c.root and 11 in c.q)]
    return min((m - i for i in nice if (m - i) % 12 in ps), key=lambda x: nice[m - x])


def tr(mel, semis, beat=0, vel=.8, r=None, sig=4):
    """melody -> sing()/note() tuples with phrasing: tops lean, tails relax"""
    o = []
    for i, (b, d, m) in enumerate(mel):
        v = vel * (.86 + .14 * (d >= 1) + .012 * (m - 76) + (.05 if b % sig == 0 else 0)); o.append((b + beat, d, m + semis, min(v, 1.0)))
    return o


def oops(notes):
    """scoop hard into the note after a wrong one"""
    return [(*n[:4], -.9) if i and 0 < n[2] - notes[i - 1][2] <= 1 and n[1] >= 1 else n for i, n in enumerate(notes)]
