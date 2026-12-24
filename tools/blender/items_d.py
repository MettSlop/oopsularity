"""Second wave: more machines, hats for Crumb, stickers and spoilers for everything else.
Azimuth 0 = +Z, 90 = +X, the camera sits at 45, so anything with a face looks roughly that way."""
import math, numpy as np
from items_lib import *
from items_a import paw
from items_b import icicle

PI = math.pi
# The kit splits vertices at every normal change. Handing over normals for boxes (flat faces, soft bevels) and thin round
# things means they share, which halves the file for props made of a hundred small parts.
_box, _tube, _ball = box, tube, ball
def box(x, y, z, b=.015, div=None, cen=False):
    m = _box(x, y, z, b, div, True); q = np.abs(np.abs(m.V) - np.array([x, y, z]) / 2) < 1e-6; m.N = q * np.sign(m.V)
    if not cen: m.V[:, 1] += y / 2
    return m
def tube(pts, r=.012, sides=6, n=4, closed=False, flat=1.0, up=None):
    m = _tube(pts, r, sides, n, closed, flat, up)
    if sides < 7: V = m.V.reshape(-1, sides, 3); N = V - V.mean(1, keepdims=True); m.N = (N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-12)).reshape(-1, 3)
    return m
def rod(a, b, r=.012, sides=6, r2=None): return tube([a, b], [r, r2 or r], sides, 0)
def torus(rad, r, seg=20, sides=6, arc=360): return tube([(rad * math.cos(math.radians(arc) * i / seg), rad * math.sin(math.radians(arc) * i / seg), 0) for i in range(seg + (arc != 360))], r, sides, 0, closed=arc == 360)
def ball(rx, ry=None, rz=None, seg=14, rows=8):
    m = _ball(rx, ry, rz, seg, rows); N = m.V / np.array([rx, ry or rx, rz or rx]) ** 2; m.N = N / np.linalg.norm(N, axis=1)[:, None]; return m
def polar(r, a, y=0): t = math.radians(a); return (r * math.sin(t), y, r * math.cos(t))
def hoop(r, w, seg=24, sides=6, arc=360, a0=0): return tube([polar(r, a0 + arc * i / seg) for i in range(seg + (arc != 360))], w, sides, 0, closed=arc == 360)


def pole(a, b, r, sides=7, r2=None, k=5): return tube([np.array(a, float) + (np.array(b, float) - np.array(a, float)) * t for t in (0, *np.linspace(.12, .88, k), 1)], [r, r2 or r], sides, 0)     # long rods need a few rings, or the AO at the joints darkens all of it


def pan(w, d, r, prof, n=2, caps=3):
    """rounded-rectangle lathe: prof = [(inset, y) ...] bottom to top on the outside; caps 1 bottom + 2 top"""
    V, F, k = [], [], 4 * (n + 1)
    for q, y in prof:
        rr = max(r - q, .002); X, Z = w / 2 - q - rr, d / 2 - q - rr
        for c, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1))):
            for i in range(n + 1): a = PI / 2 * (c + i / n); V.append((sx * X + rr * math.sin(a), y, sz * Z + rr * math.cos(a)))
    for j in range(len(prof) - 1): F += [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for i in range(k)]
    if caps & 1: F.append(tuple(range(k))[::-1])
    if caps & 2: F.append(tuple((len(prof) - 1) * k + i for i in range(k)))
    return M(V, F)


def cube(x, y, z, cen=False):
    """plain little box without a bottom, for parts nobody will ever zoom in on"""
    X, Z, a, b = x / 2, z / 2, -y / 2 if cen else 0, y / 2 if cen else y
    return M([(-X, a, Z), (X, a, Z), (X, a, -Z), (-X, a, -Z), (-X, b, Z), (X, b, Z), (X, b, -Z), (-X, b, -Z)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
def quad(w, h): return M([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)])
def disc(r, n=16): return M([(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), 0) for i in range(n)], [tuple(range(n))])
def dome(rx, ry, rz, seg=10, rows=3, t0=0):
    """half a ball bulging towards +Z; t0 < 0 wraps round the back"""
    m = lathe([(math.cos(math.radians(t)) if t < 90 else 0, math.sin(math.radians(t))) for t in np.linspace(t0, 90, rows + 1)], seg); m.V = np.stack([m.V[:, 0] * rx, -m.V[:, 2] * ry, m.V[:, 1] * rz], 1); return m
def stroke(pts, w): return [quad(math.hypot(b[0] - a[0], b[1] - a[1]) + w * .7, w).mv(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .0003 * i), (0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))) for i, (a, b) in enumerate(zip(pts, pts[1:]))]


def eye(g, p, r, yaw=0, pitch=0, look=(0, 0), lid=None, lc='tomato', white='white', pu=.5, t0=-12):
    """bulgy cartoon eye facing local +Z; lid = how far the lid hangs, 0 open .. 1 shut"""
    with g.at(p, (pitch, yaw, 0)):
        x, y = look[0] * r, look[1] * r; z = r * .62 * math.sqrt(max(.1, 1 - look[0] ** 2 - look[1] ** 2)) - r * .05
        if lid is None or lid < .8:
            g.add(dome(r, r, r * .62, 11, 3, t0), white, 'satin', jit=0)
            g.add(dome(r * pu, r * pu * 1.1, r * .15, 9, 2), 'ink', 'satin', (x, y, z), (-look[1] * 35, look[0] * 35, 0), jit=0); g.add(disc(r * .15, 6), 'white', 'satin', (x + r * .17, y + r * .2, z + r * .15), jit=0, ao=0)
        if lid is not None and lid >= .8: g.add(tube([(-r * .95, -r * .12, r * .3), (-r * .5, -r * .42, r * .62), (0, -r * .5, r * .72), (r * .5, -r * .42, r * .62), (r * .95, -r * .12, r * .3)], r * .1, 4, 2), 'ink', 'satin')
        if lid is not None: a = 90 - 180 * lid; g.add(lathe([(math.cos(math.radians(t)) if t < 90 else 0, math.sin(math.radians(t))) for t in np.linspace(a, 90, 4)], 10), lc, 'satin', sc=(r * 1.07, r * 1.07, r * .72))


def wire(g, pts, c='ink', r=.012, sides=5, n=4): g.add(tube(pts, r, sides, n), c, 'satin')
def smile(g, p, w, c='ink', rot=(0, 0, 0), k=.35, r=.007):
    with g.at(p, rot): g.add(tube([(-w / 2, k * w / 2, 0), (0, -k * w / 2, .004), (w / 2, k * w / 2, 0)], r, 4, 3), c, 'satin')


# ================= COMPUTE =================
def tin(g, w, d, h, c, L=.1, inside='gold'):
    """sardine tin on y=0; opened with the lid rolled back on its key at -Z, or shut when L is 0"""
    top = [(.006, h + .004), (.012, h), (.014, h * .45)] if L else [(.012, h + .004), (.018, h - .002)]
    g.add(pan(w, d, .07, [(.0, 0), (.0, h - .012), (-.008, h - .008), (-.008, h)] + top, 3, 2 if not L else 0), 'silver', 'metal')
    g.add(pan(w + .008, d + .008, .073, [(0, h * .18), (0, h * .76)], 3, 0), c, 'satin')
    if not L: g.add(pan(w * .7, d * .6, .05, [(0, h), (.004, h + .003)], 2, 2), c, 'satin'); return
    g.add(pan(w - .026, d - .026, .06, [(0, h * .5)], 3, 2), inside, 'satin')
    def curl(u, v):
        t = (v + 1) / 2
        if t < .25: q = t / .25; return u * w * .43, h + L * q, -d / 2 - .012 - .035 * q
        a = (t - .25) / .75 * 1.3 * 2 * PI; r = .05 * (1 - .42 * (t - .25) / .75); return u * w * .43, h + L + r * math.sin(a), -d / 2 + .003 - r * math.cos(a)
    g.add(sheet(1, 1, 1, 16, curl), 'silver', 'metal')
    with g.at((0, h + L, -d / 2 + .003)): g.add(rod((-w * .46, 0, 0), (w * .56, 0, 0), .011, 6), 'mustard', 'satin'); g.add(torus(.042, .011, 12, 5), 'mustard', 'satin', (w * .56 + .04, 0, 0), (20, 0, 0))


def crt(g, p, rot, c, scr, mood=0, s=.1):
    """a computer the size of a fish: screen faces +Z"""
    with g.at(p, rot):
        g.add(box(s, s * .92, s * .8, s * .12, (1, 1, 1)), c, 'satin'); g.add(cube(s * .8, s * .64, s * .04), 'ink', 'satin', (0, s * .2, s * .4)); z = s * .5
        g.add(cube(s * .7, s * .54, s * .06), mat='glow_' + scr, pos=(0, s * .25, s * .43))
        for x in (-1, 1): g.add(quad(s * .12, s * (.05 if mood == 1 else .2)), 'ink', pos=(x * s * .17, s * .57, z), ao=0)
        if mood != 1: g.add(quad(s * (.2 if mood else .12), s * .05), 'ink', pos=(0, s * .37, z), ao=0)
        g.add(quad(s * .16, s * .06), 'tomato' if c != 'tomato' else 'cream', 'satin', (s * .28, s * .11, s * .43))


