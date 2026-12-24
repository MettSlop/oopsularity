"""Shared dressing for the dioramas. Every prop sits on y=0 at the current matrix and faces +Z."""
import math, random
from env_lib import *

def palette(E, grime=.25, **re):
    """Common materials + glows. palette(E, .1, teal='#..') swaps a colour in this room only; a glow made before this call wins."""
    m = lambda n, c, *a, **k: E.mat(n, re.get(n, c), *a, **k)
    m('steel', '#8d979b', .38, .75, var=.12, grime=grime); m('dsteel', '#4a5257', .45, .7, var=.15, grime=grime); m('chrome', '#c9d2d4', .18, 1, var=.04, grime=grime*.5)
    m('rubber', '#25242a', .65, var=.1, grime=.1); m('ink', '#2c2732', .5, var=.12, grime=grime); m('plum', '#5b4c60', .6, var=.12, grime=grime)
    m('cream', '#efdcb8', .55, var=.1, grime=grime); m('white', '#eee9dc', .45, var=.06, grime=grime); m('mint', '#8fd3b6', .5, var=.1, grime=grime); m('teal', '#2f7f7a', .5, var=.14, grime=grime); m('dteal', '#1f5557', .55, var=.15, grime=grime)
    m('mustard', '#e5a02c', .5, var=.12, grime=grime); m('tomato', '#d9482a', .48, var=.12, grime=grime); m('brickc', '#a6452f', .85, var=.25, grime=grime); m('rust', '#8a4a2c', .85, .2, var=.35, grime=grime)
    m('card', '#c4905a', .88, var=.12, grime=grime); m('card2', '#a87745', .9, var=.12, grime=grime); m('tape', '#b9c0c4', .35, .35, var=.08, grime=0); m('ptape', '#d9bd86', .4, var=.05, grime=0)
    m('wood', '#a9713f', .7, var=.25, grime=grime); m('wood2', '#7d4f30', .75, var=.25, grime=grime); m('bag', '#35303d', .28, var=.15, bump=.12, grime=.1); m('bag2', '#46616a', .3, var=.15, bump=.12, grime=.1)
    m('green', '#5d8a45', .6, var=.3, grime=0); m('leaf', '#6fa352', .55, var=.3, grime=0); m('soil', '#4a3427', .95, var=.3, grime=0); m('pink', '#e59a8f', .6, var=.1, grime=grime); m('copper', '#c77b45', .35, .8, var=.15, grime=grime)
    m('glass', '#39606a', .08, var=.03, grime=0, bump=0); m('dark', '#121016', .8, var=0, grime=0); m('paper', '#f1e8d3', .8, var=.05, grime=0); m('concrete', '#8b8a86', .9, var=.2, bump=.15, grime=grime); m('blue', '#4f7fa3', .7, var=.12, grime=grime)
    E.glow('glow_cream', '#ffd9a0', 14, '#fff0cc'); E.glow('glow_mustard', '#ffac3a', 9, '#ffc766'); E.glow('glow_mint', '#7dffcf', 7, '#b8ffe4'); E.glow('glow_tomato', '#ff4f28', 9, '#ff7a55')

def paw(p, x, y, ang, s=.11, c='ink', k=.35):
    a = math.radians(ang)
    def o(dx, dy): return x+s*(dx*math.cos(a)-dy*math.sin(a)), y+s*(dx*math.sin(a)+dy*math.cos(a))
    cx, cy = o(0, 0); m = p.mask(lambda d, q: [d.ellipse([(X-r)*q, (Y-r)*q, (X+r)*q, (Y+r)*q], fill=255) for (X, Y), r in [((cx, cy), s*.42)]+[(o(math.sin(t)*.78, -math.cos(t)*.78), s*.17) for t in (-1.1, -.55, 0, .55, 1.1)]]); p.tint(m, c, k)
