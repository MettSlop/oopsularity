"""POWER, COOLING and COMFY machines"""
import math, numpy as np
from items_lib import *
from items_a import paw


# ================= POWER =================
def pstrip(g, n, c, L=None):
    """a power strip standing on y=0, growing up +Y, sockets facing +Z"""
    L = L or .1 * n + .1
    g.add(box(.13, L, .07, .02), c, 'satin'); g.add(box(.05, .035, .02, .005), mat='glow_tomato', pos=(0, L - .06, .035))
    for i in range(n):
        g.add(cyl(.041, .008, .003, 12), 'ink', 'satin', (0, .06 + .1 * i, .034), (90, 0, 0)); 
        for x in (-.014, .014): g.add(cyl(.007, .005, .001, 5), 'silver', 'metal', (x, .06 + .1 * i, .041), (90, 0, 0))
    return L


def plugtop(g, c): g.add(box(.075, .075, .05, .016, cen=True), c, 'satin', (0, 0, .025)); g.add(cyl(.016, .03, .004, 7), c, 'satin', (0, 0, .045), (90, 0, 0))


def strip(g):
    with g.at((.085, 0, .02), sc=.8): strip_(g)
    g.plug((-.12, .05, -.42), (0, 180, 0))


def strip_(g):
    # a family tree of extension leads, planted in a paint tin
    g.add(lathe([(0, 0), (.19, 0), (.2, .012), (.2, .29), (.21, .3), (.2, .312), (.185, .3), (.18, .26), (0, .26)], 20), 'silver', 'metal', (0, 0, -.05)); g.add(lathe([(.202, .06), (.204, .062), (.204, .24), (.202, .242)], 20), 'teal', 'satin', (0, 0, -.05)); 
    g.add(cyl(.178, .02, .005, 18), 'grey', pos=(0, .25, -.05))
    with g.at((0, 0, -.05), (0, 40, 0)): g.add(torus(.2, .006, 14, 4, 180), 'silver', 'metal', (0, .29, 0), (55, 0, 180)); g.text('PLANT', (0, .15, .207), .08, 'cream', w=.2)
    def branch(n, c, pos, rot, kids, cc):
        with g.at(pos, rot):
            pstrip(g, n, c)
            for i, k in kids:
                y = .06 + .1 * i
                with g.at((0, y, .04)): plugtop(g, cc)
                if k:
                    side, n2, c2, k2, ang, yy = k; e = np.array([side * .19, y + yy, .06])
                    g.wire([(0, y, .12), (side * .05, y - .01, .16), (side * .15, y + yy - .06, .11), e + [side * .01, .03, 0]], 'ink', .013, 6, 4)
                    branch(n2, c2, e, (0, side * 12, -side * ang), k2, 'cream' if cc != 'cream' else 'tomato')
    branch(7, 'cream', (0, .25, -.06), (-4, 28, 2), [(1, (1, 3, 'mustard', [(1, None), (0, None)], 48, .03)), (2, (-1, 4, 'tomato', [(0, None), (2, (-1, 2, 'mint', [(0, None)], 10, -.02))], 40, .02)), (4, (1, 3, 'mint', [(0, None), (1, None)], 34, .06)), (5, (-1, 2, 'mustard', [(0, None)], 24, .09))], 'ink')
    with g.at((0, .25, -.06), (-4, 28, 2)):  # tape, scorch, star on top
        g.tape((0, .02, .037), (90, 0, 0), .18, .06); g.add(ext([((.1 if i % 2 == 0 else .045) * math.sin(i * math.pi / 5), (.1 if i % 2 == 0 else .045) * math.cos(i * math.pi / 5)) for i in range(10)], .035, .01), mat='glow_mustard', pos=(0, .88, 0))
    with g.at((.28, 0, .28), (-90, 40, 0)): pstrip(g, 3, 'plum')
    g.wire([(.1, .3, .08), (.26, .3, .16), (.33, .12, .26), (.3, .06, .3)], 'ink', .013); g.wire([(.2, .04, .37), (0, .02, .36), (-.3, .02, .28), (-.4, .02, -.1), (-.25, .05, -.52)], 'ink', .013)
    g.empty('smoke', (0, 1.0, 0))


def hamster(g):
    g.add(box(.88, .09, .72, .025), 'teal', 'satin'); g.add(box(.8, .03, .64, .01), 'tan', pos=(0, .08, 0))
    for i in range(34): g.add(box(.05, .008, .02, .001, (1, 1, 1)), g.rng.choice(['tan', 'woodl', 'cream']), pos=(g.u(.37), .11 + g.u(0, .008), g.u(.29)), rot=(g.u(20), g.u(180), g.u(20)))
    cx, cy, r = -.08, .56, .4
    for z in (-.17,):  # stand behind
        for s in (-1, 1): g.add(rod((cx + s * .26, .08, z - .06), (cx, cy, z - .03), .024, 8), 'cream', 'satin')
        g.add(cyl(.05, .1, .015, 12), 'cream', 'satin', (cx, cy, z - .08), (90, 0, 0))
    with g.node('spin_wheel', (cx, cy, 0)):
        for z in (-.13, .13): g.add(torus(r, .02, 30, 6), 'tomato', 'satin', (0, 0, z))
        for i in range(30): a = i * math.pi / 15; g.add(rod((r * math.cos(a), r * math.sin(a), -.13), (r * math.cos(a), r * math.sin(a), .13), .009, 4), 'cream', 'satin')
        for i in range(5): a = i * math.pi * .4; g.add(rod((0, 0, -.145), (r * math.cos(a), r * math.sin(a), -.13), .014, 6), 'tomato', 'satin')
        g.add(cyl(.045, .04, .01, 12), 'mustard', 'satin', (0, 0, -.17), (90, 0, 0))
    # the engine
    with g.at((cx + .01, cy - r + .03, .0), (0, 14, 6), 1.12):
        b, w = 'e0963f', 'white'
        g.add(blob([('s', (-.03, .14, 0), (.14, .115, .1), b), ('s', (.1, .2, 0), (.095, .09, .088), b), ('s', (.0, .1, .01), (.12, .075, .085), w), ('s', (.165, .175, 0), (.045, .036, .045), w), ('s', (.14, .16, .045), (.04, .038, .035), w), ('s', (.14, .16, -.045), (.04, .038, .035), w),
                    ('c', (.06, .09, .06), (.13, .025, .07), .026, .018, 'pink'), ('c', (.08, .09, -.06), (.16, .055, -.06), .026, .018, 'pink'), ('c', (-.1, .08, .06), (-.13, .02, .07), .035, .022, 'pink'), ('c', (-.1, .08, -.06), (-.2, .05, -.06), .03, .02, 'pink'), ('c', (-.16, .13, 0), (-.2, .15, 0), .02, .012, 'pink')], .012, .021), ang=80)
        for z in (-1, 1):
            g.add(ball(.034, .036, .014, 10, 6), b, pos=(.06, .285, z * .06)); g.add(ball(.022, .024, .012, 8, 5), 'pink', pos=(.066, .283, z * .063)); g.add(ball(.017, .021, .012, 8, 6), 'ink', 'satin', (.155, .215, z * .062)); g.add(ball(.006, seg=6, rows=4), 'white', 'satin', (.163, .223, z * .071))
        g.add(ball(.013, seg=7, rows=5), 'tomato', 'satin', (.208, .19, 0))
        with g.at((.085, .235, 0), (0, 0, 16)): g.add(lathe([(.083, -.014), (.094, -.012), (.094, .014), (.083, .016)], 18), 'mint')   # sweatband
    # carrot on a stick, driving the economy
    g.add(tube([(.36, .1, -.26), (.38, .75, -.22), (.33, 1.06, -.08), (.27, 1.08, .06)], .014, 6, 4), 'wood'); g.add(rod((.27, 1.08, .06), (.27, .97, .07), .004, 4), 'cream')
    with g.at((.27, .97, .07), (0, 0, 172)): g.add(lathe([(0, 0), (.034, .01), (.04, .04), (.02, .15), (0, .19)], 9), 'tomato', 'satin')
    for i in range(4): g.add(tube([(.27, .96, .07), (.27 + .02 * math.sin(i * 1.57), 1.0, .07 + .02 * math.cos(i * 1.57)), (.27 + .05 * math.sin(i * 1.57), 1.02, .07 + .05 * math.cos(i * 1.57))], [.008, .011, .003], 4, 2), 'leaf')
    # dynamo + bulb
    with g.at((.02, .02, .14), sc=1.08):
        g.add(cyl(.09, .2, .02, 14), 'mustard', 'satin', (.3, .2, -.02), (90, 0, 0)); g.add(box(.2, .07, .2, .015), 'ink', 'satin', (.3, .09, .08)); g.add(cyl(.035, .03, .006, 10), 'silver', 'metal', (.3, .2, .18), (90, 0, 0))
        for z in (.03, .08, .13): g.add(torus(.092, .008, 14, 4), 'copper', 'metal', (.3, .2, z))
        g.add(cyl(.028, .05, .008, 9), 'silver', 'metal', (.3, .29, .08)); g.add(lathe([(.022, 0), (.03, .02), (.055, .07), (.05, .11), (.025, .135), (0, .14)], 12), mat='glow_mustard', pos=(.3, .335, .08))
    g.wire([(cx + .01, cy, -.2), (.15, .5, -.22), (.3, .26, -.1)], 'ink', .01)
    g.plug((-.2, .055, -.385), (0, 180, 0)); g.empty('smoke', (.34, .5, .2))


def tater(g, r, eyes=False, seed=0):
    rg = np.random.default_rng(seed); p = rg.uniform(0, 6, 3)
    def f(x, y, z): k = 1 + .09 * math.sin(3 * x + p[0]) + .08 * math.sin(4 * y + p[1]) + .06 * math.sin(5 * z + p[2]); return x * r * 1.35 * k, y * r * .95 * k, z * r * k
    m = ball(1, seg=12, rows=8); q = [math.sin(7 * v[0] + p[1]) * math.sin(8 * v[1] + p[0]) * math.sin(6 * v[2]) for v in m.V]; m.d(f); m.C = np.array([mix('potato', 'wood', np.clip(.1 + .5 * a, 0, .5)) for a in q]); g.add(m, ang=80)