def sardine(g):
    # fish crate with crushed ice
    W, D, H = .9, .82, .3
    for sx in (-1, 1):
        for sz in (-1, 1): g.add(box(.055, H + .02, .055, .01), 'wood', pos=(sx * (W / 2 - .045), 0, sz * (D / 2 - .045)))
    for y in (.02, .165):
        for s in (-1, 1): g.add(box(W, .125, .024, .007), 'woodl', pos=(g.u(.004), y, s * (D / 2 - .012)), rot=(0, 0, g.u(.5))); g.add(box(.024, .125, D - .04, .007), 'woodl', pos=(s * (W / 2 - .012), y, 0), rot=(g.u(.5), 0, 0))
    g.add(box(W - .05, .02, D - .05, .004), 'wood', pos=(0, .03, 0))
    g.add(sheet(1, 1, 6, 6, lambda u, v: (u * .425, .285 + .05 * math.cos(u * 1.4) * math.cos(v * 1.4) + .02 * math.sin(u * 9 + v * 4) * math.cos(v * 8), -v * .385), two=False), 'd8f0f0', 'satin', ang=20)
    for i in range(26):
        a = g.u(PI) if i % 2 else 2.2 * g.u(-.2, 1) + .2; r = g.u(.34, .52); x, z = max(-.385, min(.385, r * math.sin(a))), max(-.345, min(.345, r * math.cos(a))); q = g.u(.05, .08); g.add(box(q, q, q, q * .2, (1, 1, 1), cen=True), g.rng.choice(['ice', 'white', 'c0e8ec']), 'satin', (x, .3 + g.u(.015), z), (g.u(60), g.u(90), g.u(60)))
    for az, w in ((0, 'z'), (90, 'x')):
        with g.at((0, .17, 0), (0, az, 0)): g.text('FRESH' if w == 'z' else 'DATA', (0, 0, (D if w == 'z' else W) / 2 + .003), .155, 'tomato', w=.22, wob=.05)
    with g.at(rot=(0, 40, 0)):      # everything on the ice looks at the customer
        with g.at((.0, .315, .235), (15, 4, 0)):
            tin(g, .46, .3, .1, 'tomato', .085); cs = [('cream', 'mint', 0), ('teal', 'mint', 1), ('mustard', 'mint', 2), ('cream', 'mustard', 0), ('mint', 'mustard', 2), ('cream', 'mint', 1), ('tomato', 'mint', 0), ('mustard', 'mint', 0)]
            for i, (c, s, m) in enumerate(cs): crt(g, (-.155 + .1035 * (i % 4), .05 + .045 * (i // 4), .062 - .115 * (i // 4)), (-30 + g.u(3), g.u(6), g.u(4)), c, s, m, .1)
        with g.at((-.27, .32, -.09), (0, 14, 0)): tin(g, .42, .3, .1, 'teal', 0)
        with g.at((-.26, .428, -.09), (9, 8, 0)):
            tin(g, .42, .3, .1, 'mustard', .11)
            for i, (c, s, m) in enumerate([('mint', 'mint', 0), ('cream', 'mint', 2), ('teal', 'mustard', 0), ('tomato', 'mint', 1), ('cream', 'mint', 0), ('mustard', 'mint', 0)]): crt(g, (-.115 + .115 * (i % 3), .05 + .045 * (i // 3), .06 - .115 * (i // 3)), (-28 + g.u(3), g.u(7), g.u(4)), c, s, m, .108)
        for i, (c, r) in enumerate((('mustard', -6), ('teal', 9), ('tomato', -4))):
            with g.at((.235, .315 + .104 * i, -.1), (0, r, 0)): tin(g, .36, .3, .1, c, 0)
        with g.at((.235, .625, -.08), (8, -8, 0)):       # the only one with real experience
            tin(g, .27, .38, .1, 'cream', .05); b, w = '6f97a8', 'f3ead6'
            g.add(blob([('s', (0, .19, .1), (.088, .092, .105), b), ('s', (0, .15, .12), (.07, .06, .09), w), ('c', (0, .13, .04), (0, .11, -.1), .088, .06, b), ('c', (0, .1, .05), (0, .08, -.08), .075, .05, w), ('c', (0, .11, -.1), (0, .27, -.15), .058, .024, b)], .014, .026), mat='satin', ang=80)
            for s in (-1, 1): g.add(sheet(1, 1, 2, 3, lambda u, v: (s * (.002 + .055 * (v + 1)), .25 + .055 * (v + 1) + (.05 - .022 * v) * (u + 1) / 2 - .02 * (v < 0) , -.15 - .02 * (v + 1))), 'teal', 'satin'); g.add(sheet(1, 1, 2, 2, lambda u, v: (s * (.075 + .05 * (v + 1)), .1 + .012 * (v + 1), .03 + .035 * u - .03 * v)), 'teal', 'satin'); eye(g, (s * .058, .212, .168), .042, s * 24, -14, (-.12 * s, .1), .3, '56808f')
            g.add(torus(.022, .009, 10, 5), 'pink', 'satin', (0, .152, .205), (-10, 0, 0))
            with g.at((0, .2, .085), (-8, 0, 0)):
                g.add(torus(.112, .013, 16, 6, 180), 'ink', 'satin')
                for s in (-1, 1): g.add(cyl(.054, .04, .012, 14), 'tomato', 'satin', (s * .088, -.005, 0), (0, 0, -90 * s)); g.add(cyl(.032, .01, .004, 10), 'mustard', 'satin', (s * .127, -.005, 0), (0, 0, -90 * s))
        wire(g, [(.36, .8, -.03), (.44, .62, .06), (.36, .42, .12), (.22, .43, .16)], 'ink', .008); wire(g, [(-.06, .5, -.2), (.0, .5, -.26), (.02, .42, -.3), (.01, .3, -.28)], 'tomato', .009)
    wire(g, [(-.24, .3, -.3), (-.26, .36, -.4), (-.23, .2, -.43), (-.2, .08, -.43)], 'ink', .011); g.plug((-.2, .055, -.425), (0, 180, 0)); g.empty('smoke', (.1, .8, 0))


def face(g, z, y, r=.045, sp=.07, look=(0, 0), brow=0, mouth='flat', lid=None, lc='cream', curve=0):
    """eyes, brows and a mouth on the +Z side of an appliance; curve pulls the outside back on round ones"""
    for s in (-1, 1): eye(g, (s * sp, y, z - curve), r, s * curve * 700, -8, look, lid, lc); g.add(rod((s * (sp - r * .7), y + r * 1.35 - brow * r * .5, z + r * .5 - curve), (s * (sp + r * .9), y + r * 1.35 + brow * r * .5, z + r * .4 - curve * 1.6), r * .19, 4), 'ink', 'satin')
    m = y - r * 1.9
    if mouth == 'o': g.add(dome(r * .42, r * .5, r * .2, 8, 2), 'ink', 'satin', (0, m, z))
    else: smile(g, (0, m, z + .004), r * 2, k=dict(flat=.02, smile=.4, frown=-.4)[mouth], r=r * .16)


def toaster(g, c, c2, w=.34, h=.23, d=.2, bread=1):
    for x in (-1, 1):
        for z in (-1, 1): g.add(cube(.035, .03, .035), 'ink', 'satin', (x * w * .36, 0, z * d * .3))
    g.add(pan(w, d, .06, [(0, .03), (0, h - .045), (.012, h - .016), (.04, h)], 3, 2), c, 'satin'); g.add(pan(w + .012, d + .012, .062, [(0, .022), (0, .062)], 3, 0), c2, 'satin')
    for i, z in enumerate((-d * .2, d * .2)):
        g.add(cube(w * .66, .006, d * .17), 'ink', 'matte', (0, h - .002, z))
        if bread > i: g.add(ext([(-.085, 0), (.085, 0), (.085, .085), (.1, .11), (.07, .15), (-.07, .15), (-.1, .11), (-.085, .085)], .026, .005), 'woodl', pos=(0, h - .055, z), rot=(0, 0, g.u(4))); g.add(quad(.14, .1), 'tan', pos=(0, h + .025, z + .0145))
    g.add(cube(.012, .12, .03), 'ink', pos=(w / 2, .07, 0)); g.add(box(.045, .03, .05, .01, (1, 1, 1)), 'ink', 'satin', (w / 2 + .02, .13, 0)); g.add(cyl(.02, .02, .005, 6), 'mustard', 'satin', (w / 2, .055, .05), (0, 0, -90))


def kettle(g, c, c2, r=.145, h=.24, spout=1):
    """stovetop kettle, spout to +X or -X"""
    g.add(lathe([(r * .92, 0), (r, .02), (r * 1.02, h * .3), (r * .9, h * .68), (r * .6, h * .94)], 16), c, 'satin'); g.add(lathe([(r * 1.02, .015), (r * 1.045, .058)], 16), c2, 'satin')
    g.add(lathe([(r * .56, h * .93), (r * .54, h * .98), (r * .2, h * 1.08), (r * .1, h * 1.14), (r * .19, h * 1.18), (r * .13, h * 1.27), (0, h * 1.27)], 10), c2, 'satin')
    s = spout; g.add(tube([(s * r * .8, h * .3, 0), (s * r * 1.25, h * .5, 0), (s * r * 1.45, h * .85, 0)], [r * .3, r * .2, r * .14], 6, 2), c, 'satin'); g.add(tube([(-r * .72, h * .8, 0), (-r * .8, h * 1.35, 0), (0, h * 1.62, 0), (r * .8, h * 1.35, 0), (r * .72, h * .8, 0)], [.011, .02, .024, .02, .011], 5, 3), 'ink', 'satin')


def committee(g):
    # rug, table, eight stools
    g.add(lathe([(.985, 0), (.98, .018), (.89, .02)], 36), 'tomato'); g.add(lathe([(.89, .02), (.81, .02)], 36), 'cream'); g.add(lathe([(.81, .02), (.2, .02)], 36), 'teal')
    R_, T = .47, .4
    for k in range(5):      # planks cut to a circle
        a, b = -R_ + .188 * k + .004, -R_ + .188 * (k + 1) - .004; xs = np.linspace(a, b, 4); f = lambda x: math.sqrt(max(.0008, R_ * R_ - x * x)); P = [(x, f(x)) for x in xs] + [(x, -f(x)) for x in xs[::-1]]
        g.add(ext(P, .04, .007), ['wood', 'woodl', 'wood', 'woodl', 'wood'][k], 'satin', (0, T - .02, 0), (-90, 0, 0), jit=.05)
    g.add(lathe([(R_ - .03, T - .045), (R_ + .02, T - .045), (R_ + .022, T - .012), (R_ - .002, T - .004)], 32), 'woodd', 'satin'); g.add(lathe([(.2, .02), (.2, .045), (.08, .09), (.06, .2), (.1, T - .06), (.22, T - .035)], 12), 'woodd', 'satin')
    # az, kind, colours, facing offset from the table, seat height, face, vote
    L = [(45, 't', 'mint', 'cream', 180, .22, dict(look=(.1, .15), lid=.42, lc='7cc4a6', mouth='flat'), '?'),
         (0, 'k', 'mustard', 'tomato', -72, .28, dict(lid=.9, lc='d69a2c', brow=-.2, mouth='o'), None),
         (90, 't', 'cream', 'teal', 62, .27, dict(look=(-.3, .1), brow=.6, mouth='smile'), None),
         (135, 'k', 'teal', 'cream', 38, .3, dict(look=(-.2, .1), mouth='smile'), 'y'),
         (180, 't', 'tomato', 'cream', 12, .3, dict(look=(.2, -.1), brow=-.9, mouth='frown'), 'n'),
         (225, 'k', 'silver', 'ink', 0, .42, dict(look=(0, .1), lid=.28, lc='steel', mouth='flat'), None),
         (270, 't', 'teal', 'mustard', -14, .3, dict(look=(-.3, .1), brow=.6, mouth='o'), 'y'),
         (315, 'k', 'cream', 'tomato', -38, .3, dict(look=(.2, .0), brow=-.7, mouth='frown'), 'n')]
    for i, (az, kind, c, c2, off, sh, fc, vote) in enumerate(L):
        x, _, z = polar(.735 if i != 5 else .745, az); boss = i == 5
        with g.at((x, .02, z), (0, az + 45 * 0 + 180 + off, 0)):
            with g.at(rot=(0, 20, 0)):
                g.add(lathe([(.148, sh - .04), (.157, sh - .008), (.147, sh), (0, sh)], 12), 'woodd' if not boss else 'brick', 'satin')
                for a in range(3): p, q = polar(.09, 120 * a, sh - .03), polar(.155, 120 * a, 0); g.add(rod(q, p, .015, 5, .018), 'wood', 'satin')
            with g.at((0, sh, 0), (0, 0, g.u(3)), 1.22 if boss else 1.06):
                if kind == 't': toaster(g, c, c2, bread=[1, 0, 2, 0, 1, 0, 0, 0][i]); face(g, .1, .135, **fc)
                else: kettle(g, c, c2, spout=-1 if i in (1, 5) else 1); face(g, .137, .13, curve=.022, sp=.062, **fc)
                if boss:        # the chair has a moustache, a bow tie and a gavel
                    for s in (-1, 1): g.add(tube([(0, .066, .152), (s * .05, .058, .15), (s * .09, .066, .13), (s * .115, .09, .108)], [.02, .024, .015, .004], 5, 2), 'ink')
                    for s in (-1, 1): g.add(ext([(0, .008), (s * .06, .035), (s * .06, -.035), (0, -.008)], .025, .006), 'tomato', 'satin', (0, .018, .16))
                    g.add(ball(.014, seg=7, rows=5), 'mustard', 'satin', (0, .018, .175))
                if i == 4: g.add(torus(.052, .008, 14, 5), 'gold', 'metal', (.07, .135, .125)); wire(g, [(.12, .12, .12), (.15, .05, .11), (.12, .03, .1)], 'gold', .004, 4)
                if i == 6: g.add(cyl(.05, .035, .008, 12), 'ink', 'satin', (-.05, .23, 0), (0, 0, 8)); g.add(cyl(.085, .008, .003, 14), 'ink', 'satin', (-.05, .23, 0), (0, 0, 8))
        # the vote, held up so the minutes can see it
        if vote:
            sd, out, up = {0: (1, .08, -.12), 3: (1, .02, .3), 4: (1, .02, .32), 6: (-1, .02, .32), 7: (-1, .02, .34)}[i]; rt = np.array([.707, 0, -.707]); b = np.array([x, sh + .16, z]); h = b + rt * .17 * sd + [0, .1, 0]; h = b + rt * .19 - [0, .03, 0] if i == 0 else h; t = h + rt * out * sd + [0, up - (.1 if up > 0 else 0), 0]
            g.add(tube([b + rt * .1 * sd, (b + h) / 2 + rt * .06 * sd - [0, .02, 0], h], .012, 5, 2), 'ink', 'satin'); g.add(ball(.024, seg=6, rows=4), 'white', 'satin', tuple(h)); g.add(rod(h - (t - h) * .25, t, .011, 5), 'woodl', 'satin')
            with g.at(tuple(t), (-24, 45, -14 * sd if up > 0 else 196)):
                k = dict(y='mint', n='tomato')[vote] if vote in 'yn' else 'mustard'
                g.add(lathe([(0, 0), (.112, 0), (.112, .016), (0, .016)], 16), 'cream', 'satin', (0, .07, -.012), (90, 0, 0)); g.add(disc(.092, 16), mat='glow_' + k, pos=(0, .07, .0055))
                for P in dict(y=[[(-.05, .0), (-.012, -.04), (.052, .042)]], n=[[(-.04, -.04), (.04, .04)], [(-.04, .04), (.04, -.04)]]).get(vote, []):
                    for q in stroke(P, .026): g.add(q, 'ink', pos=(0, .07, .008), ao=0)
                if vote == '?': g.text('?', (0, .07, .009), .115, 'ink', (0, 0, 180), w=.24, wob=0)
    # table top business
    with g.at((0, T, 0), (0, 45, 0)):
        with g.at((-.02, 0, .22), (0, 4, 0)): g.add(cube(.3, .004, .2), 'white'); g.text('MORE', (0, .006, -.042), .065, 'ink', (-90, 0, 0), w=.2); g.text('TOAST?', (0, .006, .042), .065, 'tomato', (-90, 0, 0), w=.2)
        for x, z, r, c in ((.24, .12, 30, 'white'), (.27, .1, 12, 'cream'), (-.27, .1, -24, 'white'), (.1, -.33, 60, 'white'), (-.2, -.24, -60, 'cream')):
            with g.at((x, .001 + .002 * (r > 20), z), (0, r, 0)):
                g.add(cube(.13, .004, .17), c)
                for k in range(3): g.add(quad(.09 - .03 * (k == 2), .011), 'grey', pos=(0, .005, -.045 + .035 * k), rot=(-90, 0, 0), ao=0)
        # reception bell, the only thing they agree on
        with g.at((-.05, .0, -.03)): g.add(lathe([(.105, 0), (.105, .018), (.085, .026)], 16), 'ink', 'satin'); g.add(lathe([(.088, .024), (.09, .034), (.078, .07), (.045, .096), (0, .104)], 16), 'gold', 'metal'); g.add(cyl(.018, .02, .005, 8), 'silver', 'metal', (0, .102, 0))
        for x, z, c in ((.3, -.12, 'tomato'), (-.33, -.08, 'mint')): g.add(lathe([(.034, 0), (.04, .07), (.035, .07), (.033, .05)], 11), c, 'satin', (x, 0, z)); g.add(disc(.035, 10), 'woodd', 'satin', (x, .056, z), (-90, 0, 0)); g.add(torus(.02, .007, 8, 4), c, 'satin', (x + .046, .036, z))
        with g.at((.14, .0, -.13), (0, -24, 0)): g.add(cyl(.036, .1, .008, 12), 'woodl', 'satin', (-.05, .036, 0), (0, 0, -90)); g.add(rod((0, .036, .03), (.02, .012, .19), .011, 6), 'wood', 'satin')
    wire(g, [(-.2, .03, -.3), (-.35, .03, -.62), (-.42, .04, -.84), (-.4, .06, -.89)], 'ink', .014); wire(g, [(.1, .3, -.72), (-.1, .06, -.84), (-.34, .04, -.86)], 'ink', .011); wire(g, [(-.72, .3, .05), (-.8, .06, -.3), (-.6, .04, -.8), (-.45, .05, -.88)], 'ink', .011)
    g.plug((-.4, .065, -.91), (0, 180, 0)); g.empty('smoke', (0, .8, 0))


# ================= POWER =================
def croc(g, p, rot, c):
    """jump-lead clamp biting downwards; the cable leaves from (0, .15, 0)"""
    with g.at(p, rot):
        for s in (-1, 1): g.add(ext([(s * .005, -.075), (s * .03, -.07), (s * .042, .0), (s * .02, .05), (s * .052, .15), (s * .026, .16), (s * -.006, .05), (s * .006, 0)], .045, .007), 'silver', 'metal'); g.add(ext([(s * .02, .045), (s * .058, .15), (s * .05, .172), (s * .02, .165), (s * -.004, .05)], .056, .01), c, 'satin')
        g.add(cyl(.016, .06, .004, 8), 'gold', 'metal', (0, .02, -.03), (90, 0, 0))


def eel(g, pts, r, c, c2, yaw, pitch, look=(0, 0), brow=0, mouth='flat', dots='mint', hr=1.35):
    """fat electric noodle: dark back, pale belly, a row of lights, and an opinion"""
    n, sd = 4, 8; m = tube(pts, [r * .25, r * .75, r, r, r * .95], sd, n, up=(0, 1, 0)); k = len(m.V) // sd
    m.C = np.array([lin(c2 if math.cos(2 * PI * (i % sd + .5) / sd) < -.45 else c) for i in range(len(m.V))]); g.add(m, mat='satin', ang=80)
    P = smooth(pts, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    F = [(P[i] + np.array([0, r * .8 * min(1, i / k * 3), 0]), P[i] + np.array([0, r * 1.75 * min(1, i / k * 3), 0])) for i in range(1, int(k * .8))]      # back fin
    if len(F) > 1: V = [q for a in F for q in a]; f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(F) - 1)]; g.add(M(V + V, f + [tuple(j + len(V) for j in q[::-1]) for q in f]), c2, 'satin')
    for i in range(3, k - 2, 2):
        o = np.cross(T[i], [0, 1, 0]); l = np.linalg.norm(o)
        if l < .2: continue
        for s in (-1, 1): q = min(1, .35 + 2.2 * i / k); g.add(ball(.013, seg=4, rows=2), mat='glow_' + dots, pos=tuple(P[i] + s * o / l * r * q * .98 + [0, r * .1, 0]))
    with g.at(tuple(P[-1]), (pitch, yaw, 0)):
        h = r * hr; m = ball(h, h * .86, h * 1.25, 14, 9); m.paint(lambda x, y, z: c2 if y < -h * .18 else c); g.add(m, mat='satin', ang=80, pos=(0, 0, h * .3))
        for s in (-1, 1): eye(g, (s * h * .52, h * .55, h * .78), h * .46, s * 16, -20, look, .2, c, t0=-50); g.add(rod((s * h * .2, h * (1.08 - brow * .16), h * 1.0), (s * h * .9, h * (1.08 + brow * .16), h * .78), h * .07, 5), 'ink', 'satin'); g.add(sheet(1, 1, 2, 2, lambda u, v: (s * (h * .9 + h * .35 * (v + 1)), -h * .1 + h * .1 * v, -h * .25 + h * .35 * u - h * .2 * v)), c2, 'satin')
        if mouth == 'o': g.add(ball(h * .26, h * .2, h * .1, 9, 5), 'ink', 'satin', (0, -h * .2, h * 1.46))
        else: g.add(tube([(-h * .72, -h * .14, h * .98), (-h * .3, -h * .2 - h * .1 * (mouth == 'smile'), h * 1.42), (0, -h * .2 - h * .16 * (mouth == 'smile') + h * .12 * (mouth == 'frown'), h * 1.53), (h * .3, -h * .2 - h * .1 * (mouth == 'smile'), h * 1.42), (h * .72, -h * .14, h * .98)], h * .06, 5, 2), 'ink', 'satin')


def eels(g):
    W, D, y0, H = 1.66, .66, .36, .56; y1 = y0 + H
    # stand: old school desk legs with a shelf
    for x in (-1, 1):
        for z in (-1, 1): g.add(pole((x * (W / 2 - .06), .0, z * (D / 2 + .02)), (x * (W / 2 - .09), y0 - .03, z * (D / 2 - .07)), .026, 8, k=3), 'wood', 'satin'); g.add(cyl(.034, .03, .008, 8), 'ink', 'satin', (x * (W / 2 - .06), 0, z * (D / 2 + .02)))
    g.add(box(W + .04, .06, D + .04, .015), 'woodl', 'satin', (0, y0 - .06, 0)); g.add(box(W - .2, .025, D - .12, .008), 'wood', 'satin', (0, .13, 0))
    # tank frame
    for y, h in ((y0, .045), (y1 - .02, .045)):
        for s in (-1, 1): g.add(box(W, h, .035, .01), 'teal', 'satin', (0, y, s * (D / 2 - .0175))); g.add(box(.035, h, D, .01), 'teal', 'satin', (s * (W / 2 - .0175), y, 0))
    for x in (-1, 1):
        for z in (-1, 1): g.add(box(.035, H, .035, .01), 'teal', 'satin', (x * (W / 2 - .0175), y0, z * (D / 2 - .0175)))
    w, d = W - .05, D - .05
    g.add(box(w, .012, d, .002), 'navy', pos=(0, y0 + .002, 0)); g.add(sheet(w, H - .06, 6, 2, two=False), '2b6f7c', 'satin', (0, y0 + H / 2, -d / 2 + .004)); g.add(sheet(d, H - .06, 3, 2, two=False), '2b6f7c', 'satin', (-w / 2 + .004, y0 + H / 2, 0), (0, 90, 0))
    g.add(sheet(w, H - .06, 1, 1, two=False), '2f7f7a', 'satin', (0, y0 + H / 2, -d / 2 - .002), (0, 180, 0)); g.add(sheet(d, H - .06, 1, 1, two=False), '2f7f7a', 'satin', (-w / 2 - .002, y0 + H / 2, 0), (0, -90, 0))
    for i in range(24): q = g.u(.03, .055); g.add(ball(q, q * .6, q, 5, 3), g.rng.choice(['tan', 'mustard', 'cream', 'grey', 'tomato']), pos=(g.u(w / 2 - .05), y0 + .02, g.u(d / 2 - .05)))
    for x, z, n in ((-.7, -.2, 4), (.68, -.2, 3), (.1, -.24, 3)):
        for i in range(n): a = g.u(.04); h = g.u(.25, .42); g.add(sheet(1, 1, 1, 6, lambda u, v: (x + a * 2 + .05 * (i - 1.5) + u * .018 * (1.2 - v) + .025 * math.sin(v * 4 + i), y0 + .02 + h * (v + 1) / 2, z + a)), 'leaf', 'satin')
    # the workforce
    eel(g, [(.7, y0 + .14, .0), (.5, y0 + .1, .17), (.24, y0 + .13, .1), (.06, y0 + .14, -.04), (-.12, y0 + .13, .06)], .078, 'mustard', 'cream', 30, -10, (.05, .1), .6, 'o', 'tomato')
    eel(g, [(-.08, y0 + .36, -.2), (-.26, y0 + .36, -.1), (-.46, y0 + .16, -.06), (-.66, y0 + .12, .06), (-.56, y0 + .15, .15)], .074, '8a6a9c', 'cream', 58, -8, (0, .1), -.5, 'flat', 'mustard')
    eel(g, [(.14, y0 + .12, -.18), (.42, y0 + .12, -.2), (.68, y0 + .26, -.15), (.66, y0 + .46, -.08), (.52, y1 + .04, .0), (.45, y1 + .1, .08)], .08, 'tomato', 'cream', 44, 8, (-.05, .05), -.8, 'frown', 'cream')
    eel(g, [(-.05, y0 + .12, -.2), (-.32, y0 + .12, -.22), (-.6, y0 + .22, -.17), (-.66, y0 + .46, -.08), (-.58, y1 + .08, .0), (-.52, y1 + .19, .07)], .082, '3f9c92', 'cream', 42, 4, (.1, .1), -.7, 'frown', 'mint')      # shop steward
    # her hard hat and placard
    with g.at((-.53, y1 + .275, .06), (2, 42, -5)): g.add(lathe([(.128, 0), (.13, .012), (.1, .016), (.095, .05), (.058, .092), (0, .102)], 14), 'mustard', 'satin'); g.add(bar([(0, .02, -.097), (0, .07, -.079), (0, .106, 0), (0, .07, .079), (0, .02, .097)], .03, .012, .003), 'cream', 'satin'); g.led((0, .045, .094), 'cream', .022, (-20, 0, 0))
    with g.at((-.06, y1 - .12, -.08), (0, 40, -5)):
        g.add(pole((0, -.3, 0), (0, .66, 0), .017, 6), 'woodl', 'satin')
        with g.at((0, .56, .022), (-10, 0, 0)):
            g.add(box(.54, .36, .018, .006, cen=True), 'card'); g.add(quad(.5, .32), 'white', pos=(0, 0, .0125)); g.text('FAI', (-.06, .078, .0165), .12, 'ink', w=.22, wob=.05); g.text('R', (.146, .078, .0165), .12, 'ink', w=.22, wob=.05); g.text('WATTS', (0, -.075, .0165), .12, 'tomato', w=.23, wob=.05)
    g.add(tube([(-.53, y1 + .05, .03), (-.38, y1 - .02, .08), (-.16, y1 + .05, .0), (-.03, y1 + .08, -.05), (-.02, y1 + .06, -.1)], [.03, .024, .02, .026, .026], 6, 3), '3f9c92', 'satin')
    # water, glass, bubbles
    g.add(box(w - .01, H - .1, d - .01, .002, (1, 1, 1)), '6fd0c8', 'glass', (0, y0 + .01, 0), a=.07); g.add(sheet(w - .01, d - .01, 8, 4, lambda u, v: (u * w / 2, .006 * math.sin(u * 9 + v * 5), -v * d / 2), two=False), 'a8efe2', 'glass', (0, y1 - .085, 0), a=.17)
    for z, x0, l in ((d / 2 + .012, -.6, .3), (d / 2 + .012, .3, .16)): g.add(M([(x0, y0 + .08, z), (x0 + .05, y0 + .08, z), (x0 + .05 + l * .5, y1 - .06, z), (x0 + l * .5, y1 - .06, z)], [(0, 1, 2, 3)]), 'white', 'glass', a=.22)
    for i in range(9): g.add(ball(g.u(.01, .02), seg=6, rows=4), mat='glow_mint', pos=(g.u(w / 2 - .1), g.u(y0 + .15, y1 - .12), g.u(d / 2 - .06)))
    # jump leads, fuse box
    croc(g, (W / 2 - .0175, y1 + .035, .14), (0, 0, -8), 'tomato'); croc(g, (W / 2 - .0175, y1 + .035, -.12), (0, 0, -10), 'ink')
    wire(g, [(.84, y1 + .18, .14), (.89, y1 + .25, .17), (.935, y1 - .02, .24), (.945, .48, .24), (.86, .26, .14)], 'tomato', .021, 7); wire(g, [(.845, y1 + .18, -.12), (.9, y1 + .24, -.13), (.94, y1 - .08, -.06), (.945, .5, .02), (.86, .26, -.08)], 'ink', .021, 7)
    with g.at((.84, .0, 0)): g.add(box(.22, .3, .42, .025), 'mustard', 'satin'); g.gauge(.085, (.112, .19, .08), (0, 90, 0), 50); g.gauge(.06, (0, .17, .212), (0, 0, 0), -30); g.led((.112, .22, -.1), 'mint', .024, (0, 90, 0)); g.led((.112, .14, -.1), 'tomato', .024, (0, 90, 0))
    with g.at((-.16, y0 - .165, D / 2 + .035), (-14, 0, -3)):
        g.add(box(.62, .2, .014, .005, cen=True), 'mustard', 'satin'); g.text('UNION', (0, .036, .009), .085, 'ink', w=.21); g.text('LOCAL 230V', (0, -.055, .009), .044, 'ink', w=.2)
        for x in (-.24, .24): g.add(rod((x, .08, 0), (x, .14, -.02), .008, 4), 'silver', 'metal')
    # lunch
    with g.at((-.45, .155, .08), (0, 20, 0)): g.add(lathe([(0, 0), (.09, 0), (.095, .01), (.095, .15), (.09, .16), (0, .16)], 16), 'tomato', 'satin'); g.add(lathe([(.097, .035), (.098, .04), (.098, .12), (.097, .125)], 16), 'cream', 'satin')
    g.add(box(.34, .12, .24, .02), 'plum', 'satin', (.0, .155, -.02), (0, -8, 0)); g.led((.1, .22, .1), 'mustard', .014)
    wire(g, [(.84, .1, -.2), (.6, .05, -.36), (-.1, .04, -.42), (-.5, .05, -.41)], 'ink', .013); g.plug((-.5, .06, -.43), (0, 180, 0)); g.empty('smoke', (.3, y1 + .1, 0))


def umbrella(g):
    # a corner of beach
    n = 34; R_ = lambda a: .93 + .03 * math.sin(3 * a + 1) + .025 * math.sin(5 * a)
    V = [(k * R_(2 * PI * i / n) * math.sin(2 * PI * i / n), y + .012 * math.sin(4 * PI * i / n * 3 + k * 9) * (k < .95), k * R_(2 * PI * i / n) * math.cos(2 * PI * i / n)) for k, y in ((1, 0), (.93, .035), (.7, .05), (.4, .055)) for i in range(n)] + [(0, .06, 0)]
    g.add(M(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]), 'e6c790', ang=80)
    # parasol: eight flat sides, each one carrying a panel
    C, R1, H1 = np.array([-.12, 1.62, -.12]), .86, .3
    with g.at(tuple(C), (16, 45, 0)):
        A = np.array([0, H1, 0]); B = [np.array(polar(R1, 45 * i + 22.5)) for i in range(8)]
        for i in range(8):
            p, q = B[i], B[(i + 1) % 8]; m = (p + q) / 2; w = (q - p) / 2; N = np.cross(p - A, q - A); N /= np.linalg.norm(N); at = lambda r, s_, h=0: A + (m - A) * r + w * r * s_ + N * h
            c, c2 = ('tomato', 'cream') if i % 2 else ('cream', 'tomato'); V = [at(.02, -1), at(.02, 1), at(.5, 1), at(.5, -1), at(1, 1), at(1, 0), at(1, -1)]; f = [(3, 2, 1, 0), (6, 5, 4, 2, 3)]; g.add(M(V, f), c, jit=.02, ao=.12); g.add(M([v - N * .006 for v in V], [t[::-1] for t in f]), c2, jit=.02, ao=.5)
            # valance with a scallop
            e = [p + (q - p) * t + np.array([0, -.075 * (1 - abs(2 * t - 1) ** 2.5) - .02, 0]) for t in np.linspace(0, 1, 7)]; V = [p, q] + e[::-1]; g.add(M(V + V, [tuple(range(9))[::-1], tuple(range(9, 18))]), c2, ao=.25)
            # panel: silver tray, one, two, then three cells
            r0, r1, k = .2, .93, .84; T = [at(r0, -k), at(r0, k), at(r1, k), at(r1, -k)]; U = [at(r0 + .015, -k * .97, .018), at(r0 + .015, k * .97, .018), at(r1 - .01, k * .985, .018), at(r1 - .01, -k * .985, .018)]
            g.add(M(T + U, [(7, 6, 5, 4), (0, 4, 5, 1)[::-1], (1, 5, 6, 2)[::-1], (2, 6, 7, 3)[::-1], (3, 7, 4, 0)[::-1]]), 'silver', 'metal')
            for a in range(3):
                x0, x1 = .245 + .226 * a, .245 + .226 * (a + 1) - .024
                for b in range(a + 1):
                    l, h = -k * .93 + 2 * k * .93 * b / (a + 1) + .02 / x1, -k * .93 + 2 * k * .93 * (b + 1) / (a + 1) - .02 / x1; g.add(M([at(x0, l, .022), at(x0, h, .022), at(x1, h, .022), at(x1, l, .022)], [(3, 2, 1, 0)]), mix('1f3f73', '3f7ab8', g.u(0, .8)), 'satin', jit=.02)
            g.add(rod(tuple(A), tuple(p), .009, 4), 'silver', 'metal'); g.add(ball(.034, .04, .034, 7, 5), mat='glow_mustard', pos=tuple(p + [0, -.045, 0])); g.add(cube(.024, .03, .024), 'ink', pos=tuple(p + [0, -.012, 0]))
        g.add(lathe([(.06, H1 - .02), (.05, H1 + .03), (.02, H1 + .05), (.018, H1 + .09), (0, H1 + .1)], 10), 'mustard', 'satin'); g.add(rod((0, -.12, 0), (0, H1, 0), .022, 8), 'cream', 'satin')
    b0, b1 = np.array([-.26, .0, -.26]), C - [.022, .1, .022]
    g.add(pole(b0, b1, .032, 9, .026, 7), 'cream', 'satin'); g.add(lathe([(.2, .03), (.13, .1), (.05, .15), (0, .16)], 12), 'e6c790', pos=(-.255, 0, -.255))
    for t in (.3, .62, .95): g.add(cyl(.041, .07, .012, 10), 'silver', 'satin', tuple(b0 + (b1 - b0) * t))
    for k, c in enumerate(('ink', 'tomato')):     # cables spiral down the pole
        P = [b1 + [.03, .16, .03]] + [b0 + (b1 - b0) * t + np.array(polar(.05, 360 * 2.2 * t + 180 * k)) for t in np.linspace(.97, .14, 9)] + [np.array(q) for q in ([.06, .07, -.44 - .05 * k], [.42, .075, -.52 + .05 * k], [.56, .2, -.42 + .05 * k])]; g.add(tube(P, .012, 5, 3), c, 'satin')
    # cool box full of volts
    with g.at((.62, .04, -.38), (0, 30, 0)):
        g.add(pan(.42, .3, .05, [(.02, 0), (0, .02), (0, .26)], 3, 0), 'teal', 'satin'); g.add(pan(.45, .33, .055, [(0, .25), (0, .3), (.02, .33)], 3, 2), 'cream', 'satin'); g.add(tube([(-.2, .27, .05), (-.23, .4, .05), (.23, .4, .05), (.2, .27, .05)], .014, 6, 2), 'cream', 'satin')
        for i in range(4): g.add(cube(.06, .1, .014), mat='glow_mint' if i < 3 else 'glow_tomato', pos=(-.117 + .078 * i, .075, .148))
        with g.at((.045, .34, .06), (0, 0, 0)): g.add(lathe([(.03, 0), (.045, .11)], 10), 'mustard', 'satin'); g.add(disc(.042, 10), 'tomato', 'satin', (0, .1, 0), (-90, 0, 0)); g.add(rod((0, .05, 0), (.045, .2, .01), .006, 4), 'white')
        wire(g, [(-.16, .05, -.16), (-.5, .04, -.42), (-.72, .04, -.62)], 'ink', .014)
    # deck chair with a resident who really is solar powered
    with g.at((.31, .045, .34), (0, 42, 0), 1.12):
        for x in (-1, 1):
            g.add(pole((x * .25, 0, .27), (x * .25, .8, -.36), .02, 6), 'woodl', 'satin'); g.add(pole((x * .215, 0, -.3), (x * .215, .36, .3), .02, 6), 'woodl', 'satin'); g.add(rod((x * .285, .52, -.14), (x * .285, .06, -.36), .015, 5), 'woodl', 'satin'); g.add(cyl(.028, .012, .004, 7), 'silver', 'metal', (x * .27, .19, .115), (0, 0, -90 * x))
        for y, z, w in ((.8, -.36, .27), (.36, .3, .27), (.02, .26, .25), (.02, -.29, .23), (.07, -.36, .3)): g.add(rod((-w, y, z), (w, y, z), .017, 6), 'woodl', 'satin')
        L = smooth([(.82, -.37), (.52, -.255), (.25, -.08), (.19, .1), (.36, .315)], 3)
        for i in range(7):
            x0, x1 = -.2 + .4 * i / 7, -.2 + .4 * (i + 1) / 7; V = [(x, y, z) for y, z in L for x in (x0, x1)]; f = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(len(L) - 1)]; g.add(M(V + [(a, b - .004, c - .006) for a, b, c in V], f + [tuple(q + len(V) for q in t[::-1]) for t in f]), 'cream' if i % 2 else 'teal', jit=.01)
        with g.at((0, .235, .0), (-31, 0, 3)):
            g.add(box(.25, .36, .05, .018, (2, 2, 1)), 'mustard', 'satin'); g.add(cube(.2, .09, .008), 'ink', 'satin', (0, .235, .025)); g.add(quad(.185, .075), mat='glow_mint', pos=(0, .28, .0345))
            for j in range(3):
                for i in range(4): g.add(cube(.036, .034, .014), 'tomato' if i == 3 else 'cream', 'satin', (-.075 + .05 * i, .055 + .05 * j, .025))
            for x in (-1, 1): g.add(ext([(-.052, .024), (.052, .03), (.045, -.022), (.012, -.036), (-.03, -.028)], .014, .004), 'ink', 'satin', (x * .056, .285, .046), sc=(x, 1, 1)); g.add(tube([(x * .12, .18, .0), (x * .19, .14, .045), (x * .2, .05, .07)], .012, 5, 2), 'ink', 'satin'); g.add(tube([(x * .06, .01, .01), (x * .07, -.02, .1), (x * .075, .0, .2)], .014, 5, 2), 'ink', 'satin'); g.add(ball(.026, .034, .02, 7, 5), 'tomato', 'satin', (x * .077, .015, .21))
            g.add(rod((-.02, .29, .05), (.02, .29, .05), .006, 4), 'ink')
    # sun cream, bucket, spade
    with g.at((-.32, .05, .56), (0, 38, -4)):
        g.add(pan(.2, .1, .045, [(.012, 0), (0, .015), (0, .25), (.03, .3)], 3, 2), 'mustard', 'satin'); g.add(pan(.1, .062, .028, [(0, .29), (.004, .37), (.012, .375)], 2, 2), 'tomato', 'satin'); g.add(quad(.175, .17), 'white', 'satin', (0, .135, .0515)); g.text('SPF', (0, .175, .054), .06, 'tomato', w=.24, wob=.02); g.text('9000', (0, .098, .054), .055, 'ink', w=.22, wob=.02)
    with g.at((-.68, .035, .22), (0, 20, 0)):
        g.add(lathe([(.075, 0), (.105, .15), (.115, .155), (.1, .15), (.09, .08), (0, .11)], 14), 'tomato', 'satin'); g.add(ball(.09, .05, .09, 10, 4), 'e6c790', pos=(0, .13, 0)); g.add(rod((.02, .13, .0), (.09, .33, .02), .012, 6), 'mint', 'satin'); g.add(tube([(.055, .325, .02), (.09, .345, .02), (.125, .325, .02)], .014, 5, 2), 'mint', 'satin')
    g.plug((-.35, .07, -.9), (0, 180, 0)); wire(g, [(.04, .04, -.86), (-.15, .035, -.9), (-.33, .07, -.88)], 'ink', .014); g.empty('smoke', (-.1, 1.8, -.1))


# ================= COLD =================
def deskfan(g, i, p, c, r=.13, yaw=45, pitch=-10):
    """little cage fan, blades in their own spinning node"""
    with g.at(p, (pitch, yaw, 0)):
        g.add(torus(r, .013, 16, 4), 'cream', 'satin', (0, 0, .012)); g.add(torus(r * .55, .005, 10, 3), 'cream', 'satin', (0, 0, .032))
        for a in range(6): t = PI * a / 3 + .3; g.add(rod((r * .12 * math.cos(t), r * .12 * math.sin(t), .036), (r * math.cos(t), r * math.sin(t), .016), .0045, 3), 'cream', 'satin', ao=.3)
        g.add(disc(r * .2, 9), 'tomato' if c != 'tomato' else 'mustard', 'satin', (0, 0, .042)); g.add(lathe([(.03, -.085), (.05, -.07), (.05, -.03), (.02, -.02)], 9), 'cream', 'satin', rot=(90, 0, 0)); g.add(disc(.03, 9), 'cream', 'satin', (0, 0, -.085), (0, 180, 0))
        g.add(rod((0, -.03, -.05), (0, -r - .06, -.045), .014, 6), 'cream', 'satin')
        with g.node(f'spin_fan{i}', (0, 0, 0)):
            g.add(lathe([(.028, -.02), (.028, .012), (0, .02)], 8), c, 'satin', rot=(90, 0, 0))
            for a in range(4):
                def f(u, v): q = (v + 1) / 2; w = .3 + .34 * q; return u * r * w * .9 + r * .16 * q, r * (.16 + .74 * q - .06 * u * u * q), -u * r * .16
                g.add(sheet(1, 1, 2, 2, f), c, 'satin', rot=(0, 0, 90 * a))


def octopus(g):
    B = 'tomato'; P = 'f3a58c'
    g.add(lathe([(.17, 0), (.185, .008), (.235, .33), (.255, .335), (.255, .365), (.225, .365), (.215, .3)], 22), 'teal', 'satin'); g.add(lathe([(.206, .11), (.219, .19)], 22), 'cream', 'satin'); g.add(disc(.225, 18), '7fd0c8', 'satin', (0, .325, 0), (-90, 0, 0))
    g.add(cyl(.33, .012, .004, 22).d(lambda x, y, z: (x * (1 + .16 * math.sin(3 * math.atan2(x, z))), y, z * (1 + .12 * math.cos(2 * math.atan2(x, z))))), '8fc4c0', 'satin')
    with g.at(rot=(0, 45, 0)):          # camera space: x right, z towards you
        g.add(blob([('s', (0, .74, -.08), (.2, .2, .2), B), ('s', (0, .53, .0), (.165, .13, .155), B), ('s', (0, .86, -.14), (.13, .1, .13), B), ('s', (0, .4, .0), (.19, .07, .18), B)], .035, .037), mat='satin', ang=80)
        for x, y, z, r in ((.09, .885, .015, .03), (-.12, .8, .065, .024), (-.03, .92, -.02, .02), (.135, .78, .06, .018)): g.add(dome(r, r, r * .3, 8, 2), 'brick', 'satin', (x, y, z), (-38, x * 260, 0))
        for s in (-1, 1): eye(g, (s * .083, .56, .13), .068, s * 14, -10, (.25 * s, .18 if s > 0 else -.2), .3 if s > 0 else .42, 'c4492a', t0=-40); g.add(rod((s * .04, .655 - .012 * s, .165), (s * .145, .64 + .03 * s, .125), .011, 5), 'ink', 'satin')
        g.add(torus(.026, .011, 10, 5), 'brick', 'satin', (0, .455, .158), (-6, 0, 0)); g.add(ball(.02, .012, .022, 7, 4), 'pink', 'satin', (.012, .446, .17))
        # eight arms, eight fans, no plan
        F = [(-.2, .175, .36, 'mustard'), (.2, .175, .36, 'mint'), (-.42, .45, .1, 'mint'), (.42, .45, .1, 'tomato'), (-.43, .84, -.04, 'tomato'), (.43, .84, -.04, 'mustard'), (-.17, 1.12, -.2, 'mustard'), (.17, 1.12, -.2, 'mint')]
        for i, (x, y, z, c) in enumerate(F):
            s = 1 if x > 0 else -1; k = i // 2; e = np.array([x, y - .165, z - .045])
            pts = [[(s * .08, .4, .1), (s * .13, .44, .2), (s * .2, .36, .27), (s * .27, .15, .27)], [(s * .12, .42, .06), (s * .24, .48, .1), (s * .32, .36, .08), (s * .36, .24, .02)], [(s * .12, .42, -.02), (s * .28, .46, -.06), (s * .36, .56, -.12), (s * .35, .64, -.12)], [(s * .1, .42, -.1), (s * .22, .5, -.24), (s * .28, .72, -.28), (s * .24, .88, -.28)]][k]
            pts = pts + [tuple(e + [s * .035, -.01, -.03]), tuple(e + [s * .03, .0, .03]), tuple(e + [-s * .03, .02, .028]), tuple(e + [-s * .03, .035, -.02])]; n, sd = 3, 6; m = tube(pts, [.062, .056, .048, .04, .032, .024, .018, .01], sd, n)
            V = smooth(pts, n); T = np.gradient(V, axis=0); o = np.array([0, .5, 0]); m.C = np.array([lin(P if (m.V[j] - V[j // sd]) @ (V[j // sd] - o) * (1 if k else -1) * (-1 if k == 3 else 1) < -.008 * np.linalg.norm(V[j // sd] - o) * (1.6 if j // sd < 12 else 1) else B) for j in range(len(m.V))]); g.add(m, mat='satin', ang=80)
            deskfan(g, i + 1, (x, y, z), c, .125, x * 24, -12)
    wire(g, [(-.12, .33, -.2), (-.2, .39, -.3), (-.28, .2, -.36), (-.2, .05, -.4)], 'ink', .011); g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, .95, 0))


def star(r, k=.42, n=4, a0=0): return M([(0, 0, 0)] + [(r * (k if i % 2 else 1) * math.sin(PI * i / n + a0), r * (k if i % 2 else 1) * math.cos(PI * i / n + a0), 0) for i in range(2 * n)], [(0, (i + 1) % (2 * n) + 1, i + 1) for i in range(2 * n)])


def window(g):
    with g.at((-.01, 0, -.04), (0, 34, 0), .955):
        W, y0, y1 = .76, .3, 1.46; ym = .92
        # the outside, wherever that is
        m = sheet(W - .08, y1 - y0 - .06, 6, 10, two=False); m.paint(lambda x, y, z: mix(mix('0d1830', '1d2c56', np.clip(.5 - y * 1.2, 0, 1)), '3aa08e', .75 * math.exp(-((y - .06 - .1 * math.sin(x * 7 + 1)) / .1) ** 2))); g.add(m, mat='satin', pos=(0, (y0 + y1) / 2, -.04), ao=.35, jit=0)
        g.add(box(W - .04, y1 - y0 - .02, .022, .005), 'wood', pos=(0, y0 + .01, -.056))
        for x, y, r in ((-.27, .43, .034), (-.12, .47, .022), (.05, .41, .028), (.22, .5, .038), (-.2, .66, .026), (.17, .62, .024), (.28, .74, .024), (-.29, .78, .024), (.24, .84, .026), (-.24, 1.32, .03), (.04, 1.35, .024), (-.09, 1.05, .024), (.29, 1.05, .022), (-.3, 1.1, .02)): g.add(star(r, a0=g.u(.4)), mat='glow_cream' if g.u(1) > -.4 else 'glow_mint', pos=(x, y, -.036))
        A = [(.1 * math.cos(t), .1 * math.sin(t), 0) for t in np.linspace(-1.9, 1.9, 11)]; I = [(-.036 + .085 * math.cos(t), .08 * math.sin(t), 0) for t in np.linspace(1.35, -1.35, 9)]; g.add(ext([p[:2] for p in A + I], .01, .002), mat='glow_mustard', pos=(.0, .66, -.03), rot=(0, 0, 205))
        # frame, sill, sashes
        for x in (-1, 1): g.add(box(.07, y1 - y0 + .03, .15, .014), 'cream', 'satin', (x * W / 2, y0 - .02, 0))
        g.add(box(W + .13, .075, .19, .016), 'cream', 'satin', (0, y1, 0)); g.add(box(W + .17, .05, .25, .016), 'cream', 'satin', (0, y0 - .04, .035), (0, 0, -1.5))
        for dz, a, b in ((-.012, ym, y1), (.03, ym - .07, y1 - .09)):       # upper sash, and the lower one shoved up crooked
            with g.at((0, a, dz), (0, 0, 0 if dz < 0 else 1.6)):
                h = b - a
                for x in (-1, 1): g.add(box(.045, h, .03, .007), 'mint', 'satin', (x * (W / 2 - .06), 0, 0))
                for y in (0, h - .045): g.add(box(W - .1, .045, .03, .007), 'mint', 'satin', (0, y, 0))
                if dz > 0: g.add(box(.026, h - .05, .024, .005), 'mint', 'satin', (0, .02, 0)); g.add(box(W - .14, .026, .024, .005), 'mint', 'satin', (0, h / 2, 0)); g.add(quad(W - .14, h - .06), 'ice', 'glass', (0, h / 2, 0), a=.14); g.add(tube([(-.05, .022, .02), (-.05, .022, .045), (.05, .022, .045), (.05, .022, .02)], .009, 5, 2), 'gold', 'metal')
                if dz > 0:
                    for sx in (-1, 1): X = np.linspace(.07, W / 2 - .04, 10); T = [(sx * x, .045 + (.075 if i % 2 else .03) * (.4 + x * 3) * g.u(.8, 1.2)) for i, x in enumerate(X)]; Q = [(sx * X[0], .002), (sx * X[-1], .002)]; V = [(a, b, .0175) for a, b in T] + [(a, .004 - .028 * (i % 2) * g.u(.5, 1.5), .0175) for i, (a, _) in enumerate(T)]; g.add(M(V, [(i, i + 10, i + 11, i + 1) if sx > 0 else (i, i + 1, i + 11, i + 10) for i in range(9)]), 'ice', 'satin', ao=0)
                if dz > 0:      # frost creeping in from the corners of the glass
                    for sx in (-1, 1):
                        for sy, k in ((-1, .17), (1, .11)):
                            X = sx * (W / 2 - .082); Y = h / 2 + sy * (h / 2 - .044); T = [(X - sx * k * r * math.cos(t), Y - sy * k * r * math.sin(t), .006) for t, r in zip(np.linspace(0, PI / 2, 9), (1.35, .75, 1.05, .6, .95, .55, .9, .6, 1.0))]; g.add(M([(X, Y, .006)] + T, [(0, i + 1, i + 2) if sx * sy < 0 else (0, i + 2, i + 1) for i in range(8)]), 'white', 'satin', ao=0)
        # snow drift on the sill and on the floor, icicles
        g.add(ball(.36, .05, .085, 14, 6).d(lambda x, y, z: (x, y + .012 * math.sin(x * 22), z)), 'white', pos=(-.02, y0 + .015, .055)); 
        for x, l in ((-.36, .1), (-.27, .16), (-.2, .08), (-.08, .12), (.05, .07), (.16, .15), (.25, .09), (.34, .13)): icicle(g, x, y0 - .035, .13, l, .021)
        g.add(ball(.3, .075, .15, 18, 6).d(lambda x, y, z: (x, y * (1 + .3 * math.sin(x * 14 + 1)), z * (1 + .22 * math.sin(x * 11)) + .03 * math.sin(x * 8))), 'white', pos=(-.03, .0, .22)); g.add(ball(.05, .045, .05, 9, 6), 'white', pos=(.17, .03, .33)); g.add(ball(.034, .03, .034, 8, 5), 'white', pos=(-.19, .025, .37))
        # stand: two planks, props, tape, a brick
        for x in (-1, 1):
            g.add(box(.075, .055, .6, .014), 'wood', pos=(x * .35, 0, .0)); g.add(box(.06, y0 + .16, .06, .012), 'woodl', pos=(x * .35, .04, -.09)); g.add(rod((x * .35, .05, -.27), (x * .35, .62, -.09), .022, 5), 'woodl'); g.tape((x * .35, .37, -.055), (90, 90, 0), .14, .07)
        g.add(box(.7, .05, .04, .01), 'wood', pos=(0, .1, -.1)); g.add(box(.15, .075, .1, .014), 'brick', pos=(.345, .055, .2), rot=(0, 8, 0))
        # curtains, leaving
        g.add(rod((-.47, y1 + .055, .125), (.45, y1 + .055, .125), .016, 7), 'wood', 'satin')
        for x in (-.47, .45): g.add(ball(.03, seg=8, rows=6), 'tomato', 'satin', (x, y1 + .055, .125))
        for s, amp, out in ((-1, .19, .07), (1, .14, .0)):
            def cur(u, v, e=0):
                t = (1 - v) / 2; b = max(0, t - .12) / .88; b = b ** 1.5; x = s * (.315 + .095 * u * (1 - .1 * b)) + s * out * b; fold = .02 * math.sin(u * 8 + 1) * (.6 + b)
                return x + .03 * math.sin(t * 7 + s) * b, y1 + .05 - t * 1.0 + .22 * b * b + .025 * math.sin(t * 9 + u * 1.5) * b, .125 + fold + amp * b * (1.0 + .16 * u * s) + .035 * math.sin(t * 9 + 1.2 * s) * b
            for lo, hi, ny, c in ((-.86, 1, 11, 'mustard'), (-1, -.86, 1, 'tomato')): m = sheet(1, 1, 8, ny, lambda u, v: cur(u, lo + (hi - lo) * (v + 1) / 2), two=False); k = len(m.V); g.add(M(np.vstack([m.V, m.V - [0, 0, .004]]), m.F + [tuple(j + k for j in q[::-1]) for q in m.F]), c, ang=80)
        with g.at((.345, .78, .08), (0, 0, 2)): g.add(box(.05, .24, .014, .006), 'white', 'satin'); g.add(ball(.02, seg=8, rows=5), 'tomato', 'satin', (0, .035, .01)); g.add(cube(.01, .06, .004), 'tomato', pos=(0, .04, .013)); [g.add(cube(.02, .004, .002), 'ink', pos=(.008, .08 + .03 * i, .0145)) for i in range(5)]
    wire(g, [(-.3, .1, -.3), (-.3, .03, -.38), (-.22, .05, -.41)], 'ink', .011); g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, .9, .1))


# ================= VIBES =================
def gong(g):
    with g.at((0, 0, -.02), (0, 32, 0), .95):
        # feet and mismatched posts
        for x, z in ((-.4, .27), (.4, .25)): g.add(box(.09, .055, z * 2, .016), 'woodd', pos=(x, .0 if x < 0 else .0, 0), rot=(0, 3, 0))
        with g.at((0, 0, 0), (0, 0, -3.5)):
            g.add(box(.085, 1.22, .075, .016), 'wood', pos=(-.4, .03, 0)); g.add(pole((.4, .06, 0), (.385, 1.24, 0), .036, 9), 'tomato', 'satin')
            for y in (.3, .5, .9): g.add(cyl(.041, .05, .006, 10), 'cream', 'satin', (.4 - .0127 * y, y, 0))
            P = [(-.6, .06), (-.5, .0), (.5, .0), (.6, .06), (.6, .13), (.48, .09), (-.48, .09), (-.6, .13)]; 
            g.add(ext([(x * .82, y) for x, y in P], .1, .016), 'woodl', pos=(0, 1.2, 0)); g.add(box(.84, .04, .05, .01), 'wood', pos=(0, 1.06, 0), rot=(0, 0, 2))
            for r in (40, -35): g.tape((.39, 1.13, .046), (90, r, 0), .2, .06)
            g.tape((-.4, 1.12, .042), (90, 20, 0), .18, .055)
            for x in (-.17, .17): g.add(tube([(x, 1.07, .035), (x * 1.02, 1.02, .03), (x * 1.05, .95, .0)], .011, 5, 2), 'white'); g.add(torus(.034, .011, 10, 5), 'white', 'matte', (x, 1.08, 0), (0, 90, 0))
        # the instrument
        with g.at((.02, .655, .015), (-5, 0, -2)):
            r = .355; g.add(lathe([(r * .9, -.07), (r, -.055), (r * 1.0, .0), (r * .95, .018), (r * .86, .012), (r * .7, .018)], 30), 'gold', 'metal', rot=(90, 0, 0)); g.add(lathe([(r * .7, .018), (r * .66, .014)], 30), 'brick', 'metal', rot=(90, 0, 0)); g.add(lathe([(r * .66, .014), (r * .45, .02)], 30), 'f0bd55', 'metal', rot=(90, 0, 0)); g.add(lathe([(r * .45, .02), (r * .42, .017)], 30), 'brick', 'metal', rot=(90, 0, 0)); g.add(lathe([(r * .42, .017), (r * .38, .024), (r * .33, .05), (r * .27, .06), (0, .063)], 30), 'gold', 'metal', rot=(90, 0, 0))
            g.add(lathe([(0, -.0), (r * .9, -.0)], 24), 'woodd', 'metal', (0, 0, -.0), (-90, 0, 0)); paw(g, (.0, -.014, .0665), (0, 0, 8), .92, 'brick')
            for a in range(10): t = 2 * PI * a / 10 + .2; g.add(dome(.012, .012, .008, 6, 2), 'gold', 'metal', (r * .78 * math.cos(t), r * .78 * math.sin(t), .015))
            for x, y, a in ((.2, -.19, 20), (.245, -.14, 60), (.16, -.24, -10)): g.add(quad(.06, .008), 'brick', 'satin', (x, y, .0195), (0, 0, a), ao=0)
        # mallet: wooden spoon meets tennis ball
        a, b = np.array([.02, .03, .34]), np.array([.29, .4, .16]); g.add(pole(a, b, .018, 7), 'woodl', 'satin'); g.add(ball(.03, .02, .03, 8, 5), 'woodl', 'satin', tuple(a))
        with g.at(tuple(b + (b - a) * .1), (20, 40, 30)):
            g.add(ball(.092, seg=14, rows=10), 'd3dd4e'); T = [tuple(.0925 * q for q in (.75 * math.cos(t) + .25 * math.cos(3 * t), .75 * math.sin(t) - .25 * math.sin(3 * t), .866 * math.sin(2 * t))) for t in np.linspace(0, 2 * PI, 33)[:-1]]; g.add(tube(T, .007, 4, 0, True), 'white')
        for k in range(3): g.add(torus(.021, .008, 8, 4), 'silver', 'satin', tuple(b - (b - a) * (.02 + .03 * k)), (52, 20, 0))
        # the score
        with g.at((-.2, 0, .27), (-12, 0, 0)):
            g.add(box(.36, .21, .09, .02), 'teal', 'satin', (0, 0, 0)); g.text('SALES', (-.0, .172, .047), .042, 'cream', w=.22, wob=.02); g.add(cube(.29, .11, .006), 'ink', 'satin', (0, .025, .045)); 
            for x, c in ((-.085, '0'), (.0, '0'), (.085, '3')): g.text(c, (x, .08, .053), .078, mat='glow_mustard', w=.2, wob=0)
    wire(g, [(-.28, .05, .1), (-.42, .02, -.1), (-.34, .02, -.36), (-.22, .05, -.41)], 'ink', .011); g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, 1.2, 0))


def disco(g):
    # a dance floor for four, or one raccoon
    S, n = .95, 4; t = (S - .06) / n; K = ['tomato', None, 'mustard', None, None, 'mint', None, 'cream', 'mustard', None, 'tomato', None, None, 'cream', None, 'mint']
    g.add(box(S, .07, S, .016, (4, 1, 4)), 'ink', 'satin')
    for i in range(16):
        x, z = -S / 2 + .03 + t * (i % 4 + .5), -S / 2 + .03 + t * (i // 4 + .5); c = K[i]; q = cube(t - .02, .012, t - .02)
        if c: g.add(q, mat='glow_' + c, pos=(x, .068, z))
        else: g.add(q, ['plum', 'teal', 'navy'][i % 3], 'satin', (x, .068, z))
    for a in range(4):
        with g.at(rot=(0, 90 * a, 0)): g.add(box(S + .012, .03, .012, .004, (1, 1, 1)), 'gold', 'metal', (0, .02, S / 2))
    y0 = .08
    with g.at(rot=(0, 45, 0)):          # camera space
        # mic stand doing two jobs
        with g.at((-.2, y0, -.24)):
            g.add(lathe([(.15, 0), (.15, .018), (.05, .035), (.022, .06), (0, .06)], 16), 'dark', 'satin'); g.add(pole((0, .03, 0), (0, 1.34, 0), .017, 8, k=6), 'silver', 'metal'); g.add(cyl(.03, .1, .01, 8), 'ink', 'satin', (0, .72, 0)); g.add(rod((-.12, 1.28, -.04), (.27, 1.46, .1), .014, 7), 'silver', 'metal'); g.add(ball(.034, seg=8, rows=6), 'ink', 'satin', (0, 1.34, 0)); g.add(cyl(.034, .08, .01, 9).mv((0, -.02, 0)), 'ink', 'satin', mx=aim((-.12, 1.28, -.04), (.27, 1.46, .1)))
            with g.at((.0, .8, .03), (62, -30, 0)): g.add(lathe([(.014, 0), (.022, .13), (.0, .13)], 9), 'ink', 'satin'); g.add(ball(.036, .042, .036, 9, 6), 'silver', 'metal', (0, .16, 0)); g.add(lathe([(.034, .135), (.038, .145), (.034, .155)], 9), 'tomato', 'satin')
        g.add(rod((.07, y0 + 1.46, -.14), (.07, y0 + 1.3, -.14), .006, 4), 'silver', 'metal')
        # mirror ball
        with g.node('spinY_ball', (.07, y0 + 1.045, -.14)):
            r = .255; g.add(ball(r * .975, seg=14, rows=9), 'grey', 'metal', ao=.3); g.add(cyl(.04, .04, .008, 8), 'gold', 'metal', (0, r - .012, 0)); rows = 10; rg = np.random.default_rng(5)
            for j in range(rows):
                a, b = PI * (j + .08) / rows, PI * (j + .92) / rows; k = max(5, int(round(20 * math.sin((a + b) / 2)))); by = {}
                for i in range(k):
                    p, q = 2 * PI * (i + .06) / k, 2 * PI * (i + .94) / k; V = [(r * math.sin(u) * math.sin(v), -r * math.cos(u), r * math.sin(u) * math.cos(v)) for u, v in ((a, p), (a, q), (b, q), (b, p))]
                    w = rg.random(); c = rg.choice(['glow_cream', 'glow_mint', 'glow_mustard', 'glow_tomato'], p=[.4, .25, .2, .15]) if w < .2 else rg.choice(['white', 'silver', 'mint', 'pink', 'lilac', 'mustard', 'teal'], p=[.3, .26, .13, .11, .08, .07, .05]); by.setdefault(str(c), []).append(V)
                for c, L in by.items():
                    m = M([v for q in L for v in q], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(L))]); g.add(m, 'white', c) if c.startswith('glow') else g.add(m, c, 'metal', jit=.02, ao=.2)
        # speaker, first on the floor as always
        with g.at((.33, y0, -.13), (0, -8, 0)):
            g.add(box(.25, .4, .22, .022), 'teal', 'satin'); g.add(box(.21, .36, .012, .004, (1, 1, 1)), 'ink', 'satin', (0, .02, .108))
            for y, r, c in ((.135, .083, 'mustard'), (.3, .046, 'cream')): g.add(torus(r, .011, 16, 5), c, 'satin', (0, y, .118)); g.add(lathe([(r * .95, .0), (r * .45, -.03), (r * .36, .004), (0, .014)], 14), 'dark', 'satin', (0, y, .123), (90, 0, 0))
            g.led((.075, .355, .112), 'tomato', .013); g.led((-.075, .355, .112), 'mint', .013)
            with g.at((-.03, .395, 0), (0, 0, 8)): g.add(lathe([(.075, 0), (0, .19)], 12), 'tomato', 'satin'); g.add(ball(.026, seg=7, rows=5), 'cream', pos=(0, .19, 0)); g.add(lathe([(.056, .055), (.044, .085)], 12), 'cream', 'satin', sc=1.02)
        # limbo
        for s in (-1, 1):
            with g.at((s * .4, y0, .16)):
                g.add(lathe([(.065, 0), (.06, .02), (.02, .035), (0, .035)], 10), 'brick', 'satin'); g.add(pole((0, .02, 0), (0, .62, 0), .015, 6, k=3), 'woodl', 'satin'); g.add(ball(.024, seg=7, rows=5), 'gold', 'metal', (0, .63, 0))
                for y in (.22, .37, .52): g.add(rod((0, y, 0), (0, y + .014, .05), .008, 4), 'woodl', 'satin')
        A, B = np.array([-.48, y0 + .25, .2]), np.array([.48, y0 + .23, .2]); L = 11
        for i in range(L): g.add(rod(A + (B - A) * i / L, A + (B - A) * (i + 1) / L, .02, 7), 'tomato' if i % 2 == 0 else 'cream', 'satin')
        for i in range(22): x = g.u(.55); z = g.u(.55 - abs(x)) * .95 if abs(x) < .55 else 0; g.add(quad(.028, .02), g.rng.choice(['tomato', 'mint', 'mustard', 'cream', 'pink']), 'satin', (x, y0 + .004 + .001 * i % 3 * .001, z), (-90, g.u(90), 0), ao=0)
    g.plug((-.2, .055, -.42), (0, 180, 0)); g.empty('smoke', (0, 1.2, 0))


def goldfish(g, p, yaw, pitch, c, tie, s=1, lid=None):
    """faces local +Z, wears a collar and a tie"""
    with g.at(p, (pitch, yaw, 0), s):
        g.add(blob([('s', (0, 0, 0), (.058, .066, .078), c), ('c', (0, .002, -.05), (0, .012, -.1), .034, .014, c)], .012, .023), mat='satin', ang=80)
        for x in (-1, 1): eye(g, (x * .038, .028, .052), .027, x * 26, -8, (.05 * x, .1), lid, c, t0=-50); g.add(sheet(1, 1, 2, 3, lambda u, v: (x * (.002 + .018 * (v + 1)), .012 + .045 * v + .012 * u * (1 + v), -.1 - .045 * (1 - .5 * v * v) + .03 * u * (1 + .2 * v))), 'cream', 'satin') if x > 0 else None; g.add(sheet(1, 1, 1, 2, lambda u, v: (x * (.052 + .024 * (v + 1)), -.018 - .008 * (v + 1), -.005 + .02 * u - .014 * v)), 'cream', 'satin')
        g.add(sheet(1, 1, 3, 1, lambda u, v: (0, .055 + .022 * (v + 1) * (1 - .3 * u * u), -.01 + .045 * u - .02 * (v + 1))), 'cream', 'satin'); g.add(torus(.011, .005, 8, 4), 'brick', 'satin', (0, -.006, .08))
        for x in (-1, 1): g.add(M([(0, -.034, .073), (x * .034, -.026, .062), (x * .026, -.05, .066)], [(0, 1, 2) if x < 0 else (0, 2, 1)]), 'white', 'satin', ao=0)
        with g.at((0, -.037, .076), (14, 0, 0)): g.add(ext([(-.012, 0), (.012, 0), (.008, -.018), (.019, -.078), (0, -.098), (-.019, -.078), (-.008, -.018)], .01, .003), tie, 'satin')


def fishboard(g):
    with g.at((-.01, 0, -.02), (0, 38, 0), .93):
        # office chair that has seen things
        for i in range(5):
            x, _, z = polar(.31, 72 * i + 8); g.add(rod((0, .13, 0), (x, .085, z), .03, 6, .02), 'dark', 'satin'); g.add(cyl(.034, .03, .008, 10), 'ink', 'satin', (x - .014, .034, z), (0, 0, -90)); g.add(cube(.03, .04, .03), 'silver', 'metal', (x, .055, z))
        g.add(cyl(.05, .1, .014, 10), 'dark', 'satin', (0, .09, 0)); g.add(rod((0, .15, 0), (0, .37, 0), .028, 9), 'silver', 'metal'); g.add(box(.3, .04, .3, .012, (1, 1, 1)), 'dark', 'satin', (0, .35, 0))
        L = '5c4a63'; g.add(box(.6, .1, .56, .04, (3, 1, 3)), L, 'satin', (0, .385, .01))
        with g.at((0, .5, -.27), (-9, 0, 0)):
            g.add(box(.56, .7, .1, .045, (3, 3, 1)), L, 'satin', (0, 0, -.02)); g.add(box(.4, .15, .1, .04, (2, 1, 1)), L, 'satin', (0, .61, .02))
            for y in (.2, .4):
                for x in (-.16, 0, .16): g.add(dome(.016, .016, .01, 7, 2), 'mustard', 'satin', (x, y, .031))
            for y in (.04, .56): g.add(rod((-.24, y, .03), (.24, y, .03), .006, 4), 'mustard', 'satin')
        for s in (-1, 1): g.add(tube([(s * .29, .42, .06), (s * .345, .5, .06), (s * .345, .62, .04)], .018, 6, 2), 'silver', 'metal'); g.add(box(.075, .04, .34, .016, (1, 1, 2)), 'ink', 'satin', (s * .345, .615, .02))
        # the board
        with g.at((0, .485, .0)):
            r = .275; y = lambda t: r * .92 - r * .97 * math.cos(math.radians(t)) - .012
            pr = lambda a, b, k=1, n=8: [(r * k * math.sin(math.radians(t)), max(.004, y(t))) for t in np.linspace(a, b, n)]
            g.add(lathe(pr(38, 140, 1, 9) + [(r * .69, y(140) + .012)], 24), 'd8f6f0', 'glass', a=.13); g.add(lathe(pr(30, 104, .975, 7) + [(0, y(104))], 24), '49b8c0', 'glass', a=.11); g.add(hoop(r * .95, .005, 14, 4, 180, 90), 'mint', 'satin', (0, y(104), 0)); g.add(lathe(pr(118, 139, 1.004, 4), 24), 'd8f6f0', 'glass', a=.16); g.add(hoop(r * .66, .013, 24, 6), 'd8f6f0', 'satin', (0, y(140) + .012, 0)); g.add(lathe([(r * .55, 0), (r * .57, .012), (r * .5, .02)], 20), 'gold', 'metal')
            for a0, a1, h0, h1, z in ((205, 250, 62, 96, .8), (258, 272, 70, 92, .8)): P = lambda a, h: (r * 1.006 * math.sin(math.radians(h)) * math.sin(math.radians(a - 270)), y(h), r * 1.006 * math.sin(math.radians(h)) * math.cos(math.radians(a - 270))); g.add(M([P(a0 + (a1 - a0) * i / 4, h) for i in range(5) for h in (h0 + abs(i - 2) * 5, h1 - abs(i - 2) * 5)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(4)]), 'white', 'glass', a=.55)
            for i in range(26): a = g.u(PI); q = g.u(.02, .16); w = g.u(.02, .034); g.add(ball(w, w * .7, w, 5, 3), g.rng.choice(['teal', 'mint', 'cream', 'plum', 'teal']), 'satin', (q * math.sin(a), .03, q * math.cos(a)))
            goldfish(g, (-.11, .175, .06), -14, -8, 'f0892b', 'teal', 1.22); goldfish(g, (.11, .195, .05), 20, -6, 'ee6a2c', 'mustard', 1.22, .34); goldfish(g, (-.005, .345, -.05), 6, -12, 'f5a93a', 'tomato', 1.35)
            for i in range(6): g.add(ball(g.u(.007, .012), seg=6, rows=4), mat='glow_mint', pos=(g.u(.16), g.u(.12, .32), .1 + g.u(.06)))
            g.add(sheet(1, 1, 1, 6, lambda u, v: (.17 + .014 * u * (1.2 - v) + .02 * math.sin(v * 4), .03 + .13 * (v + 1), -.08)), 'leaf', 'satin')
        # name plates on a plank
        g.add(box(.74, .025, .13, .008), 'woodl', 'satin', (0, .43, .355))
        for x in (-.3, .3): g.add(rod((x * .8, .43, .33), (x * .75, .4, .22), .014, 5), 'silver', 'metal')
        for i, (n_, c) in enumerate((('CEO', 'tomato'), ('CFO', 'teal'), ('UFO', 'plum'))):
            with g.at((-.235 + .235 * i, .455, .35), (0, g.u(5), 0)): g.add(ext([(-.045, 0), (.045, 0), (.0, .1)], .205, .008), 'gold', 'metal', rot=(0, 90, 0)); g.text(n_, (0, .046, .0315), .062, 'ink', (-24, 0, 0), w=.24, wob=.02)
    # minutes of the last meeting
    with g.at((.33, 0, .33), (0, 40, 0)): g.add(box(.24, .18, .07, .02, (1, 1, 1)), 'brick', 'satin'); g.add(tube([(-.045, .18, 0), (-.04, .22, 0), (.04, .22, 0), (.045, .18, 0)], .011, 5, 2), 'ink', 'satin'); [g.add(cube(.035, .035, .012), 'gold', 'metal', (x, .12, .032)) for x in (-.07, .07)]
    wire(g, [(-.1, .1, -.2), (-.2, .03, -.32), (-.2, .05, -.4)], 'ink', .011); g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, 1.0, 0))


