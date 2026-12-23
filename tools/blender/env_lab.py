"""4. The frontier lab. Everything is finally expensive. The tape is load-bearing."""
from env_props import *
E = Env('lab', 14, 10, 9); palette(E, .12)
X0, X1, Z0, Z1 = -8.7, 7.9, -6.7, 5.9; W, D = X1-X0, Z1-Z0; H = 3.5; T_ = .4
E.info.update(crumb=[0, 0], door=[4.3, -5.5], sky='#1c3640', key='#ffdfb4', fill='#86c2bb', look=[-.55, .35, -.55], dist=30.5)
fx, fz = lambda x: x-X0, lambda z: z-Z0
m = E.mat; m('panel', '#ece3cf', .4, var=.03, grime=.05, bump=.02); m('panel2', '#cfe0d3', .4, var=.03, grime=.05, bump=.02); m('walnut', '#8a5534', .45, var=.22, grime=.05, bump=.03, coat=.25); m('brass', '#e2a94a', .22, 1, var=.05, grime=0, bump=.02); m('blackg', '#1b2126', .12, var=.02, grime=0, bump=0, coat=.5)
m('bean', '#d9482a', .95, var=.1, grime=.05, bump=.2); m('bean2', '#e5a02c', .95, var=.1, grime=.05, bump=.2); m('rug', '#2f7f7a', 1, var=.12, grime=0, bump=.3); m('marble', '#f3ede0', .15, var=.05, grime=0, bump=0, coat=.4)
CL = ['tomato', 'mustard', 'mint', 'pink', 'cream', 'teal']

p = Paint('lab_floor', W, D, 105, '#e3d9c4', .3)
rn = random.Random(4); r_ = np.random.RandomState(2)
for c, cell, th in (('#c9ba9e', .07, .8), ('#a9c8b8', .08, .88), ('#dfa88c', .075, .91), ('#a0918c', .055, .93), ('#fbf5e6', .1, .72)): p.tint(np.clip((p.noise(cell, 1)-th)*14, 0, 1), c, .55)     # terrazzo
p.tiles(1, 1, .012, '#c08f3e', .85, cvar=.03, rvar=.08, bevel=.01, z=.4, x0=fx(0) % 1, y0=fz(0) % 1); p.var(.04, 1.2)
for x0, z0, w, d in ((-7.35, -5.35, 14.7, .16), (-7.35, 5.19, 14.7, .16), (-7.35, -5.35, .16, 10.7), (7.19, -5.35, .16, 10.7)): p.rect(fx(x0), fz(z0), w, d, '#5fa596', .85, rough=.25)
for x, z, a in ((2.2, 1.3, 20), (-4.1, 3.2, -30)):                      # structural tape
    for s_ in (45, -45):
        t = math.radians(a+s_); dx, dz = math.cos(t)*.42, math.sin(t)*.42; nx, nz = -math.sin(t)*.07, math.cos(t)*.07
        p.poly([(fx(x-dx+nx), fz(z-dz+nz)), (fx(x+dx+nx), fz(z+dz+nz)), (fx(x+dx-nx), fz(z+dz-nz)), (fx(x-dx-nx), fz(z-dz-nz))], '#c3cacd', .95, rough=.35, z=.5)
