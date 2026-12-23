"""3. The municipal swimming pool, drained. You build at the bottom of it."""
from env_props import *
E = Env('pool', 12, 10, 7); palette(E)
PX, PZ = -6.95, -5.95                       # inner faces of the basin
X0, X1, Z0, Z1 = -9.1, 6.9, -8.0, 5.9; DK = 1.55; H = 2.35; T_ = .4
E.info.update(crumb=[0, 0], door=[6.3, -5.45], sky='#17363f', key='#ffd9ac', fill='#7cc4c4', look=[-.75, .25, -.7], dist=28.5)
fx, fz = lambda x: x-PX, lambda z: z-PZ; W, D = X1-PX, Z1-PZ
for n, c in (('cT', 'tomato'), ('cM', 'mustard'), ('cN', 'mint'), ('cP', 'pink'), ('cC', 'cream')): E.mat(n, c, .95, var=.14, grime=.03, bump=.15)
E.mat('vinylT', '#e2532f', .3, var=.04, grime=.05, coat=.4); E.mat('vinylM', '#f3b52f', .3, var=.04, grime=.05, coat=.4); E.mat('vinylC', '#f5ecd6', .3, var=.03, grime=.05, coat=.4); E.mat('vinylP', '#ec9a93', .3, var=.04, grime=.05, coat=.4); E.mat('vinylN', '#8ddcc0', .3, var=.04, grime=.05, coat=.4)
CL = ['cT', 'cM', 'cN', 'cP', 'cC']; VL = ['vinylT', 'vinylM', 'vinylC', 'vinylP', 'vinylN']

p = Paint('pool_floor', W, D, 105, '#a5d6cb', .3)
p.tiles(.25, .25, .012, '#6fa39c', .55, cvar=.055, rvar=.12, bevel=.014, z=.5, alt='#bfe3d6', altk=.8, x0=fx(0) % .25, y0=fz(0) % .25)
p.tiles(1, 1, .02, '#4f8b87', .6, cvar=.035, bevel=.02, z=.4, x0=fx(0) % 1, y0=fz(0) % 1); p.var(.07, 1.1)
for x in (-4, 0, 4): p.rect(fx(x)-.15, fz(-4.3), .3, 8.6, '#2c6f76', .72, wear=.1); [p.rect(fx(x)-.5, fz(z)-.15, 1.0, .3, '#2c6f76', .72, wear=.1) for z in (-4.3, 4.3)]
p.text('DEEP', fx(-2), fz(3.4), .95, '#2c6f76', 'black', k=.6, wear=.2); p.text('(it was)', fx(-2), fz(4.12), .34, '#2c6f76', 'hand', k=.65, wear=.12)
st = np.clip((p.noise(2.2)-.52)*3, 0, 1); p.tint(st, '#b8a684', .3, rough=.6); p.tint(np.clip(p.noise(.8)-.66, 0, 1)*2, '#6b7a5e', .34, rough=.75)
for x, z, r in ((2.0, 1.4, .95), (3.1, 2.1, .6), (-5.4, 2.6, .55), (-2.6, -2.7, .7), (5.6, -3.4, .5)): p.blob(fx(x), fz(z), r, '#5fb0ad', .6, .02, -1, ragged=.4, edge=10)
rn = random.Random(3)
for i in range(60):       # autumn blew in
    x, y = rn.uniform(.1, W-.2), rn.uniform(.1, D-.1); a = rn.uniform(0, 6.3); c = rn.choice(['#c8702f', '#d99a3a', '#a4502c'])
    if min(x, y) > 1.1 and rn.random() < .7: continue
    p.poly([(x+.09*math.cos(a), y+.09*math.sin(a)), (x+.04*math.cos(a+1.5), y+.04*math.sin(a+1.5)), (x-.09*math.cos(a), y-.09*math.sin(a)), (x+.04*math.cos(a-1.5), y+.04*math.sin(a-1.5))], c, .95, z=.4, rough=.8)
