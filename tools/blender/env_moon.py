"""5. The moon. Hard white sun, black shadows, grey dust, gold foil. A base made of household goods, and an extension cable home."""
from env_props import *
ORANGE = '#f2611c'; SUN = (9.4, 6.0, 4.6)      # towards the sun
E = Env('moon', 14, 12, 11)
E.glow('glow_cream', '#ffb84d', 5, '#ffcf7a'); E.glow('glow_mustard', '#ffa52e', 5, '#ffbe5c'); E.glow('glow_mint', '#4dff7c', 3, '#7dff9c'); E.glow('glow_tomato', '#ff4a1c', 5, '#ff6a3a')
palette(E, 0, steel='#a4a5a7', dsteel='#4c4d50', chrome='#d4d5d7', rubber='#161617', ink='#1d1d1f', plum='#2c2d30', cream='#e9e9e7', white='#f2f2f1', mint='#e9e9e7', teal='#3a3c40', mustard='#f0a21c', tomato=ORANGE, card='#c8c8c6', card2='#9a9b9d', tape='#c4c6c9', ptape='#e39a1e', wood='#b4b5b7', wood2='#6c6d70', green='#3f9a3c', leaf='#5fc04a', soil='#2e2e30', pink='#ffffff', copper='#e08a2a')
X0, X1, Z0, Z1 = -10.0, 8.3, -9.2, 7.3; FX0, FX1, FZ0, FZ1 = -7.54, 7.54, -6.54, 6.54
E.info.update(crumb=[0, 0], door=[2.6, -6.25], sky='#030305', key='#ffffff', fill='#8d97ad', keyI=3.3, fillI=.42, ground='#3a3a3e', keyPos=list(SUN), look=[-.8, .3, -.8], dist=36)
g_ = os.path.join(ROOT, 'assets', 'font', '%s.woff2'); FONTS.update(crt=g_ % 'crt', marker=g_ % 'marker'); GREEN = '#6dff8e'
m = E.mat; m('reg', '#808081', .95, var=.2, grime=0, bump=.5); m('rock', '#7b7b7d', .95, var=.2, grime=0, bump=.35); m('rock2', '#5c5c5e', .95, var=.2, grime=0, bump=.35); m('cheese', '#f0a92a', .55, var=.08, grime=0, bump=.05); m('cheese2', '#a8650f', .7, var=.1, grime=0, bump=.05); m('foil', '#f0a01a', .34, .75, var=.16, grime=0, bump=.7); m('foilo', '#f06a14', .36, .7, var=.16, grime=0, bump=.7); m('foils', '#dfe1e4', .3, .8, var=.1, grime=0, bump=.6); m('solar', '#24409a', .35, 0, var=.05, grime=0, bump=0, coat=.2)
E.glass('glow_glass', '#cfe6ff', .22)
W, D = FX1-FX0, FZ1-FZ0; fx, fz = lambda x: x-FX0, lambda z: z-FZ0
nz_ = np.random.RandomState(4).rand(64, 64)
def vn(x, z, s=1.0):
    x, z = x/s+50, z/s+50; i, j = int(x), int(z); u, v = x-i, z-j; u, v = u*u*(3-2*u), v*v*(3-2*v); g = lambda a, b: nz_[a % 64, b % 64]
    return (g(i, j)*(1-u)+g(i+1, j)*u)*(1-v)+(g(i, j+1)*(1-u)+g(i+1, j+1)*u)*v

p = Paint('moon_floor', W, D, 105, '#828283', .95)
p.var(.05, 1.6); p.var(.04, .12); p.z += p.noise(.5)*1.2+p.noise(.06, 3)*.5; p.tint(np.clip(p.noise(1.8)-.55, 0, 1)*1.8, '#747476', .5); p.tint(np.clip(p.noise(1.3)-.6, 0, 1)*1.8, '#a4a4a4', .5)
yy, xx = np.mgrid[0:p.H, 0:p.W]/p.ppm; rn = random.Random(5); sx_, sz_ = SUN[0]/math.hypot(SUN[0], SUN[2]), SUN[2]/math.hypot(SUN[0], SUN[2])
for i in range(46):
    x, y = rn.uniform(0, W), rn.uniform(0, D); r = rn.choice([.1, .14, .2, .3, .5]); d = np.hypot(xx-x, yy-y)/r; k = min(1, r*3); p.z += np.where(d < 1, (d**2-1)*3.2*k, 0)+np.exp(-((d-1.08)/.16)**2)*1.7*k; p.tint(np.clip(1.15-d, 0, 1)*3, '#77777a', .3)
    p.tint(np.exp(-((d-1.1)/.16)**2), '#b4b4b4', .4); o_ = np.hypot(xx-x+sx_*r*.42, yy-y+sz_*r*.42)/r; e_ = np.clip((np.minimum(o_-.98, 1-d))*r*p.ppm*.6, 0, 1); p.tint(e_, '#101011', .5+.42*k)      # the sun is low and there is no air: shadows are black