def pawtrail(p, pts, step=.27, **kw):
    P = catmull([(x, y, 0) for x, y in pts], 12); d = 0; sd = 1
    for a, b in zip(P, P[1:]):
        d += np.linalg.norm(b-a)
        if d > step:
            d = 0; t = (b-a)/np.linalg.norm(b-a); ang = math.degrees(math.atan2(t[1], t[0]))+90; paw(p, a[0]-t[1]*.08*sd, a[1]+t[0]*.08*sd, ang+sd*8, **kw); sd = -sd

def poster(E, name, w, h, paint, base='paper', ppm=320, **kw):
    """Make a printed material; paint(p) draws on it."""
    p = Paint(E.id+'_'+name, w, h, ppm, base, .75); p.var(.05, .2); paint(p); p.var(.05, .05); E.mat(name, img=p.save(), grime=0, bumpk=.15, bdist=.004); return name
def pin(E, name, x, y, w, h, z=.006, rz=0, dens=2.2, tape=True, curl=.02):
    with E.at(x, y, z, rz=rz):
        E.quad(0, 0, 0, w, h, name, dens=dens, n=(3, 3), fn=lambda u, v: (0, 0, curl*abs(2*u-1)**3*(1-v)+.002))
        if tape:
            for sx in (-1, 1):
                with E.at(sx*w*.44, h*.46, .012+curl*0, rz=-sx*38): E.quad(0, 0, 0, .13, .05, 'tape')

def cardbox(E, w=.6, h=.45, d=.5, open=True, mat='card', tape=True):
    if not open:
        E.box(0, 0, 0, w, h, d, mat, .012)
        if tape: E.quad(0, h*.8, d/2+.003, .07, h*.42, 'ptape'); E.ground(-.035, -d/2, .035, d/2, h+.003, 'ptape')
        return
    t = .015; E.box(0, 0, 0, w, .02, d, mat, .004)
    for sx in (-1, 1): E.box(sx*(w/2-t/2), 0, 0, t, h, d, mat, .004); E.box(0, 0, sx*(d/2-t/2), w-2*t, h, t, mat, .004)
    for sx in (-1, 1):
        with E.at(sx*w/2, h, 0, rz=-sx*(35+E.rnd.random()*40)): E.box(sx*d*.2, -.006, 0, d*.4, .012, d*.98, 'card2', .003)
    with E.at(0, h, d/2, rx=62+E.rnd.random()*30): E.box(0, -.006, d*.2, w*.96, .012, d*.4, 'card2', .003)
    if tape: E.quad(0, h*.75, d/2+.003, .07, h*.5, 'ptape')

def crate(E, w=.55, h=.32, d=.4, mat='wood', slats=3):
    for sx in (-1, 1):
        for sz in (-1, 1): E.box(sx*(w/2-.025), 0, sz*(d/2-.025), .05, h, .05, mat, .006)
    sh = h/slats
    for i in range(slats):
        for sz in (-1, 1): E.box(0, i*sh+.012, sz*d/2, w+.02, sh*.72, .018, mat, .005)
        for sx in (-1, 1): E.box(sx*w/2, i*sh+.012, 0, .018, sh*.72, d, mat, .005)
    E.box(0, .01, 0, w-.04, .02, d-.04, mat, 0.004)

def bag(E, r=.32, mat='bag', seed=0):
    f = [seed*1.7, seed*2.9]
    w = lambda a, h: 1+.09*math.sin(3*a+f[0]+h*5)+.05*math.sin(7*a+f[1])*(.3+h)
    E.lathe([(0, 0), (r*.8, .0), (r, r*.35), (r*.97, r*.8), (r*.68, r*1.25), (r*.22, r*1.5), (r*.12, r*1.58), (r*.26, r*1.78), (r*.16, r*1.86), (0, r*1.8)], mat, 11, wob=w, angle=75)

