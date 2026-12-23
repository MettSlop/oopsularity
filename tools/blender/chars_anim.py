"""Skeleton, pose solver (two-bone IK with a bit of rubber hose), spring bones for overlap, and the clips.
A pose is written in body-relative terms so one clip fits every character; personalities tweak or replace clips."""
import numpy as np
from chars_core import rot, arc, unit, V
TAU = 2 * np.pi
def quat(R):
    m = np.asarray(R); t = np.trace(m)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2
        q = [0] * 4; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s
    return np.array(q) / np.linalg.norm(q)

class Skel:
    def __init__(s): s.n = []; s.pos = {}; s.par = {}; s.jig = []
    def add(s, n, pos, par): s.n.append(n); s.pos[n] = np.array(pos, float); s.par[n] = par
    def off(s, n): return s.pos[n] - (s.pos[s.par[n]] if s.par[n] else 0)
    def spring(s, n, tip, k=160, c=9, mx=50, g=0): s.jig.append((n, np.array(tip, float) - s.pos[n], k, c, mx, g))

def biped(c):
    """c: dict of rest points (left side only for pairs)."""
    s = Skel(); s.add('root', (0, 0, 0), None); s.add('hips', c['hips'], 'root'); s.add('spine', c['spine'], 'hips'); s.add('chest', c['chest'], 'spine')
    p = 'chest'
    for i, q in enumerate(c['neck']): n = 'neck' + (str(i + 1) if i else ''); s.add(n, q, p); p = n
    s.add('head', c['head'], p); m = lambda q: V(-q[0], q[1], q[2])
    for sd, f in (('L', lambda q: V(*q)), ('R', m)):
        for n, q, par in (('arm', c['arm'][0], 'chest'), ('fore', c['arm'][1], 'arm_'), ('hand', c['arm'][2], 'fore_'), ('leg', c['leg'][0], 'hips'), ('shin', c['leg'][1], 'leg_'), ('foot', c['leg'][2], 'shin_')):
            s.add(f'{n}_{sd}', f(q), par + sd if par.endswith('_') else par)
        for n in ('eye', 'lid', 'lidb'): s.add(f'{n}_{sd}', f(c['eye']), 'head')
        s.add(f'brow_{sd}', f(c['brow']), 'head')
        if 'ear' in c: s.add(f'ear_{sd}', f(c['ear'][0]), 'head'); s.spring(f'ear_{sd}', f(c['ear'][1]), 260, 11, 32)
    s.add('mouth', c['mouth'], 'head')
    if 'jaw' in c: s.add('jaw', c['jaw'], 'head')
    p = 'hips'
    for i, q in enumerate(c.get('tail', [])[:-1]):
        s.add(f'tail{i+1}', q, p); p = f'tail{i+1}'; s.spring(p, c['tail'][i + 1], *c.get('tailk', (130 - 14 * i, 8, 38)))
    for n, q, par, tip, *k in c.get('extra', []):
        s.add(n, q, par)
        if tip is not None: s.spring(n, tip, *k)
    s.c = c; s.eye_r = c['eye_r']; s.legrest = {}; return s

class Pose:
    def __init__(s, **k):
        s.hip = V(0, 0, 0); s.hipr = s.spine = s.chest = s.neck = s.head = (0, 0, 0)
        s.hL = s.hR = (.45, -.82, .2); s.hrL = s.hrR = (0, 0, 0); s.pole = (.5, -.35, -.9)
        s.fL = s.fR = (0, 0, 0, 0, 0); s.sit = 0; s.lid = (.3, .3); s.lidb = 0; s.tilt = 0; s.gaze = (0, 0); s.pup = 1; s.brow = (0, 0); s.brow2 = 0
        s.mouth = (1, .02); s.jaw = 0; s.sq = 1; s.x = {}; s.root = V(0, 0, 0); s.foll = .0
        s.set(**k)
    def set(s, **k):
        for a, b in k.items(): assert hasattr(s, a), a; setattr(s, a, b)
        return s
    def add(s, **k):
        for a, b in k.items(): setattr(s, a, tuple(np.add(getattr(s, a), b)) if np.ndim(b) else getattr(s, a) + b)
        return s

