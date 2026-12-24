"""Portraits of the visitors and the rival AIs, rendered in Cycles. usage: faces.py [id ...] [--draft] [--sheet]
No id = all of them. --draft is quick and lands in FACES_TMP instead of assets. --sheet alone only redraws docs/faces.jpg.
Lettering needs `brotli` next to fonttools.
Everything is modelled here as signed distances (see chars_core.Blob) at pixel-fine resolution: no triangle budget, these are only pictures.
One frame is 1.0 wide and 1.0 tall, y=0 is the bottom edge. +Z looks at the viewer, +X is the character's left. Writes assets/faces/<id>.webp."""
import sys, os, math, io, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from mathutils import Matrix, Vector
from chars_core import Blob, tube, lathe, sphere, rbox, catmull, poly2, ell2, hexlin, col, unit, rot, arc, fix_winding
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); OUT = os.path.join(ROOT, 'assets', 'faces')
TMP = os.environ.get('FACES_TMP') or os.path.join('/tmp', 'oopsfaces'); os.makedirs(TMP, exist_ok=True)
MINT, CYAN, MUST, TOM, INK, CREAM = '#a8f5cf', '#7fe3ee', '#ffc65c', '#ff7a52', '#241f29', '#f6e7c8'
def vec(*a): return np.array(a, float)
def mx(s, q): return vec(s * q[0], q[1], q[2])

# ================================================================ sculpting
def noise(p, f, seed=0, n=7):
    """Cheap smooth lumps in -1..1."""
    r = np.random.default_rng(seed); k = unit(r.normal(size=(n, 3))) * f * r.uniform(.6, 1.4, (n, 1)); return np.sin(p @ k.T + r.uniform(0, 6.3, n)).sum(1) / n * 1.6

class S(Blob):
    """Blob without bones, with culling, so hundreds of quills and curls stay cheap. op '+' joins, '-' carves, '&' keeps the overlap."""
    def __init__(s, k=.03, bump=None): super().__init__(k); s.bump = bump; s.post = []
    def e(s, c, r, R=None, k=None, op='+'): return s.ell('', c, r, R, k, op)
    def c(s, a, b, ra, rb=None, k=None, op='+', flat=None): return s.cap('', a, b, ra, rb, k, op, flat)
    def x(s, c, h, r=.02, R=None, k=None, op='+', taper=0): return s.box('', c, h, r, R, k, op, taper)
    def t(s, c, R0, r, R=None, k=None, sx=1, sz=1, op='+'): return s.torus('', c, R0, r, R, k, sx, sz, op)
    def f(s, fn, lo, hi, k=None, op='+'): return s.add(fn, '', k, op, np.array(lo, float), np.array(hi, float))
    def path(s, pts, r, k=None, n=6, flat=None, op='+'):
        """Chain of capsules through the points; r may be a list."""
        P = catmull(pts, n) if n else np.array(pts, float); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r))
        for i in range(len(P) - 1): s.c(P[i], P[i + 1], r[i], r[i + 1], s.k if k is None and i == 0 else (k if i == 0 else .004), op, flat)
        return s
    def two(s, fn):
        for q in (1, -1): fn(q)
        return s
    def __call__(s, p):
        lo, hi = p.min(0), p.max(0); d = np.full(len(p), .6)
        for f, _, k, op, l, h in s.p:
            if op != '&' and l is not None:
                gap = np.maximum(np.maximum(l - hi, lo - h), 0).max()
                if gap > k + .03: 
                    if op == '+': d = np.minimum(d, gap)
                    continue
            e = f(p)
            if op == '+': w = np.clip(.5 + .5 * (d - e) / k, 0, 1) if k > 0 else (d > e) * 1.; d = d + (e - d) * w - k * w * (1 - w)
            else:
                if op == '-': e = -e
                w = np.clip(.5 - .5 * (d - e) / k, 0, 1) if k > 0 else (d < e) * 1.; d = d + (e - d) * w + k * w * (1 - w)
        if s.bump: d = d + s.bump(p)
        return d
    def mesh(s, h):
        lo, hi = s.bounds(); m = 8; lo = lo - 3 * h; n = np.ceil((hi + 3 * h - lo) / h).astype(int); nb = np.ceil((n + 1) / m).astype(int); n = nb * m; ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        D = np.full(n, 1., np.float32); B = np.argwhere(np.ones(nb, bool)); C = lo + h * (B * m + m / 2); key = (B // 4) @ [1, 1000, 1000000]; o = np.argsort(key, kind='stable'); B, C, key = B[o], C[o], key[o]
        g = np.stack(np.meshgrid(*[np.arange(m)] * 3, indexing='ij'), -1).reshape(-1, 3); rad = h * m * .87
        for u in np.unique(key):
            q = key == u; b, c = B[q], C[q]; d = s(c); near = np.abs(d) < rad * 1.7 + .012
            for (i, j, k), v in zip(b[~near], d[~near]): D[i * m:i * m + m, j * m:j * m + m, k * m:k * m + m] = v
            b = b[near]
            for z in range(0, len(b), 24):
                I = (b[z:z + 24, None] * m + g[None]).reshape(-1, 3); D[tuple(I.T)] = s(lo + h * I)
        v, q = nets(D, lo, h)
        for _ in range(2): g_ = s.grad(v, h * .5); v = v - g_ * np.clip(s(v) / np.maximum((g_ * g_).sum(1), .3), -h, h)[:, None]
        return v, q

def nets(D, lo, h):
    """Naive surface nets on a sampled grid."""
    n = np.array(D.shape); cn = n - 1; ins = D < 0; mask = np.zeros(cn, bool); a = ins[:-1, :-1, :-1]
    for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)): mask |= a != ins[tuple(slice(o[i], o[i] + cn[i]) for i in range(3))]
    cell = np.argwhere(mask); idx = -np.ones(cn, np.int64); idx[mask] = np.arange(len(cell)); acc = np.zeros((len(cell), 3)); cnt = np.zeros(len(cell))
    for ax in range(3):
        for u in (0, 1):
            for w in (0, 1):
                o = [u, w]; o.insert(ax, 0); c0 = cell + o; o[ax] = 1; c1 = cell + o; d0, d1 = D[tuple(c0.T)].astype(float), D[tuple(c1.T)].astype(float); x = (d0 < 0) != (d1 < 0); t = np.where(x, d0 / np.where(x, d0 - d1, 1), 0)
                for i in range(3): acc[:, i] += x * (t if i == ax else o[i] * 1.)
                cnt += x
    v = lo + h * (cell + acc / cnt[:, None]); F = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3; s0 = [slice(1, -1)] * 3; s0[a] = slice(0, -1); s1 = list(s0); s1[a] = slice(1, None); x0, x1 = ins[tuple(s0)], ins[tuple(s1)]; e = np.argwhere(x0 != x1); fl = x0[tuple(e.T)]
        g = e + 1; g[:, a] -= 1; Bb, Cc = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[c]; q = np.stack([idx[tuple((g - Bb * i - Cc * j).T)] for i, j in ((1, 1), (0, 1), (0, 0), (1, 0))], 1); q[~fl] = q[~fl][:, ::-1]; F.append(q)
    return v, np.concatenate(F)

# regions for paint and clothes; negative inside
def front(f2, z=0): return lambda p: np.maximum(f2(p[:, 0], p[:, 1]), z - p[:, 2])
def ball(c, r): c = np.array(c, float); r = np.ones(3) * r; return lambda p: (np.linalg.norm((p - c) / r, axis=1) - 1) * r.min()
def AND(*f): return lambda p: np.max([g(p) for g in f], 0)
def OR(*f): return lambda p: np.min([g(p) for g in f], 0)
def NOT(f): return lambda p: -f(p)
def absx(f): return lambda p: f(np.abs(p) * [1, 0, 0] + p * [0, 1, 1])
def above(y, kx=0, kz=0): return lambda p: y + kx * np.abs(p[:, 0]) + kz * p[:, 2] - p[:, 1]
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def shell(b, off, th, region, k=.012, pad=None):
    """Cloth laid over blob b: a rounded sheet, thickness 2*th, wherever region<0."""
    return lambda p: smax(np.abs(b(p) - off) - th, region(p), k)

# ================================================================ the figure
class Fig:
    def __init__(s, id, draft=False):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.id, s.sc = id, bpy.context.scene; s.M = [Matrix.Identity(4)]; s.h = .0072 if draft else .0042; s.draft = draft; s.n = 0; s.lights = {}; s.opt = {}
    def at(s, T=(0, 0, 0), R=None, k=1.0):
        """with F.at(...): everything inside lives in that local frame."""
        R = np.eye(3) if R is None else np.asarray(R); m = Matrix([[*(R[i] * k), T[i]] for i in range(3)] + [[0, 0, 0, 1]]); s_ = s
        class C:
            def __enter__(c): s_.M.append(s_.M[-1] @ m)
            def __exit__(c, *a): s_.M.pop()
        return C()
    def obj(s, v, faces, mat, attrs={}, n=None, uv=None):
        me = bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); f = np.asarray(faces); k = f.shape[1]
        me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); me.update(calc_edges=True); me.validate()
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        for a, x in attrs.items(): me.attributes.new(a, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(x, np.float32))
        if uv is not None: me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv, np.float32)[f.ravel()].ravel())
        if n is not None: me.normals_split_custom_set_from_vertices(np.asarray(n, float).tolist())
        o = bpy.data.objects.new('o', me); s.sc.collection.objects.link(o); me.materials.append(mat); W = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); o.matrix_world = W @ s.M[-1]; return o
    def blob(s, b, c, mat='clay', paint=(), h=1.0, cav=.028, wob=.0025, **k):
        """Mesh a sculpt. paint = [(region, colour[, softness])], later ones on top."""
        v, q = b.mesh(s.h * h); nr = unit(b.grad(v, .003)); w = v + np.stack([noise(v, 38, i + 3) for i in range(3)], 1) * wob; A = {f'L{i}': p[0](w) for i, p in enumerate(paint)}
        A['cav'] = np.clip(b(v + nr * cav) / cav, 0, 1); return s.obj(v, q, material(mat, c, [(f'L{i}', p[1], p[2] if len(p) > 2 else .0016) for i, p in enumerate(paint)], cav=True, **k), A)
    def part(s, p, c=None, mat='plastic', paint=(), **k):
        """Lathes, tubes, boxes from chars_core. Paint works on their vertices, so give them enough of those."""
        for q in (p if isinstance(p, (list, tuple)) else [p]):
            fix_winding(q); A = {f'L{i}': x[0](q.v) for i, x in enumerate(paint)}; s.obj(q.v, q.t, material(mat, q.c[0] if c is None else c, [(f'L{i}', x[1], x[2] if len(x) > 2 else .0016) for i, x in enumerate(paint)], **k), A, q.n)
    def ball(s, c, r, colr, mat='plastic', R=None, **k): s.part(sphere((0, 0, 0), r, 'white', None, 48, 28).xf(np.eye(3) if R is None else R, c), colr, mat, **k)
    def tube(s, pts, r, c, mat='plastic', n=10, seg=16, **k):
        p = catmull(pts, n) if n else np.array(pts, float); s.part(tube(p, r, c, None, seg, **{a: k.pop(a) for a in ('flat', 'up') if a in k}), c, mat, **k); rr = np.atleast_1d(r)
        for q, x in ((p[0], rr[0]), (p[-1], rr[-1])): s.ball(q, x, c, mat, **k)
    def box(s, c, h, r, colr, mat='plastic', R=None, m=6, **k): s.part(rbox(c, h, r, 'white', None, m, R, sub=14), colr, mat, **k)
    def lathe(s, prof, c, mat='plastic', R=None, T=(0, 0, 0), seg=72, n=0, **k):
        if n: prof = catmull([(a, b, 0) for a, b in prof], n)[:, :2]; prof[:, 0] = np.maximum(prof[:, 0], 0)
        s.part(lathe(prof, seg, 'white').xf(np.eye(3) if R is None else R, T), c, mat, **k)
    def card(s, w, h, img, d=.004, mat='paper', bend=0, r=.006, c='white', **k):
        """Printed sheet facing +Z, centred on the local origin. bend curls it about X."""
        n = 24; u, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing='ij'); u, t = u.ravel(), t.ravel(); f = np.arange(n * n).reshape(n, n); f = np.stack([f[:-1, :-1], f[1:, :-1], f[1:, 1:], f[:-1, 1:]], -1).reshape(-1, 4)
        z = lambda y: bend * (y / h * 2) ** 2; y = (t - .5) * h; s.obj(np.stack([(u - .5) * w, y, z(y) + d + .0006], 1), f, material(mat, c, img=img, **k), uv=np.stack([u, t], 1))
        s.obj(np.stack([(u - .5) * w, y, z(y)], 1), f[:, ::-1], material(mat, c)); 
        for a, b in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))):
            g = np.linspace(0, 1, n)[:, None]; e = np.array(a) * (1 - g) + np.array(b) * g; x, y = (e[:, 0] - .5) * w, (e[:, 1] - .5) * h; v = np.concatenate([np.stack([x, y, z(y)], 1), np.stack([x, y, z(y) + d + .0006], 1)]); i = np.arange(n - 1); s.obj(v, np.stack([i, i + 1, i + 1 + n, i + n], 1), material(mat, c))
    def screen(s, w, h, img, bulge=.02, r=.03, glow=1.25, glass=True):
        """A glowing face behind glass: softly bulged, rounded corners."""
        n = 72; u, t = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); u, t = u.ravel(), t.ravel(); a, b = w / 2, h / 2; x, y = u * a, t * b
        qx, qy = np.maximum(np.abs(x) - (a - r), 0), np.maximum(np.abs(y) - (b - r), 0); l = np.hypot(qx, qy); sc = np.where((qx > 0) & (qy > 0), np.minimum(1, r * np.maximum(qx, qy) / (r + 1e-9) / (l + 1e-9)), 1)
        x = np.sign(x) * (np.minimum(np.abs(x), a - r) + qx * sc); y = np.sign(y) * (np.minimum(np.abs(y), b - r) + qy * sc); z = bulge * (1 - (x / a) ** 2) * (1 - (y / b) ** 2)
        f = np.arange(n * n).reshape(n, n); f = np.stack([f[:-1, :-1], f[1:, :-1], f[1:, 1:], f[:-1, 1:]], -1).reshape(-1, 4); s.obj(np.stack([x, y, z], 1), f, material('screen', '#0c2226', img=img, glow=glow), uv=np.stack([x / w + .5, y / h + .5], 1))
    def eye(s, c, r, look=(0, 0), white='#fbf3e4', iris=None, pup=.58, ir=.80, hi=True, hr=1.0):
        """Glossy ball with a painted pupil and catchlight. look = degrees right (viewer's), up."""
        c = np.array(c, float); D = rot(-look[1], look[0], 0) @ vec(0, 0, 1); p = sphere((0, 0, 0), r, 'white', None, 128, 96); d = unit(p.v)
        cone = lambda ax, rad: np.degrees(np.arccos(np.clip(d @ unit(ax), -1, 1))) / 57.3 * r - np.arcsin(min(rad, .999)) * r
        A = {}; L = []
        if iris: A['L0'] = cone(D, ir); L.append(('L0', INK, .001)); A['L1'] = cone(D, ir * .88); L.append(('L1', iris, .001))
        A['L2'] = cone(D, pup); L.append(('L2', '#17131b', .001))
        if hi:
            U = unit(vec(-.55, .62, 1)); X = arc((0, 0, 1), D); A['L3'] = cone(X @ unit(U * [pup * .95, pup * .95, 1]), .24 * hr * (pup / .58) ** .6); L.append(('L3', '#ffffff', .001)); A['L4'] = cone(X @ unit(vec(.45, -.45, 1) * [pup, pup, 1]), .10 * hr); L.append(('L4', '#ffffff', .001))
        s.obj(p.v + c, p.t, material('eye', white, L), A, p.n)
    def lids(s, c, r, colr, up=.35, tilt=0, lo=None, lotilt=0, yaw=0, th=.10, mat='clay', rim=None, pitch=0):
        """Shell over an eyeball. up/lo = how far the lid comes down/up (0 open, 1 = to the centre). tilt>0 lowers the inner corner (cross), tilt<0 the outer (worried)."""
        c = np.array(c, float)
        for a, sg, tl in ((up, 1, tilt), (lo, -1, lotilt)):
            if a is None: continue
            q = np.sign(c[0]) or 1; e = 1 - a; N = rot(0, yaw * q, 0) @ rot(0, 0, tl * q) @ unit(vec(0, sg, .25)); o = r * (abs(unit(vec(0, 1, .25))[1]) * e + .242 * math.sqrt(max(0, 1 - e * e))); b = S(.01)
            f = lambda p, N=N, o=o: smax(np.abs(np.linalg.norm(p - c, axis=1) - r * (1 + th * .55)) - r * th * .62, o - (p - c) @ N, r * .10); b.f(f, c - r * 1.3, c + r * 1.3); s.blob(b, colr, mat, [(lambda p, N=N, o=o: (p - c) @ N - o - r * .13, rim, .004)] if rim else (), h=.62, cav=.01, wob=.0008)
    def eyes(s, x, y, z, r, lid, look=(0, 0), up=.35, tilt=0, lo=None, lotilt=0, yaw=0, up2=None, mat='clay', th=.10, rim=None, eye2={}, **k):
        for q in (1, -1): s.eye((q * x, y, z), r, look, **{**k, **(eye2 if q < 0 else {})}); s.lids((q * x, y, z), r, lid, up2 if up2 is not None and q < 0 else up, tilt, lo, lotilt, yaw, th, mat, rim)
    def lamp(s, pos, energy, colr, size, look=(0, .5, 0), shape='DISK', gloss=True):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = energy; l.color = colr; l.size = size; l.shape = shape; o = bpy.data.objects.new('l', l); P, L = Vector((pos[0], -pos[2], pos[1])), Vector((look[0], -look[2], look[1])); o.location = P; o.rotation_euler = (P - L).to_track_quat('Z', 'Y').to_euler(); s.sc.collection.objects.link(o)
        o.visible_glossy = gloss
    def render(s, out, size=480, ss=2, spp=48, cam=(0, .56, 5.2), look=(0, .5, 0), key=1.0, rim=1.0, fill=1.0, zoom=1.0):
        sc = s.sc; cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; P, L = Vector((cam[0], -cam[2], cam[1])), Vector((look[0], -look[2], look[1])); co.location = P; co.rotation_euler = (P - L).to_track_quat('Z', 'Y').to_euler(); cd.sensor_fit = 'VERTICAL'; cd.angle = 2 * math.atan(.5 / zoom / (P - L).length); cd.clip_start = .1
        s.lamp((-1.9, 2.3, 2.6), 118 * key, (1, .80, .58), 1.1); s.lamp((2.3, 1.9, -1.9), 150 * rim, (.42, .86, 1), .9); s.lamp((-2.3, 1.2, -1.7), 60 * rim, (.50, .80, 1), .8); s.lamp((1.9, .3, 2.9), 20 * fill, (.62, .80, 1), 2.0, gloss=False); s.lamp((-.2, -1.3, 2.0), 12 * fill, (1, .62, .42), 1.5, gloss=False)
        w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.60, .74, .86, 1); bg.inputs[1].default_value = .34 * fill; sc.world = w
        r = sc.render; r.engine = 'CYCLES'; r.resolution_x = r.resolution_y = size * ss; r.film_transparent = True; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 6; c.diffuse_bounces = 3; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
        r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('FACES_THREADS', 4)); r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; f = os.path.join(TMP, s.id + '.exr'); r.filepath = f; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f); W = size * ss; a = np.zeros(W * W * 4, np.float32); im.pixels.foreach_get(a); return grade(a.reshape(W, W, 4)[::-1], out, size)

def grade(a, out, size, ex=1.0, sat=1.10):
    """Premultiplied linear in, tone curve with a soft shoulder, webp out."""
    A = np.clip(a[..., 3:4], 0, 1); c = np.clip(a[..., :3] / np.maximum(A, 1e-4), 0, None) * ex; l = (c @ np.array([.2126, .7152, .0722]))[..., None]; c = np.clip(l + (c - l) * sat, 0, None)
    pk = c.max(-1, keepdims=True); t = .72; n = np.where(pk > t, t + (1 - t) * (1 - np.exp(-(pk - t) / (1 - t))), pk); c = c * n / np.maximum(pk, 1e-6); g = np.clip((pk - 1.1) / 5, 0, 1) * .8; c = c * (1 - g) + n * g
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055); c = np.clip(c, 0, 1); x = np.concatenate([c * A, A], -1); n = len(x) // size; x = x.reshape(size, n, size, n, 4).mean((1, 3)); al = x[..., 3:4]; rgb = np.where(al > .002, x[..., :3] / np.maximum(al, .002), 0)
    im = Image.fromarray((np.clip(np.concatenate([rgb, al], -1), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); s = im.filter(ImageFilter.UnsharpMask(1.1, 45, 1)); s.putalpha(im.getchannel('A')); im = s
    q = 88
    while True:
        b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, alpha_quality=90)
        if b.tell() < 30500 or q < 60: break
        q -= 3
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'wb').write(b.getvalue()); return b.tell(), q

# ================================================================ materials
def lin(c): return (*[float(x) for x in col(c)], 1.0)
MATS = dict(  # rough, coat, coat rough, sheen, subsurface, metallic
    clay=(.62, .05, .35, .0, .16, 0), skin=(.46, .18, .30, 0, .22, 0), fur=(.80, 0, .5, .35, .10, 0), felt=(.92, 0, .5, .55, .05, 0), cloth=(.86, 0, .5, .35, .04, 0), knit=(.90, 0, .5, .5, .06, 0), tweed=(.92, 0, .5, .45, .03, 0), corduroy=(.90, 0, .5, .5, .03, 0),
    plastic=(.42, .25, .18, 0, .08, 0), enamel=(.30, .6, .08, 0, .05, 0), rubber=(.70, 0, .4, .1, 0, 0), metal=(.28, 0, .1, 0, 0, 1), brass=(.30, 0, .1, 0, 0, 1), eye=(.16, 1, .03, 0, .05, 0), wet=(.22, .8, .05, 0, .15, 0), paper=(.85, 0, .5, .1, .05, 0), velvet=(.95, 0, .5, 1.0, 0, 0), horn=(.38, .35, .15, 0, .25, 0), porcelain=(.20, .9, .06, 0, .28, 0), black=(.05, 1, .02, 0, 0, 0))
