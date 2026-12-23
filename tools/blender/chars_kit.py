"""Face furniture and assembly shared by the animals."""
import numpy as np, os, json
from chars_core import *
from chars_anim import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'chars')
def vec(*a): return np.array(a, float)
def front(f2, z0=0): return lambda p: np.maximum(f2(p[:, 0], p[:, 1]), z0 - p[:, 2])
def absx(f2): return lambda u, v: f2(np.abs(u), v)
def union(*f): return lambda *a: np.min([g(*a) for g in f], 0)
def inter(*f): return lambda *a: np.max([g(*a) for g in f], 0)
def shell(b, off): return lambda p: b(p) - off

def eyes(c, r, lid, white='white', iris=None, pup=.64, lidb=None, seg=14, outd=0, look=(0, 0), hi=True):
    """Glossy ball, pupil cap on its own bone, two half-shell lids. c is the left eye's centre; outd turns eyes outward (deg)."""
    P = []; c = np.array(c, float); R = rot(0, outd, 0)
    P.append(sphere((0, 0, 0), r, white, 'x', seg, 5, 'gloss', 90, 180).xf(rot(90), c))
    th = np.degrees(np.arcsin(pup)); mk = lambda a, rr, cc, n, mat='gloss', m=3: sphere((0, 0, 0), rr, cc, 'eye_L', n, m, mat, 180 - a, 180).xf(R @ rot(90 - look[1], 0, 0) @ rot(0, 0, 0), c)
    if iris: P.append(mk(th, r * 1.015, iris, seg)); P.append(mk(th * .66, r * 1.035, 'ink', 14))
    else: P.append(mk(th, r * 1.02, 'ink', seg))
    if hi:
        for (a, b), s in (((.36, .42), .30), ((-.30, -.28), .13)):
            d = unit(vec(a * pup * 1.6, b * pup * 1.6, 1)); q = sphere((0, 0, 0), 1.0, 'white', 'eye_L', 8, 1, 'gloss', 180 - np.degrees(np.arcsin(s * pup * 1.7)), 180).xf(rot(90), (0, 0, 0)); q.v *= r * 1.055; q.xf(R @ arc((0, 0, 1), d), c); P.append(q)
    up = sphere((0, 0, 0), r * 1.09, lid, 'lid_L', seg, 5, 'vinyl', 90, 180).xf(np.eye(3), c); P.append(up)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rim = lambda b, cc: tube([vec(r * 1.075 * np.sin(x), 0, r * 1.075 * np.cos(x)) + c for x in np.linspace(-np.pi * .55, np.pi * .55, 9)], r * .075, cc, b, 4, up=(0, 1, 0))
    P.append(rim('lid_L', col(lid) * .55)); P.append(sphere((0, 0, 0), r * 1.075, lidb or lid, 'lidb_L', seg, 4, 'vinyl', 0, 90).xf(np.eye(3), c)); P.append(rim('lidb_L', col(lidb or lid) * .8))
    for q in P: q.noao = True
    P[0].bones = ['head']; return P + [q.mirror() for q in P]
def mirror_hi(P): return P

def mouth(head, f2, c, lo, hi, step=.012, h=.003, teeth=None, tongue=None, M=None, frm=1.0, bone='mouth'):
    pts = [(tongue, 'tomato')] if tongue else []
    if teeth: pts.append((teeth, 'white'))
    p = patch(f2, lo, hi, step, head, h, '#3a1420', frm=frm, bone=bone, paints=pts, edge=.002, M=M); p.noao = True; return p
def line(head, pts, r, c, bone='head', off=.001, seg=5, n=5, dz=1.0):
    """Tube drawn on the surface; pts are (x,y) seen from the front."""
    q = catmull([(x, y, 0) for x, y in pts], n); q[:, 2] = dz
    for _ in range(50): q[:, 2] -= np.clip(head(q), -.05, .3) * .8
    p = tube(q + head.normal(q) * off, [r * .6, r, r, r, r * .6], c, bone, seg, up=(0, 0, 1)); p.noao = True; return p

def rigid(parts, bone):
    for p in parts: p.bones, p.w = [bone], np.ones((len(p.v), 1))
    return parts

def export(id, sk, objs, clipset, height, extra=None, occ_with=None, rays=36, dist=.3, warp=None):
    """objs: {name: parts}. First is the body. Outfits get AO with the body present, body gets AO with its own parts."""
    if warp:  # toy proportions: (body width, body height, head scale)
        bx, by, hs = warp; nk = sk.pos['head'].copy(); kids = {'head'}; [kids.add(n) for n in sk.n if sk.par[n] in kids]; B = np.array([bx, by, bx])
        for ps in objs.values():
            for p in ps:
                hd = p.w[:, [i for i, b in enumerate(p.bones) if b in kids]].sum(1)[:, None]; p.v = p.v * B * (1 - hd) + ((p.v - nk) * hs + nk * B) * hd; p.n = unit(p.n / B * (1 - hd) + p.n * hd)
        for n in sk.n: sk.pos[n] = (sk.pos[n] - nk) * hs + nk * B if n in kids else sk.pos[n] * B
        sk.jig = [(n, t * (hs if n in kids else B), *r) for n, t, *r in sk.jig]; sk.eye_r *= hs
    names = list(objs); body = objs[names[0]]
    for n in names:
        for p in objs[n]: fix_winding(p)
        bake_ao(objs[n], body if n == names[0] else body + objs[n], dist * height, rays)
    if occ_with:  # a light contact shadow on the head etc. from the default outfit
        q = [p.copy() for p in body if p.bones == ['head']]; 
    g = GLB(); g.j['skins'] = []; jn = {}
    for n in sk.n: jn[n] = g.node(n, jn[sk.par[n]] if sk.par[n] else None, translation=sk.off(n))
    ibm = np.tile(np.eye(4, dtype='<f4'), (len(sk.n), 1, 1))
    for i, n in enumerate(sk.n): ibm[i, :3, 3] = -sk.pos[n]
    g.j['skins'].append(dict(name=id, joints=[jn[n] for n in sk.n], skeleton=jn['root'], inverseBindMatrices=g.acc(ibm.transpose(0, 2, 1).reshape(-1, 16).astype('<f4'), 5126, 'MAT4')))
    tris = {}
    for n in names: m, tris[n] = g.mesh(n, objs[n], sk.n); g.node(n, mesh=m, skin=0)
    info = bake(sk, clipset, g, jn); os.makedirs(OUT, exist_ok=True); size = g.save(os.path.join(OUT, id + '.glb'))
    ys = np.concatenate([p.v[:, 1] for p in body]); d = dict(height=round(float(ys.max()), 3), tris=tris, bytes=size, clips=info); d.update(extra or {})
    f = os.path.join(OUT, 'chars.json'); 
    import fcntl
    with open(f + '.lock', 'w') as lk:
        fcntl.flock(lk, 2); j = json.load(open(f)) if os.path.exists(f) else {}; j[id] = d; json.dump(j, open(f, 'w'), indent=1)
    os.path.exists(f + '.lock') and os.remove(f + '.lock'); print(id, size, tris, d['height'], [len(p.t) for p in body], flush=True)
def speed(stride, T, st=.58): return round(stride / (T * st), 2)