def ik(A, B, C, tgt, pole, stretch):
    """Rest joints A,B,C; returns world rotations for the two bones, and the stretch factor. A is also the posed origin's rest."""
    l1, l2 = np.linalg.norm(B - A), np.linalg.norm(C - B); d = np.linalg.norm(tgt); u = tgt / (d + 1e-9); mx = (l1 + l2) * .998; k = 1
    if d > mx: k = min(d / mx, stretch); d = mx
    d = max(d, abs(l1 - l2) + .15 * min(l1, l2)); a = (l1 * l1 + d * d - l2 * l2) / (2 * d); h = np.sqrt(max(0, l1 * l1 - a * a))
    w = np.asarray(pole, float); w = unit(w - (w @ u) * u); e = u * a + w * h; t = u * d
    return arc(B - A, e), arc(C - B, t - e), k

def solve(s, p):
    """Pose -> {joint: (T, R, S)} local."""
    L = {n: [s.off(n).copy(), np.eye(3), np.ones(3)] for n in s.n}; W = {}
    def world(n):
        T, R, S = L[n]; q = s.par[n]
        W[n] = (T, R) if q is None else (W[q][0] + W[q][1] @ T, W[q][1] @ R)
    R = lambda r: r if isinstance(r, np.ndarray) and r.ndim == 2 else rot(*r)
    world('root'); L['hips'][0] += p.hip; L['hips'][1] = R(p.hipr); world('hips')
    L['spine'][1] = R(p.spine); L['chest'][1] = R(p.chest); world('spine'); world('chest')
    nk = [n for n in s.n if n.startswith('neck')]
    for i, n in enumerate(nk): r = p.neck[i] if np.ndim(p.neck[0]) else np.array(p.neck) / len(nk); L[n][1] = R(tuple(r)); world(n)
    L['head'][1] = R(p.head); world('head')
    for sd, m in (('L', 1), ('R', -1)):
        A, B, C = (s.pos[f'{n}_{sd}'] for n in ('arm', 'fore', 'hand')); al = np.linalg.norm(B - A) + np.linalg.norm(C - B)
        h = np.array(getattr(p, 'h' + sd), float) * al; h[0] *= m; pl = np.array(p.pole, float); pl[0] *= m
        r1, r2, k = ik(A, B, C, h, pl, 1.3); L[f'arm_{sd}'][1] = r1; L[f'fore_{sd}'][1] = r1.T @ r2
        L[f'fore_{sd}'][0] *= k; L[f'hand_{sd}'][0] *= k; e = getattr(p, 'hr' + sd); L[f'hand_{sd}'][1] = rot(e[0], e[1] * m, e[2] * m)
        A, B, C = (s.pos[f'{n}_{sd}'] for n in ('leg', 'shin', 'foot')); f = getattr(p, 'f' + sd); fo = C + np.array(f[:3]) * [m, 1, 1]
        fr = rot(f[3], f[4] * m, f[5] if len(f) > 5 else 0); hw, hR = W['hips']
        if p.sit: t = fo - A; fr2 = fr
        else: base = hw + hR @ (A - s.pos['hips']); t = hR.T @ (fo - base); fr2 = hR.T @ fr
        r1, r2, k = ik(A, B, C, t, hR.T @ np.array(s.c.get('knee', (.25 * m, .1, 1))) if not p.sit else (.3 * m, 1, .3), 1.35)
        L[f'leg_{sd}'][1] = r1; L[f'shin_{sd}'][1] = r1.T @ r2; L[f'shin_{sd}'][0] *= k; L[f'foot_{sd}'][0] *= k; L[f'foot_{sd}'][1] = r2.T @ fr2
        i = 0 if sd == 'L' else 1; ld = p.lid if np.ndim(p.lid) else (p.lid, p.lid); g = p.gaze if len(p.gaze) == 2 else p.gaze[2 * i:2 * i + 2]
        q = p.pup; er = s.eye_r; L[f'eye_{sd}'][1] = rot(-g[1], g[0], 0); L[f'eye_{sd}'][2] = V(q, q, 1 + max(0, (1 - q)) * .22)
        L[f'lid_{sd}'][1] = rot(0, 0, m * p.tilt) @ rot(-66 + 146 * ld[i], 0, 0); L[f'lidb_{sd}'][1] = rot(72 - 90 * p.lidb, 0, 0)
        L[f'brow_{sd}'][1] = rot(0, 0, m * p.brow[1]); L[f'brow_{sd}'][0] = L[f'brow_{sd}'][0] + V(0, (p.brow[0] + (p.brow2 if i else 0)) * er * s.c.get('browk', 1), 0)
    L['mouth'][2] = V(max(p.mouth[0], .02), max(p.mouth[1], .02), max(.3, min(1, p.mouth[1] * 2)))
    if 'jaw' in L: L['jaw'][1] = rot(p.jaw, 0, 0)
    for n, (r, t, sc) in p.x.items():
        if n in L: L[n][1] = L[n][1] @ R(r); L[n][0] = L[n][0] + np.array(t); L[n][2] = np.ones(3) * sc
    L['root'][2] = V(p.sq ** -.5, p.sq, p.sq ** -.5); L['root'][0] = L['root'][0] + p.root
    return L

