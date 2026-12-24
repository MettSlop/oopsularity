"""6. An old car ferry that has not moved since 1998. You get the car deck, at sunset. The sea itself is drawn by the game."""
from env_props import *
NAVY = '#1c2f66'; RED = '#d22a1e'; WHITE = '#f6f3ee'; SUN = (10, 4.5, 4.4)      # towards the sun: low, over the ramp
E = Env('ferry', 13, 10, 13)
E.glow('glow_cream', '#ffd08a', 8, '#ffe2a8'); E.glow('glow_mustard', '#ffac3a', 6, '#ffc45c'); E.glow('glow_mint', '#7db4ff', 5, '#b5d4ff')
palette(E, .1, teal='#24408a', dteal='#1b2c5c', mint='#dfe6f0', cream='#f7f0e4', white='#f7f5f1', tomato=RED, mustard='#f5b82e', blue='#3f6fd0', steel='#a3abb8', dsteel='#4a5068', ink='#1d1f38', rubber='#1d1c2a', plum='#4b3f6e', wood='#a87048', wood2='#6e4534', pink='#f08a8a', brickc='#b03024', rust='#8c4228')
X0, X1, Z0, Z1 = -8.7, 7.4, -6.7, 5.9; W, D = X1-X0, Z1-Z0; H = 2.9; RC = 1.4; ZB = Z0-2.0      # ZB: back of the superstructure
E.info.update(crumb=[0, 0], door=[3.9, -5.5], sky='#f3803f', key='#ffab63', fill='#9a83ea', keyI=2.9, fillI=1.35, keyPos=list(SUN), look=[-.7, .1, -.75], dist=31, sea=dict(deep='#35205e', lit='#8a4a8c'), seaY=-1.25, ground='#5a2c5e')
g_ = os.path.join(ROOT, 'assets', 'font', '%s.woff2'); FONTS.update(sign=g_ % 'sign', marker=g_ % 'marker')
fx, fz = lambda x: x-X0, lambda z: z-Z0
m = E.mat; m('hullw', '#f4f1ec', .5, var=.08, grime=0); m('wallw', '#f4f1ec', .5, var=.07, grime=.1); m('coam', NAVY, .5, var=.1, grime=0, bump=.1); m('deckup', '#2a4078', .7, var=.12, grime=0, bump=.12); m('varn', '#b0683a', .35, var=.22, grime=.05, bump=.04, coat=.3)
m('ringT', '#e0301f', .4, var=.06, grime=.05, coat=.3); m('ringC', '#f8f5f0', .4, var=.05, grime=.05, coat=.3); m('icing', '#ee9aa6', .22, var=.04, grime=0, coat=.6); m('dough', '#d99a55', .8, var=.12, grime=0); m('tarp', '#2f55b0', .5, var=.1, grime=.1, bump=.12); m('barn', '#e2dede', .95, var=.2, grime=0, bump=.3)
m('boat', '#e8632c', .4, var=.06, grime=.05, coat=.3); m('carp', '#f2c84a', .28, var=.06, grime=.25, coat=.5); m('rope', '#d8bd8a', .9, var=.12, grime=0, bump=.2); m('waffle', '#d79a4e', .8, var=.1, grime=0, bump=.2); m('brass', '#dda548', .28, .9, var=.08, grime=0)
CL = ['tomato', 'mustard', 'mint', 'pink', 'cream', 'teal']

