"""5. The moon. A crater, a base made of household goods, and an extension cable home."""
from env_props import *
E = Env('moon', 14, 12, 11); palette(E, .1)
X0, X1, Z0, Z1 = -10.0, 8.3, -9.2, 7.3; FX0, FX1, FZ0, FZ1 = -7.5, 7.5, -6.5, 6.5
E.info.update(crumb=[0, 0], door=[2.6, -6.25], sky='#0d1b26', key='#fff0d2', fill='#6f8fb0', look=[-.8, .3, -.8], dist=36)
m = E.mat; m('reg', '#b3a9ad', .95, var=.34, grime=0, bump=.5); m('rock', '#8a838f', .95, var=.2, grime=0, bump=.35); m('rock2', '#6e6677', .95, var=.2, grime=0, bump=.35); m('cheese', '#eeb243', .55, var=.08, grime=0, bump=.05); m('cheese2', '#c5802a', .7, var=.1, grime=0, bump=.05); m('foil', '#e0b24e', .3, .85, var=.12, grime=0, bump=.5); m('foils', '#cfd6d8', .25, .9, var=.1, grime=0, bump=.5)
CL = ['tomato', 'mustard', 'mint', 'pink', 'cream', 'teal']; W, D = FX1-FX0, FZ1-FZ0; fx, fz = lambda x: x-FX0, lambda z: z-FZ0
nz_ = np.random.RandomState(4).rand(64, 64)
def vn(x, z, s=1.0):
    x, z = x/s+50, z/s+50; i, j = int(x), int(z); u, v = x-i, z-j; u, v = u*u*(3-2*u), v*v*(3-2*v); g = lambda a, b: nz_[a % 64, b % 64]
    return (g(i, j)*(1-u)+g(i+1, j)*u)*(1-v)+(g(i, j+1)*(1-u)+g(i+1, j+1)*u)*v

p = Paint('moon_floor', W, D, 105, '#b0aab2', .95)
p.var(.12, 1.6); p.var(.08, .12); p.z += p.noise(.5)*1.6+p.noise(.06, 3)*.6; p.tint(np.clip(p.noise(1.8)-.55, 0, 1)*1.8, '#8f8898', .55); p.tint(np.clip(p.noise(1.3)-.6, 0, 1)*1.8, '#cfc6bd', .55)
yy, xx = np.mgrid[0:p.H, 0:p.W]/p.ppm; rn = random.Random(5)
for i in range(46):
    x, y = rn.uniform(0, W), rn.uniform(0, D); r = rn.choice([.1, .14, .2, .3, .55]); d = np.hypot(xx-x, yy-y)/r; p.z += np.where(d < 1, (d**2-1)*3.2*min(1, r*3), 0)+np.exp(-((d-1.08)/.16)**2)*1.7*min(1, r*3); p.tint(np.clip(1.15-d, 0, 1)*3, '#7d7687', .3); p.tint(np.exp(-((d-1.1)/.18)**2), '#d5cdc8', .3)
gx, gz = np.abs((xx-fx(0)+.5) % 1-.5), np.abs((yy-fz(0)+.5) % 1-.5); ed_ = np.minimum(np.minimum(xx, W-xx), np.minimum(yy, D-yy)); ln = np.clip(ed_*3-.6, 0, 1)*np.clip(1-np.minimum(gx, gz)/.022, 0, 1)*np.clip((p.noise(.4)-.22)*4, 0, 1); p.tint(ln, '#5f586a', .62); p.z -= ln*1.2     # plots, drawn with a stick
for a, b, c, d_ in ((5.8, -5.6, 1.5, 6.4), (6.15, -5.5, 1.85, 6.45)):       # trolley tracks
    P = catmull([(fx(a), fz(b), 0), (fx(5.0), fz(-1), 0), (fx(2.6)+(a-5.8), fz(2.5), 0), (fx(c), fz(d_), 0)], 10); [p.line([tuple(P[i][:2]), tuple(P[i+1][:2])], .07, '#6d6577', .55, z=-1) for i in range(0, len(P)-1)]