for a in ((3, 8, 1.2, 30), (10.5, 4, 1.4, 120), (7.4, 10.5, 1.0, -10)): p.crack(*a, c='#2f5552')
pawtrail(p, [(fx(5.9), fz(-5)), (fx(4.5), fz(-3.4)), (fx(1.5), fz(-2.2)), (fx(-3.2), fz(-3.4))], c='#4a6f64', k=.5, s=.085)
E.mat('floor', img=p.save(), grime=0, bumpk=.5, bdist=.012)
with E.obj('floor'): E.ground(PX, PZ, X1, Z1, 0, 'floor', dens=1.1)
E.mat('screed', '#a9a698', .9, var=.2, bump=.15, grime=0); E.mat('earth', '#86654e', .9, var=.25, bump=.2, grime=0); E.mat('tilew', '#d9ebe0', .35, var=.06, grime=.1)
slab(E, X0-T_, Z0-T_, X1+.1, Z1+.1, [(.12, 'tilew', 0), (.26, 'screed', .05), (.4, 'earth', .02), (.24, 'dteal', .18)], y=-.02); E.ground(PX, Z1-.03, X1+.1, Z1+.1, -.004, 'tilew'); E.ground(X1-.03, PZ, X1+.1, Z1-.03, -.004, 'tilew')
with E.at(0, 0, Z1+.06):     # plumbing, and what the filter ate
    E.tube([(-9.3, -.55, 0), (-2, -.55, 0), (-2, -.3, 0), (6.8, -.3, 0)], .08, 'steel'); 
    with E.at(-5.2, -.3, .02, rz=20): E.tube([(.09*math.cos(a)-.1, .09*math.sin(a), 0) for a in np.linspace(0, 6.28, 11)[:-1]], .02, 'tomato', 5, closed=True); E.tube([(.09*math.cos(a)+.12, .09*math.sin(a), 0) for a in np.linspace(0, 6.28, 11)[:-1]], .02, 'tomato', 5, closed=True)
    with E.at(2.4, -.55, 0): E.lathe([(0, 0), (.09, 0), (.1, .16), (.05, .22), (0, .23)], 'vinylM', 9); E.ball(0, .28, .01, .06, 'vinylM', 8, 5)
with E.at(X1+.06, 0, 0, ry=90): E.tube([(-5.8, -.3, 0), (3, -.3, 0), (3, -.6, 0), (8, -.6, 0)], .08, 'steel')

def basin(name, w, marks):
    p = Paint(name, w, DK, 130, '#b9e0d6', .28); p.tiles(.25, .25, .012, '#6fa39c', .6, cvar=.06, rvar=.1, bevel=.014, alt='#8fcabf', altk=.7); p.var(.07, .8)
    p.rect(0, .12, w, .25, 'tomato', .88, z=0); p.tiles(.25, .25, .012, '#7d3a2c', .0, cvar=0); [p.text(t, x, .66, .3, '#23585e', 'black', k=.9, wear=.05) for x, t in marks]
    p.tint(np.clip(p.noise(1.0)-.35, 0, 1)*np.linspace(-.1, 1.3, p.H)[:, None], '#8d7a52', .55); [p.rect(x, .4, .05+.05*(i % 2), .9, '#5d7a62', .35, blur=.05) for i, x in enumerate(np.arange(.9, w, 1.9))]; return p
