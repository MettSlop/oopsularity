"""4. The frontier lab. Everything is finally spotless: white, pale grey, glass and exactly one blue. Then the raccoon moved in."""
from env_props import *
BLUE = '#1c58ff'; SLATE = '#46525f'
E = Env('lab', 14, 10, 9)
E.glow('glow_white', '#eef4ff', 3, '#ffffff'); E.glow('glow_blue', '#1450ff', 2.2, '#2f6cff'); E.glow('glow_mint', '#1450ff', 2.2, '#4a86ff')      # the kit's LEDs go blue in here
palette(E, 0, white='#f3f6fa', cream='#e9eef3', steel='#b4bec8', dsteel='#8996a3', card='#c98d4e', card2='#ad7337', ptape='#d39a48', tape='#a9b2ba', ink='#2a313a', teal='#3c6b52')
X0, X1, Z0, Z1 = -8.7, 7.9, -6.7, 5.9; W, D = X1-X0, Z1-Z0; H = 3.5; T_ = .4
E.info.update(crumb=[0, 0], door=[4.3, -5.5], sky='#b7c5d6', key='#ffffff', fill='#e4eeff', keyI=1.75, fillI=1.7, ground='#b9c2ce', keyPos=[3.4, 11.2, 3.0], look=[-.55, .35, -.55], dist=30.5)
fx, fz = lambda x: x-X0, lambda z: z-Z0
g_ = os.path.join(ROOT, 'assets', 'font', '%s.woff2'); FONTS.update(thin=g_ % 'clean', clean=g_ % 'cleanb', marker=g_ % 'marker')
m = E.mat; m('panel', '#eceff4', .35, var=.015, grime=0, bump=0); m('pale', '#d5dde6', .4, var=.015, grime=0, bump=0); m('gloss', '#f6f8fb', .12, var=.01, grime=0, bump=0, coat=.5); m('silver', '#c3ccd6', .22, .9, var=.03, grime=0, bump=0); m('blue1', BLUE, .35, var=.02, grime=0, bump=0, coat=.3); m('navy', '#111a2c', .1, var=0, grime=0, bump=0, coat=.6)
m('rug', '#c6d0db', 1, var=.05, grime=0, bump=.3); m('podw', '#e8edf3', .9, var=.03, grime=0, bump=.12); m('podb', BLUE, .9, var=.05, grime=0, bump=.12); m('oldbin', '#3f7a58', .6, var=.25, grime=.35, bump=.12); m('oldlid', '#315f46', .6, var=.25, grime=.2, bump=.12); m('banana', '#f2c230', .55, var=.1, grime=0)
E.glass('glow_glass', '#cfe4ff', .2); E.glass('glow_glassb', '#a9ccff', .3)

p = Paint('lab_floor', W, D, 105, '#e0e5eb', .2)
p.tiles(1, 1, .014, '#aab6c4', .9, cvar=.012, rvar=.05, bevel=.01, z=.4, x0=fx(0) % 1, y0=fz(0) % 1); p.var(.012, 1.6)
def frame(o, w, c, k=1): [p.rect(fx(a), fz(b), c_, d, c, k, rough=.2) for a, b, c_, d in ((-7.3-o, -5.3-o, 14.6+2*o, w), (-7.3-o, 5.3+o-w, 14.6+2*o, w), (-7.3-o, -5.3-o, w, 10.6+2*o), (7.3+o-w, -5.3-o, w, 10.6+2*o))]
frame(0, .09, BLUE)
def tapex(x, z, a, ln=.46, w=.075):
    for s_ in (45, -45):
        t = math.radians(a+s_); dx, dz = math.cos(t)*ln, math.sin(t)*ln; nx, nz = -math.sin(t)*w, math.cos(t)*w
        q = [(fx(x-dx+nx), fz(z-dz+nz)), (fx(x+dx+nx), fz(z+dz+nz)), (fx(x+dx-nx), fz(z+dz-nz)), (fx(x-dx-nx), fz(z-dz-nz))]; p.poly([(a_+.02, b_+.03) for a_, b_ in q], '#7d8896', .35, .02); p.poly(q, '#cf9445', .97, rough=.35, z=.5)