pawtrail(p, [(fx(2.6), fz(-6)), (fx(2), fz(-3.4)), (fx(-1), fz(-2.4)), (fx(-4.6), fz(-3.6))], c='#5f586a', k=.75, s=.1); pawtrail(p, [(fx(2.8), fz(-6)), (fx(4), fz(-2)), (fx(.5), fz(3)), (fx(-3), fz(4.5)), (fx(-6.8), fz(3.6))], c='#5f586a', k=.7, s=.1)
p.text('HI MUM', fx(4.3), fz(4.6), .62, '#5f586a', 'hand', wob=6, k=.75, z=-1)
m_ = np.clip(1-(ed_+(p.noise(.6)-.5)*.9)/.85, 0, 1); p.tint(m_, '#b3a9ad', .92); p.z = p.z*(1-m_*.6); E.mat('floor', img=p.save(), grime=0, bumpk=.9, bdist=.03)
with E.obj('floor'): E.ground(FX0, FZ0, FX1, FZ1, 0, 'floor', dens=1.05)
# ---- crater rim
def ht(x, z):
    dx, dz = max(0, FX0-x), max(0, FZ0-z); d = math.hypot(dx, dz); h = 2.5*(1-math.exp(-(d/1.15)**1.8)) if d > 0 else 0
    for a_, b_, r_ in ((2.6, -8.35, 2.7), (5.3, -7.95, 1.7)): h *= min(1, max(.04, (math.hypot(x-a_, z-b_)-r_*.72)/(r_*.5)))      # room for the base
    for a_, b_, r_ in ((-8.9, 3.4, .6), (-8.6, -.9, .55), (-4.2, -8.2, .6), (-.7, -7.9, .6), (-9.2, -6.6, .6), (-8.8, 5.4, .45), (-8.2, 1.9, .4), (-8.3, -3.9, .42), (-9.3, 1.6, .5), (-2.4, -8.6, .45), (-5.2, -7.3, .4), (-1.9, -7.3, .35), (-7.9, -7.6, .5)): q_ = math.hypot(x-a_, z-b_)/r_; h += (-.55*(1-q_*q_) if q_ < 1 else 0)+.2*math.exp(-((q_-1.15)/.25)**2)
    fr = max(0, x-FX1, z-FZ1); n = vn(x, z, 1.1)*.7+vn(x, z, .5)*.42; k = min(1, d/.7); fade = min(1, max(0, (FZ1+.3-z)/2.2))*min(1, max(0, (FX1+.3-x)/2.2))*1.0
    return h*(.35+.65*fade)*(.72+.55*vn(x+9, z, 2.3))+n*k*.75-min(1, fr*1.5)*(.05+.18*vn(x, z, .8))
xs = sorted({*np.linspace(X0, FX0, 12), *np.linspace(FX0, FX1, 48), *np.linspace(FX1, X1, 3)}); zs = sorted({*np.linspace(Z0, FZ0, 12), *np.linspace(FZ0, FZ1, 42), *np.linspace(FZ1, Z1, 3)})
V = []; F = []; ix = {}
def vert(i, j):
    if (i, j) not in ix:
        x, z = xs[i], zs[j]; y = ht(x, z); on = (abs(x-FX0) < 1e-6 or abs(x-FX1) < 1e-6 or abs(z-FZ0) < 1e-6 or abs(z-FZ1) < 1e-6) and FX0-1e-6 <= x <= FX1+1e-6 and FZ0-1e-6 <= z <= FZ1+1e-6
        jx = 0 if on else (vn(x*3, z*3, .7)-.5)*.22; ix[i, j] = len(V); V.append((x+jx, 0 if on else y, z+jx))
    return ix[i, j]
for j in range(len(zs)-1):
    for i in range(len(xs)-1):
        cx, cz = (xs[i]+xs[i+1])/2, (zs[j]+zs[j+1])/2
        if FX0 < cx < FX1 and FZ0 < cz < FZ1: continue
        F.append((vert(i, j+1), vert(i+1, j+1), vert(i+1, j), vert(i, j)))