p = basin('pool_basin_back', W, [(3.4, '2.0 m'), (7.8, '2.1 m-ish'), (10.6, 'TOO DEEP')]); E.mat('basin1', img=p.save(), grime=0, bumpk=.5)
p = basin('pool_basin_left', D, [(3.6, 'NO DIVING'), (8.4, '2.0 m')]); E.mat('basin2', img=p.save(), grime=0, bumpk=.5)
with E.at(PX, 0, PZ): wall(E, W, DK, .3, 'basin1', 'tilew')
with E.at(PX, 0, Z1, ry=90): wall(E, D, DK, .3, 'basin2', 'tilew')
# deck
def deckmap(name, w, d): p = Paint(name, w, d, 90, '#e2d3b4', .55); p.tiles(.5, .5, .012, '#8f8064', .55, cvar=.07, rvar=.1, bevel=.014, alt='#d9a184', altk=.45); p.var(.08, .8); p.tint(np.clip(p.noise(.9)-.62, 0, 1)*1.6, '#6f6450', .5); return p
E.mat('deck1', img=deckmap('pool_deck1', X1-X0, PZ-Z0).save(), grime=0, bumpk=.4); E.mat('deck2', img=deckmap('pool_deck2', PX-X0, Z1-PZ).save(), grime=0, bumpk=.4)
E.ground(X0, Z0, X1, PZ-.02, DK, 'deck1'); E.ground(X0, PZ-.02, PX-.02, Z1, DK, 'deck2')
E.add([(X1, 0, PZ-.3), (X1, 0, Z0), (X1, DK, Z0), (X1, DK, PZ-.3)], [(0, 1, 2, 3)], 'tilew'); E.add([(X0, 0, Z1), (PX-.3, 0, Z1), (PX-.3, DK, Z1), (X0, DK, Z1)], [(0, 1, 2, 3)], 'tilew')
E.box((PX+X1)/2, DK-.03, PZ-.12, X1-PX+.0, .1, .34, 'cream', .04); E.box(PX-.12, DK-.03, (PZ+Z1)/2-.12, .34, .1, Z1-PZ+.22, 'cream', .04)
# hall walls
def hall(name, w):
    p = Paint(name, w, H, 110, '#efe2c4', .6); p.tiles(.3, .15, .008, '#b9a98a', .5, .5, cvar=.045, bevel=.012); xx = np.arange(p.W)/p.ppm; yy = np.arange(p.H)[:, None]/p.ppm
    for k, (c, y0, a, f, ph) in enumerate((('#8fd0c4', 1.42, .13, 1.7, 0), ('#4f9c9c', 1.68, .12, 2.1, 1.2), ('#2f7f7a', 1.95, .11, 1.5, 2.5))): p.tint(np.clip((yy-(y0+a*np.sin(xx*f+ph)))*60, 0, 1), c, .9)
    p.var(.07, 1); p.tint(np.clip(p.noise(.8)-.68, 0, 1)*2, '#7a7358', .5); return p