def potato(g):
    W = .82; D = .66
    for z in (-D / 2, D / 2):
        for i in range(3): g.add(box(W, .115, .025, .008), ['woodl', 'wood', 'woodl'][i], pos=(0, .05 + .135 * i, z), rot=(0, 0, g.u(.8)))
    for x in (-W / 2 + .01, W / 2 - .01):
        for i in range(3): g.add(box(.025, .115, D, .008), ['wood', 'woodl', 'wood'][i], pos=(x, .05 + .135 * i, 0))
        for z in (-1, 1): g.add(box(.05, .46, .05, .01), 'woodd', pos=(x * .93, 0, z * (D / 2 - .035)))
    g.add(box(W - .04, .02, D - .04, .004), 'woodd', pos=(0, .05, 0)); g.add(box(W - .05, .02, D - .05, .004), 'woodd', pos=(0, .3, 0))
    g.text('SPUD', (-.13, .245, D / 2 + .015), .13, 'tomato', w=.24); g.text('POWER', (-.12, .115, D / 2 + .015), .075, 'ink', w=.2)
    P = [(-.27, .43, .19, .115), (0, .44, .2, .12), (.27, .43, .18, .115), (-.28, .43, -.06, .12), (.02, .42, -.05, .115), (.28, .44, -.07, .12), (-.2, .42, -.24, .11), (.1, .43, -.24, .115), (.31, .41, -.24, .09), (-.13, .58, .08, .12), (.15, .59, .09, .125), (-.1, .57, -.14, .11), (.17, .57, -.15, .115), (.03, .73, -.02, .14)]
    cc = ['tomato', 'mint', 'mustard', 'ink', 'cream']; tips = []
    for i, (x, y, z, r) in enumerate(P):
        with g.at((x, y, z), (g.u(20), g.u(180) if i < 13 else 45, g.u(18))): tater(g, r, seed=i)
        if i not in (4, 7, 13): 
            for s, m in ((-1, 'silver'), (1, 'copper')):
                a = np.array([x + s * .05, y + r * .75, z + .01]); b = a + [s * .03, .09, .01]; g.add(rod(a, b, .009, 5), m, 'metal'); g.add(cyl(.02, .008, .003, 8), m, 'metal', mx=aim(b, b + (b - a))); tips.append((b, i))
    for k in range(1, len(tips) - 1, 2):
        a, b = tips[k][0], tips[k + 1][0]
        if tips[k][1] == 10 or tips[k + 1][1] == 10: continue
        m = (a + b) / 2 + [0, .07, .04]; g.wire([a, a * .7 + m * .3 + [0, .04, 0], m, b * .7 + m * .3 + [0, .04, 0], b], cc[(k // 2) % 5], .009, 5, 3)
    # the one that woke up
    with g.at((.03, .74, -.02), (0, 45, 0)):
        for x in (-.05, .05): g.add(ball(.034, seg=10, rows=7), 'white', 'satin', (x, .025, .125)); g.add(ball(.016, seg=8, rows=5), 'ink', 'satin', (x + .008, .02, .152))
        g.add(tube([(-.03, -.04, .145), (0, -.055, .15), (.035, -.035, .143)], .007, 5, 3), 'ink')
        g.add(tube([(0, .12, 0), (.01, .19, 0), (-.02, .24, .01)], [.016, .012, .008], 6, 3), 'leaf')
        for s in (-1, 1): g.add(sheet(1, 1, 2, 3, lambda u, v: (s * (v + 1) * .055, .03 * math.sin((v + 1) * 1.4), u * .03 * (1 - v * v * .8))), 'leaf', pos=(-.02, .235, .01), rot=(0, 30, 0))
    # meter on the side the camera sees
    g.gauge(.085, (W / 2 + .012, .26, .1), (0, 90, 0), 50); g.led((W / 2 + .005, .16, -.1), 'mint', .022, (0, 90, 0)); g.led((W / 2 + .005, .29, -.1), 'mustard', .022, (0, 90, 0))
    g.wire([(.3, .55, .0), (.42, .56, .04), (.445, .42, .1), (.43, .34, .1)], 'tomato', .01)
    g.wire([(-.3, .5, -.2), (-.4, .52, -.36), (-.3, .2, -.39), (-.2, .07, -.38)], 'ink', .011); g.plug((-.2, .06, -.39), (0, 180, 0)); g.empty('smoke', (0, .75, 0))


def genny(g):
    # pram: axis along X, handle at -X, hood at -X end
    def wheel(x, z, r):
        with g.at((x, r, z)):
            g.add(torus(r - .016, .018, 22, 6), 'ink'); g.add(torus(r - .036, .008, 20, 4), 'silver', 'metal'); g.add(cyl(.03, .05, .008, 10), 'mustard', 'satin', (0, 0, -.025), (90, 0, 0))
            for i in range(8): a = i * math.pi / 4; g.add(rod((0, 0, 0), ((r - .03) * math.cos(a), (r - .03) * math.sin(a), 0), .005, 4), 'silver', 'metal')
    for z in (-.33, .33): wheel(-.26, z, .19); wheel(.26, z, .15)
    for x, r in ((-.26, .19), (.26, .15)): g.add(rod((x, r, -.33), (x, r, .33), .014, 6), 'silver', 'metal')
    for z in (-.26, .26): g.add(tube([(-.26, .19, z), (-.12, .3, z), (.1, .27, z), (.26, .15, z)], .014, 6, 4), 'silver', 'metal'); g.add(tube([(-.1, .3, z), (-.36, .62, z), (-.43, .78, z)], .014, 6, 4), 'silver', 'metal')
    g.add(rod((-.43, .78, -.28), (-.43, .78, .28), .024, 8), 'cream', 'satin')
    # tub
    def tub(sc, y0, y1, n=6, sg=22):
        V, F = [], []
        for j in range(n + 1):
            t = j / n; k = (.55 + .45 * math.sin(t * math.pi / 2)) * sc
            for i in range(sg): a = 2 * math.pi * i / sg; ca, sa = math.cos(a), math.sin(a); V.append((.4 * k * np.sign(ca) * abs(ca) ** .7, y0 + (y1 - y0) * t + .05 * t * ca * ca, .27 * k * np.sign(sa) * abs(sa) ** .7))
        for j in range(n):
            for i in range(sg): l = (i + 1) % sg; F.append((j * sg + i, (j + 1) * sg + i, (j + 1) * sg + l, j * sg + l))
        F.append(tuple(range(sg))); return M(V, F)
    g.add(tub(1, .28, .55), 'teal', 'satin'); T = tub(1, .28, .55); rim = [tuple(v) for v in T.V[-22:]]; g.add(tube(rim, .02, 6, 0, True), 'cream', 'satin'); g.add(M([(v[0] * .97, v[1] - .02, v[2] * .97) for v in rim], [tuple(range(22))[::-1]]), 'cream')
    # hood ribs
    def hood(u, v):
        a = math.radians(95 + (u + 1) / 2 * 78); b = v * math.pi / 2; r = .37 + .008 * math.cos(u * math.pi * 4); return (-.03 + r * math.cos(a) * math.cos(b) * 1.0, .56 + r * math.sin(a) * math.cos(b) * 1.05, .285 * math.sin(b))
    g.add(sheet(1, 1, 8, 12, hood), 'teal', ang=80); 
    for u in (-1, 0, 1): g.add(tube([hood(u, v * .99) for v in np.linspace(-1, 1, 13)], .012, 5, 0), 'cream', 'satin')
    # baby
    with g.at((.08, .5, 0)):
        g.add(box(.42, .1, .34, .02), 'ink', 'satin', (0, .02, 0)); g.add(box(.2, .2, .22, .02), 'steel', 'metal', (.1, .1, 0)); 
        for i in range(5): g.add(box(.215, .012, .235, .004, (1, 1, 1)), 'silver', 'metal', (.1, .13 + .034 * i, 0))
        g.add(cyl(.095, .1, .015, 16), 'ink', 'satin', (-.02, .2, .12), (90, 0, 0)); g.add(cyl(.05, .02, .006, 10), 'mustard', 'satin', (-.02, .2, .22), (90, 0, 0)); g.add(tube([(-.02, .2, .235), (.0, .19, .27), (.03, .17, .27)], .006, 4, 2), 'cream')
        g.add(box(.34, .13, .3, .045), 'tomato', 'satin', (-.0, .32, 0)); g.add(cyl(.035, .04, .01, 10), 'ink', 'satin', (-.08, .44, 0)); g.text('VROOM', (0, .385, .152), .05, 'cream', w=.22)
        g.add(tube([(.2, .22, .06), (.29, .24, .06), (.3, .42, .06), (.3, .56, .06)], .024, 8, 4), 'copper', 'metal'); g.add(lathe([(.024, 0), (.05, .03), (.05, .13), (.03, .16), (.022, .16), (.02, .1)], 10), 'silver', 'metal', (.3, .5, .06)); g.empty('smoke', (.3, .68, .06))
        for x in (-.12, .13):    # seat belts
            g.add(tube([(x, .0, .27), (x, .2, .225), (x, .4, .165), (x, .462, .12), (x, .465, 0), (x, .462, -.12), (x, .3, -.18), (x, .0, -.26)], .02, 4, 2, flat=.25, up=(0, 0, 1)), 'mustard', 'satin')
    # bottle of the good stuff
    with g.at((.3, .59, .16), (10, 0, -28)):
        g.add(cyl(.045, .13, .012, 12), mix('mustard', 'cream', .2), 'satin'); g.add(cyl(.047, .03, .006, 12), 'mint', 'satin', (0, .13, 0)); g.add(lathe([(.03, .16), (.03, .17), (.015, .185), (.014, .21), (0, .22)], 10), 'pink', 'satin')
    g.wire([(-.1, .6, -.18), (-.2, .6, -.36), (-.2, .3, -.4), (-.2, .1, -.41)], 'ink', .011); g.plug((-.2, .09, -.42), (0, 180, 0))


def grill(g):
    g.add(box(.82, .1, .74, .025), 'silver', 'metal', (0, .1, .0)); 
    for x in (-.33, .33):
        for z in (-.29, .29): g.add(cyl(.04, .11, .008, 8), 'ink', 'satin', (x, 0, z))
    g.add(lathe([(0, .2), (.3, .2), (.35, .24), (.36, .24), (.33, .19), (.3, .18)], 24), 'steel', 'metal', (.04, 0, .06))
    # heater wall
    g.add(box(.62, 1.05, .1, .02), 'silver', 'metal', (.0, .2, -.31)); 
    for i in range(4): g.add(box(.46, .15, .014, .005), 'ink', pos=(.0, .3 + .23 * i, -.26)); [g.add(tube([(-.2, .335 + .23 * i + .04 * j, -.247), (.2, .335 + .23 * i + .04 * j, -.247)], .012, 6, 0), mat='glow_tomato') for j in (0, 1, 2)]
    for x in (-1, 1): g.add(box(.02, 1.0, .2, .006), 'silver', 'metal', (x * .32, .2, -.22), (0, x * -24, 0))
    # overhead arm
    g.add(tube([(0, 1.2, -.31), (0, 1.52, -.31), (0, 1.57, -.24), (.04, 1.57, .06)], .03, 8, 3), 'ink', 'satin')
    with g.node('spinY_kebab', (.04, .22, .06)):
        def meat(x, y, z):
            a = math.atan2(x, z); r = math.hypot(x, z); return x * (1 + .05 * math.sin(a * 5 + y * 30) + .04 * math.sin(a * 3 - y * 47)), y + .012 * math.sin(a * 4 + y * 20) * (r > .05), z * (1 + .05 * math.sin(a * 5 + y * 30) + .04 * math.sin(a * 3 - y * 47))
        pr = [(0, .06), (.1, .06)]; N = 13
        for i in range(N):
            t = i / (N - 1); r = .115 + .13 * math.sin(min(1, t * 1.25) * math.pi / 2) - (.05 if t > .93 else 0); y = .08 + .74 * t; pr += [(r - .022, y), (r, y + .018), (r - .004, y + .04)]
        pr += [(0, .885)]; m = lathe(pr, 18); m.d(meat); rg = np.random.default_rng(5); m.C = np.array([mix('b5613a', 'e8a765' if i % 5 else '7a3a26', rg.uniform(0, .75)) for i in range(len(m.V))]); g.add(m, mat='satin', ang=78)
        g.add(rod((0, 0, 0), (0, 1.3, 0), .014, 7), 'silver', 'metal'); g.add(cyl(.12, .02, .006, 16), 'silver', 'metal', (0, .04, 0)); g.add(ball(.075, .06, .075, 12, 7), 'tomato', 'satin', (0, .93, 0)); g.add(cyl(.09, .025, .006, 12), 'leaf', 'satin', (0, .872, 0))
        # turbine
        g.add(cyl(.06, .16, .02, 12), 'mustard', 'satin', (0, 1.04, 0))
        for i in range(8):
            with g.at((0, 1.12, 0), (0, 45 * i, 0)): g.add(sheet(1, 1, 2, 3, lambda u, v: (.05 + (v + 1) * .135, u * .075 * (.7 + .3 * v), .06 * u * (1 + .3 * v) + .03 * (v + 1) ** 2)), 'cream' if i % 2 else 'tomato', 'satin')
    # generator pancake + coils on the base front
    for i in range(3): g.add(torus(.3 - 0 * i, .013, 26, 5), 'copper', 'metal', (.04, .17 + .0 * i, .06), (90, 0, 0)) if i == 0 else None
    with g.at((-.24, .1, .375)): 
        for i, c in enumerate(('mint', 'mustard', 'tomato')): g.led((-.08 + .07 * i, .05, 0), c, .02)
    g.gauge(.06, (.24, .15, .37), (0, 0, 0), 60); g.gauge(.055, (.41, .15, .1), (0, 90, 0), 30)
    # carving knife, jammed in the tray
    with g.at((.32, .2, .24), (12, 30, -14)): g.add(ext([(-.03, .0), (.02, 0), (.03, .3), (-.03, .34)], .01, .003), 'white', 'metal'); g.add(box(.05, .15, .03, .01), 'ink', 'satin', (0, .32, 0))
    g.wire([(-.2, .3, -.36), (-.32, .3, -.4), (-.3, .1, -.42), (-.2, .07, -.42)], 'ink', .012); g.plug((-.2, .07, -.42), (0, 180, 0)); g.empty('smoke', (.04, 1.3, .06))


def cone(g, x, z, tilt=0, s=1):
    with g.at((x, 0, z), (tilt, g.u(40), 0), s):
        g.add(box(.28, .03, .28, .012), 'tomato', 'satin'); g.add(lathe([(.105, .03), (.078, .14)], 14), 'tomato', 'satin'); g.add(lathe([(.079, .14), (.056, .25)], 14), 'white', 'satin'); g.add(lathe([(.056, .25), (.041, .32)], 14), 'tomato', 'satin'); g.add(lathe([(.041, .32), (.028, .38)], 14), 'white', 'satin'); g.add(lathe([(.028, .38), (.018, .43), (.0, .435)], 14), 'tomato', 'satin')


def warmrock(g):
    for x in (-.8, .8):
        for z in (-.8, .8): cone(g, x, z, 0, 1.0)
    # hazard tape between the cones, sagging, twisted
    def band(a, b, sg=.05):
        a, b = np.array(a), np.array(b); n = 14; d = (b - a) / np.linalg.norm(b - a)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            q = [(a + (b - a) * t) - [0, sg * 4 * t * (1 - t), 0] for t in (t0, t1)]; u = np.array([0, .028, 0]); V = [q[0] - u, q[1] - u, q[1] + u, q[0] + u]
            sk = d * .02; V[2] = V[2] + sk; V[3] = V[3] + sk; V[0] = V[0] - sk; V[1] = V[1] - sk; g.add(M(V + V, [(0, 1, 2, 3), (7, 6, 5, 4)]), 'mustard' if i % 2 else 'ink', 'satin', jit=0)
    y = .34; c = .8; band((-c, y, c), (c, y, c)); band((c, y, c), (c, y, -c), .08); band((c, y, -c), (-c, y, -c)); band((-c, y, -c), (-c, y, c))
    # clawfoot tub, long axis X
    def ring(k, y, f=0):
        out = []
        for i in range(28): a = 2 * math.pi * i / 28; ca, sa = math.cos(a), math.sin(a); out.append((.72 * k * np.sign(ca) * abs(ca) ** .85, y + f * ca * ca * .07 * (1.4 if ca < 0 else .6), .43 * k * np.sign(sa) * abs(sa) ** .85))
        return out
    prof = [(.5, .2, 0), (.7, .22, 0), (.84, .32, 0), (.93, .46, .3), (1.0, .66, 1), (1.05, .69, 1), (1.05, .72, 1), (.99, .72, 1), (.93, .66, 1), (.86, .48, .4)]
    V, F = [], []
    for p in prof: V += ring(*p)
    for j in range(len(prof) - 1):
        for i in range(28): l = (i + 1) % 28; F.append((j * 28 + i, (j + 1) * 28 + i, (j + 1) * 28 + l, j * 28 + l))
    m = M(V, F); m.C = np.array([lin('white') if v[1] > .6 else lin('tomato') if False else mix('teal', 'white', 1 if v[1] > .5 else 0) for v in m.V]); m.C[8 * 28:] = lin('white'); g.add(m, mat='satin')
    W = ring(.9, .6); g.add(M([(0, .6, 0)] + W, [(0, (i + 1) % 28 + 1, i + 1) for i in range(28)]), mat='glow_mint')
    for x in (-.42, .42):
        for z in (-.24, .24): g.add(blob([('c', (x, .3, z), (x * 1.12, .14, z * 1.25), .055, .035, 'gold'), ('s', (x * 1.16, .045, z * 1.32), (.06, .045, .06), 'gold')], .02, .04), mat='metal')
    # the rock: faceted, warm, fine
    rg = np.random.default_rng(11)
    def rock(r, pos, seed, mat='glow_mustard'):
        rg = np.random.default_rng(seed); from scipy.spatial import ConvexHull
        N = 30 if r > .2 else 12; i = np.arange(N); q = 1 - 2 * (i + .5) / N; P = np.stack([np.sqrt(1 - q * q) * np.cos(i * 2.4), q, np.sqrt(1 - q * q) * np.sin(i * 2.4)], 1) + rg.normal(size=(N, 3)) * .1; P /= np.linalg.norm(P, axis=1)[:, None]; P = P * rg.uniform(.9, 1.08, (N, 1)) * r; h = ConvexHull(P); F = [tuple(s) if np.cross(P[s[1]] - P[s[0]], P[s[2]] - P[s[0]]) @ P[s].mean(0) > 0 else tuple(s[::-1]) for s in h.simplices]
        g.add(M(P, F), mat=mat, pos=pos, ang=5)
        for i, f in enumerate(F):   # cooled crust, still glowing in the cracks
            if i % 6 == 0: continue
            c = P[list(f)].mean(0); g.add(M([(c + (P[q] - c) * .74) * 1.08 for q in f] + [(c + (P[q] - c) * .9) * .98 for q in f], [(0, 1, 2), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]), 'plum' if i % 3 else 'grey', pos=pos, ang=20)
    rock(.34, (-.05, .82, 0), 4); rock(.12, (.42, .66, .12), 8); rock(.09, (-.46, .68, .16), 9)
    for i in range(18): a = g.u(math.pi); q = g.u(.35, .8); g.add(ball(g.u(.015, .04), seg=8, rows=5), 'mint', 'satin', (.66 * q * math.cos(a), .605, .38 * q * math.sin(a)))
    # taps and shower keeping it "cool"
    g.add(tube([(.66, .55, -.2), (.82, .56, -.24), (.84, 1.0, -.24), (.8, 1.52, -.2), (.62, 1.62, -.13), (.42, 1.58, -.08)], .028, 8, 5), 'gold', 'metal'); g.add(lathe([(0, 0), (.13, 0), (.135, .015), (.03, .07), (.02, .12), (0, .12)], 16), 'gold', 'metal', (.37, 1.5, -.07), (0, 0, -20))
    for z in (-.34, -.14): g.add(torus(.045, .012, 10, 5), 'gold', 'metal', (.86, .8, z), (0, 90, 0)); g.add(rod((.84, .8, z), (.84, .8, -.24), .014, 6), 'gold', 'metal')
    for i in range(6): a = i * 1.047; g.add(tube([(.36 + .07 * math.cos(a), 1.5, -.07 + .07 * math.sin(a)), (.3 + .1 * math.cos(a), 1.15 + g.u(.1), -.06 + .1 * math.sin(a))], .006, 4, 0), 'ice', 'satin')
    # towel and thermometer that has given up
    g.add(sheet(1, 1, 5, 9, lambda u, v: (-.38 + u * .15, .74 - .4 * max(0, abs(v - .35) - .12) ** 1.0 * (1 if v < .35 else .5) - (.0), .455 - .02 + (.045 if v < .2 else -.02 - .06 * (v - .2)) + .012 * math.sin(u * 7) * (v < .2))), 'pink')
    with g.at((.2, .3, .475), (-10, 0, 0)): g.add(box(.46, .2, .02, .008), 'cream', 'satin'); g.text('ITS FINE', (0, .1, .013), .085, 'tomato', w=.22)
    g.plug((-.3, .06, -.6), (0, 180, 0)); g.wire([(-.3, .4, -.42), (-.3, .2, -.5), (-.3, .07, -.58)], 'ink', .016); g.empty('smoke', (-.05, 1.05, 0))


# ================= COOLING =================
def fancage(g, r, c, mat='metal', n=20, dz=.09):
    for s in (-1, 1):
        for i in range(n): a = 2 * math.pi * i / n; ca, sa = math.cos(a), math.sin(a); g.add(tube([(r * .16 * ca, r * .16 * sa, s * dz), (r * .7 * ca, r * .7 * sa, s * dz * .85), (r * ca, r * sa, 0)], .005, 3, 2), c, mat)
        g.add(torus(r * .6, .006, 20, 4), c, mat, (0, 0, s * dz * .9))
    g.add(torus(r, .016, 28, 6), c, mat)


def fan(g):
    B = [(.7, .1, .54, 'navy', 4), (.62, .13, .48, 'tomato', -9), (.66, .08, .46, 'cream', 7), (.54, .12, .42, 'mustard', -5), (.5, .07, .4, 'teal', 12)]; y = 0
    for i, (x, h, z, c, r) in enumerate(B): g.book(x, h, z, c, (g.u(.02), y, g.u(.02)), (0, r + (0), 0)); y += h
    g.text('FANS', (.0, .165, .268), .06, 'cream', (0, -9, 0), w=.2) if 0 else None
    with g.at((0, y, -.02), (0, 22, 0)):
        g.add(lathe([(0, 0), (.16, 0), (.17, .012), (.165, .035), (.06, .06), (.035, .09), (0, .09)], 20), 'mint', 'satin'); g.add(tube([(0, .05, 0), (0, .2, -.05), (0, .33, -.07)], [.032, .024, .03], 9, 4), 'mint', 'satin')
        for i, c in enumerate(('tomato', 'cream', 'cream')): g.add(cyl(.018, .02, .006, 8), c, 'satin', (-.05 + .05 * i, .034, .115), (15, 0, 0))
        with g.at((0, .42, .0), (-8, 0, 0)):
            g.add(lathe([(0, 0), (.06, .005), (.085, .05), (.08, .13), (.05, .17), (0, .17)], 14), 'mint', 'satin', (0, 0, -.22), (90, 0, 0)); fancage(g, .32, 'cream', 'satin'); g.rotor(.28, 4, 'tomato', 'spin_blades', (0, 0, .0), hub=.24, w=.95, pitch=26, sweep=.5, cap='mustard'); g.add(cyl(.055, .02, .008, 14), 'mint', 'satin', (0, 0, .085), (90, 0, 0))
            for i, (a, c) in enumerate(((-.7, 'mustard'), (.0, 'pink'), (.6, 'cream'))):   # ribbons
                x0, y0 = .3 * math.sin(a) * .7, -.2 + .06 * i; g.add(sheet(1, 1, 1, 9, lambda u, v: (x0 + u * .016 + .02 * math.sin(v * 5 + i), y0 + .035 * math.sin(v * 4 + i * 2) - .02 * (v + 1), .09 + (v + 1) * .15)), c)
    g.wire([(0, y + .3, -.12), (-.1, y + .05, -.3), (-.2, .2, -.36), (-.2, .06, -.4)], 'ink', .011); g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, y + .4, -.05))


def icicle(g, x, y, z, l, r=.02): g.add(lathe([(0, 0), (r * .4, l * .3), (r, l), (0, l + .01)], 6), 'ice', 'satin', (x, y - l, z))


def groceries(g):
    g.server(.36, .1, .3, (-.52, .56, .02), (-34, 16, 6), 'dark', 'mmu'); g.server(.34, .1, .3, (-.12, .52, -.08), (-58, -8, -6), 'teal', 'mtu', 'silver'); g.pcb(.26, .3, (.14, .5, .1), (-20, 20, 12)); g.pcb(.22, .3, (.32, .5, -.08), (-12, -20, -10), 'tomato')
    with g.at((.6, .5, -.06), (8, 40, 14)): g.add(box(.24, .26, .1, .012), 'leaf', 'satin'); g.add(ball(.07, .07, .01, 12, 6), 'white', pos=(0, .15, .05)); g.text('PEAS', (0, .15, .064), .05, 'leafd', w=.24)
    for i in range(9): g.add(ball(.02, seg=7, rows=5), 'leaf', 'satin', (.5 + g.u(.13), .585 + g.u(.01), .17 + g.u(.06)))
    # a fish, surprised
    with g.at((-.12, .7, .2), (0, -28, 52), 1.15):
        g.add(blob([('s', (0, 0, 0), (.17, .062, .04), 'steel'), ('s', (.03, -.025, 0), (.12, .035, .034), 'white')], .01, .024), mat='satin', ang=80); g.add(ext([(-.15, 0), (-.25, .075), (-.225, 0), (-.25, -.075)], .016, .004), 'steel', 'satin'); g.add(ext([(-.05, .05), (.06, .05), (-.02, .11)], .012, .003), 'steel', 'satin')
        g.add(ball(.021, seg=9, rows=6), 'white', 'satin', (.105, .02, .032)); g.add(ball(.011, seg=7, rows=5), 'ink', 'satin', (.108, .02, .05)); g.add(torus(.017, .007, 8, 4), 'pink', 'satin', (.168, -.006, 0), (0, 90, 0))
    # lolly
    with g.at((-.32, .56, .2), (10, 25, -16)): g.add(box(.09, .16, .035, .03, (1, 1, 1)), 'tomato', 'satin', (0, .07, 0)); g.add(box(.085, .05, .037, .016, (1, 1, 1)), 'mustard', 'satin', (0, .06, 0)); g.add(box(.022, .1, .01, .004), 'woodl')


def freezer(g):
    W, D, H = 1.72, .74, .68; c = 'white'
    for x in (-.74, .74):
        for z in (-.28, .28): g.add(cyl(.035, .05, .008, 8), 'ink', pos=(x, 0, z))
    for z in (-D / 2 + .05, D / 2 - .05): g.add(box(W, H, .1, .035), c, 'satin', (0, .04, z))
    for x in (-W / 2 + .05, W / 2 - .05): g.add(box(.1, H, D, .035), c, 'satin', (x, .04, 0))
    g.add(box(W - .1, .3, D - .1, .02), 'ice', pos=(0, .1, 0)); g.add(box(W + .02, .05, .05, .015), 'teal', 'satin', (0, .52, D / 2)); g.add(box(.05, .05, D + .02, .015), 'teal', 'satin', (W / 2, .52, 0))
    # lid
    with g.at((0, H + .05, -D / 2 + .07), (-72, 0, 0)):
        g.add(box(W, .09, D, .035), c, 'satin', (0, 0, D / 2)); g.add(box(W - .16, .02, D - .16, .008), 'ice', 'satin', (0, -.015, D / 2)); g.add(tube([(-.12, .045, D), (-.1, .04, D + .05), (.1, .04, D + .05), (.12, .045, D)], .016, 6, 2), 'teal', 'satin')
        g.text('FISH', (-.35, -.02, .36), .16, 'teal', (90, 0, 0), w=.2); g.text('+ MATHS', (.35, -.02, .36), .13, 'tomato', (90, 0, 0), w=.2)
    # snow bed
    def bed(u, v): return u * (W / 2 - .09), .52 + .05 * math.sin(u * 7 + 1) * math.cos(v * 4) + .04 * math.sin(u * 13 + v * 6), -v * (D / 2 - .09)
    g.add(sheet(1, 1, 18, 7, bed, two=False), 'white', ang=80)
    # servers and boards among the groceries
    with g.at((0, .07, 0)): groceries(g)
    # overflow: frost lip, icicles, drips of snow
    rg = g.rng; pr = []; xs = np.linspace(-.8, .8, 9)
    for i in range(8): a_, b_ = [(x, .705 + rg.uniform(-.01, .02), D / 2 - .05) for x in xs[i:i + 2]]; pr.append(('c', a_, b_, .055 + .035 * abs(math.sin(i * 1.7)), .055 + .035 * abs(math.sin(i * 1.7 + 1.7)), 'white'))
    pr += [('c', (W / 2 - .05, .71, D / 2 - .05), (W / 2 - .05, .7, -.02), .08, .055, 'white'), ('c', (W / 2 - .05, .7, -.02), (W / 2 - .05, .7, -.26), .055, .06, 'white'), ('s', (.62, .72, .28), (.15, .085, .1), 'white')]
    g.add(blob(pr, .03, .042), ang=80)
    for i in range(13): icicle(g, -.78 + 1.56 * i / 12 + g.u(.03), .71, D / 2 + .012, g.u(.06, .2), g.u(.014, .024))
    for i in range(5): icicle(g, W / 2 + .012, .71, -.25 + .12 * i, g.u(.06, .17), .018)
    g.led((-.72, .4, D / 2 + .003), 'mint', .022); g.led((-.64, .4, D / 2 + .003), 'tomato', .022); g.gauge(.05, (-.52, .4, D / 2), (0, 0, 0), -70, 'silver')
    paw(g, (.2, .33, D / 2 + .003), (0, 0, -12), .9, 'teal')
    g.plug((-.6, .1, -.4), (0, 180, 0)); g.empty('smoke', (-.2, .8, .0))


def aircon(g):
    with g.at((-.01, .0, -.01), sc=.96): aircon_(g)


def aircon_(g):
    # barrow: wheel at +X, handles at -X
    with g.at((.36, .15, .1)): g.add(torus(.115, .036, 18, 8), 'ink'); g.add(cyl(.085, .04, .01, 14), 'mustard', 'satin', (0, 0, -.02), (90, 0, 0)); g.add(cyl(.02, .2, .005, 7), 'silver', 'metal', (0, 0, -.1), (90, 0, 0))
    for z in (-.09, .29): g.add(tube([(.4, .15, z), (.26, .25, z), (-.2, .3, z + (.03 if z > 0 else -.03)), (-.38, .4, z + (.05 if z > 0 else -.05))], .017, 7, 4), 'silver', 'metal'); g.add(rod((-.36, .392, z + (.05 if z > 0 else -.05)), (-.48, .44, z + (.05 if z > 0 else -.05)), .027, 8), 'tomato', 'satin'); g.add(tube([(-.05, .28, z), (-.16, .02, z), (-.24, .015, z), (-.2, .29, z)], .014, 6, 2), 'silver', 'metal')
    # tray
    def pan(k):
        a = [(-.3 * k, -.2 * k), (.2 * k, -.2 * k), (.2 * k, .2 * k), (-.3 * k, .2 * k)]; return a
    V = [(x, .27, z + .1) for x, z in pan(.95)] + [(x * 1.35 + .04, .47 + (.05 if x > 0 else 0), z * 1.45 + .1) for x, z in pan(1.0)]; F = [(0, 1, 2, 3)] + [(i + 4, (i + 1) % 4 + 4, (i + 1) % 4, i) for i in range(4)]
    m = M(V, F); n = len(V); g.add(M(V + V, F + [tuple(i + n for i in f[::-1]) for f in F]), 'leafd', 'satin', ang=30); g.add(tube(V[4:], .016, 6, 0, True), 'leafd', 'satin')
    # the unit
    with g.at((-.02, .4, .06), (-5, 6, -4)):
        g.add(box(.72, .52, .44, .03), 'cream', 'satin'); g.add(box(.68, .48, .02, .01), 'white', 'satin', (0, .02, .22))
        g.add(torus(.18, .014, 24, 6), 'grey', 'satin', (-.12, .27, .236)); g.add(cyl(.175, .012, .003, 22), 'ink', pos=(-.12, .27, .222), rot=(90, 0, 0)); g.rotor(.16, 5, 'mint', 'spin_fan', (-.12, .27, .25), w=.95, pitch=22)
        for i in range(-2, 3): g.add(rod((-.12 + i * .065, .27 - math.sqrt(.18 ** 2 - (i * .065) ** 2), .285), (-.12 + i * .065, .27 + math.sqrt(.18 ** 2 - (i * .065) ** 2), .285), .005, 4), 'silver', 'metal')
        for i in range(5): g.add(box(.17, .022, .02, .005, (1, 1, 1)), 'grey', 'satin', (.22, .13 + .045 * i, .235), (28, 0, 0))
        g.add(box(.17, .08, .012, .004), 'ink', 'satin', (.22, .4, .232)); g.text('-40', (.22, .44, .246), .05, 'mint', w=.2, mat='glow_mint', wob=0); 
        for i in range(8): g.add(box(.008, .3, .05, .003, (1, 1, 1)), 'grey', 'satin', (.358, .1, -.17 + .048 * i))
        for i, (x, c) in enumerate(((.16, 'tomato'), (.22, 'mustard'), (.28, 'mint'))): g.add(sheet(1, 1, 1, 7, lambda u, v: (x + u * .012, .2 - i * .03 - .03 * (v + 1) + .02 * math.sin(v * 4 + i), .25 + (v + 1) * .09)), c)
        g.add(box(.76, .02, .1, .006), 'woodl', pos=(0, .52, .1)); g.tape((.05, .545, .1), (0, 90, 0), .3, .07)
        # strap and icicles
        g.add(tube([(.12, .53, -.23), (.12, .53, .24), (.12, .0, .245)], .022, 4, 0, flat=.2, up=(0, 1, 0)), 'tomato', 'satin')
        for i in range(6): icicle(g, -.3 + .1 * i, .035, .235, g.u(.05, .12), .016)
        # bucket hat for the drip hose
        g.add(tube([(-.36, .1, -.05), (-.42, .08, .05), (-.42, -.14, .22), (-.4, -.24, .27)], .017, 7, 4), 'mint', 'satin')
    with g.at((-.36, 0, .34)): g.add(lathe([(0, .0), (.085, 0), (.115, .17), (.122, .175), (.112, .18), (.09, .1), (0, .1)], 14), 'mustard', 'satin'); g.add(cyl(.098, .01, .003, 14), 'ice', 'satin', (0, .13, 0)); g.add(torus(.115, .006, 12, 4, 180), 'silver', 'metal', (0, .17, 0), (-50, 0, 0))
    g.wire([(-.1, .6, -.17), (-.2, .4, -.32), (-.2, .07, -.4)], 'ink', .012); g.plug((-.2, .055, -.42), (0, 180, 0)); g.empty('smoke', (0, .95, 0))


def snowman(g):
    with g.at((-.01, 0, -.01), sc=.96): snowman_(g)


def snowman_(g):
    w = 'white'
    def lump(r, sy, seed):
        p = np.random.default_rng(seed).uniform(0, 6, 3); m = ball(1, seg=22, rows=14); return m.d(lambda x, y, z: tuple(r * k * (1 + .022 * math.sin(5 * x + p[0]) * math.sin(6 * y + p[1]) + .015 * math.sin(9 * z + p[2])) for k in (x, y * sy, z)))
    for x, z, r in ((-.3, .2, .16), (.3, .24, .15), (.12, .32, .13), (-.24, -.26, .16), (.28, -.2, .17)): g.add(ball(r, r * .4, r, 12, 6), w, pos=(x, r * .38, z))
    g.add(lump(.4, .9, 1), w, pos=(0, .33, 0), ang=80); g.add(lump(.29, .92, 2), w, pos=(0, .82, 0), ang=80); g.add(lump(.215, .95, 3), w, pos=(0, 1.2, 0), ang=80)
    with g.at((0, 0, 0), (0, 34, 0)):
        # belly fan
        with g.at((0, .37, .385), (-6, 0, 0)):
            g.add(lathe([(.2, -.1), (.255, .0), (.265, .05), (.25, .07), (.215, .06), (.2, 0)], 24), 'tomato', 'satin', rot=(90, 0, 0)); g.add(cyl(.215, .01, .002, 20), 'ink', pos=(0, 0, -.02), rot=(90, 0, 0)); g.rotor(.2, 6, 'mustard', 'spin_belly', (0, 0, .02), w=.9)
            for i in range(3): g.add(torus(.07 + .065 * i, .005, 18, 4), 'silver', 'metal', (0, 0, .068))
            for a in (0, 90): g.add(rod((-.23, 0, .068), (.23, 0, .068), .006, 4), 'silver', 'metal') if a == 0 else g.add(rod((0, -.23, .068), (0, .23, .068), .006, 4), 'silver', 'metal')
        for y, z, c in ((.76, .29, 'mint'), (.87, .287, 'mustard')): g.led((0, y, z - .01), c, .028)
        # face
        for x in (-.075, .075): g.add(ball(.027, .03, .018, 9, 6), 'ink', 'satin', (x, 1.25, .192))
        g.add(lathe([(.042, 0), (.03, .1), (0, .24)], 9), 'tomato', 'satin', (0, 1.19, .19), (84, 0, 0))
        g.add(lathe([(.035, 0), (.045, .06), (.055, .07), (.05, .08), (.03, .075), (.028, .02), (0, .02)], 12), 'steel', 'metal', (0, 1.095, .165), (84, 0, 0))
        for i in range(5): g.add(ball(g.u(.012, .02), seg=7, rows=5), w, pos=(g.u(.03), 1.09 + g.u(.02), .27 + .028 * i))
        for s in (-1, 1): g.add(tube([(s * .07, 1.32, .18), (s * .115, 1.305, .175)], .008, 5, 0), 'ink')
        # stick arms, one with a spanner
        g.add(tube([(-.26, .86, .02), (-.36, .95, .05), (-.44, 1.08, .06)], [.017, .014, .009], 6, 3), 'woodd'); g.add(tube([(-.37, .97, .05), (-.4, 1.09, .1)], [.01, .006], 5, 0), 'woodd'); g.add(tube([(.26, .86, .02), (.36, .86, .06), (.43, .95, .1)], [.017, .014, .01], 6, 3), 'woodd')
        with g.at((.42, .82, .1), (0, 0, -8)): g.add(ext([(-.015, 0), (.015, 0), (.015, .2), (.045, .24), (.045, .3), (.015, .265), (-.015, .265), (-.045, .3), (-.045, .24), (-.015, .2)], .016, .004), 'silver', 'metal')
        # scarf
        g.add(torus(.195, .046, 22, 7), 'teal', pos=(0, 1.035, 0), rot=(90, 0, 0)); g.add(sheet(1, 1, 3, 7, lambda u, v: (.1 + u * .05 + .02 * v, .9 + v * .13, .275 + .012 * math.sin(v * 6) - .0 * v)), 'teal')
        for i in range(3): g.add(box(.11, .02, .012, .003), 'mustard', pos=(.1 - .012 * i, .81 + .06 * i, .278))
    # traffic cone hat
    with g.at((.02, 1.365, -.02), (-6, 20, -8)):
        g.add(box(.3, .025, .3, .012), 'tomato', 'satin'); g.add(lathe([(.105, .02), (.082, .12)], 14), 'tomato', 'satin'); g.add(lathe([(.082, .12), (.058, .22)], 14), 'mustard', 'satin'); g.add(lathe([(.058, .22), (.024, .37), (0, .375)], 14), 'tomato', 'satin')
    g.add(tube([(-.2, .5, -.28), (-.36, .55, -.34), (-.42, .3, -.36), (-.25, .1, -.4)], .03, 8, 5), 'mint', 'satin'); g.plug((-.2, .06, -.42), (0, 180, 0)); g.empty('smoke', (0, 1.0, .1))


def tower_cool(g):
    g.add(box(1.8, .08, 1.8, .025), 'grey'); 
    H = 1.35; R_ = lambda t: .48 + .34 * ((t - .68) / .68) ** 2 * (1 if t < .68 else 1.4)
    pr = [(R_(t), .16 + H * t) for t in np.linspace(0, 1, 13)]; out = []
    m = lathe(pr, 32); n = 32
    m.C = np.array([lin('tomato') if (.72 <= (v[1] - .16) / H <= .92) else lin('cream') for v in m.V])
    # crisp stripes: build bands separately
    ts = [0, .12, .24, .36, .48, .58, .58, .66, .74, .74, .82, .9, .9, 1]
    for a, b, c in ((0, .58, 'cream'), (.58, .74, 'tomato'), (.74, .87, 'cream'), (.87, 1.0, 'tomato')):
        k = max(2, int((b - a) * 12)); g.add(lathe([(R_(t), .16 + H * t) for t in np.linspace(a, b, k + 1)], 32), c)
    top = .16 + H; r1 = R_(1); g.add(lathe([(r1, top), (r1 + .03, top + .01), (r1 + .03, top + .05), (r1 - .04, top + .05), (r1 - .06, top - .1)], 32), 'cream', 'satin')
    for i in range(16):   # legs
        a = 2 * math.pi * i / 16; b = a + .12 * (1 if i % 2 else -1); g.add(rod((.86 * math.sin(a), .07, .86 * math.cos(a)), (.8 * math.sin(b), .18, .8 * math.cos(b)), .025, 5), 'grey')
    g.add(cyl(.76, .02, .005, 24), 'teal', 'satin', (0, .08, 0))
    # pool on top
    g.add(M([(0, 0, 0)] + [((r1 - .05) * math.sin(a), .004 * math.sin(a * 6), (r1 - .05) * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 29)[:-1]], [(0, i + 1, (i + 1) % 28 + 1) for i in range(28)]), '5fc4bd', 'satin', (0, top - .005, 0), ao=.4)
    for r in (.3, .37): g.add(torus(r, .006, 26, 4), 'white', 'satin', (.02, top + .001, .02), (90, 0, 0))
    # His Majesty
    with g.at((.02, top - .05, .02), (0, 52, 0), 1.25):
        y = 'f5bd2e'
        g.add(blob([('s', (0, .1, -.02), (.17, .12, .2), y), ('s', (0, .27, .1), (.105, .1, .105), y), ('c', (0, .14, -.18), (0, .24, -.26), .06, .025, y), ('s', (.15, .13, -.03), (.04, .07, .12), y), ('s', (-.15, .13, -.03), (.04, .07, .12), y)], .022, .036), mat='satin', ang=80)
        g.add(blob([('s', (0, .25, .22), (.055, .018, .06), 'tomato'), ('s', (0, .235, .2), (.045, .015, .045), 'brick')], .006, .02), mat='satin')
        for x in (-1, 1): g.add(ball(.017, .022, .012, 8, 6), 'ink', 'satin', (x * .06, .3, .178), (0, x * 28, 0)); g.add(ball(.006, seg=5, rows=4), 'white', 'satin', (x * .063, .308, .19))
        # hard hat
        g.add(lathe([(.0, 0), (.125, 0), (.125, .012), (.1, .016), (.095, .05), (.06, .085), (0, .095)], 16), 'white', 'satin', (0, .325, .09), (6, 0, 0)); g.add(box(.02, .012, .16, .004, (1, 1, 4)).d(lambda x, yy, z: (x, yy + .1 - 3.6 * z * z * 1.6, z)), 'tomato', 'satin', (0, .318, .09))
    # ladder on the camera side
    with g.at((0, 0, 0), (0, 80, 0)):
        for x in (-.07, .07): g.add(tube([(x, .16 + H * t, R_(t) + .035) for t in np.linspace(0, 1, 9)] + [(x, top + .13, r1 + .02), (x, top + .1, r1 - .08)], .011, 5, 0), 'ink', 'satin')
        for i in range(12): t = (i + .5) / 12; g.add(rod((-.07, .16 + H * t, R_(t) + .035), (.07, .16 + H * t, R_(t) + .035), .008, 4), 'ink', 'satin')
    # fat pipe + valve + pump at the front
    with g.at((0, 0, 0), (0, 22, 0)):
        g.add(tube([(-.32, .3, .66), (-.34, .3, .8), (-.3, .2, .86), (.1, .2, .86), (.3, .2, .84), (.34, .3, .8), (.32, .34, .62)], .055, 10, 4), 'mint', 'satin'); g.add(torus(.09, .016, 14, 6), 'tomato', 'satin', (0, .36, .86), (90, 0, 0)); g.add(rod((0, .24, .86), (0, .37, .86), .014, 6), 'silver', 'metal'); g.add(rod((-.08, .36, .86), (.08, .36, .86), .01, 5), 'tomato', 'satin')
        for x in (-.12, .12): g.add(cyl(.075, .03, .008, 14), 'silver', 'metal', (x + .015, .2, .86), (0, 0, 90))
        g.gauge(.05, (.0, .2, .91), (0, 0, 0), 20)
        with g.at((0, .72, R_(.42) + .012), (-12, 0, 0)): g.add(box(.52, .24, .02, .008), 'mustard', 'satin'); g.text('NO', (0, .17, .013), .07, 'ink', w=.22); g.text('SWIMMING', (0, .075, .013), .062, 'ink', w=.2)
    for p in ((.5, .5), (-.5, .5)): pass
    g.plug((-.4, .13, -.86), (0, 180, 0)); g.empty('smoke', (0, top + .15, -.15))


# ================= COMFY =================
def coffee(g):
    # tiny table, colossal machine
    g.add(box(.9, .05, .7, .015), 'woodl', 'satin', (0, .32, 0))
    for x in (-.38, .38):
        for z in (-.28, .28): g.add(rod((x, .33, z), (x * 1.06, 0, z * 1.1), .03, 7, .02), 'woodd', 'satin')
    with g.at((0, .37, -.04)):
        g.add(box(.82, .08, .54, .02), 'ink', 'satin'); g.add(box(.76, .015, .5, .004), 'silver', 'metal', (0, .078, .01))
        for i in range(12): g.add(box(.02, .006, .2, .001, (1, 1, 1)), 'ink', pos=(-.33 + .06 * i, .092, .14))
        g.add(box(.82, .5, .26, .05), 'tomato', 'satin', (0, .06, -.13)); g.add(box(.86, .2, .5, .06), 'tomato', 'satin', (0, .42, -.02)); 
        for y in (.44, .59): g.add(box(.875, .02, .515, .008), 'gold', 'metal', (0, y, -.02))
        g.text('BEAN 9000', (-.0, .527, .236), .07, 'cream', w=.2, wob=.02)
        for i, x in enumerate((-.26, 0, .26)):   # group heads
            g.add(cyl(.06, .08, .015, 14), 'silver', 'metal', (x, .35, .12)); g.add(cyl(.066, .035, .01, 14), 'silver', 'metal', (x, .315, .12)); g.add(rod((x, .33, .17), (x + .01, .315, .3), .02, 7, .024), 'ink', 'satin'); g.add(tube([(x, .32, .12), (x, .285, .12)], .012, 6, 0), 'silver', 'metal')
        # one very small cup
        with g.at((.0, .093, .12)): g.add(cyl(.05, .01, .004, 12), 'white', 'satin'); g.add(lathe([(0, .01), (.018, .01), (.032, .045), (.028, .045), (.02, .02), (0, .02)], 12), 'white', 'satin'); g.add(torus(.012, .004, 8, 4), 'white', 'satin', (.036, .03, 0)); g.add(cyl(.028, .003, .001, 10), 'woodd', 'satin', (0, .037, 0)); g.add(rod((0, .28, 0), (0, .04, 0), .004, 5), 'woodd', 'satin')
        # steam wand
        g.add(tube([(.36, .42, .2), (.4, .3, .26), (.38, .16, .24)], .01, 6, 3), 'silver', 'metal')
        # boiler dome with plumbing
        with g.at((-.12, .62, -.04)):
            g.add(lathe([(.2, 0), (.215, .02), (.215, .2), (.2, .3), (.14, .38), (.05, .42), (.045, .46), (0, .46)], 22), 'gold', 'metal'); g.add(lathe([(.217, .05), (.225, .06), (.217, .07)], 22), 'copper', 'metal'); g.add(lathe([(.217, .17), (.225, .18), (.217, .19)], 22), 'copper', 'metal')
            g.add(blob([('c', (0, .47, 0), (0, .56, .01), .045, .035, 'cream'), ('s', (0, .61, .02), (.034, .034, .038), 'cream'), ('c', (.04, .52, -.02), (.15, .6, -.06), .03, .01, 'cream'), ('c', (-.04, .52, -.02), (-.15, .6, -.06), .03, .01, 'cream')], .014, .022), mat='satin'); g.add(lathe([(.014, 0), (0, .04)], 6), 'tomato', 'satin', (0, .605, .05), (90, 0, 0))   # pigeon finial
            with g.at(rot=(0, 30, 0)): g.gauge(.075, (0, .12, .205), (0, 0, 0), 70, 'silver')
        with g.at((.24, .62, -.04)): g.add(cyl(.11, .22, .02, 16), 'copper', 'metal'); g.add(lathe([(.1, .22), (.06, .28), (.03, .29), (.03, .36), (.05, .38), (0, .38)], 14), 'copper', 'metal'); g.gauge(.055, (.0, .1, .1), (0, 10, 0), -20, 'silver')
        g.add(tube([(-.08, .98, -.04), (.03, 1.05, -.1), (.16, 1.03, -.1), (.24, .95, -.04)], .02, 8, 4), 'silver', 'metal'); g.add(tube([(.34, .75, -.04), (.44, .74, -.04), (.45, .5, -.05), (.41, .3, -.05)], .018, 7, 4), 'copper', 'metal'); g.add(torus(.045, .01, 10, 5), 'tomato', 'satin', (.445, .66, .0), (0, 60, 0))
        for i, c in enumerate(('mint', 'mustard', 'tomato')): g.led((.3 + .035 * i, .47, .232), c, .012)
        # spare cups warming, stacked badly
        g.empty('smoke', (.24, 1.0, 0))
    g.wire([(-.2, .45, -.33), (-.3, .3, -.38), (-.2, .07, -.4)], 'ink', .012); g.plug((-.2, .06, -.42), (0, 180, 0))


def board(g):
    # easel
    for x in (-.36, .36): g.add(rod((x, .0, .16), (x * .7, 1.62, -.08), .024, 7), 'wood', 'satin')
    g.add(rod((0, 0, -.4), (0, 1.5, -.1), .022, 7), 'woodd', 'satin'); g.add(box(.86, .04, .1, .01), 'wood', 'satin', (0, .5, .13))
    with g.at((0, .54, .115), (-8.5, 0, 0)):
        W, H = .92, .9
        g.add(box(W - .04, H - .04, .02, .004, .1), 'e3b57e', pos=(0, .02, 0), ao=.55)
        for y in (0, H - .05): g.add(box(W, .05, .045, .012), 'woodd', 'satin', (0, y, 0))
        for x in (-1, 1): g.add(box(.05, H, .045, .012), 'woodd', 'satin', (x * (W / 2 - .025), 0, 0))
        z = .013
        def card(x, y, w, h, c, r=0):
            g.add(box(w, h, .008, .002, (1, 1, 1), cen=True), c, pos=(x, y, z), rot=(0, 0, r))
        def pin(x, y, c='tomato'): g.add(ball(.017, seg=8, rows=5), c, 'satin', (x, y, z + .02))
        # toaster portrait
        card(-.27, .7, .22, .2, 'cream', 5)
        with g.at((-.27, .69, z + .006), (0, 0, 5)): g.add(box(.13, .085, .012, .005, (1, 1, 1), cen=True), 'silver', 'satin'); g.add(box(.09, .04, .016, .002, (1, 1, 1), cen=True), mat='glow_mint', pos=(0, 0, .002)); g.add(box(.04, .04, .01, .004, (1, 1, 1), cen=True), 'wood', pos=(0, .055, 0))
        # moon
        card(.27, .72, .2, .2, 'navy', -6); g.add(cyl(.06, .008, .002, 16), 'mustard', pos=(.27, .72, z + .004), rot=(90, 0, 0)); 
        # chart going up, then off the paper
        card(.24, .24, .26, .22, 'white', 4); g.add(tube([(.14, .18, z + .009), (.2, .2, z + .009), (.24, .19, z + .009), (.29, .27, z + .009), (.34, .4, z + .009)], .008, 4, 0), 'tomato'); g.add(M([(.31, .385, z + .01), (.375, .385, z + .01), (.35, .44, z + .01)], [(0, 1, 2)]), 'tomato'); g.add(tube([(.14, .32, z + .008), (.135, .16, z + .008), (.35, .17, z + .008)], .005, 4, 0), 'ink')
        # pigeon suspect
        card(-.29, .22, .19, .22, 'mint', -4)
        with g.at((-.29, .21, z + .006), (0, 0, -4)): g.add(ball(.05, .04, .008, 12, 6), 'grey', pos=(.01, -.02, 0), rot=(0, 0, 25)); g.add(ball(.026, .026, .009, 10, 6), 'plum', pos=(-.03, .04, 0)); g.add(M([(-.05, .045, .006), (-.05, .032, .006), (-.078, .036, .006)], [(0, 1, 2)]), 'mustard'); g.add(ball(.006, .006, .004, 6, 4), 'white', pos=(-.034, .045, .009))
        g.note((.02, .49, z), (0, 0, -5), .27, 'white'); g.text('A.I.', (.015, .505, z + .012), .13, 'ink', (0, 0, -5), w=.24)
        g.note((.03, .77, z), (0, 0, 8), .12, 'pink', '$'); g.note((-.02, .13, z), (0, 0, 10), .12, 'mint', 'NAP'); g.note((-.35, .46, z), (0, 0, 4), .1, 'pink', '!')
        N = [(-.27, .79), (.27, .81), (.03, .605), (-.29, .32), (.24, .34), (.03, .82), (-.02, .185), (-.35, .5)]
        for p in N: pin(*p)
        for a, b in ((0, 2), (1, 2), (3, 2), (4, 2), (5, 0), (5, 1), (6, 3), (6, 4), (7, 0), (7, 3)):
            A, B = N[a], N[b]; m = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2 - .012); g.wire([(*A, z + .028), (*m, z + .026), (*B, z + .028)], 'tomato', .006, 4, 2)
        g.wire([(.24, .34, z + .03), (.36, .1, .04), (.4, -.04, .07), (.37, -.2, .06)], 'tomato', .006, 4, 4); g.add(ball(.05, seg=11, rows=7), 'tomato', pos=(.37, -.245, .06))
    # lamp clipped on top
        g.add(tube([(-.3, H, 0), (-.32, H + .12, -.01), (-.22, H + .17, .1)], .01, 6, 4), 'ink', 'satin'); g.add(lathe([(.02, 0), (.03, .02), (.08, .1), (.075, .1), (.0, .07)], 14), 'teal', 'satin', (-.23, H + .18, .09), (125, 20, 0)); g.add(ball(.035, seg=8, rows=6), mat='glow_mustard', pos=(-.205, H + .125, .15))
    g.wire([(-.2, 1.4, -.06), (-.24, .9, -.14), (-.2, .3, -.3), (-.2, .06, -.4)], 'ink', .01); g.plug((-.2, .055, -.42), (0, 180, 0)); g.empty('smoke', (0, 1.3, 0))