# ================= HATS =================
# Origin bottom centre, about .5 m wide, front at +Z. Crumb's head is flat, so are the undersides.
def facets(rows, col, mat='satin', jit=.02):
    """quads from rings of points, coloured one by one: yields (mesh, colour)"""
    by = {}
    for j in range(len(rows) - 1):
        n = len(rows[j])
        for i in range(n): by.setdefault(col(i, j), []).append((rows[j][i], rows[j][(i + 1) % n], rows[j + 1][(i + 1) % n], rows[j + 1][i]))
    return [(M([v for q in L for v in q], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(L))]), c) for c, L in by.items()]


def hat_cone(g):
    g.add(box(.48, .035, .48, .016, (2, 1, 2)), 'ink', 'satin'); g.add(pan(.45, .45, .05, [(0, .03), (0, .055), (.012, .064)], 2, 2), 'tomato', 'satin')
    with g.at((0, .05, 0), (0, 0, -2)):
        P = [(.185, 0), (.172, .02), (.142, .115), (.112, .215), (.082, .315), (.052, .415), (.044, .435)]; C = ['tomato', 'tomato', 'white', 'tomato', 'white', 'tomato']
        for (a, b), c in zip(zip(P, P[1:]), C): g.add(lathe([a, b], 22), c, 'satin', sc=1.012 if c == 'white' else 1)
        g.add(lathe([(.044, .435), (.034, .442), (.03, .41), (0, .4)], 14), 'brick', 'satin')
        for a, y, r in ((42, .27, 24), (32, .263, -30)):
            with g.at(polar(.105, a, y), (-16, a, r)): g.add(cube(.13, .036, .006, True), 'silver', 'satin')
        with g.at(polar(.171, 14, .066), (-17, 14, 0)): paw(g, (0, 0, 0), (0, 0, -12), .42, 'cream')