def worlds(s, L, only=None):
    W = {}
    for n in s.n:
        T, R, S = L[n]; M = np.eye(4); M[:3, :3] = R * S; M[:3, 3] = T; q = s.par[n]; W[n] = M if q is None else W[q] @ M
    return W

def springs(s, F, dt, loop):
    """Overlap: every jiggle joint chases its posed tip."""
    n = len(F); seq = (list(range(n - 1)) * 4 if loop else [0] * 20 + list(range(n)))
    for name, tip, k, c, mx, g in s.jig:
        X = [worlds(s, f) for f in F]; b = np.array([w[name][:3, 3] for w in X]); rr = [w[name][:3, :3] for w in X]; P = np.array([o + r @ tip for o, r in zip(b, rr)])
        x = P[seq[0]].copy(); v = x * 0; out = {}; pl = P[seq[0]]; l = np.linalg.norm(tip)
        for a, i in enumerate(seq):
            for u in np.linspace(.125, 1, 8): tg = pl + (P[i] - pl) * u; v += ((tg - x) * k - v * c + V(0, -g, 0)) * dt / 8; x += v * dt / 8
            if x[1] < .05: x[1] = .05
            pl = P[i]; out[i] = x.copy()
        if loop: out[n - 1] = out[0]
        for i in range(n):
            q = s.par[name]; PR = X[i][q][:3, :3]; PR = PR / np.linalg.norm(PR, axis=0); d0 = PR.T @ unit(P[i] - b[i]); d1 = PR.T @ unit(out[i] - b[i]); an = np.degrees(np.arccos(np.clip(d0 @ d1, -1, 1)))
            if an > mx: d1 = unit(d0 + (d1 - d0) * mx / an)
            F[i][name][1] = arc(d0, d1) @ F[i][name][1]
    return F