p.crack(fx(1.4), fz(1.9), 1.5, -35, c=SLATE, w=.02); p.crack(fx(-4.6), fz(3.4), 1.0, -20, c=SLATE, w=.02); tapex(2.2, 1.3, 20); tapex(-4.1, 3.2, -30)      # structural tape
p.text('please do not dig here', fx(4.75), fz(4.78), .3, BLUE, 'thin', k=.95)
pawtrail(p, [(fx(4.3), fz(-5)), (fx(3.4), fz(-3)), (fx(.2), fz(-2.2)), (fx(-3.6), fz(-1.4)), (fx(-5.6), fz(1.8)), (fx(-6.7), fz(4.2))], c='#6d5a49', k=.62, s=.095); p.blob(fx(-6.9), fz(4.55), .22, '#8a745c', .4, .3, ragged=.6, edge=3)
E.mat('floor', img=p.save(), grime=0, bumpk=.2, bdist=.006)
with E.obj('floor'): E.ground(X0, Z0, X1, Z1, 0, 'floor', dens=1.1)
slab(E, X0-T_, Z0-T_, X1+.1, Z1+.1, [(.2, 'panel', 0), (.07, 'pale', .09), (.36, 'panel', .02), (.16, 'pale', .1)], y=-.02)
E.ground(X0, Z1-.03, X1+.1, Z1+.1, -.004, 'panel'); E.ground(X1-.03, Z0, X1+.1, Z1-.03, -.004, 'panel')
E.box((X0+X1)/2-.15, -.285, Z1+.02, W+.3, .055, .03, 'glow_blue', .005); E.box(X1+.02, -.285, (Z0+Z1)/2-.15, .03, .055, D+.3, 'glow_blue', .005)
with E.at(-3.4, -.6, Z1+.09, rz=-3): cardbox(E, .62, .3, .1, open=False)      # one of the foundations is a box
with E.at(-2.7, -.3, Z1+.1, rz=4): sock(E, 'tomato', .9)
# glass balustrade along the open edge
for a, b, n, ry in (((X0+.3, Z1+.02), (X1-.25, Z1+.02), 6, 0), ((X1+.02, Z1-.25), (X1+.02, Z0+.5), 5, 90)):
    for i in range(n):
        q0, q1 = [tuple(a[k]+(b[k]-a[k])*(i+t)/n for k in (0, 1)) for t in (.012, .988)]; L_ = math.hypot(q1[0]-q0[0], q1[1]-q0[1])
        with E.at((q0[0]+q1[0])/2, 0, (q0[1]+q1[1])/2, ry=ry): E.quad(0, .27, 0, L_, .42, 'glow_glass'); E.box(0, .475, 0, L_, .022, .03, 'gloss', .006, dens=.6); [E.box(sx*(L_/2-.25), 0, 0, .09, .13, .07, 'silver', .012) for sx in (-1, 1)]

def panels(name, w):
    p = Paint(name, w, H, 105, '#e8edf3', .4); p.tiles(1.66, 1.16, .016, '#b4bfcb', .8, cvar=.012, bevel=.02, z=1); p.rect(0, H-.3, w, .3, '#cdd6e0', .95, rough=.4); return p
p = panels('lab_back', W); E.mat('backwall', img=p.save(), grime=0, bumpk=.3)
DX = 4.3
def trim(w, gaps=()):
    E.box(w/2, H, -T_/2, w+.1, .1, T_+.1, 'gloss', .03); E.box(w/2, H-.16, .03, w-.1, .06, .06, 'glow_white', .01)
    x = 0
    for a, b in [*gaps, (w, w)]: E.box((x+a)/2, .27, .012, a-x, .05, .024, 'glow_blue', .005); x = b