def hat_chef(g):
    g.add(lathe([(.188, 0), (.193, .01), (.186, .155)], 24), 'white', 'satin'); g.add(lathe([(.197, .012), (.195, .058)], 24), 'tomato', 'satin')
    n = 44; R_ = [(.18, .15, .03), (.235, .185, .09), (.268, .25, .1), (.272, .33, .08), (.235, .39, .05), (.14, .415, .02)]; pl = lambda a: abs(math.cos(5.5 * a)) ** .7
    V = [(q * (1 - k + k * 1.5 * pl(a)) * math.sin(a) - .03 * (y - .15) / .26, y + .045 * math.sin(a - .4) * (y - .15) * 3, q * (1 - k + k * 1.5 * pl(a)) * math.cos(a)) for q, y, k in R_ for a in np.linspace(0, 2 * PI, n + 1)[:-1]] + [(-.03, .418, 0)]
    g.add(M(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)] + [(5 * n + i, 5 * n + (i + 1) % n, 6 * n) for i in range(n)]), 'white', ang=80)
    # breakfast got as far as this
    with g.at((.03, .437, .095), (18, 22, 4), 1.1):
        E = [np.array(((1 + .16 * math.sin(3 * t + .6) + .08 * math.sin(5 * t)) * math.cos(t), (1 + .16 * math.sin(3 * t + .6)) * math.sin(t))) * .1 for t in np.linspace(0, 2 * PI, 21)[:-1]]; g.add(ext([e * 1.09 for e in E], .012, .004), 'c98a3e', 'satin', rot=(-90, 0, 0)); g.add(ext(E, .02, .008), 'fffdf6', 'satin', rot=(-90, 0, 0), jit=0); g.add(lathe([(.052, 0), (.047, .024), (.028, .04), (0, .045)], 14), 'mustard', 'satin', (.008, .008, .0))
    with g.at((-.15, .33, -.02), (6, 0, 34)): g.add(pole((0, -.08, 0), (0, .13, 0), .013, 6, k=3), 'woodl', 'satin'); g.add(ball(.036, .055, .018, 9, 6), 'woodl', 'satin', (0, .165, 0))