E.add(V, F, 'reg', angle=52)
E.keep = True; [E.ground(*q, -.006, 'reg', dens=.4) for q in ((FX0-.05, FZ0-.05, FX1+.05, FZ0+.05), (FX0-.05, FZ1-.05, FX1+.05, FZ1+.05), (FX0-.05, FZ0, FX0+.05, FZ1), (FX1-.05, FZ0, FX1+.05, FZ1))]; E.keep = False      # hides the seam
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
with E.at(2.2, -.78, 7.28, rz=8): E.box(0, 0, 0, .5, .03, .12, 'wood', .01); E.box(-.0, .03, .05, .1, .08, .06, 'steel', .01)                                # mousetrap
def boulder(x, z, r, mt='rock', y=None, sd=0): E.ball(x, (ht(x, z) if y is None else y)+r*.25, z, r, mt, 9, 6, sy=.75, wob=lambda a, h: 1+.16*math.sin(2*a+sd)+.12*math.sin(3*a+h*5/r*.3+sd*2))
for i, (x, z, r) in enumerate(((-9.0, 5.9, .55), (-8.3, 6.6, .34), (-9.3, -2.2, .5), (-8.6, .7, .3), (-5.6, -8.6, .6), (-.2, -8.7, .5), (7.4, -8.4, .6), (7.9, -7.3, .36), (-7.95, -4.4, .25), (7.95, 6.4, .3), (7.6, 6.95, .18), (-9.0, .2, .3), (-7.95, -.45, .16), (-4.9, -7.2, .2), (-7.3, -8.7, .4), (-3.0, -6.95, .15), (-9.5, 3.2, .35), (-6.4, 6.95, .25), (5.8, -7.0, .28), (-.9, -7.1, .22))): boulder(x, z, r, ('rock', 'reg', 'rock2')[i % 3], sd=i)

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
            vs = [cc*R_+(v-cc)*R_*.94 for v in s_]; vi = [v*.955 for v in vs]; mt = rn.choice(['foils', 'cream', 'tomato', 'foil', 'mint', 'mustard', 'foils', 'teal', 'card', 'cream', 'pink'])
            E.add(vs+vi, [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], mt, auto=True, angle=20)
            for u, v in ((0, 1), (1, 2), (2, 0)):
                k = tuple(sorted((tuple(np.round(s_[u], 2)), tuple(np.round(s_[v], 2)))))
                if k not in done: done.add(k); E.tube([s_[u]*R_*.99, s_[v]*R_*.99], .035, 'tape', 5)
    # hatch = washing machine door
    with E.at(0, -.38, 1.65):
        E.cyl(0, .78, 0, .78, .55, 'cream', 20, axis='z', b=.05); E.tube([(.62*math.cos(a), .78+.62*math.sin(a), .56) for a in np.linspace(0, 6.283, 23)[:-1]], .085, 'steel', 7, closed=True); E.cyl(0, .78, .5, .56, .06, 'glow_mustard', 20, axis='z', b=0)
        with E.at(-.62, .78, .6, ry=-68): E.tube([(.6+.56*math.cos(a), .56*math.sin(a), 0) for a in np.linspace(0, 6.283, 21)[:-1]], .07, 'chrome', 7, closed=True); E.cyl(.6, 0, -.02, .5, .03, 'glass', 18, axis='z', b=0); E.box(1.17, -.12, 0, .06, .24, .1, 'cream', .02)
        poster(E, 'wipe', .7, .22, lambda p: p.text('WIPE PAWS', .35, .11, .1, 'ink', wob=3), base='mustard', ppm=260); E.box(0, 1.66, .3, .76, .28, .04, 'wood', .012); E.quad(0, 1.8, .323, .7, .22, 'wipe', dens=2)
    E.box(0, -.36, 2.35, .95, .05, .5, 'cM' if False else 'tomato', .02)
    E.tube([(.3, R_-.05, 0), (.3, R_+.75, 0)], .025, 'steel', 5); 
    with E.at(.3, R_+.8, 0, rx=40, ry=0, rz=-25): E.lathe([(0, 0), (.25, .05), (.48, .2), (.46, .21), (.24, .08), (0, .03)], 'steel', 16, angle=80); E.tube([(0, .02, 0), (0, .34, 0)], .014, 'steel', 4); E.ball(0, .36, 0, .045, 'glow_tomato', 8, 5)       # wok dish
    with E.at(-.7, R_-.38, .3): E.lathe([(.09, 0), (.09, .45), (.15, .48), (.02, .62), (0, .62)], 'copper', 10)
