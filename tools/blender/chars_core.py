"""Shared modelling kit for the characters: signed-distance blobs -> decimated mesh with crisp painted colour edges,
smooth skin weights, baked vertex AO, and a tiny GLB writer. Everything is glTF space: Y up, +Z front, +X = character's left."""
import json, struct
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def hexlin(h):
    if not isinstance(h, str): return np.array(h, float)
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16) for i in (0, 2, 4)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

PAL = dict(night='#16323a', teal='#2f7f7a', mint='#9fe0c4', cream='#f6e7c8', mustard='#f0b13c', tomato='#e4572e',
           brick='#a6452f', cardboard='#c69664', plum='#4b3f4e', ink='#241f29', tape='#b9c0c4', white='#fbf4e6', pink='#ef9d92')
def col(c): return hexlin(PAL.get(c, c)) if isinstance(c, str) else np.array(c, float)
def V(*a): return np.array(a, float)
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

def rot(rx=0, ry=0, rz=0):
    """Euler in degrees, applied X, then Y, then Z."""
    a, b, c = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X

def arc(a, b):
    """Shortest rotation taking direction a to b."""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); c = a @ b
    if c < -.9999:
        ax = unit(np.cross(a, [0, 0, 1.0]) + 1e-9); return 2 * np.outer(ax, ax) - np.eye(3)
    v = np.cross(a, b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)

# ---------------------------------------------------------------- SDF
class Blob:
    """Ordered list of primitives, each tied to a bone. Smooth union; weights come from how near each bone's primitives are."""
    def __init__(s, k=.03): s.p = []; s.k = k
    def add(s, f, bone, k=None, op='+', lo=None, hi=None): s.p.append((f, bone, s.k if k is None else k, op, lo, hi)); return s
    def ell(s, bone, c, r, R=None, k=None, op='+'):
        c, r = np.array(c, float), np.array(r, float) * (1 if np.ndim(r) else np.ones(3))
        def f(p):
            q = p - c
            if R is not None: q = q @ R
            a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / (r * r), axis=1)
            return a * (a - 1) / (b + 1e-9)
        m = r.max(); return s.add(f, bone, k, op, c - m, c + m)
    def cap(s, bone, a, b, ra, rb=None, k=None, op='+', flat=None):
        """Tapered capsule. flat=(axis, factor) squashes the cross-section along an axis."""
        a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb
        def f(p):
            q, d = p - a, b - a
            t = np.clip(q @ d / (d @ d + 1e-12), 0, 1); e = q - t[:, None] * d
            if flat is not None: n = unit(np.array(flat[0], float)); e = e + np.outer(e @ n, n) * (flat[1] - 1)
            return np.linalg.norm(e, axis=1) - (ra + (rb - ra) * t)
        m = max(ra, rb); return s.add(f, bone, k, op, np.minimum(a, b) - m, np.maximum(a, b) + m)
    def box(s, bone, c, h, r=.02, R=None, k=None, op='+', taper=0):
        c, h = np.array(c, float), np.array(h, float)
        def f(p):
            q = p - c
            if R is not None: q = q @ R
            if taper: q = q / (1 - taper * np.clip(q[:, 1:2] / h[1], -1, 1)) * [1, 0, 1] + q * [0, 1, 0]
            q = np.abs(q) - (h - r)
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
        m = np.linalg.norm(h); return s.add(f, bone, k, op, c - m, c + m)
    def torus(s, bone, c, R0, r, R=None, k=None, sx=1, sz=1, op='+'):
        c = np.array(c, float)
        def f(p):
            q = p - c
            if R is not None: q = q @ R
            l = np.hypot(q[:, 0] / sx, q[:, 2] / sz); sc = np.hypot(q[:, 0], q[:, 2]) / (l + 1e-9)
            return np.hypot((l - R0) * sc, q[:, 1]) - r
        m = R0 * max(sx, sz) + r; return s.add(f, bone, k, op, c - m, c + m)
    def __call__(s, p):
        d = None
        for f, b, k, op, *_ in s.p:
            e = f(p)
            if d is None: d = e; continue
            if op == '-':
                h = np.clip(.5 - .5 * (d + e) / k, 0, 1); d = d + (-e - d) * h + k * h * (1 - h)
            else:
                h = np.clip(.5 + .5 * (d - e) / k, 0, 1) if k > 0 else (d > e) * 1.0; d = d + (e - d) * h - k * h * (1 - h)
        return d
    def grad(s, p, e=.004):
        g = np.stack([s(p + e * u) - s(p - e * u) for u in np.eye(3)], 1); return g / (2 * e)
    def normal(s, p, e=.004): return unit(s.grad(p, e))
    def snap(s, p, off=0, it=4, mx=.02):
        for _ in range(it):
            g = s.grad(p); st = ((s(p) - off) / np.maximum((g * g).sum(1), .2))[:, None] * g
            l = np.linalg.norm(st, axis=1, keepdims=True); p = p - st * np.minimum(1, mx / (l + 1e-12))
        return p
    def weights(s, p, sharp=.022):
        D = {}
        for f, b, k, op, *_ in s.p:
            if op == '-': continue
            e = f(p); D[b] = np.minimum(D[b], e) if b in D else e
        n = list(D); M = np.stack([D[b] for b in n], 1); M = M - M.min(1, keepdims=True)
        W = np.exp(-(M / sharp)); return n, W / W.sum(1, keepdims=True)
    def bounds(s):
        a = [(l, h) for *_, op, l, h in s.p if op == '+']; return np.min([x[0] for x in a], 0), np.max([x[1] for x in a], 0)