def hat_party(g):
    with g.at((0, 0, 0), (0, 0, -5)):
        n, H, r = 20, .44, .19; K = ['tomato', 'tomato', 'cream', 'mint', 'mint', 'cream', 'mustard', 'mustard', 'cream', 'cream']; rows = [[polar(r * (1 - j / 7.6), 360 * i / n + 14 * j, .03 + H * j / 7) for i in range(n)] for j in range(8)]
        for m, c in facets(rows, lambda i, j: K[i % 10]): m.N = np.array([(v[0], .42 * math.hypot(v[0], v[2]) + 1e-3, v[2]) for v in m.V]); m.N /= np.linalg.norm(m.N, axis=1)[:, None]; g.add(m, c, 'satin', jit=.01)
        for i in range(22):     # frill
            a = 360 * i / 22; g.add(sheet(1, 1, 1, 1, lambda u, v: tuple(np.array(polar(.165 + .042 * (1 - v), a + 8.8 * u, .036 - .012 * (1 - v) + (.016 if u > 0 else -.002) * (1 - v)))), two=False), 'mustard' if i % 2 else 'tomato', 'satin', ang=10)
        for i in range(26):     # pompom
            q = np.array([math.sin(i * 2.4) * math.sqrt(1 - (1 - 2 * (i + .5) / 26) ** 2), 1 - 2 * (i + .5) / 26, math.cos(i * 2.4) * math.sqrt(1 - (1 - 2 * (i + .5) / 26) ** 2)]); c = np.array([0, H + .055, 0]); g.add(tube([c + q * .02, c + q * .075], [.02, .006], 3, 0), ['cream', 'mustard', 'tomato'][i % 3])