# side pod: a water tank with a porthole
with E.at(5.25, .55, -7.95, ry=14): E.cyl(-.9, .5, 0, .72, 1.75, 'mint', 18, axis='x', b=.16); [E.tube([(x, .5+.735*math.cos(a), .735*math.sin(a)) for a in np.linspace(0, 6.283, 19)[:-1]], .025, 'tape', 5, closed=True) for x in (-.4, .35)]; E.cyl(0, .52, .69, .2, .06, 'steel', 14, axis='z'); E.cyl(0, .52, .74, .15, .02, 'glow_cream', 14, axis='z', b=0)
poster(E, 'air', .8, .3, lambda p: p.text('AIR: SOME', .4, .15, .13, 'cream', wob=2), base='#2f7f7a', ppm=260)
with E.at(5.25, .5, -7.2, ry=14): E.quad(.0, -.05, .04, .8, .3, 'air', dens=1.8); E.box(0, -.22, 0, .86, .36, .06, 'wood', .012)
# cardboard rocket
with E.at(-6.1, ht(-6.1, -7.75)-.25, -7.75, rz=6, ry=20):
    E.cyl(0, .55, 0, .58, 2.2, 'card', 14, r2=.55); E.lathe([(.56, 2.74), (.42, 3.25), (.2, 3.65), (0, 3.82)], 'tomato', 14, angle=70); E.lathe([(.36, .25), (.5, .02), (.44, .02), (.3, .3)], 'dsteel', 14)
    for k in range(3):
        with E.at(ry=k*120+30): E.prism([(.5, .5), (1.15, -.1), (1.15, .5), (.55, 1.45)], .07, 'mustard', z=-.035)
    E.lathe([(.6, 1.25), (.6, 1.35)], 'tape', 14); E.lathe([(.585, 2.3), (.585, 2.42)], 'tape', 14)
    with E.at(ry=25): E.cyl(0, 1.95, .53, .25, .07, 'steel', 16, axis='z'); E.cyl(0, 1.95, .59, .19, .02, 'glow_mint', 16, axis='z', b=0)
    poster(E, 'home', .7, .36, lambda p: p.text('HOME-ISH', .35, .18, .125, 'tomato', wob=4), base='#cf9c66', ppm=260)
    with E.at(ry=25): pin(E, 'home', 0, 1.55, .72, .34, z=.6, rz=-4, curl=0)
# foil solar panels
for i, (x, z) in enumerate(((-3.9, -7.55), (-2.35, -7.75))):
    with E.at(x, ht(x, z)-.1, z, ry=12-i*8):
        E.tube([(0, 0, 0), (0, .95, 0)], .04, 'steel', 6)
        with E.at(0, 1.05, 0, rx=32, rz=i*4): E.box(0, -.5, -.03, 1.35, 1.0, .06, 'wood', .015); [E.box(-.42+a*.42, -.42+b*.44, .035, .39, .4, .02, 'glass' if (a+b) % 3 else 'foils', .006) for a in range(3) for b in range(2)]
