"""Small modelling kit for OOPSULARITY props.
Works straight in glTF space: metres, Y up, props face +Z (camera sits at +X+Z).
Vertex colours carry the paint and the ray-cast AO; materials are shared and few.
Write geometry with Item(...), then .save() bakes AO and writes the GLB."""
import bpy  # noqa: F401  (gives us mathutils)
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
import numpy as np, json, struct, os, math, zlib
from contextlib import contextmanager

PAL = dict(night='16323a', teal='2f7f7a', mint='9fe0c4', cream='f6e7c8', mustard='f0b13c', tomato='e4572e',
           brick='a6452f', card='c69664', plum='4b3f4e', ink='241f29', silver='b9c0c4', wood='9a6a42', woodd='6d4630',
           woodl='c08c58', steel='8d979c', dark='38323f', white='fbf4e4', leaf='4f9a55', leafd='2f6b45', pink='f0a596',
           gold='e3a83a', copper='c4703f', pcb='2f8a5b', ice='cfeef0', skin='d9a06b', grey='6d6874', navy='2b4a63',
           lilac='a48cb8', tan='dcb98a', potato='c99a5b', rubber='2d2833')
MATS = dict(matte=(.85, 0, 1), satin=(.42, 0, 1), metal=(.34, .65, 1), glass=(.12, 0, .5))
SHADER = dict(plasma='ff9ad0', disk='f7ad24', hole='05040a')   # own materials with UVs; the game swaps in shaders
GLOW = dict(glow_mint='74e8bd', glow_mustard='f7ad24', glow_tomato='f04a20', glow_cream='f6e0b4')


def lin(c):
    if not isinstance(c, str): return np.array(c, float)
    c = c.replace('glow_', ''); h = PAL.get(c, c)
    s = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)


def mix(a, b, t): return lin(a) * (1 - t) + lin(b) * t


def R(rot):
    """yaw(y) * pitch(x) * roll(z), degrees, given as (x,y,z)"""
    x, y, z = np.radians(rot)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ \
        np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


def xf(pos=(0, 0, 0), rot=(0, 0, 0), s=1):
    m = np.eye(4); m[:3, :3] = R(rot) @ np.diag(np.ones(3) * np.array(s)); m[:3, 3] = pos
    return m


def aim(a, b):
    """matrix taking +Y to the direction a->b, origin at a"""
    a, b = np.array(a, float), np.array(b, float); y = b - a; y /= np.linalg.norm(y)
    x = np.cross(y, [0, 0, 1] if abs(y[2]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x)
    m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = np.cross(x, y); m[:3, 3] = a
    return m


class M:
    UV = N = None
    def __init__(s, V, F, C=None): s.V = np.array(V, float).reshape(-1, 3); s.F = [tuple(f) for f in F]; s.C = C
    def d(s, fn): s.V = np.array([fn(*v) for v in s.V], float); return s     # deform
    def mv(s, pos=(0, 0, 0), rot=(0, 0, 0), sc=1):
        m = xf(pos, rot, sc); s.V = s.V @ m[:3, :3].T + m[:3, 3]; return s
    def paint(s, fn): s.C = np.array([lin(fn(*v)) for v in s.V]); return s   # colour from position
    def __add__(s, o):
        n = len(s.V); C = None
        if s.C is not None and o.C is not None: C = np.vstack([s.C, o.C])
        return M(np.vstack([s.V, o.V]), s.F + [tuple(i + n for i in f) for f in o.F], C)


# ---------- shapes ----------
def box(x, y, z, b=.015, div=None, cen=False):
    """chamfered box, sits on y=0 (cen=True centres it); big faces get subdivided so AO has somewhere to live"""
    h = np.array([x, y, z]) / 2; b = min(b, *(h * .48)); g = div or .34
    ax = []
    for i in range(3):
        n = g[i] if isinstance(g, (tuple, list)) else max(1, int(round(2 * h[i] / g)))
        ax.append(np.linspace(-h[i] + b, h[i] - b, n + 1))
    V, ix, F = [], {}, []
    def v(p):
        k = tuple(np.round(p, 5))
        if k not in ix: ix[k] = len(V); V.append(p)
        return ix[k]
    def face(ps):
        q = np.array(ps); n = np.cross(q[1] - q[0], q[2] - q[0])
        if n @ q.mean(0) < 0: ps = ps[::-1]
        F.append([v(p) for p in ps])
    def P(**k): return [k['a0'], k['a1'], k['a2']]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for s in (-1, 1):
            for a in range(len(ax[j]) - 1):
                for c in range(len(ax[k]) - 1):
                    ps = []
                    for da, dc in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0, 0, 0]; p[i] = s * h[i]; p[j] = ax[j][a + da]; p[k] = ax[k][c + dc]; ps.append(p)
                    face(ps)
        for s in (-1, 1):
            for t in (-1, 1):
                for a in range(len(ax[i]) - 1):
                    ps = []
                    for q, w in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0, 0, 0]; p[i] = ax[i][a + q]
                        p[j] = s * (h[j] - (b if w else 0)); p[k] = t * (h[k] - (0 if w else b)); ps.append(p)
                    face(ps)
    for s in (-1, 1):
        for t in (-1, 1):
            for u in (-1, 1):
                q = np.array([s, t, u]); c = q * (h - b)
                face([list(c + np.eye(3)[i] * q * b) for i in range(3)])
    m = M(V, F)
    if not cen: m.V[:, 1] += h[1]
    return m