def hat_crown(g):
    n, r, h0, h1 = 7, .215, .13, .285; N = 4 * n; y = lambda i: h0 + (h1 - h0) * (1 - abs((i % 4) - 2) / 2) ** 1.0
    for k, (q, c) in enumerate(((r, 'card'), (r - .014, 'woodl'))):
        rows = [[polar(q * (1 + .05 * t), 360 * i / N, t * y(i)) for i in range(N)] for t in (0, .5, 1)]; V = [v for R_ in rows for v in R_]; F = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(2) for i in range(N)]; g.add(M(V, F if k == 0 else [f[::-1] for f in F]), c, ang=80, jit=.02)
    A, B = [[polar(q * 1.05, 360 * i / N, y(i)) for i in range(N)] for q in (r, r - .014)]; g.add(M(A + B, [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]), 'cream')       # corrugated edge
    g.add(lathe([(r + .004, .008), (r + .006, .042)], 28), 'silver', 'satin')
    for i in range(n):          # tape on every point, bottle caps as jewels
        a = 360 * (i + .5) / n; g.add(ball(.026, seg=8, rows=6), 'mustard', 'satin', polar(r * 1.045, a, h1 + .008))
        with g.at(polar(r * 1.035, a, .195), (-3, a, 0)):
            c = ['tomato', 'mint', 'mustard'][i % 3]; g.add(lathe([(.031, 0), (.029, .012), (.02, .018), (0, .019)], 12), c, 'satin', rot=(90, 0, 0)); g.add(disc(.014, 8), 'white', 'satin', (0, 0, .02), ao=0)
    for a, yy, t in ((66, .1, 62), (171, .1, -20), (258, .08, 70)):
        with g.at(polar(r * 1.035, a, yy), (-3, a, t)): g.add(cube(.14, .042, .006, True), 'silver', 'satin')
    for i, ch in enumerate('BOSS'): a = 10 + (i - 1.5) * 19; g.text(ch, polar(r * 1.048, a, .08), .068, 'ink', (5, a, 0), w=.24, wob=.04)