gx, gz = np.abs((xx-fx(0)+.5) % 1-.5), np.abs((yy-fz(0)+.5) % 1-.5); ed_ = np.minimum(np.minimum(xx, W-xx), np.minimum(yy, D-yy)); ln = np.clip(ed_*3-.6, 0, 1)*np.clip(1-np.minimum(gx, gz)/.022, 0, 1)*np.clip((p.noise(.4)-.22)*4, 0, 1); p.tint(ln, '#565658', .7); p.z -= ln*1.2     # plots, drawn with a stick
for a, b, c, d_ in ((5.8, -5.6, 1.5, 6.4), (6.15, -5.5, 1.85, 6.45)):       # trolley tracks
    P = catmull([(fx(a), fz(b), 0), (fx(5.0), fz(-1), 0), (fx(2.6)+(a-5.8), fz(2.5), 0), (fx(c), fz(d_), 0)], 10); [p.line([tuple(P[i][:2]), tuple(P[i+1][:2])], .07, '#5a5a5c', .7, z=-1) for i in range(0, len(P)-1)]
pawtrail(p, [(fx(2.6), fz(-6)), (fx(2), fz(-3.4)), (fx(-1), fz(-2.4)), (fx(-4.6), fz(-3.6))], c='#4a4a4c', k=.85, s=.1); pawtrail(p, [(fx(2.8), fz(-6)), (fx(4), fz(-2)), (fx(.5), fz(3)), (fx(-3), fz(4.5)), (fx(-6.8), fz(3.6))], c='#4a4a4c', k=.8, s=.1)
p.text('HI MUM', fx(4.3), fz(4.6), .62, '#48484a', 'marker', wob=6, k=.85, z=-1)
m_ = np.clip(1-(ed_+(p.noise(.6)-.5)*.9)/.85, 0, 1); p.tint(m_, '#808081', .92); p.z = p.z*(1-m_*.6); E.mat('floor', img=p.save(), grime=0, bumpk=.9, bdist=.035)
with E.obj('floor'): E.ground(FX0, FZ0, FX1, FZ1, 0, 'floor', dens=1.05)
# ---- crater rim (the floor overlaps it a little, so there is no seam)
FX0, FX1, FZ0, FZ1 = -7.5, 7.5, -6.5, 6.5
def ht(x, z):
    lg = 1.12*min(1, max(0, (z+4.6)/1.0)); dx, dz = max(0, FX0-x-lg), max(0, FZ0-z); d = math.hypot(dx/(1-lg*.35), dz); h = 2.5*(1-math.exp(-(d/1.15)**1.8)) if d > 0 else 0      # lg: a ledge for the garden
    for a_, b_, r_ in ((2.6, -8.35, 2.7), (5.3, -7.95, 1.7)): h *= min(1, max(.04, (math.hypot(x-a_, z-b_)-r_*.72)/(r_*.5)))      # room for the base
    for a_, b_, r_ in ((-8.9, 3.4, .6), (-4.2, -8.2, .6), (-.7, -7.9, .6), (-9.2, -6.6, .6), (-8.8, 5.4, .45), (-9.3, 1.6, .5), (-2.4, -8.6, .45), (-5.2, -7.3, .4), (-1.9, -7.3, .35), (-7.9, -7.6, .5)): q_ = math.hypot(x-a_, z-b_)/r_; h += (-.55*(1-q_*q_) if q_ < 1 else 0)+.2*math.exp(-((q_-1.15)/.25)**2)
    fr = max(0, x-FX1, z-FZ1); n = vn(x, z, 1.1)*.7+vn(x, z, .5)*.42; k = min(1, d/.7); fade = min(1, max(0, (FZ1+.3-z)/2.2))*min(1, max(0, (FX1+.3-x)/2.2))*1.0
    return h*(.35+.65*fade)*(.72+.55*vn(x+9, z, 2.3))+n*k*.75-min(1, fr*1.5)*(.05+.18*vn(x, z, .8))
xs = sorted({*np.linspace(X0, FX0, 12), *np.linspace(FX0, FX1, 48), *np.linspace(FX1, X1, 3)}); zs = sorted({*np.linspace(Z0, FZ0, 12), *np.linspace(FZ0, FZ1, 42), *np.linspace(FZ1, Z1, 3)})
V = []; F = []; ix = {}
def vert(i, j):
    if (i, j) not in ix:
        x, z = xs[i], zs[j]; y = ht(x, z); on = (abs(x-FX0) < 1e-6 or abs(x-FX1) < 1e-6 or abs(z-FZ0) < 1e-6 or abs(z-FZ1) < 1e-6) and FX0-1e-6 <= x <= FX1+1e-6 and FZ0-1e-6 <= z <= FZ1+1e-6
        jx = 0 if on else (vn(x*3, z*3, .7)-.5)*.22; ix[i, j] = len(V); V.append((x+jx, -.012 if on else y+.05*min(1, max(0, FX0-x)/.3), z+jx))
    return ix[i, j]