p = hall('pool_back', X1-X0); E.mat('backwall', img=p.save(), grime=0, bumpk=.4)
WINS = [(2.6, 4.9), (5.4, 7.7), (8.2, 10.5)]; 
def dawn(p): p.tint(np.linspace(0, 1, p.H)[:, None]**1.2*np.ones((1, p.W)), '#ffb27a', 1); p.tint(np.clip(np.linspace(-1.2, 1, p.H), 0, 1)[:, None]**2*np.ones((1, p.W)), '#ffd9a0', .8); p.tint(np.clip(p.noise(.5)-.6, 0, 1)*2*np.linspace(1, .2, p.H)[:, None], '#ffe3c4', .6); [p.poly([(x-.16, 1.4), (x, 1.4-h), (x+.16, 1.4)], '#2b5a60', .95) for x, h in [(i*.17, .32+.3*((i*7) % 5)/5) for i in range(15)]]
poster(E, 'dawn', 2.3, 1.4, dawn, base='#5fa9b4', ppm=110); nt = E.mats['dawn'].node_tree; bs = nt.nodes['Principled BSDF']; nt.links.new(bs.inputs['Base Color'].links[0].from_socket, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1.1
with E.at(X0, DK, Z0):
    wall(E, X1-X0, H, T_, 'backwall', 'cream', [(a, .72, b, 2.1, .3) for a, b in WINS]); E.box((X1-X0)/2, H, -T_/2, X1-X0+.1, .12, T_+.12, 'teal', .03)
    for a, b in WINS:
        c = (a+b)/2; E.quad(c, 1.41, -.28, b-a, 1.38, 'dawn'); E.box(c, .66, .04, b-a+.2, .08, .2, 'teal', .02); E.box(c, 2.06, .0, b-a+.16, .08, .12, 'teal', .02)
        for i in range(4): E.box(a+(b-a)*i/3, .72, -.02, .06, 1.38, .08, 'teal', .012)
        E.box(c, 1.38, -.02, b-a, .05, .06, 'teal', .012)
    with E.at(WINS[1][0]+.38, 1.72, .05, rz=0): 
        for r in (-32, 28):
            with E.at(rz=r): E.quad(0, 0, 0, .8, .06, 'tape')
    poster(E, 'norules', 1.15, .74, lambda p: (p.rect(.03, .03, 1.09, .68, 'cream'), p.rect(.05, .05, 1.05, .64, '#2f7f7a'), p.text('NO RUNNING\nNO DIVING\nNO A.I.', .56, .36, .165, 'cream', wob=1), p.line([(.24, .54), (.88, .52)], .035, 'tomato', wear=.05)), ppm=230); pin(E, 'norules', 1.55, 1.38, 1.15, .74, z=.03, tape=False, curl=0, rz=-2)
    with E.at(12.6, 1.7, .08): E.box(0, -.32, -.03, 2.6, .78, .06, 'ink', .03); E.neon('DEEP END', 0, -.15, .04, .42, 'glow_tomato', r=.024); E.tube([(-1.1+i*.11, -.23+.035*math.sin(i*1.25), .03) for i in range(21)], .015, 'glow_mint', 5)
    with E.at(14.6, 0, 0):         # way in: door on the deck
        E.box(0, 0, .02, 1.16, 2.1, .1, 'dteal', .02); E.quad(0, 1.0, .075, .92, 1.96, 'glow_mustard')
        with E.at(-.46, 0, .09, ry=-35): E.box(.45, 0, 0, .9, 1.96, .05, 'tomato', .012); E.box(.45, 1.15, .02, .55, .5, .02, 'cream', .01); E.box(.8, .95, .03, .05, .2, .03, 'steel', .008)
    with E.at(11.05, 1.9, .05): fan(E, 'spin_vent', .26, 5, 'steel'); E.cyl(0, 0, -.04, .31, .05, 'dark', 16, axis='z', b=0)
    pipe(E, [(.3, 2.2, .1), (2.3, 2.2, .1)], .06, 'copper')
E.quad
p = hall('pool_left', Z1-Z0); p.text('SHALLOW THOUGHTS ONLY', 7.2, .55, .46, '#2f7f7a', 'black', wob=1.5, k=.9, wear=.12); E.mat('leftwall', img=p.save(), grime=0, bumpk=.4)
with E.at(X0, DK, Z1, ry=90): wall(E, Z1-Z0, H, T_, 'leftwall', 'cream'); E.box((Z1-Z0)/2, H, -T_/2, Z1-Z0+.1, .12, T_+.12, 'teal', .03)

# ---- deck, back
def duck(s=1):
    with E.at(k=s):
        E.lathe([(0, 0), (.3, .02), (.46, .18), (.45, .34), (.3, .48), (0, .52)], 'vinylM', 16, wob=lambda a, h: 1+.22*max(0, math.cos(a))**2); E.ball(-.14, .72, 0, .27, 'vinylM', 14, 8)
        E.prism([(.42, .3), (.68, .52), (.62, .3), (.45, .18)], .24, 'vinylM', z=-.12)
        with E.at(-.4, .7, 0): E.box(-.03, -.05, 0, .2, .045, .2, 'vinylT', .02); E.box(-.02, .0, 0, .16, .04, .17, 'vinylT', .02)
        for sz in (-1, 1): E.ball(-.31, .8, sz*.15, .042, 'ink', 8, 5); E.ball(.05, .3, sz*.36, .16, 'vinylM', 10, 5, sy=.75, sz=.45)
def ring(m1, m2, r=.34, t=.1):
    n = 16
    for q in range(8): E.tube([(r*math.cos(a), 0, r*math.sin(a)) for a in np.linspace(q*math.pi/4, (q+1)*math.pi/4, 3)], t, m1 if q % 2 else m2, 8, caps=False)
def chair(h=1.5):
    for sx in (-1, 1): E.tube([(sx*.42, 0, .35), (sx*.27, h, .12)], .035, 'white', 6); E.tube([(sx*.42, 0, -.4), (sx*.27, h+.5, -.22)], .035, 'white', 6)
    for i in range(4): t = (i+.7)/5; E.box(0, t*h, .35-.23*t, .8-.28*t, .04, .1, 'wood', .01)
    E.box(0, h, -.04, .64, .06, .46, 'tomato', .02); E.box(0, h+.2, -.23, .62, .3, .05, 'tomato', .02); E.tube([(-.32, h+.25, -.15), (-.34, h+.25, .2)], .025, 'white', 5); E.tube([(.32, h+.25, -.15), (.34, h+.25, .2)], .025, 'white', 5)
with E.at(-5.7, DK, -7.0, ry=20): chair(1.25)
with E.at(-5.45, DK+1.33, -7.0, ry=-40): E.ball(0, .12, 0, .13, 'vinylN', 9, 6)                              # lifeguard on duty
E.tube([(-5.95, DK+1.4, -6.72), (-5.9, DK+1.0, -6.7)], .02, 'tomato', 5)
with E.at(-3.1, DK, -7.25, ry=128): duck(1.35)
# springboard: technically still legal
with E.at(-1.0, DK, -6.7): E.box(0, 0, -.35, .7, .42, .5, 'teal', .04); E.box(0, .42, .2, .56, .06, 2.0, 'cream', .02); E.box(0, .485, .75, .5, .012, .8, 'tomato', .003); [E.tube([(sx*.33, .0, -.55), (sx*.33, .95, -.55), (sx*.33, .95, .1), (sx*.33, .4, .15)], .022, 'chrome', 6) for sx in (-1, 1)]
poster(E, 'long', .46, .2, lambda p: p.text('LONG WAY', .23, .1, .075, 'ink', wob=2), base='mustard', ppm=360)
for i, x in enumerate((.75, 1.95, 3.15)):
    t = ('1', '2', 'oops')[i]; poster(E, 'blk%d' % i, .4, .34, lambda p, t=t: p.text(t, .2, .17, .26 if len(t) < 3 else .15, 'cream', wob=3), base='#d9482a', ppm=260)
    with E.at(x, DK, -6.45): E.box(0, 0, 0, .56, .5, .5, 'cream', .03, tz=.8); E.box(0, .5, .02, .6, .05, .5, 'teal', .015); E.quad(0, .27, .252, .38, .32, 'blk%d' % i, dens=1.8)
with E.at(2.2, DK, -7.6): E.box(0, .36, 0, 2.6, .06, .42, 'wood', .02); [E.box(sx, 0, 0, .08, .36, .36, 'dsteel', .015) for sx in (-1, 0, 1)]
for i, (x, m) in enumerate(((1.3, 'cT'), (2.0, 'cM'), (3.1, 'cN'))):
    with E.at(x, DK+.42, -7.6, ry=i*9-9): [E.box(0, j*.08, 0, .4, .075, .32, m if j % 2 else 'cC', .028) for j in range(2+i % 2*2)]
with E.at(2.6, DK+.42, -7.55, ry=20): E.box(0, 0, 0, .3, .2, .16, 'vinylC', .03); E.ball(0, .23, 0, .06, 'tomato', 6, 4)
# steps down into the basin (raccoon-built)
for i in range(5):
    h = DK*(5-i)/5-.12; x = 3.75+i*.56; m = ('wood', 'wood2', 'card', 'wood', 'cream')[i]
    with E.at(x, 0, PZ+.42, ry=(-2, 3, -3, 2, 0)[i]): E.box(0, 0, 0, .54, max(.1, h), .74, m, .02); E.box(0, h*.5, .375, .4, .05, .012, 'tape', .003)
E.tube([(3.5, DK, PZ+.84), (3.5, DK+.8, PZ+.84), (6.2, .95, PZ+.84), (6.2, 0, PZ+.84)], .024, 'copper', 6)
# ---- basin dressing
def ladder(x, y, z, ry):
    with E.at(x, y, z, ry=ry): 
        for sx in (-1, 1): E.tube([(sx*.25, .35, .13), (sx*.25, DK+.45, .13), (sx*.25, DK+.62, -.05), (sx*.25, DK+.5, -.3), (sx*.25, DK, -.35)], .026, 'chrome', 6, n=2)
        for i in range(4): E.box(0, .45+i*.3, .13, .5, .035, .1, 'chrome', .01)
ladder(PX, 0, .4, 90); ladder(.75, 0, PZ, 0)
def pool_lamp(name=None):
    E.cyl(0, 0, 0, .2, .04, 'chrome', 16, axis='z')
    if name:
        with E.at(z=.04):
            with E.obj(name): E.cyl(0, 0, 0, .14, .02, 'glow_mint', 14, axis='z')
    else: E.cyl(0, 0, .03, .14, .02, 'glow_mint', 14, axis='z')
for x, n in ((-5.6, None), (-1.9, None), (2.3, 'flicker_lamp')):
    with E.at(x, .72, PZ): pool_lamp(n)
for z in (-2.2, 2.6):
    with E.at(PX, .72, z, ry=90): pool_lamp()
with E.at(-.35, .5, PZ): outlet(E, 2); E.tube([(0, .1, .03), (0, 1.1, .03)], .016, 'ink', 5)
with E.at(PX, .5, -.75, ry=90): outlet(E, 2); E.tube([(0, .1, .03), (0, 1.1, .03)], .016, 'ink', 5)
with E.at(2.9, .95, PZ): outlet(E, 1); E.tube([(0, .1, .03), (0, .62, .03)], .016, 'ink', 5)
with E.at(-6.45, .1, -5.4): ring('vinylT', 'vinylC'); 
with E.at(-6.42, .28, -5.42, ry=20): ring('vinylM', 'vinylN')
with E.at(-6.4, .5, -5.2, rx=35, rz=-25): ring('vinylP', 'vinylC', .3)
with E.at(-4.6, 0, -5.45): 
    for i in range(30): a = i*.55; r = .2+.004*i; E.cyl(r*math.cos(a), .02+.003*i, r*math.sin(a), .05, .07, ('vinylT', 'vinylC')[i // 3 % 2], 7)                  # lane rope
with E.at(-3.4, 0, -5.5, ry=12): cardbox(E, .6, .45, .5)
with E.at(-3.4, .25, -5.5): E.ball(-.08, .25, 0, .14, 'vinylT', 9, 6); E.ball(.13, .22, .05, .12, 'vinylN', 9, 6)
with E.at(1.6, 0, -5.5, ry=-6): crate(E, .6, .32, .45)
with E.at(1.6, .05, -5.5): bag(E, .22, 'bag2', 4)
with E.at(-6.4, 0, 3.75):           # slide, end first
    for sx in (-1, 1): E.tube([(sx*.36, DK+.15, 1.7), (sx*.36, DK+.1, 1.3), (sx*.36, .75, .1), (sx*.36, .32, -.9), (sx*.36, .3, -1.35)], .05, 'vinylT', 6, n=3)
    P = catmull([(0, DK, 1.7), (0, DK-.03, 1.3), (0, .6, .1), (0, .18, -.9), (0, .16, -1.35)], 4); V = []; F = []
    for q in P: V += [(-.36, q[1]+.08, q[2]), (-.2, q[1], q[2]), (.2, q[1], q[2]), (.36, q[1]+.08, q[2])]
    for i in range(len(P)-1): F += [(i*4+k, i*4+k+1, (i+1)*4+k+1, (i+1)*4+k) for k in range(3)]
    E.add(V, F, 'vinylM', angle=80); [E.box(0, 0, z, .5, y, .07, 'steel', .01) for z, y in ((-.9, .2), (.1, .6))]
with E.at(-6.4, 0, 1.75, ry=80): E.box(0, 0, 0, .9, .14, .62, 'cT', .05); E.box(0, .14, 0, .8, .08, .55, 'cC', .035)            # crash pad
with E.at(-6.45, 0, -3.4, ry=75): cardbox(E, .62, .5, .55, open=False)
with E.at(-6.45, .5, -3.4, ry=95): books(E)
with E.at(-6.4, 0, -4.2): bucket(E, 'mustard', .19, .3, 'glass')
with E.at(6.45, 0, 5.35, ry=20): cone(E)
with E.at(-5.0, 0, 5.45, ry=120, rz=0): duck(.42)
with E.at(5.4, 0, 5.5, ry=15): E.box(0, 0, 0, .5, .05, .34, 'cP', .02)
# ---- deck, left: changing cabins, towels, plants
for i in range(3):
    z = -5.55+i*1.28; m = ('tomato', 'mustard', 'teal')[i]
    with E.at(-8.45, DK, z, ry=90):
        E.box(0, 0, 0, 1.22, 1.85, 1.1, 'cream', .03); E.box(0, 1.85, .04, 1.32, .08, 1.24, m, .03)
        for k in range(5): E.box(-.42+k*.21, .16, .56, .2, 1.52, .03, m if k % 2 == 0 else 'cream', .008)
        E.cyl(.3, .9, .57, .03, .04, 'chrome', 8, axis='z'); t = ('1', '2', 'NAP')[i]; poster(E, 'cab%d' % i, .34, .26, lambda p, t=t: p.text(t, .17, .13, .2 if len(t) < 3 else .13, 'ink', wob=3), ppm=260); E.quad(0, 1.42, .58, .34, .26, 'cab%d' % i, dens=1.8)
        if i == 1: cloth(E, 0, 0, 'cT') if False else E.box(-.3, .95, .6, .34, .62, .05, 'cN', .02)
with E.at(-8.45, DK+1.93, -5.5): cardbox(E, .6, .4, .5)
with E.at(-8.5, DK+1.93, -4.3, ry=30): ring('vinylN', 'vinylC'); 
with E.at(-8.6, DK, -1.2): plant(E, 1.15, 12, 'tomato', seed=4, r=.24, spread=.42)
with E.at(-7.75, DK, .35, ry=70):    # sun lounger, indoors, at night
    E.box(0, .24, .2, .66, .07, 1.2, 'cM', .03); 
    with E.at(0, .28, -.4, rx=-48): E.box(0, 0, -.32, .66, .07, .72, 'cM', .03)
    [E.tube([(sx*.3, 0, z), (sx*.3, .26, z)], .02, 'white', 5) for sx in (-1, 1) for z in (-.3, .7)]; E.box(-.1, .32, -.0, .36, .05, .3, 'cT', .02)
with E.at(-7.6, DK, 1.25): E.cyl(0, 0, 0, .05, .36, 'white', 8); E.cyl(0, .36, 0, .24, .03, 'white', 14); 
with E.at(-7.6, DK+.39, 1.25): cup(E, 'tomato', .05, .13, 'glow_mustard')
with E.at(-8.55, DK, 2.35, ry=90): 
    E.box(0, 0, 0, 1.3, 1.9, .6, 'steel', .03); [(E.box(-.42+k*.42, .08, .3, .39, 1.74, .025, ('mint', 'mint', 'mustard')[k], .012), E.box(-.42+k*.42, 1.5, .315, .22, .03, .01, 'dark', .002), E.box(-.3+k*.42, .9, .32, .03, .12, .02, 'steel', .005)) for k in range(3)]
    E.quad(.42, 1.2, .32, .3, .09, 'tape')
with E.at(-8.55, DK+1.9, 2.35, ry=140): duck(.55)
with E.at(-8.45, DK, 4.2, ry=90): 
    E.box(0, 0, 0, 1.6, .95, .6, 'teal', .03); E.box(0, .95, .03, 1.75, .07, .75, 'cream', .02); poster(E, 'fries', 1.2, .5, lambda p: (p.text('FRIES', .6, .17, .25, 'tomato', wob=3), p.text('(wet) (dry)', .6, .39, .13, 'ink', 'hand')), base='mustard', ppm=230); E.quad(0, .5, .305, 1.25, .52, 'fries', dens=1.6)
    with E.at(-.5, 1.02, .05): E.box(0, 0, 0, .4, .34, .4, 'cream', .03); E.box(0, .06, .2, .28, .18, .012, 'glow_mustard', .004)
    with E.at(.1, 1.02, 0): can(E); 
    with E.at(.3, 1.02, .1): can(E, 'mint')
    with E.at(.6, 1.02, 0): plant(E, .4, 7, 'cream', seed=9, r=.07, spread=.13)
for i, m in enumerate(('cT', 'cM', 'cP')):
    with E.at(PX-.1, DK+.09, -.1+0-1.6-.9*i*0, ry=90): pass
with E.at(PX+.075, DK+.06, -3.0, ry=90): cloth(E, .55, .62, 'cT', .015, 2, (5, 4)); 
with E.at(PX+.075, DK+.06, -1.55, ry=90): cloth(E, .5, .5, 'cM', .015, 2, (5, 4))
# bunting + bulbs
bulbs(E, (X0+.06, DK+2.1, Z1-.2), (X0+.06, DK+2.1, -1.0), 12, .16, .045, 'glow_cream'); bulbs(E, (X0+.06, DK+2.15, -1.0), (-6.6, DK+2.25, Z0+.08), 9, .25, .045, 'glow_cream')
for i in range(16):
    t = (i+.5)/16; x = -6.4+t*9.9; y = DK+2.28-.16*4*((t*3) % 1)*(1-(t*3) % 1); E.add([(x-.14, y, Z0+.14), (x, y-.27, Z0+.14), (x+.14, y, Z0+.14)], [(0, 1, 2)], CL[i % 5])

E.info.update(outlets=[[-.35, .5, PZ+.06], [PX+.06, .5, -.75], [2.9, .95, PZ+.06]], smoke=[[6.0, .02, 4.6]])
with E.at(6.0, 0, 4.6): E.box(0, -.01, 0, .6, .02, .6, 'dsteel', .006); [E.box(0, .008, -.2+i*.1, .46, .01, .045, 'dark', .002) for i in range(5)]
def ref(p): p.a = p.a*(1+np.linspace(3, 8, p.H)[:, None, None]); [(p.rect(.2+i*1.3, .3, .95, .55, '#ffc18a'), p.rect(.2+i*1.3, .55, .95, .3, '#ffe0b0', .8, .05)) for i in range(3)]
E.card(-12, 16, -12, 40, 18, ref, 1.3, ry=45, rx=42)
E.world('#5fa5ab', .7); E.light('AREA', (8, 14, 6), 2250, '#ffcf9c', 2.2, to=(-.5, 0, -.5)); E.light('AREA', (-8, 14, 12), 520, '#8fdad8', 7, to=(0, 0, 0))
for a, b in WINS: E.light('AREA', (X0+(a+b)/2, DK+1.4, Z0+.05), 95, '#ffb27a', 1.6, to=(X0+(a+b)/2, 0, -4))
for x in (-5.6, -1.9): E.light('POINT', (x, .72, PZ+.3), 12, '#7dffcf', .15)
for z in (-2.2, 2.6): E.light('POINT', (PX+.3, .72, z), 12, '#7dffcf', .15)
E.light('POINT', (3.5, DK+1.7, Z0+.5), 22, '#ff5a35', .4); E.light('SPOT', (5.5, DK+1.6, Z0+.2), 110, '#ffb05a', .3, to=(5.5, 0, -5), spot=100)
E.light('AREA', (3, .6, 18), 1000, '#8fd6cc', 5, to=(0, -.6, 5)); E.light('AREA', (18, .6, 3), 1000, '#ffc890', 5, to=(6, -.6, 0))
E.exposure = .95; E.sat = 1.15
E.main()
