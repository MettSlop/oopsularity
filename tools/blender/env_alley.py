"""1. The alley: bins behind a kebab shop. Rain, violet night, pink and green neon on wet stone, one warm door
and somebody's cardboard house."""
from env_props import *
PAL.update(teal='#2b46a8', mint='#5dffa6', cream='#e6dcff', mustard='#ffc04a', tomato='#ff3d92', card='#9a7f96', paper='#ece4ff', plum='#4a2f78', ink='#171030')
E = Env('alley', 7, 6)
E.glow('glow_tomato', '#ff1f8f', 16, '#ffa8d8'); E.glow('glow_mint', '#1fff84', 13, '#a6ffcc'); E.glow('glow_shop', '#ff5fb0', 2.6, '#ff8fcb'); E.glow('glow_lilac', '#a98bff', 8, '#d9c8ff'); E.glow('glow_mustard', '#ffa030', 6, '#ffc766')
palette(E, .2, teal='#2a45a6', dteal='#1c2a72', cream='#cfc4ee', white='#dcd6f4', mint='#46c98f', mustard='#d99a3a', tomato='#e02f7c', brickc='#4d3673', card='#a58097', card2='#866583', wood='#75557f', wood2='#523c6b', copper='#8a6bb8', concrete='#5d5a8a', rust='#6d3a66',
        plum='#4f3a80', bag='#231c42', bag2='#33408a', soil='#2c1f45', green='#2f8a66', leaf='#3fae78', pink='#e87ab8', blue='#4a5fc4', steel='#8486b0', dsteel='#3f3d68', glass='#2a3578')
X0, X1, Z0, Z1 = -5.0, 4.2, -4.5, 3.8; W, D = X1-X0, Z1-Z0; H = 3.3
E.info.update(crumb=[0, 0], door=[0.9, -3.3], sky='#150c33', key='#c9a6ff', fill='#4b4fe0', keyI=2.3, fillI=1.7, ground='#3a2470', keyPos=[6, 9, 2.5], look=[-.3, .3, -.3], dist=18.5)

# ---- ground: 1 m slabs, puddles, chalk, paw prints
p = Paint('alley_floor', W, D, 150, '#5b5a86', .3); fx, fz = lambda x: x-X0, lambda z: z-Z0
p.tiles(1, 1, .016, '#221b46', .7, cvar=.08, rvar=.08, bevel=.03, z=1, alt='#5a4f8c', altk=.5, x0=.5, y0=.5, wob=.02); p.var(.12, .5); p.var(.09, .06)
p.tint(np.clip(p.noise(.9)-.55, 0, 1)*1.8, '#2f2a5c', .6)
p.r += (p.noise(1.3)-.5)*.16; p.z += p.noise(.05, 3)*.3      # soaked: everything shines a bit
for a in ((1.2, 5.6, .9, 20), (6.9, 3.0, 1.1, 130), (4.6, 6.9, .8, -30), (7.7, 6.6, 1.0, 200), (2.8, 3.1, .7, 60)): p.crack(*a)
p.rect(8.72, .2, .1, D-.3, 'mustard', .75, wear=.42); p.rect(8.92, .2, .1, D-.3, 'mustard', .75, wear=.42)           # yellow lines nobody obeys
p.blob(fx(.9), fz(-2.7), .7, '#231a44', .4, .2, edge=3)                                                                     # kebab grease
PUD = ((2.35, .9, .72), (2.95, 1.55, .5), (-1.1, 2.15, .66), (-1.9, 2.55, .42), (-3.15, .75, .5), (3.3, -2.3, .5), (-3.45, -.45, .42), (.7, -1.5, .55), (-1.7, -1.6, .6), (1.0, 3.2, .4))
for x, z, r in PUD: p.blob(fx(x), fz(z), r, '#191442', .85, .02, -1.6, ragged=.42, edge=12)
rn = random.Random(6)          # rain rings in the puddles
for x, z, r in PUD:
    for i in range(3):
        a, q = rn.uniform(0, 6.28), rn.uniform(0, .5)*r; cx, cz = fx(x+q*math.cos(a)), fz(z+q*math.sin(a)); R0 = rn.uniform(.05, .14)
        for k in (1, .55): p.line([(cx+R0*k*math.cos(t), cz+R0*k*math.sin(t)) for t in np.linspace(0, 6.283, 22)], .012, '#8f86e0', .35, z=.8)
