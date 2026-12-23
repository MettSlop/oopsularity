"""Endgame megaprojects. Each is built in stages: phase_0 .. phase_3, every stage adds to the last."""
import math, numpy as np
from items_lib import *
from items_a import paw
from items_b import cone

PI = math.pi
sc = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)))   # azimuth: 0 = +Z, 90 = +X, camera at 45


def polar(r, a, y=0): s, c = sc(a); return (r * s, y, r * c)
def hoop(R_, r, seg=36, sides=6, arc=360, a0=0): return tube([polar(R_, a0 + arc * i / seg) for i in range(seg + (arc != 360))], r, sides, 0, closed=arc == 360)


def lino(g, w, n, a, b, y, gap=.012):
    """checkerboard kitchen floor"""
    t = w / n
    for k, c in ((0, a), (1, b)):
        V, F = [], []
        for i in range(n):
            for j in range(n):
                if (i + j) % 2 != k: continue
                x0, z0 = -w / 2 + i * t + gap / 2, -w / 2 + j * t + gap / 2; e = t - gap; q = len(V); V += [(x0, 0, z0), (x0, 0, z0 + e), (x0 + e, 0, z0 + e), (x0 + e, 0, z0)]; F.append((q, q + 1, q + 2, q + 3))
        g.add(M(V, F), c, 'satin', (0, y, 0))


def hazard(g, w, h, d, pos, rot=(0, 0, 0), n=12):
    """striped kerb facing +Z"""
    with g.at(pos, rot):
        g.add(box(w, h, d, .02, (4, 1, 1)), 'mustard', 'satin'); t = w / n; z = d / 2 + .003
        for i in range(n):
            x = -w / 2 + t * (i + .1); k = min(h * .5, t * .4); y = h + .003; q = z - .023; e = -d / 2 + .02; m = k + d * .5; g.add(M([(x, .015, z), (x + t * .5, .015, z), (x + t * .5 + k, h - .02, z), (x + k, h - .02, z), (x + k, y, q), (x + t * .5 + k, y, q), (x + t * .5 + m, y, e), (x + m, y, e)], [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)] if i < n - 1 else [(0, 1, 2, 3)]), 'ink', 'satin')


def band(g, a, b, sg=.05, n=12, h=.036):
    """sagging warning tape"""
    a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a) * .025
    for i in range(n):
        q = [a + (b - a) * t - [0, sg * 4 * t * (1 - t), 0] for t in (i / n, (i + 1) / n)]; u = np.array([0, h, 0]); V = [q[0] - u - d, q[1] - u - d, q[1] + u + d, q[0] + u + d]
        g.add(M(V + V, [(0, 1, 2, 3), (7, 6, 5, 4)]), 'mustard' if i % 2 else 'ink', 'satin', jit=0)


def tap(g, pos, yaw=0, s=1, c='tomato'):
    """kitchen tap, spout towards local +Z"""
    with g.at(pos, (0, yaw, 0), s):
        g.add(lathe([(0, 0), (.06, 0), (.06, .02), (.038, .04), (.034, .14), (0, .14)], 12), 'silver', 'metal')
        g.add(tube([(0, .1, 0), (0, .26, .0), (0, .34, .07), (0, .32, .16), (0, .24, .18)], .027, 6, 2), 'silver', 'metal'); g.add(cyl(.034, .03, .006, 10), 'gold', 'metal', (0, .215, .18))
        g.add(cyl(.02, .07, .004, 8), 'silver', 'metal', (.03, .1, 0), (0, 0, -90))
        for a in range(4): q = (.115, .1 + .06 * math.cos(a * PI / 2 + .4), .06 * math.sin(a * PI / 2 + .4)); g.add(rod((.115, .1, 0), q, .012, 6), c, 'satin'); g.add(ball(.018, seg=5, rows=3), c, 'satin', q)
        g.add(lathe([(0, 0), (.012, .012), (0, .045)], 6), 'ice', 'satin', (0, .15, .18))


def pot(g, pos, r, h, c, yaw=0, lid=True):
    """big cooking pot with a lid and two ears"""
    with g.at(pos, (0, yaw, 0)):
        g.add(lathe([(0, 0), (r * .92, 0), (r, .03), (r, h - .02), (r * 1.05, h), (r * .96, h), (r * .94, h * .6), (0, h * .6)], 24), c, 'satin')
        for s_ in (-1, 1): g.add(tube([(s_ * r * .98, h * .72, -.07), (s_ * (r + .07), h * .74, -.06), (s_ * (r + .07), h * .74, .06), (s_ * r * .98, h * .72, .07)], .018, 7, 3), 'ink', 'satin')
        if lid: g.add(lathe([(r * 1.04, h), (r * 1.04, h + .02), (r * .8, h + .06), (r * .2, h + .1), (0, h + .1)], 24), 'silver', 'metal'); g.add(lathe([(.025, 0), (.02, .03), (.045, .05), (.04, .08), (0, .085)], 10), 'ink', 'satin', (0, h + .1, 0))


def dot(r, n=8, y=.004): return M([(r * math.cos(2 * PI * i / n), y, r * math.sin(2 * PI * i / n)) for i in range(n)], [tuple(range(n))[::-1]])


def sprinkle(g, p, n, cols, s=1):
    """a sugar strand lying on the surface at p with normal n"""
    n = np.array(n) / np.linalg.norm(n); t = np.cross(n, g.rng.normal(size=3)); t /= np.linalg.norm(t); p = np.array(p) + n * .012; g.add(rod(p - t * .034 * s, p + t * .034 * s, .013 * s, 5), g.rng.choice(cols), 'satin', ao=.4, ang=95)