def bin_(E, mat='teal', lid=0, w=.6, h=.95, d=.65, num=None):
    E.box(0, .1, 0, w*.84, h-.1, d*.82, mat, .045, tx=1.18, tz=1.18); E.box(0, h-.06, .0, w*1.05, .07, d*1.03, mat, .02)
    with E.at(0, h+.01, -d*.5, rx=-lid): E.box(0, 0, d*.53, w*1.08, .05, d*1.1, mat, .024, tx=.96, tz=.96); E.box(0, .04, d*1.04, w*.4, .035, .05, 'ink', .012)
    E.tube([(-w*.4, h-.01, -d*.6), (w*.4, h-.01, -d*.6)], .025, 'ink')
    for sx in (-1, 1): E.cyl(sx*w*.42-.035, .11, -d*.38, .11, .07, 'rubber', 10, axis='x')
    if num: E.quad(0, h*.55, d*.455, .3, .3, num, dens=1.8)

def outlet(E, n=2, mat='white'):
    """Wall socket block, centre at the origin; LED on."""
    E.box(0, -.1, .02, .19*n+.06, .2, .05, mat, .018)
    for i in range(n):
        x = (i-(n-1)/2)*.19; E.cyl(x, 0, .036, .065, .012, 'white', 12, axis='z', b=.004); E.cyl(x, 0, .044, .05, .006, 'ink', 12, axis='z', b=0)
        for sx in (-1, 1): E.cyl(x+sx*.02, 0, .05, .009, .003, 'dark', 6, axis='z', b=0)
    E.box(.095*n, .065, .045, .02, .02, .01, 'glow_mint', .003)

def pipe(E, pts, r=.05, mat='steel', seg=8, flange=True, n=1, rings=()):
    E.tube(pts, r, mat, seg, n=n, dens=.8*E.dens)
    if flange:
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a)
            if L < .5: continue
            for t in ([.12/L, 1-.12/L] if L > .8 else [.5]): d = (b-a)/L*.03; c = a+(b-a)*t; E.tube([c-d, c+d], r*1.35, mat, seg, dens=.7*E.dens)

def fan(E, name, r=.3, blades=5, mat='cream', guard='dsteel', axis='z'):
    """Round fan facing +Z; the blades are their own node spinning round local Z."""
    with E.obj(name):
        E.cyl(0, 0, -.02, r*.2, .07, mat, 10, axis='z')
        for i in range(blades):
            with E.at(rz=i*360/blades):
                with E.at(0, r*.55, .0, ry=28): E.box(0, -r*.38, 0, r*.52, r*.78, .015, mat, .006, tx=1.35)
    if guard:
        for k in (.45, .75, 1.0): E.tube([(r*k*math.cos(a), r*k*math.sin(a), .07) for a in np.linspace(0, 2*math.pi, 17)[:-1]], .008, guard, 4, closed=True)
        for i in range(4):
            a = i*math.pi/4; E.tube([(-r*math.cos(a), -r*math.sin(a), .072), (r*math.cos(a), r*math.sin(a), .072)], .007, guard, 4)

def bulbs(E, a, b, n=7, sag=.35, r=.045, mat='glow_cream', wire='rubber', caps='ink'):
    a, b = np.array(a, float), np.array(b, float); P = [a+(b-a)*t-np.array([0, sag*4*t*(1-t), 0]) for t in np.linspace(0, 1, 2*n+1)]
    E.tube(P, .011, wire, 4, caps=False)
    for i in range(n): p = P[2*i+1]; E.cyl(p[0], p[1]-.06, p[2], .022, .06, caps, 6, b=.004); E.ball(p[0], p[1]-.095, p[2], r, mat, 8, 5)

def cable(E, pts, r=.016, mat='rubber', n=5, seg=5): E.tube(pts, r, mat, seg, n=n)
def coil(E, r=.16, turns=3, t=.018, mat='rubber'): E.tube([((r+.012*math.sin(i*1.3))*math.cos(i*.52), t+i*.0042*t/.018*2, (r+.012*math.sin(i*1.3))*math.sin(i*.52)) for i in range(int(turns*12)+1)], t, mat, 5)