def reduce_keys(t, v, tol):
    keep = [0, len(t) - 1]; st = [(0, len(t) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        u = ((t[a + 1:b] - t[a]) / (t[b] - t[a]))[:, None]; e = np.abs(v[a + 1:b] - (v[a] + (v[b] - v[a]) * u)).max(1); i = int(e.argmax())
        if e[i] > tol: i += a + 1; keep.append(i); st += [(a, i), (i, b)]
    return np.array(sorted(keep))

def bake(s, clips, glb, jn, fps=30):
    out = []; info = {}
    for name, (dur, loop, fn) in clips.items():
        n = max(2, int(round(dur * fps))) + 1; ts = np.linspace(0, dur, n); F = [solve(s, fn(i / (n - 1))) for i in range(n)]
        if loop: F[-1] = {k: [x.copy() for x in v] for k, v in F[0].items()}
        F = springs(s, F, dur / (n - 1), loop); ch, sm = [], []
        for j in s.n:
            for path, k, tol, rest in (('translation', 0, .0012, s.off(j)), ('rotation', 1, .003, V(0, 0, 0, 1)), ('scale', 2, .008, np.ones(3))):
                v = np.array([quat(f[j][1]) if k == 1 else f[j][k] for f in F])
                if k == 1:
                    for i in range(1, n):
                        if v[i] @ v[i - 1] < 0: v[i] *= -1
                if np.abs(v - v[0]).max() < tol * .6:
                    if np.abs(v[0] - rest).max() < tol * .5: continue
                    kk = np.array([0])
                else: kk = reduce_keys(ts, v, tol)
                a = glb.acc(ts[kk].astype('<f4'), 5126, 'SCALAR', mm=True)
                b = glb.acc(np.round(v[kk] * 32767).astype('<i2'), 5122, 'VEC4', norm=True) if k == 1 else glb.acc(v[kk].astype('<f4'), 5126, 'VEC3')
                sm.append(dict(input=a, output=b, interpolation='LINEAR')); ch.append(dict(sampler=len(sm) - 1, target=dict(node=jn[j], path=path)))
        end = glb.acc(np.array([0, dur]).astype('<f4'), 5126, 'SCALAR', mm=True); sm.append(dict(input=end, output=glb.acc(np.ones((2, 3)).astype('<f4'), 5126, 'VEC3')))
        # keep exact clip length even when everything reduced away: reuse any joint not already scaled
        used = {c['target']['node'] for c in ch if c['target']['path'] == 'scale'}; free = next(jn[j] for j in s.n if jn[j] not in used)
        ch.append(dict(sampler=len(sm) - 1, target=dict(node=free, path='scale')))
        out.append(dict(name=name, channels=ch, samplers=sm)); info[name] = dict(dur=round(dur, 3), loop=loop)
    glb.j['animations'] = out; return info

# ---------------------------------------------------------------- timing helpers
def S(t, ph=0, f=1): return np.sin(TAU * (t * f + ph))
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
EASE = dict(io=smooth, lin=lambda x: x, out=lambda x: 1 - (1 - x) ** 3, inn=lambda x: x ** 3, hold=lambda x: 0 * x,
            back=lambda x: 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2, el=lambda x: 1 if x >= 1 else 1 - np.exp(-6 * x) * np.cos(x * 16))
def K(t, *ks):
    """Keyframes: (time, value[, ease into it])."""
    if t <= ks[0][0]: return np.array(ks[0][1], float) if np.ndim(ks[0][1]) else ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            u = EASE[b[2] if len(b) > 2 else 'io']((t - a[0]) / (b[0] - a[0])); return np.array(a[1], float) * (1 - u) + np.array(b[1], float) * u if np.ndim(a[1]) else a[1] * (1 - u) + b[1] * u
    return np.array(ks[-1][1], float) if np.ndim(ks[-1][1]) else ks[-1][1]
def blink(t, *at, w=.035): return max([0] + [max(0, 1 - abs(t - a) / w) for a in at]) ** .6
def bump(t, a, b): return np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1))

def step(p, t, stride, st=.58, lift=.07, fl=.1, wid=0, toe=40, yaw=6):
    for sd, ph in (('L', 0), ('R', .5)):
        u = (t + ph) % 1
        if u < st: q = u / st; z = stride * (.5 - q); y = 0; pi = K(q, (0, -22), (.18, 0, 'out'), (.7, 0), (1, toe, 'inn'))
        else: q = (u - st) / (1 - st); z = stride * (smooth(q) - .5); y = lift * np.sin(np.pi * q ** .8); pi = K(q, (0, toe), (.35, toe * 1.1), (1, -22))
        y += fl * np.sin(np.radians(max(pi, 0))) * .75 + fl * .3 * np.sin(np.radians(max(-pi, 0))); p.set(**{'f' + sd: (wid, y, z, pi, yaw)})
    return p