# =====================================================================================
def donut(g):
    R0, Y, r = 1.25, 1.2, .43; WIN = [45 * i for i in range(8)]; COIL = [22.5 + 45 * i for i in range(8)]
    def surf(phi, v, q): s, c = sc(phi); a = math.radians(v); return np.array([(R0 + q * math.cos(a)) * s, Y + q * math.sin(a), (R0 + q * math.cos(a)) * c])
    nrm = lambda phi, v: surf(phi, v, 1) - surf(phi, v, 0)

    with g.phase(0):    # slab, lino, plumbing
        g.add(box(3.92, .12, 3.92, .04, .5), 'plum'); lino(g, 3.6, 9, '86bda6', 'teal', .1225)
        for a in (0, 90, 180, 270):
            with g.at(rot=(0, a, 0)): hazard(g, 3.72, .17, .11, (0, 0, 1.9), (0, 0, 0), 20)
        for x in (-1, 1):
            for z in (-1, 1): g.add(box(.22, .21, .22, .03), 'ink', 'satin', (x * 1.86, 0, z * 1.86))
        # ring main of copper, risers, a tap on the camera side ones
        g.add(hoop(R0, .055, 40, 7), 'copper', 'metal', (0, .24, 0)); g.add(hoop(.62, .04, 26, 5), 'silver', 'metal', (0, .2, 0))
        for i, a in enumerate(WIN):
            p = polar(R0, a); g.add(lathe([(.13, .12), (.13, .16), (.08, .18), (.065, .24), (.065, .62), (.09, .64), (.16, .74), (.17, .8), (.0, .8)], 8), 'silver' if i % 2 else 'copper', 'metal', p); g.add(cyl(.1, .035, .008, 10), 'gold', 'metal', (p[0], .4, p[2]))
            g.add(rod(polar(.62, a, .2), polar(R0, a, .24), .03, 7), 'copper', 'metal')
            if i in (0, 1, 2, 7):
                with g.at(rot=(0, a, 0)): g.add(rod((0, .33, R0), (0, .33, 1.5), .032, 7), 'copper', 'metal'); tap(g, (0, .33, 1.5), 0, .85, ['tomato', 'teal', 'mustard', 'tomato'][i % 4])
        with g.at(rot=(0, 45, 0)): g.add(lathe([(0, .125), (.1, .125), (.13, .25), (.14, .25), (.14, .265), (.125, .265), (.1, .16), (0, .16)], 14), 'mint', 'satin', (0, 0, 1.68)); g.add(cyl(.118, .008, .003, 12), 'ice', 'satin', (0, .235, 1.68))
        # plinth for the middle
        g.add(lathe([(0, .12), (.42, .12), (.42, .2), (.36, .24), (.36, .4), (.3, .46), (0, .46)], 24), 'steel', 'metal')
        for i in range(8): g.add(box(.03, .02, .03, .008), 'gold', 'metal', polar(.39, i * 45, .2))
        # pressure cooker pump (right) and gas bottles (far corner)
        with g.at((1.5, .12, -1.5), (0, 40, 0)):
            pot(g, (0, 0, 0), .3, .42, 'tomato'); g.gauge(.075, (0, .24, .3), (0, 0, 0), 50); g.add(tube([(.12, .5, 0), (.12, .62, .0), (.0, .68, .1), (0, .66, .3)], .025, 7, 4), 'silver', 'metal')
        g.add(tube([(1.3, .35, -1.45), (1.05, .3, -1.35), (.95, .24, -.85)], .045, 8, 5), 'copper', 'metal'); g.add(tube([(-1.5, .3, -1.35), (-1.3, .3, -1.1), (-.95, .24, -.85)], .045, 8, 5), 'copper', 'metal')
        with g.at((-1.5, .12, -1.5)):
            for x, z, c in ((0, 0, 'teal'), (.3, -.05, 'mustard'), (-.05, .32, 'cream')): g.add(lathe([(0, 0), (.12, 0), (.135, .02), (.135, .52), (.1, .62), (.04, .66), (.04, .72), (0, .72)], 12), c, 'satin', (x, 0, z)); g.add(torus(.045, .012, 8, 4), 'ink', 'satin', (x, .74, z), (90, 0, 0))
    with g.phase(1):    # the tin, and the rolling pin in the middle
        def shell(nu, nv, q, flip):
            V = [surf(360 * i / nu, 8 - 196 * j / nv, q(i / nu, j / nv)) for i in range(nu) for j in range(nv + 1)]; F = []
            for i in range(nu):
                for j in range(nv): a, b = i * (nv + 1) + j, ((i + 1) % nu) * (nv + 1) + j; F.append((a, b, b + 1, a + 1) if flip else (a, a + 1, b + 1, b))
            return M(V, F)
        g.add(shell(112, 6, lambda u, t: r + .028 * math.cos(2 * PI * u * 28) * math.sin(PI * t) ** .6, False), 'teal', 'satin', ang=70); g.add(shell(48, 6, lambda u, t: r - .035, True), 'copper', 'metal', ang=70)
        for q in (1, -1): g.add(hoop(R0 + q * r * .99, .034, 56, 4), 'cream', 'satin', (0, Y + r * .139, 0))
        for a in (112.5, 292.5):   # tin handles
            with g.at(rot=(0, a, 0)): g.add(tube([(-.16, Y - .02, R0 + r), (-.15, Y - .02, R0 + r + .14), (.15, Y - .02, R0 + r + .14), (.16, Y - .02, R0 + r)], .026, 7, 3), 'cream', 'satin')
        g.add(lathe([(.1, .46), (.1, .56), (.2, .6), (.215, .64), (.215, 1.78), (.2, 1.82), (.1, 1.86), (.085, 1.9), (.1, 2.0), (.07, 2.06), (0, 2.06)], 20), 'woodl', 'satin'); g.add(lathe([(.218, .7), (.222, .705), (.222, .74), (.218, .745)], 20), 'tomato', 'satin')
        for a in (45, 165, 285): g.add(tube([polar(.21, a, .62), polar(.4, a, .68), polar(.62, a, .85), polar(.84, a, 1.05)], .028, 7, 4), 'silver', 'metal')
    with g.phase(2):    # magnets
        deco = 'AHOYBUZ8'
        for i, a in enumerate(COIL):
            with g.node(f'coil_{i}', polar(R0, a, Y), (0, a, 0)):
                U = [(0, -.36, .6)] + [(0, .6 * math.sin(t), .6 * math.cos(t)) for t in np.linspace(0, PI, 11)] + [(0, -.36, -.6)]
                g.add(bar(U, .23, .15, .03), 'tomato', 'satin', ang=50)
                for s_ in (-1, 1): g.add(bar([(0, -.355, s_ * .6), (0, -.56, s_ * .6)], .24, .16, .03), 'silver', 'metal'); g.add(bar([(0, -.33, s_ * .6), (0, -.36, s_ * .6)], .245, .165, .02), 'ink', 'satin')
                for k in range(4):    # copper winding over the crown
                    t = PI / 2 + (k - 1.5) * .15; q = np.array([0, math.sin(t), math.cos(t)]); o = q * .6; e = np.array([1., 0, 0]); w, h = .137, .098
                    g.add(tube([o + e * w + q * h, o - e * w + q * h, o - e * w - q * h, o + e * w - q * h], .027, 4, 0, True), 'copper', 'metal', ang=100)
                if 150 < a < 300: continue
                # fridge magnets stuck on
                with g.at((0, .12, .678)): g.add(box(.17, .17, .03, .012, (1, 1, 1), cen=True), ['mustard', 'mint', 'cream', 'teal'][i % 4], 'satin'); g.text(deco[i], (0, 0, .018), .11, 'ink', w=.24, mat='satin')
                with g.at((.118, .3, .5), (0, 90, 0)):
                    if i % 3 == 0: g.add(tube([(-.09, .03, .01), (-.05, -.03, .015), (.03, -.04, .015), (.09, .01, .01)], [.012, .03, .03, .012], 7, 3), 'mustard', 'satin')     # banana
                    elif i % 3 == 1: g.add(ball(.055, .055, .02, 10, 5), 'mustard', 'satin'); [g.add(ball(.009, seg=5, rows=4), 'ink', 'satin', (x, .015, .018)) for x in (-.02, .02)]; g.add(tube([(-.025, -.012, .019), (0, -.026, .018), (.025, -.012, .019)], .005, 4, 2), 'ink')
                    else: g.add(ext([(0, -.07), (.055, .0), (.05, .045), (0, .03), (-.05, .045), (-.055, .0)], .03, .008), 'pink', 'satin')
        t = np.linspace(0, 9 * 2 * PI, 9 * 12 + 1); g.add(tube([(.25 * math.sin(q), .84 + .82 * q / t[-1], .25 * math.cos(q)) for q in t], .04, 4, 0), 'copper', 'metal')   # solenoid
        for y in (.76, 1.7): g.add(cyl(.29, .05, .015, 18), 'cream', 'satin', (0, y, 0))
        for i, a in enumerate(COIL): g.add(tube([polar(.27, a, 1.68), polar(.4, a + 4, 1.86), polar(.62, a + 3, 1.78), polar(.72, a, 1.56)], .019, 4, 3), ['ink', 'mustard'][i % 2], 'satin')
    with g.phase(3):    # icing, plasma, instruments
        ICE = 'f39ab0'
        for a in WIN:       # one patch per 45 degrees with a soft window cut into the top
            n, K = 32, 3; V, F = [], []
            for k in range(K + 2):
                for i in range(n):
                    t = 2 * PI * (i + .5) / n; c, s = math.cos(t), math.sin(t); m = max(abs(c), abs(s)); ox, oy = c / m, s / m
                    e = (abs(c) ** 4 + abs(s) ** 4) ** -.25; hx, hy = 14.5 * c * e, 62 * s * e
                    ph = a + ox * 22.5; wob = 12 * math.sin(math.radians(ph * 16)) + 9 * math.sin(math.radians(ph * 40 + 40)); edge = abs(oy) > .98; rx, ry = ox * 22.5, oy * (113 + wob * edge)
                    f = min(1, k / K); x, y = hx + (rx - hx) * f, hy + (ry - hy) * f; q = r + .055 + .035 * math.sin(PI * min(1, f + .22))
                    if k == K and edge: q = r + .035
                    if k == K + 1: x, y, q = hx * 1.02, hy * 1.02, r - .01
                    V.append(surf(a + x, 90 + y, q))
            for k in range(K):
                for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
            for i in range(n): j = (i + 1) % n; F.append(((K + 1) * n + i, (K + 1) * n + j, j, i))
            q = np.array([V[z] for z in F[n * (K - 1)]]); fn = np.cross(q[1] - q[0], q[2] - q[0])
            if fn @ (q.mean(0) - surf(a, 0, 0)) < 0: F = [z[::-1] for z in F]
            g.add(M(V, F), ICE, 'satin', ang=75, jit=0)
            far = 170 < a < 280
            for k in range(17):
                if far and k % 4: continue
                x, y = -20 + 40 * ((k * .618) % 1), (g.u(-100, -52) if k % 4 else g.u(60, 95))
                if (abs(x) / 17) ** 4 + (abs(y) / 68) ** 4 >= 1.15: sprinkle(g, surf(a + x, 90 + y, r + (.085 if abs(y) < 92 else .06)), nrm(a + x, 90 + y), ['mustard', 'teal', 'white', 'tomato', 'mint', 'navy'], 1.6)
            for x, l in ((-16, 28), (-3, 42), (12, 24)) if not far else ():     # drips
                l += g.u(6); g.add(tube([surf(a + x, 0, r + .03), surf(a + x, -14, r + .038), surf(a + x, -14 - l, r + .03)], [.045, .04, .052], 6, 1), ICE, 'satin', jit=0); g.add(ball(.054, seg=6, rows=4), ICE, 'satin', tuple(surf(a + x, -14 - l, r + .026)), jit=0)
        with g.node('plasma', (0, Y + .04, 0)): g.add(uvtorus(R0, .21, 80, 14), mat='plasma')
        # tomato kitchen timer on the summit
        g.add(lathe([(.0, 2.04), (.16, 2.04), (.17, 2.07), (.0, 2.09)], 20), 'cream', 'satin', sc=(1.25, 1, 1.25))
        with g.at((0, 2.07, 0), (0, 45, 0), 1.25):
            def tom(x, y, z): k = 1 + .05 * math.cos(5 * math.atan2(x, z)); return x * k, y, z * k
            g.add(lathe([(.14, 0), (.24, .04), (.29, .12), (.295, .17)], 30).d(tom), 'tomato', 'satin'); g.add(lathe([(.296, .165), (.3, .17), (.3, .19), (.296, .195)], 30).d(tom), 'white', 'satin'); g.add(M([(-.03, .1, .305), (.03, .1, .305), (0, .165, .322)], [(0, 1, 2)]), 'white')
            with g.node('spinY_timer', (0, .19, 0)):
                g.add(lathe([(.295, 0), (.285, .08), (.22, .17), (.1, .21), (0, .2)], 30).d(tom), 'tomato', 'satin')
                for i in range(12):
                    s_, c_ = sc(i * 30); k = 1 + .05 * math.cos(math.radians(150 * i)); q = .303 * k; h = .05 if i % 3 else .075; g.add(M([(q * s_ - .009 * c_, .012, q * c_ + .009 * s_), (q * s_ + .009 * c_, .012, q * c_ - .009 * s_), (q * s_ + .009 * c_, h, q * c_ - .009 * s_), (q * s_ - .009 * c_, h, q * c_ + .009 * s_)], [(0, 1, 2, 3)]), 'white')
                for i in range(5): g.add(sheet(1, 1, 2, 4, lambda u, v: (u * .045 * (1 - ((v + 1) / 2) ** 2), .215 + .03 * math.sin((v + 1) * 1.3) - .012 * (v + 1), (v + 1) * .1)), 'leaf', 'satin', rot=(0, 72 * i, 0))
                g.add(tube([(0, .2, 0), (.01, .27, 0), (.04, .31, .01)], [.024, .018, .022], 6, 3), 'leafd')
        # the control desk used to be an oven
        with g.at((-1.45, .12, 1.45), (0, 22, 0)):
            g.add(box(.72, .52, .34, .03), 'cream', 'satin')
            with g.at((0, .5, .02), (-32, 0, 0)):
                g.add(box(.78, .44, .08, .025), 'teal', 'satin')
                with g.at((0, 0, .045)):
                    for x, a in ((-.25, 20), (-.02, 75), (.24, 110)): g.gauge(.085, (x, .3, 0), (0, 0, 0), a)
                    for i in range(3): g.add(cyl(.042, .04, .01, 12), 'ink', 'satin', (-.27 + .12 * i, .1, 0), (90, 0, 0)); g.add(box(.01, .04, .008, .002), 'white', pos=(-.27 + .12 * i, .1, .04))
                    g.add(cyl(.08, .02, .006, 16), 'mustard', 'satin', (.22, .11, 0), (90, 0, 0)); g.add(lathe([(.058, 0), (.058, .03), (.04, .05), (0, .055)], 16), mat='glow_tomato', pos=(.22, .11, .02), rot=(90, 0, 0))
            g.add(box(.5, .3, .02, .012), 'ink', 'satin', (0, .1, .17)); g.add(box(.42, .2, .01, .004), mat='glow_mustard', pos=(0, .14, .178)); g.add(rod((-.22, .43, .2), (.22, .43, .2), .016, 6), 'silver', 'metal')
            g.wire([(.36, .3, 0), (.6, .1, -.05), (.75, .04, -.3)], 'ink', .02, 6)
        with g.at((1.42, .12, 1.45), (0, 40, 0)):     # sign
            for s_ in (-1, 1):
                with g.at((0, 0, s_ * .13), (-s_ * 14, 0, 0)): g.add(box(.72, .56, .03, .012), 'mustard', 'satin')
            with g.at((0, 0, .13), (-14, 0, 0)): g.add(box(.64, .48, .01, .004), 'ink', 'satin', (0, .04, .014)); g.text('HOME', (0, .41, .022), .13, 'mustard', w=.21); g.text('MADE', (0, .26, .022), .13, 'mustard', w=.21); g.text('SUN', (0, .115, .022), .12, 'mint', w=.23)
        P = [(-1.0, .62, 1.78), (.98, .62, 1.78), (1.78, .62, .98), (1.78, .62, -1.0)]
        for p in P: g.add(cyl(.09, .03, .01, 12), 'ink', 'satin', (p[0], .12, p[2])); g.add(rod((p[0], .14, p[2]), (p[0], .7, p[2]), .016, 7), 'tomato', 'satin'); g.add(ball(.03, seg=8, rows=5), 'tomato', 'satin', (p[0], .71, p[2]))
        band(g, P[0], P[1], .1, 18); band(g, P[2], P[3], .1, 18)
        # hydrogen, party size
        for dx, dz, y, c, t in ((-.12, .02, 2.28, 'mint', 'H'), (.2, -.16, 2.1, 'mustard', 'H'), (.02, .24, 1.9, 'tomato', '2')):
            p = np.array([-1.5 + dx, y, -1.5 + dz]); g.add(lathe([(0, -.22), (.03, -.215), (.09, -.15), (.16, -.03), (.175, .06), (.14, .15), (.07, .2), (0, .21)], 16), c, 'satin', tuple(p)); g.add(cyl(.02, .03, .004, 6, .01), c, 'satin', tuple(p - [0, .24, 0])); g.wire([p - [0, .22, 0], p * .5 + np.array([-1.5, 1.3, -1.5]) * .5 + [.04, 0, 0], (-1.5, .84, -1.5)], 'cream', .006, 4)
            with g.at(tuple(p), (0, 45, 0)): g.text(t, (0, .05, .182), .15, 'ink', w=.2)
    g.plug((-.6, .2, -1.95), (0, 180, 0)); g.empty('smoke', (0, 2.0, 0))