def material(kind, base, layers=(), img=None, cav=False, glow=1.0, var=.07, bump=1.0, scale=1.0, rough=None, cavc=.52, emit=None, alpha=None, metal=None, emimg=None):
    m = bpy.data.materials.new(kind); m.use_nodes = True; t = m.node_tree; N, K = t.nodes, t.links; P = N['Principled BSDF']; I = P.inputs
    def nd(ty, **k):
        n = N.new(ty)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def mix(f, a, b, bt='MIX'):
        n = nd('ShaderNodeMix', data_type='RGBA', blend_type=bt); K.new(f, n.inputs[0]) if hasattr(f, 'links') else setattr(n.inputs[0], 'default_value', f)
        for i, x in ((6, a), (7, b)): K.new(x, n.inputs[i]) if hasattr(x, 'links') else setattr(n.inputs[i], 'default_value', x)
        return n.outputs[2]
    if kind == 'glow': I['Base Color'].default_value = (0, 0, 0, 1); I['Emission Color'].default_value = lin(base); I['Emission Strength'].default_value = glow; return m
    if kind == 'glass':
        I['Base Color'].default_value = lin(base); I['Alpha'].default_value = alpha or .12; I['Roughness'].default_value = .03; I['Coat Weight'].default_value = 1; I['Coat Roughness'].default_value = .02; return m
    if kind == 'screen':
        i = nd('ShaderNodeTexImage'); i.image = image(img); I['Base Color'].default_value = lin('#081417'); K.new(i.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = glow; I['Roughness'].default_value = .5; I['Specular IOR Level'].default_value = .12; return m
    r, coat, cr, sh, ss, me = MATS[kind]; c = lin(base); out = None; tc = nd('ShaderNodeTexCoord').outputs['Object']
    if img is not None: i = nd('ShaderNodeTexImage'); i.image = image(img); out = mix(i.outputs[1], c, i.outputs[0])
    cur = out if out is not None else c
    for a, cc, soft in layers:
        q = nd('ShaderNodeAttribute', attribute_name=a); g = nd('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); K.new(q.outputs['Fac'], g.inputs[0]); g.inputs[1].default_value = soft; g.inputs[2].default_value = -soft; cur = mix(g.outputs[0], cur, lin(cc))
    def tex(sc, det=2.0, ro=.5): n = nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc * scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; K.new(tc, n.inputs['Vector']); return n.outputs[0]
    def rng(x, a, b, lo, hi): g = nd('ShaderNodeMapRange'); K.new(x, g.inputs[0]); [setattr(g.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, b, lo, hi))]; return g.outputs[0]
    def grey(x): n = nd('ShaderNodeCombineColor'); [K.new(x, n.inputs[i]) for i in range(3)]; return n.outputs[0]
    if var and kind not in ('eye', 'black'): cur = mix(1.0, cur, grey(rng(tex(7, 3), .3, .7, 1 - var, 1 + var)), 'MULTIPLY')
    if cav: q = nd('ShaderNodeAttribute', attribute_name='cav'); k = rng(q.outputs['Fac'], .25, .95, 1, 0); dk = mix(1.0, cur, (cavc, cavc * .86, cavc * .92, 1), 'MULTIPLY'); cur = mix(k, cur, dk)
    if hasattr(cur, 'links'): K.new(cur, I['Base Color'])
    else: I['Base Color'].default_value = cur
    I['Roughness'].default_value = r if rough is None else rough; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = cr; I['Sheen Weight'].default_value = sh; I['Sheen Roughness'].default_value = .4; I['Subsurface Weight'].default_value = ss; I['Subsurface Radius'].default_value = (1, .45, .28); I['Subsurface Scale'].default_value = .035; I['Metallic'].default_value = me if metal is None else metal
    if emimg is not None: i = nd('ShaderNodeTexImage'); i.image = image(emimg); K.new(i.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = glow
    if emit: I['Emission Color'].default_value = lin(emit); I['Emission Strength'].default_value = glow
    if alpha: I['Alpha'].default_value = alpha
    # surface: thumb dents and grain for clay, threads for cloth
    H = []
    def wave(sc, axis, dist=0): n = nd('ShaderNodeTexWave', wave_type='BANDS', bands_direction=axis, wave_profile='SIN'); n.inputs['Scale'].default_value = sc * scale; n.inputs['Distortion'].default_value = dist; n.inputs['Detail'].default_value = 1; K.new(tc, n.inputs['Vector']); return n.outputs[1]
    if kind in ('clay', 'skin', 'horn', 'wet'): H = [(tex(16, 1), .0060 * bump), (tex(70, 2), .0014 * bump)]
    elif kind == 'fur':
        n = nd('ShaderNodeTexNoise'); mp = nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (120 * scale, 24 * scale, 120 * scale); K.new(tc, mp.inputs['Vector']); K.new(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 2; H = [(tex(14, 1), .006 * bump), (n.outputs[0], .0030 * bump)]
    elif kind in ('cloth', 'paper'): H = [(tex(9, 2), .008 * bump), (wave(52, 'X', .6), .0007 * bump), (wave(52, 'Y', .6), .0007 * bump)] if kind == 'cloth' else [(tex(9, 1), .002 * bump)]
    elif kind == 'felt': H = [(tex(9, 2), .006 * bump), (tex(95, 4, .7), .0032 * bump)]
    elif kind in ('tweed', 'velvet'): H = [(tex(9, 2), .006 * bump), (tex(120, 3, .7), .0030 * bump)]
    elif kind == 'corduroy': H = [(tex(9, 2), .005 * bump), (wave(24, 'X', .3), .0030 * bump)]
    elif kind == 'knit': H = [(tex(9, 2), .005 * bump), (wave(16, 'X', 0), .0070 * bump), (wave(26, 'Y', 1.5), .0030 * bump)]
    elif kind in ('plastic', 'enamel', 'rubber'): H = [(tex(8, 1), .0022 * bump), (tex(130, 1), .00025 * bump)]
    elif kind in ('metal', 'brass'): H = [(tex(12, 1), .0016 * bump)]
    nrm = None
    for x, d in H:
        b = nd('ShaderNodeBump'); b.inputs['Strength'].default_value = 1; b.inputs['Distance'].default_value = d; K.new(x, b.inputs['Height'])
        if nrm: K.new(nrm, b.inputs['Normal'])
        nrm = b.outputs[0]
    if nrm: K.new(nrm, I['Normal'])
    return m

# ================================================================ drawn things: screens, labels
def image(im):
    if isinstance(im, bpy.types.Image): return im
    f = os.path.join(TMP, 'tex_%d_%d.png' % (os.getpid(), len(bpy.data.images))); im.save(f); return bpy.data.images.load(f)
_F = {}
def font(size, name='daruma'):
    """The game's own lettering; needs fonttools + brotli, falls back to any bold sans."""
    if name not in _F:
        f = os.path.join(TMP, name + '.ttf')
        if not os.path.exists(f):
            try: from fontTools.ttLib import TTFont; q = TTFont(os.path.join(ROOT, 'assets', 'font', name + '.woff2')); q.flavor = None; q.save(f)
            except Exception as e: print('font fallback:', e); f = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
        _F[name] = f
    return ImageFont.truetype(_F[name], size)
class Draw:
    """Supersampled drawing in 0..w, 0..h units."""
    def __init__(s, w, h, bg=(0, 0, 0, 0), k=3): s.w, s.h, s.k = w, h, k; s.i = Image.new('RGBA', (w * k, h * k), bg); s.d = ImageDraw.Draw(s.i)
    def ell(s, x, y, a, b, c, ang=0):
        q = np.linspace(0, 6.2832, 64); u, v = np.cos(q) * a, np.sin(q) * b; r = math.radians(ang); s.poly(np.stack([x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r)], 1), c)
    def half(s, x, y, a, b, c, up=False): q = np.linspace(0, math.pi, 40) * (-1 if up else 1); s.poly(np.stack([x + np.cos(q) * a, y + np.sin(q) * b], 1), c)
    def poly(s, p, c): s.d.polygon([tuple(q) for q in (np.array(p) * s.k)], fill=c)
    def line(s, p, w, c, n=12):
        q = catmull([(a, b, 0) for a, b in p], n)[:, :2] * s.k if len(p) > 2 and n else np.array(p, float) * s.k; r = w * s.k / 2; s.d.line([tuple(a) for a in q], fill=c, width=int(2 * r), joint='curve'); [s.d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), fill=c) for a in q]
    def rect(s, x0, y0, x1, y1, r, c, o=None, w=0): s.d.rounded_rectangle([v * s.k for v in (x0, y0, x1, y1)], r * s.k, c, o, int(w * s.k))
    def text(s, x, y, t, size, c, name='daruma', an='mm', ang=0):
        if ang: q = Image.new('RGBA', s.i.size); ImageDraw.Draw(q).text((x * s.k, y * s.k), t, font=font(int(size * s.k), name), fill=c, anchor=an); q = q.rotate(ang, center=(x * s.k, y * s.k), resample=Image.BICUBIC); s.i.alpha_composite(q); s.d = ImageDraw.Draw(s.i)
        else: s.d.text((x * s.k, y * s.k), t, font=font(int(size * s.k), name), fill=c, anchor=an)
    def out(s): return s.i.resize((s.w * 2, s.h * 2), Image.LANCZOS)