# flag: a tea towel on a mop
def flagp(p): [p.rect(0, i*.15, 1.1, .075, 'tomato', .9) for i in range(5)]; p.disc(.55, .36, .25, 'cream'); p.disc(.55, .39, .13, 'ink'); [p.disc(.55+sx*.1, .28, .05, 'ink') for sx in (-1, 1)]; p.disc(.5, .38, .025, 'cream'); p.disc(.6, .38, .025, 'cream')
poster(E, 'flag', 1.1, .72, flagp, ppm=240)
with E.at(-8.3, ht(-8.3, -5.9)-.1, -5.9): E.tube([(0, 0, 0), (0, 2.1, 0)], .03, 'wood', 6); E.ball(0, 2.12, 0, .07, 'mustard', 8, 5)
with E.at(-8.27, ht(-8.3, -5.9)+1.98, -5.9, ry=40): cloth(E, 0, 0, 'flag') if False else E.quad(.55, -.36, 0, 1.1, .72, 'flag', n=(8, 4), dens=1.7, fn=lambda u, v: (0, .05*math.sin(u*5), .1*math.sin(u*7)*u))
# left rim: allotment under fish bowls
for i, (z, c) in enumerate(((-3.3, 'tomato'), (-2.2, 'mustard'), (-1.1, 'mint'))):
    x = -7.95; y = .1
    with E.at(x, y, z): 
        E.cyl(0, 0, 0, .36, .26, c, 16, r2=.42); E.cyl(0, .255, 0, .37, .02, 'soil', 16, b=0); [E.tube([(.13*math.cos(k*2), .27, .13*math.sin(k*2)), (.17*math.cos(k*2), .5+.1*(k % 2), .17*math.sin(k*2))], .012, 'green', 4) for k in range(4)]; [E.ball(.17*math.cos(k*2), .55+.1*(k % 2), .17*math.sin(k*2), .075, 'leaf' if i else 'tomato', 7, 4) for k in range(4)]
        for k in range(3):
            with E.at(ry=k*60): E.tube([(.4*math.cos(a), .27+.52*math.sin(a), 0) for a in np.linspace(0, math.pi, 9)], .012, 'chrome', 4)
        E.ball(0, .8, 0, .04, 'chrome', 6, 4)
# deck chair, telly, barbecue: garden side
with E.at(-8.05, .12, 1.0, ry=75):
    for sx in (-1, 1): E.tube([(sx*.33, 0, .5), (sx*.33, .95, -.45)], .025, 'wood', 5); E.tube([(sx*.33, 0, -.35), (sx*.33, .5, .45)], .025, 'wood', 5)
    for k in range(5): E.quad(-.24+k*.12, 0, 0, .12, 1.0, ('tomato', 'cream')[k % 2], n=(1, 5), fn=lambda u, v: (0, .5+v*.4-.05-(v-.5)*1.0-.18*math.sin(v*3.14)+(v-.5)*.15, .42-v*.85), dens=1)
with E.at(-8.0, .1, 2.35, ry=80): crate(E, .6, .34, .45); E.box(0, .36, 0, .6, .46, .42, 'plum', .05); E.box(-.06, .42, .21, .4, .32, .015, 'glow_mint', .02); [E.cyl(.22, .7-k*.12, .21, .028, .02, 'mustard', 8, axis='z') for k in range(2)]; E.tube([(0, .82, 0), (-.2, 1.2, 0)], .01, 'steel', 4); E.tube([(0, .82, 0), (.18, 1.15, .05)], .01, 'steel', 4)
with E.at(-8.1, .1, 3.6): E.lathe([(0, .5), (.25, .55), (.33, .75), (.3, .75), (.2, .62), (0, .6)], 'tomato', 14); E.cyl(0, .67, 0, .28, .02, 'glow_tomato', 14, b=0); [E.box(0, .75, -.22+k*.11, .58, .015, .02, 'steel', .003) for k in range(5)]; [E.tube([(.12*math.cos(a), .55, .12*math.sin(a)), (.3*math.cos(a), 0, .3*math.sin(a))], .018, 'steel', 5) for a in (.5, 2.6, 4.7)]; E.tube([(-.2, .79, .02), (.22, .79, .02)], .045, 'meat' if 'meat' in E.mats else 'wood2', 7)
# moon buggy (trolley)
with E.at(6.4, 0, -5.95+.0, ry=-28) if False else E.at(7.0, .0, -6.95, ry=-20):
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
    with E.at(q[0], q[1]-.15*4*t*(1-t), q[2], ry=80): sock(E, ('tomato', 'mint', 'mustard', 'pink')[i], 1.35)