# =====================================================================================
def egg(g, p, c='cream'): g.add(lathe([(0, 0), (.03, .012), (.04, .04), (.028, .08), (0, .1)], 9), c, 'satin', p)
def bottle(g, p, c, cap, h=.26, r=.045): g.add(lathe([(0, 0), (r, 0), (r, h * .55), (r * .5, h * .78), (r * .45, h), (0, h)], 10), c, 'satin', p); g.add(cyl(r * .55, .03, .006, 8), cap, 'satin', (p[0], p[1] + h, p[2]))


def teacup(g, p, yaw, c, s=1):
    """hanging from its handle, mouth down and slightly out"""
    with g.at(p, (0, yaw, 0), s):
        g.add(tube([(0, .05, 0), (0, .0, .0), (0, -.02, .02), (0, .0, .035)], .008, 4, 2), 'gold', 'metal')
        with g.at((0, -.1, .02), (0, 0, 74)):
            g.add(lathe([(0, -.06), (.035, -.06), (.06, -.03), (.075, .05), (.068, .05), (.05, -.02), (0, -.04)], 10), c, 'satin'); g.add(tube([(.06, .03, 0), (.11, .02, 0), (.1, -.025, 0), (.055, -.03, 0)], .011, 5, 2), c, 'satin')


def maybe(g):
    CX, CZ = .1, .1; T = 2.4
    def panel(x0, x1, y0, y1, z0, z1, c='mint', b=.05): g.add(box(x1 - x0, y1 - y0, z1 - z0, b, .4), c, 'satin', ((x0 + x1) / 2, y0, (z0 + z1) / 2))
    def carcass(y0, y1):      # an L of fridge: back wall, left wall, white liner with ribs
        panel(-1.46, 1.12, y0, y1, -1.46, -1.27); panel(-1.46, -1.27, y0, y1, -1.44, .34)
        g.add(box(2.28, y1 - y0 - .1, .03, .01, .4), 'white', 'satin', (-.13, y0 + .05, -1.262)); g.add(box(.03, y1 - y0 - .1, 1.5, .01, .4), 'white', 'satin', (-1.262, y0 + .05, -.49))
        for k in range(3): y = y0 + .2 + k * (y1 - y0 - .3) / 2.4; g.add(box(2.2, .03, .05, .012, .6), 'ice', 'satin', (-.13, y, -1.23)); g.add(box(.05, .03, 1.45, .012, .6), 'ice', 'satin', (-1.23, y, -.5))
        g.add(box(.05, y1 - y0 - .04, .05, .015), 'silver', 'metal', (1.1, y0 + .02, -1.25)); g.add(box(.05, y1 - y0 - .04, .05, .015), 'silver', 'metal', (-1.25, y0 + .02, .32))
    with g.phase(0):
        g.add(box(2.96, .1, 2.96, .04, .5), 'night', 'satin'); lino(g, 2.8, 10, '2f5f66', '24474f', .1025)
        for a in (0, 90): 
            with g.at(rot=(0, a, 0)): g.add(tube([(-1.44, .1, 1.46), (1.44, .1, 1.46)], .03, 7, 0), 'gold', 'metal')
        carcass(.1, 1.24)
        # dais with a brass lip, and the drip bowl of dry ice
        g.add(lathe([(0, .1), (.98, .1), (.98, .16), (.94, .19), (.8, .19), (.8, .25), (.77, .27), (0, .27)], 36), 'plum', 'satin', (CX, 0, CZ)); g.add(hoop(.985, .022, 40, 4), 'gold', 'metal', (CX, .165, CZ)); g.add(hoop(.8, .018, 36, 4), 'gold', 'metal', (CX, .262, CZ))
        for i in range(16): g.add(ball(.022, seg=6, rows=4), mat='glow_cream', pos=(CX + .89 * sc(i * 22.5)[0], .2, CZ + .89 * sc(i * 22.5)[1]))
        g.add(lathe([(.2, .27), (.3, .3), (.41, .4), (.45, .42), (.43, .43), (.37, .4), (.2, .33), (0, .32)], 24), 'copper', 'metal', (CX, 0, CZ))
        for x, z, r in ((.2, .06, 20), (-.16, .16, 50), (.03, .24, 70), (-.2, -.1, 10), (.12, -.2, 35)): g.add(box(.1, .1, .1, .02, (1, 1, 1)), 'ice', 'satin', (CX + x, .335, CZ + z), (18, r, 12))
        # compressor tower, far right corner
        with g.at((1.27, .1, -1.0)):
            g.add(lathe([(0, 0), (.15, 0), (.17, .03), (.17, .2), (.13, .3), (.05, .34), (0, .34)], 18), 'ink', 'satin'); g.add(tube([(0, .33, 0), (0, .5, .0), (-.02, .7, -.1), (-.1, .9, -.2)], .025, 7, 4), 'copper', 'metal')
            t = np.linspace(0, 5 * 2 * PI, 60); g.add(tube([(.1 * math.sin(q), .36 + .012 * q, .1 * math.cos(q)) for q in t], .018, 5, 0), 'copper', 'metal')
            g.add(lathe([(0, 0), (.1, 0), (.11, .02), (.11, .46), (.08, .54), (.03, .57), (.03, .63), (0, .63)], 14), 'tomato', 'satin', (-.02, 0, .36)); g.gauge(.05, (-.02, .6, .4), (0, 45, 0), 30)
    with g.phase(1):
        carcass(1.24, T)
        for x in (-.8, .3): g.tape((x, 1.24, -1.24), (90, 0, 0), .34, .1)
        g.tape((-1.24, 1.24, -.3), (90, 90, 0), .34, .1)
        # roof, only over the back, with a rounded cornice
        g.add(box(2.66, .14, .62, .05, .4), 'mint', 'satin', (-.15, T, -1.16)); g.add(box(.5, .14, 1.8, .05, .4), 'mint', 'satin', (-1.22, T, -.52)); g.add(box(2.66, .03, .03, .01, .6), 'silver', 'metal', (-.15, T + .055, -.845)); g.add(box(.03, .03, 1.2, .01, .6), 'silver', 'metal', (-.965, T + .055, -.22))
        # crane arms to the middle
        C = np.array([CX, 2.56, CZ])
        for p in ((.55, T + .14, -1.05), (-1.12, T + .14, .02)):
            q = np.array(p); g.add(box(.3, .06, .3, .02), 'gold', 'metal', p); m_ = (q + C) / 2; g.add(bar(smooth([q + [0, .04, 0], q + [0, .2, 0], m_ + [0, .28, 0], C + [0, .14, 0]], 4), .1, .08, .015, up=(0, 0, 1) if p[0] < 0 else (1, 0, 0)), 'gold', 'metal')
        g.add(lathe([(0, -.08), (.2, -.08), (.22, -.06), (.22, 0), (.16, .02), (.16, .18), (.18, .2), (.08, .25), (.045, .3), (0, .3)], 20), 'gold', 'metal', tuple(C)); g.add(torus(.055, .016, 10, 5), 'tomato', 'satin', tuple(C + [0, .33, 0]), (0, 45, 0))
        # the stem, with beads between tiers
        g.add(lathe([(0, .95), (.05, .95), (.05, 1.18), (.085, 1.22), (.05, 1.26), (.05, 1.58), (.09, 1.63), (.05, 1.68), (.05, 1.98), (.1, 2.04), (.05, 2.1), (.05, 2.5)], 12), 'gold', 'metal', (CX, 0, CZ))
        # door, swung wide, full of breakfast
        with g.at((-1.37, .16, .38), (0, 5, 0)):
            g.add(box(.14, T - .2, 1.04, .05, .4), 'mint', 'satin', (0, 0, .52)); g.add(box(.05, T - .3, .92, .02, .4), 'white', 'satin', (.075, .05, .52))
            for y in (.28, .85, 1.42): g.add(box(.17, .03, .86, .01), 'ice', 'satin', (.16, y, .52)); g.add(box(.02, .1, .86, .008), 'ice', 'satin', (.24, y, .52)); [g.add(box(.17, .1, .02, .008), 'ice', 'satin', (.16, y, .52 + q * .43)) for q in (-1, 1)]
            for i in range(6): egg(g, (.165, 1.45, .2 + .125 * i), 'cream' if i % 2 else 'e2b48c')
            bottle(g, (.165, .88, .2), 'white', 'tomato', .34, .06); bottle(g, (.165, .88, .36), 'white', 'teal', .34, .06); bottle(g, (.165, .88, .53), 'tomato', 'white', .28); bottle(g, (.165, .88, .66), 'mustard', 'tomato', .24); g.add(box(.1, .16, .12, .02), 'teal', 'satin', (.165, .88, .82))
            g.server(.6, .12, .14, (.17, .31, .5), (0, 90, 0), 'ink', 'mmut'); bottle(g, (.165, .31, .88), 'leaf', 'cream', .3)
        # tier plates share one recipe
        def plate(R_, n, L, c='gold', hb=.05):
            g.add(lathe([(0, -.0), (R_ - .02, 0), (R_, .012), (R_, hb - .012), (R_ - .02, hb), (R_ - .05, hb), (R_ - .06, hb - .012), (0, hb - .012)], 32), c, 'metal')
            for i in range(n): p = polar(R_ - .035, i * 360 / n + 9); g.add(ball(.017, .012, .017, 6, 3), 'silver', 'metal', (p[0], hb, p[2]))
            for i in range(4):   # hanging rods with feet
                p = polar(R_ * .62, 45 + i * 90); g.add(rod((p[0], 0, p[2]), (p[0], -L, p[2]), .018, 6), 'silver', 'metal'); g.add(cyl(.032, .03, .008, 8), 'gold', 'metal', (p[0], -L - .01, p[2]))
        def can(x, z, r, h, c='silver', top='gold'): g.add(cyl(r, h, .012, 9), c, 'metal', (x, .035, z)); g.add(cyl(r * .55, .025, .006, 7), top, 'metal', (x, .035 + h, z))
        with g.node('ring_0', (CX, 2.3, CZ)):
            plate(.66, 18, .2)
            for i in range(6): p = polar(.46, i * 60 + 15); can(p[0], p[2], .07, .1 if i % 2 else .15, 'silver' if i % 2 else 'copper')
            for i in range(8): teacup(g, polar(.62, i * 45, -.05), i * 45, ['cream', 'tomato', 'teal', 'mustard'][i % 4], 1.25)
            for i in range(6): a = i * 60 + 45; g.add(tube([polar(.46, a - 30, .14), polar(.42, a - 18, .22), polar(.34, a, .2), polar(.27, a + 4, .04)], .014, 5, 2), 'copper', 'metal')
        with g.node('ring_1', (CX, 1.82, CZ)):
            plate(.54, 16, .18, 'copper')
            for i in range(10):      # coax loops
                a = i * 36; g.add(tube([polar(.48, a - 9, 0), polar(.51, a - 9, -.15), polar(.52, a, -.22), polar(.51, a + 9, -.15), polar(.48, a + 9, 0)], .017, 5, 2), 'gold', 'metal')
            for i in range(5): p = polar(.38, i * 72 + 45); can(p[0], p[2], .055, .1, 'silver'); g.led((p[0], .16, p[2]), ['mint', 'mustard'][i % 2], .026, (-90, 0, 0))
            g.add(hoop(.27, .02, 24, 5), 'silver', 'metal', (0, .06, 0))
    with g.phase(2):
        with g.node('ring_2', (CX, 1.4, CZ)):
            plate(.43, 14, .16)
            for i in range(12):      # the good teaspoons
                a = i * 30
                with g.at(polar(.395, a, 0), (0, a, 0)): g.add(tube([(0, .0, 0), (0, -.08, .005), (0, -.15, .01)], [.007, .009, .011], 5, 1), 'silver', 'metal'); g.add(ball(.036, .052, .016, 9, 5), 'silver', 'metal', (0, -.19, .012), (-12, 0, 0))
            for i in range(4): p = polar(.3, i * 90); can(p[0], p[2], .05, .09, 'copper', 'silver')
            t = np.linspace(0, 3 * 2 * PI, 40); g.add(tube([(.16 * math.sin(q), .05 + .008 * q, .16 * math.cos(q)) for q in t], .014, 5, 0), 'copper', 'metal')
        with g.node('ring_3', (CX, 1.05, CZ)):
            plate(.33, 12, .1, 'copper')
            for i in range(8):       # crystal drops
                p = polar(.3, i * 45 + 22.5); g.add(rod((p[0], 0, p[2]), (p[0], -.07, p[2]), .005, 4), 'gold', 'metal'); g.add(lathe([(0, -.12), (.04, -.02), (0, .045)], 6), mat='glow_mint', pos=(p[0], -.11, p[2]), ang=20)
            for i in range(3): p = polar(.2, i * 120 + 45); can(p[0], p[2], .045, .08, 'silver')
        # coax from the crane to the far wall, pump lines
        for i, (x, c) in enumerate(((-.7, 'copper'), (-.5, 'silver'), (-.3, 'copper'), (.75, 'silver'))): g.add(tube([(x, 1.5 + .1 * i, -1.22), (x, 1.62 + .1 * i, -1.05), (x * .6, 2.35, -.7), (CX + .08 * (i - 1.5), 2.6, CZ - .15)], .02, 6, 3), c, 'metal')
        for x, y in ((-.7, 1.5), (-.5, 1.6), (-.3, 1.7), (.75, 1.8)): g.add(cyl(.045, .03, .008, 10), 'gold', 'metal', (x, y, -1.245), (90, 0, 0))
        # curtain rail on two poles
        RR = 1.24; g.add(hoop(RR, .024, 40, 6, 274, 88), 'gold', 'metal', (CX, 2.27, CZ))
        for a in (88, 2): p = polar(RR, a); g.add(rod((CX + p[0], .1, CZ + p[2]), (CX + p[0], 2.3, CZ + p[2]), .024, 7), 'gold', 'metal'); g.add(ball(.05, seg=10, rows=6), 'gold', 'metal', (CX + p[0], 2.34, CZ + p[2])); g.add(cyl(.08, .03, .01, 12), 'gold', 'metal', (CX + p[0], .1, CZ + p[2]))
        # interior light and leftovers on the ribs
        g.add(ball(.07, .09, .07, 10, 6), mat='glow_cream', pos=(-1.1, 2.28, -1.08))
        with g.at((-1.0, .72, -1.12), (0, 30, 0)): g.add(ext([(-.16, 0), (.16, 0), (.16, .14)], .16, .008), 'mustard', 'satin')
        g.add(box(.5, .02, .24, .006), 'ice', 'satin', (-1.0, .7, -1.12)); g.add(box(.5, .02, .24, .006), 'ice', 'satin', (-1.0, 1.55, -1.12)); g.add(lathe([(0, 0), (.09, 0), (.1, .02), (.1, .16), (.08, .18), (0, .18)], 12), 'leaf', 'satin', (-1.08, 1.57, -1.1)); g.add(cyl(.085, .03, .008, 12), 'tomato', 'satin', (-1.08, 1.75, -1.1)); g.add(ball(.07, .065, .07, 10, 6), 'tomato', 'satin', (-.87, 1.63, -1.1))
    with g.phase(3):
        with g.node('core', (CX, .68, CZ), (0, 18, 0)):       # the die that decides
            ph = (1 + 5 ** .5) / 2; P = np.array([(a, b * ph, 0) for a in (-1, 1) for b in (-1, 1)] + [(0, a, b * ph) for a in (-1, 1) for b in (-1, 1)] + [(b * ph, 0, a) for a in (-1, 1) for b in (-1, 1)]); P = P / np.linalg.norm(P[0]) * .22
            from scipy.spatial import ConvexHull
            F = [tuple(s) if np.cross(P[s[1]] - P[s[0]], P[s[2]] - P[s[0]]) @ P[s].mean(0) > 0 else tuple(s[::-1]) for s in ConvexHull(P).simplices]
            mk = lambda f, k, o: [P[list(f)].mean(0) * o + (P[q] - P[list(f)].mean(0)) * k for q in f]
            g.add(M(P * .985, F), mat='glow_mustard', ang=5); V = [v for f in F for v in mk(f, .88, 1.03)]; g.add(M(V, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(20)]), mat='glow_mint', ang=5)
            for i, f in enumerate(F):
                c = P[list(f)].mean(0); n = c / np.linalg.norm(c)
                if n[1] > -.1: g.add(text('?', .1, .22, 0), 'ink', 'satin', rot=(-math.degrees(math.asin(n[1])), math.degrees(math.atan2(n[0], n[2])), 0), pos=tuple(c * 1.035))
        for i in range(8):     # whisk cage round it
            a = i * 45; g.add(tube([polar(.04, a, .98)] + [polar(.3 * math.sin(t) ** .8, a, .68 + .29 * math.cos(t)) for t in np.linspace(.35, PI - .02, 9)], .009, 4, 0), 'gold', 'metal', (CX, 0, CZ))
        # curtain: heavy velvet, pulled round the shy side
        a0, a1, W = 89, 184, 12; nu, nv = 60, 3
        def cur(u, v):
            u = ((u + 1) / 2); y = (v + 1) / 2; w = u + .012 * math.sin(u * 30); a = a0 + (a1 - a0) * w; r = 1.24 + (.075 - .035 * y) * math.sin(u * 2 * PI * W) + .02 * (1 - y) * math.sin(u * 17); p = polar(r, a); return CX + p[0], .16 + 2.06 * y + .015 * math.sin(u * 2 * PI * W) * (1 - y), CZ + p[2]
        m = sheet(1, 1, nu, nv, cur); half = len(m.V) // 2; m.C = np.array([mix('8c2a20', 'tomato', .5 + .5 * math.sin((i % half) % (nu + 1) / nu * 2 * PI * W + (0 if i < half else PI))) for i in range(len(m.V))]); g.add(m, mat='matte', ang=80, jit=0)
        o = np.array([CX, 0, CZ]); g.add(tube([(np.array(cur(u, -.93)) - o) * [1.012, 1, 1.012] + o for u in np.linspace(-1, 1, nu + 1)], .02, 4, 0), 'gold', 'satin')
        for i in range(W + 1): a = a0 + (a1 - a0) * i / W; p = polar(1.24, a); g.add(torus(.035, .008, 7, 3), 'gold', 'metal', (CX + p[0], 2.255, CZ + p[2]), (0, a + 90, 0))
        # the sign: eye above, order below, bulbs round the edge
        with g.at((-.86, T + .02, -.86), (0, 45, 0)):
            for x in (-.5, .5): g.add(rod((x, -.1, -.03), (x, .3, -.03), .025, 6), 'silver', 'metal')
            n = 40; O = [(.86 * abs(math.cos(t)) ** .55 * np.sign(math.cos(t)), .44 + .42 * abs(math.sin(t)) ** .75 * np.sign(math.sin(t))) for t in np.linspace(0, 2 * PI, n + 1)[:-1]]
            g.add(ext(O, .08, .02), 'tomato', 'satin'); g.add(ext([(x * .93, .44 + (y - .44) * .87) for x, y in O], .02, .006), 'night', 'satin', (0, 0, .042))
            for i in range(0, n, 2): g.add(ball(.027, seg=6, rows=4), mat='glow_mustard' if i % 4 else 'glow_cream', pos=(O[i][0] * .965, .44 + (O[i][1] - .44) * .935, .05))
            g.text('DO NOT LOOK', (0, .235, .057), .135, 'cream', w=.21, wob=.02, mat='satin')
            for i in range(5): a = math.radians(-40 + 20 * i); g.add(rod((.27 * math.sin(a), .56 + .13 * math.cos(a), .055), (.37 * math.sin(a), .56 + .215 * math.cos(a), .06), .013, 5), 'cream', 'satin')
            with g.node('eye', (0, .55, .06)):
                al = [(.3 * math.cos(t), .15 * math.sin(t) * (1 - .35 * abs(math.cos(t)) ** 3)) for t in np.linspace(0, 2 * PI, 33)[:-1]]
                g.add(ext([(x * 1.1, y * 1.16) for x, y in al], .03, .008), 'ink', 'satin', (0, 0, .0)); g.add(ext(al, .03, .01), 'white', 'satin', (0, 0, .012)); g.add(cyl(.115, .02, .006, 22), 'teal', 'satin', (0, 0, .02), (90, 0, 0)); g.add(cyl(.088, .012, .004, 20), mat='glow_mint', pos=(0, 0, .034), rot=(90, 0, 0)); g.add(cyl(.055, .012, .004, 16), 'ink', 'satin', (0, 0, .041), (90, 0, 0)); g.add(ball(.022, .022, .008, 7, 4), 'white', 'satin', (.035, .035, .054))
        # is there a cat in the box
        with g.at((-.72, .1, 1.05), (0, 38, 0)):
            for a in range(4):
                with g.at(rot=(0, 90 * a, 0)): g.add(box(.46, .34, .02, .004), 'card', 'matte', (0, 0, .23)); 
            g.add(box(.44, .02, .44, .004), 'woodd', pos=(0, .24, 0))
            for a, t in ((90, 60), (180, 26), (270, 40)):
                with g.at((0, .335, 0), (0, a, 0)): g.add(sheet(1, 1, 2, 1, lambda u, v: (u * .23, -.12 * (v + 1) * math.sin(math.radians(t)) * .8, .23 + .085 * (v + 1) * math.cos(math.radians(t)))), 'woodl')
            g.text('CAT?', (0, .17, .244), .15, 'ink', w=.2)
            with g.at((0, .28, .02), (0, 10, 0)):
                k = 'e0963f'; g.add(blob([('s', (0, .06, 0), (.13, .11, .11), k), ('c', (-.08, .13, 0), (-.1, .2, 0), .04, .014, k), ('c', (.08, .13, 0), (.1, .2, 0), .04, .014, k)], .015, .03), mat='satin', ang=80)
                for x in (-.05, .05): g.add(ball(.024, .026, .012, 8, 5), 'white', 'satin', (x, .085, .098)); g.add(ball(.009, .022, .01, 6, 4), 'ink', 'satin', (x, .085, .107))
            g.add(tube([(.12, .28, -.12), (.2, .5, -.16), (.14, .64, -.14), (.2, .74, -.12)], [.03, .032, .03, .018], 7, 4), 'e0963f', 'satin')
        # the answer dial
        with g.at((1.17, .1, 1.17), (0, 45, 0)):
            g.add(lathe([(0, 0), (.17, 0), (.17, .03), (.05, .07), (.04, .5), (0, .5)], 14), 'gold', 'metal')
            with g.at((0, .66, .0), (-22, 0, 0)):
                g.add(cyl(.25, .07, .02, 26), 'gold', 'metal', (0, 0, -.04), (90, 0, 0)); g.add(cyl(.215, .01, .003, 26), 'white', 'satin', (0, 0, .03), (90, 0, 0))
                for a, b, c in ((-100, -36, 'tomato'), (-34, 34, 'mustard'), (36, 100, 'teal')): g.add(sheet(1, 1, 6, 1, lambda u, v: ((.165 + .04 * v) * math.sin(math.radians((a + b) / 2 + (b - a) / 2 * u)), (.165 + .04 * v) * math.cos(math.radians((a + b) / 2 + (b - a) / 2 * u)), 0), two=False), c, 'satin', (0, 0, .044))
                g.text('MAYBE', (0, -.1, .045), .07, 'ink', w=.22, mat='satin'); g.add(ext([(-.018, -.03), (.018, -.03), (0, .15)], .012, .003), 'ink', 'satin', (0, 0, .055), (0, 0, 7)); g.add(cyl(.03, .02, .006, 10), 'gold', 'metal', (0, 0, .045), (90, 0, 0))
    g.plug((.7, .3, -1.44), (0, 180, 0)); g.empty('smoke', (CX, 2.6, CZ))