def surface_nets(f, lo, hi, h):
    lo = np.asarray(lo) - 2.5 * h; n = np.ceil((np.asarray(hi) + 2.5 * h - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([f(c) for c in np.array_split(P, max(1, len(P) // 200000))]).reshape(n)
    ins = D < 0; cn = n - 1; acc = np.zeros((*cn, 3)); cnt = np.zeros(cn)
    import itertools
    sl = lambda o: tuple(slice(o[i], o[i] + cn[i]) for i in range(3))
    for a in range(3):
        for o in itertools.product((0, 1), repeat=2):
            c0 = list(o); c0.insert(a, 0); c1 = list(o); c1.insert(a, 1)
            d0, d1 = D[sl(c0)], D[sl(c1)]; x = (d0 < 0) != (d1 < 0)
            t = np.where(x, d0 / np.where(x, d0 - d1, 1), 0)
            for i in range(3): acc[..., i] += x * (t if i == a else c0[i])
            cnt += x
    act = cnt > 0; idx = -np.ones(cn, int); idx[act] = np.arange(act.sum())
    v = lo + h * (np.argwhere(act) + acc[act] / cnt[act][:, None]); F = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(1, -1)] * 3; s0[a] = slice(0, -1); s1 = list(s0); s1[a] = slice(1, None)
        x0, x1 = ins[tuple(s0)], ins[tuple(s1)]; e = np.argwhere(x0 != x1); fl = x0[tuple(e.T)]
        g = e + 1; g[:, a] -= 1
        B, C = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[c]
        q = np.stack([idx[tuple((g - B * i - C * j).T)] for i, j in ((1, 1), (0, 1), (0, 0), (1, 0))], 1)
        q[~fl] = q[~fl][:, ::-1]; F.append(q)
    return v, np.concatenate(F)

def decimate(v, f, tris):
    m = bpy.data.meshes.new('d'); m.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('d', m)
    bpy.context.collection.objects.link(o); n = len(f) * (2 if f.shape[1] == 4 else 1)
    if n > tris:
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / n; d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    V_ = np.array([x.co for x in e.vertices]); T = np.array([t.vertices for t in e.loop_triangles])
    bpy.data.objects.remove(o); bpy.data.meshes.remove(m); return V_, T

def refine(v, t, f, snap=None, tol=.0025, passes=3, lmin=None):
    """Split only the edges where the painted line would otherwise be missed or come out kinked."""
    src = np.arange(len(t)); lmin = lmin or max(.010, tol * 4.5)
    for _ in range(passes):
        d = f(v); e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); a, b = e.T; l = np.linalg.norm(v[a] - v[b], axis=1)
        xx = (d[a] < 0) != (d[b] < 0); at = np.full(len(a), .5); miss = np.zeros(len(a), bool)
        for u in (.25, .75, .5): m_ = (~xx) & ((f(v[a] + (v[b] - v[a]) * u) < 0) != (d[a] < 0)); at[m_] = u; miss |= m_
        q = np.where(xx, d[a] / np.where(xx, d[a] - d[b], 1), .5); dq = f(v[a] + (v[b] - v[a]) * q[:, None])
        need = (l > lmin) & (miss | (xx & (np.abs(dq) > tol)))
        if not need.any(): break
        # also split the edges opposite kinked crossings of thin shapes: triangles whose centre disagrees with all corners
        N = {}; V2 = list(v)
        for (i, j), u in zip(e[need], at[need]): N[(i, j)] = len(V2); V2.append(v[i] + (v[j] - v[i]) * u)
        n0 = len(v); v = np.array(V2)
        if snap: v[n0:] = snap(v[n0:])
        T = []; sr = []
        for tr, sc in zip(t, src):
            m = [N.get((min(tr[k], tr[(k + 1) % 3]), max(tr[k], tr[(k + 1) % 3]))) for k in range(3)]; c = sum(x is not None for x in m)
            if c == 0: T.append(tuple(tr)); sr.append(sc); continue
            if c == 3: a_, b_, c_ = tr; q = [(a_, m[0], m[2]), (m[0], b_, m[1]), (m[2], m[1], c_), (m[0], m[1], m[2])]
            elif c == 1:
                k = next(i for i in range(3) if m[i] is not None); a_, b_, c_ = tr[k], tr[(k + 1) % 3], tr[(k + 2) % 3]; q = [(a_, m[k], c_), (m[k], b_, c_)]
            else:
                k = next(i for i in range(3) if m[i] is None); a_, b_, c_ = tr[k], tr[(k + 1) % 3], tr[(k + 2) % 3]; x, y = m[(k + 1) % 3], m[(k + 2) % 3]
                q = [(x, c_, y)] + ([(a_, b_, x), (a_, x, y)] if np.linalg.norm(v[a_] - v[x]) < np.linalg.norm(v[b_] - v[y]) else [(a_, b_, y), (b_, x, y)])
            T += q; sr += [sc] * len(q)
        t = np.array(T); src = np.array(sr)
    return v, t, src

def cut(v, t, f, snap=None):
    """Split triangles along f(p)=0 so paint edges are crisp. Returns v, t, inside-mask per triangle."""
    v = v.copy(); d = f(v)
    e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)
    x = e[(d[e[:, 0]] < 0) != (d[e[:, 1]] < 0)]
    if len(x):  # slide near vertices onto the line first, avoids slivers
        a, b = x.T; s = d[a] / (d[a] - d[b]); best = {}
        for i, j, q in zip(a, b, s):
            for p, r, w in ((i, j, q), (j, i, 1 - q)):
                if w < .22 and w < best.get(p, (9,))[0]: best[p] = (w, r)
        v0 = v.copy()
        for p, (w, r) in best.items(): v[p] = v0[p] + w * (v0[r] - v0[p]); d[p] = 0
        if snap and best: q = list(best); v[q] = snap(v[q])
    sg = np.sign(d); sg[np.abs(d) < 1e-9] = 0; new = {}; V2 = list(v); T = []; src = []
    def mid(i, j):
        k = (min(i, j), max(i, j))
        if k not in new:
            q = d[i] / (d[i] - d[j]); new[k] = len(V2); V2.append(v[i] + q * (v[j] - v[i]))
        return new[k]
    for n, tr in enumerate(t):
        s3 = sg[tr]
        if s3.min() >= 0 or s3.max() <= 0: T.append(tr); src.append(n); continue
        if 0 in s3:
            z = int(np.where(s3 == 0)[0][0]); a, b, c = tr[z], tr[(z + 1) % 3], tr[(z + 2) % 3]; m = mid(b, c)
            T += [(a, b, m), (a, m, c)]; src += [n, n]; continue
        z = int(np.where(s3 == (1 if (s3 > 0).sum() == 1 else -1))[0][0]); a, b, c = tr[z], tr[(z + 1) % 3], tr[(z + 2) % 3]
        m, k = mid(a, b), mid(a, c); T += [(a, m, k), (m, b, c), (m, c, k)]; src += [n] * 3
    V2 = np.array(V2)
    if snap and len(V2) > len(v): V2[len(v):] = snap(V2[len(v):])
    T = np.array(T); own = f(V2)[T]; pick = own[np.arange(len(T)), np.abs(own).argmax(1)]
    return V2, T, np.where(np.abs(pick) > .0012, pick, f(V2[T].mean(1))) < 0, np.array(src)

# ---------------------------------------------------------------- mesh parts
class Part:
    """v, t, normals; colour per triangle; bone weights per vertex; material index name."""
    def __init__(s, v, t, n, c, bones=None, w=None, mat='vinyl', a=1.0):
        s.v, s.t, s.n = np.asarray(v, float), np.asarray(t, int), np.asarray(n, float); s.mat = mat
        s.c = np.broadcast_to(col(c) if not isinstance(c, np.ndarray) or c.ndim == 1 else c, (len(s.t), 3)).copy()
        s.a = np.broadcast_to(np.asarray(a, float), (len(s.t),)).copy()
        if isinstance(bones, str): bones, w = [bones], np.ones((len(s.v), 1))
        s.bones, s.w = bones, w; s.ao = np.ones(len(s.v)); s.noao = False
    def paint(s, f, c, snap=None, tol=.0025):
        o = s.v; s.v, s.t, r = refine(s.v, s.t, f, snap, tol); s.c = s.c[r]; s.a = s.a[r]
        s.v, t, i, src = cut(s.v, s.t, f, snap); s.c = s.c[src]; s.a = s.a[src]; s.t = t; s.c[i] = col(c)
        if len(s.n) == len(o) and np.abs(s.n).max() > 0:  # finished part: carry normals and weights to the new vertices
            from scipy.spatial import cKDTree
            d, k = cKDTree(o).query(s.v, k=2); w = 1 / (d + 1e-6); w /= w.sum(1, keepdims=True); s.n = unit((s.n[k] * w[..., None]).sum(1))
            if s.w is not None: s.w = (s.w[k] * w[..., None]).sum(1)
        return s
    def xf(s, R=np.eye(3), T=(0, 0, 0)):
        s.v = s.v @ np.asarray(R).T + np.asarray(T, float); s.n = unit(s.n @ np.linalg.inv(R)); 
        if np.linalg.det(R) < 0: s.t = s.t[:, ::-1]
        return s
    def copy(s):
        import copy; return copy.deepcopy(s)
    def mirror(s, swap=None):
        q = s.copy(); q.v[:, 0] *= -1; q.n[:, 0] *= -1; q.t = q.t[:, ::-1]
        if q.bones: q.bones = [b[:-1] + 'R' if b.endswith('L') else b for b in q.bones]
        return q

def blob_mesh(b, h, tris, base, paints=(), sharp=.022, smooth=3, mat='vinyl', eps=.004, tol=.0025):
    lo, hi = b.bounds(); v, q = surface_nets(b, lo, hi, h); v = b.snap(v); v, t = decimate(v, q, tris); v = b.snap(v)
    p = Part(v, t, v * 0, base, 'x', mat=mat)
    for f, c in paints: p.paint(f, c, b.snap, tol)
    p.n = b.normal(p.v, eps); p.bones, W = b.weights(p.v, sharp)
    e = np.concatenate([p.t[:, [0, 1]], p.t[:, [1, 2]], p.t[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    for _ in range(smooth):
        A = np.zeros_like(W); np.add.at(A, e[:, 0], W[e[:, 1]]); n = np.bincount(e[:, 0], minlength=len(W))[:, None]
        W = .5 * W + .5 * A / np.maximum(n, 1)
    p.w = W; return p

def _grid(nu, nv, wrap):
    i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); W = nu if wrap else nu + 1
    a, b = i * (nv + 1) + j, ((i + 1) % W) * (nv + 1) + j
    a, b = a.ravel(), b.ravel(); return np.concatenate([np.stack([a, b, b + 1], 1), np.stack([a, b + 1, a + 1], 1)])

def clean(v, t, n):
    """Weld coincident verts with same normal, drop degenerate tris."""
    k = np.round(np.concatenate([v * 1e5, n * 50], 1)).astype(int); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    t = inv.reshape(-1)[t]; v, n = v[i], n[i]
    ar = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1); return v, t[ar > 1e-10], n

def lathe(prof, seg, c, bone=None, mat='vinyl', a0=0, a1=360, smooth=True, **k):
    """prof: list of (radius, y) bottom->top on the outside, around +Y."""
    prof = np.array(prof, float); full = abs(a1 - a0 - 360) < 1e-6; P = []; N = []
    # split profile at sharp corners
    d = unit(np.diff(prof, axis=0)); rows = []
    for i in range(len(prof)):
        dn = [d[j] for j in (i - 1, i) if 0 <= j < len(d)]
        if len(dn) == 2 and dn[0] @ dn[1] < (.6 if smooth else .99): rows += [(prof[i], dn[0]), (prof[i], dn[1])]
        else: rows.append((prof[i], unit(sum(dn))))
    ang = np.radians(np.linspace(a0, a1, seg + 1))[:seg if full else None]
    for a in ang:
        s, co = np.sin(a), np.cos(a)
        for p, dd in rows: P.append((p[0] * s, p[1], p[0] * co)); N.append((dd[1] * s, -dd[0], dd[1] * co))
    v, t, n = clean(np.array(P), _grid(seg, len(rows) - 1, full), unit(np.array(N))); return Part(v, t, n, c, bone, mat=mat, **k)

def sphere(c0, r, c, bone=None, seg=16, rings=10, mat='vinyl', th0=0, th1=180, **k):
    """Poles on +Y. r scalar or 3. th0..th1 polar range from the BOTTOM."""
    r = np.ones(3) * r; th = np.radians(np.linspace(th0, th1, rings + 1)); a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    n = np.array([(np.sin(t) * np.sin(x), -np.cos(t), np.sin(t) * np.cos(x)) for x in a for t in th])
    v, t, n = clean(n * r, _grid(seg, rings, True), unit(n / r)); return Part(v + np.array(c0, float), t, n, c, bone, mat=mat, **k)

def rbox(c0, h, r, c, bone=None, m=2, R=None, mat='vinyl', sub=0, **k):
    """Rounded box, half-size h, corner radius r, m = segments per corner, sub = extra splits across the flats."""
    h = np.array(h, float); r = min(r, h.min()); u = np.linspace(-1, 0, m + 1); mid = [0.0] * 0
    u = np.concatenate([u, -u[::-1]]); s = np.concatenate([-np.ones(m + 1), np.ones(m + 1)])
    if sub: u = np.concatenate([u[:m + 1], np.zeros(sub), u[m + 1:]]); s = np.concatenate([s[:m + 1], np.linspace(-1, 1, sub + 2)[1:-1], s[m + 1:]])
    P, N, T = [], [], []; K = len(u); off = 0
    for a in range(3):
        for sg in (-1, 1):
            b, d = ((a + 1) % 3, (a + 2) % 3) if sg > 0 else ((a + 2) % 3, (a + 1) % 3)
            U, W = np.meshgrid(np.arange(K), np.arange(K), indexing='ij'); U, W = U.ravel(), W.ravel()
            n = np.zeros((K * K, 3)); n[:, a] = sg; n[:, b] = np.tan(u[U] * np.pi / 4); n[:, d] = np.tan(u[W] * np.pi / 4); n = unit(n)
            S = np.zeros((K * K, 3)); S[:, a] = sg; S[:, b] = s[U]; S[:, d] = s[W]
            P.append(n * r + S * (h - r)); N.append(n); T.append(_grid(K - 1, K - 1, False) + off); off += K * K
    v, t, n = clean(np.concatenate(P), np.concatenate(T), np.concatenate(N)); p = Part(v, t, n, c, bone, mat=mat, **k)
    return p.xf(np.eye(3) if R is None else R, c0)

def catmull(pts, n):
    P = np.array(pts, float); P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-2]])

def tube(pts, r, c, bone=None, seg=6, flat=1.0, up=(0, 1, 0), mat='vinyl', n=0, caps=True, **k):
    """Sweep; r scalar or per point; flat squashes along the frame's second axis (ribbons)."""
    P = catmull(pts, n) if n else np.array(pts, float); L = len(P); r = np.ones(L) * r if np.ndim(r) == 0 else np.interp(np.linspace(0, 1, L), np.linspace(0, 1, len(r)), r)
    T = unit(np.gradient(P, axis=0)); X = np.cross(np.array(up, float), T[0]); X = X if np.linalg.norm(X) > 1e-3 else np.cross([1, 0, .1], T[0]); X = unit(X); v, nn = [], []
    for i in range(L):
        X = unit(X - (X @ T[i]) * T[i]); Y = np.cross(T[i], X)
        for a in np.linspace(0, 2 * np.pi, seg, endpoint=False):
            v.append(P[i] + r[i] * (np.cos(a) * X + flat * np.sin(a) * Y)); nn.append(np.cos(a) * X + np.sin(a) / flat * Y)
    t = [];
    for i in range(L - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg; t += [(a, b, b + seg), (a, b + seg, a + seg)]
    v, nn = np.array(v), unit(np.array(nn))
    if caps:
        for i, sg in ((0, -1), (L - 1, 1)):
            o = len(v); v = np.concatenate([v, v[i * seg:(i + 1) * seg]]); nn = np.concatenate([nn, np.repeat([sg * T[i]], seg, 0)])
            t += [(o, o + j, o + j + 1)[::sg] for j in range(1, seg - 1)]
    return Part(v, np.array(t), nn, c, bone, mat=mat, **k)

def fix_winding(p):
    fn = np.cross(p.v[p.t[:, 1]] - p.v[p.t[:, 0]], p.v[p.t[:, 2]] - p.v[p.t[:, 0]]); bad = (fn * p.n[p.t].mean(1)).sum(1) < 0
    p.t[bad] = p.t[bad][:, ::-1]; return p

def patch(f2, lo, hi, step, b, h, c, frm=2.0, axis=2, sgn=1, puff=0, edge=.006, sharp=.022, bone=None, paints=(), mat='vinyl', M=None):
    """Thick decal. f2(u,v)<0 is the shape in the plane; projected along -axis onto blob b, raised by h with a rolled edge."""
    nu, nv = [max(1, int(np.ceil((hi[i] - lo[i]) / step))) for i in (0, 1)]
    U, W = np.meshgrid(np.linspace(lo[0], hi[0], nu + 1), np.linspace(lo[1], hi[1], nv + 1), indexing='ij')
    v = np.stack([U.ravel(), W.ravel(), 0 * U.ravel()], 1); t = _grid(nu, nv, False)
    f = lambda p: f2(p[:, 0], p[:, 1]); v, t, i, _ = cut(v, t, f); t = t[i]; p = Part(v, t, v * 0 + [0, 0, 1], c, 'x')
    for g, cc in paints: p.paint(lambda q, g=g: g(q[:, 0], q[:, 1]), cc)
    use = np.unique(p.t); mp = -np.ones(len(p.v), int); mp[use] = np.arange(len(use)); p.v, p.t = p.v[use], mp[p.t]
    e = np.sort(np.concatenate([p.t[:, [0, 1]], p.t[:, [1, 2]], p.t[:, [2, 0]]]), 1); ue, ct = np.unique(e, axis=0, return_counts=True); bd = ue[ct == 1]
    M = (np.eye(3) if axis == 2 else (np.array([[0, 0, sgn], [0, 1, 0], [-sgn, 0, 0]], float) if axis == 0 else None)) if M is None else M
    if axis == 2 and sgn < 0: M = np.diag([-1.0, 1, -1])
    d2 = -f(p.v); o = (p.v + [0, 0, frm]) @ M.T; dr = -M[:, 2]
    for _ in range(60): o = o + np.clip(b(o), -.05, .3)[:, None] * dr * .8
    ok = np.abs(b(o)) < .02; dep = o @ M[:, 2]
    if not ok.all() and ok.any():  # rays that missed take the depth of the nearest hit
        from scipy.spatial import cKDTree
        k = cKDTree(p.v[ok][:, :2]).query(p.v[~ok][:, :2])[1]; o[~ok] += np.outer(dep[ok][k] - dep[~ok], M[:, 2])
    n0 = b.normal(o); top = o + n0 * (h + puff * np.sqrt(np.clip(d2 / .04, 0, 1)))[:, None]; N = len(o); p.v = top
    # normals of the top: from geometry
    fn = np.cross(top[p.t[:, 1]] - top[p.t[:, 0]], top[p.t[:, 2]] - top[p.t[:, 0]]); s = np.sign((fn * n0[p.t[:, 0]]).sum()); 
    if s < 0: p.t = p.t[:, ::-1]; fn = -fn
    nn = np.zeros_like(top); [np.add.at(nn, p.t[:, k], fn) for k in range(3)]; p.n = unit(nn) if puff else n0
    bi = np.unique(bd); m2 = {a: N + k for k, a in enumerate(bi)}; cen = o.mean(0); out = {}
    side = np.zeros((len(bi), 3))
    tc = {tuple(sorted((q[k], q[(k + 1) % 3]))): (n, q[k], q[(k + 1) % 3]) for n, q in enumerate(p.t) for k in range(3)}
    sk, sc = [], []
    for a, c2 in bd:
        n, i0, i1 = tc[(a, c2)]; sd = np.cross(top[i1] - top[i0], n0[i0]); side[m2[i0] - N] += sd; side[m2[i1] - N] += sd
        sk += [(i0, m2[i0], m2[i1]), (i0, m2[i1], i1)]; sc += [p.c[n]] * 2
    side = unit(side); p.v = np.concatenate([top, o[bi] - n0[bi] * .004 + side * edge]); p.n[bi] = unit(p.n[bi] + side * .8); p.n = np.concatenate([p.n, side])
    p.t = np.concatenate([p.t, np.array(sk)]); p.c = np.concatenate([p.c, np.array(sc)]); p.a = np.ones(len(p.t)); fix_winding(p); p.mat = mat
    if bone: p.bones, p.w = [bone], np.ones((len(p.v), 1))
    else: p.bones, p.w = b.weights(np.concatenate([o, o[bi]]), sharp)
    p.ao = np.ones(len(p.v)); return p

# 2D shapes for patches (arrays u, v)
def poly2(pts, r=0):
    P = np.array(pts, float)
    def f(u, v):
        p = np.stack([u, v], 1); d = np.full(len(p), 1e9); s = np.ones(len(p))
        for i in range(len(P)):
            a, b = P[i], P[i - 1]; e = b - a; w = p - a; q = w - e * np.clip(w @ e / (e @ e), 0, 1)[:, None]; d = np.minimum(d, (q * q).sum(1))
            c = np.stack([p[:, 1] >= a[1], p[:, 1] < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]]); s = np.where(c.all(0) | (~c).all(0), -s, s)
        return s * np.sqrt(d) - r
    return f
def ell2(cx, cy, rx, ry, ang=0):
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    def f(u, v):
        x, y = u - cx, v - cy; x, y = c * x + s * y, -s * x + c * y
        a = np.hypot(x / rx, y / ry); b = np.hypot(x / rx ** 2, y / ry ** 2); return a * (a - 1) / (b + 1e-9)
    return f

# ---------------------------------------------------------------- AO
def fib(n):
    i = np.arange(n) + .5; z = 1 - i / n; r = np.sqrt(1 - z * z); a = np.pi * (1 + 5 ** .5) * i; return np.stack([r * np.cos(a), r * np.sin(a), z], 1)

def bake_ao(parts, occ, dist=.35, rays=40, strength=.75, ground=True):
    v = np.concatenate([p.v for p in occ]); o = np.cumsum([0] + [len(p.v) for p in occ]); t = np.concatenate([p.t + k for p, k in zip(occ, o)])
    bvh = BVHTree.FromPolygons(v.tolist(), t.tolist()); D = fib(rays); D[:, 2] = np.sqrt(D[:, 2]) ; D = unit(D)
    for p in parts:
        p.ao = np.ones(len(p.v))
        if p.noao: continue
        for i, (q, n) in enumerate(zip(p.v, p.n)):
            x = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(n, x); R = D @ np.stack([x, y, n]); s = Vector(q + n * .005); a = 0
            for d in R:
                h = bvh.ray_cast(s, Vector(d), dist)
                if h[0] is not None: a += 1 - (h[3] / dist) ** 1.0
                elif ground and d[1] < 0 and -q[1] / d[1] < dist: a += .6 * (1 - (-q[1] / d[1]) / dist)
            p.ao[i] = 1 - strength * min(1, a / rays * 1.25)
    return parts

# ---------------------------------------------------------------- GLB
class GLB:
    def __init__(s):
        s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='oopsularity chars'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[]); s.m = {}; s.cache = {}
    def acc(s, a, ct, ty, target=None, norm=False, mm=False):
        a = np.ascontiguousarray(a); key = (a.tobytes(), ct, ty)
        if key in s.cache: return s.cache[key]
        while len(s.b) % 4: s.b.append(0)
        bv = dict(buffer=0, byteOffset=len(s.b), byteLength=a.nbytes); s.b += a.tobytes()
        if target: bv['target'] = target
        s.j['bufferViews'].append(bv); d = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=ct, count=len(a), type=ty)
        if norm: d['normalized'] = True
        if mm: d['min'] = np.atleast_1d(a.min(0)).astype(float).tolist(); d['max'] = np.atleast_1d(a.max(0)).astype(float).tolist()
        s.j['accessors'].append(d); s.cache[key] = len(s.j['accessors']) - 1; return s.cache[key]
    def mat(s, name):
        if name not in s.m:
            r, m, em, al = MATS[name]; d = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[float(x) for x in col('night')] + [1] if name == 'screen' else [1, 1, 1, 1], metallicFactor=m, roughnessFactor=r))
            if em: d['emissiveFactor'] = [float(x) for x in col(em)]; d['pbrMetallicRoughness']['baseColorFactor'] = [float(x) for x in col(em)] + [1]
            if al: d['alphaMode'] = 'BLEND'; d['doubleSided'] = False
            s.j['materials'].append(d); s.m[name] = len(s.j['materials']) - 1
        return s.m[name]
    def mesh(s, name, parts, joints=None, shade=True, uv=None):
        prims = []; tris = 0
        for m in dict.fromkeys(p.mat for p in parts):
            cols = [[] for _ in range(6)]; T = []; off = 0; al = MATS[m][3]
            for p in (q for q in parts if q.mat == m):
                k = np.concatenate([p.t.reshape(-1, 1), np.repeat(np.round(np.concatenate([p.c, p.a[:, None]], 1) * 4095).astype(int), 3, 0)], 1)
                _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); vi = k[i, 0]; c = np.repeat(p.c, 3, 0)[i]; a = np.repeat(p.a, 3)[i]
                if shade:
                    ao = p.ao[vi][:, None]; c = c * (ao + (1 - ao) * c * .35 * ao) * (1 + .10 * p.n[vi][:, 1:2])
                cols[0].append(p.v[vi]); cols[1].append(p.n[vi]); cols[2].append(np.concatenate([np.clip(c, 0, 1), a[:, None]], 1)); T.append(inv.reshape(-1, 3) + off); off += len(vi)
                if joints:
                    W = p.w[vi]; J = np.array([joints.index(b) for b in p.bones]); o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True)
                    q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(1); j = J[o] * (q > 0)
                    pad = 4 - q.shape[1]; cols[3].append(np.pad(j, ((0, 0), (0, pad)))); cols[4].append(np.pad(q, ((0, 0), (0, pad))))
            P, N, C = (np.concatenate(x) for x in cols[:3]); T = np.concatenate(T); tris += len(T)
            at = dict(POSITION=s.acc(P.astype('<f4'), 5126, 'VEC3', 34962, mm=True), NORMAL=s.acc(unit(N).astype('<f4'), 5126, 'VEC3', 34962))
            if al: at['COLOR_0'] = s.acc(np.round(C * 65535).astype('<u2'), 5123, 'VEC4', 34962, True)
            else: at['COLOR_0'] = s.acc(np.round(np.pad(C[:, :3], ((0, 0), (0, 1)), constant_values=1) * 65535).astype('<u2'), 5123, 'VEC4', 34962, True)
            if uv is not None: at['TEXCOORD_0'] = s.acc(uv(P).astype('<f4'), 5126, 'VEC2', 34962)
            if joints: at['JOINTS_0'] = s.acc(np.concatenate(cols[3]).astype('u1'), 5121, 'VEC4', 34962); at['WEIGHTS_0'] = s.acc(np.concatenate(cols[4]).astype('u1'), 5121, 'VEC4', 34962, True)
            it = ('<u2', 5123) if len(P) < 65535 else ('<u4', 5125); prims.append(dict(attributes=at, indices=s.acc(T.reshape(-1).astype(it[0]), it[1], 'SCALAR', 34963), material=s.mat(m)))
        s.j['meshes'].append(dict(name=name, primitives=prims)); return len(s.j['meshes']) - 1, tris
    def node(s, name, parent=None, **k):
        d = dict(name=name); d.update({a: ([float(x) for x in b] if isinstance(b, (list, tuple, np.ndarray)) else b) for a, b in k.items()}); s.j['nodes'].append(d); i = len(s.j['nodes']) - 1
        (s.j['scenes'][0]['nodes'] if parent is None else s.j['nodes'][parent].setdefault('children', [])).append(i); return i
    def save(s, path):
        while len(s.b) % 4: s.b.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.b))]; js = json.dumps(s.j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(s.b)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(s.b), b'BIN\0') + s.b)
        return 28 + len(js) + len(s.b)

# name: roughness, metallic, emissive, alpha
MATS = dict(vinyl=(.55, 0, None, 0), gloss=(.12, 0, None, 0), metal=(.32, .35, None, 0), glass=(.05, 0, None, 1), screen=(.35, 0, None, 0),
            glow_mint=(.4, 0, 'mint', 0), glow_mustard=(.4, 0, 'mustard', 0), glow_tomato=(.4, 0, 'tomato', 0), glow_cream=(.4, 0, 'cream', 0))