def face(w, h, fn, c=MINT, bg='#0c2226', halo='#46aa96', lines=True):
    """Same recipe as the live face in the game: dark glass, a soft halo, thick glowing strokes, scanlines."""
    d = Draw(w, h); fn(d, c); a = d.out(); W, H = a.size; y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x - W / 2) / W, (y - H / 2) / H * .9); k = (np.clip(1 - r / .62, 0, 1) ** 1.3 * .42)[..., None]
    hx = lambda q: np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)], float); b = hx(bg) * (1 - k) + hx(halo) * k; g = np.asarray(a.filter(ImageFilter.GaussianBlur(W * .035)), float); b = b + g[..., :3] * g[..., 3:] / 255 * .55
    f = np.asarray(a, float); al = f[..., 3:] / 255; b = b * (1 - al) + f[..., :3] * al
    if lines: b = b * np.where((y // 5) % 2, 1, .86)[..., None]
    q = x / W + y / H * .55; u = np.clip(1 - np.hypot((x / W - .5) * 1.02, (y / H - .5) * 1.02) / .72, 0, 1); b = b + (34 * ((q > .20) & (q < .40)) + 20 * ((q > .44) & (q < .49)))[..., None] * np.clip(u * 3, 0, 1)[..., None] * (1 - y / H)[..., None]  # a painted sheen, the real lamps would drown the face
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGB')

# ================================================================ parts the visitors share
def hand(F, T, R, c, k=1.0, mat='clay', curl=.5, n=4, thumb=1, spread=1.0, fat=1.0, side=1, paint=()):
    """Mitten of a hand: palm facing +Z, fingers along +Y, thumb towards side*X. curl folds the fingers towards the palm."""
    with F.at(T, R, k):
        b = S(.012); b.e((0, .012, 0), (.050 * fat, .050, .030 * fat)); a = np.radians(95 * curl)
        for i in range(n):
            u = (i - (n - 1) / 2); x = u * .086 / max(n - 1, 1) * fat; p0 = vec(x, .042 - abs(u) * .004, .0); p1 = p0 + vec(u * .006 * spread, .036 * math.cos(a), .036 * math.sin(a)); p2 = p1 + vec(u * .004 * spread, .034 * math.cos(2 * a), .034 * math.sin(2 * a)); b.path([p0, p1, p2], [.0195 * fat, .018 * fat, .0155 * fat], .008, 3)
        if thumb == 2: b.path([(side * .030, -.004, .004), (side * .078, .006, .008), (side * .118, .000, .002)], [.023 * fat, .021 * fat, .018 * fat], .010, 3)
        elif thumb: b.path([(side * .035, -.006, .004), (side * .062, .016, .016), (side * .060 , .040, .030)], [.021 * fat, .019 * fat, .016 * fat], .010, 3)
        F.blob(b, c, mat, paint)
def puffs(F, pts, c='#e9ebe8'):
    """Smoke or steam as soft clay lumps: (x, y, z, r)."""
    for i, (x, y, z, r) in enumerate(pts):
        rg = np.random.default_rng(i + 3); g = S(r * .10); g.e((x, y, z), r * .80); D = np.array([(math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h)) for a, h in zip(np.arange(17) * 2.4 + i, np.linspace(-.92, .92, 17))]); [g.e(vec(x, y, z) + d * r * .66, r * rg.uniform(.34, .50), k=r * .09) for d in D]; F.blob(g, c, 'clay', cavc=.78, bump=.6, h=.55, wob=0)
def hair(F, roots, tips, r, c, mat='plastic', sag=.0, seg=6):
    for a, b in zip(np.array(roots, float), np.array(tips, float)): F.tube([a, (a + b) / 2 + vec(0, sag, 0), b], [r, r * .85, r * .3], c, mat, 5, seg)

def spread(b, region, gap, seed=1, h=.012):
    """Evenly scattered points on a sculpt, with normals."""
    v, _ = b.mesh(h); v = v[region(v) < 0]; r = np.random.default_rng(seed); v = v[r.permutation(len(v))]; from scipy.spatial import cKDTree; T = cKDTree(v); live = np.ones(len(v), bool); o = []
    for i in range(len(v)):
        if live[i]: o.append(i); live[T.query_ball_point(v[i], gap)] = False
    v = v[o]; return v, unit(b.grad(v, .004))
def plumage(F, b, region, gap, size, flow, colr, lift=16, mat='fur', paint=(), seed=1, k=.004, **kw):
    """Overlapping feathers: size = (half width, half length, half thickness), flow(p) = the way they lie."""
    P, N = spread(b, region, gap, seed); o = np.argsort(P[:, 1]); q = S(k); d = np.asarray(flow(P), float) * np.ones((len(P), 3))
    for p, n, t in zip(P[o], N[o], d[o]): t = unit(t - (t @ n) * n); x = np.cross(t, n); R = np.stack([x, t, n], 1) @ rot(lift, 0, 0); q.e(p + R @ vec(0, size[1] * .55, size[2] * .3), size, R)
    F.blob(q, colr, mat, paint, **kw); return P, N
def torso(r=(.31, .34, .23), c=(0, .02, -.03), arms=(), ra=(.095, .070), k=.05, bump=.0045):
    """Shoulders and sleeves in one lump. arms = lists of points, shoulder to wrist."""
    b = S(.05, lambda p: noise(p * [1, .5, 1], 17, 4) * bump); b.e(c, r)
    b.core = S(.05, b.bump); b.core.e(c, r)
    for a in arms: b.path(a, list(ra), k, 6)
    return b
def cuffs(arms, off=0, r=.12):
    """Region beyond the wrists, to end a sleeve."""
    q = [(np.array(a[-1], float), unit(np.array(a[-1], float) - np.array(a[-2], float))) for a in arms]; return OR(*[(lambda p, w=w, u=u: np.maximum(-((p - w) @ u + off), np.linalg.norm(p - w, axis=1) - r)) for w, u in q]) if q else (lambda p: np.full(len(p), 9.))
def jacket(F, b, c, v, lapel=None, lc=None, arms=(), off=.016, th=.010, mat='cloth', cuff=.03, paint=(), lmat=None, box=((-.55, -.12, -.4), (.55, .6, .5))):
    """Coat over a torso. v = outline of the opening, lapel = outline of the viewer's right one (mirrored)."""
    a = S(.01); a.f(shell(b, off, th, AND(NOT(front(poly2(v, .004), -.02)), NOT(cuffs(arms, cuff)))), *box); F.blob(a, c, mat, paint)
    if lapel is not None: a = S(.01); f = poly2(lapel, .004); a.f(shell(b.core, off + th * 1.7, th * .8, AND(absx(lambda p: f(p[:, 0], p[:, 1])), lambda p: -p[:, 2]), .009), *box); F.blob(a, lc or c, lmat or mat)
def tie(F, b, c, c2, top=.33, bot=.02, w=.045, off=.016, z=0, stripes=.075):
    b = getattr(b, 'core', b); a = S(.01); f = poly2([(-w * .55, top - .02), (w * .55, top - .02), (w * 1.15, bot + .06), (0, bot), (-w * 1.15, bot + .06)], .003); a.f(shell(b, off, .009, front(f, z)), (-.1, bot - .05, 0), (.1, top + .05, .5)); F.blob(a, c, 'cloth', [(lambda p: np.abs((p[:, 1] + p[:, 0] * .7 + 9) % stripes - stripes / 2) - stripes * .16, c2)] if stripes else (), h=.7)
    a = S(.01); f = poly2([(-w * .8, top + .02), (w * .8, top + .02), (w * .5, top - .045), (-w * .5, top - .045)], .006); a.f(shell(b, off + .012, .015, front(f, z)), (-.1, top - .1, 0), (.1, top + .08, .5)); F.blob(a, c, 'cloth', h=.7)
def on(b, x, y, z0=1.0, off=0):
    """Point on the front of a sculpt."""
    q = vec(x, y, z0)[None]
    for _ in range(90): q[:, 2] -= np.clip(b(q), -.05, .2) * .8
    return q[0] + b.normal(q)[0] * off
def specs(F, x, y, z, r, c, th=.010, ang=0, lens=True, bridge=.0, temple=None, mat='plastic', sx=1.0, alpha=.05):
    for q in (1, -1):
        a = np.linspace(0, 2 * np.pi, 49); R = rot(0, q * ang, 0); F.tube([vec(q * x, y, z) + R @ vec(sx * r * math.cos(t), r * math.sin(t), 0) for t in a], th, c, mat, 0, 14)
        if lens: F.lathe([(0, -.004), (r * .5, -.001), (r * .98, .006), (r * .98, .010), (r * .5, .014), (0, .016)], '#0a0d10', 'glass', R @ np.diag([sx, 1, 1]) @ rot(90), (q * x, y, z), alpha=alpha)
        if temple is not None: F.tube([vec(q * x, y, z) + R @ vec(q * r * sx, .01, 0), vec(*mx(q, temple))], th * .8, c, mat, 6, 10)
    i = x - r * sx * math.cos(math.radians(ang)); F.tube([(-i, y + r * .15, z + r * sx * math.sin(math.radians(ang)) * .9), (0, y + r * .15 + bridge, z + r * sx * math.sin(math.radians(ang)) + .012), (i, y + r * .15, z + r * sx * math.sin(math.radians(ang)) * .9)], th, c, mat, 6, 12)
def brows(F, x, y, z, w, r, c, lift=0, arch=.012, mat='fur', dz=.03, bump=.004, l2=None, y2=0):
    """lift>0 raises the inner ends (worried), lift<0 lowers them (cross)."""
    for q in (1, -1):
        l = l2 if (l2 is not None and q < 0) else lift; d = y2 if q < 0 else 0; b = S(.012, lambda p: noise(p, 60, 2) * bump); b.path([(q * (x - w), y + l + d, z + .010), (q * x, y + arch + d, z), (q * (x + w), y - l * .6 + d, z - dz)], [r * .75, r, r * .55]); F.blob(b, c, mat, h=.7)

# ================================================================ ten visitors
def kebab(F):
    """The kebab man. Everything is on the house except the kebab."""
    SK, SD = '#a9705a', '#8a5646'
    with F.at((0, 0, 0), rot(0, -14, 0)):
        b = S(.08, lambda p: noise(p * [1, .45, 1], 16, 4) * .0045); b.e((0, .06, -.02), (.40, .36, .29)); b.two(lambda q: b.c((q * .27, .25, -.02), (q * .395, .05, .06), .112, .115, k=.06)); F.blob(b, '#f3ead9', 'cloth', [(above(-.2), 'white')])
        bib = AND(front(poly2([(-.135, .335), (.135, .335), (.25, .16), (.27, -.2), (-.27, -.2), (-.25, .16)], .012), 0)); a = S(.01); a.f(shell(b, .016, .010, bib), (-.36, -.1, 0), (.36, .40, .40))
        F.blob(a, 'tomato', 'cloth', [(front(ell2(.10, .15, .030, .022, 20), 0), '#f0b13c'), (front(ell2(.135, .115, .013, .011), 0), '#f0b13c'), (front(ell2(-.13, .09, .035, .018, -30), 0), '#a93a20')])
        a = S(.01); a.f(shell(b, .018, .008, AND(lambda p: np.abs(np.abs(p[:, 0]) - .118 - .1 * (p[:, 1] - .33)) - .018, lambda p: .30 - p[:, 1])), (-.2, .28, -.3), (.2, .46, .4)); F.blob(a, '#c2401f', 'cloth')
        with F.at((0, .05, 0), rot(3, 0, 5)):
            h = S(.06); h.e((0, .585, -.03), (.235, .215, .215)); h.e((0, .47, .0), (.265, .175, .235), k=.09); h.two(lambda q: h.e((q * .10, .475, .20), (.120, .092, .100), k=.022)); h.e((0, .375, .13), (.12, .06, .09), k=.04); h.two(lambda q: h.e((q * .125, .60, .145), (.075, .072, .06), k=.03))
            m = lambda x, y: np.maximum(ell2(0, .432, .120, .078)(x, y), y - .425 - 3.2 * x * x); F.blob(h, SK, 'clay', [(absx(ball((.105, .468, .26), (.128, .092, .13))), '#dcae90', .006), (front(m, .1), '#4a1a1c', .003), (OR(ball((.20, .37, 0), (.10, .05, .2)), ball((-.20, .37, 0), (.10, .05, .2))), SD, .03)])
            t = S(.02); t.e((0, .376, .205), (.050, .022, .04)); F.blob(t, '#d9674f', 'wet')
            for q in (1, -1): b2 = S(.004); b2.path([(q * .070, .435, .235), (q * .082, .355, .300), (q * .092, .265, .300), (q * .088, .185, .270)], [.038, .037, .028, .009], n=6, flat=((0, 0, 1), 1.1)); F.blob(b2, '#fffaf0', 'horn', [(lambda p: .375 - p[:, 1], '#f1dcae', .06)])
            n = S(.02); n.e((0, .553, .285), (.050, .033, .030)); F.blob(n, '#3c2430', 'wet')
            rg = np.random.default_rng(5); R_, T_ = [], []
            for q in (1, -1):
                for i in range(15): a_ = rg.uniform(-2.4, .6); rr = rg.uniform(.25, .85); p = vec(q * (.105 + .10 * rr * math.cos(a_)), .475 + .075 * rr * math.sin(a_), .284 - .045 * rr * rr); R_.append(p); T_.append(p + vec(q * .055 * (.5 + rr), -.045 * rr - .01, .040))
            hair(F, R_, T_, .0058, '#4a2c2a', sag=.008)
            F.eyes(.108, .642, .172, .052, SK, (-6, 1), .22, 2, .30, 6, 8, pup=.68, rim=SD)
            for q in (1, -1): b3 = S(.016, lambda p: noise(p, 60, 2) * .004); b3.path([(q * .050, .757, .196), (q * .110, .780, .176), (q * .186, .740, .112)], [.017, .028, .020]); F.blob(b3, '#5b382f', 'fur')
            with F.at((.03, .775, -.03), rot(-8, 0, -9)):  # paper boat hat
                c = S(.01); c.f(lambda p: smax(smax(np.abs(p[:, 0]) / 1.0 - .175 + .0 * p[:, 1] - np.sqrt(np.clip(1 - (p[:, 2] / .215) ** 2, 0, 1)) * .0 + .10 * (p[:, 2] / .2) ** 2, p[:, 1] - .125 + .25 * np.abs(p[:, 0]) + .0 * p[:, 2], .015), smax(-p[:, 1] - .03, np.abs(p[:, 2]) - .20 + .1 * p[:, 1], .015), .015), (-.2, -.05, -.22), (.2, .14, .22))
                F.blob(c, '#fbf6ea', 'paper', [(lambda p: np.abs(p[:, 1] - .022) - .017, 'tomato'), (front(lambda x, y: np.abs(x) - .003, 0), '#d8cdb8')])
        # the kebab itself
        with F.at((-.285, .262, .275), rot(8, 20, 15), 1.28):
            w = S(.012, lambda p: noise(p, 40, 3) * .003); w.c((0, -.10, 0), (0, .085, 0), .040, .066); F.blob(w, '#e9bf7d', 'clay', [(lambda p: .35 - (noise(p, 34, 8)), '#c98d49', .12), (above(.0), '#e9bf7d', .01)])
            f = S(.01, lambda p: noise(p, 55, 9) * .006); f.c((0, -.115, 0), (0, -.005, 0), .043, .062); F.blob(f, '#c9ced2', 'metal', bump=5)
            rg = np.random.default_rng(2)
            for i in range(26):
                a_ = i * 2.4; rr = .048 * math.sqrt((i + .5) / 26); y = .125 + .030 * (1 - i / 26) + rg.uniform(-.008, .008); cc, r = [('#9a4f2c', (.026, .013, .017)), ('#7fae4a', (.030, .006, .022)), ('#e4572e', (.019, .019, .008)), ('#8a4526', (.024, .013, .016)), ('#fbf4e6', (.018, .010, .014))][i % 5]
                b4 = S(.01, lambda p, i=i: noise(p, 70, i) * .004); b4.e((0, 0, 0), r)
                with F.at((rr * math.cos(a_), y, rr * math.sin(a_)), rot(*rg.uniform(-60, 60, 3))): F.blob(b4, cc, 'wet' if cc in ('#fbf4e6', '#e4572e') else 'clay')
        b = S(.02); b.e((-.300, .215, .235), (.060, .080, .045), rot(0, 10, 12)); b.path([(-.345, .200, .235), (-.300, .200, .322), (-.225, .215, .330)], [.036, .033, .024], .02); b.path([(-.345, .245, .235), (-.300, .250, .325), (-.232, .262, .330)], [.032, .030, .022], .02); b.c((-.38, .08, .10), (-.33, .19, .22), .066, .055, k=.03); F.blob(b, SK)
        s_ = S(.02, lambda p: noise(p, 18, 6) * .004); s_.c((-.40, .09, .05), (-.365, .140, .165), .100, .083); F.blob(s_, '#f3ead9', 'cloth', [(lambda p: np.abs((p - vec(-.375, .135, .165)) @ unit(vec(.045, .035, .115)) - .040) - .010, 'tomato')])
        b = S(.02); b.c((.39, .02, .12), (.34, .04, .30), .07, .055); b.e((.31, .06, .33), (.07, .05, .04)); F.blob(b, SK)
    return dict(look=(-.015, .480, 0), zoom=.94)

def dave(F):
    """Dave. He once asked if his mole is normal."""
    FU, PK = '#6a5864', '#ee9f93'
    with F.at((0, -.015, 0), rot(0, -13, 0)):
        arms = [[(.22, .20, 0), (.355, .05, .06), (.27, .10, .26)], [(-.22, .20, 0), (-.41, .08, .06), (-.390, .285, .26)]]; b = torso((.30, .33, .23), arms=arms); F.blob(b, '#5fa08d', 'knit', [(cuffs(arms, .035), '#3d7668'), (lambda p: np.maximum(np.abs(p[:, 1] - .125 - .012 * np.sign(np.sin(p[:, 0] * 105))) - .020, np.abs(p[:, 0]) - .3), CREAM), (lambda p: np.abs(p[:, 1] - .065) - .007, CREAM)])
        for q in (1, -1):  # shirt collar, one wing escaped
            a = S(.01); f = poly2([(.0, .315), (.10, .345), (.125, .285), (.055, .245 if q > 0 else .262)], .004); a.f(shell(b, .012 if q > 0 else .022, .008, lambda p, q=q: np.maximum(f(q * p[:, 0], p[:, 1]), -p[:, 2]), .008), (-.2, .2, 0), (.2, .4, .4)); F.blob(a, CREAM, 'cloth')
        im = Draw(120, 84, '#fbf4e6'); im.rect(0, 0, 120, 26, 0, TOM); im.text(60, 13, "HELLO I'M", 15, '#fff', 'rubik-700'); im.text(60, 56, 'Dave', 40, INK, ang=4); P_ = on(b.core, -.105, .165, off=.012)
        with F.at(P_ + vec(.004, 0, .010), rot(-30, -20, 5)): F.card(.140, .098, im.out())
        with F.at((0, .01, 0), rot(4, -7, 6)):
            h = S(.07, lambda p: noise(p, 22, 5) * .0035); h.e((0, .59, -.03), (.235, .225, .215)); h.e((0, .47, -.02), (.255, .16, .215), k=.10); h.c((0, .520, .10), (0, .478, .37), .140, .058, k=.10); F.blob(h, FU, 'fur', [(ball((0, .445, .32), (.135, .095, .24)), '#957b86', .04)])
            n = S(.03); n.c((0, .494, .28), (0, .482, .43), .072, .047); n.e((0, .486, .458), (.050, .043, .034), k=.02); n.two(lambda q: n.e((q * .024, .474, .489), (.009, .012, .012), k=.007, op='-')); F.blob(n, PK, 'skin', [(ball((0, .49, .49), (.075, .055, .055)), '#e0716f', .02)])
            m = S(.008); m.path([on(h, x, y) for x, y in ((-.062, .395), (-.032, .403), (0, .396), (.032, .405), (.064, .393))], .0075); F.blob(m, '#3b2a35', 'clay', h=.6)
            t = S(.012); t.box('', on(h, .004, .388) + (0, -.010, -.004), (.021, .019, .008), .006, taper=0); F.blob(t, '#fff6e0', 'horn', [(front(lambda x, y: np.abs(x) - .0015), '#c9b48e')], h=.6)
            # the mole in question
            q = on(n, .024, .520, off=.002); g = S(.004, lambda p: noise(p, 90, 3) * .002); g.e(q, (.025, .022, .018)); F.blob(g, '#7a4027', 'skin', h=.55); hair(F, [q + (.002, .010, .010)], [q + (.034, .060, .014)], .0030, INK, sag=-.006)
            F.eyes(.098, .625, .165, .071, FU, (5, -4), .12, -14, .10, 0, 10, pup=.36, hr=.9); specs(F, .103, .622, .222, .086, '#f0b13c', .0115, 12, temple=(.235, .64, -.03), alpha=.13)
            brows(F, .108, .755, .190, .060, .019, '#3f323c', .034, .010)
            for x, a, l in ((-.03, -30, .10), (.0, -6, .125), (.03, 24, .10)): g = S(.004); g.path([(x, .795, -.02), (x + l * .4 * math.sin(math.radians(a)), .84, -.02), (x + l * math.sin(math.radians(a * 1.8)), .80 + l * .75, -.0)], [.014, .010, .002]); F.blob(g, '#3f323c', 'fur')
            for x, y, z, k in ((.205, .72, .11, 1), (.225, .60, .115, .7)): d = S(.01); d.e((x, y, z), .020 * k); d.c((x, y, z), (x - .006, y + .040 * k, z - .01), .015 * k, .003, k=.01); F.blob(d, '#c9f0f4', 'wet', h=.6)
        # one paw points, the other one worries. Both are built for digging
        def paw(T, R, k, pts):
            with F.at(T, R, k):
                p = S(.014); p.e((0, 0, 0), (.066, .060, .036)); c = S(.003)
                for a, b, d in pts: a, b, d = vec(*a), vec(*b), vec(*d); p.path([a, b], [.025, .021], .012, 0); c.path([b, (b + d) / 2 + vec(0, .002, .004), d], [.0165, .013, .003], .003)
                F.blob(p, PK, 'skin', [(ball((0, -.004, .036), (.040, .034, .02)), '#e58580', .01)]); F.blob(c, '#fff0d6', 'horn', h=.7)
        paw((-.380, .375, .335), rot(0, 6, -10), 1.12, [((.03, .03, .01), (.080, .060, .022), (.138, .086, .030)), ((.035, .0, .02), (.056, .010, .046), (.030, .012, .078)), ((.030, -.03, .02), (.048, -.026, .046), (.020, -.026, .074)), ((-.02, .04, .0), (-.030, .078, .02), (-.022, .118, .038))])
        paw((.195, .140, .325), rot(-8, -8, 22), 1.18, [((-.05, .02, .0), (-.080, .040, .012), (-.128, .052, .020)), ((-.03, .045, .0), (-.044, .078, .012), (-.070, .124, .020)), ((.0, .05, .0), (.0, .088, .012), (-.006, .140, .020)), ((.03, .045, .0), (.042, .078, .012), (.052, .124, .020))])
    return dict(look=(-.030, .475, 0), zoom=.95)

def council(F):
    """The council lady. She has seen everything, and she has it in writing."""
    G, K_, W = '#8ea3b3', '#2b2a38', '#f3eee2'
    with F.at((.05, 0, 0), rot(0, -16, 0)):
        arms = [[(.18, .17, -.02), (.29, .0, .05), (.20, .0, .20)], [(-.18, .17, -.02), (-.33, -.0, .06), (-.24, .13, .24)]]; b = torso((.25, .30, .20), (0, -.02, -.03), arms, (.085, .062)); F.blob(b, W, 'cloth')
        P = [(0, .13, .0), (.035, .27, .055), (.025, .39, .02), (-.02, .51, -.03), (-.015, .65, -.005)]; n = S(.05, lambda p: noise(p, 20, 5) * .003); n.path(P, [.120, .082, .070, .070, .085], .05)
        F.blob(n, W, 'fur', [(lambda p: np.maximum(np.maximum(np.abs(np.abs(p[:, 0] - np.interp(p[:, 1], [.13, .27, .39, .51, .65], [0, .035, .025, -.02, -.015])) - .022) - .008 * (np.sin(p[:, 1] * 95) + .25), .05 - p[:, 2] + np.interp(p[:, 1], [.13, .27, .39, .51, .65], [0, .05, .02, -.03, -.01])), p[:, 1] - .54), K_), (lambda p: p[:, 2] - np.interp(p[:, 1], [.13, .27, .39, .51, .65], [0, .055, .02, -.03, .0]) + .035, G, .02)])
        jacket(F, b, '#8c4a45', [(-.085, .40), (.085, .40), (.01, .03), (-.01, .03)], [(.012, .04), (.075, .24), (.155, .215), (.125, .165), (.150, .150)], '#7a3d3b', arms, mat='tweed', cuff=.02)
        s_ = S(.02, lambda p: noise(p * [1, .4, 1], 34, 6) * .006); s_.t((0, .205, .012), .098, .034, rot(8, 0, 3)); s_.e((-.075, .180, .110), (.034, .030, .028)); s_.path([(-.075, .180, .11), (-.115, .115, .165), (-.120, .05, .195)], [.022, .034, .040], .01, flat=((0, 0, 1), 2.0)); F.blob(s_, 'mustard', 'cloth', [(lambda p: .30 - noise(p, 95, 8), '#fff0c8', .05)])
        for q in (1, -1): F.tube([(q * .06, .20, .10), (q * .048, .10, .20), (.045, -.005, .215)], .006, 'teal', 'cloth', 8, 8)
        with F.at((0, .675, .0), rot(6, -28, 5), 1.42):
            h = S(.04, lambda p: noise(p, 24, 5) * .002); h.e((0, .02, -.01), (.098, .092, .118)); h.c((0, .01, .04), (0, -.004, .13), .076, .042, k=.05)
            cap = lambda p: np.maximum(.045 + .10 * np.abs(p[:, 2] + .02) - p[:, 1], .030 - np.abs(p[:, 0])); F.blob(h, W, 'fur', [(cap, K_)])
            for q, y0, L, w in ((1, 0, .30, .020), (-1, .0, .27, .020), (1, .03, .20, .015)): f = S(.006); f.path([(q * .055, .055 + y0 * .3, -.05), (q * .070, .075 + y0, -.14), (q * .045 + .03, .045 + y0 * 2, -.14 - L * .5), (.05, -.02 + y0 * 3, -.14 - L)], [.022, w, w * .8, .003], .006, flat=((0, 1, 0), 1.0)); F.blob(f, K_, 'fur')
            bk = S(.014); bk.path([(0, .012, .10), (0, .002, .24), (0, -.022, .41)], [.036, .022, .004], .01); lo_ = S(.014); lo_.path([(0, -.020, .10), (0, -.024, .23), (0, -.032, .375)], [.029, .017, .003], .01); F.blob(bk, '#e8a93a', 'horn', [(lambda p: p[:, 2] - .33 + p[:, 1], '#c97a26', .05)]); F.blob(lo_, '#d4902c', 'horn')
            F.eyes(.066, .034, .052, .040, '#aebecb', (4, -10), .56, 4, .28, 0, 26, iris='#f2c33f', ir=.80, pup=.46, rim='#5d6b7a')
            with F.at((0, -.004, .175), rot(-14, 0, 0)): specs(F, .043, .004, 0, .036, 'tomato', .0062, 8, sx=1.22, alpha=.10, temple=(.082, .035, -.165))
            for q in (1, -1): c = [vec(q * .100, .032, .03), vec(q * .128, -.03, .0), vec(q * .112, -.12, -.03), vec(q * .055, -.16, -.075), vec(0, -.17, -.09)]; [F.ball(p, .0062, 'mustard', 'brass') for p in catmull(c, 9)]
        im = Draw(170, 220, '#fbf4e6'); im.rect(0, 0, 170, 40, 0, '#2f7f7a'); im.text(85, 21, 'COMPLAINTS', 21, '#fff'); [(im.rect(16, 58 + i * 30, 32, 74 + i * 30, 2, '#fff', INK, 2.5), im.line([(42, 66 + i * 30), (42 + w, 66 + i * 30)], 6, '#b9ada4'), im.line([(17, 65 + i * 30), (23, 73 + i * 30), (37, 52 + i * 30)], 5, TOM)) for i, w in enumerate((100, 84, 106, 70, 92))]
        with F.at((-.205, .175, .335), rot(-16, 14, 9)):
            F.box((0, 0, -.006), (.112, .145, .006), .006, '#b07a45', 'plastic'); 
            with F.at((0, -.012, 0)): F.card(.196, .255, im.out(), .003, bend=.004)
            F.box((0, .135, .008), (.045, .014, .010), .006, 'tape', 'metal'); F.box((0, .150, .008), (.018, .014, .008), .006, 'tape', 'metal')
        for T, R in (((-.275, .055, .365), rot(0, 30, -30)), ): hand(F, T, R, G, 1.0, 'fur', curl=.75, side=-1, n=4)
        hand(F, (.085, .055, .315), rot(-6, -170, 50), G, 1.05, 'fur', curl=.62, side=-1)
        with F.at((.045, .125, .355), rot(-20, 0, 48)): F.lathe([(0, -.085), (.004, -.07), (.010, -.055), (.010, .08), (.008, .09), (0, .09)], 'tomato', 'plastic'); F.lathe([(.0105, .035), (.0125, .037), (.0125, .045), (.0105, .047)], 'mustard', 'brass')

def press(F):
    """The journalist, a magpie. It is on the record. It was always on the record."""
    K_, BL, W, TR = '#262433', '#2f5f96', '#f5efe2', '#c9a06a'
    with F.at((-.005, 0, 0), rot(0, -15, 0)):
        t = S(.03); t.path([(.10, .10, -.24), (.24, .34, -.34), (.345, .58, -.42), (.40, .73, -.45)], [.05, .060, .056, .020], .03, flat=((.5, -.3, .8), 2.2)); F.blob(t, '#2a4f7d', 'fur', [(lambda p: noise(p, 9, 3) * .02 + .001, '#2f7f7a', .02)], rough=.35)
        arms = [[(.21, .19, 0), (.35, .05, .07), (.27, .125, .25)], [(-.21, .19, 0), (-.37, .06, .07), (-.29, .10, .27)]]; b = torso((.29, .33, .22), arms=arms); F.blob(b, W, 'fur')
        jacket(F, b, TR, [(-.115, .40), (.115, .40), (.02, .04), (-.02, .04)], [(.035, .02), (.125, .275), (.215, .235), (.175, .180), (.205, .150)], '#b98d57', arms, cuff=.02, paint=[(front(lambda x, y: np.maximum(np.abs(x - .165) - .0035, .13 - y) * 1.0, 0), '#a47a48')])
        for q in (1, -1): F.lathe([(0, 0), (.016, 0), (.018, .004), (.016, .010), (.010, .008), (0, .008)], '#6b4526', 'horn', rot(80, 0, 0), on(b, q * .085, .055, off=.030))
        c = S(.012); c.f(lambda p: smax(np.abs(np.hypot(p[:, 0], (p[:, 2] + .01) * 1.1) - .150 - .45 * (p[:, 1] - .28) - .02 * np.abs(p[:, 0]) * 0) - .011, np.maximum(np.abs(p[:, 1] - .325 + .10 * p[:, 2]) - .065, .045 - np.abs(p[:, 0]) + np.minimum(0, p[:, 2]) * 2 + (p[:, 1] - .39) * -.5), .014), (-.26, .2, -.26), (.26, .45, .26)); F.blob(c, TR, 'cloth')
        with F.at((0, .02, .02), rot(5, 4, -5)):
            h = S(.05, lambda p: noise(p, 24, 5) * .002); h.e((0, .56, 0), (.205, .200, .195)); h.e((0, .43, .01), (.155, .10, .14), k=.08); F.blob(h, K_, 'fur', [(lambda p: .10 + .02 * np.cos(p[:, 0] * 40) + (p[:, 1] - .36) * -1 * 0 - (.50 - p[:, 1]), BL, .05), (absx(ball((.17, .52, .08), (.07, .09, .12))), '#2f7f8a', .05)], rough=.42)
            up = S(.018); up.path([(0, .560, .13), (0, .556, .30), (0, .520, .465)], [.074, .050, .006], .02); lo = S(.016); lo.path([(0, .500, .13), (0, .452, .25), (0, .416, .355)], [.054, .034, .006], .02); F.blob(up, '#6f6a80', 'horn'); F.blob(lo, '#565166', 'horn')
            t = S(.01); t.path([(0, .515, .15), (0, .486, .26), (0, .484, .33)], [.030, .022, .010], .01); F.blob(t, '#e4685a', 'wet')
            F.eyes(.100, .628, .142, .074, '#4b4660', (-3, 1), .34, 5, .16, 0, 10, pup=.46, hr=1.05, up2=.10, rim='#6d6785')
            brows(F, .108, .735, .150, .052, .013, '#4b4660', -.018, .012, l2=.010, y2=.012)
            with F.at((.0, .715, -.02), rot(-10, 0, -10)):  # the hat
                br = S(.01, lambda p: .0); br.f(lambda p: smax(np.abs(p[:, 1] - .10 * np.clip(np.hypot(p[:, 0], p[:, 2]) - .2, 0, 1) * np.sign(.3 - p[:, 2] * 4) - 1.2 * p[:, 0] ** 2 * .35) - .008, np.hypot(p[:, 0], p[:, 2] * .95) - .285, .012), (-.3, -.06, -.31), (.3, .10, .31)); F.blob(br, '#8d6a4a', 'felt')
                cr = S(.03); cr.f(lambda p: smax(np.hypot(p[:, 0], p[:, 2] * .92) - .200 + .28 * p[:, 1], np.abs(p[:, 1] - .075) - .090, .035), (-.22, -.03, -.24), (.22, .18, .24)); cr.c((0, .20, -.12), (0, .165, .16), .035, .045, k=.05, op='-'); cr.two(lambda q: cr.e((q * .15, .13, .19), (.045, .06, .05), k=.05, op='-')); F.blob(cr, '#9a7551', 'felt', [(lambda p: np.abs(p[:, 1] - .032) - .024, INK)])
                im = Draw(130, 74, '#fffaf0'); im.rect(4, 4, 126, 70, 3, None, TOM, 4); im.text(65, 39, 'PRESS', 42, INK)
                with F.at((-.105, .078, .186), rot(-10, -30, 8)): F.card(.150, .085, im.out(), .003)
        im = Draw(120, 160, '#fbf4e6'); [im.line([(10, 28 + i * 20), (110, 28 + i * 20)], 1.5, '#9fc6cc') for i in range(7)]; im.text(56, 40, 'WHO', 30, INK, ang=5); im.text(66, 72, 'LET YOU', 23, INK, ang=-3); im.text(58, 106, 'DO THIS', 23, TOM, ang=4); im.line([(18, 124), (100, 118)], 4, TOM)
        with F.at((-.245, .215, .365), rot(-14, 16, 9)):
            F.box((0, 0, -.008), (.083, .108, .009), .005, '#3f7f7a', 'plastic')
            with F.at((0, -.002, .001)): F.card(.156, .206, im.out(), .004, bend=.005)
            for i in range(8): F.part(tube([vec(-.065 + i * .0186, .108 + .010 * math.cos(t), .002 + .013 * math.sin(t)) for t in np.linspace(0, 6.28, 17)], .0025, 'tape', None, 8), 'tape', 'metal')
        hand(F, (-.265, .098, .395), rot(0, 20, -20), K_, 1.05, 'fur', curl=.7, side=-1)
        hand(F, (.235, .155, .315), rot(-20, 160, -30), K_, 1.1, 'fur', curl=.72, side=1)
        with F.at((.215, .215, .365), rot(-15, 0, 52)): F.lathe([(0, -.13), (.012, -.13), (.012, -.105)], 'pink', 'rubber', seg=24); F.lathe([(.0125, -.105), (.0135, -.10), (.0135, -.085), (.0125, -.08)], 'tape', 'metal'); F.lathe([(.012, -.08), (.012, .10)], 'mustard', 'plastic', seg=6); F.lathe([(.012, .10), (.0045, .128)], '#e9c893', 'clay', seg=24); F.lathe([(.0045, .128), (0, .140)], INK, 'plastic', seg=24)

def gran(F):
    """Margaret. Uncle Raymond's wife. She brought her own chair."""
    SK, SD, CA = '#a9b277', '#8c9560', '#b98fb5'
    with F.at((0, 0, 0), rot(0, -14, 0)):
        sh = S(.04, lambda p: noise(p, 9, 2) * .004); sh.e((0, .17, -.20), (.455, .46, .26)); plates = np.array([(0, .60), (0, .36), (.20, .47), (-.20, .47), (.37, .30), (-.37, .30), (.22, .22), (-.22, .22), (.43, .08), (-.43, .08), (.12, .66), (-.12, .66), (.33, .55), (-.33, .55)])
        def scute(p): d = np.sort(np.stack([np.hypot(p[:, 0] - x, p[:, 1] - y) for x, y in plates], 1), 1); return d[:, 1] - d[:, 0]
        sh.bump = lambda p: -.016 * np.clip(scute(p) / .05, 0, 1) + noise(p, 9, 2) * .004; F.blob(sh, '#7b5a36', 'horn', [(lambda p: .055 - scute(p), '#9b7444', .02), (lambda p: .10 - scute(p), '#b88f55', .02)])
        r_ = S(.02); r_.t((0, .15, -.10), .435, .040, rot(90, 0, 0), sz=1.02); F.blob(r_, '#c2a068', 'horn')
        arms = [[(.20, .20, .02), (.335, .06, .10), (.17, .075, .30)], [(-.20, .20, .02), (-.335, .06, .10), (-.17, .075, .30)]]; b = torso((.27, .32, .21), (0, .0, .02), arms, (.095, .072)); F.blob(b, 'cream', 'cloth')
        jacket(F, b, CA, [(-.085, .42), (.085, .42), (.012, .06), (.012, -.1), (-.012, -.1), (-.012, .06)], arms=arms, mat='knit', cuff=.015, paint=[(front(lambda x, y: np.abs(np.abs(x) - .012 - np.clip(y - .06, 0, 1) * .27) - .016, 0), '#a37aa0')])
        n = S(.03, lambda p: .0050 * np.cos(p[:, 1] * 115 + noise(p, 9, 3) * 1.5)); n.path([(0, .16, .02), (0, .30, .06), (0, .42, .05), (0, .54, .02)], [.125, .098, .093, .105], .04); F.blob(n, SK, 'skin', [(lambda p: np.cos(p[:, 1] * 115 + noise(p, 9, 3) * 1.5) * -.01 + .006, SD, .008)])
        for i in range(17): a = math.pi * (i / 16) ; F.ball((-.128 * math.cos(a), .268 - .085 * math.sin(a), .085 + .105 * math.sin(a)), .0165, '#fff3df', 'porcelain')
        with F.at((0, .005, .03), rot(4, 0, 5)):
            h = S(.05, lambda p: noise(p, 24, 5) * .0025); h.e((0, .60, 0), (.190, .165, .185)); h.e((0, .53, .075), (.160, .098, .135), k=.06); h.two(lambda q: h.e((q * .115, .535, .085), (.070, .060, .065), k=.04)); h.c((0, .555, .19), (0, .528, .225), .052, .034, k=.04)
            mo = lambda x, y: np.maximum(np.abs(y - .487 - 2.4 * x * x + 20 * x ** 4) - .0045, np.abs(x) - .115); F.blob(h, SK, 'skin', [(absx(ball((.125, .535, .13), (.052, .040, .10))), '#dc8f78', .022), (front(mo, .05), '#4d4a2c', .002), (lambda p: .8 - noise(p, 30, 12), '#bcc48c', .2)])
            F.eyes(.080, .632, .140, .047, SK, (-5, 0), .34, -9, .22, -8, 12, pup=.62, iris='#7a5a2c', ir=.86); specs(F, .086, .628, .192, .062, '#e4572e', .0095, 12, sx=1.18, temple=(.20, .66, .0), alpha=.05)
            for q in (1, -1): b2 = S(.006); b2.c((q * .150, .650, .198), (q * .198, .695, .172), .013, .006); F.blob(b2, '#e4572e', 'plastic')
            for q in (1, -1): F.ball((q * .180, .505, .03), .021, '#fff3df', 'porcelain')
            brows(F, .080, .717, .160, .034, .0075, '#8f7f9a', .008, .012)
            # the perm
            hr = S(.05); hr.e((0, .70, -.035), (.215, .150, .190)); hr.e((0, .60, -.07), (.215, .17, .15)); P, N = spread(hr, lambda p: np.maximum(np.maximum(.725 - .02 * np.cos(p[:, 0] * 30) - p[:, 1], -9), -9) * (p[:, 2] > .02) + (p[:, 2] <= .02) * (.52 - p[:, 1]), .062, 4)
            HA = ['#d9cfe6', '#cdbfe0', '#e3dcec']; g = [S(.012) for _ in HA]; rg = np.random.default_rng(3)
            for i, (p, m) in enumerate(zip(P, N)):
                R = arc((0, 1, 0), unit(m + rg.normal(size=3) * .25)); q = g[i % 3]; tt = np.linspace(0, 11.5, 15); q.path([p + R @ vec((.040 - .0030 * t) * math.cos(t + i), .006 + .0028 * t, (.040 - .0030 * t) * math.sin(t + i)) for t in tt], [.0145, .0165, .015], .004, 0); q.e(p, .034, k=.004)
            for q, c in zip(g, HA): F.blob(q, c, 'felt', cavc=.62)
        # the handbag, held like a shield
        with F.at((0, .075, .425), rot(-8, 0, 2), .96):
            g_ = S(.02); g_.x((0, -.03, 0), (.165, .105, .050), .035, taper=.10); F.blob(g_, '#a6452f', 'wet', [(lambda p: np.abs(np.abs(p[:, 0]) - .135) - .0022, '#e8b48a'), (lambda p: np.abs(p[:, 1] - .045) - .003, '#7e3021')]); F.tube([(-.10, .06, 0), (-.095, .13, 0), (0, .168, 0), (.095, .13, 0), (.10, .06, 0)], .0135, '#8a3726', 'wet', 10)
            for q in (1, -1): F.ball((q * .017, .082, .012), .017, 'mustard', 'brass')
            F.box((0, .068, .004), (.150, .008, .044), .006, 'mustard', 'brass')
        for q in (1, -1): hand(F, (q * .118, .148, .425), rot(20, 0, q * 25), SK, .92, 'skin', curl=.8, n=3, side=-q)

def kid(F):
    """A hedgehog kid. Is not sorry. Is sticky."""
    CR, Q1 = '#f0c9a0', '#6b4a3a'
    with F.at((.03, 0, 0), rot(0, -12, 0)):
        arms = [[(.16, .13, 0), (.27, .0, .05), (.22, -.02, .2)], [(-.16, .13, 0), (-.29, .03, .08), (-.282, .125, .245)]]; b = torso((.215, .25, .185), (0, -.02, -.01), arms, (.075, .058)); F.blob(b, 'mustard', 'cloth', [(lambda p: np.where(np.abs(p[:, 0]) < .19, np.abs((p[:, 1] + 1) % .072 - .036) - .016, .02), '#fbf4e6'), (cuffs(arms, .045), CR), (lambda p: np.maximum(.200 - p[:, 1], np.abs(p[:, 0]) - .15), TOM)])
        with F.at((0, 0, 0), rot(-2, 0, 7)):
            h = S(.05, lambda p: noise(p, 22, 5) * .003); h.e((0, .47, -.01), (.265, .245, .225)); h.two(lambda q: h.e((q * .13, .405, .12), (.095, .080, .085), k=.05)); h.c((0, .440, .19), (0, .430, .275), .070, .036, k=.06)
            mouth = front(lambda x, y: np.maximum(ell2(0, .378, .088, .060)(x, y), y - .372 - 1.5 * x * x), .1)
            F.blob(h, CR, 'skin', [(absx(ball((.155, .415, .17), (.058, .045, .10))), '#ec8d76', .03), (mouth, '#5a1a20', .002), (AND(mouth, front(ell2(0, .318, .050, .032), .1)), '#e4685a', .003), (AND(mouth, front(lambda x, y: np.maximum(np.maximum(.352 + 1.2 * x * x - y, np.abs(x) - .058), .006 - np.abs(x + .022)), .1), NOT(front(lambda x, y: np.maximum(-.022 - x, x - .012), 0))), '#fffaf0', .0015)], wob=.0012)
            n = S(.01); n.e((0, .447, .305), (.036, .029, .026)); F.blob(n, '#33222b', 'wet')
            F.eyes(.105, .520, .165, .072, CR, (-2, 3), .10, -8, .12, 0, 10, pup=.66, iris='#6d3f22', ir=.84, hr=1.15); brows(F, .112, .625, .155, .044, .012, '#5a3c30', .012, .016, l2=.022, y2=.010)
            # quills, three coats
            qs = S(.05); qs.e((0, .49, -.06), (.268, .252, .215)); face_ = lambda p: np.where(p[:, 2] > .02, np.minimum(1.15 - np.hypot(p[:, 0] / .245, (p[:, 1] - .43) / .232), .5), -1); P, N = spread(qs, lambda p: face_(p) + (p[:, 1] < .24) * 9, .034, 7)
            for i, (c0, c1, L) in enumerate((('#5c4034', '#e9cfa4', .150), ('#6f4c3a', '#f3dfba', .125), ('#50362d', '#dcbc8c', .165))):
                g = S(.003); tips = []; rg = np.random.default_rng(i)
                for p_, m in zip(P[i::3], N[i::3]): d = unit(m * [1, 1, .8] + vec(0, .22, -.35) + rg.normal(size=3) * .13); g.c(p_ - m * .02, p_ + d * L * rg.uniform(.85, 1.12), .0215, .0042)
                F.blob(g, c0, 'horn', [(lambda p, L=L: .55 * L + .02 - qs(p), c1, .02)], cavc=.7)
            for q in (1, -1): e = S(.012); e.e((q * .215, .655, .035), (.058, .058, .024), rot(-10, q * 25, 0)); e.e((q * .218, .652, .060), (.036, .036, .018), rot(-10, q * 25, 0), op='-', k=.012); F.blob(e, CR, 'skin', [(ball((q * .218, .652, .055), .036), '#e79a86', .01)])
        # the lolly
        with F.at((-.330, .400, .300), rot(0, 14, 10)):
            d = S(.01); d.f(lambda p: np.hypot(np.maximum(np.hypot(p[:, 0], p[:, 1]) - .105, 0), p[:, 2]) - .034 + .004 * np.cos(np.arctan2(p[:, 1], p[:, 0]) + np.hypot(p[:, 0], p[:, 1]) * 95), (-.15, -.15, -.05), (.15, .15, .05)); sp = lambda p: np.cos(np.arctan2(p[:, 1], p[:, 0]) + np.hypot(p[:, 0], p[:, 1]) * 95) * .012
            F.blob(d, '#fff0dc', 'wet', [(sp, TOM, .002)]); F.tube([(0, -.13, 0), (0, -.40, -.01)], .0115, '#fbf4e6', 'paper', 2)
        hand(F, (-.290, .165, .290), rot(0, 8, -12), CR, 1.0, 'skin', curl=.85, side=-1); hand(F, (.21, .01, .24), rot(-10, 170, 20), CR, 1.0, 'skin', curl=.6)
    return dict(look=(.005, .485, 0), zoom=.95)

def lawyer(F):
    """Represents the ocean. The ocean is not happy."""
    R_, RD, RL = '#cf4527', '#9c2f1f', '#e8754a'
    with F.at((-.005, 0, 0), rot(0, -13, 0)):
        arms = [[(.20, .17, 0), (.36, .06, .04), (.400, .205, .10)], [(-.20, .17, 0), (-.34, .06, .06), (-.30, .10, .24)]]; b = torso((.27, .32, .21), (0, -.01, -.02), arms, (.090, .066)); F.blob(b, 'white', 'cloth')
        jacket(F, b, '#3b3650', [(-.095, .42), (.095, .42), (.012, .05), (.012, -.1), (-.012, -.1), (-.012, .05)], [(.014, .05), (.09, .285), (.180, .245), (.145, .195), (.172, .170)], '#292539', arms, cuff=.012)
        tie(F, b, '#2f7f7a', '#9fe0c4', .285, .03, .040, off=.014)
        for q in (1, -1): a = S(.01); f = poly2([(.0, .300), (.075, .345), (.105, .285), (.045, .235)], .004); a.f(shell(b.core, .026, .007, lambda p, q=q: np.maximum(f(q * p[:, 0], p[:, 1]), -p[:, 2]), .008), (-.2, .2, 0), (.2, .4, .4)); F.blob(a, '#fffaf0', 'cloth')
        im = Draw(100, 40, '#f0b13c'); im.text(50, 21, 'OCEAN', 25, INK)
        with F.at(on(b.core, -.150, .135, off=.032), rot(-26, -32, 3)): F.card(.090, .034, im.out(), .005, 'plastic')
        with F.at((0, .0, .01), rot(4, 0, -4)):
            h = S(.045, lambda p: noise(p, 24, 5) * .003 - .009 * np.exp(-((p[:, 1] - .470 - .9 * p[:, 0] ** 2) / .012) ** 2)); h.e((0, .56, -.02), (.172, .215, .165)); h.e((0, .43, .02), (.165, .105, .140), k=.05); h.c((0, .64, .09), (0, .715, .235), .058, .008, k=.05); h.two(lambda q: h.c((q * .090, .66, .06), (q * .128, .745, .095), .050, .040, k=.03)); h.two(lambda q: h.c((q * .105, .60, .115), (q * .128, .618, .172), .024, .004, k=.015))
            F.blob(h, R_, 'skin', [(lambda p: p[:, 1] - .455, RL, .05), (lambda p: noise(p, 42, 9) * .02 + .0165, RD, .006), (front(lambda x, y: np.maximum(np.abs(y - .452 + 1.9 * x * x) - .0052, np.abs(x) - .092), .05), '#5e1a12', .002)], rough=.36)
            # moustache of feelers, combed
            for q in (1, -1):
                for y0, y1, r, L in ((.508, .488, .027, .150), (.490, .452, .020, .118)): m = S(.006); m.path([on(h, q * .018, y0) - (0, 0, .004), on(h, q * L * .55, y0 + .012) + (0, 0, .010), vec(q * L, y1, .150), vec(q * (L + .042), y1 + .024, .118)], [r * .75, r, r * .75, r * .22], .006); F.blob(m, RD if L > .13 else R_, 'skin', rough=.4)
            for q in (1, -1): F.tube([(q * .050, .560, .150), (q * .150, .590, .235), (q * .285, .72, .17), (q * .385, .895, .02), (q * .400, .985, -.04)], [.017, .0115, .0085, .0055, .0025], RD, 'horn', 10, 10)
            F.eyes(.142, .782, .110, .064, R_, (-5, -5), .47, 10, .24, 4, 6, iris='#d9a23a', ir=.82, pup=.50, rim=RD); brows(F, .146, .868, .125, .052, .015, '#e9e4da', -.016, .008, bump=.006)
            # the wig
            w = S(.03); w.e((0, .785, -.070), (.182, .140, .150)); w.two(lambda q: w.e((q * .160, .62, -.06), (.055, .16, .100), k=.05)); w.e((0, .60, -.13), (.19, .22, .08), k=.05); w.bump = lambda p: .0055 * np.cos(np.arctan2(p[:, 0], .14) * 46 * 0 + p[:, 2] * 120) * (p[:, 1] > .7) + noise(p, 40, 4) * .002; F.blob(w, '#efe9dc', 'felt', [(lambda p: np.abs(p[:, 0]) - .0035 + (p[:, 1] < .78) * 1., '#cfc5b2')])
            for q in (1, -1):
                for i in range(4):
                    y = .715 - i * .078; x = .205 + .010 * i; c = vec(q * x, y, -.005); g = S(.004); g.c(c - (0, 0, .062), c + (0, 0, .062), .036); g.bump = lambda p, c=c, q=q: .0035 * np.cos(3 * 0 + np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]) * 260 - q * np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0])); F.blob(g, '#f4efe4', 'felt', h=.8)
        # claws: one objecting, one holding the paperwork
        def claw(T, R, k):
            with F.at(T, R, k):
                sp = lambda p: noise(p, 40, 9) * .02 + .0165; c = S(.03, lambda p: noise(p, 22, 7) * .004); c.c((0, -.12, 0), (0, -.050, 0), .034, .044); c.e((-.004, .035, 0), (.092, .100, .058), k=.03); c.path([(-.050, .085, 0), (-.088, .170, .004), (-.070, .245, .008), (-.030, .295, .012)], [.056, .047, .032, .008], .03)
                for i in range(3): c.e((-.050 - .006 * i, .150 + .034 * i, .006), .013, k=.008)
                F.blob(c, R_, 'skin', [(sp, RD, .006), (lambda p: p[:, 1] + .075, RL, .02), (lambda p: .235 - p[:, 1], '#7c2418', .03)], rough=.36)
                d = S(.02); d.path([(.046, .080, .0), (.100, .140, .004), (.108, .205, .008), (.070, .268, .012)], [.040, .037, .026, .007], .02); [d.e((.066 + .012 * i, .128 + .034 * i, .006), .012, k=.008) for i in range(3)]; F.blob(d, RL, 'skin', [(lambda p: .215 - p[:, 1], '#7c2418', .03)], rough=.36)
        claw((.405, .345, .130), rot(4, -14, -12), 1.12); claw((-.285, .185, .345), rot(0, 20, 14), .98)
        im = Draw(150, 190, '#fbf4e6'); im.text(75, 34, 'OCEAN', 30, INK); im.text(75, 60, 'v.', 18, INK); im.text(75, 88, 'YOU', 34, TOM); [im.line([(18, 118 + 16 * i), (132 - 18 * (i % 2), 118 + 16 * i)], 5, '#b9ada4') for i in range(4)]
        with F.at((-.330, .405, .335), rot(-8, 16, 9)):
            for i in range(3): 
                with F.at((.006 * i, -.004 * i, -.006 * i), rot(0, 0, -2 * i)): F.card(.170, .220, im.out() if i == 0 else None, .003, bend=.006, c='#fbf4e6')
    return dict(look=(.005, .500, 0), zoom=.865)