# =====================================================================================
def bake_tray(g, s=1, cells=True):
    """baking tray gone solar: .6 x .45, rim .04, origin under its middle. One material."""
    def ring(w, h, r, y): return [(sx * (w - r) + r * math.cos(a), y, sz * (h - r) + r * math.sin(a)) for sx, sz, b in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians([b, b + 45, b + 90])]
    R_ = [ring(.255, .18, .04, 0), ring(.28, .205, .05, .034), ring(.3, .225, .055, .034), ring(.3, .225, .055, .042), ring(.272, .197, .045, .042), ring(.255, .18, .04, .008)]
    V = [p for r in R_ for p in r]; n = 12; F = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(5) for i in range(n)] + [tuple(range(n)), tuple(range(5 * n, 6 * n))[::-1]]
    g.add(M(V, F), 'd5dade', 'metal', sc=s, ang=40)
    if not cells: return
    Q = lambda x0, x1, z0, z1, y: M([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], [(0, 1, 2, 3)])
    for i in range(3):
        for j in range(2):
            x, z = -.163 + .163 * i, -.084 + .168 * j; g.add(Q(x - .075, x + .075, z - .078, z + .078, .014), ['24517e', '1d4069'][(i + j) % 2], 'metal', sc=s, ao=.4)
            for q in (-.03, .03): g.add(Q(x + q - .004, x + q + .004, z - .078, z + .078, .0165), 'ice', 'metal', sc=s, ao=.3)
        g.add(Q(-.163 + .163 * i - .075, -.163 + .163 * i + .075, -.004, .004, .0165), 'gold', 'metal', sc=s, ao=.3)