def can(E, mat='tomato', r=.05, h=.13): E.cyl(0, 0, 0, r, h, mat, 9, b=.012); E.cyl(0, h-.002, 0, r*.75, .006, 'chrome', 9, b=0)
def cup(E, mat='cream', r=.05, h=.12, lid=None):
    E.cyl(0, 0, 0, r*.75, h, mat, 9, r2=r, b=.004); E.cyl(0, h-.004, 0, r*.86, .006, lid or 'wood2', 9, b=0)
def mug(E, mat='tomato', r=.055, h=.11): E.cyl(0, 0, 0, r, h, mat, 10, b=.012); E.cyl(0, h-.003, 0, r*.8, .005, 'wood2', 10, b=0); E.tube([(r, h*.8, 0), (r+.045, h*.7, 0), (r+.045, h*.35, 0), (r, h*.22, 0)], .011, mat, 5)
def pizza(E, mat='card', open=0): E.box(0, 0, 0, .42, .05, .42, mat, .006)
def sock(E, mat='tomato', s=1, hang=True):
    """Hangs from the origin."""
    o = [(-.05, 0), (-.05, -.2), (-.04, -.27), (.0, -.31), (.12, -.32), (.16, -.28), (.14, -.23), (.06, -.2), (.05, -.16), (.05, 0)]
    with E.at(k=s): E.prism([(x, y) for x, y in o], .035, mat, z=-.017); E.box(0, -.045, 0, .115, .05, .045, 'white', .008)
def cone(E):
    E.box(0, 0, 0, .36, .04, .36, 'ink', .012); E.lathe([(.14, .04), (.105, .2)], 'tomato', 12); E.lathe([(.105, .2), (.08, .32)], 'white', 12); E.lathe([(.08, .32), (.035, .52), (0, .53)], 'tomato', 12)
def bucket(E, mat='tomato', r=.16, h=.28, fill=None):
    E.lathe([(0, .0), (r*.75, 0), (r, h), (r*1.07, h), (r*1.07, h+.02), (r*.93, h+.02), (r*.85, h*.6)], mat, 12); E.cyl(0, h*.7, 0, r*.92, .01, fill or 'dark', 12, b=0); E.tube([(-r, h, 0), (-r*.8, h*.62, r*.75), (0, h*.45, r*1.1), (r*.8, h*.62, r*.75), (r, h, 0)], .008, 'steel', 4)
def books(E, ms=('tomato', 'teal', 'mustard', 'cream'), w=.3, d=.22):
    y = 0
    for m in ms:
        h = .035+E.rnd.random()*.03
        with E.at(0, y, 0, ry=E.rnd.uniform(-14, 14)): E.box(0, 0, 0, w, h, d, m, .006); E.box(.008, .008, .004, w, h-.016, d, 'paper', .002)
        y += h
def plant(E, h=.8, n=9, pot='tomato', leaf='leaf', r=.16, spread=.32, seed=0):
    rn = random.Random(seed); E.lathe([(0, 0), (r*.7, 0), (r, r*1.6), (r*1.1, r*1.6), (r*1.1, r*1.85), (r*.95, r*1.85), (r*.9, r*1.6), (0, r*1.6)], pot, 11)
    y = r*1.6
    for i in range(n):
        a = i*2.4+rn.random(); t = .45+.55*rn.random(); sp = spread*(1.2-.5*t); H = h*t
        P = [np.array([0, y, 0]), np.array([math.cos(a)*sp*.35, y+H*.6, math.sin(a)*sp*.35]), np.array([math.cos(a)*sp, y+H*.8, math.sin(a)*sp]), np.array([math.cos(a)*sp*1.6, y+H*.62, math.sin(a)*sp*1.6])]
        E.tube(P[:2], .008, 'green', 4); sd = np.array([-math.sin(a), 0, math.cos(a)])*.09*(.7+h*.4); up = np.array([0, .02, 0]); V = [P[1], P[2]+sd, P[2]-sd, P[3], P[2]+up*1.5]
        E.add(V, [(0, 1, 4), (0, 4, 2), (4, 1, 3), (2, 4, 3), (1, 0, 3), (0, 2, 3)], leaf, angle=60)