for j in range(len(zs)-1):
    for i in range(len(xs)-1):
        cx, cz = (xs[i]+xs[i+1])/2, (zs[j]+zs[j+1])/2
        if FX0 < cx < FX1 and FZ0 < cz < FZ1: continue
        F.append((vert(i, j+1), vert(i+1, j+1), vert(i+1, j), vert(i, j)))
E.add(V, F, 'reg', angle=58)
# ---- underside: thin crust, then what everybody suspected
per = [(i, len(zs)-1) for i in range(len(xs))]+[(len(xs)-1, j) for j in range(len(zs)-2, -1, -1)]+[(i, 0) for i in range(len(xs)-2, -1, -1)]+[(0, j) for j in range(1, len(zs)-1)]
top = [np.array(V[vert(*q)]) for q in per]; N = len(top); C = np.array([(X0+X1)/2, 0, (Z0+Z1)/2])
def loop(y, k, amp, sd): return [np.array([C[0]+(t[0]-C[0])*(k+amp*(vn(t[0]+sd, t[2]-sd, .9)-.5)), y+.35*(vn(t[0]*1.3+sd, t[2]*1.3, .8)-.5), C[2]+(t[2]-C[2])*(k+amp*(vn(t[0]+sd, t[2]-sd, .9)-.5))]) for t in top]
def band(A, B, mt, ang=70): vv = A+B; E.add(vv, [(i, N+i, N+(i+1) % N, (i+1) % N) for i in range(N)], mt, angle=ang)
l1 = loop(-.42, 1.0, .03, 3); l2 = loop(-1.25, .985, .02, 8); l3 = loop(-1.75, .93, .1, 5); l4 = loop(-2.7, .74, .22, 1); l5 = loop(-3.5, .42, .3, 7)
band(top, l1, 'reg'); band(l1, l2, 'cheese'); band(l2, l3, 'rock2', 40); band(l3, l4, 'rock', 40); band(l4, l5, 'rock2', 40)
rn = random.Random(9)
for i in range(34):
    r = rn.uniform(.09, .24); y = rn.uniform(-1.02, -.66)
    if i % 2: x = rn.uniform(X0+.5, X1-.5); q = min(range(N), key=lambda k: abs(l1[k][0]-x)+abs(l1[k][2]-Z1)); zz = (l1[q][2]+l2[q][2])/2; E.ball(x, y, zz-.02, r, 'cheese2', 11, 7, sz=.22)
    else:
        z = rn.uniform(Z0+.5, Z1-.5); q = min(range(N), key=lambda k: abs(l1[k][2]-z)+abs(l1[k][0]-X1)); xx_ = (l1[q][0]+l2[q][0])/2
        with E.at(xx_-.02, y, z, ry=90): E.ball(0, 0, 0, r, 'cheese2', 11, 7, sz=.22)
with E.at(2.2, -.78, 7.28, rz=8): E.box(0, 0, 0, .5, .03, .12, 'card', .01); E.box(-.0, .03, .05, .1, .08, .06, 'steel', .01)                                # mousetrap
def boulder(x, z, r, mt='rock', y=None, sd=0): E.ball(x, (ht(x, z) if y is None else y)+r*.25, z, r, mt, 9, 6, sy=.75, wob=lambda a, h: 1+.16*math.sin(2*a+sd)+.12*math.sin(3*a+h*5/r*.3+sd*2))
for i, (x, z, r) in enumerate(((-9.0, 5.9, .55), (-8.3, 6.6, .34), (-9.5, 1.0, .4), (-8.6, .7, .3), (-5.6, -8.6, .6), (-.2, -8.7, .5), (7.4, -8.4, .6), (7.9, -7.3, .36), (-7.95, -4.4, .25), (7.95, 6.4, .3), (7.6, 6.95, .18), (-9.0, .2, .3), (-7.95, -.45, .16), (-4.9, -7.2, .2), (-7.3, -8.7, .4), (-3.0, -6.95, .15), (-9.5, 3.2, .35), (-6.4, 6.95, .25), (5.8, -7.0, .28), (-.9, -7.1, .22), (7.85, 2.6, .34), (7.9, -2.4, .27), (7.8, 3.15, .15))): boulder(x, z, r, ('rock', 'reg', 'rock2')[i % 3], sd=i)