pawtrail(p, [(fx(-3.6), fz(.9)), (fx(-2.2), fz(1.3)), (fx(-.4), fz(.6)), (fx(.4), fz(-1.2)), (fx(.8), fz(-3))], c='#1a1338', k=.5, s=.085)
p.text('PLAN', fx(.55), fz(2.2), .34, 'cream', 'hand', wob=7, k=.85, wear=.04); p.line([(fx(.1), fz(2.47)), (fx(1.0), fz(2.44))], .03, 'cream', .8, wear=.2)
p.text('1. toaster\n2. ???\n3. big', fx(.6), fz(2.93), .23, 'cream', 'hand', wob=6, k=.85, wear=.03)
E.mat('floor', img=p.save(), grime=0, bumpk=.8, bdist=.02)
with E.obj('floor'): E.ground(X0, Z0, X1, Z1, 0, 'floor', dens=1.15)
T_ = .5; E.mat('earth', '#4b3580', .9, var=.25, bump=.2, grime=0); E.mat('earth2', '#33265f', .9, var=.25, bump=.2, grime=0)
slab(E, X0-T_, Z0-T_, X1+.12, Z1+.12, [(.14, 'concrete', 0), (.34, 'earth', .05), (.4, 'earth2', .02), (.22, 'dteal', .16)], y=-.02)
E.ground(X0, Z1-.03, X1+.1, Z1+.1, -.004, 'concrete'); E.ground(X1-.03, Z0, X1+.1, Z1-.03, -.004, 'concrete')
with E.at(X1+.09, 0, 0, ry=90):   # things in the soil, right side
    for a, y, r in ((-2.6, -.36, .1), (-1.1, -.3, .07), (.7, -.4, .12), (2.4, -.33, .08)): E.ball(a, y, 0, r, 'concrete', 7, 5, sy=.7)
    E.tube([(-3.6, -.28, .0), (1.9, -.28, .0)], .055, 'copper')
with E.at(0, 0, Z1+.09):          # front side: buried history
    for a, y, r in ((-4.4, -.36, .09), (-3.1, -.3, .12), (-.3, -.42, .08), (1.6, -.31, .1), (3.6, -.37, .13)): E.ball(a, y, 0, r, 'concrete', 7, 5, sy=.7)
    with E.at(-1.9, -.4, 0, rz=12): E.box(0, 0, 0, .24, .24, .05, 'teal', .01); E.box(0, .13, .02, .13, .09, .02, 'steel', .005); E.box(0, .02, .02, .17, .08, .02, 'cream', .004)   # fossil floppy
    with E.at(.55, -.32, 0, rz=-14):                                                         # fish skeleton
        E.tube([(-.2, 0, .01), (.2, 0, .01)], .013, 'cream'); E.prism([(.2, -.01), (.33, -.07), (.36, .01), (.32, .08), (.2, .03)], .03, 'cream'); E.prism([(-.2, 0), (-.29, .07), (-.27, 0), (-.29, -.07)], .02, 'cream')
        for i in range(5): E.tube([(-.13+i*.065, -.035-.007*i, .01), (-.13+i*.065, .035+.007*i, .01)], .009, 'cream', 4)
    E.tube([(2.2, -.3, 0), (3.1, -.3, 0), (3.1, -.6, 0)], .055, 'copper')

# ---- back wall: brick, door, window with a slowly turning promise
def brickwall(name, w, base, alt):
    p = Paint(name, w, H, 150, base, .85); p.tiles(.42, .165, .016, '#1e1740', .8, .5, cvar=.17, bevel=.022, alt=alt, altk=.6, wob=.01); p.var(.14, .9); p.z += p.noise(.04, 3)*.3; return p
p = brickwall('alley_back', W, '#5b3f88', '#40306f')
p.tint(np.linspace(0, 1, p.H)[:, None]**5*np.ones((1, p.W)), '#18113a', .6)
for x in (.5, 1.62, 3.9, 6.6, 8.6): p.rect(x, .1, .13, 2.6, '#191142', .4, .07, rough=.25)      # rain runs down the wall
p.blob(5.9, .5, .55, '#1a1238', .55, ragged=.35, edge=2)
p.text('BINS =', 1.5, .68, .3, 'cream', 'hand', wob=6, ang=5, k=.75, wear=.1); p.text('FREE WILL', 1.6, 1.0, .3, 'cream', 'hand', wob=6, ang=5, k=.75, wear=.1)
E.mat('backwall', img=p.save(), grime=0, bumpk=.9)
DX, WX = .9, 2.75       # door and window centres
with E.at(X0, 0, Z0):
    a = -X0; wall(E, W, H, T_, 'backwall', 'brickc', [(a+DX-.5, 0.3, a+DX+.5, 2.4, .32), (a+WX-.8, 1.05, a+WX+.8, 2.12, .42)], cell=1)
    E.box(W/2, H, -T_/2, W+.12, .1, T_+.14, 'concrete', .03)