def beanbag(g):
    with g.at((0, 0, 0), sc=.975): beanbag_(g)


def beanbag_(g):
    from items_a import pad
    yaw = math.radians(38)
    def f(x, y, z):
        """a sphere that has given up: low seat towards the camera, slumped back behind it"""
        y2 = (y + 1) / 2; rr = math.sqrt(max(0, 1 - abs(y) ** 2.8)); a = math.atan2(x, z); q = math.hypot(x, z) + 1e-9
        X, Z = .44 * rr * x / q, .44 * rr * z / q
        fr = (X * math.sin(yaw) + Z * math.cos(yaw)) / .44; bk = 1 / (1 + math.exp(5.5 * (fr + .12)))
        k = 1 - .25 * y2 * bk; X *= k; Z *= k; o = .27 * y2 ** 1.5; X -= o * math.sin(yaw); Z -= o * math.cos(yaw); X *= .97
        sd = (X * math.cos(yaw) - Z * math.sin(yaw)) / .44; h = .33 + .5 * bk - .06 * math.exp(-((fr - .25) ** 2 + sd ** 2) / .16) + .02 * math.sin(4 * a + 1)
        X *= 1 + .02 * math.sin(5 * a) * (1 - y2); return X, h * y2 ** .8, Z
    m = ball(1, seg=36, rows=22); A = [math.atan2(v[0], v[2]) for v in m.V]; pole = [abs(v[1]) > .9999 for v in m.V]; F0 = m.F; m.d(f)
    parts = {0: [], 1: []}; sec = math.pi / 3
    for q in F0:
        a = [A[i] for i in q if not pole[i]]; a = math.atan2(np.mean(np.sin(a)), np.mean(np.cos(a))); parts[int(math.floor((a + sec / 2) / sec)) % 2].append(q)
    # normals come from the whole bag so the panels meet softly
    g.add(M(m.V, parts[0]), 'teal', ang=80, jit=0); g.add(M(m.V, parts[1]), mix('teal', 'leafd', .55), ang=80, jit=0)
    for i in range(6):
        a = -sec / 2 + i * sec; P = np.array([f(math.sqrt(1 - y * y) * math.sin(a), y, math.sqrt(1 - y * y) * math.cos(a)) for y in np.linspace(-.85, .985, 18)])
        n = P - [0, .15, 0]; n /= np.linalg.norm(n, axis=1)[:, None]; g.add(tube(P + n * .004, .01, 5, 0), 'mustard')
    top = np.array(f(0, 1, 1e-6)); g.add(torus(.035, .012, 12, 5), 'mustard', pos=tuple(top + [0, .025, 0]), rot=(0, 40, 0))
    # tape over the leak, beans escaping
    with g.at(rot=(0, 74, 0)):
        for r in (28, -32): g.add(box(.2, .055, .008, .002, (3, 1, 1), cen=True).d(lambda x, y, z: (x, y, z - 1.1 * x * x)), 'silver', 'satin', (0, .17, .452), (-4, 0, r))
        for i in range(18): g.add(ball(.014, seg=6, rows=4), 'white', pos=(g.u(.1), .012 + (0 if i > 4 else .018), .465 + g.u(0, .02)))
    with g.at((.12, .335, .16), (-66, 38, 8), 1.15): pad(g, 'tomato')
    # the hoodie-shaped guest left a book on the back
    a_ = yaw - 1.9; q = lambda a, y: np.array(f(math.sqrt(1 - y * y) * math.sin(a), y, math.sqrt(1 - y * y) * math.cos(a)))
    p = q(a_, .72); n = np.cross(q(a_, .8) - p, q(a_ + .15, .72) - p); n /= np.linalg.norm(n); n *= 1 if n[1] > 0 else -1
    with g.at(m=aim(p + n * .03, p + n)):
        for s_ in (-1, 1): g.add(box(.13, .012, .18, .003), 'mint', 'satin', (s_ * .062, 0, 0), (0, 0, s_ * -14)); g.add(box(.12, .012, .165, .003), 'white', pos=(s_ * .06, -.011, 0), rot=(0, 0, s_ * -14))
    # popcorn + gamepad + a crumpled nap
    with g.at((.3, 0, .37), (0, 20, 4), .9):
        g.add(lathe([(0, 0), (.055, 0), (.08, .16), (.074, .16), (0, .13)], 12), 'white'); 
        for i in range(6): a = i * math.pi / 3; g.add(M([(.0565 * math.sin(a - .2), .003, .0565 * math.cos(a - .2)), (.0565 * math.sin(a + .2), .003, .0565 * math.cos(a + .2)), (.081 * math.sin(a + .2), .157, .081 * math.cos(a + .2)), (.081 * math.sin(a - .2), .157, .081 * math.cos(a - .2))], [(0, 1, 2, 3)]), 'tomato')
        for i in range(14): g.add(ball(g.u(.018, .027), seg=6, rows=4), g.rng.choice(['white', 'cream', 'f7d98a']), pos=(g.u(.05), .16 + g.u(0, .035), g.u(.05)))
    g.empty('plug', (-.2, .05, -.46)); g.empty('smoke', (0, .6, 0))