# ---------------------------------------------------------------- clips
def clips(s, st):
    """st: personality numbers. Returns {name: (dur, loop, fn)}."""
    g = dict(lid=.3, lidb=0, tilt=0, brow=(0, 0), slouch=6, arm=(.45, -.82, .2), walkT=.56, stride=.24, lift=.07, fl=.09, bob=.022, sway=6, e=1.0, pole=(.5, -.35, -.9), wide=0, mouthw=1, jaw=24, armsw=.55, headup=-5, pup=1, legy=.02)
    g.update(st); e = g['e']; H = s.pos['head'][1]; u = H / .55; lg = s.pos['leg_L'][1] - s.pos['foot_L'][1]
    def N(**k):
        p = Pose(lid=(g['lid'],) * 2, lidb=g['lidb'], tilt=g['tilt'], brow=g['brow'], hL=g['arm'], hR=g['arm'], pole=g['pole'], pup=g['pup'], chest=(g['slouch'], 0, 0), head=(-g['slouch'] + g['headup'], 0, 0), hip=V(0, -g['legy'] * u, 0)); return p.set(**k)
    def talkmouth(p, a, w=0): p.mouth = (g['mouthw'] * (1 - .3 * w), a); p.jaw = g['jaw'] * a; return p
    def idle(t):
        b = S(t, 0, 2); p = N(); p.add(hip=V(S(t) * .012 * u, -.004 * u * (1 + b), 0), hipr=(0, 0, S(t) * 2.2), spine=(b * 1.2, 0, -S(t) * 2), chest=(b * 1.6, 0, -S(t) * 1.5))
        lk = K(t, (0, 0), (.3, 0), (.36, 1, 'back'), (.55, 1), (.61, -.8, 'back'), (.8, -.8), (.87, 0, 'back'), (1, 0))
        p.add(head=(-b * 2, lk * 20, S(t, .1) * 3 + lk * 5), gaze=(lk * 16, 0)); bl = blink(t, .33, .6, .9); p.lid = tuple(max(x, bl) for x in p.lid)
        p.hL = np.add(p.hL, (0, .03 * b, .02 * b)); p.hR = np.add(p.hR, (0, .03 * b, .02 * b)); p.x['ear_L'] = ((0, 0, -22 * bump(t, .45, .5) - 14 * bump(t, .5, .54)), (0, 0, 0), 1); return p
    def walk(t, T=1):
        p = N(); step(p, t, g['stride'], .58, g['lift'], g['fl'], -.01 * u + g['wide']); c = S(t, .08); b = S(t, -.08, 2)
        p.add(hip=V(c * .016 * u, b * g['bob'] - .012 * u, .01), hipr=(5, -S(t, .25) * 10, c * g['sway']), spine=(2, S(t, .25) * 8, -c * g['sway']), chest=(b * 2, S(t, .25) * 8, -c * 3), head=(-7 - b * 3, -S(t, .25) * 6, c * 3))
        a = S(t, .25) * g['armsw']; x = g['arm']; p.hL = (x[0] + .1, x[1] + .12 * abs(a) + .05, x[2] - a); p.hR = (x[0] + .1, x[1] + .12 * abs(a) + .05, x[2] + a)
        bl = blink(t, .5, w=.09); p.lid = tuple(max(v, bl * .0 + v) for v in p.lid); p.sq = 1 + .018 * b * e; return p
    def carry(t):
        p = walk(t); b = S(t, -.08, 2); p.add(chest=(-12, 0, 0), head=(8, 0, 0)); p.spine = (-6, 0, p.spine[2]); y = .12 + .06 * S(t, -.18, 2); p.hL = (.12, y, .8); p.hR = (.12, y, .8); p.pole = (1, -.7, -.3)
        p.set(lid=(min(g['lid'], .22),) * 2, brow=(.15, -12), mouth=(.7, .12)); return p.add(hip=(0, -.012 * u, 0))
    def work(t):
        a, b = S(t, 0, 3), S(t, .5, 3); n = S(t); p = N(); p.add(hip=V(n * .008 * u, -.012 * u + .005 * u * S(t, 0, 6), 0), chest=(9, n * 6, n * 2), head=(3 + 3 * S(t, .1, 6) * e, n * 9, -n * 4))
        p.hL = (-.02 + .1 * n, -.12 + .15 * a, .82); p.hR = (-.02 - .1 * n, -.12 + .15 * b, .82); p.hrL = (a * 18, 0, 0); p.hrR = (b * 18, 0, 0); p.pole = (1, -.5, -.4)
        p.set(gaze=(n * 14, -10), tilt=g['tilt'] + 8, brow=(-.12, 12), lid=(max(g['lid'], blink(t, .48)),) * 2); return talkmouth(p, .10 + .10 * max(0, S(t, .2, 2)), .5)
    def talk(t):
        a, b = S(t), S(t, 0, 2); p = N(); p.add(hip=V(a * .012 * u, -.006 * u * (1 + S(t, 0, 4)), 0), hipr=(0, a * 5, a * 2), chest=(-3 + 2 * b, a * 9, -a * 3), head=(-3 + 5 * S(t, .1, 2) * e, a * 8, 7 * S(t, .2) * e))
        p.hL = K(t, (0, (.55, -.35, .6)), (.12, (.75, .25, .55), 'back'), (.3, (.7, .15, .6)), (.42, (.3, -.3, .7), 'back'), (.6, (.35, -.35, .65)), (.72, (.8, .1, .5), 'back'), (.9, (.7, -.05, .5)), (1, (.55, -.35, .6)))
        p.hR = K(t, (0, (.4, -.5, .5)), (.25, (.4, -.45, .5)), (.38, (.8, .3, .5), 'back'), (.55, (.75, .15, .55)), (.7, (.35, -.4, .6), 'back'), (1, (.4, -.5, .5))); p.pole = (.9, -.7, -.4)
        m = [.5, .15, .8, .35, .1, .6, .9, .3, .05, .55, .25, .75, .1]; m[-1] = m[0]; i = min(int(t * 12), 11); f = t * 12 - i; m = m[i] * (1 - f) + m[i + 1] * f
        p.set(brow=(.25 + .2 * b, -4), lid=(max(min(g['lid'], .2), blink(t, .2, .66)),) * 2, gaze=(a * 6, 0)); return talkmouth(p, m, .3)
    def panic(t):
        a = S(t, 0, 4); b = S(t); hop = abs(S(t, 0, 2)); p = N(); w = S(t, 0, 2)
        for sd, m in (('fL', w), ('fR', -w)): p.set(**{sd: (.01, max(0, m) * .6 * lg, 0, max(0, m) * 25, 8)})
        p.set(hip=V(w * .02 * u, .012 * u * hop - .01 * u, 0), hipr=(0, 0, w * 5), spine=(-4, b * 12, -w * 5), chest=(-6, b * 14, a * 3), head=(-8 + a * 3, -b * 26, a * 6))
        p.hL = (.62 + .1 * a, .95 + .12 * w, .12 + .1 * a); p.hR = (.62 - .1 * a, .95 - .12 * w, .12 - .1 * a); p.pole = (1, .1, -.5); p.hrL = (0, 0, a * 28); p.hrR = (0, 0, -a * 28)
        p.set(lid=(0, 0), tilt=-8, brow=(.75, -16), pup=.55, gaze=(-b * 20, 0)); p.sq = 1 + .03 * S(t, .1, 4); return talkmouth(p, .85 + .15 * a)
    def cheer(t):
        y = K(t, (0, 0), (.2, 0, 'io'), (.45, 1, 'out'), (.7, 0, 'inn'), (1, 0)); cr = K(t, (0, .3), (.17, 1), (.28, 0, 'inn'), (.7, 0), (.79, .9, 'out'), (1, .3)); p = N(); air = y * .22 * u
        p.root = V(0, air, 0); p.hip = V(0, -cr * .33 * lg, 0); k = y * .35 * lg; p.fL = (.015 + .05 * u * y, k, -.05 * u * y, 35 * y, 10); p.fR = (.015 + .05 * u * y, k * .6, .02 * y, 30 * y, 10)
        up = K(t, (0, .75), (.17, 0), (.34, 1.05, 'back'), (.7, 1), (.8, .7), (1, .75)); w = S(t, 0, 3) * .08
        p.hL = np.array((.62, -.6, .3)) + np.array((-.05 + w, 1.55, -.15)) * up; p.hR = np.array((.62, -.6, .3)) + np.array((-.05 - w, 1.55, -.15)) * up; p.pole = (1, .2, -.4)
        p.set(chest=(10 * cr - 12 * y, 0, 0), head=(6 * cr - 14 * y, 0, S(t) * 5), lid=(.2 * cr, .2 * cr), lidb=.55 + .25 * y, tilt=-6, brow=(.35 + .4 * y, -8)); p.sq = K(t, (0, .97), (.17, .86), (.3, 1.13, 'out'), (.55, 1.02), (.7, 1.08), (.79, .84, 'out'), (.92, 1.03), (1, .97)); return talkmouth(p, .55 + .45 * y)
    return dict(idle=(3.2 / max(e, .5) ** .3, True, idle), walk=(g['walkT'], True, walk), work=(1.0, True, work), talk=(1.9, True, talk), panic=(.72, True, panic), cheer=(.8, True, cheer), carry=(g['walkT'] * 1.12, True, carry)), N, g, u, lg, talkmouth