with E.at(0, 0, Z0):
    # door
    E.box(DX, 0, .32, 1.35, .15, .62, 'concrete', .03); E.box(DX, .15, .17, 1.2, .15, .34, 'concrete', .03)
    for sx in (-1, 1): E.box(DX+sx*.53, .3, 0, .1, 2.16, .14, 'dteal', .02)
    E.box(DX, 2.4, 0, 1.18, .1, .16, 'dteal', .02)
    E.quad(DX, 1.35, -.31, 1, 2.1, 'glow_mustard'); E.mat('curtA', '#ff7a2a', .5, grime=0); E.mat('curtB', '#ffe2a8', .5, grime=0)
    for i in range(6): E.box(DX-.32+i*.15, .32+.03*(i % 2), -.24, .1, 2.0, .02, 'curtA' if i % 2 else 'curtB', .005)      # strip curtain
    with E.at(DX-.48, .3, -.02, ry=-24):    # door ajar, hinged on the left, light spills
        E.box(.42, 0, -.03, .84, 2.08, .06, 'teal', .012); E.box(.42, .18, .0, .62, .7, .03, 'dteal', .015); E.box(.42, 1.1, .0, .62, .74, .03, 'dteal', .015)
        E.cyl(.76, .98, .0, .035, .08, 'mustard', 10, axis='z')
        poster(E, 'staff', .5, .3, lambda p: (p.rect(0, 0, .5, .3, 'mustard'), p.text('STAFF\nAND RACCOON', .25, .15, .066, 'ink', wob=2)), ppm=400); pin(E, 'staff', .42, 1.48, .5, .3, z=.034, rz=3)
    with E.at(DX, 2.78, 0): E.box(0, -.08, .1, .12, .16, .2, 'dsteel', .03); E.lathe([(.26, 0), (.2, .1), (.06, .16), (0, .17)], 'tomato', 12, y=-.02, z=.26); E.lathe([(0, .0), (.17, .01), (.24, .0)], 'cream', 12, y=-.015, z=.26); E.ball(0, -.03, .26, .075, 'glow_cream', 10, 6)
    # window
    with E.at(WX, 1.05, 0):
        E.quad(0, .53, -.41, 1.6, 1.07, 'glow_shop'); E.box(0, -.07, .06, 1.8, .08, .26, 'concrete', .02)
        for sx in (-1, 1): E.box(sx*.79, 0, 0, .07, 1.07, .1, 'cream', .015)
        E.box(0, 1.0, 0, 1.6, .07, .1, 'cream', .015); E.box(.22, 0, 0, .05, 1.03, .06, 'cream', .012)
        with E.at(-.32, 0, -.2):
            E.cyl(0, 0, 0, .2, .04, 'steel', 14); E.cyl(0, .95, 0, .03, .12, 'steel', 6)
            with E.obj('spinY_doner'):
                rn = random.Random(4); E.cyl(0, .04, 0, .012, .95, 'steel', 6); E.mat('meat', '#a85a2f', .45, var=.5, grime=0)
                E.lathe([(0, .1), (.09, .1), (.12, .2), (.115, .24), (.15, .34), (.145, .38), (.18, .5), (.172, .54), (.205, .68), (.19, .8), (.12, .86), (0, .87)], 'meat', 11, wob=lambda a, h: 1+.08*math.sin(3*a+h*20)+.05*math.sin(5*a-h*9), angle=70)
                E.ball(0, .9, 0, .055, 'tomato', 8, 5)
        for i, m in enumerate(('tomato', 'mustard', 'cream', 'tomato')): E.cyl(.36+i*.115, 0, -.1, .042, .2+.03*(i % 2), m, 9); E.cyl(.36+i*.115, .2+.03*(i % 2), -.1, .02, .06, 'ink', 6)
        E.box(.52, .5, -.2, .5, .03, .2, 'wood', .008)
        for i in range(4): E.cyl(.36+i*.11, .53, -.2, .045, .1, 'cream', 9)
        for i in range(8):   # striped awning
            w = 1.92/8; x = -.96+w*(i+.5); m = 'tomato' if i % 2 else 'cream'
            with E.at(x, 1.42, .0): E.add([(-w/2, 0, .02), (w/2, 0, .02), (w/2, -.26, .5), (-w/2, -.26, .5), (w/2, -.4, .52), (-w/2, -.4, .52), (0, -.45, .52)], [(3, 2, 1, 0), (5, 6, 4, 2, 3)], m, angle=20)
        poster(E, 'menu', .3, .42, lambda p: (p.text('MENU', .15, .06, .07, 'tomato', wob=2), p.text('kebab\nkebab?\nkebab!\nregret', .15, .24, .062, 'ink', 'hand', wob=4)), ppm=420); pin(E, 'menu', -1.05, .5, .3, .42, rz=-3)
    # neon
    E.mat('board', '#0c0820', .6, var=.05, grime=0)
    with E.at(2.66, 2.68, .1):
        E.box(0, -.12, -.05, 2.95, .62, .06, 'board', .02); E.neon('KEBAB-ISH', 0, .03, .03, .36, 'glow_tomato', r=.028)
        E.tube([(-1.4, -.055, .02), (1.4, -.055, .02)], .02, 'glow_mint', 5)
    with E.at(-2.12, 2.02, .1):      # the holy cone, in neon
        E.box(0, -.06, -.05, .86, 1.32, .06, 'ink', .05)
        for sx in (-1, 1): E.tube([(sx*x, y, .03) for x, y in ((.1, .2), (.16, .33), (.13, .4), (.21, .54), (.18, .61), (.27, .77), (.23, .84), (.29, .97), (.12, 1.04))], .024, 'glow_mint', 5)
        E.tube([(-.12, 1.04, .03), (.12, 1.04, .03)], .024, 'glow_mint', 5); E.tube([(-.1, .2, .03), (.1, .2, .03)], .024, 'glow_mint', 5); [E.tube([(-.09-.035*i, .36+.2*i, .03), (.05+.03*i, .42+.2*i, .03)], .016, 'glow_mint', 5) for i in range(3)]
        E.tube([(0, .02, .03), (0, .18, .03)], .022, 'glow_tomato', 5); E.tube([(0, 1.07, .03), (0, 1.18, .03)], .022, 'glow_tomato', 5); E.tube([(-.2, .02, .03), (.2, .02, .03)], .022, 'glow_tomato', 5)
    # extractor: hood, duct, fan
    with E.at(-.55, 2.1, 0):
        E.box(0, -.32, .12, .8, .72, .26, 'dsteel', .03); E.quad(0, .04, .253, .66, .6, 'dark')
        with E.at(0, .04, .27): fan(E, 'spin_extractor', .28, 5, 'steel')
        pipe(E, [(0, .4, .14), (0, 1.5, .14)], .13, 'steel', 10); E.lathe([(.2, 0), (.2, .02), (.03, .13), (0, .13)], 'steel', 10, y=1.5, z=.14)
        E.quad(.2, -.5, .02, .06, .5, 'rust')
    pipe(E, [(-4.86, 0, .13), (-4.86, 3.42, .13)], .065, 'dteal'); pipe(E, [(-1.35, 3.3, .1), (-1.35, .7, .1), (-1.35, .7, .3)], .045, 'copper')
    pipe(E, [(-1.35, .5, .1), (-1.2, .5, .1), (-1.2, 0, .1)], .045, 'copper', flange=False)
    # sockets for the first cables
    with E.at(-1.75, .78, 0): outlet(E, 2); E.tube([(0, .1, .03), (0, .5, .03), (.36, .62, .03)], .016, 'ink', 5)
    with E.at(-1.75, .78, .05, rz=22): E.quad(.2, .09, .01, .3, .05, 'tape')