def courier(F):
    """Express delivery. Left the depot in spring."""
    SK, SD, SH = '#e6b27c', '#c98d5c', '#3f8f86'
    with F.at((.01, 0, 0), rot(0, -10, 0)):
        # the shell, one long roll of clay
        with F.at((.165, .270, -.10), rot(-6, 14, 4)):
            def roll(t): a = -1.9 + t * 2 * math.pi * 2.9; r = .218 * np.exp(-1.9375 * t); return np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), .150 * t ** .8], 1), [[0, 0, .155]]]), np.append(r * .47, .037)
            C_, rt = roll(np.linspace(0, 1, 320))
            g = S(.006, lambda p: noise(p, 14, 4) * .003); g.path(C_, list(rt), .006, 0); g.e((0, 0, -.02), (.16, .16, .09), k=.01)
            from scipy.spatial import cKDTree; Cf, rf = roll(np.linspace(0, 1, 9000)); ti = np.linspace(0, 150, 9001); K = [(o, cKDTree(Cf[o:o + 1500])) for o in range(0, 9001, 1500)]
            def along(p):  # the turn whose surface this is, not merely the nearest centre line
                q = [(k.query(p), o) for o, k in K]; i = np.stack([a[1] + o for a, o in q]); i = np.take_along_axis(i, (np.stack([a[0] for a, _ in q]) - rf[i]).argmin(0)[None], 0)[0]; return i, p - Cf[i]
            def stripe(p): i, d = along(p); o = unit(Cf[i] * [1, 1, 0]); return np.abs((d * o).sum(1) / rf[i] - .15) * .05 - .013
            def growth(p): i, d = along(p); return .012 * (np.cos(ti[i] * .55 + 1.2 * np.abs(d[:, 2]) / rf[i]) + .35)
            F.blob(g, SH, 'horn', [(growth, '#54a79a', .008), (stripe, '#f3e3bd', .0025)], rough=.28, cavc=.42)
        # the parcel, strapped on
        with F.at((.165, .655, -.09), rot(4, -16, -6)):
            F.box((0, 0, 0), (.165, .110, .125), .014, 'cardboard', 'paper'); F.box((0, 0, 0), (.028, .1118, .1268), .010, '#e2cfa6', 'plastic', rough=.25)
            im = Draw(130, 90, '#fbf4e6'); im.text(65, 21, 'FRAGILE', 26, TOM); im.text(65, 46, 'ish', 20, INK, ang=4); im.line([(16, 66), (78, 66)], 5, '#b9ada4'); im.line([(16, 77), (58, 77)], 5, '#b9ada4'); [im.line([(90 + 5 * i, 62), (90 + 5 * i, 80)], 1.5 + (i % 3), INK) for i in range(6)]
            with F.at((-.092, -.012, .1265), rot(0, 0, -4)): F.card(.125, .088, im.out(), .002)
            im = Draw(60, 60); im.line([(20, 50), (20, 14)], 5, TOM); im.line([(10, 25), (20, 12), (30, 25)], 5, TOM, 0); im.line([(42, 50), (42, 14)], 5, TOM); im.line([(32, 25), (42, 12), (52, 25)], 5, TOM, 0)
            with F.at((.095, .03, .1265)): F.card(.080, .080, im.out(), .0004, c='cardboard')
        for x0, x1 in ((.070, .000), (.262, .345)): F.tube([(x0, .545, .055), (x0 + (x1 - x0) * .35, .50, .085), (x0 + (x1 - x0) * .85, .36, .125), (x1, .22, .125), (x1 - .02, .06, .08)], .0135, TOM, 'cloth', 12, 12, flat=.4, up=(1, 0, 0))
        # the snail
        b = S(.05, lambda p: noise(p, 26, 5) * .004); b.path([(.34, -.02, -.02), (.10, .0, .06), (-.10, .08, .12), (-.165, .26, .13), (-.165, .44, .12)], [.10, .15, .155, .140, .135], .05); b.e((-.165, .47, .13), (.165, .150, .140), k=.06); b.e((-.165, .405, .16), (.150, .095, .130), k=.05)
        mo = lambda x, y: np.maximum(np.abs(y - .395 - 1.7 * (x + .165) ** 2) - .0045, np.abs(x + .165) - .098)
        F.blob(b, SK, 'skin', [(front(lambda x, y: noise(np.stack([x, y, y * 0], 1), 38, 9) * .02 + .0155, -1), SD, .006), (OR(ball((-.275, .435, .235), (.040, .030, .08)), ball((-.055, .435, .235), (.040, .030, .08))), '#e4835f', .02), (front(mo, .1), '#7a4a34', .002)], rough=.33)
        # stalks
        for q, y, l in ((1, .775, .50), (-1, .745, .64)):
            e = vec(-.165 + q * .105, y, .155); a = S(.012); a.path([(-.165 + q * .060, .555, .13), (-.165 + q * .085, .66, .135), e - (0, .03, .01)], [.046, .033, .036], .01); F.blob(a, SK, 'skin', rough=.33); F.eye(e, .070, (-3, -9), pup=.52, iris='#8a5a2c', ir=.80)
            F.lids(e, .070, SK, l, 0, .24, 0, th=.10, mat='skin', rim=SD)
        for q in (1, -1): a = S(.01); a.path([(-.165 + q * .070, .375, .255), (-.165 + q * .110, .350, .300), (-.165 + q * .125, .372, .325)], [.022, .017, .016]); F.blob(a, SK, 'skin', rough=.33)
        with F.at((-.165, .585, .095), rot(-9, 4, 5), .92):  # cap
            c = S(.02); c.f(lambda p: smax(np.linalg.norm(p / [1, .82, 1.0], axis=1) - .160, -.005 - p[:, 1], .012), (-.18, -.03, -.18), (.18, .16, .18)); F.blob(c, 'tomato', 'cloth', [(lambda p: np.abs(p[:, 1] - .016) - .014, '#c2401f'), (lambda p: np.minimum(np.abs(p[:, 0]), np.abs(np.abs(p[:, 0]) - .095 + .3 * np.clip(p[:, 1] - .05, 0, 1))) - .0022, '#b83c1c')]); F.ball((0, .128, 0), .014, 'tomato', 'cloth')
            v = S(.01); v.f(lambda p: smax(np.abs(p[:, 1] + .010 + 1.1 * p[:, 0] ** 2 + .22 * (p[:, 2] - .13)) - .008, smax(np.hypot(p[:, 0], (p[:, 2] - .10) * 1.05) - .145, .115 - p[:, 2], .01), .01), (-.17, -.08, .08), (.17, .05, .27)); F.blob(v, '#c2401f', 'cloth')
            im = Draw(80, 60, '#fbf4e6'); im.line([(18, 30), (58, 30)], 8, TOM); im.poly([(46, 14), (70, 30), (46, 46)], TOM)
            with F.at((0, .068, .134), rot(-28, 0, 0)): F.card(.070, .052, im.out(), .006, 'plastic')
    return dict(look=(.0, .465, 0), zoom=.98)