# cardboard stars on sticks, and a cow
star = [(math.cos(math.pi/2+k*math.pi/5)*(1 if k % 2 == 0 else .45), math.sin(math.pi/2+k*math.pi/5)*(1 if k % 2 == 0 else .45)) for k in range(10)]
for i, (x, z, h, s_, g) in enumerate(((-9.3, 4.4, 1.7, .26, 1), (-9.5, 2.2, 2.2, .2, 0), (-9.4, -5.0, 1.5, .24, 1), (-8.9, -7.9, 1.9, .3, 1), (-4.7, -8.8, 1.7, .22, 0), (-3.2, -8.9, 2.1, .28, 1), (-.6, -8.9, 1.9, .22, 1), (.4, -8.95, 2.6, .18, 0), (7.6, -8.8, 2.2, .28, 1))):
    y = ht(x, z)-.15; E.tube([(x, y, z), (x+.05, y+h, z)], .016, 'wood', 4)
    with E.at(x+.05, y+h+s_*.5, z, ry=45, rz=(i*29) % 40-20, k=s_): 
        E.prism([(a_*1.25, b_*1.25) for a_, b_ in star], .12, 'card', z=-.08)
        with E.at(z=.05): E.prism(star, .1, 'glow_cream' if g else 'mustard', dens=.5)
poster(E, 'cowp', .1, .1, lambda p: None)
with E.at(-1.55, ht(-1.55, -8.4)-.1, -8.4, ry=30):
    E.tube([(.1*math.cos(k*.9), .1+k*.045, .1*math.sin(k*.9)) for k in range(22)], .02, 'steel', 5)
    with E.at(0, 1.3, 0, rz=14): 
        E.prism([(-.42, -.1), (-.4, -.38), (-.31, -.38), (-.28, -.12), (.16, -.12), (.2, -.38), (.29, -.38), (.32, -.05), (.4, .1), (.62, .06), (.68, .18), (.52, .32), (.36, .3), (.2, .24), (-.4, .24), (-.5, .05), (-.56, .06), (-.46, .24), (-.42, .1)], .05, 'cream', z=-.02)
        for x, y, r in ((-.2, .08, .1), (.08, .1, .08), (.42, .2, .05)): E.cyl(x, y, .025, r, .012, 'ink', 10, axis='z', b=0)
        E.box(-.05, -.18, .01, .14, .07, .04, 'pink', .015)
bulbs(E, (-7.9, ht(-8.3, -5.9)+1.7, -5.9), (-6.0, ht(-6.1, -7.75)+2.2, -7.3), 5, .2, .06); bulbs(E, (-5.7, ht(-6.1, -7.75)+2.2, -7.3), (1.6, 3.0, -7.3), 12, .3, .06); E.tube([(-8.55, ht(-8.55, 4.0)-.1, 4.0), (-8.55, 2.3, 4.0)], .025, 'wood', 5); bulbs(E, (-8.55, 2.3, 4.0), (-8.25, ht(-8.3, -5.9)+1.7, -5.9), 14, .35, .06)
for q in ((-8.4, 2.0, 1.4), (-8.4, 2.0, -2.6), (-3.8, 2.4, -7.3), (-.6, 2.3, -7.3)): E.light('POINT', q, 26, '#ffb860', .2)
# signpost
poster(E, 'far', 1.0, .26, lambda p: p.text('EARTH  very far', .5, .13, .12, 'ink', wob=2), base='mustard', ppm=240); poster(E, 'near', .8, .24, lambda p: p.text('BINS  2 m', .4, .12, .12, 'cream', wob=2), base='#2f7f7a', ppm=240)
with E.at(-7.75, .05, -5.45 if False else 5.2, ry=55): E.tube([(0, 0, 0), (0, 1.5, 0)], .035, 'wood', 6); E.box(.12, 1.12, .04, 1.05, .3, .04, 'wood2', .012); E.quad(.12, 1.27, .063, 1.0, .26, 'far', dens=1.8); E.box(-.06, .74, .04, .85, .28, .04, 'wood2', .012); E.quad(-.06, .88, .063, .8, .24, 'near', dens=1.8)
with E.at(-7.9, .0, 6.0, ry=80): bin_(E, 'tomato', 15, w=.56, h=.85)
# front lip, low
with E.at(5.9, -.02, 6.85, ry=20): coil(E, .2, 3, .024, 'mustard')
with E.at(-1.5, .0, 6.9, ry=30): crate(E, .5, .24, .36, 'wood2', 2); boulder(0, 0, .16, 'cheese', y=.12)
# ---- Earth, and the extension cable
def earth(p):
    p.tint(np.clip((p.noise(.42)-.52)*8, 0, 1), '#6fae5a', 1, z=1); p.tint(np.clip((p.noise(.3)-.72)*8, 0, 1), '#d9b061', .8); yy = np.linspace(0, 1, p.H)[:, None]*np.ones((1, p.W)); p.tint(np.clip((np.abs(yy-.5)-.43)*40, 0, 1), 'cream', 1); p.tint(np.clip((p.noise(.3)-.66)*6, 0, 1), 'white' if False else '#fbf6ea', .85); x = np.linspace(0, 1, p.W); f = np.clip(x*12, 0, 1); p.a = p.a*f[None, :, None]+p.a[:, ::-1]*(1-f)[None, :, None]