def potted(g):
    # pot
    g.add(lathe([(0, 0), (.15, 0), (.21, .27), (.235, .27), (.235, .33), (.205, .33), (.19, .28), (0, .28)], 20), 'brick', 'matte', (-.08, .03, .05)); g.add(lathe([(0, 0), (.2, 0), (.22, .035), (.2, .035), (0, .02)], 20), 'cream', 'satin', (-.08, 0, .05)); g.add(ball(.19, .03, .19, 14, 5), 'woodd', pos=(-.08, .305, .05))
    with g.at((-.08, .18, .05), (0, 42, 0)):  # brave little face on the pot
        for x in (-.05, .05): g.add(tube([(x - .022, .0, .197 - 0 * x), (x, -.012, .199), (x + .022, .0, .197)], .007, 5, 2), 'ink')
        g.add(tube([(-.025, -.055, .185), (0, -.045, .187), (.025, -.055, .185)], .006, 5, 2), 'ink')
    # drooping stalk with sad leaves
    st = [(-.08, .3, .05), (-.1, .55, .02), (-.05, .82, .02), (.06, .93, .08), (.14, .86, .16)]; g.add(tube(st, [.026, .022, .018, .014, .01], 8, 5), 'leaf')
    def leaf(p, yaw, L, w, droop, c):
        def f(u, v): t = (v + 1) / 2; ww = w * math.sin(math.pi * min(1, t * .93 + .05)) ** .8; a = droop * t; return u * ww, L * (math.sin(.5 - a) * t if True else 0) + abs(u) * ww * .3, L * t * math.cos((.5 - a) * .8)
        g.add(sheet(1, 1, 4, 7, f), c, 'satin', p, (0, yaw, 0), ang=80); g.add(tube([np.array(f(0, v)) + [0, .004, 0] for v in np.linspace(-1, .9, 6)], [.008, .003], 4, 0), 'mint', pos=p, rot=(0, yaw, 0))
    for p, y, L, w, d, c in (((-.1, .5, .02), -80, .36, .085, 1.7, 'leaf'), ((-.1, .58, .02), 60, .36, .09, 1.6, 'leafd'), ((-.09, .68, .02), 170, .3, .075, 1.5, 'leaf'), ((-.06, .8, .02), -40, .33, .08, 1.9, 'leafd'), ((.02, .92, .05), 100, .27, .07, 1.8, 'leaf'), ((.13, .87, .15), 40, .24, .065, 1.9, 'c9a83e'), ((-.09, .45, .03), 10, .28, .075, 1.4, 'leaf')): leaf(p, y, L, w, d, c)
    with g.at((-.103, .5, .02), (0, 30, 4)): g.add(cyl(.032, .05, .008, 9), 'pink'); g.add(rod((-.03, -.1, -.035), (-.03, .2, -.02), .011, 5), 'woodl'); g.add(cyl(.034, .02, .006, 9), 'white', pos=(0, .015, 0))