# ---- the base: a dome of whatever was in the cupboard
import itertools
ph = (1+5**.5)/2; ico = [np.array(v)/math.hypot(1, ph) for v in [(0, a, b*ph) for a in (-1, 1) for b in (-1, 1)]+[(a, b*ph, 0) for a in (-1, 1) for b in (-1, 1)]+[(b*ph, 0, a) for a in (-1, 1) for b in (-1, 1)]]
tri = [t for t in itertools.combinations(range(12), 3) if all(np.linalg.norm(ico[a]-ico[b]) < 1.1 for a, b in itertools.combinations(t, 2))]
R_ = 2.1
with E.at(2.6, .4, -8.55, ry=9):
    rn = random.Random(21); done = set()
    for t in tri:
        a, b, c = (ico[i] for i in t); q = [(a+b)/2, (b+c)/2, (c+a)/2]; q = [v/np.linalg.norm(v) for v in q]
        for s_ in ((a, q[0], q[2]), (q[0], b, q[1]), (q[2], q[1], c), tuple(q)):
            cc = sum(s_)/3
            if cc[1] < -.25: continue
            vs = [cc*R_+(v-cc)*R_*.94 for v in s_]; vi = [v*.955 for v in vs]; mt = rn.choice(['foil', 'foil', 'foil', 'foilo', 'foilo', 'foils', 'cream', 'foil', 'foil', 'glow_cream'])
            E.add(vs+vi, [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], mt, auto=True, angle=20)
            for u, v in ((0, 1), (1, 2), (2, 0)):
                k = tuple(sorted((tuple(np.round(s_[u], 2)), tuple(np.round(s_[v], 2)))))
                if k not in done: done.add(k); E.tube([s_[u]*R_*.99, s_[v]*R_*.99], .035, 'tape', 5)
    # hatch = washing machine door
    with E.at(0, -.38, 1.65):
        E.cyl(0, .78, 0, .78, .55, 'cream', 20, axis='z', b=.05); E.tube([(.62*math.cos(a), .78+.62*math.sin(a), .56) for a in np.linspace(0, 6.283, 23)[:-1]], .085, 'steel', 7, closed=True); E.cyl(0, .78, .5, .56, .06, 'glow_mustard', 20, axis='z', b=0)
        with E.at(-.62, .78, .6, ry=-68): E.tube([(.6+.56*math.cos(a), .56*math.sin(a), 0) for a in np.linspace(0, 6.283, 21)[:-1]], .07, 'chrome', 7, closed=True); E.cyl(.6, 0, -.02, .5, .03, 'glass', 18, axis='z', b=0); E.box(1.17, -.12, 0, .06, .24, .1, 'cream', .02)
        poster(E, 'wipe', .7, .22, lambda p: p.text('WIPE PAWS', .35, .11, .11, '#1d1d1f', 'marker', wob=3), base='#f2f2f1', ppm=260); E.box(0, 1.66, .3, .76, .28, .04, 'wood', .012); E.quad(0, 1.8, .323, .7, .22, 'wipe', dens=2)
    E.box(0, -.36, 2.35, .95, .05, .5, 'tomato', .02); [E.box(-.38+k*.19, -.312, 2.35, .06, .006, .48, 'white', .001) for k in range(5)]
    E.tube([(.3, R_-.05, 0), (.3, R_+.75, 0)], .025, 'steel', 5); 
    with E.at(.3, R_+.8, 0, rx=40, ry=0, rz=-25): E.lathe([(0, 0), (.25, .05), (.48, .2), (.46, .21), (.24, .08), (0, .03)], 'steel', 16, angle=80); E.tube([(0, .02, 0), (0, .34, 0)], .014, 'steel', 4); E.ball(0, .36, 0, .045, 'glow_tomato', 8, 5)       # wok dish
    with E.at(-.7, R_-.38, .3): E.lathe([(.09, 0), (.09, .45), (.15, .48), (.02, .62), (0, .62)], 'copper', 10)
# side pod: a water tank with a porthole
with E.at(5.25, .55, -7.95, ry=14): E.cyl(-.9, .5, 0, .72, 1.75, 'foilo', 18, axis='x', b=.16); [E.tube([(x, .5+.735*math.cos(a), .735*math.sin(a)) for a in np.linspace(0, 6.283, 19)[:-1]], .035, 'white', 5, closed=True) for x in (-.4, .35)]; E.cyl(0, .52, .69, .2, .06, 'steel', 14, axis='z'); E.cyl(0, .52, .74, .15, .02, 'glow_cream', 14, axis='z', b=0)
poster(E, 'air', .8, .3, lambda p: p.text('AIR: SOME', .4, .15, .17, GREEN, 'crt'), base='#0c1410', ppm=260)
with E.at(5.25, .5, -7.2, ry=14): E.quad(.0, -.05, .04, .8, .3, 'air', dens=1.8); E.box(0, -.22, 0, .86, .36, .06, 'wood', .012)
# the lander: foil below, washing powder drum above
LX, LZ = -5.75, -7.75; LY = ht(LX, LZ)
with E.at(LX, LY+.25, LZ, rz=4, ry=20):
    o8 = lambda r, y: [(r*math.cos(a), y, r*math.sin(a)) for a in np.linspace(0, 2*math.pi, 9)[:-1]+math.pi/8]
    E.add(o8(.86, .35)+o8(.98, .5)+o8(.98, 1.02)+o8(.8, 1.16), [tuple(range(24, 32))]+[(r*8+i, r*8+(i+1) % 8, (r+1)*8+(i+1) % 8, (r+1)*8+i) for r in range(3) for i in range(8)], 'foil', auto=True, angle=20); E.lathe([(.2, .4), (.42, .02), (.36, .02), (.16, .36)], 'dsteel', 14)
    for k in range(4):
        with E.at(ry=k*90+45): E.tube([(.9, .95, 0), (1.5, -.05, 0)], .05, 'foilo', 6); E.tube([(.92, .45, .25), (1.38, .15, 0)], .028, 'steel', 5); E.tube([(.92, .45, -.25), (1.38, .15, 0)], .028, 'steel', 5); E.cyl(1.54, -.16, 0, .24, .07, 'foil', 12, r2=.18)
    E.cyl(0, 1.16, 0, .6, 1.35, 'white', 16, r2=.56, b=.04); E.lathe([(.57, 2.5), (.44, 3.0), (.22, 3.4), (0, 3.56)], 'tomato', 16, angle=70); E.lathe([(.612, 1.3), (.61, 1.42)], 'ink', 16); E.lathe([(.575, 2.28), (.573, 2.4)], 'ink', 16); E.tube([(0, 3.5, 0), (0, 4.0, 0)], .016, 'steel', 4); E.ball(0, 4.02, 0, .05, 'glow_tomato', 7, 4)
    with E.at(ry=25): E.cyl(0, 2.0, .53, .25, .07, 'steel', 16, axis='z'); E.cyl(0, 2.0, .59, .19, .02, 'glow_cream', 16, axis='z', b=0)
    for k in range(6): E.box(0, -.0+k*.19, 1.02-.0*k, .44, .035, .05, 'steel', .008)
    for sx in (-1, 1): E.box(sx*.22, -.05, 1.02, .035, 1.15, .035, 'steel', .008)
    poster(E, 'home', .8, .36, lambda p: p.text('HOME-ISH', .4, .18, .15, '#1d1d1f', 'marker', wob=4), base='#f0a21c', ppm=260)
    with E.at(ry=25): pin(E, 'home', 0, 1.62, .8, .36, z=.615, rz=-4, curl=0)