with E.at(X0, 0, Z0): wall(E, W, H, T_, 'backwall', 'panel', [(fx(DX)-.62, 0, fx(DX)+.62, 2.3, .3)]); trim(W, [(fx(DX)-.72, fx(DX)+.72)])
def lit(n, k): nt = E.mats[n].node_tree; bs = nt.nodes['Principled BSDF']; nt.links.new(bs.inputs['Base Color'].links[0].from_socket, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = k
poster(E, 'line', 3.3, 1.7, lambda p: (p.tint(np.linspace(0, 1, p.H)[:, None]*np.ones((1, p.W)), '#0a35c8', .8), [p.line([(.2, .3+i*.28), (3.1, .3+i*.28)], .007, '#ffffff', .22) for i in range(5)],
    p.text('Line', .5, .27, .3, '#ffffff', 'thin'), p.line([(.25, 1.42), (.6, 1.38), (.95, 1.42), (1.3, 1.3), (1.65, 1.33), (2.0, 1.12), (2.35, .98), (2.62, .55), (2.86, .2)], .05, '#ffffff'), p.poly([(2.95, .06), (2.98, .32), (2.72, .22)], '#ffffff'), p.text('what line?', 1.3, .84, .19, '#bcd2ff', 'marker', wob=3, ang=6), [p.rect(.3+i*.2, 1.62-.04*(1+i % 4), .12, .04*(1+i % 4), '#9dbcff', .8) for i in range(13)]), base='#1c5cff', ppm=170); lit('line', 1.1)
with E.at(0, 0, Z0):
    # racks: white drawers with the light on behind them
    names = ['thinking', 'thinking harder', 'heater', 'toast', 'vibes', 'backup (also toast)']
    for i in range(6):
        with E.at(-6.75+i*1.02, 0, .5):
            E.box(0, 0, 0, .99, 2.5, .95, 'gloss', .035); E.quad(0, 1.15, .479, .82, 1.98, 'glow_blue')
            for r in range(9):
                y = .18+r*.217
                if i == 3 and r in (3, 4): (r == 3 and E.box(0, y+.005, .482, .78, .4, .006, 'navy', .001)); continue
                E.box(0, y+.018, .485, .78, .176, .05, 'pale' if (r+i) % 4 else 'panel', .012)
                for k in range(3): E.quad(-.31+k*.07, y+.106, .5115, .036, .036, ('glow_blue', 'glow_white', 'glow_blue')[(r+k+i) % 3] if (r*2+k*3+i) % 7 or i != 2 else 'glow_tomato')
                E.quad(.16, y+.086, .5112, .34, .018, 'dsteel'); E.quad(.16, y+.124, .5112, .34, .018, 'dsteel')
            if i == 3:  # an actual toaster
                with E.at(0, .86, .54): E.box(0, 0, 0, .5, .3, .24, 'chrome', .06); [E.box(-.02, .28, z, .3, .13, .035, 'ptape', .015) for z in (-.05, .06)]; E.box(.27, .16, 0, .05, .04, .07, 'ink', .01)
            if i in (1, 5):
                with E.at(.05, 1.3, .52, rz=-32 if i == 1 else 24): E.box(0, -.06, 0, 1.0, .12, .012, 'ptape', .002)
            t = names[i]; poster(E, 'rk%d' % i, .8, .2, lambda p, t=t: p.text(t, .4, .1, .1 if len(t) < 12 else .085, SLATE, 'clean'), base='#f1f4f8', ppm=240); E.quad(0, 2.29, .482, .8, .2, 'rk%d' % i, dens=1.8)
            if i in (0, 2, 4):
                with E.at(0, 2.5, .0): pipe(E, [(0, 0, 0), (0, .5, 0), (0, .5, -.45)], .09, 'silver', 9, flange=False)
            if i == 1:
                with E.at(0, 2.5, 0, ry=8): cardbox(E, .55, .34, .45, open=False)
            if i == 3:
                with E.at(.05, 2.5, .05, ry=30): pizza(E)
                with E.at(.0, 2.55, .05, ry=12): pizza(E, 'card2')
                with E.at(-.05, 2.6, .1): can(E, 'tomato')
    # the line
    with E.at(1.35, 1.95, .06): E.box(0, -.93, -.02, 3.46, 1.86, .1, 'gloss', .05); E.quad(0, .0, .085, 3.3, 1.7, 'line', dens=1.4)
    with E.at(2.75, 2.68, .16, rz=-38): E.box(0, 0, 0, .7, .1, .012, 'ptape', .002)
    E.box(1.35, .76, .5, 3.5, .06, .85, 'gloss', .025); [E.tube([(1.35+sx*1.6, 0, .16), (1.35+sx*1.6, .75, .16), (1.35+sx*1.6, .75, .84), (1.35+sx*1.6, 0, .84)], .028, 'silver', 6) for sx in (-1, 1)]; E.box(2.2, .3, .45, .5, .44, .6, 'pale', .03)
    for x, a, g in ((.15, 10, 'glow_white'), (1.15, -4, 'glow_blue')):
        with E.at(x, .82, .45, ry=a): E.cyl(0, 0, 0, .15, .02, 'silver', 14); E.cyl(0, .02, 0, .025, .14, 'silver', 8); E.box(0, .14, 0, .72, .44, .05, 'gloss', .025); E.box(0, .17, .024, .66, .37, .008, g, .004); E.box(0, .0, .27, .5, .02, .16, 'panel', .008)
    poster(E, 'oops', .84, .54, lambda p: (p.text('days since\nlast oops', .42, .15, .115, '#2a2520', 'marker', wob=2), p.text('0', .42, .4, .24, 'tomato', 'marker')), base='#c98d4e', ppm=260)
    with E.at(2.35, .82, .5, ry=-10, rz=-3): E.box(0, 0, 0, .86, .56, .025, 'card', .005); E.quad(0, .28, .015, .84, .54, 'oops', dens=1.8)
    with E.at(1.78, .82, .62): mug(E, 'blue1')
    for x, z, c in ((2.95, .4, 'tomato'), (2.84, .55, 'mustard'), (.62, .68, 'tomato')):
        with E.at(x, .82, z): can(E, c)
    with E.at(.65, 0, 1.15, ry=160): E.cyl(0, 0, 0, .24, .04, 'silver', 14); E.cyl(0, .04, 0, .03, .4, 'silver', 8); E.lathe([(0, .42), (.27, .44), (.31, .53), (.26, .55), (0, .52)], 'podw', 16); E.box(0, .55, -.27, .5, .42, .09, 'podw', .05)
    # door
    for sx in (-1, 1): E.box(DX+sx*.68, 0, .02, .12, 2.42, .16, 'gloss', .025); E.box(DX+sx*.68, .04, .105, .035, 2.3, .01, 'glow_blue', .003)
    E.box(DX, 2.31, .02, 1.48, .12, .16, 'gloss', .025); E.box(DX, 2.352, .105, 1.36, .035, .01, 'glow_blue', .003); E.quad(DX, 1.15, -.29, 1.24, 2.3, 'glow_white'); E.quad(DX-.36, 1.15, -.1, .52, 2.3, 'glow_glassb'); E.box(DX-.1, .0, -.11, .03, 2.3, .03, 'silver', .006); E.quad(DX+.53, 1.15, -.1, .18, 2.3, 'glow_glassb')
    with E.at(DX+.9, 1.2, 0): E.box(0, 0, .02, .15, .24, .04, 'navy', .012); E.box(0, .13, .044, .09, .05, .006, 'glow_blue', .002)
    with E.at(DX-.42, 2.78, .06): E.neon('LAB', 0, -.18, .03, .4, 'glow_blue', r=.032); [E.box(x, -.02, -.02, .03, .03, .08, 'silver', .005) for x in (-.5, 0, .5)]
    poster(E, 'ish', .94, .46, lambda p: p.text('-ish', .46, .22, .36, '#2a2520', 'marker', wob=2), base='#c98d4e', ppm=260)      # somebody was honest
    with E.at(DX+.66, 2.76, .03, rz=-7): E.box(0, -.24, 0, .96, .48, .02, 'card', .004); E.quad(0, 0, .013, .94, .46, 'ish', dens=1.8); [E.quad(sx*.45, .2, .022, .24, .08, 'ptape') for sx in (-1, 1)]
    # the holy bin, under glass
    with E.at(6.75, 0, .78):
        E.box(0, 0, 0, 1.2, .5, 1.1, 'gloss', .04); E.box(0, .5, 0, 1.08, .015, .98, 'pale', .004)
        with E.at(0, .515, -.04, ry=-14, k=.86): bin_(E, 'oldbin', 14, w=.6); E.box(.05, .5, .28, .5, .09, .02, 'ptape', .002)
        E.quad(0, 1.1, .52, 1.12, 1.18, 'glow_glass'); 
        with E.at(.56, 1.1, 0, ry=90): E.quad(0, 0, 0, 1.04, 1.18, 'glow_glass')
        E.ground(-.56, -.52, .56, .52, 1.69, 'glow_glass')
        for q in ([(-.56, 1.69, .52), (.56, 1.69, .52), (.56, 1.69, -.52), (-.56, 1.69, -.52)],): E.tube(q, .012, 'gloss', 4, closed=True)
        for sx, sz in ((-1, 1), (1, 1), (1, -1)): E.tube([(sx*.56, .5, sz*.52), (sx*.56, 1.69, sz*.52)], .012, 'gloss', 4)
        poster(E, 'began', .9, .2, lambda p: p.text('where it began', .45, .1, .105, SLATE, 'thin'), base='#f6f8fb', ppm=300); E.quad(0, .27, .553, .9, .2, 'began', dens=2)
    with E.at(6.75, 2.6, .02): E.box(0, -.34, 0, .96, .7, .04, 'gloss', .015); poster(E, 'port', .86, .6, lambda p: (p.disc(.43, .72, .34, '#5f6c78'), p.disc(.43, .3, .17, '#8b96a1'), p.disc(.31, .15, .05, '#55616d'), p.disc(.55, .15, .05, '#55616d'), p.disc(.36, .29, .062, 'ink'), p.disc(.5, .29, .062, 'ink'), p.disc(.36, .285, .02, '#ffffff'), p.disc(.5, .285, .02, '#ffffff'), p.disc(.43, .37, .055, '#eef2f6'), p.disc(.43, .35, .02, 'ink')), base='#3b74ff', ppm=260); E.quad(0, .01, .025, .86, .6, 'port', dens=1.6)
    with E.at(3.27, .5, 0): outlet(E, 1)
# corner: the quantum chandelier (it is a lamp)
with E.at(-7.95, 0, -5.95):
    E.tube([(0, 3.45, 0), (0, 2.95, 0)], .02, 'silver', 5); E.box(0, 3.4, -.3, .1, .07, .9, 'gloss', .02)
    for y, r in ((2.9, .42), (2.55, .36), (2.22, .29), (1.92, .21), (1.66, .13)): E.cyl(0, y, 0, r, .045, 'chrome', 20)
    for k in range(6): a = k*1.047; E.tube([(.3*math.cos(a), 2.9, .3*math.sin(a)), (.24*math.cos(a), 2.24, .24*math.sin(a)), (.1*math.cos(a), 1.68, .1*math.sin(a))], .013, 'silver', 4)
    for k in range(5): a = k*1.257+.4; E.tube([(.34*math.cos(a), 2.88, .34*math.sin(a)), (.4*math.cos(a), 2.7, .4*math.sin(a)), (.28*math.cos(a+.3), 2.58, .28*math.sin(a+.3))], .012, 'blue1', 4, n=3)
    E.ball(0, 1.5, 0, .13, 'glow_blue', 14, 8); E.cyl(0, 0, 0, .42, .06, 'gloss', 20); E.cyl(0, .06, 0, .3, .02, 'pale', 20)
    with E.at(0, .08, 0): bucket(E, 'tomato', .17, .28)      # it drips

# ---- left wall
p = panels('lab_left', D); E.mat('leftwall', img=p.save(), grime=0, bumpk=.3); L = lambda z: Z1-z
def day(p):
    p.tint(np.linspace(0, 1, p.H)[:, None]**.8*np.ones((1, p.W)), '#f2f8ff', 1); p.tint(np.clip(p.noise(.9)-.6, 0, 1)*2.2*np.linspace(1, .2, p.H)[:, None], '#ffffff', .9); rn = random.Random(2)
    for c, h0, k, w in (('#d3e0ee', .75, .4, .21), ('#b3c5d9', .3, .55, .165)):
        for i in range(int(4.1/w)+1): x = i*w; h = h0+k*rn.random(); p.rect(x, p.h-h, w-.008, h, c); [p.rect(x+.03+.05*(j % 2), p.h-h+.05+.07*(j//2), .025, .035, '#f4f9ff', .8) for j in range(int(h/.08)*2) if rn.random() < .45]
    p.rect(1.6, 1.05, .36, 1, '#94a9c2'); p.rect(1.62, 1.08, .32, .1, '#ffffff'); p.text('KEBAB', 1.78, 1.13, .085, 'tomato')
poster(E, 'day', 4.1, 1.75, day, base='#9cc8f7', ppm=130); lit('day', .85)
with E.at(X0, 0, Z1, ry=90):
    a, b = L(4.7), L(.6); c = (a+b)/2; wall(E, D, H, T_, 'leftwall', 'panel', [(a, 1.0, b, 2.75, .3)]); trim(D)
    E.quad(c, 1.875, -.28, b-a, 1.75, 'day', dens=1.2); [E.box(a+(b-a)*i/3, 1.0, 0, .05, 1.75, .1, 'gloss', .012) for i in range(4)]; E.box(c, .94, .06, b-a+.2, .06, .3, 'gloss', .02); E.box(c, 2.74, 0, b-a+.1, .06, .1, 'gloss', .015); E.quad(c, 1.875, .0, b-a, 1.75, 'glow_glass')
    with E.at(b-.4, 1.0, .1): can(E, 'tomato')
    # whiteboard
    poster(E, 'plan', 2.0, 1.2, lambda p: (p.text('the plan', .62, .17, .2, BLUE, 'marker', wob=3), p.text('1. A.I.\n2. ???\n3. nap', .52, .62, .2, SLATE, 'marker', wob=3), p.disc(1.42, .52, .3, SLATE), p.disc(1.42, .52, .275, '#fafcff'), p.disc(1.32, .46, .035, SLATE), p.disc(1.52, .46, .035, SLATE), p.line([(1.3, .6), (1.42, .66), (1.54, .6)], .025, SLATE), p.text('big toaster?', 1.42, .98, .14, BLUE, 'marker', wob=3)), base='#fafcff', ppm=190)
    with E.at(L(-1.35), 2.0, 0): E.box(0, -.65, .0, 2.08, 1.28, .05, 'silver', .02); E.quad(0, 0, .03, 2.0, 1.2, 'plan', dens=1.6); E.box(.2, -.68, .06, 1.2, .03, .1, 'silver', .008); [E.cyl(0+.15*i, -.65, .06, .015, .12, ('blue1', 'ink', 'blue1')[i], 6, axis='x', b=0) for i in range(3)]
    # coffee counter
    with E.at(L(-1.35), 0, .42):
        E.box(0, .06, 0, 2.3, .82, .74, 'panel', .02); E.box(0, .0, -.04, 2.2, .07, .66, 'pale', .01); E.box(0, .88, .02, 2.42, .06, .82, 'gloss', .02); [E.box(-.76+k*.76, .1, .375, .73, .74, .02, 'gloss', .008) for k in range(3)]; [E.box(-.76+k*.76, .77, .39, .4, .018, .02, 'silver', .004) for k in range(3)]
        with E.at(-.6, .94, 0):
            E.box(0, 0, 0, .72, .08, .5, 'silver', .03); E.box(0, .08, -.12, .7, .5, .28, 'chrome', .05); E.box(0, .42, .06, .72, .2, .46, 'chrome', .06); [E.cyl(sx*.17, .34, .16, .04, .09, 'dsteel', 8) for sx in (-1, 1)]; E.box(0, .47, .29, .26, .09, .012, 'glow_blue', .004); [E.cyl(-.25+k*.12, .62, 0, .04, .06, 'white', 8) for k in range(5)]
        with E.at(-.77, 1.02, .16): cup(E, 'white', .045, .08)
        with E.at(.2, .94, .1, ry=20): pizza(E)
        with E.at(.2, .99, .1, ry=-5): pizza(E, 'card2')
        with E.at(.2, 1.04, .08, ry=9): pizza(E)
        with E.at(.72, .94, .1): mug(E, 'blue1')
        with E.at(.92, .94, .05): mug(E, 'white')
    with E.at(L(.42), .5, 0): outlet(E, 2)
    # coolant tanks: definitely not soup
    poster(E, 'soup', .56, .28, lambda p: p.text('NOT\nSOUP', .28, .14, .13, '#2a2520', 'marker', wob=2), base='#c98d4e', ppm=300)
    for i in range(3):
        with E.at(L(-3.35-i*.88), 0, .5):
            E.cyl(0, 0, 0, .37, .3, 'gloss', 20, b=.03); E.cyl(0, .3, 0, .25, 1.55, 'glow_blue', 18, b=0, dens=.3); E.cyl(0, 1.85, 0, .37, .22, 'gloss', 20, b=.03); E.cyl(0, .3, 0, .34, 1.55, 'glow_glass', 20, b=0, cap=False)
            [E.cyl(0, y_, 0, .355, .03, 'silver', 20, b=.004, cap=False) for y_ in (.3, 1.82)]; [E.ball(.12*math.cos(k*2.2), .55+.3*k, .24+.0*k, .04, 'glow_white', 7, 5) for k in range(4)]
            pipe(E, [(0, 2.07, 0), (0, 2.5+.12*i, 0), (0, 2.5+.12*i, -.45)], .06, ('silver', 'blue1', 'silver')[i], 8, flange=False)
            if i == 1:
                with E.at(0, .9, .35, rz=-7): E.box(0, -.15, .0, .58, .3, .012, 'card', .003); E.quad(0, 0, .009, .56, .28, 'soup', dens=1.8); [E.quad(sx*.27, .1, .014, .16, .06, 'ptape') for sx in (-1, 1)]
    # vents with fans
    with E.at(L(-5.85), 2.55, .05): E.cyl(0, 0, -.05, .36, .05, 'pale', 18, axis='z', b=0); fan(E, 'spin_vent', .32, 6, 'blue1', 'silver')
for i, z in enumerate((3.9, 2.65, 1.4)):         # pendants over the lounge
    E.tube([(X0+.05, 3.4, z), (X0+.75, 3.45, z), (X0+.8, 2.98, z)], .014, 'silver', 5); E.lathe([(.27, 0), (.2, .13), (.06, .2), (0, .21)], 'gloss', 16, X0+.8, 2.78, z)
    with E.at(X0+.8, 2.77, z):
        if i == 1:
            with E.obj('flicker_lamp'): E.ball(0, 0, 0, .085, 'glow_white', 10, 6)
        else: E.ball(0, 0, 0, .085, 'glow_white', 10, 6)
# lounge
E.box(X0+.82, .002, 1.85, 1.35, .025, 2.5, 'rug', .012)
def pod(m, seed): E.lathe([(0, 0), (.36, .0), (.46, .14), (.44, .32), (.3, .5), (.12, .6), (0, .6)], m, 16, wob=lambda a, h: 1+.05*math.sin(3*a+seed)+(.12*math.cos(a) if h > .3 else 0), angle=80)
with E.at(X0+.62, .02, 2.72, ry=30): pod('podw', 1)
with E.at(X0+.6, .02, 1.0, ry=-20): pod('podb', 3)
with E.at(X0+.88, .025, 1.88): E.cyl(0, 0, 0, .2, .02, 'silver', 14); E.cyl(0, 0, 0, .03, .34, 'silver', 8); E.cyl(0, .34, 0, .38, .03, 'gloss', 20)
with E.at(X0+.8, .395, 1.82, ry=15): pizza(E)
with E.at(X0+1.1, .395, 2.05): can(E, 'tomato')
# ---- the raccoon's own office. Nobody has the heart
poster(E, 'hq', .8, .34, lambda p: p.text('my office', .4, .17, .2, '#2a2520', 'marker', wob=2), base='#d9a566', ppm=280)
with E.at(X0+.72, 0, 4.72, ry=78):
    E.box(0, 0, 0, 1.25, .92, 1.0, 'card', .012); E.quad(-.12, .33, .503, .52, .66, 'dark'); 
    with E.at(.14, 0, .5, ry=62): E.box(.26, .0, 0, .5, .64, .015, 'card2', .003)
    with E.at(0, .92, 0, rz=0):
        for sx in (-1, 1):
            with E.at(sx*.34, .16, 0, rz=-sx*25): E.box(0, -.01, 0, .82, .02, 1.16, 'card2', .004)
    E.prism([(-.62, 0), (.62, 0), (0, .3)], .02, 'card', y=.92, z=.46); E.quad(.36, .55, .504, .07, .8, 'ptape'); E.quad(.0, .9, .504, 1.2, .07, 'ptape')
    with E.at(-.1, .8, .515, rz=4): E.quad(0, .0, 0, .8, .3, 'hq', dens=2)
    E.tube([(-.5, 1.0, -.2), (-.55, 1.62, -.25)], .016, 'wood', 5)
    with E.at(-.545, 1.6, -.24, rz=0): sock(E, 'tomato', 1.2)
with E.at(X0+1.62, .3, 5.42, ry=-24, rz=-92, k=.92): bin_(E, 'oldbin', 62, w=.6)      # one bin's worth of mess
rn = random.Random(3)
for i, (x, z) in enumerate(((2.75, 5.3), (2.95, 5.55), (2.6, 5.62), (3.2, 5.36), (2.45, 5.2), (3.42, 5.6))):
    with E.at(X0+x, .05, z, ry=i*50, rx=90 if i % 2 else 0):
        if i in (0, 3): can(E, ('tomato', 'mustard')[i % 2])
        elif i in (1, 4): E.ball(0, .03, 0, .075, 'paper', 6, 4, wob=lambda a, h: 1+.2*math.sin(3*a+h*30))
        elif i == 2: [E.tube([(0, .1, 0), (.09*math.cos(k*2.1), .1, .09*math.sin(k*2.1)), (.16*math.cos(k*2.1), .0, .16*math.sin(k*2.1))], .022, 'banana', 5) for k in range(3)]
        else: cup(E, 'tomato', .05, .11)
with E.at(X0+1.72, 0, 4.42, ry=-20): pizza(E)
with E.at(X0+1.72, .05, 4.42, ry=10): pizza(E, 'card2')
# front: vacuum with ambitions, tape roll, cable reel
with E.at(6.4, 0, 5.5, ry=20): E.cyl(0, .01, 0, .25, .11, 'gloss', 20, b=.03); E.cyl(0, .12, 0, .1, .015, 'glow_blue', 14); [(E.ball(sx*.08, .13, .16, .045, 'white', 8, 5), E.ball(sx*.08, .14, .195, .02, 'ink', 6, 4)) for sx in (-1, 1)]; E.box(0, .135, -.12, .3, .012, .07, 'ptape', .002)
with E.at(-2.3, 0, 5.55): E.lathe([(.12, 0), (.24, 0), (.24, .11), (.12, .11), (.12, 0)], 'ptape', 18)
with E.at(7.45, 0, -4.2, ry=-60): cardbox(E, .6, .5, .5, open=False)
with E.at(7.43, .5, -4.2, ry=-30): cardbox(E, .42, .32, .36)

E.info.update(outlets=[[3.27, .5, Z0+.06], [X0+.06, .5, .42]], smoke=[[-8.1, 1.7, -1.9], [-4.71, 3.1, -6.3]])
def ref(p): p.a = p.a*0+np.array([.74, .8, .88]); [p.rect(-.2, .2+.55*i, 4.4, .22, '#ffffff') for i in range(4)]
E.card(-13, 17, -13, 44, 20, ref, .75, ry=45, rx=42)
E.world('#e8effa', .62); E.light('AREA', (2, 15, 2), 1000, '#ffffff', 8, to=(-.5, 0, -.5)); E.light('AREA', (9, 14, 6), 1100, '#ffffff', 2.2, to=(-.5, 0, -.5))
E.light('AREA', (X0+.1, 1.9, 2.65), 45, '#d9e9ff', 2.4, to=(-3, 0, 2.4)); E.light('SPOT', (DX+.1, 2, Z0-.1), 45, '#eaf2ff', .3, to=(DX+.3, 0, -4), spot=100)
E.light('AREA', (1.35, 1.9, Z0+.25), 34, '#2f86ff', 2, to=(1.35, .5, -4)); E.light('SPOT', (6.75, 3.3, Z0+1.6), 60, '#ffffff', .15, to=(6.75, .6, Z0+.7), spot=45)
for i in range(3): E.light('POINT', (X0+1.0, 1.1, -3.35-i*.88), 20, '#2f86ff', .3)
E.light('AREA', (3, .6, 20), 1000, '#e6efff', 5, to=(0, -.6, 6)); E.light('AREA', (20, .6, 3), 800, '#e6efff', 5, to=(8, -.6, 0))
E.exposure = .86; E.sat = 1.12; E.hot = (.97, .99, 1.05)
E.main()