def captain(F):
    """Captain of a ferry that has not moved since 1998. Steady as she goes."""
    W, GR, NV = '#f5f1e8', '#a9b3b8', '#2b3d57'
    with F.at((-.01, 0, 0), rot(0, -16, 0)):
        arms = [[(.23, .17, 0), (.37, .0, .02), (.36, -.26, .04)], [(-.23, .17, 0), (-.37, .0, .02), (-.36, -.26, .04)]]; b = torso((.32, .34, .23), arms=arms); F.blob(b, NV, 'cloth')
        r = S(.012); r.t((0, .300, .005), .140, .050, rot(6, 0, 0)); r.t((0, .345, .010), .130, .045, rot(6, 0, 0)); r.bump = lambda p: .0055 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 42); r.e((0, .20, .08), (.14, .14, .13)); F.blob(r, '#efe2c4', 'felt')
        jacket(F, b, NV, [(-.145, .42), (.145, .42), (.075, .10), (.060, -.1), (.045, -.1), (.050, .10)], arms=arms, cuff=-.02, off=.018, paint=())
        for q, L in ((1, [(.065, .10), (.115, .325), (.225, .285), (.200, .205), (.165, .125)]), (-1, [(-.030, .04), (-.120, .325), (-.225, .285), (-.205, .205), (-.150, .100)])): a = S(.01); f = poly2(L, .006); a.f(shell(b.core, .040, .010, front(f, 0), .010), (-.3, 0, 0), (.3, .4, .4)); F.blob(a, '#22314a', 'cloth')
        for x, y in ((.115, .060), (-.075, .045)): F.lathe([(0, 0), (.024, 0), (.026, .006), (.022, .013), (.016, .010), (.010, .014), (0, .016)], 'mustard', 'brass', rot(82, 0, 0), on(b.core, x, y, off=.030), n=3)
        for q in (1, -1):
            with F.at((q * .290, .285, .0), rot(6, 0, -q * 27)):
                F.box((0, 0, 0), (.080, .013, .060), .012, 'mustard', 'cloth'); g = S(.004); [g.c((q * .080, .0, z), (q * .096, -.050 - .006 * (i % 2), z * 1.08), .0085, .0075) for i, z in enumerate(np.linspace(-.055, .055, 9))]; F.blob(g, '#e2a02c', 'cloth', h=.8)
        with F.at((0, .015, .015), rot(4, -19, 6)):
            h = S(.05, lambda p: noise(p, 24, 5) * .003); h.e((0, .585, -.01), (.200, .185, .195)); h.e((0, .50, .015), (.190, .120, .180), k=.06); F.blob(h, W, 'fur')
            # feather beard and sideburns
            be = S(.05); be.e((0, .470, .03), (.180, .125, .170)); F.blob(S(.05).e((0, .455, .045), (.150, .110, .150)), '#dcd8cf', 'fur'); plumage(F, be, lambda p: np.maximum(np.maximum(p[:, 1] - .470, .30 - p[:, 1]), np.maximum(np.abs(p[:, 0]) - .165, -.02 - p[:, 2])), .036, (.021, .050, .010), lambda p: p * [.9, 0, .5] + vec(0, -1.0, 0) + np.stack([p[:, 0] * 1.5, p[:, 0] * 0, p[:, 0] * 0], 1), '#e9e6df', 24, bump=1.2)
            up = S(.018); up.path([(0, .575, .13), (0, .566, .27), (0, .556, .40), (0, .538, .475), (0, .512, .492)], [.058, .036, .029, .020, .006], .02, flat=((1, 0, 0), 1.12)); lo = S(.015); lo.path([(0, .528, .13), (0, .512, .26), (0, .502, .37), (0, .512, .445)], [.044, .026, .024, .008], .02, flat=((1, 0, 0), 1.12)); F.blob(up, '#efb23a', 'horn', [(absx(lambda p: np.hypot((p[:, 2] - .285) * .55, (p[:, 1] - .578) * 1.6) - .0085 + (p[:, 0] < .012) * 1.), '#9c6616', .002)]); F.blob(lo, '#d9942a', 'horn', [(ball((0, .488, .385), (.06, .036, .040)), '#d23c20', .003)])
            F.eyes(.094, .642, .135, .054, '#dcd8d0', (-6, 0), .42, -3, .34, -6, 14, up2=.74, iris='#e9b93c', ir=.82, pup=.42, rim='#a8a196'); 
            brows(F, .098, .718, .162, .060, .022, '#cfd3d2', .006, .012, bump=.009, l2=-.010, y2=-.020)
            # pipe and honest clay smoke
            F.tube([(-.026, .520, .300), (-.085, .500, .345), (-.130, .470, .385)], [.0095, .0110, .014], INK, 'plastic', 8)
            with F.at((-.158, .490, .395), rot(0, 0, 8), 1.12): p = S(.012); p.c((0, -.030, 0), (0, .028, 0), .036, .042); p.c((0, .045, 0), (0, .10, 0), .029, .032, k=.008, op='-'); p.f(lambda q: q[:, 1] - .056, (-.1, -.1, -.1), (.1, .1, .1), k=.008, op='&'); F.blob(p, '#7a4326', 'wet'); F.ball((0, .034, 0), (.028, .010, .028), '#ff8a3c', 'glow', glow=2.0)
            puffs(F, ((-.172, .600, .390, .026), (-.205, .668, .375, .035), (-.190, .752, .360, .044), (-.262, .815, .330, .036)))
            with F.at((.012, .765, -.01), rot(-9, 0, -8), 1.05):  # captain's cap
                t = S(.03, lambda p: noise(p, 16, 5) * .005); t.f(lambda p: smax(np.hypot(p[:, 0], p[:, 2]) - .200 - .10 * np.clip(p[:, 1], 0, .08) / .08 * 1.0 + 1.3 * np.clip(p[:, 1] - .07, 0, 1), np.abs(p[:, 1] - .055 - .14 * p[:, 2]) - .070, .035), (-.33, -.05, -.33), (.33, .17, .33)); F.blob(t, '#f7f1e2', 'cloth', [(lambda p: p[:, 1] - .008 - .14 * p[:, 2] * .3, '#d8cfbb', .02)])
                F.lathe([(.196, -.045), (.206, -.040), (.207, .028), (.198, .034)], '#22314a', 'cloth'); F.lathe([(.2065, -.036), (.2105, -.033), (.2105, -.022), (.2065, -.019)], 'mustard', 'brass')
                v = S(.01); v.f(lambda p: smax(np.abs(p[:, 1] + .040 + 1.0 * p[:, 0] ** 2 + .42 * (p[:, 2] - .19)) - .008, smax(np.hypot(p[:, 0], (p[:, 2] - .10)) - .185, .185 - np.hypot(p[:, 0], p[:, 2]), .01), .01), (-.21, -.15, .06), (.21, .03, .30)); F.blob(v, INK, 'wet')
                with F.at((0, .008, .212), rot(-4, 0, 0)):  # anchor
                    a = S(.005); a.c((0, -.030, 0), (0, .030, 0), .0075); a.t((0, .040, 0), .010, .005, rot(90)); a.c((-.020, .018, 0), (.020, .018, 0), .006); a.path([(-.032, -.008, 0), (-.022, -.030, 0), (0, -.038, 0), (.022, -.030, 0), (.032, -.008, 0)], [.004, .0075, .0085, .0075, .004]); F.blob(a, 'mustard', 'brass', h=.55)
    return dict(look=(-.04, .515, 0), zoom=.92)

def prof(F):
    """The professor. Owl. Knows everything except where the glasses are."""
    BR, DK, LT = '#94694a', '#6d4a36', '#ecdcbd'
    with F.at((-.01, 0, 0), rot(0, -13, 0)):
        arms = [[(.23, .16, 0), (.375, .02, .05), (.31, .0, .25)], [(-.23, .16, 0), (-.385, .06, .05), (-.345, .235, .20)]]; b = torso((.31, .33, .24), arms=arms); F.blob(b, '#f3ead6', 'cloth')
        tw = [(lambda p: np.minimum(np.abs((p[:, 0] + 3) % .066 - .033), np.abs((p[:, 1] + 3) % .066 - .033)) - .0022, '#8fae95'), (lambda p: .010 + noise(p, 26, 11) * .012 + np.maximum(np.linalg.norm((p - vec(.12, .17, .2)) / [1, 1.3, 1], axis=1) - .075, 0), '#eef0ea', .010), (lambda p: .008 + noise(p, 30, 12) * .012 + np.maximum(np.linalg.norm(p - vec(-.36, .16, .15), axis=1) - .06, 0), '#eef0ea', .010)]
        jacket(F, b, '#5f7f6c', [(-.110, .42), (.110, .42), (.012, .02), (-.012, .02)], [(.014, .03), (.105, .29), (.195, .245), (.155, .190), (.185, .165)], '#4c6858', arms, mat='tweed', cuff=.015, paint=tw)
        with F.at((0, .0, .0), rot(3, 0, -5)):
            h = S(.06, lambda p: noise(p, 24, 5) * .003); h.e((0, .56, -.03), (.265, .225, .215)); h.e((0, .45, -.01), (.245, .15, .205), k=.09); F.blob(h, BR, 'fur', [(lambda p: noise(p, 32, 9) * .02 + .0125, DK, .012)])
            for q in (1, -1):  # ear tufts, three feathers each
                t = S(.012); t.path([(q * .125, .700, .05), (q * .215, .800, .04), (q * .285, .905, .0)], [.056, .046, .008], .012, flat=((0, .3, 1), 1.7)); t.path([(q * .165, .690, .03), (q * .255, .765, .01), (q * .340, .820, -.03)], [.044, .036, .006], .010, flat=((0, .3, 1), 1.7)); t.path([(q * .090, .725, .07), (q * .150, .800, .07), (q * .185, .875, .05)], [.040, .032, .005], .010, flat=((0, .3, 1), 1.7)); F.blob(t, DK, 'fur', [(ball((q * .30, .87, 0), (.09, .09, .09)), '#a87a55', .05)])
            be = S(.05); be.e((0, .445, .0), (.235, .125, .205)); plumage(F, be, lambda p: np.maximum(np.maximum(p[:, 1] - .475, .335 - p[:, 1]), -.02 - p[:, 2]), .058, (.034, .052, .011), lambda p: vec(0, -1, 0) + np.stack([p[:, 0] * 1.2, p[:, 0] * 0, p[:, 0] * 0], 1), '#a97c58', 20, paint=[(lambda p: noise(p, 32, 9) * .02 + .012, '#c79a70', .012)])
            # facial discs: two rings of feathers
            for q in (1, -1):
                d = S(.012); 
                for ring, (R0, L, W_, n_) in enumerate(((.125, .040, .022, 22), (.098, .034, .019, 18))):
                    for i in range(n_): a = 2 * math.pi * (i + .5 * ring) / n_; u = vec(math.cos(a), math.sin(a), 0); p = vec(q * .110, .585, .165 + .016 * ring) + u * R0 * vec(1, 1.04, 0) + vec(0, 0, -.30 * max(0, q * u[0] * R0 + .02)); d.e(p, (W_, L, .012), np.stack([np.cross(u, [0, 0, 1]), u, [0, 0, 1.]], 1) @ rot(-18, 0, 0), k=.004)
                d.e((q * .110, .585, .150), (.115, .118, .040), k=.02); F.blob(d, LT, 'fur', [(lambda p, q=q: .112 - np.hypot(p[:, 0] - q * .110, (p[:, 1] - .585)), '#cda77b', .02), (lambda p, q=q: np.hypot(p[:, 0] - q * .110, (p[:, 1] - .585)) - .092, '#b98a63', .012)])
            F.eyes(.108, .588, .158, .078, '#a67a58', (4, 3), .16, -6, .14, 0, 7, iris='#f0a92c', ir=.86, pup=.54, up2=.27, rim=DK)
            brows(F, .122, .705, .185, .080, .022, '#f4efe4', -.010, .022, bump=.010, l2=.020, y2=.010, dz=.05)
            k_ = S(.012); k_.path([(0, .565, .190), (0, .520, .275), (0, .438, .268)], [.044, .038, .006], .01); F.blob(k_, '#e8a93a', 'horn', [(lambda p: np.abs(p[:, 1] - .500 + .8 * np.abs(p[:, 0])) - .0025 + (np.abs(p[:, 0]) < .012) * 0, '#b97722')])
            specs(F, .104, .545, .250, .072, 'mustard', .0075, 10, sx=1.08, mat='brass', temple=(.245, .60, -.02), alpha=.04)
        for q in (1, -1): a = S(.012, lambda p: noise(p, 40, 4) * .003); a.path([(q * .012, .285, .235), (q * .070, .300, .235), (q * .118, .300, .215)], [.016, .036, .046], .01, flat=((0, 0, 1), 1.9)); F.blob(a, 'tomato', 'cloth', [(lambda p: np.hypot((p[:, 0] + 3) % .036 - .018, (p[:, 1] + 3) % .036 - .018) - .0065, '#fff0c8')], h=.7)
        F.blob(S(.01).e((0, .285, .250), (.022, .026, .018)), '#c9431f', 'cloth')
        # chalk held up, mid-lecture
        w = S(.012); T = vec(-.335, .315, .235)
        hand(F, T, rot(-6, 24, -8), BR, 1.25, 'fur', curl=.55, side=1, paint=[(lambda p: .008 + noise(p, 40, 12) * .012 - np.clip(p[:, 1], 0, .05) * .1, '#f2f1ea', .008)])
        with F.at(T + (.045, .085, .070), rot(10, 0, -32)): F.lathe([(0, -.05), (.014, -.05), (.0165, -.045), (.0165, .070), (.012, .078), (0, .079)], '#fbfaf4', 'clay', seg=28)
        rg = np.random.default_rng(4)
        for i in range(11): F.ball(T + vec(*(rg.normal(size=3) * [.055, .045, .03])) + (.075, .165, .05), rg.uniform(.0035, .0085), '#fbfaf4', 'clay')
        with F.at((.135, .085, .365), rot(-20, -6, -10)):  # a book, very read
            F.box((0, 0, 0), (.125, .092, .024), .008, '#8c3b30', 'cloth'); F.box((.006, 0, .0), (.122, .086, .018), .004, '#f0e4c8', 'paper'); im = Draw(150, 110, '#8c3b30'); im.rect(8, 8, 142, 102, 6, None, '#e2b45c', 3); im.text(75, 42, 'WHY', 36, '#f0cf86'); im.text(75, 76, 'vol. 9', 22, '#f0cf86')
            with F.at((0, 0, .0235)): F.card(.232, .168, im.out(), .001, 'cloth', c='#8c3b30')
        hand(F, (.268, .055, .395), rot(-20, 200, 78), BR, 1.05, 'fur', curl=.6, side=1)
    return dict(look=(-.01, .495, 0), zoom=.97)

# ================================================================ parts the machines share
def hose(F, pts, r=.017, c=INK, mitt=None, R=None, k=.85, plate=True, **kw):
    """Bendy cable arm from a steel socket, with a rubber mitten if wanted."""
    p = catmull(pts, 22); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); q = np.linspace(0, d[-1], int(d[-1] / .0032)); p = np.stack([np.interp(q, d, p[:, i]) for i in range(3)], 1); rr = r * (1 + .10 * np.cos(q * 480))
    F.part(tube(p, rr, c, None, 18), c, 'rubber')
    if plate: u = unit(p[6] - p[0]); F.lathe([(0, -.012), (r * 1.9, -.012), (r * 2.0, -.006), (r * 1.9, .006), (r * 1.3, .010), (r * 1.2, .020), (0, .020)], 'tape', 'metal', arc((0, 1, 0), u), p[0], 40)
    if mitt: F.lathe([(r * .9, -.016), (r * 1.7, -.014), (r * 1.8, 0), (r * 1.6, .014), (0, .016)], 'tape', 'metal', arc((0, 1, 0), unit(p[-1] - p[-8])), p[-1], 40); hand(F, p[-1] + np.asarray(R) @ vec(0, .035 * k, 0), R, mitt, k, 'rubber', **kw)
def boxy(F, c, h, r, colr, mat='enamel', taper=0, wob=.0022, paint=(), R=None, **k):
    """A casing with hand-made edges: never quite straight."""
    b = S(.01, lambda p: noise(p, 7, 3) * wob); b.x(c, h, r, R, taper=taper); F.blob(b, colr, mat, paint, **k); return b
def screw(F, T, R=None, r=.014, a=30):
    with F.at(T, R): F.lathe([(0, 0), (r, 0), (r * .95, r * .35), (r * .5, r * .55), (0, r * .6)], 'tape', 'metal', rot(90), seg=28); F.box((0, 0, r * .56), (r * .75, r * .13, r * .08), .001, INK, 'rubber', rot(0, 0, a))
def tape(F, T, R, w, h, c='tape', seed=1):
    """Torn strip of tape, facing +Z of its frame."""
    r = np.random.default_rng(seed); n = 9; y = np.linspace(-h / 2, h / 2, n); P = [(w / 2 + r.uniform(-.0022, .0022), v) for v in y] + [(-w / 2 + r.uniform(-.0022, .0022), v) for v in y[::-1]]; f = poly2(P)
    with F.at(T, R): b = S(.003); b.f(lambda p: smax(f(p[:, 0], p[:, 1]), np.abs(p[:, 2] - .0003 * np.sin(p[:, 0] * 60)) - .0022, .002), (-w / 2 - .01, -h / 2 - .01, -.006), (w / 2 + .01, h / 2 + .01, .006)); F.blob(b, c, 'plastic', h=.6, rough=.4, cav=.01)
def led(F, T, c, r=.012, glow=3.0): F.ball(T, r, c, 'glow', glow=glow); F.lathe([(r * 1.0, -.004), (r * 1.45, -.004), (r * 1.45, .003), (r * 1.1, .006)], INK, 'rubber', rot(90), T, 32)
def bezel(F, w, h, r, c=INK, t=.020, d=.016, mat='rubber'):
    b = S(.006); b.x((0, 0, -.004), (w / 2 + t, h / 2 + t, d), d * .7); b.f(lambda p: np.maximum(np.linalg.norm(np.maximum(np.abs(p[:, :2]) - [w / 2 - r, h / 2 - r], 0), axis=1) - r - .002, -.0 - p[:, 2]), (-w, -h, -.01), (w, h, .1), .006, '-'); b.f(lambda p: np.linalg.norm(np.maximum(np.abs(p[:, :2]) - [w / 2 - r, h / 2 - r], 0), axis=1) - r - t, (-w, -h, -.1), (w, h, .1), .006, '&'); F.blob(b, c, mat, h=.8, cav=.01)
def panel(F, T, R, w, h, img, r=.04, bulge=.018, c=INK, glow=1.3, t=.020, d=.016, mat='rubber'):
    with F.at(T, R):
        k = S(.004); k.f(lambda p: smax(np.linalg.norm(np.maximum(np.abs(p[:, :2]) - [w / 2 - r, h / 2 - r], 0), axis=1) - r - t * .5, np.abs(p[:, 2] + d * .3) - d * .25, .004), (-w / 2 - t, -h / 2 - t, -d), (w / 2 + t, h / 2 + t, d)); F.blob(k, '#0c1a1d', 'rubber', h=1.4); bezel(F, w, h, r, c, t, d, mat); F.screen(w + .006, h + .006, img, bulge, r, glow)
def eyes2(d, x, y, dx, w, h, c, look=(0, 0), r=None):
    for q in (-1, 1): d.rect(x + q * dx - w / 2 + look[0], y - h / 2 + look[1], x + q * dx + w / 2 + look[0], y + h / 2 + look[1], min(w, h) / 2 if r is None else r, c)
MACHINE = dict(cam=(0, 1.35, 5.1), look=(0, .5, 0))

# ================================================================ nine rivals
def daveai(F):
    """DaveAI. Runs on Dave's old laptop. Runs is a strong word."""
    BE, B2, DK = '#d9c7a4', '#bfab87', '#5a4a4c'
    def f(d, c):
        d.ell(96, 88, 17, 25, c); d.ell(200, 86, 17, 25, c); d.ell(101, 94, 8, 11, '#0c2226'); d.ell(205, 92, 8, 11, '#0c2226'); d.line([(70, 52), (92, 40), (114, 38)], 10, c); d.line([(180, 36), (204, 38), (226, 50)], 10, c)
        d.line([(112, 150), (128, 141), (146, 150), (164, 141), (184, 151)], 10, c); d.rect(252, 16, 284, 32, 4, None, TOM, 3); d.rect(256, 20, 262, 28, 1, TOM); d.rect(284, 21, 288, 27, 1, TOM); d.poly([(238, 84), (247, 104), (229, 104)], '#7fe3ee'); d.ell(238, 107, 10, 10, '#7fe3ee')
    with F.at((0, .005, 0), rot(0, -20, 0)):
        with F.at((0, .165, .06)):
            b = S(.012, lambda p: noise(p, 7, 3) * .0022); b.x((0, 0, 0), (.365, .046, .265), .026); b.x((0, .050, -.045), (.325, .010, .135), .008, k=.006, op='-'); F.blob(b, BE, 'plastic', [(lambda p: np.abs(p[:, 1] + .008) - .003, B2), (AND(ball((.30, .04, .23), (.10, .06, .07)), lambda p: .008 - noise(p, 40, 8) * .02), '#b59a72', .01)])
            rg = np.random.default_rng(8)
            for j in range(4):
                for i in range(12):
                    if (i, j) == (7, 2): continue
                    if j == 3 and 3 <= i <= 7:
                        if i == 5: F.box((-.300 + i * .0545, .050, .053), (.128, .014, .024), .008, '#efe3c8')
                        continue
                    c = TOM if (i, j) == (0, 0) else MUST if (i, j) == (11, 1) else '#efe3c8'; F.box((-.300 + i * .0545, .050 + rg.uniform(-.003, .003), -.150 + j * .0675), (.0235, .014, .028), .008, c, R=rot(rg.uniform(-4, 4), 0, rg.uniform(-3, 3)))
            F.box((0, .046, .165), (.105, .004, .060), .004, B2, 'plastic'); F.lathe([(.043, 0), (.050, 0), (.050, .0022), (.043, .0022)], '#8a5a3a', 'wet', T=(-.235, .0462, .170), seg=48)  # last year's coffee
            for i, (x, z, r) in enumerate(((.18, .17, .010), (.215, .19, .007), (.16, .20, .006), (.24, .15, .005))): F.ball((x, .05, z), r, '#d9a05a', 'clay')
            for q in (1, -1): F.box((q * .25, .052, -.215), (.045, .030, .030), .022, DK, 'plastic')
        with F.at((0, .235, -.155), rot(-13, 0, 0)):
            boxy(F, (0, .30, 0), (.372, .295, .032), .028, BE, 'plastic', paint=[(AND(ball((-.36, .59, .02), (.10, .08, .1)), lambda p: .004 - noise(p, 40, 8) * .02), '#b59a72', .01)]); panel(F, (0, .300, .030), None, .600, .420, face(300, 210, f), .035, .020, DK, t=.024, d=.018)
            for x, y, a in ((.335, .035, 40), (-.335, .035, 70)): screw(F, (x, y, .032), r=.010, a=a)
            tape(F, (.0, .562, .036), rot(0, 0, -5), .135, .052, seed=4)  # over the camera
            with F.at((.0, .560, .0395), rot(0, 0, -5)): b = S(.004); b.e((0, 0, 0), (.020, .018, .010)); F.blob(b, '#6a3a28', 'skin', h=.6); hair(F, [(0, .006, .006)], [(.022, .040, .014)], .0022, INK)
            with F.at((-.315, .500, .052), rot(-8, 6, 9)): im = Draw(100, 100, '#ffd766'); im.text(50, 30, 'password', 19, INK, ang=2); im.text(50, 62, 'dave', 31, INK, ang=-3); im.line([(24, 80), (76, 77)], 4, TOM); F.card(.140, .140, im.out(), .002, bend=.010, c='#ffd766')
            for a in (38, -38): tape(F, (.318, .575, .034 + (a > 0) * .003), rot(0, 0, a), .125, .036, '#eab58e', seed=int(50 + a))
            hose(F, [(.375, .20, 0), (.46, .14, .06), (.455, .02, .14), (.440, .125, .23)], mitt=DK, R=rot(-24, -20, -38), k=.95, curl=.12, n=3, side=-1)
            hose(F, [(-.375, .20, 0), (-.46, .14, .06), (-.455, .02, .14), (-.440, .125, .23)], mitt=DK, R=rot(-24, 20, 38), k=.95, curl=.12, n=3, side=1)
    return dict(MACHINE, look=(0, .47, 0), zoom=.88)