def hat_captain(g):
    n = 28; ring = lambda q, y, t: [(q * math.sin(a), y + t * math.cos(a) * q, q * .96 * math.cos(a)) for a in np.linspace(0, 2 * PI, n + 1)[:-1]]
    def band(P, c, mat='satin', cap=False): V = [v for p in P for v in ring(*p)] + ([(0, P[-1][1] + .006, 0)] if cap else []); k = len(P) - 1; g.add(M(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)] + ([(k * n + i, k * n + (i + 1) % n, (k + 1) * n) for i in range(n)] if cap else [])), c, mat, ang=50)
    band([(.19, 0, 0), (.192, .085, 0)], 'ink'); band([(.19, .08, 0), (.215, .11, .1), (.268, .165, .22), (.27, .182, .24), (.25, .2, .25), (.16, .207, .24)], 'white', cap=True); band([(.196, .02, 0), (.196, .034, 0)], 'gold', 'metal'); band([(.264, .152, .215), (.274, .168, .228), (.27, .178, .238)], 'mustard')
    # peak
    V, F = [], []; k = 10
    for i in range(k + 1):
        a = math.radians(-68 + 136 * i / k); e = math.cos(a * 1.25); V += [(.185 * math.sin(a), .03, .178 * math.cos(a)), (.215 * math.sin(a), .024 - .004 * e, (.185 + .05 * e) * math.cos(a)), (.225 * math.sin(a), .008 - .012 * e + .006, (.2 + .095 * e) * math.cos(a)), (.222 * math.sin(a), .002 - .012 * e + .004, (.2 + .09 * e) * math.cos(a)), (.185 * math.sin(a), .008, .17 * math.cos(a))]
    F = [(5 * i + j, 5 * i + j + 1, 5 * i + 6 + j, 5 * i + 5 + j) for i in range(k) for j in range(4)]; g.add(M(V, F), 'ink', 'satin', ang=70, mx=xf((0, .012, 0)))
    g.add(tube([polar(.202, a, .052 + .01 * math.cos(math.radians(a * 1.5))) for a in np.linspace(-72, 72, 9)], .011, 5, 1), 'gold', 'metal'); [g.add(dome(.02, .02, .012, 8, 2), 'gold', 'metal', polar(.198, s * 74, .05), (0, s * 74, 0)) for s in (-1, 1)]
    with g.at((0, .135, .237), (-34, 0, 0)):        # anchor? no. paw.
        g.add(lathe([(.062, -.01), (.062, .006), (.05, .012), (0, .012)], 16), 'gold', 'metal', rot=(90, 0, 0)); paw(g, (0, -.01, .0145), (0, 0, 0), .42, 'ink')


def hat_tinfoil(g):
    rg = np.random.default_rng(12); n = 13; rows = []
    for j, (q, y) in enumerate([(.2, .03), (.255, .018), (.262, .045), (.2, .075), (.168, .15), (.122, .23), (.078, .305), (.036, .365)]):
        rows.append([tuple(np.array(polar(q * rg.uniform(.92, 1.08), 360 * (i + .5 * (j % 2)) / n + rg.uniform(-5, 5), max(.002, y + rg.uniform(-.014, .014)))) + [.05 * (y / .36) ** 2.5, 0, 0]) for i in range(n)])
    V = [v for R_ in rows for v in R_] + [(.075, .43, .01)]; F = []
    for j in range(len(rows) - 1):
        for i in range(n): a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; F += [(a, b, d), (b, c, d)] if j % 2 == 0 else [(a, b, c), (a, c, d)]
    F += [((len(rows) - 1) * n + i, (len(rows) - 1) * n + (i + 1) % n, len(V) - 1) for i in range(n)]
    g.add(M(V, F), 'd3dade', 'metal', ang=8, ao=.7, jit=0)
    with g.at((-.075, .2, .05), (8, 20, 24)):       # reception
        g.add(rod((0, 0, 0), (0, .2, 0), .009, 6), 'silver', 'metal'); g.add(box(.052, .03, .012, .004, (1, 1, 1)), 'silver', 'metal', (0, .195, 0)); [g.add(cube(.009, .075, .009), 'silver', 'metal', (x, .22, 0)) for x in (-.02, 0, .02)]
    with g.at((.045, .15, .172), (-24, 14, 8)): g.add(cube(.16, .066, .006, True), 'mustard', 'satin'); g.text('NOPE', (0, 0, .0045), .044, 'ink', w=.22, wob=.02)
    g.add(tube([(-.07, .19, .06), (-.14, .13, .14), (-.2, .05, .16), (-.235, .03, .1)], .008, 4, 3), 'tomato', 'satin')


def hat_nest(g):
    g.add(lathe([(.17, 0), (.225, .02), (.24, .06), (.215, .105), (.165, .11), (.12, .065), (0, .05)], 18), 'woodd', jit=0); rg = np.random.default_rng(4)
    for i in range(70):
        a = 360 * i / 70 * 5.03 + rg.uniform(-9, 9); q = rg.uniform(.16, .245); y = rg.uniform(.015, .12) if q > .2 else rg.uniform(.085, .125); s = rg.uniform(28, 52); d = rg.uniform(-.03, .035); f = rg.uniform(.0, .045) * (i % 3 == 0)
        g.add(tube([polar(q + f, a - s, max(.012, y - d)), polar(q * 1.04, a, y + .012), polar(q + f * .5, a + s, max(.012, y + d))], [.006, .0095, .005], 3, 0), rg.choice(['wood', 'woodl', 'tan', 'woodd', 'wood', 'potato']), jit=.06)
    g.add(tube([polar(.215 + .02 * math.sin(k * 1.9), 60 + 34 * k, .075 + .035 * math.sin(k * 1.4)) for k in range(7)], .0095, 5, 2), 'tomato', 'satin')      # architect also needed somewhere to put a USB lead
    with g.at(polar(.255, 60, .055), (0, 150, 0)): g.add(box(.05, .022, .04, .005, (1, 1, 1), cen=True), 'cream', 'satin'); g.add(cube(.034, .012, .03, True), 'silver', 'metal', (0, 0, .032))
    g.add(ball(1, seg=16, rows=11).d(lambda x, y, z: (x * .088 * (1 - .12 * y), y * .112, z * .088 * (1 - .12 * y))), 'ice', 'satin', (.01, .15, .01), (14, 20, 16), jit=0)
    for a, b, q in ((40, .5, .018), (75, .1, .012), (10, .2, .013), (48, -.1, .01), (95, .55, .013)): v = np.array([math.cos(b) * math.sin(math.radians(a)), math.sin(b), math.cos(b) * math.cos(math.radians(a))]); g.add(disc(q, 7), 'teal', 'satin', tuple(np.array([.01, .15, .01]) + v * [.0895, .1125, .0895]), (-math.degrees(b), a, 0), ao=0)
    with g.at((-.15, .1, -.1), (-6, 40, 24)): g.add(tube([(0, 0, 0), (0, .12, .01), (.02, .24, .02)], .005, 4, 2), 'cream'); g.add(sheet(1, 1, 2, 6, lambda u, v: (.034 * u * math.sqrt(max(.05, 1 - (v * .95) ** 2)) + .012 * (v + 1) ** 1.6 * .5, .045 + .1 * (v + 1), .012 - .012 * abs(u))), 'steel', 'satin')