# foil solar panels
for i, (x, z) in enumerate(((-3.3, -7.55), (-1.75, -7.75))):
    with E.at(x, ht(x, z)-.1, z, ry=12-i*8):
        E.tube([(0, 0, 0), (0, .95, 0)], .04, 'steel', 6)
        with E.at(0, 1.05, 0, rx=32, rz=i*4): E.box(0, -.5, -.03, 1.35, 1.0, .06, 'wood', .015); [E.box(-.42+a*.42, -.42+b*.44, .035, .39, .4, .02, 'solar', .006) for a in range(3) for b in range(2)]
# flag: a tea towel on a mop
def flagp(p): [p.rect(0, i*.15, 1.1, .075, ORANGE, 1) for i in range(5)]; p.disc(.55, .36, .25, '#ffffff'); p.disc(.55, .39, .13, '#1d1d1f'); [p.disc(.55+sx*.1, .28, .05, '#1d1d1f') for sx in (-1, 1)]; p.disc(.5, .38, .025, '#ffffff'); p.disc(.6, .38, .025, '#ffffff')
poster(E, 'flag', 1.1, .72, flagp, base='#f2f2f1', ppm=240)
with E.at(-8.3, ht(-8.3, -5.9)-.1, -5.9): E.tube([(0, 0, 0), (0, 2.1, 0)], .03, 'wood', 6); E.ball(0, 2.12, 0, .07, 'mustard', 8, 5)
with E.at(-8.27, ht(-8.3, -5.9)+1.98, -5.9, ry=40): E.quad(.55, -.36, 0, 1.1, .72, 'flag', n=(8, 4), dens=1.7, fn=lambda u, v: (0, .05*math.sin(u*5), .1*math.sin(u*7)*u))
# left rim: allotment under fish bowls
for i, (z, c) in enumerate(((-3.3, 'white'), (-2.2, 'tomato'), (-1.1, 'white'))):
    x = -7.95; y = .1
    with E.at(x, y, z): 
        E.cyl(0, 0, 0, .36, .26, c, 16, r2=.42); E.cyl(0, .255, 0, .37, .02, 'soil', 16, b=0); [E.tube([(.13*math.cos(k*2), .27, .13*math.sin(k*2)), (.17*math.cos(k*2), .5+.1*(k % 2), .17*math.sin(k*2))], .012, 'green', 4) for k in range(4)]; [E.ball(.17*math.cos(k*2), .55+.1*(k % 2), .17*math.sin(k*2), .075, 'leaf', 7, 4) for k in range(4)]; [E.ball(.17*math.cos(k*2+1), .5, .17*math.sin(k*2+1), .05, 'tomato', 6, 4) for k in range(3) if i != 1]
        E.lathe([(.43*math.cos(a), .27+.55*math.sin(a)) for a in np.linspace(0, math.pi/2, 7)], 'glow_glass', 16, angle=80); E.tube([(.43*math.cos(a), .27, .43*math.sin(a)) for a in np.linspace(0, 6.283, 17)[:-1]], .018, 'chrome', 4, closed=True)
        E.ball(0, .8, 0, .04, 'chrome', 6, 4)