def lathe(prof, seg=16, arc=360):
    """profile [(r,y)...] bottom to top on the outside"""
    V, F, rings = [], [], []; full = arc == 360; n = seg if full else seg + 1
    for r, y in prof:
        if r < 1e-5: rings.append([len(V)]); V.append((0, y, 0))
        else:
            rings.append(list(range(len(V), len(V) + n)))
            for i in range(n):
                a = math.radians(arc) * i / seg; V.append((r * math.sin(a), y, r * math.cos(a)))
    for A, B in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % n
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: F.append((A[0], B[j], B[i]))
            elif len(B) == 1: F.append((A[i], A[j], B[0]))
            else: F.append((A[i], A[j], B[j], B[i]))
    return M(V, F)


def cyl(r, h, b=.012, seg=None, r2=None):
    r2 = r if r2 is None else r2; seg = seg or int(np.clip(8 + r * 40, 8, 26)); b = min(b, h * .45, r * .5, max(r2, .002) * .5)
    return lathe([(0, 0), (r - b, 0), (r, b), (r2, h - b), (r2 - b, h), (0, h)], seg)


def ball(rx, ry=None, rz=None, seg=14, rows=8):
    ry = ry or rx; rz = rz or rx
    p = [(math.sin(math.pi * i / rows), -math.cos(math.pi * i / rows)) for i in range(rows + 1)]
    p[0] = (0, -1); p[-1] = (0, 1); m = lathe(p, seg); m.V *= (rx, ry, rz); return m


def torus(rad, r, seg=20, sides=6, arc=360):
    """ring lying in XY plane (axis Z)"""
    n = seg + (arc != 360)
    pts = [(rad * math.cos(math.radians(arc) * i / seg), rad * math.sin(math.radians(arc) * i / seg), 0) for i in range(n)]
    return tube(pts, r, sides, 0, closed=arc == 360)


def smooth(pts, n=4, closed=False):
    P = np.array(pts, float)
    if n <= 1 or len(P) < 3: return P
    N = len(P); out = []
    g = (lambda i: P[i % N]) if closed else (lambda i: P[i] if 0 <= i < N else (2 * P[0] - P[1] if i < 0 else 2 * P[-1] - P[-2]))
    for i in range(N if closed else N - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return np.array(out)


def tube(pts, r=.012, sides=6, n=4, closed=False, flat=1.0, up=None):
    """round pipe through points; r may be a list (interpolated along the path)"""
    P = smooth(pts, n, closed); N = len(P)
    rr = np.interp(np.linspace(0, 1, N), np.linspace(0, 1, len(r)), r) if hasattr(r, '__len__') else np.full(N, r)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    u = np.array(up if up is not None else ([0, 0, 1] if abs(T[0][2]) < .9 else [1, 0, 0]), float)
    V, F = [], []
    for i in range(N):
        u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-12; w = np.cross(T[i], u)
        for k in range(sides):
            a = 2 * math.pi * (k + .5) / sides; V.append(P[i] + rr[i] * (math.cos(a) * u * flat + math.sin(a) * w))
    for i in range(N if closed else N - 1):
        j = (i + 1) % N
        for k in range(sides):
            l = (k + 1) % sides; F.append((i * sides + k, i * sides + l, j * sides + l, j * sides + k))
    if not closed: F += [tuple(range(sides))[::-1], tuple((N - 1) * sides + k for k in range(sides))]
    return M(V, F)


def rod(a, b, r=.012, sides=6, r2=None): return tube([a, b], [r, r2 or r], sides, 0)


def ext(poly, d, b=.01):
    """extrude an XY outline along Z, centred, chamfered"""
    P = np.array(poly, float); x, y = P.T
    if np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) < 0: P = P[::-1]
    e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1)
    m = n + np.roll(n, 1, 0); m /= np.maximum((m * m).sum(1) / 2, .5)[:, None]
    I = P - m * b; N = len(P); d2 = d / 2; V = []
    for Q, z in ((I, -d2), (P, -d2 + b), (P, d2 - b), (I, d2)): V += [(q[0], q[1], z) for q in Q]
    F = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(3) for i in range(N)]
    for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in I]]):
        a, b_, c = t; q = I
        if (q[b_][0] - q[a][0]) * (q[c][1] - q[a][1]) - (q[b_][1] - q[a][1]) * (q[c][0] - q[a][0]) < 0: b_, c = c, b_
        F += [(3 * N + a, 3 * N + b_, 3 * N + c), (c, b_, a)]
    return M(V, F)