p.crack(fx(1.4), fz(1.9), 1.5, -35, c='#5a4a44', w=.02); p.crack(fx(-4.6), fz(3.4), 1.0, -20, c='#5a4a44', w=.02)
p.text('PLEASE DO NOT\nDIG HERE', fx(5.2), fz(4.15), .3, '#d9482a', 'black', k=.75, wear=.1)
p.disc(fx(-.4), fz(-3.3), .16, '#a87b4c', .35); p.disc(fx(-.4), fz(-3.3), .13, '#e3d9c4', .5)                    # somebody's mug
pawtrail(p, [(fx(4.3), fz(-5)), (fx(3.4), fz(-3)), (fx(.2), fz(-2.2)), (fx(-4.6), fz(-3))], c='#b08a5c', k=.5, s=.085)
E.mat('floor', img=p.save(), grime=0, bumpk=.25, bdist=.008)
with E.obj('floor'): E.ground(X0, Z0, X1, Z1, 0, 'floor', dens=1.1)
E.mat('foil', '#d8b04c', .4, .6, var=.1, grime=0); E.mat('earth', '#86654e', .9, var=.25, bump=.2, grime=0)
slab(E, X0-T_, Z0-T_, X1+.1, Z1+.1, [(.14, 'panel', 0), (.1, 'brass', .05), (.34, 'earth', .03), (.34, 'brickc', .08)], y=-.02)
E.ground(X0, Z1, X1+.1, Z1+.1, 0, 'panel'); E.ground(X1, Z0, X1+.1, Z1, 0, 'panel')
with E.at(0, 0, Z1+.07):      # foundations: invoices, coins and the old alley
    for i in range(9):
        with E.at(-7.6+i*1.75, -.46, 0, rz=(i*53) % 60-30): E.box(0, 0, 0, .26, .17, .03, 'paper', .004) if i % 2 else E.cyl(0, 0, 0, .09, .03, 'mustard', 14, axis='z')
    with E.at(-3.4, -.56, .02): cardbox(E, .3, .22, .12, open=False)
with E.at(X1+.07, 0, 0, ry=90): [E.cyl(-4.8+i*1.7, -.42, 0, .09, .03, 'mustard', 14, axis='z') for i in range(7)]

def panels(name, w):
    p = Paint(name, w, H, 105, '#eee4ce', .45); p.tiles(1.1, 1.16, .02, '#a89a80', .7, cvar=.035, bevel=.03, z=1, alt='#dfe6d6', altk=.8); p.rect(0, H-.55, w, .55, '#8a5534', .96, rough=.45); p.rect(0, H-.6, w, .05, '#d9a040', 1, rough=.25)
    xx = np.arange(p.W)/p.ppm; m = np.zeros((p.H, p.W)); m[int((H-.54)*p.ppm):] = ((xx/.14) % 1 < .12)*1.0; p.tint(m, '#4d2d1c', .8, z=-1); p.var(.04, .7); return p
p = panels('lab_back', W); E.mat('backwall', img=p.save(), grime=0, bumpk=.4)
DX = 4.3
with E.at(X0, 0, Z0): wall(E, W, H, T_, 'backwall', 'panel', [(fx(DX)-.62, 0, fx(DX)+.62, 2.3, .3)]); E.box(W/2, H, -T_/2, W+.1, .12, T_+.12, 'walnut', .035)
poster(E, 'line', 3.3, 1.7, lambda p: (p.tint(np.linspace(0, 1, p.H)[:, None]*np.ones((1, p.W)), '#1f5557', .7), [p.line([(.2, .3+i*.28), (3.1, .3+i*.28)], .008, 'mint', .25) for i in range(5)],
    p.text('LINE', .5, .26, .24, 'cream', 'black'), p.line([(.25, 1.42), (.6, 1.38), (.95, 1.42), (1.3, 1.3), (1.65, 1.33), (2.0, 1.12), (2.35, .98), (2.62, .55), (2.86, .2)], .055, 'tomato'), p.poly([(2.95, .06), (2.98, .32), (2.72, .22)], 'tomato'), p.text('what line?', 1.32, .84, .19, 'mustard', 'hand', wob=3, ang=6), [p.rect(.3+i*.2, 1.62-.04*(1+i % 4), .12, .04*(1+i % 4), ['mint', 'mustard'][i % 2], .8) for i in range(13)]), base='#12303a', ppm=170)