# dumpster, overflowing
with E.at(-3.1, 0, -3.82, ry=2):
    E.box(0, .16, 0, 1.75, .95, .82, 'teal', .05, tx=1.06, tz=1.12); E.box(0, 1.06, 0, 1.95, .09, 1.0, 'dteal', .03)
    for i in range(5): E.box(-.7+i*.35, .26, .42, .06, .74, .06, 'dteal', .015)
    for sx in (-1, 1):
        E.box(sx*.98, .72, 0, .1, .1, .5, 'dteal', .02)
        for sz in (-1, 1): E.cyl(sx*.7-.03, .0, sz*.3, .085, .06, 'rubber', 10, axis='x')
    E.box(0, 1.08, 0, 1.75, .06, .8, 'dark', .01)
    with E.at(0, 1.12, -.5, rx=-72): E.box(-.46, 0, .45, .88, .05, .92, 'ink', .02); E.box(-.46, .04, .45, .6, .03, .6, 'ink', .012)
    with E.at(.46, 1.12, -.5, rx=-60): E.box(0, 0, .45, .88, .05, .92, 'ink', .02); E.box(0, .04, .45, .6, .03, .6, 'ink', .012)
    with E.at(-.5, 1.0, .02): bag(E, .3, 'bag', 1)
    with E.at(-.02, 1.05, .12): bag(E, .26, 'bag2', 2)
    with E.at(.42, 1.1, .05, ry=24, rz=14): cardbox(E, .42, .34, .36)
    with E.at(.75, 1.14, .2, ry=-10, rx=24): pizza(E)
    with E.at(-.8, 1.1, .3, rz=30): E.cyl(0, 0, 0, .05, .3, 'green', 8); E.cyl(0, .3, 0, .02, .1, 'green', 6)
    poster(E, 'binsign', .8, .3, lambda p: (p.rect(.02, .02, .76, .26, 'cream'), p.rect(.035, .035, .73, .23, 'tomato'), p.text('LANDFILL OF\nOPPORTUNITY', .4, .15, .085, 'cream', wob=2)), ppm=380); pin(E, 'binsign', 0, .62, .8, .3, z=.468, rz=-3, tape=False, curl=0)