def sheet(w, h, nx, ny, fn=None, two=True, t=.004):
    """bendy card/cloth/leaf in XY facing +Z; fn(u,v in -1..1) -> xyz"""
    V, F = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = 2 * i / nx - 1, 2 * j / ny - 1; V.append(fn(u, v) if fn else (u * w / 2, v * h / 2, 0))
    W = nx + 1
    F = [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(ny) for i in range(nx)]
    m = M(V, F)
    if two:
        b = M(np.array(V), [f[::-1] for f in F]); m = m + b
    return m


def blob(parts, k=.05, res=.03):
    """smooth-union of ellipsoids ('s',c,r,col) and capsules ('c',a,b,ra,rb,col), meshed by surface nets"""
    def f(P):
        D = []
        for p in parts:
            if p[0] == 's':
                r = np.array(p[2], float) * np.ones(3); q = (P - p[1]) / r; l = np.linalg.norm(q, axis=-1)
                D.append((l - 1) * l / (np.linalg.norm(q / r, axis=-1) + 1e-9))
            else:
                a, b = np.array(p[1], float), np.array(p[2], float); ba = b - a
                t = np.clip((P - a) @ ba / (ba @ ba), 0, 1); D.append(np.linalg.norm(P - a - t[..., None] * ba, axis=-1) - (p[3] + (p[4] - p[3]) * t))
        D = np.stack(D, -1); mn = D.min(-1, keepdims=True)
        return mn[..., 0] - k * np.log(np.exp(-(D - mn) / k).sum(-1)), D
    lo, hi = np.full(3, 9.), np.full(3, -9.)
    for p in parts:
        for c, r in ([(p[1], np.max(p[2]))] if p[0] == 's' else [(p[1], p[3]), (p[2], p[4])]):
            lo = np.minimum(lo, np.array(c) - r); hi = np.maximum(hi, np.array(c) + r)
    lo -= res * 2 + k; hi += res * 2 + k; n = np.ceil((hi - lo) / res).astype(int) + 1
    G = lo + np.stack(np.meshgrid(*[np.arange(i) for i in n], indexing='ij'), -1) * res; S = f(G)[0]; neg = S < 0
    cs = [neg[a:n[0] - 1 + a, b:n[1] - 1 + b, c:n[2] - 1 + c] for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    cnt = sum(c.astype(int) for c in cs); act = np.argwhere((cnt > 0) & (cnt < 8)); ix = {tuple(a): i for i, a in enumerate(act)}
    V = lo + (act + .5) * res; e = 1e-3
    for _ in range(4):
        d = f(V)[0]; gr = np.stack([(f(V + e * np.eye(3)[i])[0] - f(V - e * np.eye(3)[i])[0]) / (2 * e) for i in range(3)], -1)
        V = V - np.clip(d, -res, res)[:, None] * gr / (np.maximum((gr * gr).sum(1), .3))[:, None]
    F = []
    for ax in range(3):
        j, l = (ax + 1) % 3, (ax + 2) % 3; sl = [slice(None)] * 3; sh = list(sl); sl[ax] = slice(0, -1); sh[ax] = slice(1, None)
        for p in np.argwhere(neg[tuple(sl)] != neg[tuple(sh)]):
            q = []
            for dj, dl in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                c = p.copy(); c[j] += dj; c[l] += dl; q.append(ix[tuple(c)])
            F.append(q if neg[tuple(p)] else q[::-1])
    D = f(V)[1]; w = np.exp(-(D - D.min(1, keepdims=True)) / (k * .35 + 1e-6)); w /= w.sum(1, keepdims=True)
    return M(V, F, w @ np.array([lin(p[-1]) for p in parts]))


def bar(pts, w, h, b=.02, closed=False, up=(1, 0, 0)):
    """chamfered rectangular bar swept along pts; w along `up`, h across it"""
    P = np.array(pts, float); N = len(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    x, y = w / 2, h / 2; S = [(x, y - b), (x - b, y), (b - x, y), (-x, y - b), (-x, b - y), (b - x, -y), (x - b, -y), (x, b - y)]; V, F = [], []; u = np.array(up, float)
    for i in range(N):
        a = u - T[i] * (u @ T[i]); a /= np.linalg.norm(a); c = np.cross(T[i], a); V += [P[i] + a * q + c * r for q, r in S]
    for i in range(N if closed else N - 1):
        j = (i + 1) % N; F += [(i * 8 + k, i * 8 + (k + 1) % 8, j * 8 + (k + 1) % 8, j * 8 + k) for k in range(8)]
    if not closed: F += [tuple(range(8))[::-1], tuple((N - 1) * 8 + k for k in range(8))]
    return M(V, F)


def uvtorus(R_, r, nu=96, nv=20):
    """horizontal torus, UV u round the ring, v round the tube, seams split, analytic normals"""
    V, N, UV = [], [], []
    for i in range(nu + 1):
        for j in range(nv + 1):
            a, b = 2 * math.pi * i / nu, 2 * math.pi * j / nv; n = (math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)); N.append(n); UV.append((i / nu, j / nv)); V.append((R_ * math.sin(a) + r * n[0], r * n[1], R_ * math.cos(a) + r * n[2]))
    w = nv + 1; m = M(V, [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(nu) for j in range(nv)]); m.N = np.array(N); m.UV = np.array(UV); return m


def uvdisk(r0, r1, nu=96, nv=6):
    """flat annulus facing +Y; UV u = angle, v = 0 inner .. 1 outer"""
    V, UV = [], []
    for i in range(nu + 1):
        for j in range(nv + 1): a, t = 2 * math.pi * i / nu, j / nv; q = r0 + (r1 - r0) * t; V.append((q * math.sin(a), 0, q * math.cos(a))); UV.append((i / nu, t))
    w = nv + 1; m = M(V, [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(nu) for j in range(nv)]); m.N = np.tile([0., 1, 0], (len(V), 1)); m.UV = np.array(UV); return m


# marker-pen stroke font on a 4x6 grid
FONT = {'A': '00 26 40|12 32', 'B': '00 06 36 45 33 03|33 42 41 30 00', 'C': '45 36 16 05 01 10 30 41', 'D': '00 06 26 44 42 20 00',
        'E': '40 00 06 46|03 33', 'F': '00 06 46|03 33', 'G': '45 36 16 05 01 10 30 41 43 23', 'H': '00 06|40 46|03 43', 'I': '20 26',
        'J': '36 31 20 10 01', 'K': '00 06|46 03 40', 'L': '06 00 40', 'M': '00 06 23 46 40', 'N': '00 06 40 46', 'O': '10 01 05 16 36 45 41 30 10',
        'P': '00 06 36 45 44 33 03', 'Q': '10 01 05 16 36 45 41 30 10|22 40', 'R': '00 06 36 45 44 33 03|23 40', 'S': '01 10 30 41 42 33 13 04 05 16 36 45',
        'T': '06 46|26 20', 'U': '06 01 10 30 41 46', 'V': '06 20 46', 'W': '06 10 23 30 46', 'X': '00 46|06 40', 'Y': '06 23 46|23 20',
        'Z': '06 46 00 40', '0': '10 01 05 16 36 45 41 30 10', '1': '05 26 20', '2': '05 16 36 45 44 00 40', '3': '06 46 23 42 41 30 10 01',
        '4': '30 36 02 42', '5': '46 06 03 34 42 41 30 01', '6': '36 15 02 01 10 30 41 42 33 02', '7': '06 46 10', '8': '13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33', '9': '10 42 45 36 16 05 04 13 33 44',
        '?': '05 16 36 45 43 23 22|20 21', '!': '26 22|20 21', '.': '20 21', '#': '10 16|30 36|02 42|04 44', '=': '02 42|04 44', '-': '03 43',
        '+': '03 43|21 25', '/': '00 46', '$': '01 10 30 41 42 33 13 04 05 16 36 45|20 26', "'": '26 24', '%': '00 46|05 16|30 41', ' ': ''}


def text(s, h=.1, w=.18, wob=.05, seed=1, cen=True):
    """strokes facing +Z; w = stroke width as a share of height"""
    rg = np.random.default_rng(seed + len(s)); u = h / 6; x = 0; V, F = [], []; hw = w * h / 2
    for ch in s:
        g = FONT.get(ch, '')
        for st in g.split('|') if g else []:
            P = np.array([[int(q[0]) * .9, int(q[1])] for q in st.split()], float) + rg.uniform(-wob, wob, (len(st.split()), 2)) * 4
            P = P * u + [x, 0]
            for i in range(len(P)):                      # mitred ribbon
                a = P[max(i - 1, 0)]; b = P[min(i + 1, len(P) - 1)]
                d1 = P[i] - a if i else b - P[i]; d2 = b - P[i] if i < len(P) - 1 else P[i] - a
                d1 = d1 / (np.linalg.norm(d1) + 1e-9); d2 = d2 / (np.linalg.norm(d2) + 1e-9); t = d1 + d2; t /= np.linalg.norm(t) + 1e-9
                m = min(1 / max(abs(t @ d1), .5), 1.5); n_ = np.array([-t[1], t[0]]) * hw * m
                e = (-d1 if i == 0 else d2 if i == len(P) - 1 else d1 * 0) * hw * .6
                V += [(*(P[i] + n_ + e), 0), (*(P[i] - n_ + e), 0)]
                if i: k = len(V); F.append((k - 4, k - 3, k - 1, k - 2))
        x += u * (4.9 if ch not in "I1.!' " else 3.4)
    m = M(V, F)
    if cen: m.V -= [(x - u * 1.2) / 2, h / 2, 0]
    return m


# ---------- the item ----------
class Item:
    def __init__(s, id, w, d):
        s.id, s.w, s.d = id, w, d; s.rng = np.random.default_rng(zlib.crc32(id.encode())); s.stack = [np.eye(4)]
        s.nodes = [['body', np.eye(4), [], None, 0]]; s.ph = 0; s.top = None; s.cur = 0; s.empties = {}

    def u(s, a, b=None): return s.rng.uniform(-a, a) if b is None else s.rng.uniform(a, b)

    @contextmanager
    def at(s, pos=(0, 0, 0), rot=(0, 0, 0), sc=1, m=None):
        s.stack.append(s.stack[-1] @ (xf(pos, rot, sc) if m is None else m)); yield s; s.stack.pop()

    @contextmanager
    def phase(s, k):
        """build stage k: an empty `phase_k` holding `body_k` and any moving nodes made inside"""
        old = s.cur, s.ph, s.top; s.nodes.append([f'phase_{k}', np.eye(4), [], None, k]); s.top = len(s.nodes) - 1
        s.nodes.append([f'body_{k}', np.eye(4), [], s.top, k]); s.cur = len(s.nodes) - 1; s.ph = k; yield s
        s.cur, s.ph, s.top = old

    @contextmanager
    def node(s, name, pos=(0, 0, 0), rot=(0, 0, 0)):
        """a moving part, pivot at pos; parts inside use its local space"""
        m = s.stack[-1] @ xf(pos, rot); r = m[:3, :3]; m = m.copy(); m[:3, :3] = r / np.linalg.norm(r, axis=0)
        old, ot = s.cur, s.top; s.nodes.append([name, m, [], s.top, s.ph]); s.cur = len(s.nodes) - 1; s.top = s.cur if s.top is not None else None; s.stack.append(s.stack[-1] @ xf(pos, rot)); yield s
        s.stack.pop(); s.cur, s.top = old, ot

    def empty(s, name, pos): s.empties[name] = (s.stack[-1] @ np.array([*pos, 1]))[:3]

    def add(s, m, col='cream', mat='matte', pos=(0, 0, 0), rot=(0, 0, 0), sc=1, ang=62, jit=.035, a=1, mx=None, ao=1):
        assert m.F, 'empty mesh'
        if os.environ.get('PROF'):
            import sys; f = sys._getframe(1); ks = []
            while f and 'items' in f.f_code.co_filename and 'build' not in f.f_code.co_filename: ks.append(f'{f.f_code.co_name}:{f.f_lineno}'); f = f.f_back
            k = ' < '.join(ks[:2]); s.prof = getattr(s, 'prof', {}); s.prof[k] = s.prof.get(k, 0) + sum(len(q) - 2 for q in m.F)
        T = s.stack[-1] @ (xf(pos, rot, sc) if mx is None else mx); V = m.V @ T[:3, :3].T + T[:3, 3]; V[:, 1] = np.maximum(V[:, 1], 0)
        F = m.F if np.linalg.det(T[:3, :3]) > 0 else [f[::-1] for f in m.F]
        C = m.C if m.C is not None else np.tile(lin(col), (len(V), 1)); C = C * (1 + s.rng.uniform(-jit, jit, 3) * .6 + s.rng.uniform(-jit, jit))
        s.nodes[s.cur][2].append((V, F, np.clip(C, 0, 1), mat, ang, a, ao, None if m.N is None else m.N @ np.linalg.inv(T[:3, :3]), m.UV)); return s

    # --- small things every prop wants ---
    def led(s, pos, c='mint', r=.012, rot=(0, 0, 0)): s.add(cyl(r, r * 1.1, r * .4, 6), mat='glow_' + c, pos=pos, rot=(90 + rot[0], rot[1], rot[2]))
    def text(s, t, pos, h=.1, c='ink', rot=(0, 0, 0), w=.18, wob=.05, mat='matte', seed=1): s.add(text(t, h, w, wob, seed), c, mat, pos, rot, ao=.4)
    def tape(s, pos, rot=(0, 0, 0), l=.2, w=.06, c='silver'):
        s.add(box(l, .006, w, .002, (3, 1, 1)).d(lambda x, y, z: (x, y + .003 * math.sin(x * 70), z + .004 * math.sin(x * 40))), c, 'satin', pos, rot)
    def wire(s, pts, c='ink', r=.012, sides=5, n=4, mat='satin'): s.add(tube(pts, r, sides, n), c, mat)
    def note(s, pos, rot=(0, 0, 0), sz=.1, c='mustard', t='', tc='ink'):
        with s.at(pos, rot):
            s.add(sheet(sz, sz, 2, 3, lambda u, v: (u * sz / 2, v * sz / 2, .004 + .16 * sz * max(0, -v) ** 2)), c)
            if t: s.text(t, (0, sz * .12, .008), sz * min(.5, 1.0 / len(t)), tc)
    def plug(s, pos, rot=(0, 0, 0)):
        """the wall-wart inlet the game's cable snaps to; faces local +Z"""
        with s.at(pos, rot):
            s.add(box(.11, .09, .05, .012, cen=True), 'ink', 'satin'); s.add(torus(.028, .009, 10, 4), 'mustard', 'satin', (0, 0, .027))
            s.empty('plug', (0, 0, .04))
    def screw(s, pos, rot=(0, 0, 0), r=.012, c='silver'): s.add(cyl(r, .008, .003, 6), c, 'metal', pos, (90 + rot[0], rot[1], rot[2]))
    def book(s, x, y, z, c, pos, rot=(0, 0, 0)):
        """lying flat, spine towards +Z"""
        with s.at(pos, rot):
            t = .1 * y + .006
            s.add(box(x, t, z, .004), c, 'satin'); s.add(box(x, t, z, .004), c, 'satin', (0, y - t, 0)); s.add(box(x, y, t * 1.4, .006), c, 'satin', (0, 0, z / 2 - t * .7))
            s.add(box(x * .95, y - 2 * t, z * .93, .002), 'white', 'matte', (0, t, -.004))
            s.add(box(x * .5, y * .3, .004, .001), 'cream', 'matte', (0, y * .35, z / 2 + .001))
    def rotor(s, r, n=7, c='ink', name=None, pos=(0, 0, 0), rot=(0, 0, 0), hub=.28, mat='satin', cap=None, pitch=30, w=.8, sweep=.35):
        """fan blades about local Z; own node if name is given"""
        def go():
            s.add(cyl(r * hub, r * .3, r * .05, 12), c, mat, (0, 0, -r * .15), (90, 0, 0)); 
            s.add(cyl(r * hub * .6, r * .06, r * .02, 10), cap or 'silver', 'satin', (0, 0, r * .13), (90, 0, 0))
            for i in range(n):
                a = 360 * i / n; hw = r * w * 2.4 / n
                def f(u, v):
                    q = (v + 1) / 2; ww = hw * (.55 + .6 * q) * .5; p = math.radians(pitch * (1.2 - .5 * q)); th = sweep * q * q
                    x, y, z = u * ww * math.cos(p), r * (hub * .8 + (1 - hub * .8) * q), -u * ww * math.sin(p)
                    return x * math.cos(th) - y * math.sin(th) + 0, x * math.sin(th) + y * math.cos(th), z
                s.add(sheet(1, 1, 2, 3, f), c, mat, rot=(0, 0, a))
        if name:
            with s.node(name, pos, rot): go()
        else:
            with s.at(pos, rot): go()
    def casefan(s, r, pos, rot, name=None, c='ink', bc='mint', n=7, ring=None):
        """square PC fan, front at local +Z"""
        with s.at(pos, rot):
            for a in range(4):
                s.add(ext([(-r * 1.12, -r * 1.12), (r * 1.12, -r * 1.12), (r * .75, -r * .92), (0, -r * 1.02), (-r * .75, -r * .92)], r * .4, r * .03), c, 'satin', rot=(0, 0, 90 * a))
            s.add(torus(r * 1.0, r * .06, 18, 5), ring or c, 'satin' if not (ring or '').startswith('glow') else ring, (0, 0, r * .2))
            s.add(cyl(r * .98, .006, .002, 14), 'ink', 'matte', (0, 0, -r * .16), (90, 0, 0))
            s.rotor(r * .9, n, bc, name)
    def gauge(s, r, pos, rot=(0, 0, 0), ang=40, rim='gold'):
        with s.at(pos, rot):
            s.add(cyl(r, r * .45, r * .12, 14), rim, 'metal', rot=(90, 0, 0)); s.add(cyl(r * .82, .004, .001, 14), 'white', pos=(0, 0, r * .45), rot=(90, 0, 0))
            s.add(sheet(1, 1, 5, 1, lambda u, v: (r * (.62 + .1 * v) * math.sin(.5 + u * .5), r * (.62 + .1 * v) * math.cos(.5 + u * .5), 0), two=False), 'tomato', pos=(0, 0, r * .45 + .006))
            s.add(M([(-r * .08, -r * .15, 0), (r * .08, -r * .15, 0), (0, r * .7, 0)], [(0, 1, 2)]), 'ink', pos=(0, 0, r * .45 + .009), rot=(0, 0, -ang))
    def pcb(s, x, y, pos, rot=(0, 0, 0), c='pcb', chips=5):
        """circuit board in XY facing +Z, standing on y=0"""
        with s.at(pos, rot):
            s.add(box(x, y, .014, .003), c, 'satin'); s.add(box(x * .7, y * .05, .016, .001), 'gold', 'metal', (0, -y * .035, 0))
            s.add(box(x * .36, x * .36, .02, .004), 'ink', 'satin', (0, y * .45, .012)); s.add(box(x * .22, x * .22, .006, .002), 'silver', 'metal', (0, y * .45 + x * .07, .024))
            for i in range(chips):
                s.add(box(x * s.u(.08, .2), y * s.u(.05, .1), .018, .002), s.rng.choice(['ink', 'gold', 'silver', 'mustard']), 'satin', (s.u(x * .36), s.rng.choice([.1, .2, .3, .8, .88]) * y, .01))
    def server(s, x, y, z, pos, rot=(0, 0, 0), c='dark', leds='mmu', face='grey'):
        with s.at(pos, rot):
            s.add(box(x, y, z, .008), c, 'satin'); s.add(box(x * .95, y * .8, .012, .004), face, 'satin', (0, y * .1, z / 2))
            n = max(2, int(x * 9))
            for i in range(n): s.add(box(x * .5 / n * .7, y * .5, .008, .002), 'ink', 'matte', (-x * .4 + x * .55 * i / n + .01, y * .25, z / 2 + .006))
            for i, l in enumerate(leds): s.led((x * (.2 + .085 * i), y * .5, z / 2 + .008), dict(m='mint', u='mustard', t='tomato')[l], min(.013, y * .14))

    # --- bake + write ---
    def save(s, out):
        for k, v in sorted(getattr(s, 'prof', {}).items(), key=lambda q: -q[1])[:34]: print('   ', v, k)
        allV = np.vstack([p[0] for n in s.nodes for p in n[2]]); lo, hi = allV.min(0), allV.max(0)
        if max(-lo[0], hi[0]) > s.w / 2 + .002 or max(-lo[2], hi[2]) > s.d / 2 + .002 or lo[1] < -.012: print('  !! OUT OF BOUNDS', s.id, lo.round(3), hi.round(3))
        def occluders(ph):      # a stage is only shaded by what is already built
            tV, tF, off, G = [], [], 0, 4
            for n in s.nodes:
                if n[4] > ph: continue
                for V, F, C, mat, *_ in n[2]:
                    if mat == 'glass' or mat.startswith('glow') or mat in SHADER: continue
                    for f in F:
                        for i in range(1, len(f) - 1): tF.append((f[0] + off, f[i] + off, f[i + 1] + off))
                    tV.append(V); off += len(V)
            tF += [(off, off + 1, off + 2), (off, off + 2, off + 3)]; tV.append(np.array([(-G, -.002, -G), (-G, -.002, G), (G, -.002, G), (G, -.002, -G)]))
            return BVHTree.FromPolygons([tuple(v) for v in np.vstack(tV)], tF, epsilon=0.0)
        trees = {p: occluders(p) for p in {n[4] for n in s.nodes}}
        N = 44; ph = np.arange(N) * 2.399963; zz = np.sqrt(1 - (np.arange(N) + .5) / N); rr = np.sqrt(1 - zz * zz)
        H = np.stack([rr * np.cos(ph), rr * np.sin(ph), zz], 1); REACH = .55
        def bake(P, Nn, st, bvh):
            z = Nn; x = np.cross(z, [0, 1, 0] if abs(z[1]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
            D = H @ np.stack([x, y, z]); o = Vector(P + z * .004); q = 0
            for d in D:
                h = bvh.ray_cast(o, Vector(d), REACH)
                if h[0] is not None: q += (1 - h[3] / REACH) ** .8
            return 1 - st * min(1, q / N * 1.12)
        gl, tris = [], 0
        for name, T, ps, par, ph_ in s.nodes:
            Ti = np.linalg.inv(T); by = {}
            for V, F, C, mat, ang, al, aos, NN, UV in ps:
                fn = []
                for f in F:
                    p = V[list(f)]; q = np.roll(p, -1, 0); fn.append(np.cross(p, q).sum(0) if len(f) > 3 else np.cross(p[1] - p[0], p[2] - p[0]))
                fn = np.array(fn); ar = np.linalg.norm(fn, axis=1) + 1e-14; un = fn / ar[:, None]; adj = [[] for _ in V]
                for i, f in enumerate(F):
                    for v in f: adj[v].append(i)
                ct = math.cos(math.radians(ang)); B = by.setdefault(mat, dict(k={}, P=[], N=[], C=[], I=[], UV=[]))
                loc = {}
                for i, f in enumerate(F):
                    if ar[i] < 1e-11: continue
                    idx = []
                    for v in f:
                        A = [j for j in adj[v] if un[j] @ un[i] >= ct]; nn = fn[A].sum(0) if NN is None else NN[v]; nn = nn / 1; nn /= np.linalg.norm(nn) + 1e-14
                        k = (v, *np.round(nn, 2))
                        if k not in loc:
                            loc[k] = len(B['P'])
                            m = np.ones(3)
                            if not mat.startswith('glow') and mat != 'glass' and mat not in SHADER:
                                ao = bake(V[v], nn, aos, trees[ph_]); fl = np.array([.17, .12, .2]); m = fl + (1 - fl) * ao; m = m * (.93 + .07 * nn[1])
                            B['P'].append(Ti[:3, :3] @ V[v] + Ti[:3, 3]); B['N'].append(Ti[:3, :3] @ nn); B['C'].append([*np.clip(C[v] * m, 0, 1), al])
                            if UV is not None: B['UV'].append(UV[v])
                        idx.append(loc[k])
                    for t in range(1, len(idx) - 1): B['I'].append((idx[0], idx[t], idx[t + 1]))
            tris += sum(len(b['I']) for b in by.values()); gl.append((name, T, by, par))
        size = write_glb(os.path.join(out, s.id + '.glb'), s.id, gl, s.empties)
        info = dict(w=s.w, d=s.d, h=round(float(hi[1]), 3), tris=tris); print(f"{s.id:11s} {info} {size // 1024}KB prims={sum(len(b[2]) for b in gl)}", flush=True)
        for e in ('plug', 'smoke'):
            if e not in s.empties: print('  !! missing', e)
        return info


def write_glb(path, id, nodes, empties):
    bin_ = bytearray(); views, accs, mats, meshes, gn, mi = [], [], [], [], [dict(name=id, children=[])], {}
    def view(a, tgt):
        while len(bin_) % 4: bin_.append(0)
        views.append(dict(buffer=0, byteOffset=len(bin_), byteLength=a.nbytes, target=tgt)); bin_.extend(a.tobytes()); return len(views) - 1
    def acc(a, ct, ty, tgt=34962, norm=False, mm=False):
        d = dict(bufferView=view(a, tgt), componentType=ct, count=len(a) if ty != 'SCALAR' else a.size, type=ty)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        accs.append(d); return len(accs) - 1
    def mat(n):
        if n in mi: return mi[n]
        if n in SHADER:
            c = lin(SHADER[n]); d = dict(name=n, doubleSided=n == 'disk', pbrMetallicRoughness=dict(baseColorFactor=[*(c * .25).round(4).tolist(), 1], metallicFactor=0, roughnessFactor=.5), emissiveFactor=c.round(4).tolist())
        elif n in GLOW:
            c = lin(GLOW[n]); d = dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*(c * .25).round(4).tolist(), 1], metallicFactor=0, roughnessFactor=.5), emissiveFactor=c.round(4).tolist())
        else:
            r, m, a = MATS[n]; d = dict(name=n, pbrMetallicRoughness=dict(metallicFactor=m, roughnessFactor=r))
            if a < 1: d['alphaMode'] = 'BLEND'
        mats.append(d); mi[n] = len(mats) - 1; return mi[n]
    def mtx(T): return dict(matrix=T.T.flatten().round(6).tolist()) if not np.allclose(T[:3, :3], np.eye(3)) else dict(translation=T[:3, 3].round(5).tolist())
    def quat(R_):
        w = math.sqrt(max(0, 1 + np.trace(R_))) / 2
        if w > 1e-3: return [(R_[2, 1] - R_[1, 2]) / (4 * w), (R_[0, 2] - R_[2, 0]) / (4 * w), (R_[1, 0] - R_[0, 1]) / (4 * w), w]
        v = np.linalg.eigh(R_ + R_.T)[1][:, -1]; return [*v, 0]
    kids = {}
    for ix, (name, T, by, par) in enumerate(nodes):
        pr = []
        for m, b in by.items():
            if not b['I']: continue
            P = np.array(b['P'], '<f4'); N = np.zeros((len(P), 4), 'i1'); N[:, :3] = np.round(np.array(b['N']) * 127); I = np.array(b['I'])
            at = dict(POSITION=acc(P, 5126, 'VEC3', mm=True), NORMAL=len(accs)); accs.append(dict(bufferView=view(N, 34962), componentType=5120, normalized=True, count=len(P), type='VEC3')); views[-1]['byteStride'] = 4
            if b['UV']: at['TEXCOORD_0'] = acc(np.array(b['UV'], '<f4'), 5126, 'VEC2')
            if not m.startswith('glow') and m not in SHADER: at['COLOR_0'] = acc(np.round(np.array(b['C']) * 65535).astype('<u2'), 5123, 'VEC4', norm=True)
            pr.append(dict(attributes=at, indices=acc(I.astype('<u2' if len(P) < 65535 else '<u4'), 5123 if len(P) < 65535 else 5125, 'SCALAR', 34963), material=mat(m)))
        n = dict(name=name); kids.setdefault(par, []).append(ix + 1)
        if par is not None: T = np.linalg.inv(nodes[par][1]) @ T
        if pr: meshes.append(dict(name=f'{id}_{name}', primitives=pr)); n['mesh'] = len(meshes) - 1
        if not np.allclose(T, np.eye(4)): n['translation'] = T[:3, 3].round(5).tolist(); n['rotation'] = [round(float(q), 6) for q in quat(T[:3, :3])]
        if name == 'body' and not pr and len(nodes) > 1: kids[None].remove(ix + 1); n['name'] = 'unused'
        gn.append(n)
    for p, k in kids.items():
        if p is not None: gn[p + 1]['children'] = k
    top = kids[None] + list(range(len(gn), len(gn) + len(empties)))
    for e, p in empties.items(): gn.append(dict(name=e, translation=p.round(4).tolist()))
    gn[0]['children'] = top
    if any(n['name'] == id for n in gn[1:]): gn[0]['name'] = id + '_root'      # node names stay unique, or the loader renames one
    js = dict(asset=dict(version='2.0', generator='oopsularity items'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[0])], nodes=gn, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=0)])
    while len(bin_) % 4: bin_.append(0)
    js['buffers'][0]['byteLength'] = len(bin_); j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    data = struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bin_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bin_), 0x4E4942) + bytes(bin_)
    open(path, 'wb').write(data); return len(data)