# deck chair, telly, barbecue: garden side
with E.at(-8.05, .12, 1.0, ry=75):
    for sx in (-1, 1): E.tube([(sx*.33, 0, .5), (sx*.33, .95, -.45)], .025, 'wood', 5); E.tube([(sx*.33, 0, -.35), (sx*.33, .5, .45)], .025, 'wood', 5)
    for k in range(5): E.quad(-.24+k*.12, 0, 0, .12, 1.0, ('tomato', 'cream')[k % 2], n=(1, 5), fn=lambda u, v: (0, .5+v*.4-.05-(v-.5)*1.0-.18*math.sin(v*3.14)+(v-.5)*.15, .42-v*.85), dens=1)
with E.at(-8.0, .1, 2.35, ry=80): crate(E, .6, .34, .45); E.box(0, .36, 0, .6, .46, .42, 'white', .05); E.box(-.06, .42, .21, .4, .32, .015, 'glow_mint', .02); [E.cyl(.22, .7-k*.12, .21, .028, .02, 'mustard', 8, axis='z') for k in range(2)]; E.tube([(0, .82, 0), (-.2, 1.2, 0)], .01, 'steel', 4); E.tube([(0, .82, 0), (.18, 1.15, .05)], .01, 'steel', 4)
with E.at(-8.1, .1, 3.6): E.lathe([(0, .5), (.25, .55), (.33, .75), (.3, .75), (.2, .62), (0, .6)], 'tomato', 14); E.cyl(0, .67, 0, .28, .02, 'glow_tomato', 14, b=0); [E.box(0, .75, -.22+k*.11, .58, .015, .02, 'steel', .003) for k in range(5)]; [E.tube([(.12*math.cos(a), .55, .12*math.sin(a)), (.3*math.cos(a), 0, .3*math.sin(a))], .018, 'steel', 5) for a in (.5, 2.6, 4.7)]; E.tube([(-.2, .79, .02), (.22, .79, .02)], .045, 'wood2', 7)
# moon buggy (trolley)
with E.at(7.0, .0, -6.95, ry=-20):
    for y in (.42, .62, .82): E.tube([(-.42, y, -.27), (.42, y+.06, -.27), (.42, y+.06, .27), (-.42, y, .27)], .014, 'chrome', 4, closed=True)
    for k in range(6): x = -.42+k*.168; [E.tube([(x, .42, sz*.27), (x, .84, sz*.27)], .009, 'chrome', 4) for sz in (-1, 1)]
    E.box(0, .4, 0, .84, .03, .54, 'steel', .008); E.tube([(-.42, .82, -.27), (-.62, 1.0, -.27), (-.62, 1.0, .27), (-.42, .82, .27)], .022, 'tomato', 5); [E.cyl(sx*.33, .18, sz*.3-.05, .18, .1, 'rubber', 12, axis='z') for sx in (-1, 1) for sz in (-1, 1)]; [E.cyl(sx*.33, .18, sz*.3+.03*sz-.03, .08, .06, 'mustard', 10, axis='z') for sx in (-1, 1) for sz in (-1, 1)]
    with E.at(.05, .45, 0): boulder(0, 0, .26, 'cheese', y=.05); boulder(-.2, .1, .18, 'rock', y=.1, sd=3)
# washing line on the moon
a, b = (-9.0, ht(-9.0, -3.8)+1.05, -3.8), (-9.1, ht(-9.1, -.2)+1.0, -.2)
for q in (a, b): E.tube([(q[0], q[1]-1.3, q[2]), (q[0], q[1]+.05, q[2])], .025, 'wood', 5)
E.tube([a, ((a[0]+b[0])/2, (a[1]+b[1])/2-.15, (a[2]+b[2])/2), b], .01, 'cream', 4, n=5)
for i, t in enumerate((.18, .36, .56, .76)):
    q = [a[k]+(b[k]-a[k])*t for k in range(3)]
    with E.at(q[0], q[1]-.15*4*t*(1-t), q[2], ry=80): sock(E, ('tomato', 'white', 'mustard', 'white')[i], 1.35)
# cardboard stars on sticks, and a cow
star = [(math.cos(math.pi/2+k*math.pi/5)*(1 if k % 2 == 0 else .45), math.sin(math.pi/2+k*math.pi/5)*(1 if k % 2 == 0 else .45)) for k in range(10)]
for i, (x, z, h, s_, g) in enumerate(((-9.3, 4.4, 1.7, .26, 1), (-9.4, -5.0, 1.5, .24, 1), (-8.3, -8.6, 1.7, .26, 1), (.6, -8.95, 2.4, .2, 0), (7.6, -8.8, 2.2, .28, 1))):
    y = ht(x, z)-.15; E.tube([(x, y, z), (x+.05, y+h, z)], .016, 'wood', 4)
    with E.at(x+.05, y+h+s_*.5, z, ry=45, rz=(i*29) % 40-20, k=s_): 
        E.prism([(a_*1.15, b_*1.15) for a_, b_ in star], .12, 'foil', z=-.08)