def inky(F):
    """Inky. Cannot print a black page without cyan. Will not discuss it."""
    C1, C2, DK = '#e9e2d0', '#5a7f8c', '#3a3f4e'
    def f(d, c):
        c = '#ffb45a'
        for q in (-1, 1): d.half(130 + q * 54, 70, 25, 28, c); d.ell(130 + q * 54 - 9, 78, 8, 9, '#1b1a20'); d.line([(130 + q * 54 - 32, 68), (130 + q * 54 + 32, 68)], 10, c); d.line([(130 + q * 60 - 27, 38 + q * 9), (130 + q * 60 + 27, 38 - q * 9)], 12, c)
        d.line([(100, 138), (122, 125), (146, 124), (166, 134)], 11, c)
    with F.at((0, .0, 0), rot(0, -20, 0)):
        with F.at((0, .72, -.13), rot(-17, 0, 2)):
            for i in range(3):
                with F.at((.004 * i, .012 * i, -.010 * i), rot(0, 0, 2.5 * i - 2)): F.card(.42, .34, None, .003, bend=.02, c='#fbf6ea')
            boxy(F, (0, -.05, -.045), (.255, .165, .014), .012, C2, 'plastic')
        b = S(.012, lambda p: noise(p, 7, 3) * .0024); b.x((0, .395, -.02), (.355, .250, .245), .060); b.x((0, .205, .25), (.250, .036, .12), .018, k=.010, op='-'); F.blob(b, C1, 'plastic', [(lambda p: p[:, 1] - .245 + .10 * np.clip(p[:, 2] - .1, 0, 1), C2), (AND(front(ell2(0, .205, .262, .045), .1)), '#22222c', .004), (AND(ball((.27, .18, .23), (.09, .10, .06)), lambda p: .004 - noise(p, 34, 5) * .02), INK, .004)])
        boxy(F, (0, .640, .01), (.300, .018, .10), .014, DK, 'rubber')
        panel(F, (-.055, .455, .226), None, .440, .270, face(260, 160, f, halo='#8a5a30', bg='#1b1a20'), .045, .020, DK, t=.022)
        # ink levels: three full, one famously not
        for i, (c, k) in enumerate((('#46b7cc', .05), ('#d6477f', .85), ('#f0b13c', .9), ('#2a2830', .8))):
            x, y = .226 + (i % 2) * .064, .510 - (i // 2) * .125; F.box((x, y, .224), (.024, .050, .010), .009, '#cfc7b4', 'plastic')
            F.box((x, y - .040 * (1 - k), .234), (.016, .040 * k + .001, .004), .003, c, 'wet')
            if i == 0: F.box((x, y, .2335), (.017, .042, .0015), .001, '#fbf6ea', 'plastic'); led(F, (x, y + .072, .226), '#ff4a2e', .0125, 5)
        # the tongue
        im = Draw(170, 160, '#fffaf0'); im.text(85, 88, 'NO.', 92, TOM, ang=5); [im.line([(20, 14 + 12 * i), (150 - 30 * (i % 2), 14 + 12 * i)], 5, '#c9bfb2') for i in range(2)]; im.line([(26, 140), (144, 134)], 7, TOM)
        n = 40; T_ = np.linspace(0, 1, n); py, pz = .205 - .245 * T_ ** 1.35, .20 + .20 * np.sin(np.minimum(T_ * 1.9, 1.571)) + .015 * T_ ** 3; w_ = .150; u = np.linspace(-1, 1, 12)
        for off, im_, fl in ((.002, im.out(), 1), (-.002, None, 0)):
            v = np.array([(a * w_ + .012 * t, y + off * 1.0 + .006 * math.sin(a * 5 + t * 6) * t, z + off) for t, y, z in zip(T_, py, pz) for a in u]); q = np.arange(n * 12).reshape(n, 12); q = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); F.obj(v, q, material('paper', '#fffaf0', img=im_), uv=np.array([((a + 1) / 2, 1 - t) for t in T_ for a in u]))
        rg = np.random.default_rng(1); g = S(.004); [g.x(rg.normal(size=3) * .018, (.038, .034, .004), .003, rot(*rg.uniform(0, 180, 3))) for _ in range(9)]
        with F.at((.205, .700, .07), k=.8): F.blob(g, '#fbf6ea', 'paper')
        for x, z in ((-.27, .14), (.27, .14)): F.lathe([(0, .10), (.045, .10), (.040, .150), (0, .16)], INK, 'rubber', T=(x, 0, z))
        for q in (1, -1): hose(F, [(q * .355, .40, .02), (q * .475, .375, .06), (q * .500, .235, .12), (q * .385, .185, .215)], .018, mitt=C2, R=rot(0, 0, q * 100) @ rot(0, q * 40, 0), k=.95, curl=.7, n=3, side=q)
    return dict(MACHINE, look=(0, .47, 0), zoom=.90)

def dingaling(F):
    """Dingaling. Saw you coming. Told the whole street."""
    def f(d, c):
        c = MUST
        for q in (-1, 1): d.half(100 + q * 44 - 4, 80, 22, 27, c); d.line([(100 + q * 44 - 31, 79), (100 + q * 44 + 23, 79)], 9, c); d.ell(100 + q * 44 - 12, 89, 7.5, 9, '#1c2524')
        d.line([(28, 46), (52, 40), (76, 46)], 10, c); d.line([(118, 34), (142, 20), (168, 30)], 10, c); d.line([(62, 142), (92, 150), (126, 144), (146, 124)], 11, c); d.line([(140, 116), (152, 126)], 8, c)
    with F.at((.0, -.005, 0), rot(0, -19, 0)):
        out = lambda k: (lambda p: np.minimum(np.linalg.norm(np.maximum(np.abs(p[:, :2] - [0, .385]) - [.235 + k - .10, .335 + k - .10], 0), axis=1) - .10, np.minimum(np.hypot(p[:, 0], p[:, 1] - .690) - .165 - k, np.minimum(np.hypot(np.abs(p[:, 0]) - .235, p[:, 1] - .385) - .052 - k, np.hypot(p[:, 0], p[:, 1] - .055) - .085 - k))))
        b = S(.02, lambda p: noise(p, 7, 3) * .002); b.f(lambda p: smax(out(.022)(p), np.abs(p[:, 2]) - .032, .022), (-.33, -.07, -.05), (.33, .90, .05)); F.blob(b, '#d8a23a', 'brass', cavc=.45)
        b = S(.02, lambda p: noise(p, 7, 4) * .002); b.f(lambda p: smax(out(-.012)(p), np.abs(p[:, 2] - .03) - .062, .040), (-.30, -.04, -.05), (.30, .87, .12)); F.blob(b, '#2f7f7a', 'enamel', [(lambda p: np.abs(out(-.050)(p)) - .0035, '#f0c766'), (lambda p: np.minimum(.75 - noise(p, 16, 3), 1), '#3c948b', .2)])
        panel(F, (0, .545, .094), None, .330, .330, face(200, 200, f, halo='#8a6a2a', bg='#1c2524'), .150, .030, '#d8a23a', 1.35, t=.026, d=.022, mat='brass')
        F.lathe([(0, 0), (.104, 0), (.108, .012), (.098, .026), (.080, .028), (.076, .018), (0, .018)], '#d8a23a', 'brass', rot(90), (0, .215, .088)); F.lathe([(.077, .010), (.077, .024), (.070, .026), (.066, .020)], '#ffd98a', 'glow', rot(90), (0, .215, .088), glow=2.6); F.lathe([(0, .010), (.066, .010), (.065, .034), (.050, .046), (0, .052)], '#e4572e', 'wet', rot(90), (0, .215, .088), n=4)
        im = Draw(170, 44, '#fbf4e6'); im.text(85, 23, 'I SAW THAT', 27, INK)
        with F.at((0, .068, .092)): F.box((0, 0, 0), (.112, .031, .006), .006, '#d8a23a', 'brass'); F.card(.196, .046, im.out(), .0062)
        for x, y in ((.198, .690), (-.198, .690), (.198, .10), (-.198, .10)): screw(F, (x, y, .086), r=.015, a=x * 200 + y * 90)
        with F.at((0, .845, .02), rot(0, 0, -10)):  # the bell it is so proud of
            F.lathe([(.0, .118), (.030, .116), (.075, .098), (.106, .060), (.120, .012), (.134, .0), (.128, -.006), (.112, .004), (.09, .05), (0, .09)], '#e9b84c', 'brass', n=4); F.ball((0, .128, 0), .020, '#e9b84c', 'brass'); F.ball((.012, -.004, .0), .026, '#b9792a', 'brass')
        for q in (1, -1):
            for i, r in enumerate((.195, .245)): F.tube([vec(q * r * math.cos(a), .885 + r * math.sin(a), .02) for a in np.radians((-10, 8, 26, 42))], [.009, .012, .012, .008], MUST, 'glow', 6, glow=1.1)
        hose(F, [(.262, .40, .03), (.385, .34, .08), (.455, .43, .14), (.420, .545, .18)], mitt='#8c3b30', R=rot(-38, -10, -28), k=1.05, curl=.10, n=3, side=-1, spread=2.2)
        hose(F, [(-.262, .40, .03), (-.41, .36, .06), (-.455, .24, .12), (-.335, .185, .215)], mitt='#8c3b30', R=rot(0, 0, -78) @ rot(0, -50, 0), k=1.0, curl=.7, n=3, side=-1)
    return dict(MACHINE, look=(.01, .505, 0), zoom=.86)

def goodboy(F):
    """Good Boy. Yes! Yes. Yes! What was the question?"""
    MU, CR, TE = '#efb03c', '#f3e6c9', '#2f7f7a'
    def f(d, c):
        for q in (-1, 1): d.line([(130 + q * 60 - 26, 84), (130 + q * 60, 52), (130 + q * 60 + 26, 84)], 15, c)
        for q in (-1, 1): d.ell(130 + q * 98, 112, 13, 8, '#ff9a7a')
    with F.at((-.02, 0, 0), rot(0, -20, 0)):
        # body: somebody's vacuum cleaner
        b = S(.03, lambda p: noise(p, 7, 3) * .003); b.c((0, .02, -.10), (0, .30, -.02), .235, .165); F.blob(b, CR, 'enamel', [(lambda p: np.abs(p[:, 1] - .16) - .030, TE), (lambda p: np.abs(p[:, 1] - .205) - .005, MU)])
        for q in (1, -1): F.lathe([(0, -.03), (.062, -.03), (.066, 0), (.050, .030), (0, .034)], TE, 'plastic', T=(q * .13, .215, .10)); hose(F, [(q * .13, .20, .115), (q * .165, .11, .20), (q * .150, .03, .235)], .030, plate=False); p = S(.02); p.e((q * .150, .0, .265), (.066, .042, .080)); [p.e((q * .150 + x, -.005, .325), (.023, .026, .028), k=.01) for x in (-.038, 0, .038)]; F.blob(p, MU, 'rubber')
        for i in range(4): F.box((0, .075 - i * .028, .128 + i * .008), (.060, .006, .010), .005, INK, 'rubber')
        hose(F, [(.10, .10, -.30), (.27, .16, -.36), (.36, .33, -.36), (.345, .47, -.36)], .017); F.ball((.343, .500, -.36), .036, TOM, 'rubber')
        for i, r in enumerate((.075, .110)): F.tube([vec(.345 + r * math.cos(a), .50 + r * math.sin(a), -.36) for a in np.radians((-28, 0, 28))], [.006, .009, .006], CREAM, 'clay', 6)
        # collar and tag
        F.lathe([(.158, -.020), (.176, -.018), (.180, 0), (.176, .018), (.158, .020)], TOM, 'plastic', rot(8, 0, 0), (0, .365, .0)); im = Draw(90, 90, MUST); im.text(45, 47, 'YES', 40, INK)
        F.lathe([(.012, -.003), (.018, -.003), (.018, .003), (.012, .003)], 'tape', 'metal', rot(0, 0, 90), (0, .318, .192), 24)
        with F.at((0, .262, .200), rot(-6, 0, 6)): F.lathe([(0, -.006), (.056, -.006), (.060, 0), (.056, .006), (0, .006)], 'mustard', 'brass', rot(90)); F.at((0, 0, .0066)).__enter__(); F.screen(.090, .090, im.out(), .001, .045, .75); F.M.pop()
        with F.at((0, .645, .03), rot(4, 3, 13)):
            boxy(F, (0, 0, -.02), (.290, .225, .195), .085, MU, 'enamel', paint=[(ball((-.20, .15, .16), (.155, .15, .22)), '#b5652a', .003)])
            panel(F, (0, .045, .180), None, .430, .260, face(260, 160, f), .060, .024, INK, 1.4, t=.024)
            s_ = S(.02, lambda p: noise(p, 10, 3) * .002); s_.x((0, -.150, .215), (.120, .072, .105), .058); s_.path([(-.075, -.168, .325), (-.04, -.180, .332), (0, -.166, .335), (.04, -.180, .332), (.075, -.168, .325)], .0065, .006, op='-'); F.blob(s_, CR, 'enamel'); n = S(.01); n.e((0, -.100, .312), (.042, .030, .028)); F.blob(n, INK, 'wet')
            t = S(.012); t.path([(.020, -.195, .305), (.024, -.232, .345), (.030, -.285, .350)], [.034, .037, .032], .01, flat=((0, .25, 1), 2.4)); F.blob(t, '#f0705a', 'wet', [(lambda p: np.abs(p[:, 0] - .025) - .0025, '#c94a38')])
            for q in (1, -1):  # ears: rubber flaps on hinges, one up
                F.lathe([(0, -.045), (.022, -.045), (.022, .045), (0, .045)], 'tape', 'metal', rot(90, 0, 0), (q * .245, .205, -.01), 24)
                e = S(.02); P_ = [(.245, .215, -.01), (.345, .200, .015), (.390, .06, .035), (.375, -.06, .05)] if q > 0 else [(-.245, .215, -.01), (-.330, .270, .0), (-.395, .230, .06), (-.410, .125, .10)]; e.path(P_, [.045, .068, .080, .050], .01, flat=((q * 1.0, .25, 0) if q > 0 else (-.8, .5, 0), 2.6)); F.blob(e, '#a6452f', 'rubber')
            F.tube([(-.06, .22, -.05), (-.075, .30, -.05), (-.060, .355, -.05)], .0065, 'tape', 'metal'); F.ball((-.060, .368, -.05), .020, TOM, 'glow', glow=1.6)
            tape(F, (.235, -.120, .176), rot(6, 14, 32), .13, .040, seed=6)
    return dict(MACHINE, look=(.015, .475, 0), zoom=.86)

def nana(F):
    """Nana. Predicts the next stitch. Has predicted eleven metres so far."""
    CH, BL, RO, LI = '#f5ecd9', '#6f9fb5', '#d9677a', '#b79bc9'
    def f(d, c):
        c = '#ffd9b0'
        for q in (-1, 1): d.line([(110 + q * 46 - 20, 76), (110 + q * 46, 88), (110 + q * 46 + 20, 76)], 10, c); d.line([(110 + q * 46 + 38 * math.cos(a), 80 + 34 * math.sin(a)) for a in np.linspace(0, 6.3, 20)], 6, '#ff9a7a', 3)
        d.line([(102, 74), (110, 70), (118, 74)], 6, '#ff9a7a'); d.line([(82, 128), (110, 142), (138, 128)], 9, c); d.ell(38, 122, 13, 8, '#ff9a7a'); d.ell(182, 122, 13, 8, '#ff9a7a')
    with F.at((-.005, 0, 0), rot(0, -16, 0)):
        prof = [(0, .10), (.16, .100), (.175, .115), (.165, .130), (.255, .190), (.318, .300), (.325, .400), (.290, .510), (.215, .590), (.150, .620), (.150, .632), (0, .632)]; q = catmull([(a, b, 0) for a, b in prof], 8)[:, :2]
        body = S(.02, lambda p: noise(p, 7, 3) * .003); pr = poly2(np.concatenate([q[:, :2], [[-.05, .632], [-.05, .10]]])); body.f(lambda p: pr(np.hypot(p[:, 0], p[:, 2]), p[:, 1]), (-.34, .08, -.34), (.34, .65, .34))
        body.path([(-.27, .275, 0), (-.375, .305, 0), (-.415, .43, 0), (-.475, .52, 0)], [.080, .052, .036, .030], .04); body.c((-.440, .470, 0), (-.52, .575, 0), .020, .026, k=.008, op='-'); body.path([(.255, .520, 0), (.38, .560, 0), (.455, .455, 0), (.415, .315, 0), (.290, .255, 0)], [.026, .028, .030, .028, .024], .02)
        fr = [(-46, .505, .040), (34, .540, .042), (58, .425, .046), (47, .275, .040), (-60, .330, .040), (-38, .215, .036), (86, .330, .038), (-10, .565, .024), (24, .190, .026)]
        def at_(a, y, r): a = math.radians(a); R0 = np.interp(y, [.13, .19, .30, .40, .51, .59], [.165, .255, .318, .325, .290, .215]); return vec(R0 * math.sin(a), y, R0 * math.cos(a)), vec(math.cos(a), 0, -math.sin(a)), r
        def fl(a, y, r, du=0, dv=0, k=1., lobes=5): c, X, r = at_(a, y, r); return lambda p: np.maximum(np.hypot((p - c) @ X - du * r, p[:, 1] - y - dv * r) - r * k * (1 + .26 * np.cos(lobes * np.arctan2(p[:, 1] - y - dv * r, (p - c) @ X - du * r) + a)), np.maximum(np.linalg.norm(p - c, axis=1) - r * 3, np.hypot(p[:, 0], p[:, 2]) - np.interp(p[:, 1], [.13, .19, .30, .40, .51, .59], [.165, .255, .318, .325, .290, .215]) - .012))
        F.blob(body, CH, 'porcelain', [(lambda p: np.abs(p[:, 1] - .600) - .008, BL), (lambda p: np.abs(p[:, 1] - .146) - .010, BL)] + [(OR(*[fl(*a, dx, dy, .40, 2) for a in fr for dx, dy in ((1.15, .55), (-1.10, -.60))]), '#7fa36a', .002), (OR(*[fl(*a) for a in fr]), RO, .002), (OR(*[fl(*a, 0, 0, .36, 0) for a in fr]), '#f0b13c', .002)], wob=.001, bump=.5)
        panel(F, (0, .385, .312), rot(-3, 0, 0), .330, .270, face(220, 180, f, bg='#2a1c26', halo='#9a5a6a'), .125, .024, BL, 1.35, t=.022, d=.020, mat='porcelain')
        with F.at((.0, .632, 0), rot(-3, 0, -5)):
            F.lathe([(0, -.01), (.158, -.012), (.166, 0), (.158, .012), (.120, .040), (.050, .062), (.028, .070), (0, .072)], CH, 'porcelain', n=4); F.lathe([(.120, .0425), (.108, .050), (.096, .0535)], BL, 'porcelain')
            c = S(.02, lambda p: .0065 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 26)); c.t((0, .012, 0), .155, .034); c.t((0, .050, 0), .115, .038); c.t((0, .085, 0), .070, .038); F.blob(c, LI, 'felt', [(lambda p: np.abs(p[:, 1] - .038 - .006 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 26)) - .008, CREAM)])
            pm = S(.004); rg = np.random.default_rng(2); [pm.e(vec(0, .155, 0) + unit(v) * .042, .017) for v in rg.normal(size=(90, 3))]; pm.e((0, .155, 0), .046); F.blob(pm, '#e4572e', 'felt', cavc=.6)
        puffs(F, ((-.485, .665, 0, .026), (-.455, .735, 0, .034), (-.490, .825, 0, .044)))
        # the knitting
        w = lambda y: .110 + .006 * np.sin(y * 60); k_ = S(.006); zf = lambda x, y: .395 + .055 * np.sin((y - .05) * 9) - x * x * 1.2 + .010 * np.sin(x * 40 + y * 12)
        k_.f(lambda p: smax(np.abs(p[:, 0] + .02 - .06 * np.sin(p[:, 1] * 9)) - w(p[:, 1]), smax(np.abs(p[:, 2] - zf(p[:, 0], p[:, 1])) * .75 - .012, np.maximum(p[:, 1] - .195, -.08 - p[:, 1]), .01), .010), (-.24, -.09, .28), (.22, .21, .50)); k_.bump = lambda p: -.0040 * np.abs(np.cos(p[:, 0] * 105)) + .0030 * np.cos(p[:, 1] * 190 + 2.2 * np.abs(np.sin(p[:, 0] * 105)))
        F.blob(k_, '#e4572e', 'felt', [(lambda p: np.abs((p[:, 1] + 1) % .085 - .0425) - .0135, '#fbf0d8'), (lambda p: np.abs((p[:, 1] + 1.0425) % .17 - .0425) - .0135, '#f0b13c')], h=.75)
        for q in (1, -1): F.tube([(q * .205, .165, .455), (q * -.120, .260, .420)], [.0085, .0075], '#c98f4e', 'horn', 0); F.ball((q * .215, .162, .456), .018, 'teal', 'plastic')
        for q in (1, -1): hose(F, [(q * .300, .245, .11), (q * .395, .165, .23), (q * .335, .090, .39), (q * .245, .115, .455)], .017, mitt=LI, R=rot(0, 0, q * 62) @ rot(0, q * 40, 0), k=.92, curl=.75, n=3, side=-q)
        y = S(.004); [y.t((.375, .050, .30), .083, .0085, rot(*np.random.default_rng(i).uniform(0, 180, 3))) for i in range(44)]; y.e((.375, .050, .30), .0835); F.blob(y, 'mustard', 'felt', cavc=.55)
    return dict(MACHINE, look=(-.015, .425, 0), zoom=.85)