def plant(g):
    with g.at((-.04, 0, .1), sc=1.22): potted(g)
    # drip stand
    x, z = .3, -.3
    for i in range(4): a = i * math.pi / 2 + .5; g.add(rod((x, .07, z), (x + .13 * math.cos(a), .035, z + .13 * math.sin(a)), .012, 5), 'silver', 'metal'); g.add(ball(.022, seg=8, rows=5), 'ink', pos=(x + .13 * math.cos(a), .022, z + .13 * math.sin(a)))
    g.add(rod((x, .06, z), (x, 1.46, z), .013, 7), 'silver', 'metal'); g.add(tube([(x - .13, 1.42, z), (x - .12, 1.4, z), (x - .03, 1.46, z), (x + .03, 1.46, z), (x + .12, 1.4, z), (x + .13, 1.42, z)], .01, 6, 2), 'silver', 'metal')
    with g.at((x - .11, 1.14, z + .01), (0, 25, 0)): g.add(box(.18, .24, .07, .032), 'ice', 'satin'); g.add(box(.165, .13, .074, .03), '7cc4e0', 'satin', (0, .01, 0)); g.text('H2O', (0, .165, .04), .05, 'navy', w=.22); g.add(cyl(.016, .06, .004, 7), 'mint', 'satin', (0, -.055, 0))
    g.wire([(x - .11, 1.09, z + .01), (x - .1, .86, z + .06), (x - .06, .62, .0), (.12, .5, .12), (-.02, .46, .14), (-.08, .39, .13)], 'ice', .009, 5, 5)
    # heart monitor
    with g.at((.315, 0, -.02), (0, 14, 0)):
        g.add(box(.3, .3, .22, .025), 'cream', 'satin'); g.add(box(.25, .17, .01, .003), 'ink', 'satin', (0, .105, .11)); g.add(tube([(-.11, .185, .119), (-.05, .185, .119), (-.03, .235, .119), (-.005, .13, .119), (.02, .205, .119), (.035, .185, .119), (.11, .185, .119)], .006, 4, 0), mat='glow_mint'); g.led((-.09, .055, .112), 'tomato', .016); g.led((-.04, .055, .112), 'mustard', .016); g.add(cyl(.024, .02, .006, 9), 'teal', 'satin', (.08, .055, .11), (90, 0, 0)); g.add(tube([(-.09, .3, 0), (-.08, .345, 0), (.08, .345, 0), (.09, .3, 0)], .011, 6, 2), 'ink', 'satin')
    g.wire([(.2, .25, .06), (.14, .36, .12), (.06, .5, .2), (-.1, .62, .2), (-.16, .6, .13)], 'tomato', .007, 4)
    g.wire([(.27, .1, -.1), (.1, .03, -.3), (-.2, .04, -.38)], 'ink', .011); g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, .7, 0))