poster(E, 'earthm', 3, 1.5, earth, base='#3f93ad', ppm=200); EC = (-13.2, 1.6, -12.6); ER = 2.3; nu, nv = 26, 14; V = []; F = []; UV = []
for j in range(nv+1):
    for i in range(nu+1): a, b = 2*math.pi*i/nu, math.pi*j/nv; V.append((ER*math.sin(b)*math.cos(a), -ER*math.cos(b), -ER*math.sin(b)*math.sin(a)))
for j in range(nv):
    for i in range(nu): q = [j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i]; F.append(q); UV.append([(k % (nu+1)/nu, k//(nu+1)/nv) for k in q])
with E.at(*EC, rz=-18):
    with E.obj('spinY_earth'): E.keep = True; E.add(V, F, 'earthm', uv=UV, angle=89, dens=.55); E.keep = False
wy = ht(-8.6, -7.2); E.tube([(-7.42, .3, -5.15), (-7.8, .75, -5.7), (-8.6, wy+.1, -7.2), (-9.6, 2.9, -8.9), (-10.8, 1.2, -10.4), (-11.75, 1.5, -11.15)], .045, 'tomato', 6, n=7)
with E.at(-7.7, .0, -5.05, ry=62): E.box(0, 0, 0, .62, .62, .26, 'wood', .02); E.box(0, .1, .13, .54, .44, .02, 'cream', .01)
with E.at(-7.7, .33, -5.05, ry=62):
    with E.at(z=.14): outlet(E, 2)
with E.at(4.5, .32, -6.62, ry=0): E.box(0, -.32, -.12, .5, .56, .2, 'steel', .03); outlet(E, 2)

s62 = (math.sin(math.radians(62))*.2, math.cos(math.radians(62))*.2)
E.info.update(outlets=[[-7.7+s62[0], .33, -5.05+s62[1]], [4.5, .32, -6.56]], smoke=[[2.0, 2.8, -8.15], [-8.1, .8, 3.6]])
E.world('#2f5470', .42); E.light('AREA', (11, 17, 8), 5400, '#fff0d4', 1.6, to=(-.8, 0, -.8)); E.light('AREA', (-14, 9, -13), 900, '#6fb6d8', 6, to=(0, 0, 0)); E.light('AREA', (-10, 14, 16), 500, '#8fa6d8', 8, to=(0, 0, 0))
E.light('SPOT', (2.95, 1.0, -6.05), 220, '#ffb35c', .3, to=(3.1, 0, -3.6), spot=110); E.light('POINT', (2.95, .7, -5.95), 30, '#ffb35c', .3); E.light('POINT', (-7.5, .7, 2.5), 12, '#7dffcf', .2); E.light('POINT', (-8.0, 1.1, 3.6), 10, '#ff6a3a', .15)
E.light('AREA', (3, -.4, 24), 900, '#a9c4e8', 6, to=(0, -1.2, 7)); E.light('AREA', (24, -.4, 3), 900, '#ffdca8', 6, to=(8, -1.2, 0)); E.light('SPOT', (-4, 9, -3), 1500, '#fff0d4', 1.5, to=EC, spot=40)
E.exposure = .95; E.sat = 1.15
E.main()