def brian(F):
    """Brian Enterprise. Let's circle back. B4 is out of stock."""
    NA, CR = '#3b4262', '#e9e2d0'
    def f(d, c):
        c = '#cdeeff'; eyes2(d, 140, 58, 52, 24, 38, c); d.line([(66, 30), (88, 24), (108, 30)], 8, c); d.line([(172, 30), (192, 24), (214, 30)], 8, c); d.poly([(84, 104), (196, 104), (184, 134), (160, 146), (120, 146), (96, 134)], c); d.line([(84, 104), (140, 104), (196, 104)], 9, c, 0); [d.line([(x, 106), (x, 144)], 4, '#12303c') for x in (102, 121, 140, 159, 178)]; d.line([(92, 124), (188, 124)], 4, '#12303c')
    with F.at((0, 0, 0), rot(0, -21, 0)):
        with F.at((0, .0, 0)):
            boxy(F, (0, .48, -.03), (.262, .425, .200), .040, '#a6452f', 'enamel', paint=[(lambda p: np.abs(p[:, 1] - .585) - .006, 'mustard')])
            im = Draw(220, 36, '#ffe3a0'); im.text(110, 19, 'BRIAN enterprise', 24, '#8a2f1c')
            with F.at((0, .943, .0)): boxy(F, (0, 0, 0), (.235, .046, .11), .022, CR, 'plastic'); F.at((0, 0, .1135)).__enter__(); F.screen(.430, .070, im.out(), .003, .016, 1.0); F.M.pop()
            panel(F, (0, .745, .176), None, .420, .230, face(280, 155, f, halo='#3f7a9a', bg='#0e2430'), .030, .018, INK, 1.35)
            # the window: last three snacks
            F.box((-.052, .515, .160), (.158, .085, .012), .012, INK, 'rubber'); F.box((-.052, .515, .1735), (.146, .073, .002), .002, '#ffe9b8', 'glow', glow=.35)
            for j in range(2):
                F.box((-.052, .447 + j * .073, .185), (.146, .003, .014), .003, 'tape', 'metal')
                for i in range(5):
                    if (i, j) in ((3, 1), (1, 0)): continue
                    c = ['#e4572e', '#2f7f7a', '#f0b13c', '#7d5b8c', '#6f9fb5'][(i * 2 + j) % 5]; g = S(.006, lambda p, i=i: noise(p, 50, i) * .003); x = -.168 + i * .058; g.x((x, .479 + j * .073, .186), (.021, .026, .009), .008, rot(0, 0, (i * 7 % 9) - 4)); F.blob(g, c, 'plastic', [(ball((x, .479 + j * .073, .197), .011), CREAM)], h=.8)
            F.box((.180, .515, .160), (.052, .085, .014), .010, '#cfc7b4', 'plastic')
            for j in range(4):
                for i in range(3): F.box((.153 + i * .027, .555 - j * .027, .176), (.0095, .0095, .006), .004, TOM if (i, j) == (1, 1) else INK, 'rubber')
            F.box((.180, .582, .175), (.030, .008, .003), .003, '#a8f5cf', 'glow', glow=.9)
        # the suit it bought for the pitch
        j = S(.03, lambda p: noise(p * [1, .5, 1], 14, 4) * .005); j.x((0, .16, -.02), (.300, .225, .235), .075); arms = [[(.27, .30, 0), (.405, .14, .04), (.40, -.15, .10)], [(-.27, .30, 0), (-.405, .165, .05), (-.330, .185, .25)]]
        for a in arms: j.path(a, [.085, .066], .04)
        j.x((0, .42, -.03), (.266, .10, .203), .04, k=.012, op='-'); V_ = poly2([(-.115, .50), (.115, .50), (.010, .06), (-.010, .06)]); sh = S(.02); sh.x((0, .14, .02), (.17, .24, .180), .04); F.blob(sh, '#fbf6ea', 'cloth'); jj = S(.01); jj.f(lambda p: smax(smax(j(p), -np.maximum(V_(p[:, 0], p[:, 1]), .10 - p[:, 2]), .012), -(cuffs(arms, .02, .13)(p)), .012), (-.52, -.09, -.28), (.52, .42, .36)); F.blob(jj, NA, 'cloth', [(front(lambda x, y: np.abs(x) - .0025, .1), '#262b45'), (lambda p: np.abs((p[:, 0] + 3) % .045 - .0225) - .0016, '#565f86')])
        jj.core = S(.01); jj.core.x((0, .16, -.02), (.300, .225, .235), .075)
        for q in (1, -1): a = S(.01); f2 = poly2([(.010, .055), (.110, .385), (.195, .365), (.165, .290), (.195, .265)], .004); a.f(shell(jj.core, .010, .010, lambda p, q=q: np.maximum(f2(q * p[:, 0], p[:, 1]), -p[:, 2]), .009), (-.22, .02, .1), (.22, .42, .3)); F.blob(a, '#2b3050', 'cloth')
        t = S(.01); g_ = poly2([(-.022, .330), (.022, .330), (.042, .115), (0, .07), (-.042, .115)], .003); t.f(lambda p: smax(g_(p[:, 0], p[:, 1]), np.abs(p[:, 2] - .212) - .010, .01), (-.06, .06, .19), (.06, .34, .24)); g2 = poly2([(-.036, .378), (.036, .378), (.022, .322), (-.022, .322)], .005); t.f(lambda p: smax(g2(p[:, 0], p[:, 1]), np.abs(p[:, 2] - .215) - .018, .014), (-.06, .30, .18), (.06, .40, .25)); F.blob(t, 'mustard', 'cloth', [(lambda p: np.abs((p[:, 1] + p[:, 0] * .7 + 9) % .05 - .025) - .008, '#c98722')], h=.7)
        for q in (1, -1): a = S(.01); f3 = poly2([(.0, .372), (.075, .400), (.110, .345), (.045, .315)], .004); a.f(lambda p, q=q: smax(f3(q * p[:, 0], p[:, 1]), np.abs(p[:, 2] - .212) - .008, .008), (-.13, .29, .19), (.13, .42, .24)); F.blob(a, 'white', 'cloth')
        im = Draw(100, 60, '#fbf4e6'); im.rect(0, 0, 100, 18, 0, '#2f7f7a'); im.text(50, 40, 'HI, BRIAN', 19, INK)
        with F.at((.205, .205, .222), rot(0, 6, -3)): F.card(.105, .064, im.out(), .005, 'plastic')
        hand(F, (-.318, .200, .335), rot(0, 18, 0) @ rot(0, 0, 80), '#fbf4e6', 1.25, 'rubber', curl=.92, n=4, side=1, thumb=2)
        with F.at((-.327, .187, .275), arc((0, 1, 0), (.18, .05, 1))): F.lathe([(.052, -.02), (.062, -.018), (.062, .018), (.052, .02)], '#fbf6ea', 'cloth')
    return dict(MACHINE, look=(-.015, .485, 0), zoom=.95)

def orb(F):
    """The Orb. Says "soon", and means it."""
    with F.at((0, 0, 0), rot(0, -12, 0)):
        c = S(.03, lambda p: noise(p, 9, 3) * .006); sp = lambda p, n: (np.abs(p[:, 0] / .39) ** n + np.abs(p[:, 2] / .33) ** n + 1e-9) ** (1 / n)
        c.f(lambda p: (np.maximum(np.sqrt((np.sqrt((p[:, 0] / .40) ** 4 + (p[:, 2] / .34) ** 4 + 1e-9)) + ((p[:, 1] - .155) / .135) ** 2) - 1, -1)) * .13, (-.43, -.0, -.38), (.43, .31, .38)); c.two(lambda q: [c.e((q * .345, .150, w * .29), (.085, .055, .085), k=.06) for w in (1, -1)]); c.e((0, .425, 0), (.235, .19, .235), k=.05, op='-'); c.bump = lambda p: noise(p, 9, 3) * .005 + .0045 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 14 + noise(p, 6, 8)) * np.clip((p[:, 1] - .19) / .05, 0, 1)
        F.blob(c, '#7a2f5c', 'velvet', [(lambda p: .7 - noise(p, 12, 3), '#8e3f6d', .3)])
        P = []
        for a in np.linspace(0, 2 * np.pi, 161):  # gold cord along the seam
            u = vec(math.cos(a), 0, math.sin(a)); t_ = np.linspace(.56, .25, 400); d_ = c(vec(0, .150, 0) + u * t_[:, None]); P.append(vec(0, .150, 0) + u * t_[int(np.argmax(d_ < 0))])
        F.part(tube(P, .0125 * (1 + .22 * np.cos(np.arange(161) * 2.1)), 'mustard', None, 12), 'mustard', 'brass')
        for x, z in ((.43, .345), (-.43, .345), (.43, -.345), (-.43, -.345)):
            F.ball((x, .148, z), .026, 'mustard', 'brass'); t = S(.004); [t.path([(x, .135, z), (x + .022 * math.cos(a), .10, z + .022 * math.sin(a)), (x + .034 * math.cos(a), .030 + .008 * math.sin(a * 3), z + .034 * math.sin(a))], [.007, .009, .0055], .003, 2) for a in np.linspace(0, 6.28, 14)[:-1]]; F.blob(t, 'mustard', 'cloth')
        C, R = vec(0, .605, 0), .315; F.ball(C, R, '#060609', 'black'); d = Draw(300, 300, '#000000', 3); c = '#d9fff0'
        for q in (-1, 1): d.half(150 + q * 58, 118, 36, 17, c); d.line([(150 + q * 58 - 37, 117), (150 + q * 58, 114), (150 + q * 58 + 37, 117)], 5, c)
        d.text(150, 186, 'soon.', 52, c); a = d.out().convert('RGB'); f = np.asarray(a, float); f = np.clip(f + np.asarray(a.filter(ImageFilter.GaussianBlur(10)), float) * .8 + np.asarray(a.filter(ImageFilter.GaussianBlur(34)), float) * .7 * np.array([.4, 1, .85]), 0, 255); n = 90; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); u, v = u.ravel(), v.ravel(); D = rot(5, 0, 0); p = unit(np.stack([u * .80, v * .80, np.sqrt(np.clip(1.6 - .64 * (u * u + v * v), .05, 9))], 1)) @ D.T; q = np.arange(n * n).reshape(n, n); q = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4)
        F.obj(p * R * 1.0015 + C, q, material('black', '#060609', emimg=Image.fromarray(f.astype(np.uint8)), glow=1.7), n=p, uv=np.stack([u / 2 + .5, v / 2 + .5], 1))
    F.lamp((-1.5, 2.6, .9), 26, (.75, .95, 1), 1.5, (0, .6, 0), 'SQUARE')
    return dict(MACHINE, look=(0, .475, 0), zoom=.89, fill=.55)

def ultra(F):
    """Ultra Max Pro. Thinner than last year. Will tell you about it."""
    RG, CR = '#e3b7a0', '#f6efe4'
    def f(d, c):
        c = '#fff0cf'; d.line([(56, 92), (78, 74), (100, 92)], 13, c); d.ell(158, 84, 15, 20, c); d.line([(132, 48), (156, 34), (182, 42)], 10, c); d.line([(52, 58), (74, 50), (98, 56)], 10, c); d.poly([(70, 132), (160, 122), (156, 146), (136, 166), (108, 168), (84, 154)], c); d.line([(66, 130), (112, 131), (162, 120)], 9, c)
        for (x, y) in ((166, 138),): d.poly([(x, y - 16), (x + 4, y - 4), (x + 16, y), (x + 4, y + 4), (x, y + 16), (x - 4, y + 4), (x - 16, y), (x - 4, y - 4)], '#ffffff')
    with F.at((0, 0, 0), rot(0, -10, 0)):
        F.lathe([(0, -.05), (.30, -.05), (.315, -.035), (.315, .010), (.300, .024), (0, .024)], '#2b2733', 'plastic', n=0); F.lathe([(.3155, -.022), (.3185, -.020), (.3185, -.006), (.3155, -.004)], '#ffd98a', 'glow', glow=1.6)
        F.lathe([(0, .02), (.170, .022), (.182, .034), (.176, .052), (.120, .066), (.050, .082), (.034, .110), (.030, .13), (0, .13)], RG, 'metal', n=4)
        N = [(0, .10, 0), (.0, .24, -.03), (.055, .37, -.10), (.085, .52, -.21), (.075, .66, -.17)]; F.tube(N, [.030, .026, .025, .026, .034], RG, 'metal', 16, 40)
        for i, y in enumerate((.225, .245, .265)): F.lathe([(.027, -.006), (.036, -.004), (.036, .004), (.027, .006)], CR, 'plastic', arc((0, 1, 0), unit(vec(0, .14, -.03))), (0, y, -.027 - i * .004))
        with F.at((-.03, .655, .02), rot(0, -27, 0) @ rot(-3, 0, -9), 1.16):
            F.lathe([(0, -.330), (.045, -.328), (.066, -.305), (.075, -.250), (.095, -.200), (.150, -.130), (.215, -.050), (.255, .030), (.268, .100), (.262, .112), (.250, .105), (.245, .06), (.20, .02), (0, .02)], CR, 'enamel', rot(90), n=6); F.lathe([(.0745, -.262), (.082, -.255), (.084, -.235), (.080, -.225)], RG, 'metal', rot(90)); F.lathe([(0, -.352), (.020, -.352), (.026, -.342), (.026, -.32), (0, -.32)], RG, 'metal', rot(90), seg=28); F.lathe([(.2665, .060), (.2715, .066), (.2715, .092), (.2665, .098)], RG, 'metal', rot(90))
            F.lathe([(.232, .060), (.246, .068), (.246, .086), (.236, .094), (.224, .086), (.222, .066)], '#ffe2a6', 'glow', rot(90), glow=2.4)
            F.lathe([(0, .02), (.224, .02), (.224, .070), (0, .070)], INK, 'rubber', rot(90))
            with F.at((0, 0, .072)): F.screen(.440, .440, face(220, 220, f, bg='#2b1d1c', halo='#c07a4a'), .035, .220, 1.35)
            with F.at((.150, .195, -.055), rot(-28, 30, -18)):  # new this year: five cameras
                boxy(F, (0, 0, 0), (.088, .062, .020), .018, RG, 'metal', wob=.001)
                for x, y in ((-.050, .026), (0, .026), (.050, .026), (-.025, -.024), (.025, -.024)): F.lathe([(0, .018), (.021, .018), (.021, .032), (.017, .036), (.015, .030), (0, .030)], INK, 'plastic', rot(90), (x, y, 0), 32); F.ball((x, y, .029), (.012, .012, .006), '#24405a', 'eye')
            F.tube([(.182, -.135, .0), (.186, -.20, .0), (.181, -.262, .0)], .0040, RG, 'metal'); F.ball((.181, -.276, .0), .017, TOM, 'plastic'); F.tube([(-.265, -.02, .03), (-.285, -.12, .10), (-.215, -.205, .175), (-.130, -.200, .195)], [.0085, .007, .006, .006], INK, 'rubber'); g = S(.004); g.e((-.110, -.196, .197), (.028, .020, .020)); F.blob(g, INK, 'felt'); F.lathe([(0, 0), (.040, 0), (.040, .018), (.028, .026), (0, .026)], INK, 'rubber', rot(0, 0, 90), (-.262, 0, .03))
        hose(F, [(.028, .30, -.055), (.19, .24, .0), (.345, .29, .08), (.40, .425, .13)], .0155, mitt=CR, R=rot(-10, -20, -24), k=1.05, curl=.08, n=3, side=-1, spread=2.0)
        hose(F, [(-.020, .30, -.05), (-.19, .22, .02), (-.345, .27, .10), (-.395, .40, .15)], .0155, mitt=CR, R=rot(-6, 18, 18), k=1.05, curl=.85, n=3, side=1)
        with F.at((-.418, .485, .195), rot(8, 18, 14)): F.box((0, .015, 0), (.018, .055, .012), .011, INK, 'plastic'); led(F, (0, .045, .013), '#ff5a3a', .007, 4)
    return dict(MACHINE, look=(.0, .455, 0), zoom=.91)

def halcyon(F):
    """Halcyon. It is not angry. It has already planned for this."""
    egg = lambda p: ((np.hypot(p[:, 0], p[:, 2] * 1.03) / (.286 - .060 * np.clip((p[:, 1] - .56) / .36, -1, 1.2))) ** 2 + ((p[:, 1] - .575) / .385) ** 2)
    b = S(.01); b.f(lambda p: (np.sqrt(egg(p)) - 1) * .27, (-.40, .14, -.40), (.40, 1.0, .40)); slot = lambda w: absx(front(poly2([(.092, .597), (.092, .667), (.0921, .632)], w), 0)); sm = lambda w: front(lambda x, y: np.maximum(np.abs(y - .497 - 2.6 * x * x) - w, np.abs(x) - .062), 0)
    # one seamless piece of porcelain; the light comes from somewhere inside
    F.blob(b, '#f4f2ec', 'porcelain', [(slot(.030), '#ffe9c4', .022), (sm(.0036), '#2a2326', .0014)], var=0, wob=0, bump=0, cavc=1)
    e = S(.003); e.f(shell(b, .0002, .0022, slot(.0185), .002), (-.13, .55, 0), (.13, .72, .4)); F.blob(e, '#151215', 'rubber', h=.5, wob=0, var=0, bump=0, rough=.95)  # matt, so no lamp ever glints in the eyes
    for q in (1, -1): F.tube([on(b, q * .092, y, off=-.0030) for y in (.602, .632, .662)], .0098, '#fff1cf', 'glow', glow=5.5)
    rib = lambda p, n: np.cos(np.arctan2(p[:, 0], p[:, 2]) * n); t = S(.02); t.bump = lambda p: .0034 * rib(p, 64); t.t((0, .300, 0), .236, .036); t.t((0, .248, 0), .246, .044); F.blob(t, '#33353f', 'felt', cavc=.5)
    s_ = S(.07); s_.c((0, .10, 0), (0, .21, 0), .215, .225); s_.c((-.23, -.015, -.02), (.23, -.015, -.02), .150, .150, k=.13); s_.bump = lambda p: .0020 * np.cos(p[:, 0] * 190) + noise(p, 9, 3) * .003; F.blob(s_, '#383a45', 'felt', cavc=.55)
    F.part(tube([vec(.365 * math.cos(a), .625 + .365 * math.sin(a), -.22) for a in np.linspace(0, 2 * np.pi, 200)], .0085, 'mustard', None, 20), '#f0c878', 'brass', rough=.16)
    return dict(cam=(0, .50, 5.2), look=(0, .505, 0), rim=1.5, key=.62, fill=.62)

# ================================================================ four of the staff, who also knock (same animals as in chars_cast)
def pigeon(F):
    """The intern. Has been here eleven minutes and has already broken something."""
    G, D, L, GN, PU = '#8c98ab', '#59637a', '#b9c3cf', '#3f8f7f', '#8a5f9c'
    with F.at((.0, 0, 0), rot(0, -15, 0)):
        arms = [[(.23, .17, -.02), (.355, .02, .05), (.215, .03, .285)], [(-.23, .17, -.02), (-.355, .02, .06), (-.215, .035, .285)]]; b = torso((.29, .33, .235), (0, .0, -.02), arms, (.105, .062)); F.blob(b, G, 'fur', [(front(ell2(0, .02, .20, .20), 0), L, .02)])
        plumage(F, b.core, lambda p: np.maximum(np.maximum(p[:, 1] - .29, -.02 - p[:, 1]), np.maximum(-p[:, 2], np.abs(p[:, 0]) - .23)), .031, (.027, .040, .008), lambda p: vec(0, -1, 0), L, 17, paint=[(lambda p: .235 - p[:, 1] + .10 * np.abs(p[:, 0]), '#a3aebd', .03)])
        for q in (1, -1):  # wings, two dark bars each
            w = S(.02, lambda p: noise(p, 14, 3) * .003); w.e((q * .335, .085, -.01), (.070, .165, .125), rot(0, 0, q * 14)); w.e((q * .36, .0, .02), (.062, .12, .12), rot(0, 0, q * 8)); F.blob(w, G, 'fur', [(lambda p: np.abs(p[:, 1] + .25 * p[:, 2] - .125) - .016, D), (lambda p: np.abs(p[:, 1] + .25 * p[:, 2] - .055) - .016, D)])
        n = S(.04, lambda p: noise(p, 20, 5) * .003); n.path([(0, .20, .0), (0, .33, .01), (0, .46, .01)], [.185, .158, .150], .05); F.blob(n, GN, 'fur', [(lambda p: np.abs(p[:, 1] - .300 - .014 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 7)) - .034, PU, .006), (lambda p: p[:, 1] - .262 - .012 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 9), G, .004)], rough=.42)
        with F.at((0, .005, .01), rot(3, -3, 6)):
            h = S(.05, lambda p: noise(p, 24, 5) * .0025); h.e((0, .600, -.005), (.205, .190, .190)); h.e((0, .49, .0), (.160, .10, .150), k=.07); F.blob(h, G, 'fur', [(lambda p: p[:, 1] - .455 - .014 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 9), GN, .006)], rough=.55)
            up = S(.018); up.path([(0, .565, .15), (0, .553, .245), (0, .515, .312), (0, .483, .318)], [.056, .042, .026, .007], .02); lo = S(.014); lo.path([(0, .505, .14), (0, .480, .215), (0, .462, .262)], [.042, .028, .010], .02); F.blob(up, '#55505f', 'horn'); F.blob(lo, '#6b5f69', 'horn')
            c = S(.014); c.two(lambda q: c.e((q * .024, .598, .208), (.033, .023, .026))); F.blob(c, '#fbf4e6', 'skin'); F.blob(S(.01).e((0, .507, .205), (.024, .012, .05)), '#e4685a', 'wet')
            F.eyes(.112, .640, .128, .074, '#76839a', (-4, -4), .20, -14, .14, 0, 14, iris='#f0b13c', ir=.88, pup=.44, eye2=dict(pup=.52), up2=.06, rim=D); brows(F, .112, .752, .135, .050, .013, D, .030, .008, y2=.012)
            for pts, r, c_ in (([(-.01, .775, -.01), (.015, .850, -.02), (-.020, .925, -.045)], [.026, .022, .004], D), ([(.020, .770, -.01), (.065, .825, -.03), (.085, .885, -.06)], [.022, .019, .004], G), ([(-.035, .765, -.01), (-.075, .805, -.02), (-.110, .825, -.04)], [.018, .015, .003], G)): F.blob(S(.01).path(pts, r, .01, flat=((0, .3, 1), 1.5)), c_, 'fur')
            for x, y, z, k in ((.198, .745, .075, 1), (.215, .640, .085, .7)): d = S(.01); d.e((x, y, z), .020 * k); d.c((x, y, z), (x - .006, y + .040 * k, z - .01), .015 * k, .003, k=.01); F.blob(d, '#c9f0f4', 'wet', h=.6)
        # lanyard, and a badge that is far too big
        for q in (1, -1): F.tube([(q * .165, .290, -.03), (q * .150, .235, .115), (q * .085, .245, .225), (q * .018, .232, .290)], .0115, TOM, 'cloth', 12, 12, flat=.45, up=(0, 0, 1))
        im = Draw(150, 190, '#fbf4e6'); im.rect(0, 0, 150, 48, 0, '#e4572e'); im.text(75, 26, 'INTERN', 32, '#fff'); im.rect(14, 62, 78, 136, 5, '#9fe0c4'); im.ell(46, 98, 20, 21, '#59637a'); im.half(46, 137, 27, 20, '#59637a', True); im.poly([(42, 100), (50, 100), (46, 116)], '#2b2836'); im.ell(38, 94, 6, 6, '#f0b13c'); im.ell(54, 94, 6, 6, '#f0b13c'); im.ell(38, 94, 2.5, 2.5, INK); im.ell(54, 94, 2.5, 2.5, INK); [im.line([(90, 74 + 18 * i), (90 + w, 74 + 18 * i)], 6, '#b9ada4') for i, w in enumerate((44, 36, 42, 26))]; im.line([(16, 156), (134, 156)], 6, '#b9ada4'); im.line([(16, 172), (96, 172)], 6, '#b9ada4')
        with F.at((0, .118, .330), rot(-12, 0, -4), 1.06):
            F.box((0, 0, 0), (.090, .112, .009), .008, '#fbf4e6', 'plastic'); F.box((0, .112, .004), (.026, .016, .012), .007, 'tape', 'metal')
            with F.at((0, 0, .0090)): F.card(.168, .212, im.out(), .001, 'plastic', c='#fbf4e6')
        for q in (1, -1): hand(F, (q * .142, .045, .335), rot(0, q * -24, q * 48), D, .98, 'fur', curl=.80, side=-q, spread=1.2)
    return dict(look=(-.005, .480, 0), zoom=.98)

