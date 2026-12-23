"""2. The back room of a tired laundromat. Every machine is fine except all of them."""
from env_props import *
E = Env('laundry', 9, 8, 5); palette(E)
X0, X1, Z0, Z1 = -6.0, 5.2, -5.5, 4.8; W, D = X1-X0, Z1-Z0; H = 3.1; T_ = .4
E.info.update(crumb=[0, 0], door=[3.0, -4.6], sky='#1b3437', key='#ffdca8', fill='#6fa79a', look=[-.35, .3, -.3], dist=22)
fx, fz = lambda x: x-X0, lambda z: z-Z0
E.mat('enamel', '#e9e3d0', .28, var=.05, grime=.35, coat=.3); E.mat('enamel2', '#a9d3c0', .28, var=.06, grime=.35, coat=.3); E.mat('foam', '#f7f7f0', .6, var=.02, grime=0); E.mat('denim', '#4b6d92', .9, var=.2, grime=.05, bump=.15)
for n, c in (('cT', 'tomato'), ('cM', 'mustard'), ('cN', 'mint'), ('cP', 'pink'), ('cC', 'cream')): E.mat(n, c, .95, var=.14, grime=.05, bump=.15)
CL = ['cT', 'cM', 'cN', 'cP', 'cC', 'denim']

p = Paint('laundry_floor', W, D, 125, '#dccdb6', .42)
yy, xx = np.mgrid[0:p.H, 0:p.W]/p.ppm; chk = ((np.floor(xx-.5)+np.floor(yy-0.5+1)) % 2); p.tint(chk, '#8db8b4', .66)      # 1 m checker = the build grid
p.tiles(.5, .5, .008, '#5b5a50', .55, cvar=.045, rvar=.12, bevel=.012, z=.6, x0=.5, y0=.5); p.var(.07, .8); p.var(.05, .05); p.tint(np.clip(p.noise(1.1)-.6, 0, 1)*1.6, '#8a7468', .4, rough=.7)
p.tint(p.noise(.5)*np.clip(1-np.minimum(xx, yy)/1.5, 0, 1), '#5d5444', .55)
for x, z, r in ((-2.05, -3.1, .5), (3.3, 2.4, .5), (-4.3, 1.7, .33)): p.blob(fx(x), fz(z), r, '#8fb4a8', .55, .02, -1, ragged=.4, edge=14)
for x, z in ((1.0, 2.5), (-2.5, 3.5), (3.5, -1.5)): p.rect(fx(x), fz(z), .5, .5, '#7d6c58', .75, z=-1.2, rough=.95)              # tiles that left
p.rect(fx(-4.2), fz(1.0), .5, .05, 'tape', .9, z=.3); p.rect(fx(3.45), fz(-1.35), .62, .06, 'tape', .95, z=.6)
pawtrail(p, [(fx(3), fz(-4.2)), (fx(2.6), fz(-1.4)), (fx(.2), fz(-.4)), (fx(-1.2), fz(-2.6))], c='#5b6e66', k=.42, s=.085)
E.mat('floor', img=p.save(), grime=0, bumpk=.5, bdist=.012)
with E.obj('floor'): E.ground(X0, Z0, X1, Z1, 0, 'floor', dens=1.1)
E.mat('screed', '#b7ad98', .9, var=.2, bump=.15, grime=0); E.mat('earth', '#8d6a50', .9, var=.25, bump=.2, grime=0)
slab(E, X0-T_, Z0-T_, X1+.1, Z1+.1, [(.1, 'enamel2', 0), (.16, 'wood', .06), (.3, 'screed', .02), (.3, 'earth', .1)], y=-.02); E.ground(X0, Z1-.03, X1+.1, Z1+.1, -.004, 'enamel2'); E.ground(X1-.03, Z0, X1+.1, Z1-.03, -.004, 'enamel2')
with E.at(0, 0, Z1+.05):      # what falls under a laundromat
    for i, x in enumerate((-5.2, -3.9, -2.8, .3, 1.5, 2.9, 4.3)):
        with E.at(x, -.28, 0, rz=(i*67) % 90-45): sock(E, CL[i % 6], .8) if i % 2 else E.cyl(0, 0, 0, .09, .03, ('mustard', 'copper')[i % 4 // 2], 14, axis='z')
    E.tube([(-6.2, -.7, 0), (5.2, -.7, 0)], .06, 'copper')
with E.at(X1+.05, 0, 0, ry=90): E.tube([(-4.8, -.7, 0), (5.6, -.7, 0)], .06, 'copper'); [E.cyl(x, -.36, 0, .09, .03, 'mustard', 14, axis='z') for x in (-3.4, -.6, .1, 3.2)]

def tiled(name, w, base='#efe6cf', up='#7fb5a4', dado=1.45):
    p = Paint(name, w, H, 140, base, .35); a0 = p.a.copy(); p.tiles(.25, .25, .012, '#7b7a6c', .6, cvar=.05, rvar=.1, bevel=.014); m = p.mask(lambda d, q: d.rectangle([0, 0, w*q, (H-dado)*q], fill=255)); 
    p.a = p.a*(1-m[..., None])+m[..., None]*np.array(rgb8(up))/255; p.r = p.r*(1-m)+.8*m; p.z = p.z*(1-m)+m*1.0
    peel = np.clip((p.noise(1.1)-.8)*10, 0, 1)*m; p.tint(peel, '#cfc3a5', .9, z=-.5); p.var(.08, .9); p.rect(0, H-dado-.05, w, .1, 'tomato', .95, z=.6)
    p.tint(np.clip(p.noise(.7)-.7, 0, 1)*2*np.linspace(1.2, .1, p.H)[:, None], '#4c5e50', .6); return p
# ---- back wall
p = tiled('laundry_back', W)
p.text('SORRY FOR YOUR SOCKS', fx(-2.3), .68, .36, 'cream', 'black', wob=2.4, k=.95, wear=.1)
E.mat('backwall', img=p.save(), grime=0, bumpk=.5)
DX = 3.0
with E.at(X0, 0, Z0): wall(E, W, H, T_, 'backwall', 'enamel2', [(fx(DX)-.55, 0, fx(DX)+.55, 2.2, .3)]); E.box(W/2, H, -T_/2, W+.08, .09, T_+.1, 'cream', .03)
poster(E, 'odor', .5, .3, lambda p: (p.text('OUT OF\nODOR', .25, .15, .1, 'tomato', wob=4)), ppm=380)
poster(E, 'socks', .7, .5, lambda p: (p.text('LOST SOCKS', .35, .1, .092, 'cream', wob=2), p.rect(.1, .19, .5, .2, 'ink'), p.text('1,204', .35, .29, .17, 'mustard', 'mono'), p.text('and counting', .35, .44, .06, 'cream', 'hand')), base='#2f7f7a', ppm=380)
with E.at(0, 0, Z0):
    # swing door with a porthole
    for sx in (-1, 1): E.box(DX+sx*.6, 0, 0, .12, 2.26, .16, 'wood2', .02)
    E.box(DX, 2.2, 0, 1.32, .12, .18, 'wood2', .02); E.quad(DX, 1.1, -.29, 1.1, 2.2, 'glow_cream')
    with E.at(DX-.53, 0, -.1, ry=-20):
        E.box(.5, .02, 0, .98, 2.14, .06, 'tomato', .015); E.box(.5, .1, .032, .8, .34, .012, 'steel', .005); E.cyl(.5, 1.55, .028, .19, .012, 'glow_cream', 16, axis='z', b=0); E.tube([(.5+.2*math.cos(a), 1.55+.2*math.sin(a), .035) for a in np.linspace(0, 6.283, 17)[:-1]], .025, 'steel', 6, closed=True); E.box(.88, .95, .035, .08, .28, .015, 'steel', .005)
        poster(E, 'push', .34, .2, lambda p: p.text('PULL-ISH', .17, .1, .075, 'ink', wob=3), base='mustard', ppm=380); pin(E, 'push', .45, 1.12, .34, .2, z=.036, rz=-4)
    # the washer bank
    with E.at(-4.95, 0, 0):
        n = 5; w = 1.0; E.box(n*w/2, 0, .4, n*w+.1, .12, .86, 'plum', .02); E.box(n*w/2, 1.28, .4, n*w+.12, .2, .9, 'enamel2', .03)
        for i in range(n):
            with E.at(i*w+.5, .12, .42):
                E.box(0, 0, 0, .95, 1.16, .84, 'enamel', .045); E.box(0, .93, .42, .84, .17, .02, 'mint' if i % 2 else 'teal', .01); E.box(-.28, .955, .425, .2, .12, .025, 'cream', .008)
                E.cyl(.1, 1.015, .43, .045, .04, 'mustard' if i == 2 else 'cream', 10, axis='z'); E.box(.3, .99, .43, .14, .05, .012, ('glow_tomato', 'glow_mint', 'glow_mustard', 'glow_mint', 'glow_tomato')[i], .004)
                ring = lambda r, t, m, z: E.tube([(r*math.cos(a), .47+r*math.sin(a), z) for a in np.linspace(0, 6.283, 21)[:-1]], t, m, 6, closed=True)
                E.cyl(0, .47, .40, .28, .025, 'dark', 20, axis='z', b=0)
                ring(.3, .045, 'steel', .43)
                if i == 2:       # the only one that works
                    with E.obj('spin_drum') if False else E.at(0, .47, .43):
                        with E.obj('spin_drum'):
                            E.cyl(0, 0, 0, .27, .012, 'dteal', 18, axis='z', b=0)
                            for k in range(7): a = k*.9; E.ball(.15*math.cos(a), .15*math.sin(a), .015, .085, CL[k % 6], 8, 4, sy=.8, sz=.4)
                            for k in range(3): 
                                with E.at(rz=k*120): E.box(.17, -.012, .02, .18, .024, .03, 'steel', .006)
                elif i == 0: 
                    for k in range(6): E.ball(-.13+.05*k, .3+.03*(k % 3), .42, .085, CL[(k*2+1) % 6], 8, 4, sy=.7, sz=.4)
                elif i == 3:     # foam escape
                    with E.at(0, .47, .47, ry=62): ring2 = E.tube([(.3+.3*math.cos(a), .3*math.sin(a), 0) for a in np.linspace(0, 6.283, 19)[:-1]], .04, 'steel', 6, closed=True)
                    rn = random.Random(2)
                    for k in range(26):
                        t = k/26; E.ball(rn.uniform(-.2, .2)*(1+1.4*t), max(.0-.06, .52-.62*t**.7+rn.uniform(-.05, .05)), .42+.42*t+rn.uniform(-.06, .06), rn.uniform(.07, .14), 'foam', 8, 5)
                else: E.cyl(0, .47, .42, .265, .012, 'glass', 18, axis='z', b=0)
                ring(.21, .012, 'chrome', .435) if i in (1, 4) else 0
        with E.at(1.5, .75, .85): pin(E, 'odor', 0, 0, .5, .3, rz=-7, z=.01)
        # stuff on the bank
        y = 1.48
        for x, m, h, l in ((.3, 'tomato', .42, 'SUDS?'), (.64, 'teal', .36, 'FOAM'), (.98, 'mustard', .44, 'HOPE')):
            E.box(x, y, .35, .3, h, .17, m, .012); poster(E, 'lab'+l[:2], .26, .18, lambda p, l=l: p.text(l, .13, .09, .078 if len(l) < 5 else .066, 'ink', wob=3), ppm=420); E.quad(x, y+h*.55, .438, .25, .17, 'lab'+l[:2], dens=2)
        with E.at(1.62, y, .4): bucket(E, 'mint', .19, .24, 'cC'); [E.ball(.07*math.cos(i*2.1), .24, .07*math.sin(i*2.1), .09, CL[i], 8, 4, sy=.7) for i in range(4)]
        with E.at(2.3, y, .4, ry=8): [E.box(0, i*.075, 0, .42-.01*i, .07, .32, CL[(i*2) % 6], .025) for i in range(5)]
        with E.at(2.85, y, .38, ry=-10): [E.box(0, i*.075, 0, .4, .07, .3, CL[(i*3+1) % 6], .025) for i in range(3)]
        with E.at(4.55, y, .36): plant(E, .75, 10, 'tomato', seed=6, r=.13)
        with E.at(3.5, y, .4, ry=12): E.box(0, 0, 0, .5, .34, .32, 'plum', .04); E.box(-.06, .05, .16, .3, .24, .015, 'glow_mint', .02); E.cyl(.18, .22, .16, .025, .02, 'mustard', 8, axis='z'); E.cyl(.18, .12, .16, .025, .02, 'mustard', 8, axis='z'); E.tube([(0, .34, 0), (-.14, .6, 0)], .008, 'steel', 4); E.tube([(0, .34, 0), (.13, .56, .04)], .008, 'steel', 4)
    # stacked dryers
    with E.at(.85, 0, .42):
        for k in range(2):
            with E.at(0, k*.97, 0, ry=k*-3): E.box(0, 0, 0, .92, .95, .8, 'enamel2', .05); E.cyl(0, .42, .4, .3, .05, 'cream', 18, axis='z'); E.cyl(0, .42, .44, .2, .02, 'glow_mustard' if k else 'dark', 16, axis='z', b=0); E.box(0, .8, .4, .7, .07, .02, 'teal', .01); E.box(.25, .3, .45, .05, .24, .03, 'steel', .01)
        with E.at(-.2, 1.94, 0, ry=30): cardbox(E, .5, .36, .4); E.ball(0, .3, 0, .15, 'cP', 8, 5); E.ball(.12, .34, .05, .1, 'cT', 8, 5)
        pipe(E, [(.3, 1.9, -.1), (.3, 2.6, -.1), (.3, 2.6, -.42)], .1, 'steel', 9)
    with E.at(1.72, 1.62, 0): outlet(E, 2)
    # snack / soap machine
    with E.at(4.55, 0, .42, ry=-4):
        E.box(0, 0, 0, 1.0, 1.95, .8, 'tomato', .05); E.box(-.12, .5, .4, .64, 1.25, .02, 'dark', .01); E.box(-.12, .53, .405, .58, 1.19, .012, 'glow_cream', .004)
        for r in range(4):
            E.box(-.12, .6+r*.28, .44, .6, .02, .09, 'steel', .004)
            for k in range(4): E.box(-.32+k*.135, .62+r*.28, .44, .1, .15+.03*((r+k) % 2), .06, ['mustard', 'teal', 'mint', 'pink', 'tomato', 'plum'][(r*3+k) % 6], .012)
        E.box(.34, .95, .4, .16, .3, .03, 'steel', .008); E.box(.34, 1.14, .415, .11, .06, .012, 'glow_tomato', .003); E.box(-.12, .18, .4, .62, .2, .02, 'ink', .012)
        poster(E, 'snack', .8, .16, lambda p: p.text('SNACKS OR SOAP', .4, .08, .082, 'cream', wob=2), base='#a8331f', ppm=400); E.quad(0, 1.845, .403, .8, .14, 'snack', dens=2)
    # neon, pipes
    with E.at(DX, 2.55, .06): E.neon('OPEN-ISH', 0, 0, .03, .26, 'glow_mint', r=.018); E.box(0, -.08, -.03, 1.62, .42, .05, 'ink', .02)
    pipe(E, [(-5.9, 2.0, .1), (.3, 2.0, .1)], .05, 'copper'); pipe(E, [(-5.9, 1.86, .08), (.3, 1.86, .08)], .035, 'steel'); [pipe(E, [(-4.45+i, 1.86, .1), (-4.45+i, 1.5, .1)], .03, 'steel' if i % 2 else 'copper', flange=False) for i in range(5)]
    with E.at(-3.2, 2.0, .16): E.tube([(.1*math.cos(a), .1*math.sin(a), .03) for a in np.linspace(0, 6.283, 13)[:-1]], .016, 'tomato', 5, closed=True); E.box(0, -.012, .02, .2, .024, .02, 'tomato', .005)
    pin(E, 'socks', 1.72, 2.2, .7, .5, rz=2, z=.01) if False else None
    # tube lamps, one of them dying
    for x, nm in ((-3.6, None), (-.9, 'flicker_tube')):
        E.box(x, 2.93, .14, 1.5, .07, .2, 'white', .02)
        if nm:
            with E.at(x, 2.88, .16):
                with E.obj(nm): E.cyl(-.68, 0, 0, .035, 1.36, 'glow_cream', 8, axis='x')
        else: E.cyl(x-.68, 2.88, .16, .035, 1.36, 'glow_cream', 8, axis='x')
with E.at(-1.9, .02, -3.95): [E.ball(.3*math.cos(i*2.4)*(i/12)+.12, .03, .25*math.sin(i*2.4)*(i/12), .13-.004*i, 'foam', 8, 5, sy=.6) for i in range(13)]
for x, z, r, m in ((-4.6, -4.35, 0, 'cT'),): 
    with E.at(x, .02, z, ry=30, rx=-90): sock(E, m)

# ---- left wall
p = tiled('laundry_left', D); p.rect(6.4, .3, .9, .7, 'cream', .0)
E.mat('leftwall', img=p.save(), grime=0, bumpk=.5); L = lambda z: Z1-z
with E.at(X0, 0, Z1, ry=90):
    a, b = L(-.4), L(-2.3); wall(E, D, H, T_, 'leftwall', 'enamel2', [(a, 1.25, b, 2.55, .3)]); E.box(D/2, H, -T_/2, D+.08, .09, T_+.1, 'cream', .03)
    # window: night, moon, blinds that gave up
    c = (a+b)/2; w = b-a
    poster(E, 'night', w, 1.3, lambda p: (p.tint(np.linspace(0, 1, p.H)[:, None]*np.ones((1, p.W)), '#3f8a92', .9), p.disc(1.45, .3, .13, '#fff0c8'), p.disc(1.4, .27, .11, '#1c4a56', .5), [p.rect(i*.22, .75+.28*((i*7) % 5)/5, .21, 1, '#0f2831') for i in range(9)], [p.rect(.04+(i*37 % 43)*.043, .95+(i*13 % 5)*.07, .03, .035, 'mustard') for i in range(16)]), base='#17404c', ppm=160)
    E.mats['night'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
    nt = E.mats['night'].node_tree; bs = nt.nodes['Principled BSDF']; nt.links.new(bs.inputs['Base Color'].links[0].from_socket, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = .9
    E.quad(c, 1.9, -.28, w, 1.3, 'night'); E.box(c, 1.25, -.2, .05, 1.3, .05, 'cream', .01); E.box(c, 1.16, .06, w+.2, .08, .3, 'cream', .02)
    for sx in (-1, 1): E.box(c+sx*(w/2), 1.25, 0, .09, 1.3, .1, 'cream', .015)
    E.box(c, 2.52, 0, w+.12, .1, .12, 'cream', .015)
    for i in range(7):
        with E.at(c, 2.46-i*.075, .02, rz=(0, 0, 0, 1, -2, 5, -9)[i], rx=35): E.box(0, 0, 0, w*.93, .008, .07, 'cream', .002)
    with E.at(c-.55, 1.24, .08): plant(E, .45, 7, 'mustard', seed=3, r=.08, spread=.16)
    with E.at(c+.35, 1.24, .1): mug(E, 'tomato')
    with E.at(c+.6, 1.24, .1): can(E, 'mint')
    with E.at(L(-2.9), .6, 0): outlet(E, 2); E.tube([(0, .1, .03), (0, 2.4, .03)], .016, 'cream', 5)
    # clock running on vibes, socks counter, notice
    with E.at(L(-3.5), 2.45, 0):
        E.cyl(0, 0, 0, .27, .06, 'tomato', 18, axis='z'); poster(E, 'clock', .44, .44, lambda p: [p.text(t, .22+.155*math.sin(i*math.pi/2), .22-.155*math.cos(i*math.pi/2), .075, 'ink', wob=5) for i, t in enumerate(('?', '3', '6', 'zz'))], ppm=380)
        V = [(0, 0, .065)]+[(.225*math.cos(a), .225*math.sin(a), .065) for a in np.linspace(0, 6.283, 17)[:-1]]; f = [(0, i+1, (i+1) % 16+1) for i in range(16)]; E.add(V, f, 'clock', uv=[[(V[k][0]/.45+.5, V[k][1]/.45+.5) for k in t] for t in f], dens=2)
        with E.at(z=.072):
            with E.obj('spin_clock'): E.box(0, -.02, 0, .02, .19, .008, 'ink', .003); E.cyl(0, 0, 0, .025, .012, 'tomato', 8, axis='z')
    pin(E, 'socks', L(.45), 2.0, .7, .5, rz=3); poster(E, 'rules', .46, .62, lambda p: (p.text('RULES', .23, .08, .1, 'tomato', wob=2), p.text('1. no dye\n2. no die\n3. no goats\n4. ok 1 goat', .23, .36, .078, 'ink', 'hand', wob=2)), ppm=380); pin(E, 'rules', L(1.25), 2.02, .46, .62, rz=-3)
    pipe(E, [(L(-5.3), 2.0, .1), (L(-3.05), 2.0, .1), (L(-3.05), 2.8, .1), (L(3.2), 2.8, .1), (L(3.2), 1.9, .2)], .05, 'copper')
    # boiler
    with E.at(L(3.45), 0, .55):
        E.cyl(0, .16, 0, .42, 1.62, 'enamel', 18, b=.1); [E.box(.24*math.cos(a), 0, .24*math.sin(a), .07, .18, .07, 'dsteel', .01) for a in (.8, 2.4, 3.9, 5.5)]; [E.lathe([(.425, 0), (.44, .02), (.44, .06), (.425, .08)], 'copper', 18, y=h) for h in (.45, 1.4)]
        E.cyl(0, 1.05, .4, .13, .05, 'cream', 14, axis='z'); E.tube([(0, 1.05, .46), (.07, 1.12, .46)], .012, 'tomato', 4); E.box(0, .5, .4, .26, .2, .06, 'plum', .02); E.box(0, .54, .42, .16, .08, .05, 'glow_tomato', .01); E.cyl(0, 1.76, 0, .1, .3, 'steel', 10)
        with E.at(0, 1.26, .425, rz=8): E.quad(0, 0, .01, .4, .07, 'tape')
    # table: folding station with fan
    with E.at(L(1.0), 0, .55):
        E.box(0, .78, 0, 1.9, .06, .8, 'wood', .015); [E.box(sx*.85, 0, sz*.3, .06, .78, .06, 'wood2', .01) for sx in (-1, 1) for sz in (-1, 1)]; E.box(0, .3, 0, 1.75, .03, .65, 'wood2', .01)
        with E.at(-.6, .84, 0, ry=6): [E.box(0, i*.07, 0, .45, .065, .34, CL[(i*5+2) % 6], .025) for i in range(6)]
        with E.at(-.05, .84, .05, ry=-5): [E.box(0, i*.07, 0, .42, .065, .34, CL[(i+3) % 6], .025) for i in range(3)]
        with E.at(.02, 1.05, .05, ry=20): E.prism([(-.17, 0), (.17, 0), (.12, .09), (-.15, .11)], .13, 'teal', z=-.06); E.tube([(-.1, .1, 0), (-.08, .17, 0), (.1, .17, 0), (.1, .09, 0)], .016, 'ink', 5)
        with E.at(.6, .84, 0, ry=18): E.cyl(0, 0, 0, .16, .04, 'mint', 12); E.cyl(0, .04, -.03, .025, .2, 'mint', 8); E.ball(0, .36, -.08, .08, 'mint', 8, 5); 
        with E.at(.6, 1.2, 0, ry=18): fan(E, 'spin_deskfan', .2, 4, 'tomato', 'chrome')
        with E.at(-.45, .33, 0): crate(E, .6, .26, .45); [E.ball(-.2+.1*i, .26, .06*(-1)**i, .1, CL[(i*3) % 6], 8, 4, sy=.7) for i in range(5)]
        with E.at(.45, .33, 0, ry=10): cardbox(E, .5, .3, .42, open=False)
        with E.at(.72, .84, .28): cup(E)
# sock mountain
with E.at(-5.25, 0, -1.35):
    rn = random.Random(12)
    for k in range(34):
        t = k/34; a = k*2.4; r = .55*(1-t)**.7; E.ball(r*math.cos(a), .06+.62*t, r*math.sin(a)*1.25, rn.uniform(.1, .17), CL[rn.randrange(6)], 8, 4, sy=.6)
    with E.at(.05, .72, 0, ry=62): E.box(0, 0, 0, .03, .5, .03, 'wood', .005); poster(E, 'single', .62, .3, lambda p: p.text('SINGLES\nMEET HERE', .31, .15, .1, 'tomato', wob=3), ppm=360); E.box(0, .32, .02, .64, .32, .02, 'wood', .006); E.quad(0, .48, .033, .6, .29, 'single', dens=2)
    for a, h in ((.3, .52), (1.2, .5), (-.4, .42)):
        with E.at(.42*math.cos(a), h, .42*math.sin(a), ry=60, rx=-40): sock(E, CL[int(a*7) % 6])
# corner: mop, bucket, laundry cart
with E.at(-5.45, 0, -4.85): bucket(E, 'mustard', .2, .32, 'glass'); E.tube([(.05, .2, 0), (-.3, 1.75, -.3)], .018, 'wood', 5); 
with E.at(-5.35, 0, -3.95, ry=80):
    E.box(0, .22, 0, .85, .52, .6, 'denim', .06, tx=1.1, tz=1.1); E.tube([(-.47, .76, -.33), (.47, .76, -.33), (.47, .76, .33), (-.47, .76, .33)], .022, 'steel', 6, closed=True); [E.cyl(sx*.35-.02, .0, sz*.24, .055, .04, 'rubber', 8, axis='x') for sx in (-1, 1) for sz in (-1, 1)]; [E.tube([(sx*.35, .08, sz*.24), (sx*.4, .3, sz*.28)], .015, 'steel', 4) for sx in (-1, 1) for sz in (-1, 1)]
    [E.ball(.28*math.cos(i*2.4), .78+.05*(i % 3), .17*math.sin(i*2.4), .16, CL[i % 6], 8, 4, sy=.65) for i in range(8)]
# front, low things
poster(E, 'wet', .34, .42, lambda p: (p.text('WET', .17, .13, .13, 'ink', wob=2), p.text('(emotionally)', .17, .26, .052, 'ink', 'hand')), base='mustard', ppm=360)
with E.at(4.75, 0, 2.6, ry=40):
    for s_ in (1, -1):
        with E.at(0, .62, 0, ry=0 if s_ > 0 else 180, rx=-14): E.box(0, -.62, 0, .42, .62, .025, 'mustard', .01, tx=.75); E.quad(0, -.34, .016, .32, .4, 'wet', dens=1.8) if s_ > 0 else 0
with E.at(-5.3, 0, 4.2, ry=70): crate(E, .6, .3, .45); [E.ball(-.15+.1*i, .26, .05*(-1)**i, .12, CL[(i*2+1) % 6], 8, 4, sy=.7) for i in range(4)]
with E.at(.6, .03, 4.42, ry=70, rx=-90): sock(E, 'cT', .9)
with E.at(4.78, 0, 4.35, ry=20): E.lathe([(0, 0), (.24, 0), (.32, .3), (.34, .3), (.34, .34), (.3, .34), (.28, .2), (0, .2)], 'cP', 14); [E.ball(.13*math.cos(i*1.6), .28, .13*math.sin(i*1.6), .13, CL[i], 8, 4, sy=.7) for i in range(4)]
# indoor washing line across the corner
P = [(X0+.03, 2.75, -2.6), (-4.9, 2.55, -4.1), (-3.3, 2.75, Z0+.03)]; E.tube(P, .009, 'cream', 4, n=5); Q = catmull(P, 20)
shirt = [(-.2, 0), (-.08, 0), (0, -.05), (.08, 0), (.2, 0), (.36, -.16), (.27, -.26), (.19, -.18), (.19, -.56), (-.19, -.56), (-.19, -.18), (-.27, -.26), (-.36, -.16)]
for t, k, m in ((.2, 0, 'cT'), (.41, 1, 'cC'), (.6, 0, 'denim'), (.8, 1, 'cM')):
    q = Q[int(t*(len(Q)-1))]
    with E.at(*q, ry=48):
        if k: cloth(E, .5, .62, m, .02, 1.5, (6, 4))
        else: E.prism([(x*.95, y*.95) for x, y in shirt], .03, m, z=-.015)
        for sx in (-.15, .15): E.box(sx, -.03, .01, .025, .07, .03, 'wood', .005)
bulbs(E, (X0+.05, 2.95, 4.4), (X0+.05, 2.95, -.1), 8, .16, .035, 'glow_mustard')

E.info.update(outlets=[[1.72, 1.62, Z0+.06], [X0+.06, .6, -2.9]], smoke=[[-1.45, .9, -4.5], [-5.45, 2.1, 3.45]])
def ref(p): p.a = p.a*(1+np.linspace(2, 6, p.H)[:, None, None]); [p.rect(.3+i*1.25, .35, .9, .07, '#fff6df') for i in range(3)]; p.rect(.6, 1.2, 1, .5, 'mustard', .5, .1)
E.card(-9, 13, -9, 32, 16, ref, .7, ry=45, rx=42)
E.world('#4f8f8a', .5); E.light('AREA', (6, 11, 5), 1450, '#ffd2a8', 1.8, to=(-.5, 0, -.5)); E.light('AREA', (-7, 11, 9), 330, '#8fd6cc', 6, to=(0, 0, 0))
E.light('AREA', (-2.3, 2.7, -4.9), 60, '#fff0c8', 2, to=(-2.3, 0, -3.6)); E.light('SPOT', (DX+.1, 1.8, Z0-.1), 130, '#ffd08a', .3, to=(DX+.5, 0, -2.6), spot=90); E.light('POINT', (DX, 2.6, Z0+.4), 16, '#7dffcf', .3); E.light('POINT', (4.3, 1.2, -4.4), 10, '#ffd9a0', .3)
E.light('AREA', (3, .6, 15), 700, '#8fd6cc', 4, to=(0, -.6, 4)); E.light('AREA', (15, .6, 3), 700, '#ffc890', 4, to=(4, -.6, 0))
E.exposure = 1.0; E.sat = 1.18
E.main()