with E.at(-.75, ht(-.75, -8.4)-.1, -8.4, ry=30):
    E.tube([(.1*math.cos(k*.9), .1+k*.045, .1*math.sin(k*.9)) for k in range(22)], .02, 'steel', 5)
    with E.at(0, 1.3, 0, rz=14): 
        E.prism([(-.42, -.1), (-.4, -.38), (-.31, -.38), (-.28, -.12), (.16, -.12), (.2, -.38), (.29, -.38), (.32, -.05), (.4, .1), (.62, .06), (.68, .18), (.52, .32), (.36, .3), (.2, .24), (-.4, .24), (-.5, .05), (-.56, .06), (-.46, .24), (-.42, .1)], .05, 'cream', z=-.02)
        for x, y, r in ((-.2, .08, .1), (.08, .1, .08), (.42, .2, .05)): E.cyl(x, y, .025, r, .012, 'ink', 10, axis='z', b=0)
        E.box(-.05, -.18, .01, .14, .07, .04, 'pink', .015)
# floodlight on a tripod: the only other light for 384 000 km
with E.at(-8.75, ht(-8.75, 5.0)-.1, 4.75, ry=70):
    for k in range(3): E.tube([(0, 1.5, 0), (.4*math.cos(k*2.1), 0, .4*math.sin(k*2.1))], .022, 'steel', 5)
    with E.at(0, 1.62, 0, rx=25): E.box(0, -.18, -.06, .62, .36, .14, 'ink', .03); [E.cyl(sx*.15, 0, .07, .11, .03, 'glow_cream', 12, axis='z', b=0) for sx in (-1, 1)]
# signpost
poster(E, 'far', 1.0, .26, lambda p: p.text('EARTH: very far', .5, .13, .155, GREEN, 'crt'), base='#0c1410', ppm=240); poster(E, 'near', .8, .24, lambda p: p.text('BINS: 2 m', .4, .12, .155, GREEN, 'crt'), base='#0c1410', ppm=240)
with E.at(-7.75, .05, 5.2, ry=55): E.tube([(0, 0, 0), (0, 1.5, 0)], .035, 'wood', 6); E.box(.12, 1.12, .04, 1.05, .3, .04, 'wood2', .012); E.quad(.12, 1.27, .063, 1.0, .26, 'far', dens=1.8); E.box(-.06, .74, .04, .85, .28, .04, 'wood2', .012); E.quad(-.06, .88, .063, .8, .24, 'near', dens=1.8)
with E.at(-7.9, .0, 6.0, ry=80): bin_(E, 'tomato', 15, w=.56, h=.85)
# front lip, low
with E.at(5.9, -.02, 6.85, ry=20): coil(E, .2, 3, .024, 'mustard')
with E.at(-1.5, .0, 6.9, ry=30): crate(E, .5, .24, .36, 'wood2', 2); boulder(0, 0, .16, 'cheese', y=.12)
# ---- Earth: the globe turns, its night side stays where the sun isn't
def earth(p):
    a = lambda c, k: fbm(p.H*k, p.W, c*p.ppm, p.seed+int(c*100), 5)[::k]; yy = np.linspace(0, 1, p.H)[:, None]*np.ones((1, p.W)); p.tint(np.clip(p.noise(.5)-.4, 0, 1)*1.6, '#0b3fb0', .7)
    land = np.clip((p.noise(.55, 5)-.66)*12, 0, 1); p.tint(land, '#3f8a66', .9); p.tint(land*np.clip((p.noise(.25)-.6)*5, 0, 1), '#a9a06a', .6); p.tint(np.clip((np.abs(yy-.5)-.41+(p.noise(.2)-.5)*.05)*40, 0, 1), '#ffffff', 1)
    p.tint(np.clip((a(.55, 3)-.52)*5, 0, 1), '#ffffff', .95); p.tint(np.clip((a(.22, 2)-.7)*5, 0, 1), '#ffffff', .8); x = np.linspace(0, 1, p.W); f = np.clip(x*10, 0, 1); p.a = p.a*f[None, :, None]+p.a[:, ::-1]*(1-f)[None, :, None]
poster(E, 'earthm', 3.6, 1.8, earth, base='#1a63e0', ppm=200); nt = E.mats['earthm'].node_tree; bs = nt.nodes['Principled BSDF']; l_ = bs.inputs['Base Color'].links[0]; nt.links.new(l_.from_socket, bs.inputs['Emission Color']); nt.links.remove(bs.inputs['Base Color'].links[0]); bs.inputs['Base Color'].default_value = (0, 0, 0, 1); bs.inputs['Specular IOR Level'].default_value = 0; bs.inputs['Coat Weight'].links and nt.links.remove(bs.inputs['Coat Weight'].links[0]); bs.inputs['Emission Strength'].default_value = 1.0
EC = (-3.4, .5, -13.4); ER = 2.15; nu, nv = 32, 18; V = []; F = []; UV = []; E.keep = True
for j in range(nv+1):
    for i in range(nu+1): a, b = 2*math.pi*i/nu, math.pi*j/nv; V.append((ER*math.sin(b)*math.cos(a), -ER*math.cos(b), -ER*math.sin(b)*math.sin(a)))