def router(g):
    # camera tripod-ish legs out of broomsticks
    for a in (30, 150, 270): t = math.radians(a); g.add(rod((.04 * math.sin(t), .56, .04 * math.cos(t)), (.38 * math.sin(t), 0, .38 * math.cos(t)), .018, 7), ['tomato', 'woodl', 'teal'][a // 120], 'satin')
    g.add(cyl(.09, .05, .015, 14), 'ink', 'satin', (0, .54, 0)); g.tape((0, .52, .075), (90, 0, 0), .16, .05)
    with g.at((0, .59, 0), (0, 12, 0)):
        g.add(box(.62, .1, .34, .035), 'ink', 'satin'); g.add(box(.56, .02, .28, .008), 'plum', 'satin', (0, .092, 0))
        for i in range(6): g.led((-.2 + .055 * i, .045, .172), ['mint', 'mint', 'mustard', 'mint', 'tomato', 'mint'][i], .014)
        g.text('WI-FI?', (.0, .06, .0), .01, 'cream') if 0 else None
        # antennas: real, real, fork, coat hanger
        for x, r in ((-.27, 16), (.27, -14)):
            with g.at((x, .07, -.14), (-6, 0, r)): g.add(cyl(.02, .05, .006, 8), 'ink', 'satin'); g.add(tube([(0, .04, 0), (0, .4, 0)], [.015, .011], 7, 0), 'ink', 'satin'); g.add(ball(.022, seg=8, rows=5), 'tomato', 'satin', (0, .4, 0)); g.add(ext([(-.05, 0), (.05, 0), (.05, .08), (-.05, .08)], .008, .003), 'silver', 'metal', (0, .28, 0)) if x > 0 else g.tape((0, .2, .014), (90, 0, 0), .06, .05)
        with g.at((-.2, .1, .08), (12, 20, 12)):   # fork
            g.add(tube([(0, 0, 0), (0, .16, 0), (0, .2, .0)], [.012, .007, .012], 6, 2), 'silver', 'metal'); g.add(box(.06, .02, .012, .005), 'silver', 'metal', (0, .2, 0)); [g.add(box(.009, .09, .009, .003, (1, 1, 1)), 'silver', 'metal', (-.024 + .016 * i, .21, 0)) for i in range(4)]
    # the dish: colander with a foil lining, on a slow swivel
    g.add(rod((.02, .68, -.06), (.02, 1.08, -.06), .02, 7), 'silver', 'metal')
    with g.node('spinY_dish', (.02, 1.06, -.06), (0, 40, 0)):
        g.add(ball(.045, seg=10, rows=6), 'tomato', 'satin')
        with g.at((0, .1, .02), (50, 0, 0), .84):
            R1 = .3; pr = [(R1 * math.sin(t), .2 - .2 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)]
            g.add(lathe(pr, 24), 'mint', 'satin', (0, -.03, 0), ang=80); g.add(lathe([(R1, 0), (R1 + .035, .005), (R1 + .035, .02), (R1 - .015, .02)], 24), 'mint', 'satin', (0, .165, 0))
            rg = np.random.default_rng(2); inn = lathe([(r * .95, y + .012) for r, y in pr][::-1], 20); inn.V *= 1 + rg.uniform(-.025, .025, (len(inn.V), 1)); g.add(inn, 'white', 'metal', (0, -.03, 0), ang=12)
            for k, (n, t) in enumerate(((7, .55), (12, .95), (16, 1.3))):
                for i in range(n): a = 2 * math.pi * i / n + k * .2; p = np.array([(R1 + .002) * math.sin(t) * math.sin(a), .17 - .2 * math.cos(t), (R1 + .002) * math.sin(t) * math.cos(a)]); q = p - [0, .17, 0]; q = q / [R1 * R1, .04, R1 * R1]; q /= np.linalg.norm(q); g.add(cyl(.016, .004, .001, 6), 'ink', mx=aim(p, p + q))
            for s in (-1, 1): g.add(tube([(s * .32, .175, -.06), (s * .4, .185, -.05), (s * .4, .185, .05), (s * .32, .175, .06)], .013, 6, 2), 'mint', 'satin')
            # feed horn = wooden spoon holding a sweetcorn tin
            for a in (0, 120, 240): t = math.radians(a); g.add(rod((.27 * math.sin(t), .17, .27 * math.cos(t)), (.02 * math.sin(t), .36, .02 * math.cos(t)), .008, 5), 'woodl')
            g.add(cyl(.05, .09, .01, 12), 'mustard', 'satin', (0, .33, 0)); g.led((0, .425, 0), 'tomato', .02, (-90, 0, 0))
    g.wire([(.02, 1.06, -.1), (-.1, .9, -.2), (-.1, .7, -.16)], 'tomato', .01); g.wire([(-.1, .64, -.18), (-.2, .5, -.3), (-.22, .2, -.3), (-.2, .06, -.4)], 'ink', .011)
    g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, .72, .05))