with E.at(-1.72, 0, -3.62): bag(E, .27, 'bag', 5)
with E.at(-1.3, 0, -3.95): bag(E, .3, 'bag2', 7)
with E.at(-.62, 0, -3.95, ry=6): crate(E, .62, .3, .45)
with E.at(-.6, .3, -3.97, ry=-7): crate(E, .6, .3, .44); [E.ball(-.18+i*.12, .24, (-1)**i*.09, .075, 'mustard' if i % 3 else 'tomato', 8, 5) for i in range(4)]
with E.at(-.05, 0, -3.9): E.cyl(0, 0, 0, .13, .32, 'steel', 12); E.cyl(0, .32, 0, .1, .03, 'mustard', 12)
# right of the door
for x, h, m in ((2.0, .72, 'tomato'), (2.34, .62, 'mustard')): E.lathe([(0, 0), (.15, 0), (.16, .04), (.16, h-.14), (.09, h-.03), (.05, h), (.05, h+.06), (0, h+.06)], m, 12, x, 0, -4.15); E.tube([(x-.08, h, -4.15), (x-.08, h+.12, -4.15), (x+.08, h+.12, -4.15), (x+.08, h, -4.15)], .014, 'steel', 5)
with E.at(3.0, 0, -4.05, ry=-5): crate(E, .6, .3, .46, 'wood2'); [E.ball(-.2+i*.1, .28, (-1)**i*.1, .085, 'cream', 8, 5) for i in range(5)]
with E.at(3.72, 0, -3.95, ry=9): cardbox(E, .62, .5, .55, open=False)
with E.at(3.68, .5, -3.98, ry=-12): cardbox(E, .44, .32, .4)
with E.at(3.68, .62, -3.9): plant(E, .5, 8, 'card2', seed=2, r=.08, spread=.2)
with E.at(3.1, .0, -3.55): cup(E)
with E.at(2.68, 0, -3.62, rz=90): cup(E, 'tomato')

# ---- left wall: painted brick with the plaster falling off
p = brickwall('alley_left', D, '#3a4a9c', '#2c3a86')
bare = np.clip((p.noise(1.5)-.72)*9, 0, 1); q = brickwall('alley_tmp', D, '#6a4290', '#4d3478'); p.a = p.a*(1-bare[..., None])+q.a*bare[..., None]; p.z -= bare*.5
p.tint(np.linspace(0, 1, p.H)[:, None]**5*np.ones((1, p.W)), '#150f38', .6); [p.rect(x, .1, .12, 2.6, '#1a1548', .4, .07, rough=.25) for x in (.5, 3.2, 5.9, 7.8)]
# a raccoon-made mural: how AI works
def mural(p):
    c = 'cream'; p.rect(4.75, .62, .5, .34, c, .9, wear=.12); p.rect(4.81, .68, .38, .22, '#2c3a86', .9); p.disc(4.92, .77, .028, c); p.disc(5.08, .77, .028, c); p.line([(4.93, .84), (5.0, .865), (5.08, .84)], .022, c)
    p.line([(5.4, .8), (5.8, .8)], .035, c, wear=.15); p.line([(5.68, .7), (5.8, .8), (5.68, .9)], .035, c, wear=.15); p.text('$?', 6.12, .8, .4, 'mustard', 'hand', wob=6, wear=.15)
    p.text('it talks', 5.02, 1.14, .2, c, 'hand', wob=6, wear=.15)