def tray(g): bake_tray(g); g.empties.update(plug=np.zeros(3), smoke=np.zeros(3)); g.add(M([(0, .001, 0), (.0001, .001, 0), (0, .001, .0001)], [(0, 1, 2)]), 'silver', 'metal') if 0 else None


def flinger(g):
    AY, A, YAW = 2.1, 54.5, 20
    with g.phase(0):
        g.add(box(2.96, .1, 2.96, .04, .24), 'plum')
        for r, c, y in ((1.42, 'cream', .104), (1.3, 'tomato', .107), (1.08, 'cream', .11), (.86, 'tomato', .113)): g.add(M([(0, y, 0)] + [polar(r, i * 9, y) for i in range(40)], [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)]), c, 'matte')
        for x in (-1, 1):
            for z in (-1, 1): g.add(box(.2, .15, .2, .03), 'mustard', 'satin', (x * 1.38, 0, z * 1.38)); g.add(cyl(.05, .03, .01, 8), 'ink', 'satin', (x * 1.38, .15, z * 1.38))
        with g.at((0, .11, 0), (0, YAW, 0)):
            # chopping-board chassis on stacked tins
            for i, x in enumerate((-.52, -.26, 0, .26, .52)): g.add(box(.255, .12, 2.56 - .08 * (i % 2), .02, (1, 1, 6)), ['wood', 'woodl', 'c89a64', 'woodl', 'wood'][i], 'satin', (x, .1, .0))
            for z in (-1.05, -.4, .4, 1.05): g.add(box(1.42, .1, .16, .02, (4, 1, 1)), 'woodd', 'satin', (0, 0, z)); [g.add(cyl(.03, .02, .006, 7), 'silver', 'metal', (x, .22, z)) for x in (-.6, .6)]
            for x in (-.42, .42): g.add(bar([(x, .235, -1.2), (x, .235, 1.2)], .05, .04, .01), 'silver', 'metal')
            g.add(torus(.05, .014, 10, 5), 'silver', 'metal', (0, .25, -1.27), (0, 0, 0))
        # the motor: a stand mixer
        with g.at((1.06, .11, -.9), (0, 24, 0), 1.15):
            g.add(box(.36, .07, .62, .03), 'mint', 'satin', (0, 0, .02)); g.add(box(.2, .5, .2, .06), 'mint', 'satin', (0, .05, -.18)); g.add(blob([('c', (0, .62, -.22), (0, .62, .2), .13, .115, 'mint'), ('s', (0, .56, -.18), (.11, .12, .11), 'mint')], .03, .045), mat='satin', ang=80)
            g.add(cyl(.05, .04, .01, 12), 'gold', 'metal', (0, .62, .3), (90, 0, 0)); g.add(cyl(.045, .05, .01, 10), 'silver', 'metal', (0, .46, .17)); g.add(cyl(.04, .03, .008, 10), 'tomato', 'satin', (.13, .62, -.06), (0, 0, -90)); g.add(tube([(-.128, .62, -.2), (-.122, .625, .16)], .012, 5, 0), 'gold', 'metal')
            g.add(lathe([(0, .07), (.09, .07), (.13, .12), (.165, .26), (.175, .265), (.16, .27), (.125, .14), (0, .11)], 20), 'silver', 'metal', (0, 0, .17))
            with g.node('spinY_whisk', (0, .46, .17)):
                g.add(rod((0, 0, 0), (0, -.08, 0), .014, 6), 'silver', 'metal')
                for i in range(4): a = i * 45; g.add(tube([(.012 * sc(a)[0], -.06, .012 * sc(a)[1])] + [(.085 * math.sin(t) * sc(a)[0], -.19 - .1 * math.cos(t) * -1 if 0 else -.2 + .11 * math.cos(t), .085 * math.sin(t) * sc(a)[1]) for t in np.linspace(.5, 2 * PI - .5, 9)] + [(-.012 * sc(a)[0], -.06, -.012 * sc(a)[1])], .006, 4, 0), 'gold', 'metal')
        g.wire([(1.0, .2, -.75), (.8, .15, -.55), (.5, .28, -.5)], 'ink', .02, 6)
        g.wire([(1.0, .13, -1.2), (.7, .13, -1.38), (.3, .16, -1.42)], 'ink', .02, 6)
    with g.phase(1):
        with g.at((0, .11, 0), (0, YAW, 0)):
            top = AY - .11
            for sx in (-1, 1):
                X = sx * .62
                for sz in (-1, 1):      # two step ladders, back to back
                    a, b = np.array([0, .22, sz * .8]), np.array([0, top + .02, sz * .1])
                    for q in (-.15, .15): g.add(bar([a + [X + q, 0, 0], b + [X + q * .8, 0, 0]], .06, .085, .014), 'mustard', 'satin', ao=.55); g.add(box(.075, .06, .1, .015), 'ink', 'matte', tuple(a + [X + q, -.01, 0]))
                    for i in range(6): t = (i + .7) / 6.6; p = a + (b - a) * t; g.add(box(.3 - .05 * t, .034, .16, .008, (1, 1, 1)), 'cream', 'satin', (X, p[1], p[2] - sz * .01))
                g.add(rod((X, .9, -.53), (X, .9, .53), .018, 6), 'silver', 'metal')
                g.add(box(.42, .12, .36, .03), 'tomato', 'satin', (X, top - .01, 0))
                g.add(cyl(.13, .09, .02, 16), 'silver', 'metal', (sx * .83, top + .04, 0), (0, 0, -90 * sx)); g.add(cyl(.05, .12, .012, 6), 'gold', 'metal', (sx * .83, top + .04, 0), (0, 0, -90 * sx))
            for sz in (-1, 1):
                if sz < 0: continue
                z = lambda y: sz * (.8 - .7 * (y - .22) / (top - .2))
                for u, v in ((.45, 1.1), (1.1, .45)): g.add(rod((-.47, u, z(u)), (.47, v, z(v)), .018, 6), 'silver', 'metal')
            # axle: the good rolling pin
            g.add(lathe([(0, -.46), (.075, -.46), (.09, -.44), (.09, .44), (.075, .46), (0, .46)], 16), 'woodl', 'satin', (0, top, 0), (0, 0, 90)); 
            with g.at((.62, .7, .8 - .7 * (.7 - .22) / (top - .2) + .1), (-21, 0, -3)):
                g.add(box(.44, .27, .02, .006), 'tomato', 'satin'); g.text('MAX 1', (0, .185, .012), .105, 'cream', w=.22, mat='satin'); g.text('RACCOON', (0, .075, .012), .072, 'cream', w=.22, mat='satin')
    with g.phase(2):
        with g.node('aim', (0, 0, 0), (0, YAW, 0)):
            with g.node('arm', (0, AY, 0)):
                with g.at(rot=(A, 0, 0)):
                    # the beam: a wooden spoon handle for a very large soup
                    g.add(bar([(0, 0, z) for z in np.linspace(-.86, 1.5, 9)], .17, .19, .035).d(lambda x, y, z: (x * (1.12 - .22 * (z + .86) / 2.36), y * (1.12 - .25 * (z + .86) / 2.36), z)), 'c78c52', 'satin')
                    g.add(cyl(.15, .24, .02, 16), 'silver', 'metal', (-.12, 0, 0), (0, 0, -90))
                    for z, c in ((.42, 'silver'), (.5, 'silver'), (1.05, 'tomato'), (-.4, 'silver')): g.add(bar([(0, 0, z), (0, 0, z + .07)], .19, .2, .02), c, 'satin')
                    for i in range(7): z = 1.3 + .028 * i; g.add(bar([(0, 0, z), (0, 0, z + .022)], .165, .175, .03), 'tan', 'matte')     # rope lashing
                    # fish slice
                    g.add(bar([(0, .06, 1.25), (0, .08, 1.5), (0, .02, 1.62), (0, .02, 1.7)], .1, .03, .01), 'silver', 'metal')
                    g.add(ext([(-.05, 0), (-.12, .06), (-.36, .12), (-.4, .2), (-.4, .72), (.4, .72), (.4, .2), (.36, .12), (.12, .06), (.05, 0)], .025, .008), 'steel', 'metal', (0, .02, 1.6), (90, 0, 0))
                    g.add(bar([(-.4, .06, 2.31), (.4, .06, 2.31)], .09, .025, .008, up=(0, 1, 0)), 'tomato', 'satin'); [g.add(bar([(s_ * .4, .05, 1.85), (s_ * .4, .05, 2.3)], .07, .02, .006, up=(0, 1, 0)), 'steel', 'metal') for s_ in (-1, 1)]
                    for s_ in (-1, 1): g.add(rod((s_ * .06, .03, 1.35), (s_ * .34, .02, 1.78), .014, 5), 'silver', 'metal')
                    with g.node('tray', (0, .04, 2.0)): bake_tray(g, 1.25)
                    # counterweight: everything, and
                    with g.at((0, 0, -.86), (-A, 0, 0)):
                        g.add(rod((-.3, 0, 0), (.3, 0, 0), .04, 8), 'silver', 'metal')
                        def rr(w, d, y, r=.08): return [(sx * (w - r) + r * math.cos(q), y, sz * (d - r) + r * math.sin(q)) for sx, sz, b in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians([b, b + 45, b + 90])]
                        L = [rr(.3, .2, -.12), rr(.34, .25, -.08), rr(.36, .27, .2), rr(.43, .34, .2), rr(.44, .35, .215), rr(.43, .34, .24), rr(.35, .26, .24), rr(.33, .24, .12)]; n = 12
                        g.add(M([p for r in L for p in r], [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(len(L) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(L) - 1) * n, len(L) * n))[::-1]]), 'white', 'satin', ang=50)
                        g.add(tube([(0, -.12, 0), (0, -.2, 0), (.0, -.26, .05), (0, -.24, .13), (0, -.17, .15)], .03, 7, 3), 'silver', 'metal')
                        tap(g, (0, .24, -.29), 0, 1.15, 'teal')
                        # washing up, cast iron
                        with g.at((-.17, .2, .06), (20, 0, 24)): g.add(lathe([(0, 0), (.13, 0), (.16, .05), (.165, .05), (.15, .03), (.12, .015), (0, .015)], 18), 'ink', 'satin'); g.add(bar([(-.14, .035, 0), (-.36, .07, 0)], .045, .02, .006, up=(0, 0, 1)), 'ink', 'satin')
                        g.add(blob([('s', (0, 0, 0), .12, 'ink')], .01, .04), mat='satin', pos=(.17, .25, .07), ang=80); g.add(tube([(.11, .33, .07), (.1, .44, .07), (.17, .48, .07), (.24, .44, .07), (.23, .33, .07)], .022, 7, 3), 'ink', 'satin'); g.text('LOTS', (.17, .27, .192), .07, 'cream', w=.22, mat='satin')
                        g.add(cyl(.12, .015, .005, 16), 'teal', 'satin', (.0, .24, .02), (62, 20, 0)); g.add(cyl(.12, .015, .005, 16), 'mustard', 'satin', (.02, .25, -.04), (66, 10, 0)); g.add(cyl(.12, .015, .005, 16), 'cream', 'satin', (.02, .25, -.1), (70, 14, 0))
                        for i in range(9): g.add(ball(g.u(.025, .045), seg=7, rows=5), 'ice', 'satin', (g.u(.3), .235, g.u(.2)))
        # latch: a clothes peg of consequence
        with g.at((0, .33, 0), (0, YAW, 0)):
            with g.at((0, 0, 1.08)):
                for s_ in (-1, 1): g.add(ext([(-.05, 0), (.05, 0), (.06, .3), (.03, .5), (-.02, .5), (-.05, .3)], .09, .015), 'woodl', 'satin', (s_ * .5, 0, 0), (0, 90, 0))
                g.add(rod((-.56, .2, 0), (.56, .2, 0), .03, 8), 'silver', 'metal')
                for i in range(7): g.add(torus(.045, .012, 8, 4), 'copper', 'metal', (-.09 + .03 * i, .2, 0), (0, 90, 0))
            with g.at((0, .0, -1.0)):
                for s_ in (-1, 1): g.add(ext([(-.14, 0), (.14, 0), (.05, .26), (-.05, .26)], .06, .012), 'woodd', 'satin', (s_ * .42, 0, 0), (0, 90, 0))
                g.add(rod((-.56, .2, 0), (.6, .2, 0), .03, 8), 'silver', 'metal'); g.add(lathe([(.1, -.36), (.1, .36)], 14), 'tan', 'matte', (0, .2, 0), (0, 0, 90))
                for i in range(12): g.add(torus(.102, .026, 14, 5), 'tan', 'matte', (-.32 + .058 * i, .2, 0), (0, 90, 0))
                g.add(cyl(.17, .04, .012, 14), 'tomato', 'satin', (.52, .2, 0), (0, 0, -90)); [g.add(box(.045, .06, .05, .008, (1, 1, 1), cen=True), 'tomato', 'satin', (.54, .2 + .185 * math.cos(q * PI / 6), .185 * math.sin(q * PI / 6)), (math.degrees(q * PI / 6), 0, 0)) for q in range(12)]
                g.add(tube([(.6, .2, 0), (.62, .2, 0), (.62, .4, .12), (.74, .4, .12)], .022, 6, 0), 'silver', 'metal')
            for s_ in (-1, 1): g.add(tube([(s_ * .5, .1, 1.08), (s_ * .54, -.02, .7), (s_ * .54, -.04, .1), (s_ * .56, -.02, -.3)], .02, 6, 3), 'tan')
    with g.phase(3):
        with g.node('stack', (-.96, .11, .98), (0, 24, 0)):
            g.add(box(.86, .07, .66, .015), 'woodd', 'satin'); y = .07
            for i in range(21):
                with g.at((g.u(.018), y, g.u(.018)), (g.u(1), g.u(5), g.u(1))): bake_tray(g, 1.25) if i == 20 else g.add(box(.75, .036, .56, .03, (1, 1, 1)).d(lambda x, yy, z: (x * (.9 + 2.8 * yy), yy, z * (.88 + 3.3 * yy))), ['d5dade', 'c3cacf', '9fb0bd'][i % 3], 'metal')
                y += .046
        # GO lights on the mixer side
        with g.at((1.26, .1, .22), (0, 45, 0)):
            g.add(cyl(.13, .05, .015, 14), 'ink', 'satin'); g.add(rod((0, .04, 0), (0, 1.2, 0), .024, 7), 'silver', 'metal'); g.add(box(.24, .66, .16, .05), 'ink', 'satin', (0, 1.0, 0))
            for i, c in enumerate(('mint', 'mustard', 'tomato')): g.add(cyl(.082, .03, .01, 14), 'steel', 'metal', (0, 1.13 + .2 * i, .07), (90, 0, 0)); g.add(ball(.068, .068, .03, 12, 6), mat='glow_' + c, pos=(0, 1.13 + .2 * i, .1)); g.add(tube([(.082 * math.cos(t), 1.13 + .2 * i + .082 * math.sin(t), .13) for t in np.linspace(.2, PI - .2, 7)], .014, 4, 0), 'ink', 'satin')
            g.add(box(.3, .16, .02, .008), 'cream', 'satin', (0, .72, .03)); g.text('ISH', (0, .8, .045), .1, 'ink', w=.22, mat='satin')
        # windsock, with a history as a sock
        with g.at((-1.28, .1, -.35)):
            g.add(cyl(.12, .05, .015, 14), 'ink', 'satin'); g.add(rod((0, .04, 0), (0, 2.75, 0), .024, 7), 'cream', 'satin'); g.add(ball(.045, seg=10, rows=6), 'gold', 'metal', (0, 2.78, 0))
            P = [np.array(q) for q in ((.02, 2.62, .02), (.2, 2.62, .06), (.42, 2.55, .12), (.58, 2.42, .16), (.7, 2.38, .3))]; rad = [.14, .13, .12, .12, .07]; S = smooth(P, 4); rs = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, 5), rad)
            for i in range(0, len(S) - 1): g.add(tube([S[i], S[i + 1]], [rs[i], rs[i + 1]], 12, 0), 'tomato' if (i // 2) % 2 == 0 else 'cream', 'matte', ang=70, jit=0)
            g.add(torus(.142, .012, 14, 5), 'silver', 'metal', (.02, 2.62, .02), (0, 75, 0))
        # sign: which way is space
        with g.at((1.12, .1, 1.12), (0, 45, 0), .95):
            g.add(rod((0, 0, 0), (0, .5, 0), .028, 7), 'woodd', 'satin'); g.add(cyl(.12, .04, .012, 12), 'ink', 'satin')
            with g.at((0, .42, .05), (-16, 0, 3)):
                g.add(ext([(-.36, -.22), (.36, -.22), (.36, .16), (.17, .16), (0, .4), (-.17, .16), (-.36, .16)], .04, .012), 'mint', 'satin'); g.text('SPACE', (0, .05, .024), .15, 'ink', w=.22, mat='satin'); g.text('PROBABLY', (0, -.11, .024), .085, 'tomato', w=.21, mat='satin')
        # a moon target nailed to a broom, for morale, and a colander crash helmet
        with g.at((-1.0, .11, -1.2), (0, 40, 0)):
            g.add(rod((0, 0, 0), (0, 1.75, 0), .022, 6), 'wood', 'satin'); g.add(cyl(.3, .04, .01, 26), 'cream', 'satin', (0, 1.75, -.02), (90, 0, 0))
            for x, y, r in ((-.1, .1, .07), (.12, -.05, .09), (-.08, -.14, .05), (.1, .15, .035)): g.add(cyl(r, .008, .003, 12), 'tan', 'satin', (x, 1.75 + y, .02), (90, 0, 0))
            for r in (.12, .22): g.add(torus(r, .009, 22, 4), 'tomato', 'satin', (0, 1.75, .026))
        for x, z in ((1.38, 1.38), (-1.38, -1.38), (1.38, -1.38), (-1.38, 1.38)): g.add(ball(.05, seg=8, rows=5), mat='glow_mustard', pos=(x, .2, z))
    g.plug((.25, .17, -1.44), (0, 180, 0)); g.empty('smoke', (0, 1.9, 0))


# =====================================================================================
def hole(g):
    C = np.array([0, 1.45, 0]); toC = lambda p: (C - p) / np.linalg.norm(C - p)
    def whisk(p, yaw, tilt, L, c):
        """containment whisk, head up"""
        with g.at(p, (0, yaw, 0)):
            g.add(cyl(.15, .06, .02, 14), 'ink', 'satin'); 
            with g.at((0, .05, 0), (tilt, 0, 0)):
                g.add(lathe([(0, 0), (.05, 0), (.045, .06), (.06, .3 * L), (.045, .46 * L), (.06, .5 * L), (0, .5 * L)], 12), c, 'satin'); g.add(cyl(.05, .05, .01, 12), 'silver', 'metal', (0, .5 * L, 0))
                for i in range(5):
                    s_, c_ = sc(i * 36); g.add(tube([(q * s_, y, q * c_) for q, y in ((.03, .52 * L), (.1, .66 * L), (.15, .82 * L), (.12, .95 * L), (0, L), (-.12, .95 * L), (-.15, .82 * L), (-.1, .66 * L), (-.03, .52 * L))], .009, 4, 2), 'silver', 'metal')
                g.add(ball(.065, seg=10, rows=7), mat='glow_mint', pos=(0, .8 * L, 0))
    with g.phase(0):
        g.add(box(2.96, .12, 2.96, .04, .5), 'woodd'); g.add(box(2.9, .05, 2.9, .03, .24), 'leaf', 'matte', (0, .1, 0))
        for i in range(60):
            x, z = g.u(1.4), g.u(1.4)
            if math.hypot(x, z) < 1.36 or (x > .85 and z > .85): continue
            if i % 4 == 0:      # daisies
                for q in range(3): g.add(box(.09, .012, .03, .004, (1, 1, 1)), 'white', 'matte', (x, .17, z), (0, q * 60, 0), ao=.3)
                g.add(ball(.02, .014, .02, 6, 3), 'mustard', 'matte', (x, .185, z), ao=.3)
            else:
                for k in range(4): a = k * 90 + g.u(30); g.add(M([(-.022, 0, 0), (.022, 0, 0), (.0, .13 + g.u(.03), .045)], [(0, 1, 2), (2, 1, 0)]), '7cc06a', 'matte', (x, .146, z), (0, a, 0), ao=.2, jit=.12)
        for x, z, r in ((1.2, 1.2, .2), (.95, 1.32, .12), (1.33, .93, .12)): g.add(cyl(r, .035, .012, 9), 'silver', 'satin', (x, .14, z), (0, r * 200, 0))
        # dog bed, dipped at the front, tartan
        n, k = 72, 12; V, Cc, F = [], [], []
        for i in range(n):
            a = 360 * i / n; f = 1 - .62 * math.exp(-(((a - 45 + 180) % 360 - 180) / 30) ** 4); s_, c_ = sc(a); puff = 1 + .035 * abs(math.sin(math.radians(a * 6)))
            for j in range(k):
                t = 2 * PI * j / k; q, y = 1.1 + .24 * math.cos(t) * puff * (.8 + .2 * f), .15 + (.17 + .17 * math.sin(t) * puff) * f; V.append((q * s_, y, q * c_)); m = i % 12
                Cc.append(mix('a14a63', '7d3650', .5 + .5 * math.cos(math.radians(a * 12))))
        for i in range(n):
            for j in range(k): b, c = i * k + j, ((i + 1) % n) * k + j; F.append((b, c, c - j + (j + 1) % k, b - j + (j + 1) % k))
        m = M(V, F, np.array(Cc)); g.add(m if np.cross(m.V[F[0][1]] - m.V[F[0][0]], m.V[F[0][2]] - m.V[F[0][0]]) @ (m.V[F[0][0]] - np.array([0, .3, 1.1])) > 0 else M(V, [q[::-1] for q in F], np.array(Cc)), mat='matte', ang=80)
        g.add(lathe([(.0, .2), (.6, .2), (.8, .25), (.95, .22)], 30), 'cream', 'matte', ang=80)
        def rim(a, t, o=0): f = 1 - .62 * math.exp(-(((a - 45 + 180) % 360 - 180) / 30) ** 4); t = math.radians(t); return polar(1.1 + (.24 + o) * math.cos(t) * (.8 + .2 * f), a, .15 + (.17 + (.17 + o) * math.sin(t)) * f)
        for t in (28, 150): g.add(tube([rim(i * 5, t, .012) for i in range(72)], .017, 4, 0, True), 'cream', 'satin')
        for a in range(0, 360, 30):
            if a in (30, 60): continue
            p, n_ = np.array(rim(a + 0, 70, .012)), np.array(rim(a, 70, .1)) - np.array(rim(a, 70)); c_ = sc(a); el = math.degrees(math.asin(n_[1] / np.linalg.norm(n_))); paw(g, tuple(p), (-el, a, 0), .95)
        # the big colander
        g.add(lathe([(.2, .19), (.4, .2), (.66, .31), (.7, .35), (.74, .35), (.74, .372), (.69, .372), (.6, .31), (.4, .245), (0, .225)], 34), 'mint', 'satin')
        for q, y, cnt in ((.58, .306, 18), (.44, .262, 14), (.28, .243, 9), (.12, .235, 5)):
            for i in range(cnt): p = np.array(polar(q, i * 360 / cnt, y)); g.add(dot(.026), 'ink', 'matte', mx=aim(p, p + np.array(polar(-.4 * (q > .4), i * 360 / cnt, 1))))
        for a in (0, 180):
            with g.at(rot=(0, a - 45, 0)): g.add(tube([(-.12, .36, .72), (-.11, .4, .84), (.11, .4, .84), (.12, .36, .72)], .024, 7, 3), 'mint', 'satin')
    with g.phase(1):
        # garden fence, leaning towards its interests
        for s_ in range(4):
            with g.at(rot=(0, 90 * s_, 0)):
                for i in range(13):
                    x = -1.38 + 2.76 * i / 12; w = np.array(R((0, 90 * s_, 0)) @ np.array([x, 0, 1.41]))
                    if w[0] > .75 and w[2] > .75: continue
                    lean = 15 * math.exp(-(x / .8) ** 2); h = .52 + .03 * math.sin(i * 2.1 + s_)
                    if s_ == 1 and i == 4: lean, h = 26, .4
                    g.add(ext([(-.065, 0), (.065, 0), (.065, h - .08), (0, h), (-.065, h - .08)], .03, .008), 'white' if i % 5 else 'cream', 'satin', (x, .12, 1.41), (-lean, 0, g.u(2)))
                L = 1.4; x1 = {0: .72, 1: L, 2: L, 3: L}[s_]; x0 = {1: -.72}.get(s_, -L)
                for y in (.24, .42): g.add(tube([(x, .12 + y - .0, 1.385 - (y + .03) * math.tan(math.radians(15 * math.exp(-(x / .8) ** 2)))) for x in np.linspace(x0, x1, 8)], .022, 4, 0), 'cream', 'satin')
        whisk((-1.2, .14, -1.2), 45, 10, 1.75, 'tomato'); whisk((1.2, .14, -1.2), -45, 12, 1.35, 'mustard'); whisk((-1.2, .14, 1.2), 135, 12, 1.35, 'teal')
        for a, b in (((-1.2, .16, -1.2), (1.2, .16, -1.2)), ((-1.2, .16, -1.2), (-1.2, .16, 1.2))): 
            a, b = np.array(a), np.array(b); m_ = (a + b) / 2; g.wire([a, m_ * .97 + (a - m_) * .3, m_ * 1.02 + (b - m_) * .3, b], 'ink', .02, 5)
    PR = [(.68, .33), (.92, .47), (1.25, .9), (1.385, 1.45), (1.24, 2.02), (.82, 2.48), (.38, 2.74), (.13, 2.92)]
    with g.phase(2):
        n = 14
        for i in range(n):
            a = 45 + (i + .5) * 360 / n; bend = {0: 15, 1: 7, n - 1: -15, n - 2: -7}.get(i, 0)      # somebody has been squeezing through
            g.add(tube([polar(q, a + bend * math.exp(-(max(0, y - 1.3) / 1.0) ** 4), y) for q, y in smooth(PR, 2)], .022, 5, 2), 'silver', 'metal')
        g.add(hoop(1.387, .024, 48, 5), 'gold', 'metal', (0, 1.45, 0))
        for i in range(n): g.add(ball(.036, seg=6, rows=4), 'gold', 'metal', polar(1.387, 45 + (i + .5) * 360 / n + {0: 15, 1: 7, n - 1: -15, n - 2: -7}.get(i, 0), 1.45))
        # colander crown and the handle of the biggest whisk in the world
        g.add(lathe([(.5, 2.68), (.54, 2.68), (.54, 2.7), (.48, 2.72), (.4, 2.84), (.24, 2.93), (.14, 2.96), (0, 2.96)], 28), 'mint', 'satin')
        for q, y, cnt in ((.45, 2.775, 16), (.33, 2.886, 12)):
            for i in range(cnt): a = i * 360 / cnt; p = np.array(polar(q, a, y)); g.add(dot(.021, 8, .007), 'ink', 'matte', mx=aim(p, p + np.array(polar(.75, a, 1))))
        g.add(lathe([(.14, 2.95), (.15, 2.97), (.1, 3.0), (.115, 3.06), (.13, 3.18), (.1, 3.27), (.05, 3.31), (0, 3.31)], 18), 'tomato', 'satin'); g.add(torus(.05, .014, 10, 5), 'silver', 'metal', (0, 3.34, 0), (0, 45, 0))
        # cat flap, regulation size
        with g.at((0, 0, 0), (0, 45, 0)):
            with g.at((0, .5, 1.36), (-24, 0, 0)):
                g.add(bar([(-.25, -.2, 0), (-.25, .16, 0), (-.17, .24, 0), (.17, .24, 0), (.25, .16, 0), (.25, -.2, 0)], .07, .05, .012, True, up=(0, 0, 1)), 'mustard', 'satin'); g.add(ext([(-.21, -.17), (.21, -.17), (.21, .14), (.15, .2), (-.15, .2), (-.21, .14)], .02, .006), 'teal', 'satin'); paw(g, (0, -.01, .013), (0, 0, 0), 1.2)
                g.add(rod((-.2, .21, .02), (.2, .21, .02), .014, 6), 'silver', 'metal')
    with g.phase(3):
        with g.node('hole', tuple(C)): g.add(ball(.38, seg=36, rows=22), mat='hole', ang=80)
        with g.node('disk', tuple(C), (10, 0, -11)): g.add(uvdisk(.45, 1.05, 96, 5), mat='disk')
        with g.node('gimbal_0', tuple(C), (24, 0, 0)):       # embroidery hoop
            g.add(bar([polar(1.13, i * 10) for i in range(36)], .075, .035, .01, True, up=(0, 1, 0)), 'c78c52', 'satin'); g.add(hoop(1.155, .012, 48, 4), 'cream', 'satin')
            for i in range(6): p = polar(1.13, i * 60 + 15); g.add(box(.07, .1, .07, .015, (1, 1, 1), cen=True), 'tomato', 'satin', p, (0, i * 60 + 15, 0)); g.add(ball(.03, seg=7, rows=5), mat='glow_mint', pos=polar(1.09, i * 60 + 15))
        with g.node('gimbal_1', tuple(C), (0, 20, 0)):
            g.add(torus(1.215, .024, 52, 6), 'gold', 'metal')
            for i in range(4): a = i * PI / 2; p = (1.215 * math.cos(a), 1.215 * math.sin(a), 0); g.add(ball(.05, seg=9, rows=6), 'copper', 'metal', p)
            for i in range(24): a = i * PI / 12; g.add(box(.012, .05, .012, .002, (1, 1, 1), cen=True), 'ink', 'satin', (1.215 * math.cos(a), 1.215 * math.sin(a), .022), (0, 0, math.degrees(a) + 90))
        with g.node('bowl', (1.18, .175, 1.18), (0, 45, 0)):
            g.add(lathe([(0, 0), (.27, 0), (.275, .03), (.22, .15), (.2, .16), (.185, .15), (.16, .06), (0, .05)], 26), 'teal', 'satin'); g.text('SPOT', (0, .078, .256), .085, 'cream', (-20, 0, 0), w=.23, mat='satin')
            for i in range(14): a = g.u(180); q = g.u(.0, .13); g.add(ball(.035, .028, .035, 6, 4), g.rng.choice(['wood', 'woodl', 'brick']), 'matte', polar(q, a, .1 + .02 * (i > 8)))
            g.add(tube([(-.06, .1, .0), (.0, .17, .02), (.08, .2, .0), (.13, .17, -.03)], [.04, .042, .042, .035], 8, 3), 'mustard'); g.add(rod((-.02, .1, -.08), (-.1, .3, -.12), .01, 5), 'silver', 'metal'); g.add(ball(.032, .045, .012, 8, 5), 'silver', 'metal', (-.115, .335, -.128), (0, 0, 20))
        # warning
        with g.at((-.93, .14, 1.37), (0, 4, 0), .86):
            for x in (-.3, .3): g.add(rod((x, 0, -.03), (x, .9, -.03), .026, 6), 'woodd', 'satin')
            with g.at((0, .78, .02), (-8, 0, -3)):
                g.add(box(.98, .6, .04, .014, (3, 2, 1), cen=True), 'mustard', 'satin'); g.add(box(.92, .54, .012, .004, (3, 2, 1), cen=True), 'ink', 'satin', (0, 0, .018)); g.text('BEWARE', (0, .155, .027), .16, 'mustard', w=.22, mat='satin'); g.text('OF THE', (0, .0, .027), .085, 'cream', w=.21, mat='satin'); g.text('HOLE', (0, -.15, .027), .16, 'tomato', w=.23, mat='satin')
        # bone tag on the hatch
        with g.at((0, 0, 0), (0, 45, 0)):
            with g.at((0, .775, 1.27), (-24, 0, 0), 1.35):
                bone = [(-.13, .035), (-.17, .08), (-.22, .07), (-.235, .02), (-.21, 0), (-.235, -.02), (-.22, -.07), (-.17, -.08), (-.13, -.035), (.13, -.035), (.17, -.08), (.22, -.07), (.235, -.02), (.21, 0), (.235, .02), (.22, .07), (.17, .08), (.13, .035)]
                g.add(ext(bone, .03, .01), 'gold', 'metal'); g.text('SPOT', (0, 0, .018), .058, 'ink', w=.24, mat='satin')
        # toys, slightly stretched
        g.add(ball(.075, seg=12, rows=8), 'c9d84a', 'matte', (1.28, .22, .62)); g.add(torus(.073, .006, 16, 4, 300), 'white', 'matte', (1.28, .22, .62), (30, 40, 0))
        g.add(tube([(1.3, .19, -.35), (1.2, .2, -.42), (1.12, .3, -.4), (1.08, .5, -.36)], [.05, .045, .03, .012], 8, 3), 'pink', 'satin')     # a sausage dog toy, committed
        with g.at((-1.27, .14, -.2), (0, 70, 0)): g.add(cyl(.12, .26, .02, 14), 'ice', 'satin'); g.add(cyl(.125, .06, .015, 14), 'tomato', 'satin', (0, .26, 0)); g.text('SOCKS', (0, .14, .125), .05, 'ink', w=.22, mat='satin')
        for a in (105, 200, 285, 345): p = polar(1.387, a, 1.45); g.led(tuple(np.array(p) * [1.01, 1, 1.01]), ['tomato', 'mustard'][a % 2], .03, (0, a, 0))
    g.plug((-.3, .17, -1.45), (0, 180, 0)); g.empty('smoke', tuple(C + [0, 1.2, 0]))