for j in range(nv):
    for i in range(nu): q = [j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i]; F.append(q); UV.append([(k % (nu+1)/nu, k//(nu+1)/nv) for k in q])
with E.at(*EC, rz=-18):
    with E.obj('spinY_earth'): E.add(V, F, 'earthm', uv=UV, angle=89, dens=.62)
unit = lambda v: np.array(v, float)/np.linalg.norm(v); DAY = unit((1, .3, -.72)); CAM = unit((1, .9, 1)); s1 = unit(np.cross(DAY, (0, 1, 0))); s2 = np.cross(s1, DAY)
def shell(ax, r, th0, th1, mat, inside=False, n=32):      # piece of a sphere round `ax`, from th0 to th1 degrees away from it
    T_ = np.radians(np.linspace(th0, th1, max(1, round((th1-th0)/9))+1)); V = [r*(math.cos(t)*ax+math.sin(t)*(math.cos(a)*s1+math.sin(a)*s2)) for t in T_ for a in np.linspace(0, 2*math.pi, n+1)[:-1]]; F = [(k*n+i, (k+1)*n+i, (k+1)*n+(i+1) % n, k*n+(i+1) % n) for k in range(len(T_)-1) for i in range(n)]
    a, b, c = (V[k] for k in F[-1][:3])
    if (np.dot(np.cross(b-a, c-a), a) < 0) != inside: F = [f[::-1] for f in F]
    E.add(V, F, mat, angle=89)
with E.at(*EC):
    for i, al in enumerate((.12, .27, .43, .58, .71, .82, .9, .95, .975)):      # dusk in nine steps, then night
        E.glass('glow_glassnight%d' % i, '#01030a', al); shell(-DAY, ER*1.013, .5 if i == 8 else 100-3*i, 103-3*i, 'glow_glassnight%d' % i)
    if 'bake' in sys.argv: E.glow('glow_air', '#6fb2ff', 0, '#7ab8ff'); shell(DAY, ER*1.045, .5, 94, 'glow_air', inside=True)      # a rim of air (inside out, so only the rim shows)
    E.glow('glow_city', '#ffc45e', 1.5, '#ffc861'); rn = random.Random(12)
    with E.obj('glow_cities'):      # night-side lights, for everybody who is up late talking to a toaster
        cl = []
        while len(cl) < 13:
            q = unit([rn.gauss(0, 1) for _ in range(3)])
            if -.92 < np.dot(q, DAY) < -.24 and np.dot(q, CAM) > -.1 and all(np.dot(q, c) < .965 for c in cl): cl.append(q)
        for c in cl:
            for k in range(rn.randint(5, 11)):
                q = unit(c+np.array([rn.gauss(0, .075) for _ in range(3)])); t = unit(np.cross(q, (.3, 1, .2))); b = np.cross(q, t); r = rn.choice([.022, .03, .045]) if k else .075
                if np.dot(q, DAY) < -.2: E.add([q*ER*1.022+r*(math.cos(a)*t+math.sin(a)*b) for a in np.linspace(0, 2*math.pi, 7)[:-1]], [(0, 1, 2, 3, 4, 5)] if np.dot(np.cross(t, b), q) > 0 else [(5, 4, 3, 2, 1, 0)], 'glow_city')
E.keep = False
wy = ht(-8.6, -7.2); E.tube([(-7.42, .3, -5.15), (-7.8, .75, -5.7), (-8.6, wy+.1, -7.2), (-9.2, 2.4, -9.2), (-8.0, 1.7, -10.9), (-6.5, 1.1, -12.3), (-5.3, .9, -13.0)], .05, 'tomato', 6, n=7)
with E.at(-7.7, .0, -5.05, ry=62): E.box(0, 0, 0, .62, .62, .26, 'wood', .02); E.box(0, .1, .13, .54, .44, .02, 'cream', .01)
with E.at(-7.7, .33, -5.05, ry=62):
    with E.at(z=.14): outlet(E, 2)
with E.at(4.5, .32, -6.62, ry=0): E.box(0, -.32, -.12, .5, .56, .2, 'steel', .03); outlet(E, 2)

s62 = (math.sin(math.radians(62))*.2, math.cos(math.radians(62))*.2)
E.info.update(outlets=[[-7.7+s62[0], .33, -5.05+s62[1]], [4.5, .32, -6.56]], smoke=[[2.0, 2.8, -8.15], [-8.1, .8, 3.6]])
E.world('#9fb0d0', .035); E.light('SUN', (0, 0, 0), 9.5, '#ffffff', .35, to=[-v for v in SUN])
E.light('SPOT', (2.95, 1.0, -6.05), 160, '#ffa23c', .3, to=(3.1, 0, -3.6), spot=110); E.light('POINT', (-7.5, .7, 2.5), 10, '#4dff7c', .2); E.light('POINT', (-8.0, 1.1, 3.6), 14, '#ff5a1e', .15)
E.exposure = .9; E.sat = 1.1; E.hot = (1, .98, .95)
E.main()