m0 = p.mask; p.mask = lambda fn, blur=0: np.roll(m0(fn, blur), -int(3.75*p.ppm), 1); t0 = p.text; p.text = lambda t, x, *a, **k: t0(t, x-3.75, *a, **k); mural(p); p.mask, p.text = m0, t0      # out of the way of the sign
E.mat('leftwall', img=p.save(), grime=0, bumpk=.9)
with E.at(X0, 0, Z1, ry=90):       # local x runs front -> back
    LH = 2.75; q = E.dens; wall(E, D, LH, T_, 'leftwall', 'brickc', paint_size=(D, H))
    rn = random.Random(8)          # broken top: loose brick courses, higher at the back
    for r in range(3):
        n = int(D/.42); 
        for i in range(n):
            if i/n > .2+.27*r+rn.uniform(-.04, .05): E.box(.21+i*.42+(r % 2)*.1, LH+r*.17, -T_/2, .4, .16, T_*rn.uniform(.86, 1.0), 'brickc' if rn.random() < .75 else 'dteal', .02)
    # AC unit
    with E.at(6.95, 1.72, .02):
        E.box(0, 0, .2, .95, .68, .4, 'cream', .04); E.quad(-.12, .34, .402, .56, .56, 'dark')
        with E.at(-.12, .34, .42): fan(E, 'spin_ac', .25, 4, 'plum')
        for i in range(5): E.box(.33, .12+i*.09, .4, .18, .03, .02, 'steel', .006)
        for sx in (-1, 1): E.box(sx*.36, -.08, .2, .05, .08, .42, 'dsteel', .01)
        E.tube([(.3, -.02, .1), (.3, -.5, .06), (.36, -1.3, .05)], .02, 'cream', 5)
    with E.at(3.55, .72, 0): outlet(E, 2); E.tube([(0, .1, .03), (0, 1.1, .03)], .016, 'ink', 5)
    poster(E, 'lost', .46, .6, lambda p: (p.text('LOST', .23, .08, .13, 'tomato', wob=2), p.rect(.09, .16, .28, .24, '#b9a6d8'), p.disc(.23, .25, .055, 'ink'), p.rect(.15, .32, .16, .08, 'ink'), p.text('HUMAN', .23, .45, .075, 'ink', wob=2), p.text('answers to Kevin', .23, .53, .047, 'ink', 'hand')), ppm=420); pin(E, 'lost', 4.1, 1.36, .46, .6, rz=4)
    # the NO is dying. The rat takes it as an invitation
    with E.at(4.5, 1.9, .06):
        E.box(0, -.1, -.05, 3.2, .7, .05, 'board', .03); k = .5/6; E.neon('RATS', (37.6-20.8)/2*k, 0, .03, .5, 'glow_mint', r=.032)
        with E.obj('flicker_no'): E.neon('NO', -(37.6-9.6)/2*k, 0, .03, .5, 'glow_tomato', r=.032)
    poster(E, 'wifi', .42, .3, lambda p: (p.text('WI-FI:', .21, .08, .08, 'cream', wob=2), p.text('ask the rat', .21, .19, .07, 'mustard', 'hand', wob=4)), base='plum', ppm=420); pin(E, 'wifi', 5.65, .66, .42, .3, rz=-4)
    # the rat's front door
    with E.at(5.15, 0, 0):
        E.prism([(-.13, 0), (.13, 0), (.13, .2), (.09, .28), (0, .31), (-.09, .28), (-.13, .2)], .02, 'glow_mustard', z=.002, dens=.5); E.prism([(-.17, 0), (-.13, 0), (-.13, .2), (-.09, .28), (0, .31), (.09, .28), (.13, .2), (.13, 0), (.17, 0), (.17, .21), (.12, .31), (0, .35), (-.12, .31), (-.17, .21)][::-1], .035, 'wood')
        with E.at(-.13, 0, .03, ry=-65): E.box(.12, .01, 0, .24, .26, .015, 'tomato', .006); E.ball(.2, .13, .012, .014, 'mustard', 6, 4)
        E.box(0, 0, .13, .3, .02, .16, 'wood2', .006); E.box(.36, 0, .08, .05, .16, .05, 'wood', .008); E.box(.36, .13, .1, .16, .08, .09, 'mint', .012)
# ---- the raccoon's place: fridge box, blanket, fairy lights
poster(E, 'home', .62, .34, lambda p: (p.text('HOME', .31, .12, .18, 'tomato', wob=5), p.text('(office)', .31, .265, .09, 'ink', 'hand', wob=3)), base='#b795ac', ppm=360)
with E.at(-4.32, 0, .95, ry=90):
    w, h, d, t = 1.75, 1.12, 1.2, .03
    E.box(0, 0, 0, w, .03, d, 'card2', .006); E.box(0, 0, -d/2, w, h, t, 'card2', .006)
    for sx in (-1, 1): E.box(sx*w/2, 0, 0, t, h, d, 'card', .008)
    with E.at(0, h, 0, rz=-2): E.box(0, 0, 0, w+.12, .035, d+.1, 'card', .01); E.quad(0, .0, d/2+.052, .1, .07, 'ptape'); E.ground(-.05, -d/2-.05, .05, d/2+.05, .038, 'ptape'); E.ground(-w/2-.05, -.1, w/2+.05, 0, .037, 'tape')
    with E.at(-w/2, h, d/2, ry=0, rz=0): E.box(.15, -.62, .02, .3, .6, .02, 'card', .006)
    with E.at(w/2+.02, .05, d/2, ry=50): E.box(.24, 0, 0, .48, .98, .02, 'card2', .006)
    with E.at(-w/2-.02, .05, d/2, ry=-30): E.box(-.2, 0, 0, .4, .98, .02, 'card2', .006)
    # bed
    E.mat('blanket', 'tomato', .95, var=.2, bump=.2, grime=.1); E.box(-.12, .03, -.05, 1.25, .16, .95, 'blue', .06); E.box(-.52, .17, -.12, .36, .13, .62, 'cream', .06)
    E.ground(-.34, -.5, .56, .66, .25, 'blanket', n=(9, 9), fn=lambda x, z: .035*math.sin(x*9+z*4)+.03*math.sin(z*11)-(max(0, z-.38)*.62)+.05*math.exp(-((x-.1)**2+(z+.1)**2)*9))
    E.quad(0, .62, -d/2+.02, .1, .1, 'paper')
    with E.at(.05, h+.19, d/2-.02, rx=-8, rz=3): E.box(0, -.17, -.015, .66, .37, .02, 'card2', .005); pin(E, 'home', 0, .015, .62, .34, tape=False, z=.004)
    bulbs(E, (-w/2, h-.0, d/2+.08), (w/2, h-.0, d/2+.08), 8, .12, .034, 'glow_lilac')
    with E.at(-.62, h+.035, .1, ry=20): books(E)
    with E.at(-.62, h+.23, .1): mug(E, 'mint')
    with E.at(.55, h+.035, -.1, ry=-20): E.box(0, 0, 0, .44, .28, .3, 'plum', .03); E.box(-.05, .04, .15, .27, .2, .012, 'glow_mint', .01); E.cyl(.16, .17, .15, .022, .02, 'mustard', 8, axis='z'); E.cyl(.16, .09, .15, .022, .02, 'mustard', 8, axis='z'); E.tube([(0, .28, 0), (-.14, .56, 0)], .008, 'steel', 4); E.tube([(0, .28, 0), (.12, .52, .04)], .008, 'steel', 4)