def lit(name, k=1.2):
    nt = E.mats[name].node_tree; bs = nt.nodes['Principled BSDF']; nt.links.new(bs.inputs['Base Color'].links[0].from_socket, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = k; return name
def rivets(p, xs=(), ys=(), step=.2, r=.026, off=.07, c='#4a3b36', k=.35, z=.8, x1=None, y1=None):
    """Rows of rivets on both sides of the plate seams."""
    w, h = x1 or p.w, y1 or p.h
    pts = [(x+s*off, y) for x in xs for s in (-1, 1) for y in np.arange(step/2, h, step)]+[(x, y+s*off) for y in ys for s in (-1, 1) for x in np.arange(step/2, w, step)]
    p.tint(p.mask(lambda d, q: [d.ellipse([(x-r)*q, (y-r)*q+q*.012, (x+r)*q, (y+r)*q+q*.012], fill=255) for x, y in pts]), c, k); p.tint(p.mask(lambda d, q: [d.ellipse([(x-r)*q, (y-r)*q, (x+r)*q, (y+r)*q], fill=255) for x, y in pts]), '#ffffff', .1, z=z)
def rusty(p, pts, c='#9c5630'):
    """Streaks running down from bolts, scuppers and bad decisions."""
    rn = random.Random(len(pts)*7)
    for x, y, ln in pts:
        for i in range(3): dx = rn.uniform(-.06, .06); p.poly([(x+dx-.03, y), (x+dx+.03, y), (x+dx+.008, y+ln*rn.uniform(.5, 1)), (x+dx-.008, y+ln*rn.uniform(.5, 1))], c, .5, .012)
        p.disc(x, y, .05, c, .6, .015)

def plug2():
    """The kit's double wall socket with fewer triangles."""
    E.box(0, -.1, .02, .44, .2, .05, 'white', .018)
    for x in (-.095, .095): E.cyl(x, 0, .044, .06, .008, 'ink', 10, axis='z', b=0); [E.quad(x+sx*.022, 0, .054, .017, .017, 'steel') for sx in (-1, 1)]
    E.quad(.19, .075, .047, .025, .025, 'glow_mint')
# ------------------------------------------------------------------ the deck
p = Paint('ferry_floor', W, D, 105, '#c6bbb2', .5)
p.tint(np.clip((p.noise(1.7)-.6)*4, 0, 1), '#b3a9a4', .4); p.tint(np.clip((p.noise(.55)-.85)*7, 0, 1), '#d8cabb', .45, z=-.3); p.var(.05, 1.6); p.tint(np.clip((p.noise(1.1)-.78)*4, 0, 1), '#8a6a6a', .4, rough=.8)
p.tiles(1, 1, .013, '#4a5070', .6, cvar=.03, rvar=.1, bevel=.02, z=.5, x0=fx(-6.5) % 1, y0=fz(-5) % 1)
SX, SZ = [-6.5, -3.5, -.5, 2.5, 5.5], [-5, -3, -1, 1, 3, 5]; rivets(p, [fx(x) for x in SX], [fz(z) for z in SZ], c='#3c4262', k=.45)
for x in SX: p.line([(fx(x), 0), (fx(x), D)], .035, '#6a7292', .7, z=.6)
for z in SZ: p.line([(0, fz(z)), (W, fz(z))], .035, '#6a7292', .7, z=.6)
for z in (-1.72, 1.66): [p.rect(fx(-6.4+i*1.5), fz(z)-.06, .9, .12, WHITE, .8, wear=.26) for i in range(9)]
for z in (-4.95, 4.95): p.rect(fx(-6.5), fz(z)-.05, 13.9, .1, 'mustard', .8, wear=.3)
p.text('CARS', fx(3.3), fz(-3.35), 1.05, WHITE, k=.72, wear=.24); p.text('LORRIES', fx(1.6), fz(-.42), .82, WHITE, k=.7, wear=.17)
p.line([(fx(-.35), fz(-.28)), (fx(3.5), fz(-.52))], .09, '#ffd23c', .95, wear=.04); p.text('TOASTERS', fx(1.6), fz(.72), .8, '#ffd23c', wob=4, ang=3, k=.95, wear=.05); p.text('SNAILS', fx(3.0), fz(3.3), .95, WHITE, k=.72, wear=.24)
p.rect(fx(4.6), fz(-.12), 1.1, .26, WHITE, .7, wear=.24); p.poly([(fx(5.65), fz(-.45)), (fx(6.4), fz(.01)), (fx(5.65), fz(.47))], WHITE, .66)
P = catmull([(fx(x), fz(z), 0) for x, z in ((-6.4, 3.0), (-4.6, 3.9), (-2.9, 2.7), (-1.2, 3.5), (.1, 4.3), (1.4, 4.15), (2.2, 4.3))], 10)      # the snail lane is in use
for w_, k_ in ((.2, .3), (.09, .5)): p.line([tuple(q[:2]) for q in P], w_, '#ffffff', k_, blur=.012, rough=.12)
for x, z, r in ((-3.3, .6, .5), (-3.6, 1.0, .3), (4.9, -3.0, .4), (-5.6, 4.3, .45), (-1.4, -3.9, .42)): p.blob(fx(x), fz(z), r, '#3a3654', .4, .3, ragged=.5, edge=3)
for z in (-3.95, -2.75): p.line([(fx(-2.8), fz(z)), (fx(-.5), fz(z+.02)), (fx(1.4), fz(z))], .17, '#3a3654', .3, .02, wear=.45)
for x, z, r in ((-1.9, -1.2, .6), (-1.3, -.7, .4), (5.0, 2.1, .55), (-5.2, 1.5, .45), (-7.4, -4.4, .55), (1.2, -5.4, .45)): p.blob(fx(x), fz(z), r*1.22, '#5b5878', .5, .22, ragged=.45, edge=5); p.blob(fx(x), fz(z), r, '#3a3462', .85, .02, -1, ragged=.4, edge=12)
for x in (-5, -2, 1, 4):
    for z in (-4, 0, 4): p.disc(fx(x), fz(z), .12, '#2b2224', .9, rough=.6, z=-1); p.rect(fx(x)-.1, fz(z)-.022, .2, .044, '#a3a09a', .8); p.rect(fx(x)-.022, fz(z)-.1, .044, .2, '#a3a09a', .8)      # lashing pots
pawtrail(p, [(fx(3.9), fz(-5.4)), (fx(3.2), fz(-3.9)), (fx(.8), fz(-2.4)), (fx(-3.2), fz(-2.7))], c='#3a3654', k=.5, s=.09)
for i, (x, z) in enumerate(((6.1, -4.2), (-6.7, 2.3), (.2, 5.4), (7.0, .2), (-2.2, 5.5))): p.blob(fx(x), fz(z), .35, '#9a6a5a', .45, .85, ragged=.6, edge=3)
E.mat('floor', img=p.save(), grime=0, bumpk=.5, bdist=.012)
ARC = [(X1-RC+RC*math.sin(a), Z1-RC+RC*math.cos(a), math.sin(a), math.cos(a)) for a in np.linspace(0, math.pi/2, 9)]
OUT = [(X0, Z1)]+[(a, b) for a, b, _, _ in ARC]+[(X1, Z0), (X0, Z0)]
with E.obj('floor'): E.add([(x, 0, z) for x, z in OUT], [tuple(range(len(OUT)))], 'floor', uv=[[(fx(x)/W, 1-fz(z)/D) for x, z in OUT]], dens=1.12)

# ------------------------------------------------------------------ the hull
PATH = [(X0-.12, Z1, 0, 1)]+[(x, Z1, 0, 1) for x in (-5, -1, 3)]+ARC+[(X1, z, 1, 0) for z in (2, -1.6, -5)]+[(X1, ZB, 1, 0)]
S_ = np.cumsum([0]+[math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(PATH, PATH[1:])]); L_ = S_[-1]; HU = lambda x: x-PATH[0][0]; HV = lambda z: L_-(z-ZB)
def sweep(prof, mat, uv=False, dens=1, angle=48, i0=0, i1=None, cap=True):
    """Profile [(outward, y)..], top to bottom, along the open edge of the ship."""
    q = PATH[i0:i1]; n = len(prof); c = np.cumsum([0]+[math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(prof, prof[1:])]); V = [(x+nx*o, y, z+nz*o) for x, z, nx, nz in q for o, y in prof]; F = []; U = []
    for i in range(len(q)-1):
        for k in range(n-1):
            F.append((i*n+k, i*n+k+1, (i+1)*n+k+1, (i+1)*n+k)); a, b = S_[i0+i]/L_, S_[i0+i+1]/L_; U.append([(a, 1-c[k]/c[-1]), (a, 1-c[k+1]/c[-1]), (b, 1-c[k+1]/c[-1]), (b, 1-c[k]/c[-1])])
    if cap: F.append(tuple(range(n))[::-1]); U.append([(0, 0)]*n)
    E.add(V, F, mat, uv=U if uv else None, dens=dens, angle=angle)
HH = 1.62; p = Paint('ferry_hull', L_, HH, 110, NAVY, .45); p.tiles(2.4, .54, .012, '#0e1838', .7, .5, cvar=.03, bevel=.02, z=.6); p.var(.07, .9)
rivets(p, np.arange(1.2, L_, 1.2), (), .11, .02, .055, k=.3); hy = lambda y: -.14-y
p.rect(0, 0, L_, .1, WHITE, .95); p.tint(np.clip(p.noise(.5)-.6, 0, 1)*2*np.linspace(.2, 1.4, p.H)[:, None], '#33477e', .5)
p.rect(0, hy(-.89), L_, HH, RED, .98, rough=.5); p.rect(0, hy(-.79), L_, .1, WHITE, .97); p.tint(np.clip((np.arange(p.H)[:, None]/p.ppm-hy(-1.02)-(p.noise(.4)-.5)*.32)*9, 0, 1), '#5c4034', .62, rough=.7); p.tint(np.clip((np.arange(p.H)[:, None]/p.ppm-hy(-1.12)-(p.noise(.3)-.5)*.2)*9, 0, 1), '#4a6b45', .6)
rusty(p, [(x, .06, ln) for x, ln in zip(np.arange(1.35, L_, 1.62), [.5, .3, .62, .4, .25, .7, .35, .5]*4)]+[(HU(3.75), .4, .5)])
p.text('BACK SOON', HU(-.55), .37, .6, WHITE, 'black', k=.95, wear=.08, spacing=.03); p.text('THIS WAY UP', HV(-4.6), .42, .38, WHITE, 'black', k=.95, wear=.08)
p.poly([(HV(-6.45)+a, .42+b) for a, b in ((0, -.3), (.24, -.02), (.09, -.02), (.09, .26), (-.09, .26), (-.09, -.02), (-.24, -.02))], WHITE, .95)
for t, y in (('FINE', .2), ('HMM', .47), ('GLUB', .74)): p.text(t, HU(-7.95), y, .23, '#ff8a6a' if t == 'GLUB' else WHITE, 'black', k=.95); p.rect(HU(-8.45), y+.115, 1.0, .02, WHITE, .8)
E.mat('hull', img=p.save(), grime=0, bumpk=.45)
sweep([(0, -.12), (.03, -.45), (.02, -.9), (-.05, -1.25), (-.2, -1.72)], 'hull', True, 1.25)
for i0, i1 in ((0, 5), (4, 13), (12, None)): sweep([(-.16, 0), (-.15, .075), (-.1, .1), (.05, .1), (.1, .06), (.1, -.1), (.05, -.15), (0, -.15)], 'coam', dens=.8, angle=40, i0=i0, i1=i1, cap=i1 is None or i0 == 0)      # three pieces pack better than one big L
def hullz(x, y): return E.at(x, y, Z1+.03)
def hullx(z, y): return E.at(X1+.03, y, z, ry=90)
def tyre(r=.3, ch=.5):
    E.lathe([(r*.5, -.06), (r*.66, -.12), (r*.9, -.11), (r, 0), (r*.9, .11), (r*.66, .12), (r*.5, .05)], 'rubber', 11, 0, 0, .13, axis='z'); E.cyl(0, 0, .04, r*.55, .02, 'dark', 8, axis='z', b=0)
    for sx in (-1, 1): E.tube([(sx*.05, r*.9, .16), (sx*.16, r+ch, .05)], .016, 'steel', 4)
for x in (-3.55, 2.55, 5.1):
    with hullz(x, -.72): tyre()
for z in (3.55, -7.5):
    with hullx(z, -.72): tyre()
def port(r, mat='glow_mustard', ring='brass', bolts=8, name=None, seg=18):
    E.lathe([(r*1.3, 0), (r*1.23, .07), (r*1.05, .07), (r*.98, .01)], ring, seg, axis='z')
    if mat.startswith('glow_'): E.cyl(0, 0, .0, r, .02, mat, seg, axis='z', b=0)
    else:
        a = [2*math.pi*(i+.5)/seg for i in range(seg)]; E.add([(r*math.cos(t), r*math.sin(t), .02) for t in a], [tuple(range(seg))], mat, uv=[[(.5+.5*math.cos(t), .5+.5*math.sin(t)) for t in a]], dens=2)
    for i in range(bolts): a = 2*math.pi*(i+.5)/bolts; E.cyl(r*1.14*math.cos(a), r*1.14*math.sin(a), .065, r*.08, .02, 'steel', 5, axis='z', b=0)
for x in (-6.55, -5.6, -4.65):
    with hullz(x, -.45): port(.155, bolts=0, seg=12)
rn = random.Random(8)                                       # barnacles, just above the water
for i in range(46):
    onz = i % 9 < 5; u = rn.uniform(-8.5, 5.8) if onz else rn.uniform(-8.4, 4.3); y = -1.2+abs(rn.gauss(0, .11)); r = rn.uniform(.035, .075)
    with (hullz(u, y) if onz else hullx(u, y)): E.lathe([(r, -.05), (r*.55, r*.8-.03), (0, r*.35-.03)], 'barn', 5, axis='z')
with hullz(3.75, -.36):                                     # hawse pipe and anchor
    E.cyl(0, 0, -.01, .15, .05, 'dsteel', 12, axis='z'); E.cyl(0, 0, .03, .1, .02, 'dark', 12, axis='z', b=0)
    for i in range(3): E.tube([(.035*math.cos(a), -.06-i*.1+.06*math.sin(a), .07) for a in np.linspace(0, 6.283, 7)[:-1]], .013, 'dsteel', 3, closed=True)
    with E.at(0, -.36, .09): E.tube([(0, 0, 0), (0, -.55, 0)], .035, 'ink', 6); E.box(0, -.12, 0, .36, .05, .06, 'ink', .01); E.tube([(-.28, -.36, .0), (-.17, -.53, .02), (0, -.58, .03), (.17, -.53, .02), (.28, -.36, 0)], .036, 'ink', 6, n=2); [E.prism([(sx*.28, -.28), (sx*.36, -.42), (sx*.2, -.4)], .04, 'ink', z=-.02) for sx in (-1, 1)]
    with E.at(-.13, -.44, .15, rz=8): sock(E, 'tomato', .8)

# ------------------------------------------------------------------ ramp into the sea
p = Paint('ferry_ramp', 2.5, 3.3, 130, '#7c8a8c', .45); p.var(.12, .6); p.tiles(.2, .2, .012, '#59666a', .35, .5, cvar=.03, bevel=.02); p.tint(np.clip((p.noise(.5)-.6)*4, 0, 1), '#8a4c2f', .6)
for z in (0, 3.02):
    p.rect(0, z, 2.5, .28, 'ink', .95); [p.poly([(i*.32, z), (i*.32+.16, z), (i*.32+.3, z+.28), (i*.32+.14, z+.28)], 'mustard', .97) for i in range(-1, 9)]
p.text('EXIT', .98, 1.36, .8, 'cream', k=.95, wear=.1); p.text('(wet)', .98, 2.1, .44, 'cream', 'hand', k=.95, wear=.03, wob=2); p.tint(np.clip((np.arange(p.W)[None, :]/p.ppm-1.9-(p.noise(.4)-.5)*.5)*4, 0, 1), '#3d4a5e', .7); E.mat('ramp', img=p.save(), grime=0, bumpk=.5)
with E.at(X1+.1, .02, 0, rz=-31):
    E.box(1.25, -.14, -.02, 2.5, .13, 3.34, 'dsteel', .03); E.ground(0, -1.67, 2.5, 1.63, 0, 'ramp', dens=1.3)
    for z in (-1.71, 1.67): E.box(1.25, -.14, z, 2.5, .26, .07, 'coam', .02)
E.tube([(X1+.06, .06, -1.72), (X1+.06, .06, 1.68)], .06, 'dsteel', 8)
for z in (-1.92, 1.9):
    with E.at(X1-.22, 0, z): E.cyl(0, 0, 0, .1, .04, 'mustard', 8); E.cyl(0, 0, 0, .045, .56, 'mustard', 6, cap=False); E.ball(0, .58, 0, .07, 'mustard', 7, 4)
P = [np.array([X1-.22, .54-.24*4*t*(1-t), -1.92+3.82*t]) for t in np.linspace(0, 1, 16)]
for i, (a, b) in enumerate(zip(P, P[1:])):
    c, d = (a+b)/2, (b-a); d = d/np.linalg.norm(d); s = np.array([1., 0, 0]) if i % 2 else np.cross(d, [1., 0, 0]); E.tube([c+d*.145*math.cos(t)+s*.055*math.sin(t) for t in np.linspace(0, 6.283, 7)[:-1]], .02, 'tomato' if i % 4 < 2 else 'cream', 3, closed=True)
poster(E, 'dont', .92, .34, lambda p: (p.rect(.02, .02, .88, .3, 'cream'), p.rect(.04, .04, .84, .26, '#d9482a'), p.text("PLEASE DON'T", .46, .17, .125, 'cream', wob=1)), ppm=300)
with E.at(X1-.2, .16, 0, ry=90, rz=-3): E.box(0, -.18, -.02, .94, .36, .03, 'wood', .008); E.quad(0, 0, .013, .92, .34, 'dont', dens=2)

# ------------------------------------------------------------------ superstructure
def plates(name, w, h):
    p = Paint(name, w, h, 110, WHITE, .5); p.tiles(1.6, h, .012, '#a9a7b0', .6, cvar=.02, bevel=.02, z=.6); p.var(.03, .9); p.tint(np.clip(p.noise(.9)-.64, 0, 1)*2, '#cbbfb8', .4)
    p.rect(0, h-.62, w, .62, NAVY, .97, wear=.03); p.rect(0, h-.72, w, .07, RED, .97, wear=.05); p.rect(0, 0, w, .1, NAVY, .95); rivets(p, np.arange(1.6, w, 1.6), (), .16, .024, .06, k=.3); return p
p = plates('ferry_back', W, H); wy = lambda y: H-y
rusty(p, [(fx(-7.45), .12, .8), (fx(-3.55), .12, 1.1), (fx(2.05), .12, .7), (fx(5.4), .12, .5), (fx(-5.9), wy(1.1), .5), (fx(7.1), .12, 1.0), (fx(-3.7), wy(1.1), .4)])
p.text('CAR DECK', fx(-4.7), wy(2.2), .66, NAVY, 'black', k=.92, wear=.1); E.mat('backwall', img=p.save(), grime=0, bumpk=.4)
SN, DX = (-2.0, 1.0), 3.9
with E.at(X0, 0, Z0): wall(E, W, H, 2.0, 'backwall', 'wallw', [(fx(SN[0]), .95, fx(SN[1]), 2.05, .34), (fx(DX)-.56, .1, fx(DX)+.56, 2.08, .34)])
p = Paint('ferry_roof', W+.2, Z0-ZB+.3, 90, '#33498a', .6); p.tiles(1.6, 2.6, .012, '#1a2850', .6, cvar=.05, bevel=.02); p.var(.1, .9); p.tint(np.clip((p.noise(.6)-.74)*5, 0, 1), '#8a4c4f', .4); p.tint(np.clip((p.noise(1.1)-.6)*3, 0, 1), '#283c74', .5)
p.text('SOS', 1.95, 1.0, 1.35, WHITE, 'black', k=.9, wear=.12, spacing=.04); p.text('(no rush)', 4.5, 1.2, .56, WHITE, 'hand', k=.9, wear=.05, wob=2); E.mat('roof', img=p.save(), grime=0, bumpk=.4)
E.ground(X0-.1, ZB, X1+.1, Z0+.3, H+.104, 'roof', dens=.85); E.box((X0+X1)/2, H, (Z0+ZB)/2+.06, W+.24, .1, Z0-ZB+.34, 'deckup', .03, dens=.55); E.box((X0+X1)/2, H-.02, Z0+.22, W+.3, .16, .1, 'coam', .03, dens=.7)
with E.at(X1, 1.62, Z0-1.0, ry=90): port(.27, 'glow_mustard', 'brass', 0, seg=16)
def pic(name, r, paint, base='#ffcf8a', k=1.5): poster(E, name, 2*r, 2*r, paint, base=base, ppm=300); return lit(name, k)
def fishy(p, x, y, s, c, d=1): p.disc(x, y, .5*s, c, ry=.3*s); p.poly([(x-.4*s*d, y), (x-.78*s*d, y-.28*s), (x-.78*s*d, y+.28*s)], c); p.disc(x+.24*s*d, y-.06*s, .07*s, 'cream'); p.disc(x+.26*s*d, y-.06*s, .035*s, 'ink')
R_ = .36
def pa(p): p.tint(np.linspace(1, 0, p.H)[:, None]*np.ones((1, p.W)), '#fff0c8', .8); [p.poly([(a, 0), (a+b, 0), (a+b*.55, .72)], c, .95) for a, b, c in ((-.02, .26, 'tomato'), (.74, -.26, 'tomato'))]; p.disc(.37, .6, .1, '#7a4326'); [p.line([(.37, .56), (.37+dx, .3+abs(dx)*.5)], .03, '#4d6b3a') for dx in (-.13, -.05, .04, .13)]
def pb(p): p.rect(0, .27, .8, .6, '#48b9a8'); p.rect(0, .27, .8, .03, '#d5fff0'); fishy(p, .36, .47, .36, '#e4572e'); [p.disc(x, y, r, '#d5fff0', .8) for x, y, r in ((.58, .38, .025), (.61, .33, .018), (.17, .6, .02))]; [p.line([(x, .72), (x+.03, .6), (x-.02, .52)], .03, '#2c7a5a') for x in (.12, .6)]
def pc(p): p.tint(np.linspace(0, 1, p.H)[:, None]*np.ones((1, p.W)), '#e2822f', .7); p.line([(.37, 0), (.37, .17)], .015, 'ink'); p.poly([(.2, .28), (.31, .15), (.43, .15), (.54, .28)], '#2f7f7a'); p.disc(.37, .29, .07, '#fff6dc'); [p.disc(x, .74, .14, '#4a2c26') for x in (.2, .52)]; p.poly([(.08, .66), (.14, .52), (.2, .62)], '#4a2c26'); p.poly([(.2, .62), (.27, .52), (.32, .66)], '#4a2c26')      # somebody else also lives here
for i, (x, f) in enumerate(((-6.35, pa), (-5.1, pb), (-3.85, pc))):
    with E.at(x, 1.36, Z0): port(R_, pic('pt%d' % i, R_, f, k=(1.7, 1.25, 1.6)[i]), 'brass', 6, seg=18); E.tube([(R_*1.35*math.cos(a), R_*1.35*math.sin(a), .07) for a in np.linspace(.35, 2.8, 7)], .03, 'coam', 5)
poster(E, 'data', 1.6, .62, lambda p: (p.text('DATA', .8, .31, .56, RED, 'marker', wob=4, wear=.02)), base='#d3a066', ppm=240)
with E.at(-5.86, 2.2, Z0+.02, rz=-2.5): E.box(0, -.31, -.01, 1.6, .62, .02, 'card', .004); E.quad(0, 0, .014, 1.6, .62, 'data', dens=1.7)
for sx, sy, r in ((-1, 1, 40), (1, 1, -38), (-1, -1, -35), (1, -1, 42)):
    with E.at(-5.86+sx*.77, 2.2+sy*.28-sx*.03, Z0+.045, rz=r): E.quad(0, 0, 0, .28, .085, 'tape')

# ---- the snack bar
p = Paint('ferry_shut', 3.0, .92, 150, '#c3cfe2', .45); yy = np.arange(p.H)[:, None]/p.ppm; p.z += np.abs(np.sin(yy*math.pi/.092))*2; p.mul(np.clip(1-np.abs(np.sin(yy*math.pi/.092))*2.2, 0, 1)*np.ones((1, p.W)), .45); p.var(.08, .4); p.tint(np.clip((p.noise(.3)-.66)*4, 0, 1), '#9c5630', .5)
p.text('CLOSED', 1.7, .47, .56, NAVY, 'black', k=.85, wear=.1); [p.line([(3.0, 0), (3.0-.62*math.cos(a), .62*math.sin(a))], .008, 'cream', .8) for a in (.12, .5, .9, 1.3)]; [p.line([(3.0-r*math.cos(a), r*math.sin(a)) for a in (.12, .5, .9, 1.3)], .007, 'cream', .75) for r in (.18, .32, .46, .58)]
E.mat('shutter', img=p.save(), grime=0, bumpk=.9)
poster(E, 'snacks', 3.1, .56, lambda p: (p.rect(.04, .04, 3.02, .48, '#fff0c8', .55), p.text('SNACKS', 1.3, .29, .5, '#d9482a', 'black', wob=1, spacing=.05), fishy(p, 2.62, .28, .36, NAVY, -1)), base='#f0b13c', ppm=200); lit('snacks', 1.05)
poster(E, 'five', .62, .46, lambda p: (p.text('BACK IN\n5 MIN', .31, .19, .155, 'ink', 'hand', wob=2), p.text('1998', .47, .39, .07, 'tomato', 'hand')), ppm=330)
with E.at(-.5, 0, Z0):
    E.quad(0, 1.06, -.33, 3.0, .24, 'glow_mustard'); E.quad(0, 1.63, -.12, 3.0, .84, 'shutter', dens=1.25); E.box(0, 1.17, -.12, 3.0, .06, .06, 'steel', .015)
    for sx in (-1, 1): E.box(sx*1.56, .95, .0, .12, 1.2, .1, 'coam', .02)
    for sx in (-1, 1): E.ball(.55+sx*.095, 1.07, -.16, .07, 'white', 9, 6); E.ball(.545+sx*.095, 1.06, -.097, .032, 'dark', 7, 4)                      # still open, apparently
    E.box(0, 0, .24, 3.3, .88, .48, 'tomato', .04); [E.quad(-1.44+i*.36, .45, .486, .18, .78, 'cream') for i in range(9)]; E.box(0, .88, .26, 3.5, .08, .66, 'varn', .03)
    E.box(0, 2.13, .1, 3.3, .7, .2, 'ink', .05); E.quad(0, 2.48, .206, 3.1, .56, 'snacks', dens=1.5); [E.tube([(sx*1.3, 2.8, .1), (sx*1.3, 2.95, -.1)], .02, 'dsteel', 5) for sx in (-1, 1)]
    pin(E, 'five', -1.05, 1.64, .62, .46, z=-.07, rz=-5, dens=2.4)
    with E.at(-1.2, .96, .3, ry=12):                         # one (1) sausage, vintage
        E.box(0, 0, 0, .56, .1, .34, 'steel', .03); [E.tube([(-.22, .13, z), (.22, .13, z)], .022, 'chrome', 6) for z in (-.09, 0, .09)]; E.tube([(-.15, .175, .045), (0, .18, .045), (.15, .175, .045)], .04, 'brickc', 7); E.box(0, .34, -.02, .6, .035, .38, 'tomato', .012); [E.tube([(sx*.27, .1, sz*.15), (sx*.27, .35, sz*.15)], .012, 'chrome', 4) for sx in (-1, 1) for sz in (-1, 1)]
    for x, c in ((.95, 'tomato'), (1.12, 'mustard')): E.lathe([(0, 0), (.055, 0), (.055, .15), (.015, .2), (.008, .27), (0, .27)], c, 9, x, .96, .34)
    with E.at(1.42, .96, .3, ry=-14): E.box(0, 0, 0, .2, .2, .16, 'chrome', .02); E.box(0, .06, .083, .13, .1, .004, 'paper', .001)
    with E.at(.25, .96, .38): mug(E, 'teal')
# a very large ice cream with a very small will to live
with E.at(1.72, 0, -5.92, ry=22):
    E.cyl(0, 0, 0, .34, .1, 'cream', 16, b=.03); E.lathe([(0, .1), (.13, .1), (.36, .95), (.4, .97), (.4, 1.05), (.34, 1.07)], 'waffle', 14); [E.tube([(math.cos(a+k*.5*s_)*(.135+.0575*k), .1+.21*k, math.sin(a+k*.5*s_)*(.135+.0575*k)) for k in np.linspace(0, 4, 4)], .014, 'card2', 3) for a in np.linspace(0, 6.283, 7)[:-1] for s_ in (-1, 1)]
    E.lathe([(.3, 1.02), (.44, 1.08), (.45, 1.17), (.36, 1.26), (.37, 1.3), (.36, 1.4), (.27, 1.48), (.27, 1.52), (.24, 1.6), (.13, 1.7), (.05, 1.84), (0, 1.86)], 'icing', 16, wob=lambda a, h: 1+.05*math.sin(5*a+h*9)); 
    with E.at(.17, 1.5, -.02, rz=-24): E.box(0, 0, 0, .07, .42, .07, 'wood2', .012)
    for sx in (-1, 1): E.ball(sx*.12, 1.2, .425, .052, 'white', 9, 5); E.ball(sx*.12, 1.19, .47, .024, 'ink', 7, 4)
    E.tube([(-.07, 1.1, .455), (0, 1.12, .465), (.07, 1.1, .455)], .012, 'ink', 4)
poster(E, 'soup', .74, .92, lambda p: (p.rect(.03, .03, .68, .86, '#1f2747'), p.text('SOUP OF\nTHE DAY:', .37, .23, .125, 'cream', 'hand', wob=2), p.text('THE\nSEA', .37, .6, .26, '#9fc4ff', 'black', wob=3)), base='#7d4f30', ppm=260)
with E.at(-2.95, 0, -5.55, ry=22):
    for s_ in (0, 1):
        with E.at(0, 0, .22-.44*s_, rx=-13 if s_ == 0 else 13): E.box(0, 0, -.02, .8, 1.02, .035, 'wood2', .01); (s_ or E.quad(0, .53, 0, .74, .92, 'soup', dens=1.8))

# ---- the door
def hall(p):
    p.tint(np.linspace(1, 0, p.H)[:, None]*np.ones((1, p.W)), '#fff3d2', .9); p.poly([(0, 1.98), (.3, 1.3), (.82, 1.3), (1.12, 1.98)], '#b8622e', .75); [p.line([(.3-.1*k, 1.3+.225*k), (.82+.1*k, 1.3+.225*k)], .02, '#7d3f22', .7) for k in range(4)]; p.poly([(.3, 1.3), (.3, .42), (.82, .42), (.82, 1.3)], '#e79a45', .6)
    [p.line([a, b], .02, '#b5682f', .7) for a, b in (((0, 0), (.3, .42)), ((1.12, 0), (.82, .42)), ((.3, .42), (.3, 1.3)), ((.82, .42), (.82, 1.3)))]; p.disc(.56, .8, .17, '#fff6dc'); p.disc(.56, .16, .1, '#ffffff', ry=.05)
poster(E, 'hall', 1.12, 1.98, hall, base='#ffc36e', ppm=170); lit('hall', 1.9)
with E.at(DX, 0, Z0):
    E.quad(0, 1.08, -.33, 1.12, 1.98, 'hall', dens=1.2); [E.box(sx*.62, 0, .0, .14, 2.2, .14, 'coam', .04) for sx in (-1, 1)]; E.box(0, 2.06, 0, 1.38, .14, .14, 'coam', .04); E.box(0, 0, .02, 1.3, .12, .2, 'coam', .03)
    with E.at(.62, .1, .1, ry=-14):                          # watertight, in theory
        E.box(.54, 0, 0, 1.06, 1.98, .07, 'tomato', .03); E.box(.54, .1, .035, .88, 1.78, .02, 'cream', .01)
        with E.at(.54, 1.42, .05): port(.17, 'glass', 'steel', 0, seg=12)
        with E.at(.54, .82, .06): E.tube([(.17*math.cos(a), .17*math.sin(a), .06) for a in np.linspace(0, 6.283, 13)[:-1]], .022, 'dsteel', 5, closed=True); [E.tube([(-.16*math.cos(a), -.16*math.sin(a), .06), (.16*math.cos(a), .16*math.sin(a), .06)], .014, 'dsteel', 4) for a in (.3, 1.35, 2.4)]; E.cyl(0, 0, -.02, .05, .1, 'dsteel', 8, axis='z')
        poster(E, 'tail', .6, .24, lambda p: p.text('MIND YOUR TAIL', .3, .12, .072, 'ink', wob=1), base='mustard', ppm=340); E.quad(.54, .36, .06, .66, .24, 'tail', dens=2)
    with E.at(0, 2.42, .12): E.box(0, -.12, -.05, 3.2, .5, .06, 'ink', .03); E.neon('AFLOAT-ISH', 0, -.035, .03, .33, 'glow_mint', r=.023)
with E.at(2.62, .5, Z0): plug2(); E.tube([(0, .1, .03), (0, 1.9, .03), (.1, 2.02, .03), (.1, 2.34, .03)], .018, 'ink', 5)
with E.at(-2.55, .45, Z0): plug2(); E.tube([(0, .1, .03), (0, 2.4, .03)], .018, 'ink', 5)
# ---- one-armed sailor
def reels(p):
    for i in range(3):
        p.rect(.05+i*.21, .05, .19, .38, '#fff6dc'); x = .145+i*.21
        if i < 2: fishy(p, x, .24, .17, '#2f7f7a'); fishy(p, x, .06, .15, '#e4572e'); fishy(p, x, .42, .15, '#f0b13c')
        else: p.poly([(x-.03, .13), (x+.03, .13), (x+.03, .25), (x+.08, .3), (x+.05, .34), (x-.03, .31)], '#e4572e'); p.rect(x-.035, .12, .07, .035, '#4b3f4e')
    p.rect(.03, .235, .64, .012, '#e4572e', .9)
poster(E, 'reels', .7, .48, reels, base='#3b2a33', ppm=330); lit('reels', 1.15); poster(E, 'lucky', .78, .24, lambda p: p.text('ALMOST!', .39, .125, .17, '#d9482a', wob=2), base='#ffd98a', ppm=300); lit('lucky', 1.3)
with E.at(6.45, 0, Z0+.42, ry=4):
    E.box(0, 0, 0, .94, .74, .68, 'teal', .05); E.box(0, .7, -.06, .94, .72, .56, 'teal', .05); E.box(0, .72, .27, .9, .07, .16, 'brass', .02); E.quad(0, 1.07, .228, .76, .52, 'reels', dens=1.9); [E.box(sx*.41, .8, .22, .05, .56, .03, 'brass', .01) for sx in (-1, 1)]
    E.box(0, 1.4, -.04, 1.0, .32, .56, 'tomato', .08); E.quad(0, 1.56, .246, .8, .24, 'lucky', dens=1.9); E.box(0, .16, .33, .5, .1, .1, 'brass', .02); poster(E, 'coins', .72, .3, lambda p: p.text('COINS IN\nNOTHING OUT', .36, .15, .1, 'cream', wob=1), base='#d9482a', ppm=300); E.quad(0, .47, .343, .72, .3, 'coins', dens=2)
    for i, c in enumerate(('glow_tomato', 'glow_mustard', 'glow_mint')): E.cyl(-.2+i*.2, .775, .29, .045, .03, c, 10)
    E.tube([(.48, .85, .0), (.6, .85, .0), (.62, 1.3, .06)], .026, 'chrome', 6); E.ball(.62, 1.36, .07, .07, 'tomato', 10, 6)
    for x, z in ((-.1, .6), (.12, .66), (.02, .78), (.3, .56)): E.cyl(x, .0, z, .045, .012, 'brass', 9, b=0)
poster(E, 'phish', 1.0, .62, lambda p: (p.rect(.03, .03, .94, .56, 'tomato'), p.rect(.055, .055, .89, .51, 'cream'), p.text('NO FISHING\nNO PHISHING', .5, .31, .125, 'ink', 'black')), ppm=260)
with E.at(6.35, 2.2, Z0+.03, rz=2): E.box(0, -.31, -.02, 1.0, .62, .04, 'steel', .008); E.quad(0, 0, .024, 1.0, .62, 'phish', dens=1.8)

# ---- corner and back row
def cowl(h=1.3, r=.24, R=.46, mat='wallw', lean=0):
    P = [(0, 0, 0), (0, h*.6, 0), (0, h, 0), (0, h+r*.9, r*.35), (0, h+r*1.35, r*1.25), (0, h+r*1.35, r*2.0)]; rr = [r, r, r*1.02, r*1.2, R*.9, R]
    E.tube(P, lambda t: float(np.interp(t, np.linspace(0, 1, 6), rr)), mat, 14, caps=False); E.cyl(0, 0, 0, r*1.35, .1, 'coam', 14, b=.02); E.cyl(0, h*.55, 0, r*1.14, .08, 'coam', 14, b=.02)
    E.lathe([(R*1.08, -.02), (R*1.08, .05), (R*.99, .05), (R*.94, 0)], mat, 14, 0, h+r*1.35, r*2.0, axis='z'); E.lathe([(R*.97, .02), (R*.6, -.16), (0, -.22)], 'brickc', 14, 0, h+r*1.35, r*2.0, axis='z')
with E.at(-7.85, 0, -5.95, ry=40): cowl(1.35)
def drum(c='teal', band='cream', r=.27, h=.78): E.lathe([(r, 0), (r, h*.32), (r*1.06, h*.34), (r, h*.37), (r, h*.63), (r*1.06, h*.66), (r, h*.68), (r, h), (r*.92, h-.02), (0, h-.03)], c, 11); E.cyl(r*.5, h-.03, 0, .045, .03, 'dsteel', 8)
with E.at(-6.95, 0, -6.2): drum('mustard')
with E.at(-6.4, 0, -6.05, ry=40): drum('teal')
with E.at(-6.95, .78, -6.2): E.tube([(.13*math.cos(a), .05+.02*a/6.28, .13*math.sin(a)) for a in np.linspace(0, 18, 20)], .032, 'rope', 4)
def fishbox(c='mint', n=3):
    E.box(0, 0, 0, .78, .06, .5, c, .015); [E.box(0, .04, sz*.24, .8, .22, .035, c, .012) for sz in (-1, 1)]; [E.box(sx*.385, .04, 0, .035, .22, .5, c, .012) for sx in (-1, 1)]; E.box(0, .06, 0, .74, .1, .46, 'white', .02)
    for i in range(n):
        with E.at(-.24+i*.22, .2, .02*(i % 2), ry=68+i*17, rz=6): E.lathe([(0, -.24), (.05, -.16), (.075, 0), (.02, .19)], ('steel', 'blue', 'steel')[i % 3], 7, axis='x'); E.prism([(.17, 0), (.29, .09), (.29, -.09)], .02, ('steel', 'blue', 'steel')[i % 3], z=-.01)
with E.at(-5.42, 0, -6.2, ry=-5): fishbox('mint', 0)
with E.at(-5.39, .26, -6.2, ry=4): fishbox('mustard', 3)
with E.at(-4.42, 0, -6.15, ry=6):                           # life jacket (please share)
    E.box(0, 0, 0, .9, .5, .5, 'ringC', .04); E.box(0, .5, .0, .96, .09, .56, 'ringT', .03); poster(E, 'jacket', .8, .34, lambda p: (p.text('LIFE JACKET', .4, .12, .115, 'tomato'), p.text('(please share)', .4, .25, .09, 'ink', 'hand')), base='#f5ecd6', ppm=300); E.quad(0, .27, .253, .8, .34, 'jacket', dens=2)
with E.at(2.45, 0, -6.35): E.tube([(0, .05, 0), (.0, 1.5, -.22)], .022, 'varn', 5); E.lathe([(.14, .0), (.12, .16), (.04, .24), (0, .24)], 'cream', 9)     # a mop. Nobody has asked it to do anything since 1998
with E.at(5.55, 1.75, Z0): E.cyl(0, 0, 0, .13, .05, 'coam', 12, axis='z'); E.lathe([(.1, .05), (.09, .1), (.05, .135), (0, .145)], 'glow_cream', 10, axis='z')

# ------------------------------------------------------------------ upper deck: funnel, wheelhouse, mast
UY = H+.1
def garland(a, b, n, sag=.06, r=.045):
    a, b = np.array(a, float), np.array(b, float); f = lambda t: a+(b-a)*t-np.array([0, sag*4*t*(1-t), 0]); E.tube([f(t) for t in np.linspace(0, 1, n+1)], .012, 'rubber', 3, caps=False)
    for i in range(n): q = f((i+.5)/n); E.cyl(q[0], q[1]-.055, q[2], .022, .055, 'ink', 5, b=0, cap=False); E.ball(q[0], q[1]-.09, q[2], r, 'glow_cream', 6, 4)
def rail(a, b, y, n, h=.55, r=.019, mat='wallw', first=0):
    a, b = np.array(a, float), np.array(b, float)
    for i in range(first, n+1): q = a+(b-a)*i/n; E.tube([(q[0], y, q[1]), (q[0], y+h, q[1])], r*1.2, mat, 5)
    for k in (.52, 1): E.tube([(a[0], y+h*k, a[1]), (b[0], y+h*k, b[1])], r, mat, 5)
rail((X0+.05, Z0+.05), (.3, Z0+.05), UY, 7); rail((5.75, Z0+.05), (X1-.05, Z0+.05), UY, 2); rail((X1-.05, Z0+.05), (X1-.05, ZB+.1), UY, 2, first=1)
def ring(m1, m2, r=.29, t=.085):
    for q in range(8): E.tube([(r*math.cos(a), r*math.sin(a), 0) for a in np.linspace(q*math.pi/4, (q+1)*math.pi/4, 3)], t, m1 if q % 2 else m2, 7, caps=False)
with E.at(-7.1, UY+.33, Z0+.17): ring('ringT', 'ringC')
with E.at(-3.0, UY+.33, Z0+.17):                             # one of these floats less well
    E.tube([(.27*math.cos(a), .27*math.sin(a), 0) for a in np.linspace(0, 6.283, 14)[:-1]], .115, 'dough', 7, closed=True); E.tube([(.27*math.cos(a), .27*math.sin(a), .045) for a in np.linspace(0, 6.283, 14)[:-1]], lambda t: .1+.012*math.sin(t*44), 'icing', 7, closed=True)
    rn = random.Random(5)
    for i in range(15): a = i*.41+.1; r = .27+rn.uniform(-.06, .06); q = rn.uniform(0, 3.1); z = .045+math.sqrt(max(0, .104**2-(r-.27)**2)); E.tube([(r*math.cos(a)-.025*math.cos(q), r*math.sin(a)-.025*math.sin(q), z), (r*math.cos(a)+.025*math.cos(q), r*math.sin(a)+.025*math.sin(q), z)], .009, ('mint', 'mustard', 'cream', 'tomato')[i % 4], 4)
def snail(p): p.poly([(.1, .72), (.86, .72), (.96, .5), (.84, .42), (.78, .56), (.3, .56)], '#2f5a4a'); p.disc(.46, .43, .25, '#e4572e'); [p.disc(.46, .43, r, c) for r, c in ((.185, 'cream'), (.13, '#e4572e'), (.07, 'cream'))]; [p.line([(.88, .48), (x, .24)], .03, '#2f5a4a') for x in (.84, .97)]; [p.disc(x, .23, .035, '#2f5a4a') for x in (.84, .97)]
poster(E, 'snail', 1.08, .84, snail, base='#f3e6c6', ppm=200); FR = .66
with E.at(-2.55, UY, -7.72, rz=0, rx=-5):
    E.lathe([(FR*1.12, 0), (FR*1.12, .1), (FR, .14), (FR*.99, .5)], 'coam', 20); E.lathe([(FR*.99, .5), (FR*.98, .56)], 'rust', 20); E.lathe([(FR*.98, .56), (FR*.96, 1.4)], 'cream', 20); E.lathe([(FR*.96, 1.4), (FR*.95, 1.78)], 'tomato', 20); E.lathe([(FR*.95, 1.78), (FR*1.02, 1.8), (FR*1.02, 1.95), (FR*.9, 1.95), (FR*.86, 1.7), (0, 1.66)], 'ink', 20)
    with E.at(0, .98, 0, ry=34): E.quad(0, 0, .012, 1.02, .8, 'snail', n=(8, 1), dens=1.5, fn=lambda u, v: (0, 0, math.sqrt((FR*.975)**2-((u-.5)*1.02)**2)))
    with E.at(.78, 0, .1): E.tube([(0, 0, 0), (0, 1.55, 0), (.12, 1.72, .08)], .07, 'steel', 7); E.tube([(0, .4, 0), (0, .5, 0)], .095, 'rust', 7)
def bridge(p):
    p.tint(np.linspace(1, 0, p.H)[:, None]*np.ones((1, p.W)), '#ffe9b8', .9); p.tint(np.linspace(0, 1, p.H)[:, None]**2*np.ones((1, p.W)), '#e07f2e', .8); c = '#5a2f22'
    x, y = 2.1, .56; p.disc(x, y, .31, c); p.disc(x, y, .25, '#ffc877'); [p.line([(x-.42*math.cos(a), y-.42*math.sin(a)), (x+.42*math.cos(a), y+.42*math.sin(a))], .045, c) for a in (0, .785, 1.571, 2.356)]; p.disc(x, y, .09, c)
    x = 3.05; p.disc(x, .74, .24, c, ry=.3); p.disc(x-.03, .38, .15, c); p.poly([(x-.15, .34), (x-.36, .43), (x-.13, .47)], c); p.rect(x-.17, .2, .3, .07, c); p.disc(x-.03, .2, .14, c, ry=.08); p.line([(x-.3, .43), (x-.42, .5)], .03, c); p.rect(x-.47, .43, .08, .08, c); p.disc(x-.08, .36, .022, '#ffd08a')      # the captain has not left
    p.poly([(.62, .8), (.72, .55), (.95, .55), (1.05, .8)], c); [p.line([(.83, .55), (.83+dx, .18+abs(dx)*.6)], .05, c) for dx in (-.24, -.1, .06, .22)]; p.line([(3.95, 0), (3.95, .16)], .02, c); p.poly([(3.77, .3), (3.88, .15), (4.02, .15), (4.13, .3)], '#2f7f7a'); p.disc(3.95, .31, .08, '#fff8e0')
poster(E, 'bridge', 4.5, .8, bridge, base='#ffc065', ppm=190); lit('bridge', 1.55)
WHX, WHW, WHZ = 3.0, 4.6, -7.05
with E.at(WHX, UY, WHZ):
    E.box(0, 0, -.72, WHW, .8, 1.44, 'wallw', .04, dens=.8); E.box(0, .8, -.78, WHW-.1, .78, 1.3, 'coam', .02, dens=.4); E.box(0, .76, .03, WHW+.1, .07, .16, 'varn', .02)
    E.quad(0, 1.19, .0, WHW-.08, .8, 'bridge', dens=1.25, n=(1, 1), fn=lambda u, v: (0, 0, .16*v))
    with E.at(0, .79, .01, rx=11.3):
        for i in range(6): E.box((i/5-.5)*(WHW-.08), 0, .0, .085, .82, .07, 'wallw', .015)
    with E.at(WHW/2, 0, -.72, ry=90):
        E.quad(0, 1.19, .012, 1.24, .72, 'glow_mustard'); [E.box(x, .8, .02, .08, .8, .05, 'wallw', .012) for x in (-.62, 0, .62)]
    E.box(0, 1.56, -.66, WHW+.5, .12, 1.98, 'coam', .04, dens=.7); E.box(0, 1.67, -.7, WHW+.2, .05, 1.7, 'wallw', .02, dens=.6)
    poster(E, 'name', 2.5, .46, lambda p: (p.rect(.03, .03, 2.44, .4, NAVY), p.text('MV BACK SOON', 1.25, .235, .3, '#ffffff', 'black', spacing=.02)), base='#dda548', ppm=220); E.box(-.55, .16, .0, 2.56, .5, .06, 'varn', .015); E.quad(-.55, .41, .035, 2.5, .46, 'name', dens=1.6)
    with E.at(1.62, .44, .02): ring('ringC', 'ringT', .24, .07)
    # roof garden: radar, horn, a wok that gets 4 channels
    with E.at(.1, 1.72, -.7):
        E.cyl(0, 0, 0, .16, .1, 'coam', 10); E.tube([(0, .05, 0), (0, 1.05, 0)], .05, 'wallw', 7); E.box(0, .62, 0, 1.0, .05, .06, 'wallw', .012); [E.ball(sx*.46, .73, 0, .06, 'glow_tomato' if sx < 0 else 'glow_mint', 8, 5) for sx in (-1, 1)]
        with E.at(0, 1.05, 0):
            with E.obj('spinY_radar'): E.cyl(0, 0, 0, .09, .1, 'dsteel', 9); E.box(0, .1, 0, 1.3, .13, .12, 'white', .035); E.box(0, .125, .062, 1.1, .05, .01, 'tomato', .003)
    with E.at(-1.55, 1.72, -.5, ry=35): E.tube([(0, 0, 0), (0, .3, 0)], .03, 'dsteel', 5); E.lathe([(0, -.14), (.21, -.09), (.35, .06), (.33, .06), (.2, -.05), (0, -.1)], 'steel', 14, 0, .42, .08, axis='z'); E.tube([(.34, .42, .12), (.62, .42, .1)], .022, 'wood2', 5); E.tube([(0, .42, 0), (0, .42, .3)], .012, 'dsteel', 4); E.box(0, .38, .3, .07, .07, .05, 'tomato', .01)
    with E.at(1.5, 1.72, -.35): [E.lathe([(.035, 0), (.045, .3), (.12, .46), (.1, .47), (0, .38)], 'brass', 10, x, .12+dy, 0, axis='z') for x, dy in ((-.12, 0), (.12, .05))]; E.box(0, 0, .1, .4, .12, .14, 'dsteel', .02)
# signal flags. They spell something. Nobody checked.
def sflag(i, x, y, z, w=.42, h=.34, tilt=0):
    a, b = [('tomato', 'cream'), ('teal', 'mustard'), ('mustard', 'ink'), ('cream', 'blue'), ('blue', 'mustard'), ('cream', 'tomato')][i % 6]; k = i % 5
    with E.at(x, y, z, rz=tilt, ry=E.rnd.uniform(-8, 8)):
        f = lambda u, v: (0, 0, .03*math.sin(u*6+i)*(1.2-v)); E.quad(0, -h/2, 0, w, h, a, n=(3, 1), fn=f)
        if k == 0: E.quad(0, -h/2, .012, w*.34, h*.99, b, fn=lambda u, v: (0, 0, .03*math.sin((.33+u*.34)*6+i)*(1.2-v)))
        elif k == 1: E.quad(-w/4, -h/2, .012, w/2, h*.99, b, fn=lambda u, v: (0, 0, .03*math.sin(u*3+i)*(1.2-v)))
        elif k == 2: E.add([(0, -.03, .045), (-w*.36, -h/2, .045), (0, -h+.03, .045), (w*.36, -h/2, .045)], [(0, 1, 2, 3)], b)
        elif k == 3: E.quad(0, -h/2, .045, w*.9, h*.28, b); E.quad(0, -h/2, .046, w*.22, h*.95, b)
        else: E.quad(0, -h/2, .045, w*.5, h*.5, b)
def flags(a, b, n, sag, i0=0):
    a, b = np.array(a, float), np.array(b, float); f = lambda t: a+(b-a)*t-np.array([0, sag*4*t*(1-t), 0]); E.tube([f(t) for t in np.linspace(0, 1, n+2)], .011, 'rope', 4, caps=False)
    for i in range(n):
        t = (i+.75)/(n+.5); q = f(t); d = f(t+.02)-f(t-.02); tl = math.degrees(math.atan2(d[1], d[0]))
        if (i+i0) % 6 == 4:
            with E.at(*q, rz=tl): sock(E, ('tomato', 'mint', 'mustard')[i % 3], 1.15)
        else: sflag(i+i0, *q, tilt=tl if abs(tl) < 90 else tl-180)
flags((-1.72, UY+1.74, -7.55), (.5, UY+1.72, -6.95), 4, .2, 1); flags((X0+.1, UY+.95, ZB+.12), (-3.1, UY+1.9, -8.1), 8, .3, 3)
E.tube([(X0+.08, UY, ZB+.12), (X0+.08, UY+1.05, ZB+.12)], .04, 'varn', 6); E.ball(X0+.08, UY+1.08, ZB+.12, .07, 'brass', 7, 4)

# ------------------------------------------------------------------ port side
BX = X0-.02                                                 # inner face of the bulwark
with E.at(BX, 0, 0, ry=90):                                 # local x = -z
    a, b = -Z1+.9, -Z0; E.box((a+b)/2, 0, -.07, b-a, .74, .12, 'wallw', .02); E.prism([(a, 0), (a, .74), (a-.35, .68), (a-.72, .3), (a-.78, 0)], .12, 'wallw', z=-.13); E.box((a+b)/2, 0, .0, b-a, .16, .03, 'coam', .008); E.box((a+b)/2-.1, .74, -.07, b-a+.2, .07, .22, 'coam', .025)
    n = 9
    for i in range(n+1):
        x = a+.08+(b-a-.3)*i/n; E.box(x, .14, 0, .06, .6, .05, 'wallw', .01); E.tube([(x, .78, -.07), (x, 1.2, -.07)], .024, 'wallw', 5)
    E.tube([(a, 1.0, -.07), (b, 1.0, -.07)], .017, 'steel', 5); E.tube([(a-.35, .72, -.07), (a, 1.2, -.07), (b, 1.2, -.07)], .036, 'varn', 6)
def board(p):
    p.rect(.05, .05, 2.6, 1.4, NAVY); p.text('LAST SAILING', 1.35, .27, .3, 'cream', 'black', spacing=.02)
    for i, c in enumerate('1998'): x = .72+i*.42; p.rect(x-.19, .5, .38, .56, '#0c1430'); p.rect(x-.17, .52, .34, .52, '#22346e'); p.text(c, x, .78, .52, 'mustard', 'mono'); p.rect(x-.17, .775, .34, .015, '#0c1430')
    p.text('next one: soon', 1.35, 1.26, .25, '#ffffff', 'marker', wob=2)
poster(E, 'board', 2.7, 1.5, board, base=WHITE, ppm=200); lit('board', .55)
with E.at(BX+.12, 0, -3.55, ry=90):
    for sx in (-1, 1): E.tube([(sx*1.1, 0, -.03), (sx*1.1, 2.72, -.03)], .05, 'steel', 7)
    E.box(0, 1.14, .03, 2.78, 1.56, .08, 'varn', .03); E.quad(0, 1.92, .075, 2.7, 1.5, 'board', dens=1.5)
    for sx in (-.75, .75): E.tube([(sx, 2.7, 0), (sx, 2.86, .1), (sx, 2.86, .32)], .018, 'dsteel', 5, n=2); E.lathe([(.1, 0), (.07, .1), (0, .12)], 'tomato', 10, sx, 2.77, .34); E.ball(sx, 2.77, .34, .05, 'glow_cream', 8, 5)
    # unattended luggage
    E.box(0, .36, .42, 2.3, .06, .44, 'varn', .02); E.box(0, .68, .22, 2.3, .22, .05, 'varn', .02); [E.box(sx, 0, .42, .07, .36, .4, 'coam', .015) for sx in (-1, 1)]
def suitcase(w, h, d, c, strap='wood2'): E.box(0, 0, 0, w, h, d, c, .05); [E.box(sx*w*.28, -.004, 0, .055, h+.008, d+.012, strap, .01) for sx in (-1, 1)]; E.tube([(-.09, h, 0), (-.07, h+.06, 0), (.07, h+.06, 0), (.09, h, 0)], .016, 'ink', 5)
with E.at(BX+.55, .42, -4.15, ry=98): suitcase(.72, .46, .24, 'tomato')
with E.at(BX+.55, .42, -3.4, ry=84): suitcase(.56, .38, .22, 'mustard')
with E.at(BX+.95, 0, -2.75, ry=75): suitcase(.8, .56, .28, 'teal'); 
with E.at(BX+.95, .57, -2.72, ry=100): suitcase(.55, .3, .26, 'pink')
with E.at(BX+.56, .42, -2.85, ry=60): plant(E, .5, 8, 'cream', seed=3, r=.1, spread=.2)
with E.at(BX+.03, .42, -1.85, ry=90): plug2(); E.tube([(.0, .1, .03), (0, .3, .03)], .016, 'ink', 5)

# ---- plan B
LB, HW = 1.72, .66; BZ = .55
def hw(t): return HW*max(0, 1-abs(t)**2.6)**.62
def boatpt(t, k, s=1.0):                                    # k 0..4: port gunwale, bilge, keel, bilge, starboard
    y = (.98+.2*abs(t)**2.2, .5+.14*abs(t)**2, .3+.16*abs(t)**3, .5+.14*abs(t)**2, .98+.2*abs(t)**2.2)[k]; x = (-1, -.78, 0, .78, 1)[k]*hw(t)*s; return (x, y, t*LB)
TS = [-1, -.97, -.84, -.6, -.3, 0, .3, .6, .84, .97, 1]
with E.at(-7.68, .0, BZ):
    n = len(TS); V = [boatpt(t, k) for t in TS for k in range(5)]; F = [(i*5+k, i*5+k+1, (i+1)*5+k+1, (i+1)*5+k) for i in range(n-1) for k in range(4)]; E.add(V, F, 'boat', angle=55)
    V = [(q[0], max(q[1], .58) if k in (1, 2, 3) else q[1], q[2]*.93) for t in TS for k in range(5) for q in [boatpt(t, k, .86)]]; E.add(V, [f[::-1] for f in F], 'wood', angle=50)
    P = [boatpt(t, 0) for t in TS]+[boatpt(t, 4) for t in TS[::-1][1:-1]]; E.tube(P, .045, 'ringC', 6, closed=True)
    for s_ in (-1, 1): E.tube([(0, .34, s_*1.2), (0, .44, s_*1.66), (0, .7, s_*1.735), (0, 1.27, s_*1.75)], .05, 'ringC', 6)
    for z in (-.95, .95): E.box(0, 0, z, 1.1, .16, .16, 'wood2', .02); [E.box(sx*.42, .1, z, .16, .36, .12, 'wood2', .02) for sx in (-1, 1)]
    poster(E, 'planb', 1.42, .36, lambda p: p.text('PLAN B', .71, .185, .33, RED, 'black', wob=2, spacing=.06), base='#f5ecd6', ppm=240)
    with E.at(HW*.9+.035, .755, 0, ry=90, rx=-14): E.box(0, -.18, -.03, 1.46, .37, .035, 'ringC', .012); E.quad(0, .005, .009, 1.42, .36, 'planb', dens=1.8)
    # contents: everything we could not decide about
    with E.at(-.05, .6, -1.0): bag(E, .34, 'bag2', 2)
    with E.at(.08, .72, -.42, ry=70): E.box(0, 0, 0, .56, .46, .42, 'plum', .06); E.box(-.03, .07, .2, .4, .32, .03, 'dark', .03); E.quad(-.03, .23, .238, .34, .25, 'glow_mint'); E.tube([(0, .46, 0), (-.14, .72, 0)], .009, 'steel', 4); E.tube([(0, .46, 0), (.16, .7, .02)], .009, 'steel', 4)
    with E.at(-.2, .6, .12): E.tube([(0, 0, 0), (0, .98, 0)], .022, 'brass', 5); E.lathe([(.26, .84), (.15, 1.16)], 'mustard', 12); E.cyl(0, .9, 0, .2, .02, 'glow_cream', 10, b=0)
    with E.at(.22, .62, .22): cardbox(E, .44, .34, .4, open=False)
    with E.at(-.02, .58, .75, rx=8, ry=15): E.cyl(0, .14, -.42, .17, .84, 'cream', 12, axis='z', b=.03); [E.cyl(0, .14, -.3+i*.24, .176, .08, 'blue', 12, axis='z', b=0, cap=False) for i in range(3)]      # rolled-up mattress
    with E.at(.1, .8, 1.12, ry=30): plant(E, .62, 9, 'tomato', seed=6, r=.11, spread=.24)
    E.tube([(-.1, .75, .9), (-.42, 1.35, -1.0)], .026, 'varn', 5); E.box(-.45, 1.33, -1.22, .035, .17, .5, 'varn', .015)
for s_ in (-1, 1):
    z = BZ+s_*1.42; E.tube([(BX+.12, 0, z), (BX+.12, 1.7, z), (BX+.28, 2.2, z), (BX+.66, 2.48, z), (BX+1.02, 2.42, z)], .058, 'wallw', 8, n=2); E.box(BX+.14, 0, z, .28, .2, .24, 'coam', .04); E.tube([(BX+.12, .55, z), (BX+.12, .75, z)], .085, 'coam', 8)
    E.cyl(BX+1.02, 2.22, z-.04, .08, .08, 'dsteel', 9, axis='z'); E.box(BX+1.02, 2.26, z, .05, .16, .1, 'varn', .01); E.tube([(BX+1.02, 2.2, z), (-7.68, 1.2, BZ+s_*1.6)], .015, 'rope', 4); E.tube([(BX+1.05, 2.2, z+.03), (-7.6, 1.2, BZ+s_*1.6)], .012, 'rope', 4)
# ---- somebody's car. They popped upstairs for a coffee
rn = random.Random(12)
with E.at(-7.6, 0, 4.3, ry=7):
    for sx in (-1, 1):
        for z in (-.68, .68): E.cyl(sx*.52-.09, .23, z, .23, .18, 'rubber', 12, axis='x', b=.03); E.cyl(sx*.52+(.09 if sx > 0 else -.11), .23, z, .12, .02, 'chrome', 10, axis='x')
    E.box(0, .2, 0, 1.2, .42, 2.2, 'carp', .12, dens=1.2); E.box(0, .58, -.28, 1.1, .5, 1.24, 'carp', .1, tx=.8, tz=.74, dens=1.2); E.box(0, .575, .7, 1.0, .06, .72, 'carp', .03, tx=.9, tz=.85, dens=1.2)
    with E.at(0, .62, .335, rx=-20.5): E.quad(0, .2, .004, .88, .36, 'glass', dens=1.2)
    with E.at(.548, .62, -.22, ry=90, rx=-12.5): E.quad(-.2, .2, .004, .5, .34, 'glass')
    E.box(0, .2, 1.1, 1.24, .13, .12, 'chrome', .05); E.box(0, .39, 1.095, .5, .12, .02, 'ink', .01); poster(E, 'plate', .42, .13, lambda p: p.text('L8 4EVR', .21, .067, .1, 'ink', 'black'), base='mustard', ppm=360); E.quad(0, .265, 1.166, .42, .12, 'plate', dens=2)
    E.lathe([(.1, 0), (.13, .02), (.13, .05), (.1, .06)], 'chrome', 12, .43, .46, 1.07, axis='z'); E.lathe([(.1, 0), (.13, .02), (.13, .05), (.1, .06)], 'chrome', 12, -.43, .46, 1.07, axis='z'); E.cyl(-.43, .46, 1.075, .1, .03, 'glass', 12, axis='z', b=0)
    with E.at(.43, .46, 1.08):
        with E.obj('flicker_lamp'): E.cyl(0, 0, 0, .1, .035, 'glow_cream', 12, axis='z')
    poster(E, 'ticket', .2, .15, lambda p: (p.text('FINE', .1, .05, .06, 'tomato'), p.rect(.03, .09, .14, .012, 'ink', .7), p.rect(.03, .115, .1, .012, 'ink', .7)), base='#f7e9a8', ppm=300)
    with E.at(0, .62, .345, rx=-20.5):                        # 28 years of parking tickets
        for i in range(15):
            with E.at(rn.uniform(-.34, .36), rn.uniform(.07, .33), .012+i*.003, rz=rn.uniform(-35, 35)): E.quad(0, 0, 0, .2, .15, 'ticket')
        E.tube([(-.3, .0, .06), (.1, .24, .065)], .011, 'ink', 4)
    for i in range(7):
        with E.at(rn.uniform(-.3, .42), .642+i*.004, rn.uniform(.5, .85), ry=rn.uniform(-60, 60)): E.ground(-.1, -.075, .1, .075, 0, 'ticket')
    with E.at(-.28, .4, .78): plant(E, .85, 11, 'carp', seed=11, r=.05, spread=.3)
    rows = []; prof = [(-.8, .03), (-.72, .34), (-.65, .68), (-.5, 1.12), (0, 1.17), (.5, 1.12), (.65, .68), (.72, .34), (.8, .03)]           # tarpaulin
    for j, z in enumerate((-1.24, -1.2, -.95, -.7, -.45, -.22, -.12)):
        for i, (x, y) in enumerate(prof): k = 1 if j else .62; w_ = .05*math.sin(i*2.1+j*1.3); rows.append((x*(1+.03*math.sin(j*2+i)), max(.02, y*k+w_*.35) if j else min(y, .5), z+w_*(1.0 if 0 < j else .4)+(.1*math.sin(i*1.4) if j == 6 else 0)))
    n = len(prof); E.add(rows, [(j*n+i, (j+1)*n+i, (j+1)*n+i+1, j*n+i+1) for j in range(6) for i in range(n-1)]+[tuple(range(n))], 'tarp', angle=62); E.tube([(x*1.05, y+.015, -.62) for x, y in prof], .018, 'rope', 4)

# ------------------------------------------------------------------ the open edge, kept low
for x in (3.55, 4.15):                                       # bollards, tied to nothing in particular
    with E.at(x, 0, Z1-.42): E.lathe([(.13, .04), (.105, .08), (.105, .3), (.15, .34), (.15, .39), (.08, .43), (0, .43)], 'ink', 10)
E.box(3.85, 0, Z1-.42, 1.0, .04, .36, 'ink', .012)
for i in range(3): E.tube([(3.85+.42*math.cos(a), .1+i*.055, Z1-.42+.135*math.sin(a)) for a in np.linspace(0, 6.283, 11)[:-1]], .027, 'rope', 4, closed=True)
E.tube([(4.25, .12, Z1-.3), (4.5, .1, Z1-.1), (4.62, .12, Z1+.06), (4.66, -.3, Z1+.13), (4.68, -1.7, Z1+.08)], .03, 'rope', 5, n=3)
with E.at(-4.6, 0, Z1-.44, ry=-8): fishbox('mint', 2)
with E.at(-1.3, 0, Z1-.45): [E.tube([((.24-.05*k)*math.cos(a), .03+.05*k, (.24-.05*k)*math.sin(a)) for a in np.linspace(0, 6.283, 11)[:-1]], .032, 'rope', 4, closed=True) for k in range(3)]
with E.at(-6.6, 0, Z1-.42, ry=25): bucket(E, 'tomato', .15, .26, 'glass')
with E.at(6.72, 0, Z1-.68, ry=45): cone(E)
# the internet
with E.at(X1-.42, 0, 2.95, ry=20): E.cyl(0, 0, 0, .3, .035, 'wood', 16); E.cyl(0, .03, 0, .2, .2, 'mustard', 14); [E.tube([(.215*math.cos(a), .07+.06*k, .215*math.sin(a)) for a in np.linspace(0, 6.283, 11)[:-1]], .032, 'mustard', 4, closed=True) for k in range(3)]; E.cyl(0, .23, 0, .3, .035, 'wood', 16)
E.tube([(X1-.38, .1, 2.76), (X1-.2, .1, 2.6), (X1+.02, .15, 2.52), (X1+.17, -.1, 2.5), (X1+.16, -.6, 2.46), (X1+.13, -1.7, 2.5)], .036, 'mustard', 6, n=3)
poster(E, 'inet', .74, .4, lambda p: (p.text('INTERNET', .37, .13, .135, 'ink', wob=1.5), p.text("(don't pull)", .37, .29, .11, 'tomato', 'hand', wob=2)), base='#f1e3bf', ppm=300)
with E.at(X1-.2, 0, 3.55, ry=62): E.box(0, 0, 0, .05, .5, .04, 'wood2', .006); E.box(0, .36, .02, .76, .42, .025, 'wood', .006); E.quad(0, .57, .036, .74, .4, 'inet', dens=2)

# ---- white railings: they throw the long shadows
def railing(P, h=.62):
    for x, z in P: E.tube([(x, .05, z), (x, h, z)], .024, 'wallw', 5)
    for k, r in ((.38, .015), (.7, .015), (1, .027)): E.tube([(x, h*k, z) for x, z in P], r, 'wallw', 5)
IN = lambda i: (ARC[i][0]-ARC[i][2]*.06, ARC[i][1]-ARC[i][3]*.06)
railing([(x, Z1-.06) for x in np.linspace(-6.9, 3.1, 11)]); railing([(4.95, Z1-.06)]+[IN(i) for i in (0, 2, 4, 6, 8)]+[(X1-.06, 3.4), (X1-.06, 2.35)]); railing([(X1-.06, z) for z in np.linspace(-2.35, -5.6, 5)])
# the barrier, up since 1998, and the staff
with E.at(X1-.2, 0, -2.28):
    E.box(0, 0, 0, .3, .78, .26, 'tomato', .03); E.box(0, .78, 0, .34, .05, .3, 'wallw', .015); E.ball(0, .9, 0, .06, 'glow_tomato', 8, 5)
    with E.at(-.02, .6, .17, rx=-7):
        for k in range(8): E.box(0, -.35+k*.36, 0, .1, .36, .05, ('ringT', 'ringC')[k % 2], .006)
def gull(x, y, z, ry, k=1.25):
    with E.at(x, y, z, ry=ry, k=k):
        E.ball(0, .2, 0, .095, 'white', 9, 6, sz=1.75); E.tube([(0, .24, .1), (0, .33, .15)], .05, 'white', 7); E.ball(0, .36, .16, .062, 'white', 8, 5); E.lathe([(.022, .05), (.016, .11), (0, .135)], 'mustard', 6, 0, .35, .16, axis='z')
        for sx in (-1, 1): E.ball(sx*.062, .215, -.045, .07, 'steel', 7, 5, sy=.8, sz=2.3); E.tube([(sx*.03, .12, 0), (sx*.03, 0, .01)], .009, 'mustard', 3); E.ball(sx*.05, .375, .19, .012, 'ink', 5, 3)
gull(X1-.06, .63, -3.2, 60); gull(X1-.06, .63, -4.5, -80); gull(X1-.06, .63, 2.7, -120, 1.35); gull(-.1, 0, -5.35, 160); gull(3.1, .63, Z1-.06, 200)
# ------------------------------------------------------------------ garlands
garland((X0+.3, H-.13, Z0+.14), (-2.3, H-.13, Z0+.14), 9); garland((5.35, H-.13, Z0+.14), (X1-.05, H-.13, Z0+.14), 3, .03)
E.tube([(BX+.02, .7, 5.02), (BX+.02, 2.25, 5.02)], .036, 'varn', 6); garland((BX+.02, 2.2, 5.02), (BX+.14, 2.42, 2.1), 6, .22)

E.info.update(outlets=[[2.62, .5, Z0+.06], [-2.55, .45, Z0+.06], [BX+.09, .42, -1.85]], smoke=[[-2.55, UY+1.95, -7.85]])
# ------------------------------------------------------------------ light
def ref(p):      # what the puddles see: the sky on fire
    k = np.linspace(0, 1, p.H)[:, None]*np.ones((1, p.W)); p.a = p.a*0+np.array(rgb8('#5a3a8c'))/255.; p.tint(np.clip(k*2.2, 0, 1), '#e0567a', 1); p.tint(np.clip(k*2-.7, 0, 1), '#ff8a3c', 1); p.tint(np.clip((p.noise(.8)-.6)*4, 0, 1)*np.clip(1-abs(k-.4)*3, 0, 1), '#ffc27a', .8); p.disc(2.6, .9, .2, '#fff0c0', 1, .03)
E.card(-12, 17, -12, 42, 19, ref, 1.5, ry=45, rx=42)
E.world('#5f4cc8', .4); E.light('SUN', (0, 0, 0), 12.5, '#ff9a42', 1.0, to=[-v for v in SUN]); E.light('AREA', (-9, 15, 11), 300, '#8a6cf0', 8, to=(0, 0, 0))
for x, c in ((-6.35, '#ffb765'), (-5.1, '#7db4ff'), (-3.85, '#ffac4a')): E.light('SPOT', (x, 1.45, Z0+.2), 24, c, .3, to=(x, 0, Z0+2.6), spot=95)
E.light('SPOT', (DX, 1.9, Z0-.1), 210, '#ffd09a', .3, to=(DX+.2, 0, -4), spot=105); E.light('POINT', (DX, 2.35, Z0+.5), 14, '#7db4ff', .3); E.light('AREA', (-.5, 2.35, Z0+.55), 40, '#ffc068', 2.2, to=(-.5, .4, -5)); E.light('AREA', (-.5, 1.05, Z0-.2), 7, '#ffb050', 2.4, to=(-.5, .9, -5))
E.light('AREA', (3.0, UY+1.2, WHZ+.35), 40, '#ffb765', 3, to=(3, 1.5, -4)); E.light('POINT', (6.45, 1.3, Z0+1.1), 12, '#ffb765', .2); E.light('POINT', (5.62, 1.75, Z0+.35), 10, '#ffc583', .1)
for z in (-4.3, -2.8): E.light('SPOT', (BX+.62, 2.72, z), 24, '#ffd9a0', .08, to=(BX+.1, 1.5, z), spot=110)
E.light('POINT', (-7.88, 1.75, BZ+.12), 10, '#ffc068', .12); E.light('SPOT', (-7.05, .48, 5.5), 36, '#ffe0b0', .08, to=(-6.6, 0, 8), spot=80)
E.light('AREA', (3, .4, 18), 700, '#8a6cf0', 5, to=(0, -.6, 5))
E.exposure = .92; E.sat = 1.12; E.hot = (1, .8, .5)

import env_lib; pack0 = env_lib.pack
def pack_flat(uv, me, faces, dens, gap):
    """Smart projection tilts things a little, which wastes atlas and shears the signs. Give flat islands their true shape back, unroll the hull, then pack."""
    vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); st = np.cumsum([0]+[len(p['F'][i]) for p, i in faces]); par = list(range(len(faces))); key = {}
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for f in range(len(faces)):
        n = st[f+1]-st[f]
        for k in range(n):
            q = tuple(sorted((vi[l], *np.round(uv[l], 5)) for l in (st[f]+k, st[f]+(k+1) % n)))
            if q in key: par[find(f)] = find(key[q])
            else: key[q] = f
    isl = {}; uv = uv.copy()
    for f in range(len(faces)): isl.setdefault(find(f), []).append(f)
    for c, fs in enumerate(isl.values()):
        W = [faces[f][0]['V'][list(faces[f][0]['F'][faces[f][1]])] for f in fs]; N = [sum(np.cross(w[j]-w[0], w[j+1]-w[0]) for j in range(1, len(w)-1)) for w in W]; n = sum(N); n = n/(np.linalg.norm(n)+1e-12)
        if min(np.dot(a, n)/(np.linalg.norm(a)+1e-12) for a in N) < .9995:
            if faces[fs[0]][0]['mat'] == 'hull':
                for f in fs: uv[st[f]:st[f+1]] = np.array(faces[f][0]['uv'][faces[f][1]])*[L_, HH]+[c*50, 0]
            continue
        w = W[int(np.argmax([np.linalg.norm(a) for a in N]))]; e = w[1]-w[0]; t = e/(np.linalg.norm(e)+1e-12); b = np.cross(n, t)
        for f, w in zip(fs, W): uv[st[f]:st[f+1]] = np.stack([w@t+c*50, w@b], 1)
    return pack0(uv, me, faces, dens, gap)
env_lib.pack = pack_flat; bake0 = E.bake; E.bake = lambda spp, res: bake0(spp, res, q=82)      # a big ship in a small download
E.main()