nt = E.mats['line'].node_tree; bs = nt.nodes['Principled BSDF']; nt.links.new(bs.inputs['Base Color'].links[0].from_socket, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1.3
with E.at(0, 0, Z0):
    # racks
    names = ['THINKING', 'THINKING\nHARDER', 'HEATER', 'TOAST', 'VIBES', 'BACKUP\n(also toast)']
    for i in range(6):
        with E.at(-6.75+i*1.02, 0, .5):
            E.box(0, 0, 0, .98, 2.5, .95, 'walnut', .05); E.box(0, .12, .47, .82, 2.02, .02, 'blackg', .01)
            for r in range(9):
                y = .2+r*.21
                if i == 3 and r in (3, 4): continue
                E.box(0, y, .485, .74, .17, .03, ('dsteel', 'ink', 'plum')[(r+i) % 3], .012)
                for k in range(3): E.box(-.29+k*.085, y+.06, .503, .045, .035, .012, ('glow_mint', 'glow_mustard', 'glow_mint', 'glow_tomato', 'glow_mint')[(r*2+k*3+i) % 5], .003)
                E.box(.17, y+.035, .503, .3, .02, .006, 'dark', .001); E.box(.17, y+.09, .503, .3, .02, .006, 'dark', .001)
            if i == 3:  # an actual toaster
                with E.at(0, .86, .52): E.box(0, 0, 0, .5, .3, .24, 'chrome', .06); [E.box(-.02, .28, z, .3, .13, .035, 'ptape', .015) for z in (-.05, .06)]; E.box(.27, .16, 0, .05, .04, .07, 'ink', .01)
            if i in (1, 5): 
                with E.at(.1, 1.2, .5, rz=-32 if i == 1 else 24): E.box(0, -.05, 0, 1.0, .1, .012, 'tape', .002)
            t = names[i]; poster(E, 'rk%d' % i, .7, .24, lambda p, t=t: p.text(t, .35, .12, .11 if '\n' not in t else .085, 'ink', wob=1.5), base=('mint', 'mustard', 'tomato', 'cream', 'pink', 'mustard')[i], ppm=240); E.quad(0, 2.32, .482, .7, .24, 'rk%d' % i, dens=1.8)
            if i in (0, 2, 4):
                with E.at(0, 2.5, .0): pipe(E, [(0, 0, 0), (0, .5, 0), (0, .5, -.45)], .09, 'brass' if i == 2 else 'steel', 9, flange=False)
            if i == 1:
                with E.at(0, 2.5, 0, ry=8): cardbox(E, .55, .34, .45, open=False)
            if i == 5:
                with E.at(0, 2.5, 0): plant(E, .6, 10, 'cream', seed=2, r=.12)
            if i == 3:
                with E.at(0, 2.5, .05): bucket(E, 'tomato', .17, .26)
    # the line
    with E.at(1.35, 1.95, .06): E.box(0, -.95, -.02, 3.55, 1.95, .12, 'walnut', .06); E.quad(0, .025, .105, 3.3, 1.7, 'line', dens=1.4)
    with E.at(2.7, 2.72, .18, rz=-38): E.box(0, 0, 0, .7, .1, .012, 'tape', .002)
    E.box(1.35, .74, .5, 3.5, .08, .85, 'marble', .03); [E.box(1.35+sx*1.55, 0, .45, .3, .74, .7, 'walnut', .03) for sx in (-1, 1)]
    for x, a, t, g in ((.15, 10, 'mint', 'glow_mint'), (1.15, -4, 'tomato', 'glow_mustard')):
        with E.at(x, .82, .45, ry=a): E.cyl(0, 0, 0, .15, .03, 'brass', 12); E.cyl(0, .02, 0, .03, .14, 'brass', 8); E.box(0, .14, 0, .68, .42, .07, t, .03); E.box(0, .18, .035, .58, .32, .012, g, .008); E.box(0, .0, .27, .5, .03, .16, 'cream', .01)
    poster(E, 'oops', .8, .5, lambda p: (p.text('DAYS SINCE\nLAST OOPS', .4, .14, .1, 'ink', wob=1), p.rect(.27, .26, .26, .2, 'ink'), p.text('0', .4, .36, .19, 'tomato', 'mono')), base='mustard', ppm=260)
    with E.at(2.3, .82, .5, ry=-10): E.box(0, 0, 0, .84, .54, .05, 'walnut', .012); E.quad(0, .27, .03, .8, .5, 'oops', dens=1.8)
    with E.at(1.78, .82, .6): mug(E, 'teal')
    with E.at(2.95, .82, .4): plant(E, .4, 7, 'tomato', seed=8, r=.08, spread=.15)
    with E.at(.65, 0, 1.15, ry=160): E.cyl(0, 0, 0, .24, .05, 'brass', 12); E.cyl(0, .05, 0, .035, .4, 'steel', 8); E.lathe([(0, .42), (.27, .44), (.31, .53), (.26, .55), (0, .52)], 'bean', 14); E.box(0, .55, -.27, .5, .42, .09, 'bean', .05)
    # door
    for sx in (-1, 1): E.box(DX+sx*.68, 0, .02, .14, 2.42, .2, 'brass', .03)
    E.box(DX, 2.3, .02, 1.5, .14, .2, 'brass', .03); E.quad(DX, 1.15, -.29, 1.24, 2.3, 'glow_cream'); E.box(DX-.42, 0, -.12, .5, 2.3, .07, 'mint', .015); E.box(DX+.56, 0, -.12, .16, 2.3, .07, 'mint', .012); E.cyl(DX-.42, 1.5, -.08, .15, .02, 'glow_cream', 14, axis='z', b=0)
    with E.at(DX+.86, 1.2, 0): E.box(0, 0, .03, .16, .24, .05, 'blackg', .012); E.box(0, .13, .06, .1, .06, .01, 'glow_mint', .003)
    with E.at(DX, 2.72, .08): E.box(0, -.12, -.04, 1.75, .56, .06, 'ink', .025); E.neon('LAB-ISH', 0, 0, .03, .32, 'glow_mint', r=.022)
    # the holy bin
    with E.at(6.75, 0, .72):
        E.cyl(0, 0, 0, .56, .5, 'marble', 20, b=.03); E.cyl(0, .5, 0, .5, .03, 'brass', 20)
        with E.at(0, .53, 0, ry=-12, k=.82): bin_(E, 'brass', 0, w=.6)
        for sx in (-1, 1):
            for sz in (-1, 1): E.tube([(sx*.42, .5, sz*.42), (sx*.42, 1.6, sz*.42)], .015, 'brass', 5)
        E.tube([(-.42, 1.6, -.42), (.42, 1.6, -.42), (.42, 1.6, .42), (-.42, 1.6, .42)], .022, 'brass', 5, closed=True); poster(E, 'began', .72, .22, lambda p: p.text('WHERE IT BEGAN', .36, .11, .075, 'cream', 'serif'), base='#3a2a20', ppm=300)
        with E.at(0, .26, .555, rx=0): E.quad(0, 0, .012, .72, .22, 'began', dens=2)
    with E.at(6.75, 2.55, .02): E.box(0, -.34, 0, 1.0, .74, .05, 'brass', .02); poster(E, 'port', .86, .6, lambda p: (p.disc(.43, .72, .34, '#6b7a80'), p.disc(.43, .3, .17, '#8c8f92'), p.disc(.31, .15, .05, '#5d6266'), p.disc(.55, .15, .05, '#5d6266'), p.disc(.36, .29, .062, 'ink'), p.disc(.5, .29, .062, 'ink'), p.disc(.36, .285, .02, 'cream'), p.disc(.5, .285, .02, 'cream'), p.disc(.43, .37, .055, 'cream'), p.disc(.43, .35, .02, 'ink')), base='#a6452f', ppm=260); E.quad(0, .03, .03, .86, .6, 'port', dens=1.6)
    with E.at(-1.03, 1.35, 0): pass
    with E.at(3.27, .4, 0): outlet(E, 1)
# corner: the quantum chandelier (it is a lamp)
with E.at(-7.95, 0, -5.95):
    E.tube([(0, 3.45, 0), (0, 2.95, 0)], .02, 'brass', 5); E.box(0, 3.43, -.3, .1, .07, .9, 'walnut', .02)
    for y, r in ((2.9, .42), (2.55, .36), (2.22, .29), (1.92, .21), (1.66, .13)): E.cyl(0, y, 0, r, .045, 'brass', 18)
    for k in range(6): a = k*1.047; E.tube([(.3*math.cos(a), 2.9, .3*math.sin(a)), (.24*math.cos(a), 2.24, .24*math.sin(a)), (.1*math.cos(a), 1.68, .1*math.sin(a))], .013, 'copper', 4)
    for k in range(5): a = k*1.257+.4; E.tube([(.34*math.cos(a), 2.88, .34*math.sin(a)), (.4*math.cos(a), 2.7, .4*math.sin(a)), (.28*math.cos(a+.3), 2.58, .28*math.sin(a+.3))], .012, 'brass', 4, n=3)
    E.ball(0, 1.52, 0, .11, 'glow_cream', 12, 7); E.cyl(0, 0, 0, .42, .05, 'marble', 18); plant(E, 1.05, 13, 'mint', seed=5, r=.24, spread=.4)

# ---- left wall
p = panels('lab_left', D); E.mat('leftwall', img=p.save(), grime=0, bumpk=.4); L = lambda z: Z1-z
def dusk(p):
    p.tint(np.linspace(0, 1, p.H)[:, None]**1.3*np.ones((1, p.W)), '#ff9d63', 1); p.tint(np.clip(p.noise(.7)-.55, 0, 1)*1.6*np.linspace(.3, 1, p.H)[:, None], '#ffcf98', .6); p.disc(3.1, 1.12, .24, '#fff0c4'); rn = random.Random(2)
    for i in range(26): x = i*.165; h = .25+.55*rn.random(); p.rect(x, p.h-h, .16, h, '#3a4f63'); [p.rect(x+.03+.06*(j % 2), p.h-h+.05+.07*(j//2), .03, .035, 'mustard') for j in range(int(h/.08)*2) if rn.random() < .5]
    p.rect(1.6, 1.05, .36, 1, '#27394a'); p.text('KEBAB', 1.78, 1.13, .085, 'tomato')
poster(E, 'dusk', 4.1, 1.75, dusk, base='#4d7f96', ppm=130); nt = E.mats['dusk'].node_tree; bs = nt.nodes['Principled BSDF']; nt.links.new(bs.inputs['Base Color'].links[0].from_socket, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1.15
with E.at(X0, 0, Z1, ry=90):
    a, b = L(4.7), L(.6); c = (a+b)/2; wall(E, D, H, T_, 'leftwall', 'panel', [(a, 1.0, b, 2.75, .3)]); E.box(D/2, H, -T_/2, D+.1, .12, T_+.12, 'walnut', .035)
    E.quad(c, 1.875, -.28, b-a, 1.75, 'dusk', dens=1.2); [E.box(a+(b-a)*i/4, 1.0, 0, .08, 1.75, .12, 'brass', .02) for i in range(5)]; E.box(c, .93, .08, b-a+.2, .08, .34, 'walnut', .02); E.box(c, 2.72, 0, b-a+.16, .1, .14, 'brass', .02)
    with E.at(a+.5, 1.01, .1): plant(E, .5, 9, 'mustard', seed=1, r=.09, spread=.18)
    with E.at(b-.45, 1.01, .1, ry=10): books(E)
    with E.at(b-.95, 1.01, .1): can(E); 
    # whiteboard
    poster(E, 'plan', 2.0, 1.2, lambda p: (p.text('THE PLAN', .62, .15, .17, 'tomato', wob=3), p.text('1. A.I.\n2. ???\n3. nap', .52, .56, .2, '#2f6f7a', 'hand', wob=3), p.disc(1.42, .52, .3, '#2f6f7a'), p.disc(1.42, .52, .275, 'white' if False else '#f4f0e6'), p.disc(1.32, .46, .035, '#2f6f7a'), p.disc(1.52, .46, .035, '#2f6f7a'), p.line([(1.3, .6), (1.42, .66), (1.54, .6)], .025, '#2f6f7a'), p.text('big toaster?', 1.42, .96, .14, 'tomato', 'hand', wob=3), p.line([(.2, 1.02), (.9, .98)], .02, 'mustard')), base='#f4f0e6', ppm=190)
    with E.at(L(-1.35), 2.0, 0): E.box(0, -.68, .0, 2.14, 1.34, .06, 'brass', .025); E.quad(0, 0, .036, 2.0, 1.2, 'plan', dens=1.6); E.box(.2, -.72, .07, 1.2, .035, .12, 'brass', .01); [E.cyl(0+.15*i, -.68, .06, .015, .12, CL[i], 6, axis='x', b=0) for i in range(3)]
    # coffee counter
    with E.at(L(-1.35), 0, .42):
        E.box(0, 0, 0, 2.3, .88, .74, 'walnut', .03); E.box(0, .88, .02, 2.42, .07, .82, 'marble', .025); [E.box(-.72+k*.72, .1, .375, .66, .68, .02, 'mint', .015) for k in range(3)]; [E.cyl(-.5+k*.72, .5, .39, .025, .03, 'brass', 8, axis='z') for k in range(3)]
        with E.at(-.6, .95, 0): 
            E.box(0, 0, 0, .72, .08, .5, 'brass', .03); E.box(0, .08, -.12, .7, .5, .28, 'brass', .05); E.box(0, .42, .06, .72, .2, .46, 'brass', .06); [E.cyl(sx*.17, .34, .16, .04, .09, 'steel', 8) for sx in (-1, 1)]; E.box(0, .47, .29, .26, .09, .012, 'glow_mustard', .004); [E.cyl(-.25+k*.12, .62, 0, .04, .06, 'cream', 8) for k in range(5)]
        with E.at(-.77, 1.03, .16): cup(E, 'cream', .045, .08)
        with E.at(.12, .95, .1, ry=20): pizza(E); 
        with E.at(.12, 1.0, .1, ry=-5): pizza(E, 'card2')
        with E.at(.55, .95, -.05): E.box(0, 0, 0, .3, .24, .3, 'tomato', .02)
        with E.at(.92, .95, .05): mug(E, 'mint')
    with E.at(L(.42), .5, 0): outlet(E, 2)
    # coolant tanks: definitely not soup
    poster(E, 'soup', .5, .24, lambda p: p.text('NOT SOUP', .25, .12, .095, 'ink', wob=2), base='mustard', ppm=300)
    for i in range(3):
        with E.at(L(-3.35-i*.88), 0, .5):
            E.cyl(0, 0, 0, .37, .3, 'brass', 18); E.cyl(0, .3, 0, .29, 1.55-.0, 'glow_mint', 16, b=0, dens=.3); E.cyl(0, 1.85, 0, .37, .22, 'brass', 18)
            for k in range(6): a_ = k*1.047+.5; E.tube([(.33*math.cos(a_), .3, .33*math.sin(a_)), (.33*math.cos(a_), 1.85, .33*math.sin(a_))], .018, 'brass', 5)
            [E.ball(.12*math.cos(k*2.2), .55+.3*k, .3+.0*k, .045, 'mint', 7, 5) for k in range(4)]
            pipe(E, [(0, 2.07, 0), (0, 2.5+.12*i, 0), (0, 2.5+.12*i, -.45)], .06, ('copper', 'tomato', 'steel')[i], 8, flange=False)
            if i == 1:
                with E.at(0, .16, .37, rz=-5): E.quad(0, 0, .02, .5, .24, 'soup', dens=1.8)
    # vents with fans
    with E.at(L(-5.85), 2.55, .05): E.cyl(0, 0, -.05, .36, .05, 'dark', 18, axis='z', b=0); fan(E, 'spin_vent', .32, 6, 'mint', 'brass')
for i, z in enumerate((3.9, 2.65, 1.4)):         # pendants over the lounge
    E.tube([(X0+.05, 3.4, z), (X0+.75, 3.45, z), (X0+.8, 2.98, z)], .014, 'brass', 5); E.lathe([(.27, 0), (.2, .13), (.06, .2), (0, .21)], CL[i], 14, X0+.8, 2.78, z)
    with E.at(X0+.8, 2.77, z):
        if i == 1:
            with E.obj('flicker_lamp'): E.ball(0, 0, 0, .085, 'glow_cream', 10, 6)
        else: E.ball(0, 0, 0, .085, 'glow_cream', 10, 6)
# lounge
E.box(X0+.82, .002, 2.65, 1.35, .025, 3.9, 'rug', .012)
def beanbag(m, seed): E.lathe([(0, 0), (.36, .0), (.46, .14), (.44, .32), (.3, .5), (.12, .6), (0, .6)], m, 14, wob=lambda a, h: 1+.06*math.sin(3*a+seed)+(.12*math.cos(a) if h > .3 else 0), angle=80)
with E.at(X0+.62, .02, 3.85, ry=30): beanbag('bean', 1)
with E.at(X0+.6, .02, 1.35, ry=-20): beanbag('bean2', 3)
with E.at(X0+.85, .025, 2.6): E.cyl(0, 0, 0, .06, .34, 'brass', 8); E.cyl(0, .34, 0, .42, .05, 'marble', 18)
with E.at(X0+.75, .415, 2.55, ry=15): pizza(E)
with E.at(X0+1.08, .415, 2.75): can(E, 'mint')
with E.at(X0+.95, .415, 2.35): cup(E, 'tomato')
with E.at(X0+.5, .02, 5.1, ry=60): cardbox(E, .62, .46, .5); E.ball(0, .4, 0, .14, 'teal', 8, 5)
# front: vacuum with ambitions, tape roll, cable reel
with E.at(6.4, 0, 5.52, ry=20): E.cyl(0, .01, 0, .25, .11, 'cream', 18, b=.03); E.cyl(0, .12, 0, .1, .02, 'mint', 12); [(E.ball(sx*.08, .13, .16, .045, 'white', 8, 5), E.ball(sx*.08, .14, .195, .02, 'ink', 6, 4)) for sx in (-1, 1)]; E.box(0, .125, -.12, .3, .012, .07, 'tape', .002)
with E.at(-3.6, 0, 5.55): E.lathe([(.12, 0), (.24, 0), (.24, .11), (.12, .11), (.12, 0)], 'tape', 18)
with E.at(-5.6, 0, 5.52, ry=10): E.cyl(0, 0, 0, .27, .03, 'wood', 14); E.cyl(0, .03, 0, .19, .2, 'mustard', 14); E.cyl(0, .23, 0, .27, .03, 'wood', 14)
with E.at(7.5, 0, -4.4, ry=-60): cardbox(E, .6, .5, .5, open=False)
with E.at(7.48, .5, -4.4, ry=-30): cardbox(E, .42, .32, .36)
bulbs(E, (X0+.06, 3.3, .3), (X0+.06, 3.35, -5.2), 9, .14, .035, 'glow_mustard')

E.info.update(outlets=[[3.27, .4, Z0+.06], [X0+.06, .5, .42]], smoke=[[-8.1, 1.7, -1.9], [-4.71, 3.1, -6.3]])
def ref(p): p.a = p.a*(1+np.linspace(3, 9, p.H)[:, None, None]); [p.rect(.2+i*.62, .2+.35*(i % 2), .5, .09, '#fff0d0') for i in range(6)]; p.rect(0, 1.1, 4, .5, '#ffb27a', .7, .15)
E.card(-13, 17, -13, 44, 20, ref, .9, ry=45, rx=42)
E.world('#7fb0ae', .58); E.light('AREA', (9, 15, 7), 2500, '#ffd6a6', 2.4, to=(-.5, 0, -.5)); E.light('AREA', (-9, 15, 13), 560, '#9fded6', 8, to=(0, 0, 0))
E.light('AREA', (X0+.1, 1.9, 2.65), 170, '#ff9d63', 2.4, to=(-3, 0, 2.4)); E.light('SPOT', (DX+.1, 2, Z0-.1), 160, '#ffd9a0', .3, to=(DX+.3, 0, -4), spot=100)
E.light('AREA', (1.35, 1.9, Z0+.25), 40, '#7fd8c4', 2, to=(1.35, .5, -4)); E.light('POINT', (DX, 2.8, Z0+.45), 18, '#7dffcf', .3); E.light('POINT', (-7.6, 1.1, -4.2), 18, '#7dffcf', .3); E.light('SPOT', (6.75, 3.3, Z0+1.6), 120, '#ffe0b0', .15, to=(6.75, .6, Z0+.7), spot=45)
for z in (3.9, 2.65, 1.4): E.light('POINT', (X0+.8, 2.66, z), 16, '#ffc583', .1)
E.light('AREA', (3, .6, 20), 1200, '#9fded6', 5, to=(0, -.6, 6)); E.light('AREA', (20, .6, 3), 1200, '#ffc890', 5, to=(8, -.6, 0))
E.exposure = .82; E.sat = 1.15
E.main()