with E.at(-3.72, 0, 2.15, ry=70): E.cyl(0, 0, 0, .16, .05, 'cream', 12, r2=.19); [E.ball(.06*math.cos(i*2), .06, .06*math.sin(i*2), .035, 'mustard', 6, 4) for i in range(4)]
for i, (x, z) in enumerate(((-3.75, -.35), (-3.9, -.5), (-3.78, -.62))):
    with E.at(x, 0, z): can(E, ('tomato', 'mint', 'mustard')[i])
# front-left: wheelie bins
poster(E, 'n1', .3, .3, lambda p: p.text('7', .15, .15, .27, 'cream', wob=3), base='#1c2a72'); poster(E, 'n2', .3, .3, lambda p: p.text('7½', .15, .15, .17, 'cream', wob=3), base='#3a2f70'); E.mat('olive', '#6a4fa8', .5, var=.12)
with E.at(-4.45, 0, 2.38, ry=84): bin_(E, 'dteal', 0, num='n1', w=.62)
with E.at(-4.4, 0, 3.12, ry=97): bin_(E, 'olive', 28, num='n2', w=.62); E.box(0, .9, 0, .5, .05, .5, 'dark', .01)
with E.at(-4.42, .8, 3.12): bag(E, .24, 'bag', 11)
with E.at(-4.42, 1.03, 2.38, ry=20): pizza(E); 
with E.at(-4.4, 1.08, 2.4, ry=52): pizza(E, 'card2')
# corner clutter by the back-left
with E.at(-4.55, 0, -2.55, ry=80): cardbox(E, .62, .5, .55, open=False)
with E.at(-4.58, .5, -2.6, ry=100): cardbox(E, .46, .34, .42); E.tube([(0, .3, 0), (.1, .5, .05), (.3, .42, .1), (.36, .1, .14)], .018, 'rubber', 5, n=3)
with E.at(-4.62, 0, -1.92, ry=85): E.box(0, 0, 0, .52, .4, .42, 'plum', .04); E.box(-.04, .06, .2, .36, .28, .04, 'glass', .03)     # dead telly
with E.at(-4.4, 0, -3.95): coil(E, .24, 3, .022, 'mustard')
with E.at(-4.3, 0, -3.25): bucket(E, 'mustard')
# front edge, low
with E.at(3.72, 0, 3.32, ry=15): cone(E)
with E.at(-2.7, 0, 3.4, ry=25, rz=0): crate(E, .5, .26, .36)
with E.at(-2.7, .02, 3.4): bag(E, .16, 'bag2', 3)
with E.at(2.2, .03, 3.42, ry=30, rx=0): pizza(E)
# washing line + fairy bulbs across the corner
LINE = [(X0+.03, 2.62, -2.66), (-3.9, 2.25, -3.3), (-2.75, 2.45, Z0+.03)]; E.tube(LINE, .009, 'cream', 4, n=4)
for t, m, k in ((.22, 'tomato', .95), (.38, 'mint', .85), (.55, 'mustard', 1.0), (.72, 'pink', .85)):
    P = catmull(LINE, 20); q = P[int(t*(len(P)-1))]
    with E.at(q[0], q[1], q[2], ry=48): sock(E, m, k)