def trophy(g):
    # three plinth tiers, columns, and a bowler who has been rebranded
    g.add(box(.8, .12, .62, .025), 'woodd', 'satin'); g.add(box(.68, .22, .5, .02), 'wood', 'satin', (0, .12, 0)); g.add(box(.74, .04, .56, .014), 'gold', 'metal', (0, .34, 0))
    with g.at((0, .23, .252)): g.add(box(.52, .16, .014, .006, cen=True), 'gold', 'metal'); g.text('BOWLING', (0, .038, .01), .055, 'brick', w=.2, wob=.0); g.add(tube([(-.2, .03, .012), (-.05, .05, .012), (.05, .03, .012), (.2, .05, .012)], .008, 4, 0), 'tomato'); g.text('BEST A.I.', (0, -.038, .011), .07, 'ink', w=.26, wob=.05)
    for x in (-.24, .24):
        g.add(lathe([(0, 0), (.06, 0), (.06, .025), (.042, .04), (.038, .38), (.055, .4), (.055, .42), (0, .42)], 14), 'tomato', 'satin', (x, .38, 0)); g.add(cyl(.05, .02, .005, 12), 'gold', 'metal', (x, .38, 0))
        # bowling pin wearing a wire antenna = "robot"
        g.add(lathe([(0, 0), (.035, 0), (.058, .08), (.055, .12), (.026, .2), (.024, .22), (.034, .26), (.03, .29), (0, .305)], 12), 'white', 'satin', (x, .85, 0)); [g.add(lathe([(.0275, 0), (.0285, .004), (.0275, .008)], 12), 'tomato', 'satin', (x, .85 + y, 0)) for y in (.205, .222)]
        for s in (-1, 1): g.add(ball(.008, seg=6, rows=4), 'ink', 'satin', (x + s * .012 + .01, .85 + .262, .031))
        g.add(rod((x, 1.15, 0), (x, 1.2, 0), .004, 4), 'silver', 'metal'); g.led((x, 1.2, 0), 'tomato', .014, (-90, 0, 0))
    g.add(box(.66, .05, .3, .015), 'gold', 'metal', (0, .8, 0)); g.add(cyl(.09, .42, .02, 16), 'woodd', 'satin', (0, .38, 0)); g.add(lathe([(.09, .5), (.12, .53), (.12, .62), (.09, .65)], 16), 'gold', 'metal')
    # figure, mid-bowl
    with g.at((-.02, .85, .0), (0, 60, 0), 1.18):
        k = 'e9b13e'
        g.add(blob([('s', (0, .5, .06), (.062, .07, .064), k), ('c', (0, .26, -.02), (0, .4, .03), .055, .068, k), ('c', (.03, .25, -.02), (.05, .13, .08), .042, .034, k), ('c', (.05, .13, .08), (.05, .02, .05), .032, .026, k), ('s', (.05, .015, .085), (.032, .02, .055), k), ('c', (-.03, .25, -.03), (-.05, .15, -.13), .042, .032, k), ('c', (-.05, .15, -.13), (-.03, .1, -.25), .03, .022, k), ('s', (-.03, .08, -.27), (.026, .04, .024), k),
                    ('c', (-.06, .4, .03), (-.12, .28, -.05), .028, .024, k), ('c', (-.12, .28, -.05), (-.13, .24, -.17), .023, .022, k), ('c', (.06, .4, .03), (.17, .42, .06), .028, .022, k), ('c', (.17, .42, .06), (.24, .5, .08), .021, .02, k)], .011, .021), mat='metal', ang=80)
        g.add(ball(.072, seg=14, rows=9), 'teal', 'satin', (-.13, .2, -.22)); 
        # cardboard robot mask
        with g.at((0, .5, .075), (6, 0, 0)): g.add(box(.17, .15, .1, .008, (1, 1, 1), cen=True), 'card'); g.add(box(.13, .05, .006, .002, (1, 1, 1), cen=True), mat='glow_mint', pos=(0, .015, .051)); g.add(box(.08, .012, .006, .002, (1, 1, 1), cen=True), 'ink', pos=(0, -.04, .051)); g.add(rod((0, .07, 0), (.0, .13, 0), .006, 5), 'silver', 'metal'); g.add(ball(.016, seg=7, rows=5), 'tomato', 'satin', (0, .135, 0))
    # paint tin and drips: fresh rebrand
    for x, l in ((-.31, .1), (.3, .12)): g.add(tube([(x, .345, .284), (x, .345 - l, .284 if l < .04 else .262)], [.012, .016], 6, 0), 'gold', 'metal')
    with g.at((-.385, 0, .405)): g.add(cyl(.075, .13, .008, 14), 'silver', 'metal'); g.add(cyl(.066, .008, .002, 14), 'gold', 'metal', (0, .125, 0)); g.add(tube([(.05, .13, .05), (.056, .1, .056), (.058, .05, .058)], [.014, .012, .015], 6, 0), 'gold', 'satin'); g.add(rod((-.02, .1, 0), (-.1, .25, -.03), .012, 6), 'tomato', 'satin')
    g.wire([(-.2, .2, -.25), (-.24, .12, -.36), (-.2, .06, -.4)], 'ink', .01); g.plug((-.2, .055, -.42), (0, 180, 0)); g.empty('smoke', (0, 1.3, 0))