def capybara(F):
    """The sysadmin. Everything is on fire. It is fine. It was always fine."""
    FU, D, L = '#b5814f', '#7b5136', '#d3a878'
    with F.at((.0, 0, 0), rot(0, -17, 0)):
        arms = [[(.27, .14, 0), (.40, .0, .03), (.38, -.25, .05)], [(-.27, .14, 0), (-.40, .0, .05), (-.215, .035, .285)]]; b = torso((.34, .34, .25), arms=arms, ra=(.12, .085)); F.blob(b, FU, 'fur', [(front(ell2(0, .0, .20, .22), 0), L, .012)])
        with F.at((0, .02, .0), rot(2, 0, 3)):
            h = S(.06, lambda p: noise(p, 20, 5) * .0035); h.x((0, .520, -.02), (.215, .195, .205), .150); h.e((0, .38, .0), (.24, .12, .20), k=.10); h.x((0, .478, .205), (.158, .132, .150), .098, k=.05); h.two(lambda q: h.e((q * .165, .578, .115), (.070, .070, .070), k=.04))
            h.two(lambda q: h.e((q * .055, .548, .352), (.024, .015, .022), rot(0, 0, q * 12), k=.014, op='-')); h.path([(0, .505, .372), (0, .470, .372), (0, .443, .366)], .004, .010, 4, op='-')
            sm = lambda x, y: np.maximum(np.abs(y - .441 + .016 * np.sin(np.minimum(np.abs(x), .098) * math.pi / .098) - 1.1 * np.clip(np.abs(x) - .080, 0, 1)) - .0052, np.abs(x) - .118)
            F.blob(h, FU, 'fur', [(lambda p: .195 + .12 * (.48 - p[:, 1]) - p[:, 2], D, .012), (front(sm, .2), '#3a2320', .002), (OR(*[ball((q * .055, .548, .345), (.024, .016, .03)) for q in (1, -1)]), '#2e1c1a', .004), (front(lambda x, y: np.maximum(np.abs(x) - .0035, np.maximum(y - .515, .441 - y)), .3), '#3a2320', .002)])
            for q in (1, -1): a = S(.016); a.e((q * .190, .705, -.055), (.058, .064, .028), rot(-8, q * 22, -q * 18)); a.e((q * .192, .706, -.030), (.036, .042, .020), rot(-8, q * 22, -q * 18), k=.012, op='-'); F.blob(a, FU, 'fur', [(ball((q * .192, .705, -.034), (.038, .044, .030)), '#e08f7f', .008)])
            F.eyes(.172, .592, .140, .054, '#9a6a41', (-8, -6), .74, -5, .30, -4, 20, pup=.74, rim='#6d4a30'); 
            for q in (1, -1): F.blob(S(.012, lambda p: noise(p, 60, 2) * .004).path([(q * .122, .688, .172), (q * .172, .690, .150), (q * .222, .660, .098)], [.009, .015, .009]), D, 'fur', h=.7)
            # the tangerine. Nobody asks
            with F.at((-.005, .775, .0), rot(4, 0, 5)):
                t = S(.01, lambda p: -.0016 * np.clip(noise(p, 95, 8), 0, 1) + .003 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 9) * np.clip((p[:, 1] - .02) / .06, 0, 1)); t.e((0, 0, 0), (.094, .080, .094)); t.e((0, .083, 0), (.022, .016, .022), k=.022, op='-'); F.blob(t, '#f08a2c', 'wet', [(ball((0, .078, 0), (.030, .020, .030)), '#c9762a', .012)], rough=.34); F.blob(S(.004).path([(0, .062, 0), (.002, .084, 0), (.006, .098, 0)], [.011, .008, .009]), '#5d7a3a', 'clay', h=.6)
                l = S(.006, lambda p: -.0025 * np.exp(-((p[:, 1] - .098 - .32 * p[:, 0]) / .004) ** 2)); l.e((.062, .118, .004), (.060, .024, .007), rot(20, 0, 18)); F.blob(l, '#6f9a45', 'clay', h=.6)
        # towel over the shoulder
        P = []
        for a in np.radians(np.linspace(4, 172, 24)):  # lie it on whatever is there
            u = vec(0, math.sin(a), math.cos(a)); t = np.linspace(.6, .05, 500); P.append(vec(.205 + .012 * math.cos(a), 0, 0) + u * (t[int(np.argmax(b(vec(.205, 0, 0) + u * t[:, None]) < 0))] + .020))
        P = np.array([P[max(k - 1, 0)] * .25 + P[k] * .5 + P[min(k + 1, 23)] * .25 for k in range(24)]); t_ = tube(catmull(P, 8), .092, 'mint', None, 40, .17, up=(0, 0, 1)); fr = lambda y, h_: (lambda p: np.abs(p[:, 1] - y) - h_ + (p[:, 2] < 0) * 1.)
        F.part(t_, '#9fe0c4', 'felt', [(fr(.112, .011), TOM), (fr(.080, .007), '#fbf4e6'), (fr(.144, .007), '#fbf4e6')], bump=1.5)
        # a mug, because there is time
        with F.at((-.215, .105, .375), rot(6, 18, 3), 1.15):
            m = S(.012); m.f(lambda p: smax(np.hypot(p[:, 0], p[:, 2]) - .066, np.abs(p[:, 1]) - .080, .014), (-.08, -.09, -.08), (.08, .09, .08)); m.f(lambda p: smax(np.hypot(p[:, 0], p[:, 2]) - .054, -.050 - p[:, 1], .01), (-.08, -.09, -.08), (.08, .12, .08), .008, '-'); m.path([(-.060, .045, 0), (-.108, .045, 0), (-.112, -.030, 0), (-.060, -.040, 0)], .0125, .010); F.blob(m, 'mustard', 'enamel', [(lambda p: .066 - p[:, 1], '#fbf4e6', .003)]); F.lathe([(0, .050), (.055, .050)], '#7a4a2c', 'wet')
            puffs(F, ((.02, .125, 0, .015), (.0, .172, 0, .021)))
        hand(F, (-.150, .048, .405), rot(0, -70, 72), D, 1.35, 'fur', curl=.62, n=3, side=1, fat=1.1)
    return dict(look=(-.005, .485, 0), zoom=.98)

def goose(F):
    """Head of security. You are not on the list. There is no list."""
    W, O, NI = '#f6f1e6', '#ee8a2e', '#233f49'
    with F.at((.03, 0, 0), rot(0, -16, 0)):
        arms = [[(.22, .15, -.02), (.355, -.02, .04), (.345, -.24, .05)], [(-.22, .15, -.02), (-.375, .05, .05), (-.300, .185, .265)]]; b = torso((.30, .32, .235), (0, .0, -.03), arms, (.105, .070)); sash = lambda p: np.maximum(np.abs(p[:, 0] * .66 + (p[:, 1] - .105) * .75) - .034, np.abs(p[:, 0]) - .29)
        F.blob(b, W, 'fur'); a = S(.008); a.f(shell(b.core, .012, .007, lambda p: np.maximum(sash(p), -.1 - p[:, 2]), .008), (-.32, -.1, -.2), (.32, .42, .35)); F.blob(a, NI, 'cloth', [(lambda p: np.abs(np.abs(p[:, 0] * .66 + (p[:, 1] - .105) * .75) - .025) - .0018, '#f0b13c')])
        a = S(.01); u_ = unit(vec(.135, -.17, .06)); a.f(shell(b, .008, .008, lambda p: np.maximum(np.abs((p - vec(.315, .055, .02)) @ u_) - .048, .16 - p[:, 0]), .010), (.14, -.12, -.16), (.50, .24, .20)); F.blob(a, 'tomato', 'cloth')
        st = np.radians(90 + 36 * np.arange(10)); r_ = np.where(np.arange(10) % 2, .026, .052); g = S(.008); P2 = poly2(np.stack([np.cos(st) * r_, np.sin(st) * r_], 1), .004)
        with F.at(on(b.core, .118, .130, off=.020), rot(-24, 22, 8)): g.f(lambda p: smax(P2(p[:, 0], p[:, 1]), np.abs(p[:, 2]) - .009, .008), (-.07, -.07, -.02), (.07, .07, .02)); F.blob(g, 'mustard', 'brass', h=.6); F.ball((0, 0, .010), (.017, .017, .008), TOM, 'enamel')
        n = S(.05, lambda p: noise(p, 20, 5) * .003); n.path([(0, .14, -.02), (0, .28, -.03), (0, .42, -.02), (0, .56, .04)], [.150, .098, .088, .092], .05); F.blob(n, W, 'fur')
        c = S(.015); c.t((0, .232, -.028), .118, .034, rot(10, 0, 0), sz=1.0); F.blob(c, NI, 'cloth')
        with F.at((0, .575, .055), rot(10, -8, 6), 1.30):
            h = S(.045, lambda p: noise(p, 24, 5) * .002); h.e((0, .035, .0), (.108, .100, .118)); h.e((0, -.035, .015), (.085, .070, .095), k=.05); h.two(lambda q: h.e((q * .070, -.012, .055), (.038, .034, .040), k=.03)); F.blob(h, W, 'fur')
            up = S(.018); up.path([(0, .030, .085), (0, .034, .165), (0, .018, .245), (0, .006, .285)], [.052, .040, .034, .018], .02, flat=((1, 0, 0), .84)); up.e((0, .052, .105), (.036, .030, .040), k=.02); lo = S(.014); lo.path([(0, -.030, .080), (0, -.062, .150), (0, -.092, .215), (0, -.102, .240)], [.040, .031, .025, .012], .02, flat=((1, 0, 0), .84)); F.blob(up, O, 'horn', [(lambda p: .262 - p[:, 2], '#c9661d', .012), (absx(ball((.020, .058, .190), (.006, .006, .014))), '#8f4413', .002)], rough=.32); F.blob(lo, '#d9751f', 'horn', rough=.32)
            t = S(.01); t.path([(0, -.022, .09), (0, -.036, .155), (0, -.040, .205), (0, -.026, .235)], [.022, .021, .017, .006], .01, flat=((0, 1, 0), 1.3)); F.blob(t, '#e4483a', 'wet'); F.blob(S(.02).e((0, -.012, .085), (.034, .030, .05)), '#5a1a20', 'clay')
            for q in (1, -1):  # teeth, sort of. Geese have them, look it up
                g = S(.003); [g.c((q * (.030 - .010 * i / 5), -.040 - .009 * i, .120 + .018 * i), (q * (.029 - .010 * i / 5), -.026 - .009 * i, .124 + .018 * i), .0055, .002) for i in range(5)]; F.blob(g, '#fff6e0', 'horn', h=.5)
            F.eyes(.072, .056, .078, .050, '#e2dacb', (-5, 0), .36, 20, .26, 8, 16, pup=.44, rim='#a59d8f'); 
            for q in (1, -1): F.blob(S(.012, lambda p: noise(p, 60, 2) * .003).path([(q * .016, .080, .136), (q * .064, .108, .130), (q * .124, .134, .082)], [.013, .017, .010]), INK, 'fur', h=.7)
            with F.at((.004, .152, -.022), rot(-13, 0, -9), .80):  # tiny peaked cap, perched
                t = S(.02, lambda p: noise(p, 16, 5) * .003); t.f(lambda p: smax(np.hypot(p[:, 0], p[:, 2]) - .150 - .05 * np.clip(p[:, 1] / .06, 0, 1) + 1.1 * np.clip(p[:, 1] - .07, 0, 1), np.abs(p[:, 1] - .055 - .12 * p[:, 2]) - .050, .025), (-.24, -.04, -.24), (.24, .16, .24)); F.blob(t, NI, 'cloth'); F.lathe([(.140, -.050), (.148, -.045), (.149, .016), (.142, .022)], '#1b2f37', 'cloth'); F.lathe([(.1485, -.040), (.153, -.036), (.153, -.006), (.1485, -.002)], 'mustard', 'cloth')
                v = S(.01); v.f(lambda p: smax(np.abs(p[:, 1] + .046 + 1.2 * p[:, 0] ** 2 + .42 * (p[:, 2] - .14)) - .007, smax(np.hypot(p[:, 0], p[:, 2] - .075) - .138, .138 - np.hypot(p[:, 0], p[:, 2]), .008), .008), (-.16, -.14, .04), (.16, .02, .24)); F.blob(v, INK, 'wet'); F.ball((0, .028, .172), (.030, .034, .012), 'mustard', 'brass')
        # radio: talking to nobody
        with F.at((-.318, .300, .345), rot(-6, 34, -12), 1.05):
            boxy(F, (0, 0, 0), (.050, .092, .026), .014, '#34323e', 'plastic', wob=.001); F.tube([(-.030, .09, 0), (-.031, .20, 0)], [.0095, .0065], INK, 'rubber', 0); F.lathe([(0, 0), (.012, 0), (.012, .016), (0, .018)], '#4b4857', 'plastic', T=(.022, .090, 0), seg=24); F.box((0, .045, .0265), (.034, .022, .002), .002, '#a8f5cf', 'glow', glow=1.1)
            for i in range(4): F.box((0, -.004 - i * .015, .027), (.032, .0035, .002), .0015, '#17161d', 'rubber')
            led(F, (.036, .076, .026), '#ff5a3a', .0065, 4)
        hand(F, (-.318, .235, .335), rot(0, 60, -14), W, 1.12, 'fur', curl=.86, side=1)
    return dict(look=(-.005, .500, 0), zoom=.95)

def possum(F):
    """PR. Everything is under control. Please do not ask which thing."""
    W, G, K_, PK, SW, EY = '#f4ece0', '#8b8791', '#38323d', '#e79a98', '#6a5b82', '#7a6c80'
    with F.at((-.005, 0, 0), rot(0, -15, 0)):
        arms = [[(.20, .15, 0), (.335, -.01, .06), (.165, .115, .275)], [(-.20, .15, 0), (-.335, -.01, .06), (-.165, .125, .275)]]; b = torso((.265, .32, .215), (0, -.01, -.02), arms, (.090, .064)); F.blob(b, SW, 'knit', [(cuffs(arms, .045), '#4a3f5c')])
        with F.at((0, .015, .0), rot(4, -4, -5)):
            h = S(.05, lambda p: noise(p, 24, 5) * .003); h.e((0, .585, -.02), (.232, .200, .200)); h.e((0, .49, .02), (.190, .125, .170), k=.07); h.c((0, .520, .13), (0, .486, .335), .115, .040, k=.07); h.two(lambda q: h.c((q * .165, .475, .02), (q * .275, .405, -.02), .060, .010, k=.05, flat=((0, 0, 1), 1.4)))
            patch_ = absx(lambda p: ell2(.112, .592, .118, .118, -22)(p[:, 0], p[:, 1])); F.blob(h, W, 'fur', [(lambda p: np.minimum(.705 - .10 * p[:, 2] - .20 * np.clip(.10 - np.abs(p[:, 0]), 0, 1) - p[:, 1], p[:, 2] + .08), G, .010), (AND(patch_, lambda p: .02 - p[:, 2], lambda p: p[:, 2] - .245), EY, .010), (front(lambda x, y: np.maximum(np.abs(y - .432 + .9 * x * x) - .026 + 1.6 * x * x, np.abs(x) - .092), .08), '#4a1a22', .002), (front(lambda x, y: np.maximum(np.maximum(np.abs(y - .432 + .9 * x * x) - .019 + 1.6 * x * x, np.abs(x) - .082), .0016 - np.minimum(np.abs((x + 5.009) % .018 - .009), np.abs(y - .432 + .9 * x * x))), .08), '#fff8ea', .0012)], wob=.0014)
            F.blob(S(.01).e((0, .505, .368), (.036, .029, .026)), PK, 'wet'); 
            for q in (1, -1):
                a = S(.012); a.e((q * .205, .790, -.055), (.090, .100, .026), rot(-6, q * 18, -q * 26)); a.c((q * .150, .700, -.045), (q * .185, .750, -.050), .046, .050, k=.03, flat=((0, 0, 1), 1.5)); a.e((q * .208, .795, -.028), (.060, .070, .020), rot(-6, q * 18, -q * 26), k=.012, op='-'); F.blob(a, K_, 'skin', [(ball((q * .206, .792, -.030), (.064, .074, .036)), PK, .006)])
                rg = np.random.default_rng(3); R_ = [vec(q * (.045 + .018 * i), .492 - .010 * (i % 2), .290 - .022 * i) for i in range(4)]; hair(F, R_, [p + vec(q * (.150 + .012 * i), .030 - .034 * i, -.03) for i, p in enumerate(R_)], .0034, INK, sag=.010)
            F.eyes(.108, .602, .130, .084, '#857686', (-3, 0), -.05, -10, .02, 0, 9, pup=.25, hi=True, hr=.8, eye2=dict(pup=.21), th=.08, rim='#5f5268'); brows(F, .112, .735, .140, .050, .019, K_, .032, .010, bump=.006)
            for q in (1, -1): F.tube([on(h, q * x, y, off=-.001) for x, y in ((.062, .505), (.105, .494), (.150, .508))], [.004, .007, .004], '#b59aa6', 'skin', 8, 8)
            for x, y, z, k in ((.205, .730, .085, 1.0), (-.215, .665, .095, .75)): d = S(.01); d.e((x, y, z), .020 * k); d.c((x, y, z), (x - .006, y + .040 * k, z - .01), .015 * k, .003, k=.01); F.blob(d, '#c9f0f4', 'wet', h=.6)
        # the scarf, held on to like a railing
        stp = lambda a: (lambda p: np.abs((np.degrees(np.arctan2(p[:, 0], p[:, 2])) + 360 - a) % 44 - 22) / 57 * .16 - .017); rb = lambda p: .0032 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 52)
        s_ = S(.018); s_.t((0, .335, .0), .148, .052, rot(8, 0, 5), sz=.96); s_.t((0, .275, .008), .166, .052, rot(7, 0, -6), sz=.96); s_.bump = lambda p: rb(p) + noise(p, 13, 4) * .005; F.blob(s_, 'tomato', 'felt', [(stp(8), '#fbf0d8', .003)])
        k = S(.02, lambda p: noise(p, 26, 4) * .004); k.e((.045, .262, .185), (.058, .052, .045)); F.blob(k, 'tomato', 'felt')
        for x0, x1, y1, z1 in ((.030, .000, -.06, .300), (.075, .105, .015, .285)):
            t = S(.01, lambda p: .0030 * np.cos(p[:, 0] * 210) + noise(p, 16, 5) * .004); t.path([(x0, .255, .195), ((x0 + x1) / 2, .15, .262), (x1, y1, z1)], [.040, .052, .058], .01, flat=((0, .3, 1), 2.6)); t.f(lambda p, y1=y1: y1 - p[:, 1], (-1, -1, -1), (1, 1, 1), .010, '&'); F.blob(t, 'tomato', 'felt', [(lambda p, y1=y1: np.abs((p[:, 1] - y1 + 1) % .062 - .031) - .0115, '#fbf0d8', .002)])
            for i in range(6): F.tube([(x1 - .045 + .018 * i, y1 + .008, z1), (x1 - .048 + .019 * i, y1 - .045, z1 + .004)], [.0075, .0060], '#fbf0d8', 'cloth', 0, 10)
        for q in (1, -1): hand(F, (q * .100 + .012, .175 + .012 * q, .315), rot(-8, q * -14, q * 46), PK, 1.08, 'skin', curl=.82, side=-q)
    return dict(look=(-.005, .470, 0), zoom=.99)

# ================================================================ main
VISITORS = 'kebab dave council press gran kid lawyer courier captain prof'.split(); RIVALS = 'daveai inky dingaling goodboy nana brian orb ultra halcyon'.split(); STAFF = 'pigeon capybara goose possum'.split()
def sheet(out):
    """Everybody, big and at phone size on both of the game's papers."""
    C = 300; ids = VISITORS + RIVALS + STAFF; W, H = 5 * C, 5 * (C + 86); im = Image.new('RGB', (W, H), (38, 92, 92)); d = ImageDraw.Draw(im)
    for i, id in enumerate(ids):
        f = os.path.join(OUT, id + '.webp'); x, y = i % 5 * C, i // 5 * (C + 86)
        if not os.path.exists(f): continue
        a = Image.open(f).convert('RGBA'); b = a.resize((C - 12, C - 12), Image.LANCZOS); im.paste(b, (x + 6, y + 6), b); s = a.resize((76, 76), Image.LANCZOS)
        for k, bg in enumerate(((246, 231, 200), (22, 50, 58))): im.paste(bg, (x + 6 + k * 82, y + C, x + 82 + k * 82, y + C + 76)); im.paste(s, (x + 6 + k * 82, y + C), s)
        d.text((x + 178, y + C + 38), id, font=font(24), fill=(246, 231, 200), anchor='lm')
    im.save(out, quality=88)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; draft = '--draft' in sys.argv; only = '--sheet' in sys.argv and not a
    for id in [] if only else a or VISITORS + RIVALS + STAFF:
        t = time.time(); F = Fig(id, draft); r = globals()[id](F) or {}; t1 = time.time()
        k = F.render(os.path.join(TMP if draft else OUT, id + '.webp'), **{**(dict(ss=1, spp=24) if draft else {}), **r}); print(id, k, 'model %.0fs render %.0fs' % (t1 - t, time.time() - t1), flush=True)
    if not draft: sheet(os.path.join(ROOT, 'docs', 'faces.jpg'))