bulbs(E, (X0+.05, 2.72, 3.4), (-3.35, 3.35, Z0+.1), 10, .14, .04, 'glow_lilac')
# somebody lost a fight with the wind
with E.at(3.62, .33, -2.35, rx=58, rz=-34, ry=20):
    E.mat('brollyA', '#e8327f', .35, var=.05, grime=0, coat=.5); E.mat('brollyB', '#f2e6ff', .35, var=.05, grime=0, coat=.5)
    for i in range(8):
        a, b = i*math.pi/4, (i+1)*math.pi/4; V = [(0, .3, 0)]+[(r*math.cos(t), y, r*math.sin(t)) for r, y in ((.3, .22), (.52, .02)) for t in (a, b)]; m = 'brollyA' if i % 2 else 'brollyB'
        E.add(V, [(0, 2, 1), (1, 2, 4, 3)], m, angle=30); E.add([(x, y-.012, z) for x, y, z in V], [(0, 1, 2), (1, 3, 4, 2)], m, angle=30)
    E.tube([(0, .38, 0), (0, -.4, 0), (.05, -.46, 0), (.1, -.42, 0)], .014, 'steel', 5)
# steam grate
with E.at(3.72, 0, .2): E.box(0, -.01, 0, .55, .025, .9, 'dsteel', .008); [E.box(0, .012, -.36+i*.12, .42, .012, .05, 'dark', .003) for i in range(7)]

E.info.update(outlets=[[-1.75, .78, Z0+.06], [X0+.06, .72, Z1-3.55]], smoke=[[3.72, .04, .2], [-.55, 3.7, Z0+.14]])
# ---- light: rain clouds in violet, pink from the shop, green from the left, amber only from the door
E.world('#3f30a8', .55); E.light('AREA', (6, 9, 2.5), 520, '#a48cff', 2.2, to=(-.5, 0, -.5)); E.light('AREA', (-6, 9, 7), 210, '#5a63ff', 5, to=(0, 0, 0))
E.light('SPOT', (DX+.05, 1.9, Z0-.15), 1500, '#ff9022', .22, to=(DX+.45, 0, -2.0), spot=84); E.light('POINT', (DX, 2.68, Z0+.3), 20, '#ffa94a', .1)
E.light('AREA', (2.9, 2.7, Z0+.7), 125, '#ff1f94', 2.4, to=(2.4, 0, -1.6)); E.light('AREA', (WX, 1.7, Z0-.02), 26, '#ff5fb0', 1.2, to=(WX, .4, -2)); E.light('POINT', (3.0, 2.85, Z0+.4), 30, '#ff1f94', .3)
E.light('AREA', (X0+.6, 2.0, -.4), 260, '#1fff84', 2.4, to=(-2.2, 0, .3)).visible_glossy = False; E.light('POINT', (X0+.4, 2.1, -.8), 28, '#1fff84', .3); E.light('POINT', (X0+.4, 2.1, 1.0), 14, '#ff1f94', .3); E.light('AREA', (X0+1.6, 2.4, 3.2), 26, '#5fa8ff', 1.4, to=(-4, 0, 2.2)); E.light('POINT', (-2.1, 2.6, Z0+.45), 26, '#1fff84', .3); E.light('POINT', (-4.25, .9, .95), 5, '#b9a0ff', .12)
def city(p):     # what the wet ground sees: the rest of the street
    p.a = p.a*0+np.array(rgb8('#3a2c8c'))/255; rn = random.Random(3)
    for i in range(34):            # houses hang from the top: it is a mirror image of a mirror image
        x = i*.12; h = rn.uniform(.55, 1.35); p.rect(x, p.h-h, .116, h, '#130d33')
        for a in range(3):
            for b in range(int(h/.055)):
                if rn.random() < .3: p.rect(x+.014+a*.034, p.h-h+.018+b*.055, .018, .028, rn.choice(['#8f7bff', '#ff8fd0', '#6fe0ff', '#ffb35a']), .7)
    for x, y, h, c in ((.95, .5, .9, 'g'), (1.22, .75, .7, 'g'), (1.43, .35, .8, 'g'), (1.66, .9, .6, 'c'), (1.9, .55, .5, 'p'), (2.1, .8, .7, 'p'), (2.33, .4, .9, 'p'), (2.52, .7, .8, 'p'), (2.8, .5, .6, 'c'), (3.02, .7, .8, 'p')):
        q = dict(g='#1fff84', p='#ff2f9c', c='#5fa8ff')[c]; p.rect(x-.05, y-.03, .1, h+.06, q, .45, blur=.05); [p.rect(x-.022, y+j*.085, .044, .058, q, 1, blur=.004) for j in range(int(h/.085))]
E.card(-9, 17, -9, 32, 15, city, 3.4, ry=45, rx=42)
E.light('AREA', (3, .6, 12), 330, '#6a5cff', 4, to=(0, -.6, 3)); E.light('AREA', (12, .6, 3), 420, '#ff4fae', 4, to=(3, -.6, 0))
E.exposure = 1.42; E.sat = 1.15; E.hot = (1, .8, .95)
E.main()