def hat_wizard(g):
    P = '55468a'; n = 26
    V = []
    for q, y in ((.14, .035), (.21, .03), (.275, .02), (.282, .012), (.21, .012), (.14, .0)): V += [(q * math.sin(a), max(0, y + (.026 * math.sin(3 * a + .5) + .01) * (q > .2) * (q / .28)), q * math.cos(a)) for a in np.linspace(0, 2 * PI, n + 1)[:-1]]
    g.add(M(V, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(5) for i in range(n)]), P, ang=80)
    C = smooth([(0, .02, 0), (.005, .14, 0), (.0, .26, -.005), (.03, .36, -.01), (.1, .425, .0), (.175, .41, .02)], 3); W = np.interp(np.linspace(0, 1, len(C)), [0, .2, .4, .6, .8, 1], [.172, .142, .108, .076, .046, .008]); g.add(tube(C, W * (1 + .05 * np.sin(np.arange(len(C)) * 1.9)), 14, 0), P, ang=80)
    g.add(lathe([(.177, .03), (.17, .072), (.162, .074)], 20), 'mustard', 'satin')
    with g.at(polar(.172, 12, .052), (-8, 12, 0)): g.add(ext([(-.036, -.03), (.036, -.03), (.036, .03), (-.036, .03)], .014, .004), 'gold', 'metal'); g.add(quad(.04, .03), P, pos=(0, 0, .008), ao=0)
    for a, y, q in ((-14, .15, .034), (36, .14, .028), (14, .222, .032), (-52, .2, .028), (72, .22, .026), (104, .15, .028), (0, .3, .02)):
        i = int(np.argmin(np.abs(C[:9, 1] - y))); r = W[i] * 1.05; g.add(star(q, .45, 5), mat='glow_mustard', pos=tuple(C[i] * [1, 0, 1] + np.array(polar(r + .006, a, y))), rot=(-16, a, 12))
    with g.at((.18, .405, .021), (0, 0, -20)): g.add(ball(.026, seg=9, rows=7), 'mustard', 'satin')
    with g.at(polar(.128, 128, .13), (-15, 128, 14)): g.add(quad(.08, .075), 'tomato', pos=(0, 0, .012)); [g.add(quad(.005, .02), 'cream', pos=(x, y, .014), ao=0) for x in (-.034, 0, .034) for y in (-.036, .036)]


def hat_cowboy(g):
    c = 'b07a48'; n = 32
    def rim(q, y): return [(q * 1.0 * math.sin(a), max(0.0, y + (q / .26) ** 3 * (.115 * abs(math.sin(a)) ** 2.4 - .012 * math.cos(a) ** 2) + .012), q * 1.0 * math.cos(a) * (.93 - .08 * abs(math.sin(a)))) for a in np.linspace(0, 2 * PI, n + 1)[:-1]]
    L = [rim(.13, .014), rim(.19, .008), rim(.235, .006), rim(.272, .006), rim(.276, -.002), rim(.235, -.006), rim(.19, -.008), rim(.13, -.012)]; g.add(M([v for q in L for v in q], [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(7) for i in range(n)]), c, ang=70)
    def crown(x, y, z): t = max(0, (y - .12) / .12); return x * (1 - .1 * t) , y - .075 * math.exp(-(x / .055) ** 2) * t ** 1.5 * (1 + .25 * z / .12) - .02 * t * (z > .05), z * 1.16 - .012 * t
    g.add(lathe([(.152, .01), (.152, .08), (.146, .16), (.128, .215), (.095, .24), (.055, .245), (.025, .246), (0, .246)], 24).d(crown), c, ang=80); g.add(lathe([(.157, .018), (.156, .066)], 24).d(crown), 'tomato', 'satin'); g.add(lathe([(.158, .04), (.158, .046)], 24).d(crown), 'cream', 'satin')
    with g.at((0, .052, .187), (-4, 0, 0)): S = [((.068 if i % 2 == 0 else .032) * math.sin(PI * i / 5), (.068 if i % 2 == 0 else .032) * math.cos(PI * i / 5)) for i in range(10)]; g.add(ext(S, .016, .005), 'gold', 'metal'); [g.add(ball(.011, seg=6, rows=4), 'gold', 'metal', (.068 * math.sin(2 * PI * i / 5), .068 * math.cos(2 * PI * i / 5), .002)) for i in range(5)]; paw(g, (0, -.006, .0095), s=.2, c='brick')
    g.add(tube([(.12, .09, -.09), (.17, .15, -.1), (.225, .21, -.085)], [.004, .004, .002], 4, 2), 'cream'); g.add(sheet(1, 1, 2, 5, lambda u, v: (.135 + .046 * (v + 1) + .022 * u * math.sqrt(max(.04, 1 - (v * .95) ** 2)), .11 + .055 * (v + 1) - .018 * u, -.095 + .006 * abs(u))), 'teal', 'satin')


def hat_halo(g):
    # a ring light, a coat hanger and a sucker
    g.add(lathe([(.085, 0), (.088, .008), (.05, .03), (.026, .045), (.024, .075), (.032, .085), (0, .09)], 16), 'tomato', 'satin', (0, 0, -.12)); W = [(0, .06, -.12), (.012, .13, -.15), (-.012, .2, -.2), (.0, .28, -.225), (.0, .335, -.205)]
    g.add(tube(W, .009, 6, 4), 'silver', 'metal')
    g.add(tube([np.array(W[0]) + [.02 * math.cos(t), .03 + .011 * t, -.004 - .0028 * t * 1.8 + .02 * math.sin(t)] for t in np.linspace(0, 6 * PI * .6, 20)], .005, 4, 0), 'mustard', 'satin')
    with g.at((0, .345, 0), (9, 0, -4)):
        a0 = 192; g.add(tube([polar(.205, a0 + 336 * i / 30) for i in range(31)], .025, 9, 0), mat='glow_mustard'); g.add(tube([polar(.205, a0 - 27 + 30 * i / 4) for i in range(5)], .03, 9, 0), 'white', 'satin'); g.add(tube([polar(.205, a0 - 27 + 5), polar(.205, a0 - 27)], .032, 9, 0), 'silver', 'metal'); g.add(tube([polar(.205, a0 + 2), polar(.205, a0 + 7)], .032, 9, 0), 'silver', 'metal')
        g.add(tube([(0, -.012, -.2), (.0, .0, -.235), (0, .036, -.205), (0, .0, -.172), (0, -.02, -.2)], .008, 5, 2), 'silver', 'metal'); g.tape((.02, .032, -.205), (0, 8, 0), .09, .05)
        for a in (60, 128, 300): g.add(hoop(.205, .0265, 3, 9, 5, a), 'silver', 'metal')


def hat_propeller(g):
    K = ['tomato', 'mustard', 'teal', 'cream']; n = 24; R_ = [(.232, 0), (.24, .02), (.225, .085), (.18, .15), (.115, .19), (.045, .205)]
    rows = [[polar(q, 360 * i / n, y) for i in range(n)] for q, y in R_]
    for m, c in facets(rows, lambda i, j: K[(i // 3) % 4]):
        m.N = np.array([(v[0] / .24 ** 2, max(0, v[1]) / .2 ** 2, v[2] / .24 ** 2) for v in m.V]); m.N /= np.linalg.norm(m.N, axis=1)[:, None]; g.add(m, c, 'matte', jit=.01)
    for i in range(8): g.add(tube([np.array(polar(q * 1.006, 45 * i, y)) for q, y in R_], .0055, 4, 0), 'ink')
    g.add(lathe([(.236, -.0), (.25, .008), (.25, .03), (.236, .038)], 28), 'tomato', 'satin'); g.add(lathe([(.05, .2), (.048, .215), (.02, .226), (.012, .23), (.012, .27)], 12), 'mustard', 'satin')
    V = []                      # little peak
    for i in range(9): a = math.radians(-52 + 104 * i / 8); e = math.cos(a * 1.7); V += [(.235 * math.sin(a), .03, .235 * math.cos(a)), (.25 * math.sin(a), .022, (.25 + .055 * e) * math.cos(a)), (.25 * math.sin(a), .008, (.25 + .055 * e) * math.cos(a)), (.235 * math.sin(a), .006, .235 * math.cos(a))]
    g.add(M(V, [(4 * i + j, 4 * i + j + 1, 4 * i + 5 + j, 4 * i + 4 + j) for i in range(8) for j in range(3)]), 'teal', 'satin', ang=60)
    with g.node('spinY_prop', (0, .275, 0)):
        g.add(lathe([(.02, -.012), (.03, 0), (.024, .018), (0, .028)], 10), 'tomato', 'satin')
        for s in (0, 180): g.add(sheet(1, 1, 3, 6, lambda u, v: (.014 + .108 * (v + 1), .004 + u * .021 * (.55 + .5 * (v + 1)) * (1 - .5 * max(0, v) ** 3), u * .05 * (.5 + .55 * (v + 1)) * math.sqrt(max(.12, 1 - max(0, v) ** 4)))), 'mint' if s else 'mustard', 'satin', rot=(0, s, 0))


def hat_graduate(g):
    c = '2f5568'; g.add(lathe([(.185, 0), (.192, .008), (.188, .13), (.15, .165)], 22), c); g.add(lathe([(.196, .012), (.195, .04)], 22), 'mustard', 'satin')
    with g.at((0, .165, 0), (6, 45, -5)):
        g.add(box(.43, .026, .43, .008, (3, 1, 3)), c, ao=.5)
        for a in range(4):
            with g.at(rot=(0, 90 * a, 0)): g.add(cube(.436, .012, .006), 'mustard', 'satin', (0, .007, .214))
        g.add(lathe([(.03, .024), (.03, .038), (.016, .048), (0, .049)], 12), 'mustard', 'satin')
        P = [(0, .042, 0), (.09, .036, .09), (.17, .033, .17), (.215, .032, .215), (.227, .005, .227), (.229, -.035, .229)]; g.add(tube(P, .01, 5, 2), 'mustard', 'satin')
        with g.at((-.1, .0275, .1), (-90, -38, 0)): g.add(quad(.16, .13), 'white', ao=.3); g.text('C-', (.005, 0, .002), .085, 'tomato', w=.2, wob=.05)      # it graduated. just.
        with g.at((.229, -.04, .229), (0, 45, 0)):
            g.add(ball(.026, .022, .026, 8, 6), 'tomato', 'satin'); f = lambda x, y, z: (x * (1 + .14 * math.sin(6 * math.atan2(x, z))), y, z * (1 + .14 * math.sin(6 * math.atan2(x, z)))); g.add(lathe([(.038, -.105), (.034, -.06), (.018, -.012)], 12).d(f), 'mustard'); g.add(disc(.036, 10), 'gold', 'matte', (0, -.105, 0), (90, 0, 0))


# ================= UPGRADES =================
def up_eyes(g):
    """backs flat on z=0, facing +Z, standing on y=0. pupilL / pupilR pivot on the middle of their eye: turn them about Z
    and they roll like the real thing, or slide them in XY by up to .3 r"""
    for s, r, n in ((-1, .09, 'pupilL'), (1, .078, 'pupilR')):
        x, y = s * (.17 - r), .092
        g.add(lathe([(r, 0), (r, .007), (r * .97, .009)], 20), 'ink', 'satin', (x, y, 0), (90, 0, 0), ao=0); g.add(lathe([(r * .965, .008), (r * .955, .02), (r * .86, .036), (r * .6, .043), (0, .045)], 20), 'white', 'satin', (x, y, 0), (90, 0, 0), jit=0, ao=.15)
        with g.node(n, (x, y, .0455)):
            d = -.35 * r; g.add(dome(r * .53, r * .53, .012, 14, 2), 'ink', 'satin', (0, d, 0), jit=0, ao=0); g.add(disc(r * .15, 8), 'white', 'satin', (r * .2, d + r * .24, .0125), jit=0, ao=0)


def up_stripes(g):
    # go-faster stripes, stuck straight on
    for x, w, c in ((-.075, .055, 'tomato'), (-.0, .055, 'cream'), (.075, .055, 'tomato')): g.add(cube(w, .006, .4), c, 'satin', (x, 0, .03))
    # wing on two struts
    for s in (-1, 1): g.add(ext([(-.05, 0), (.045, 0), (.02, .03), (-.035, .17), (-.075, .17)], .018, .004), 'ink', 'satin', (s * .13, 0, -.12), (0, -90, 0)); g.add(cube(.05, .012, .12), 'silver', 'metal', (s * .13, 0, -.115))
    A = [(-.085, .0), (-.06, .02), (-.01, .028), (.045, .02), (.09, -.002), (.045, .003), (-.01, .004), (-.06, -.006)]
    with g.at((0, .185, -.135), (-14, 0, 0)):
        def slab(w, k=1): return ext([(a * k, b * k) for a, b in A], w, .003)
        g.add(slab(.44), 'tomato', 'satin', rot=(0, 90, 0))
        for x in (-.05, .05): g.add(slab(.045, 1.04), 'cream', 'satin', (x, -.0004, 0), rot=(0, 90, 0))
        for s in (-1, 1): g.add(ext([(-.1, -.035), (.1, -.03), (.085, .045), (-.105, .07)], .016, .005), 'mustard', 'satin', (s * .228, 0, 0), (0, 90, 0)); g.text('7', (s * .2368, .012, -.005), .06, 'ink', (0, 90 * s, 0), w=.24, wob=0)
    # twin exhaust with something still burning in it
    g.add(box(.075, .045, .2, .014, (1, 1, 1)), 'ink', 'satin', (.155, 0, .115))
    for i, (z, h) in enumerate(((.07, .15), (.165, .11))):
        P = [(.16, .025, z), (.195, .035, z), (.21, .08, z), (.212, h, z), (.226, h + .035, z)]; g.add(tube(P, [.024, .025, .025, .025, .025], 9, 3), 'silver', 'metal')
        with g.at(P[-1], (0, 0, -24)): g.add(lathe([(.024, -.01), (.037, .04), (.037, .05), (.029, .05), (.024, .025)], 12), 'silver', 'metal'); g.add(disc(.0295, 10), mat='glow_mustard' if i else 'glow_tomato', pos=(0, .036, 0), rot=(-90, 0, 0))
        g.add(cyl(.029, .02, .004, 9), 'gold', 'metal', (.211, .085, z))