def cloth(E, w, h, mat, amp=.03, waves=3, n=(8, 5), dens=1, sway=0):
    """Hangs from the origin downward, faces +Z."""
    f = lambda u, v: (sway*(1-v)**2, 0, amp*math.sin(u*waves*6.28+(1-v)*1.2)*(.4+.6*(1-v)))
    E.quad(0, -h/2, 0, w, h, mat, n=n, fn=f, dens=dens)
def caged(E, mat='glow_cream', flick=None):
    """Bulkhead wall lamp facing +Z."""
    E.cyl(0, 0, 0, .13, .05, 'dsteel', 12, axis='z')
    def b(): 
        with E.at(rx=90): E.ball(0, .05, 0, .09, mat, 10, 5, sy=1.1, lo=.45)
    if flick:
        with E.obj(flick): b()
    else: b()
    for a in (0, 90): 
        with E.at(rz=a): E.tube([(-.115, 0, .04), (-.1, 0, .13), (0, 0, .17), (.1, 0, .13), (.115, 0, .04)], .009, 'dsteel', 4)
    E.tube([(.115*math.cos(a), .115*math.sin(a), .07) for a in np.linspace(0, 6.283, 13)[:-1]], .009, 'dsteel', 4, closed=True)

def wall(E, w, h, t, face, side='concrete', holes=(), dens=1, cell=None, paint_size=None):
    """Local x 0..w, y 0..h, face at z=0, body behind. face = image material. holes = [(x0,y0,x1,y1,depth)]."""
    PW, PH = paint_size or (w, h); xs = sorted({0, w, *[v for q in holes for v in (q[0], q[2])]}); ys = sorted({0, h, *[v for q in holes for v in (q[1], q[3])]})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            cx, cy = (x0+x1)/2, (y0+y1)/2
            if any(q[0] < cx < q[2] and q[1] < cy < q[3] for q in holes): continue
            E.add([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], face, uv=[[(x0/PW, y0/PH), (x1/PW, y0/PH), (x1/PW, y1/PH), (x0/PW, y1/PH)]], dens=dens)
    B = lambda V: E.add(V, [(0, 1, 2, 3)], side)
    B([(w, 0, 0), (w, 0, -t), (w, h, -t), (w, h, 0)]); B([(0, 0, -t), (0, 0, 0), (0, h, 0), (0, h, -t)]); B([(0, h, 0), (w, h, 0), (w, h, -t), (0, h, -t)]); B([(w, 0, -t), (0, 0, -t), (0, h, -t), (w, h, -t)])
    for x0, y0, x1, y1, d in holes:
        B([(x0, y0, 0), (x1, y0, 0), (x1, y0, -d), (x0, y0, -d)]); B([(x0, y1, -d), (x1, y1, -d), (x1, y1, 0), (x0, y1, 0)]); B([(x0, y0, -d), (x0, y1, -d), (x0, y1, 0), (x0, y0, 0)]); B([(x1, y0, 0), (x1, y1, 0), (x1, y1, -d), (x1, y0, -d)])

def slab(E, x0, z0, x1, z1, layers, y=0, lip=.0):
    """Diorama base: stacked layers [(thickness, mat, inset)]."""
    for th, m, ins in layers:
        y -= th; a, b, c, d = x0+ins, x1-ins, z0+ins, z1-ins; E.box((a+b)/2, y, (c+d)/2, b-a, th, d-c, m, .03, dens=.6); p = E.prims[-1]
        k = [i for i, n in enumerate(p['N']) if len(n) == 4 and min(v[1] for v in n) > .95 and np.ptp(p['V'][list(p['F'][i])][:, 0]) > 1 and np.ptp(p['V'][list(p['F'][i])][:, 2]) > 1]      # the lid is hidden: keep just a rim of it
        for i in reversed(k): del p['F'][i], p['N'][i]
        t = y+th; w = .5
        for q in ((a+.03, d-w, b-.03, d-.03), (b-w, c+.03, b-.03, d-w), (a+.03, c+.03, a+w, d-w)): E.ground(*q, t, m, dens=.6)
