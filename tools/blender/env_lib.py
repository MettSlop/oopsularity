"""Diorama kit for OOPSULARITY: build in game coords (metres, Y up, +Z to the viewer), light it, bake the
lit result with Cycles into one atlas and write a small unlit .glb.  See env_<id>.py for the places."""
import bpy, math, random, os, json, struct, io, sys, time
import numpy as np
from contextlib import contextmanager
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
TMP = os.environ.get('ENV_TMP') or os.path.join('/tmp', 'oopsenv')
os.makedirs(TMP, exist_ok=True)

PAL = dict(night='#16323a', teal='#2f7f7a', mint='#9fe0c4', cream='#f6e7c8', mustard='#f0b13c', tomato='#e4572e',
           brick='#a6452f', card='#c69664', plum='#4b3f4e', ink='#241f29', tape='#b9c0c4', paper='#f1e8d3', pink='#e59a8f')
def col(c): return PAL.get(c, c)
def rgb8(c):
    c = col(c).lstrip('#'); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
def s2l(v):
    v = np.asarray(v, dtype=np.float64); return np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
def l2s(v):
    v = np.clip(v, 0, None); return np.where(v <= .0031308, v*12.92, 1.055*np.power(v, 1/2.4)-.055)
def lin(c): return tuple(float(x) for x in s2l(np.array(rgb8(c))/255))
def mixc(a, b, t):
    a, b = rgb8(a), rgb8(b); return '#%02x%02x%02x' % tuple(int(round(x+(y-x)*t)) for x, y in zip(a, b))

# ------------------------------------------------------------------ painting maps
FONTS = dict(black='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', bold='/usr/share/fonts/opentype/inter/Inter-Bold.otf',
             mono='/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf',
             serif='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', hand='/usr/share/fonts/truetype/crosextra/Carlito-BoldItalic.ttf')

def fbm(h, w, cell, seed=0, octaves=4):
    r = np.random.RandomState(seed); out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(octaves):
        c = max(1.5, cell/2**o); gh, gw = int(h/c)+3, int(w/c)+3
        im = Image.fromarray(r.rand(gh, gw).astype(np.float32), 'F').resize((int(gw*c), int(gh*c)), Image.BICUBIC)
        out += amp*np.asarray(im)[:h, :w]; tot += amp; amp *= .5
    out /= tot
    lo, hi = np.percentile(out, [2, 98]); return np.clip((out-lo)/(hi-lo), 0, 1)

class Paint:
    """Albedo + roughness + height painter in metres (origin top-left)."""
    def __init__(s, name, w, h, ppm=150, base='cream', rough=.8):
        s.name, s.w, s.h, s.ppm = name, w, h, ppm
        s.W, s.H = int(w*ppm), int(h*ppm)
        s.a = np.ones((s.H, s.W, 3))*np.array(rgb8(base))/255.
        s.r = np.ones((s.H, s.W))*rough; s.z = np.zeros((s.H, s.W))
        s.seed = 1
    def noise(s, cell=.5, oct=4):
        s.seed += 1; return fbm(s.H, s.W, cell*s.ppm, s.seed, oct)
    def mask(s, fn, blur=0):
        S = 2; im = Image.new('L', (s.W*S, s.H*S), 0); d = ImageDraw.Draw(im); fn(d, s.ppm*S)
        im = im.resize((s.W, s.H), Image.LANCZOS)
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur*s.ppm))
        return np.asarray(im)/255.
    def tint(s, m, c, k=1, rough=None, z=None):
        c = np.array(rgb8(c))/255.; m = np.clip(m*k, 0, 1)
        s.a = s.a*(1-m[..., None])+c*m[..., None]
        if rough is not None: s.r = s.r*(1-m)+rough*m
        if z is not None: s.z = s.z+z*m
        return s
    def mul(s, m, f): s.a = s.a*(1-m[..., None]*(1-f)); return s
    def var(s, k=.12, cell=.6): s.a = s.a*(1+(s.noise(cell)[..., None]-.5)*2*k); return s
    def poly(s, pts, c, k=1, blur=0, **kw):
        return s.tint(s.mask(lambda d, p: d.polygon([(x*p, y*p) for x, y in pts], fill=255), blur), c, k, **kw)
    def rect(s, x, y, w, h, c, k=1, blur=0, wear=0, **kw):
        m = s.mask(lambda d, p: d.rectangle([x*p, y*p, (x+w)*p, (y+h)*p], fill=255), blur)
        if wear: m = m*np.clip((s.noise(.12)-wear)*6+.5, 0, 1)
        return s.tint(m, c, k, **kw)
    def disc(s, x, y, r, c, k=1, blur=0, ry=None, **kw):
        ry = ry or r
        return s.tint(s.mask(lambda d, p: d.ellipse([(x-r)*p, (y-ry)*p, (x+r)*p, (y+ry)*p], fill=255), blur), c, k, **kw)
    def line(s, pts, w, c, k=1, blur=0, wear=0, **kw):
        def f(d, p):
            q = [(x*p, y*p) for x, y in pts]; d.line(q, fill=255, width=max(1, int(w*p)), joint='curve')
            for x, y in (q[0], q[-1]): d.ellipse([x-w*p/2, y-w*p/2, x+w*p/2, y+w*p/2], fill=255)
        m = s.mask(f, blur)
        if wear: m = m*np.clip((s.noise(.12)-wear)*6+.5, 0, 1)
        return s.tint(m, c, k, **kw)
    def blob(s, x, y, r, c, k=1, rough=None, z=None, ragged=.5, edge=8):
        yy, xx = np.mgrid[0:s.H, 0:s.W]/s.ppm
        d = np.hypot(xx-x, yy-y)/r+(s.noise(r*.8)-.5)*ragged*2
        return s.tint(np.clip((1-d)*edge, 0, 1), c, k, rough, z)
    def text(s, t, x, y, size, c, font='black', wob=0, ang=0, k=1, wear=0, spacing=0, anchor='mm', **kw):
        S = 2; px = int(size*s.ppm*S); f = ImageFont.truetype(FONTS[font], px)
        rnd = random.Random(len(t)*7+int(size*100)); lines = t.split('\n'); lay = Image.new('L', (s.W*S, s.H*S), 0)
        for li, l in enumerate(lines):
            wd = sum(f.getlength(ch)+spacing*px for ch in l); cx = -wd/2 if anchor == 'mm' else 0
            cyl = (li-(len(lines)-1)/2)*px*1.05
            for ch in l:
                adv = f.getlength(ch); g = Image.new('L', (px*2, px*2), 0)
                ImageDraw.Draw(g).text((px, px), ch, font=f, fill=255, anchor='mm')
                g = g.rotate(ang+rnd.uniform(-wob, wob), Image.BICUBIC)
                lx = cx+adv/2; ly = cyl+rnd.uniform(-wob, wob)*px*.006
                a = math.radians(-ang); X = x*s.ppm*S+lx*math.cos(a)-ly*math.sin(a); Y = y*s.ppm*S+lx*math.sin(a)+ly*math.cos(a)
                lay.paste(255, (int(X-px), int(Y-px)), g); cx += adv+spacing*px
        m = np.asarray(lay.resize((s.W, s.H), Image.LANCZOS))/255.
        if wear: m = m*np.clip((s.noise(.1)-wear)*6+.5, 0, 1)
        return s.tint(m, c, k, **kw)
    def crack(s, x, y, ln, ang, c='ink', k=.7, w=.012, z=-.4):
        rnd = random.Random(int(x*91+y*37)); pts = [(x, y)]
        for i in range(int(ln/.08)):
            ang += rnd.uniform(-38, 38)*.8; x += .08*math.cos(math.radians(ang)); y += .08*math.sin(math.radians(ang)); pts.append((x, y))
            if rnd.random() < .12 and ln > .4: s.crack(x, y, ln*.35, ang+rnd.choice([-55, 55]), c, k, w*.8, z)
        return s.line(pts, w, c, k, z=z)
    def tiles(s, tw, th, joint=.02, jc='ink', jk=.6, stagger=0, cvar=.1, rvar=0, bevel=.02, z=1, alt=None, altk=.5, x0=0, y0=0, wob=0):
        """Rectangular tiles / bricks: per tile colour variation, dark joints, height."""
        yy, xx = np.mgrid[0:s.H, 0:s.W]/s.ppm; yy = yy-y0; xx = xx-x0
        if wob: xx = xx+(s.noise(.25, 2)-.5)*wob; yy = yy+(s.noise(.25, 2)-.5)*wob
        row = np.floor(yy/th).astype(int); xs = xx+(row % 2)*stagger*tw; cc = np.floor(xs/tw).astype(int)
        r = np.random.RandomState(5+s.seed); tab = r.rand(211, 197); v = tab[row % 211, cc % 197]; v2 = tab[(row*3+7) % 211, (cc*5+3) % 197]
        dx = np.minimum(xs-cc*tw, (cc+1)*tw-xs); dy = np.minimum(yy-row*th, (row+1)*th-yy); d = np.minimum(dx, dy)
        s.a = s.a*(1+(v[..., None]-.5)*2*cvar)
        if alt: s.tint((v2 < .3)*v, alt, altk)
        s.r = np.clip(s.r+(v2-.5)*rvar, .02, 1)
        j = np.clip((joint-d)/(.6/s.ppm)*.5+.5, 0, 1); s.tint(j, jc, jk, rough=.95)
        s.z = s.z+z*np.clip((d-joint*.5)/bevel, 0, 1); s.tile = (v, v2, row, cc, j)
        return s
    def save(s):
        p = os.path.join(TMP, s.name)
        Image.fromarray((np.clip(s.a, 0, 1)*255).astype(np.uint8)).save(p+'_a.png')
        Image.fromarray((np.clip(s.r, .02, 1)*255).astype(np.uint8)).save(p+'_r.png')
        z = (s.z-s.z.min())/max(1e-6, np.ptp(s.z)); Image.fromarray((z*65535).astype(np.uint16)).save(p+'_z.png')
        return p

# ------------------------------------------------------------------ geometry
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = x, y, z; return m
def R(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]; m[i, i] = c; m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def S(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])

def catmull(pts, n=4, closed=False):
    P = [np.array(p, float) for p in pts]
    if len(P) < 3 or n < 2: return P
    out = []; N = len(P)
    for i in range(N if closed else N-1):
        a, b, c, d = (P[(i-1) % N], P[i], P[(i+1) % N], P[(i+2) % N]) if closed else (P[max(0, i-1)], P[i], P[i+1], P[min(N-1, i+2)])
        for k in range(n):
            t = k/n; out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return out

STROKES = {  # stroke font on a 4x6 box, for neon
 'A': ['0,0 0,4 2,6 4,4 4,0', '0,2.4 4,2.4'], 'B': ['0,0 0,6 3,6 4,5 4,4 3,3.2 0,3.2', '3,3.2 4,2.2 4,1 3,0 0,0'], 'C': ['4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1'],
 'D': ['0,0 0,6 2.5,6 4,4.5 4,1.5 2.5,0 0,0'], 'E': ['4,6 0,6 0,0 4,0', '0,3.1 3,3.1'], 'F': ['4,6 0,6 0,0', '0,3.1 3,3.1'], 'G': ['4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1 4,2.8 2.4,2.8'],
 'H': ['0,0 0,6', '4,0 4,6', '0,3 4,3'], 'I': ['1,0 1,6'], 'J': ['4,6 4,1 3,0 1,0 0,1'], 'K': ['0,0 0,6', '4,6 0,2.6', '1.4,3.7 4,0'], 'L': ['0,6 0,0 4,0'], 'M': ['0,0 0,6 2,3 4,6 4,0'],
 'N': ['0,0 0,6 4,0 4,6'], 'O': ['1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0'], 'P': ['0,0 0,6 3,6 4,5 4,3.8 3,2.8 0,2.8'], 'Q': ['1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0', '2.4,1.6 4.2,-.4'],
 'R': ['0,0 0,6 3,6 4,5 4,3.8 3,2.8 0,2.8', '2,2.8 4,0'], 'S': ['4,5 3,6 1,6 0,5 0,4 1,3.1 3,2.9 4,2 4,1 3,0 1,0 0,1'], 'T': ['0,6 4,6', '2,6 2,0'], 'U': ['0,6 0,1 1,0 3,0 4,1 4,6'],
 'V': ['0,6 2,0 4,6'], 'W': ['0,6 1,0 2,4 3,0 4,6'], 'X': ['0,0 4,6', '0,6 4,0'], 'Y': ['0,6 2,3 4,6', '2,3 2,0'], 'Z': ['0,6 4,6 0,0 4,0'], '-': ['.6,3 3.4,3'], '!': ['1,6 1,2', '1,.3 1,0'], '?': ['0,5 1,6 3,6 4,5 4,4 2,2.8 2,1.8', '2,.3 2,0'],
 '.': ['1,.3 1,0'], '0': ['1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0'], '1': ['.5,5 1.6,6 1.6,0'], '2': ['0,5 1,6 3,6 4,5 4,4 0,0 4,0'], '4': ['3,0 3,6 0,2 4,2'], '%': ['0,0 4,6', '.6,5.4 .7,5.3', '3.3,.7 3.4,.6'], ' ': []}
NARROW = {'I': 2, '!': 2, '.': 2, '1': 2.6}

class Env:
    def __init__(s, id, cols, rows, seed=3):
        s.id, s.cols, s.rows = id, cols, rows
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.sc = bpy.context.scene; s.M = np.eye(4); s.tgt = 'room'; s.dens = 1.0; s.prims = []; s.mats = {}; s.info = dict(cols=cols, rows=rows, blocked=[]); s.pivots = {}
        s.rnd = random.Random(seed); s.t0 = time.time(); s.keep = False
    # -- state
    @contextmanager
    def at(s, x=0, y=0, z=0, ry=0, rx=0, rz=0, k=1, dens=None):
        o, od = s.M, s.dens; s.M = o@T(x, y, z)@R('y', ry)@R('x', rx)@R('z', rz)@(S(k) if not isinstance(k, tuple) else S(*k))
        if dens: s.dens = od*dens
        yield s
        s.M, s.dens = o, od
    @contextmanager
    def obj(s, name):
        """Everything inside goes to its own node, origin + axes at the current matrix."""
        o = s.tgt; s.tgt = name; s.pivots[name] = s.M.copy(); yield s; s.tgt = o
    # -- materials
    def mat(s, name, c='cream', rough=.7, metal=0, var=.1, grime=.25, bump=.06, scale=1, img=None, bumpk=.5, emit=0, coat=0, dust=.0, bdist=.02):
        if name in s.mats: return name
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; s.mats[name] = m
        bs = N['Principled BSDF']; bs.inputs['Metallic'].default_value = metal; bs.inputs['Roughness'].default_value = rough
        bs.inputs['Coat Weight'].default_value = coat; bs.inputs['Coat Roughness'].default_value = .12
        geo = N.new('ShaderNodeNewGeometry')
        def noise(sc, det=3):
            n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc*scale; n.inputs['Detail'].default_value = det; L.new(geo.outputs['Position'], n.inputs['Vector']); return n.outputs['Fac']
        def math_(op, a, b, clamp=False):
            n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L.new(v, n.inputs[i])
            return n.outputs[0]
        def scalecol(c, f):
            n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; L.new(c, n.inputs[0]); L.new(f, n.inputs['Scale']); return n.outputs[0]
        def mix(f, a, b):
            n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L.new(f, n.inputs[0]); L.new(a, n.inputs[6]); n.inputs[7].default_value = (*b, 1); return n.outputs[2]
        if img:
            uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'tex'
            def tex(sfx, cs):
                t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img+sfx, check_existing=True); t.image.colorspace_settings.name = cs; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; L.new(uv.outputs[0], t.inputs[0]); return t.outputs[0]
            c0 = tex('_a.png', 'sRGB'); rt = tex('_r.png', 'Non-Color'); L.new(rt, bs.inputs['Roughness'])
            L.new(math_('SUBTRACT', 1.6, math_('MULTIPLY', rt, 5.5), True), bs.inputs['Coat Weight']); bs.inputs['Coat IOR'].default_value = 2.7; bs.inputs['Coat Roughness'].default_value = .03   # puddles
            b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bumpk; b.inputs['Distance'].default_value = bdist; L.new(tex('_z.png', 'Non-Color'), b.inputs['Height']); L.new(b.outputs[0], bs.inputs['Normal'])
        else:
            r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*lin(c), 1); c0 = r.outputs[0]
            f = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', noise(1.7), .5), var*3.2), 1.0)
            f = math_('ADD', f, math_('MULTIPLY', math_('SUBTRACT', noise(14), .5), var*1.5)); c0 = scalecol(c0, f)
            if bump:
                b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump*3; b.inputs['Distance'].default_value = .01; L.new(noise(22, 4), b.inputs['Height']); L.new(b.outputs[0], bs.inputs['Normal'])
        if grime:
            sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
            g = math_('SUBTRACT', 1, math_('DIVIDE', sep.outputs[2], .55), True); g = math_('MULTIPLY', math_('MULTIPLY', g, math_('ADD', noise(5), .35)), grime*1.6, True)
            c0 = mix(g, c0, lin('#1c1a20'))
        L.new(c0, bs.inputs['Base Color'])
        if emit: L.new(c0, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emit
        return name
    def glow(s, name, c, strength, show=None):
        """Emissive material; `show` = colour the game sees."""
        if name in s.mats: return name
        m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; s.mats[name] = m
        bs = N['Principled BSDF']; bs.inputs['Base Color'].default_value = (*lin(c), 1); bs.inputs['Emission Color'].default_value = (*lin(c), 1); bs.inputs['Emission Strength'].default_value = strength
        m['show'] = show or c; m['light'] = c; return name
    def glass(s, name, c='#dff0ff', alpha=.2):
        """See-through pane (name it glow_glass..): light passes in the bake, the game gets an alpha blended material without the 'glow_'."""
        s.glow(name, c, 1); m = s.mats[name]; m['alpha'] = alpha; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
        t, e, x, o = (N.new('ShaderNode'+k) for k in ('BsdfTransparent', 'Emission', 'MixShader', 'OutputMaterial')); e.inputs[0].default_value = (*lin(c), 1); x.inputs[0].default_value = alpha
        L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return name
    # -- primitives
    def add(s, V, F, mat, uv=None, angle=48, sharp=None, dens=None, auto=False, normals=None):
        V = np.asarray(V, float); F = [tuple(f) for f in F]
        W = (s.M[:3, :3]@V.T).T+s.M[:3, 3]
        flip = np.linalg.det(s.M[:3, :3]) < 0
        def fn(f, P):
            n = np.zeros(3)
            for i in range(1, len(f)-1): n += np.cross(P[f[i]]-P[f[0]], P[f[i+1]]-P[f[0]])
            return n
        if auto:
            c = W.mean(0); G = []
            for k, f in enumerate(F):
                n = fn(f, W)
                if np.dot(n, W[list(f)].mean(0)-c) < 0:
                    f = f[::-1]
                    if uv: uv[k] = uv[k][::-1]
                G.append(f)
            F = G
        elif flip:
            F = [f[::-1] for f in F]
            if uv: uv = [u[::-1] for u in uv]
        N = [fn(f, W) for f in F]; U = [n/(np.linalg.norm(n)+1e-12) for n in N]
        adj = {}
        for i, f in enumerate(F):
            for v in f: adj.setdefault(v, []).append(i)
        ca = math.cos(math.radians(angle)); LN = []
        for i, f in enumerate(F):
            ln = []
            for v in f:
                n = sum((N[j] for j in adj[v] if np.dot(U[i], U[j]) > ca), np.zeros(3)); ln.append(n/(np.linalg.norm(n)+1e-12))
            LN.append(ln)
        s.prims.append(dict(V=W, F=F, N=LN, uv=uv, mat=mat, dens=dens or s.dens, tgt=s.tgt, keep=s.keep)); return s
    def box(s, x, y, z, w, h, d, mat, b=.02, tx=1, tz=1, dens=None):
        """Centre x,z; y is the BOTTOM. tx,tz scale the top."""
        b = min(b, w*.45, h*.45, d*.45); H = np.array([w, h, d])/2; V = []; idx = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for a in range(3):
                        p = np.array([sx, sy, sz], float)*H; q = p-np.array([sx, sy, sz])*b; q[a] = p[a]
                        idx[sx, sy, sz, a] = len(V)
                        if sy > 0: q[0] *= tx; q[2] *= tz
                        V.append(q+[x, y+h/2, z])
        F = []
        for a in range(3):
            o = [i for i in range(3) if i != a]
            for sg in (-1, 1):
                q = []
                for (i, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k = [0, 0, 0]; k[a] = sg; k[o[0]] = i; k[o[1]] = j; q.append(idx[(*k, a)])
                F.append(q)
            for i in (-1, 1):
                for j in (-1, 1):   # edge along a
                    k0, k1 = [0]*3, [0]*3; k0[a], k1[a] = -1, 1
                    for k in (k0, k1): k[o[0]] = i; k[o[1]] = j
                    F.append([idx[(*k0, o[0])], idx[(*k1, o[0])], idx[(*k1, o[1])], idx[(*k0, o[1])]])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): F.append([idx[sx, sy, sz, a] for a in range(3)])
        return s.add(V, F, mat, auto=True, dens=dens, angle=60)
    def quad(s, x, y, z, w, h, mat, dens=None, n=(1, 1), fn=None):
        """Picture facing +Z, centre x,y; textured 0..1; optional displacement fn(u,v)->(dx,dy,dz)."""
        nx, ny = n; V = []; F = []; UV = []
        for j in range(ny+1):
            for i in range(nx+1):
                u, v = i/nx, j/ny; d = fn(u, v) if fn else (0, 0, 0); V.append((x+(u-.5)*w+d[0], y+(v-.5)*h+d[1], z+d[2]))
        for j in range(ny):
            for i in range(nx):
                a = j*(nx+1)+i; F.append((a, a+1, a+nx+2, a+nx+1)); UV.append([(i/nx, j/ny), ((i+1)/nx, j/ny), ((i+1)/nx, (j+1)/ny), (i/nx, (j+1)/ny)])
        return s.add(V, F, mat, uv=UV, angle=80, dens=dens)
    def ground(s, x0, z0, x1, z1, y, mat, n=(1, 1), fn=None, dens=None):
        """Horizontal picture facing up; u=x, v from back to front of the painting."""
        nx, nz = n; V = []; F = []; UV = []
        for j in range(nz+1):
            for i in range(nx+1):
                X = x0+(x1-x0)*i/nx; Z = z1+(z0-z1)*j/nz; V.append((X, y+(fn(X, Z) if fn else 0), Z))
        for j in range(nz):
            for i in range(nx):
                a = j*(nx+1)+i; F.append((a, a+1, a+nx+2, a+nx+1)); UV.append([(i/nx, j/nz), ((i+1)/nx, j/nz), ((i+1)/nx, (j+1)/nz), (i/nx, (j+1)/nz)])
        return s.add(V, F, mat, uv=UV, angle=70, dens=dens)
    def lathe(s, prof, mat, seg=12, x=0, y=0, z=0, axis='y', angle=48, dens=None, wob=None, arc=1.0):
        """Profile [(r,h)..] from bottom to top round `axis`."""
        V = []; F = []; rings = []; ns = seg if arc == 1 else seg+1
        for r, h in prof:
            if r < 1e-6: rings.append([len(V)]); V.append((0, h, 0)); continue
            ring = []
            for i in range(ns):
                a = 2*math.pi*(i+.5*(arc == 1))/seg*arc; k = r*(wob(a, h) if wob else 1); ring.append(len(V)); V.append((k*math.cos(a), h, -k*math.sin(a)))
            rings.append(ring)
        for A, B in zip(rings, rings[1:]):
            for i in range(seg):
                j = (i+1) % ns
                if len(A) == 1 and len(B) == 1: continue
                if len(A) == 1: F.append((A[0], B[j], B[i]))
                elif len(B) == 1: F.append((A[i], A[j], B[0]))
                else: F.append((A[i], A[j], B[j], B[i]))
        o = s.M; s.M = s.M@T(x, y, z)@{'y': np.eye(4), 'z': R('x', 90), 'x': R('z', -90)}[axis]
        s.add(V, F, mat, angle=angle, dens=dens); s.M = o; return s
    def cyl(s, x, y, z, r, h, mat, seg=12, r2=None, axis='y', b=.015, cap=True, dens=None):
        r2 = r if r2 is None else r2; b = min(b, r*.4, h*.4, max(r2, 1e-3)*.4); p = []
        if b > 0: p = [(r-b, 0), (r, b), (r2, h-b), (r2-b, h)]
        else: p = [(r, 0), (r2, h)]
        if cap: p = [(0, 0)]+p+[(0, h)]
        return s.lathe(p, mat, seg, x, y, z, axis, angle=50, dens=dens)
    def ball(s, x, y, z, r, mat, seg=12, rings=7, sy=1, sz=1, wob=None, lo=0, hi=1, dens=None):
        p = [(r*math.sin(math.pi*(1-t))*1.0, -r*sy*math.cos(math.pi*t)) for t in np.linspace(lo, hi, rings+1)]
        p = [(max(0, a) if a > 1e-5 else 0, b) for a, b in p]
        with s.at(x, y, z, k=(1, 1, sz)): s.lathe(p, mat, seg, angle=80, wob=wob, dens=dens)
        return s
    def tube(s, pts, r, mat, seg=6, n=1, closed=False, dens=None, caps=True):
        P = catmull(pts, n, closed) if n > 1 else [np.array(p, float) for p in pts]
        N = len(P); V = []; F = []; up = None
        for i in range(N):
            a, b = (P[(i-1) % N], P[(i+1) % N]) if closed else (P[max(0, i-1)], P[min(N-1, i+1)])
            t = b-a; t /= np.linalg.norm(t)+1e-9
            if up is None: up = np.array([0, 1., 0]) if abs(t[1]) < .9 else np.array([1., 0, 0])
            sd = np.cross(t, up); sd /= np.linalg.norm(sd)+1e-9; up = np.cross(sd, t)
            rr = r(i/(N-1)) if callable(r) else r
            for k in range(seg): a_ = 2*math.pi*k/seg; V.append(P[i]+rr*(math.cos(a_)*sd+math.sin(a_)*up))
        for i in range(N if closed else N-1):
            for k in range(seg): a, b = i*seg+k, i*seg+(k+1) % seg; c, d = ((i+1) % N)*seg+(k+1) % seg, ((i+1) % N)*seg+k; F.append((a, d, c, b))
        if caps and not closed: F.append(tuple(range(seg))); F.append(tuple((N-1)*seg+k for k in range(seg))[::-1])
        return s.add(V, F, mat, angle=65, dens=dens or s.dens*.7)
    def prism(s, pts, d, mat, x=0, y=0, z=0, b=0, dens=None):
        """2D outline (ccw, xy) extruded towards +Z from z."""
        if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])) < 0: pts = pts[::-1]
        n = len(pts); V = [(px+x, py+y, z) for px, py in pts]+[(px+x, py+y, z+d) for px, py in pts]
        F = [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
        return s.add(V, F, mat, angle=35, dens=dens)
    def neon(s, text, x, y, z, h, mat, r=.022, backs=None, gap=1.6):
        """Neon tubing text centred on x, facing +Z. Returns width."""
        k = h/6; w = sum(NARROW.get(c, 4)+gap for c in text)-gap; cx = -w/2
        for ch in text:
            for st in STROKES[ch]:
                P = [np.array([(cx+float(a))*k+x, float(b)*k+y, z]) for a, b in (p.split(',') for p in st.split())]; run = [P[0]]
                for i in range(1, len(P)):
                    run.append(P[i])
                    if i == len(P)-1 or np.dot(P[i]-P[i-1], P[i+1]-P[i]) < .1*np.linalg.norm(P[i]-P[i-1])*np.linalg.norm(P[i+1]-P[i]): s.tube(run, r, mat, seg=5); run = [P[i]]      # sharp corners start a new tube
            cx += NARROW.get(ch, 4)+gap
        return w*k
    # -- lights
    def light(s, kind, pos, power, c='cream', size=.3, to=None, spot=60, blend=.6):
        l = bpy.data.lights.new('l', kind); l.energy = power; l.color = lin(c); o = bpy.data.objects.new('l', l); s.sc.collection.objects.link(o)
        p = Vector((pos[0], -pos[2], pos[1])); o.location = p
        if kind == 'AREA': l.size = size
        elif kind == 'SUN': l.angle = math.radians(size)
        else: l.shadow_soft_size = size
        if kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = blend
        if to is not None: o.rotation_euler = (Vector((to[0], -to[2], to[1]))-p).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = False; return o
    def card(s, x, y, z, w, h, paint, k=1.0, ry=0, rx=0):
        """Something out of frame that only shiny things can see (puddle reflections)."""
        p = Paint(s.id+'_card', 4, 4*h/w, 300, '#0b1c24'); paint(p); f = p.save()+'_a.png'; m = bpy.data.materials.new('card'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); nt.links.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = k; nt.links.new(e.outputs[0], o.inputs[0])
        M = s.M@T(x, y, z)@R('y', ry)@R('x', rx); V = [(M@np.array([a*w/2, b*h/2, 0, 1]))[:3] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me = bpy.data.meshes.new('card'); me.from_pydata([(v[0], -v[2], v[1]) for v in V], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m)
        ob = bpy.data.objects.new('card', me); s.sc.collection.objects.link(ob); ob.visible_camera = ob.visible_diffuse = ob.visible_shadow = ob.visible_transmission = False
    def world(s, c, k):
        w = bpy.data.worlds.new('w'); w.use_nodes = True; s.sc.world = w; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*lin(c), 1); b.inputs[1].default_value = k
    # -- meshes
    def mesh(s, name, prims, faces=None):
        """faces: list of (prim, face index). Returns object with uv layers tex + bake."""
        if faces is None: faces = [(p, i) for p in prims for i in range(len(p['F']))]
        vm = {}; V = []; F = []; N = []; UV = []; MI = []; mats = []; dens = []
        for p, i in faces:
            f = []
            for v in p['F'][i]:
                k = (id(p), v)
                if k not in vm: vm[k] = len(V); w = p['V'][v]; V.append((w[0], -w[2], w[1]))
                f.append(vm[k])
            F.append(f); N += [(n[0], -n[2], n[1]) for n in p['N'][i]]; UV += (p['uv'][i] if p['uv'] else [(0, 0)]*len(f))
            if p['mat'] not in mats: mats.append(p['mat'])
            MI.append(mats.index(p['mat'])); dens.append(p['dens'])
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.uv_layers.new(name='tex'); me.uv_layers['tex'].data.foreach_set('uv', np.array(UV, float).ravel())
        for m in mats: me.materials.append(s.mats[m])
        me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.normals_split_custom_set(N); me.update()
        o = bpy.data.objects.new(name, me); s.sc.collection.objects.link(o); o['x'] = 1; return o, faces, dens
    def cycles(s, spp):
        c = s.sc; c.render.engine = 'CYCLES'; c.cycles.device = 'CPU'; c.cycles.samples = spp; c.cycles.use_adaptive_sampling = True; c.cycles.adaptive_threshold = .02
        c.cycles.max_bounces = 6; c.cycles.diffuse_bounces = 4; c.cycles.glossy_bounces = 3; c.cycles.caustics_reflective = False; c.cycles.caustics_refractive = False; c.cycles.sample_clamp_indirect = 4; c.cycles.sample_clamp_direct = 0
        c.cycles.use_denoising = True; c.cycles.denoiser = 'OPENIMAGEDENOISE'; c.render.threads_mode = 'AUTO'; c.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in c.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    def camera(s, az=45, el=42, dist=None, look=None, fov=35):
        look = look or s.info['look']; dist = dist or s.info.get('dist', 14)
        a, e = math.radians(az), math.radians(el); p = Vector((look[0]+dist*math.cos(e)*math.sin(a), look[1]+dist*math.sin(e), look[2]+dist*math.cos(e)*math.cos(a)))
        o = bpy.data.objects.get('cam')
        if not o: o = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.sc.collection.objects.link(o)
        o.data.sensor_fit = 'VERTICAL'; o.data.angle = math.radians(fov); o.data.clip_end = 200
        o.location = (p.x, -p.z, p.y); d = Vector((look[0]-p.x, -(look[2]-p.z), look[1]-p.y)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); s.sc.camera = o; return o
    # final look: exposure, soft shoulder, a touch of saturation; shared by preview and bake
    def grade(s, a):
        a = np.clip(np.asarray(a, dtype=np.float32), 0, None)*getattr(s, 'exposure', 1.0)
        lum = (a@np.array([.2126, .7152, .0722], np.float32))[..., None]; a = np.clip(lum+(a-lum)*getattr(s, 'sat', 1.08), 0, None)
        lum = (a@np.array([.2126, .7152, .0722], np.float32))[..., None]; t = np.clip((lum-.9)/4, 0, 1)**.6*.5; a = a*(1-t)+t*a.max(-1, keepdims=True)*np.array(getattr(s, 'hot', (1, .86, .62)), np.float32)*.9      # hot things go creamy, not neon yellow (E.hot changes that)
        k = .55; a = np.where(a > k, k+(1-k)*(1-np.exp(-(a-k)/(1-k))), a)
        lift = getattr(s, 'lift', None)
        if lift: a = a+np.array(lin(lift[0]))*lift[1]*np.clip(1-a*4, 0, 1)
        return np.clip(l2s(a), 0, 1)
    def preview(s, path, spp=36, size=(940, 760), az=45, el=42, dist=None, look=None, fov=35):
        s.cycles(spp); s.camera(az, el, dist, look, fov)
        if not getattr(s, 'pv', None): s.pv = s.mesh('pv', s.prims)[0]
        r = s.sc.render; r.resolution_x, r.resolution_y = size; r.film_transparent = True; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = os.path.join(TMP, s.id+'_pv.exr')
        bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); a = np.zeros(size[0]*size[1]*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size[1], size[0], 4)[::-1]; bpy.data.images.remove(im)
        g = s.grade(a[..., :3]); al = np.clip(a[..., 3:], 0, 1); g = g*al+(1-al)*np.array(rgb8(s.info['sky']))/255.
        Image.fromarray((g*255).astype(np.uint8)).save(path, quality=88); print('preview', path, '%.0fs' % (time.time()-s.t0), 'tris', sum(len(f)-2 for p in s.prims for f in p['F']), flush=True)
    # -- visibility culling
    def visible(s, prims):
        V = []; F = []; own = []; b = 0
        for p in prims:
            if s.mats[p['mat']].get('alpha'): continue      # glass hides nothing
            V += [tuple(v) for v in p['V']]; F += [tuple(i+b for i in f) for f in p['F']]; b += len(p['V'])
        bvh = BVHTree.FromPolygons(V, F); D = s.info.get('dist', 14); L = s.info['look']; cams = []
        for d in (D, D*.6):
            for el in (28, 42, 58):
                for az in (0, 22, 45, 68, 90):
                    a, e = math.radians(az), math.radians(el); cams.append(np.array([L[0]+d*math.cos(e)*math.sin(a), L[1]+d*math.sin(e), L[2]+d*math.cos(e)*math.cos(a)]))
        cams.sort(key=lambda c: random.Random(c[0]).random()); C = np.array(cams); out = []; tot = 0
        for p in prims:
            for i, f in enumerate(p['F']):
                tot += 1; P = p['V'][list(f)]; c = P.mean(0); n = np.zeros(3)
                for k in range(1, len(f)-1): n += np.cross(P[k]-P[0], P[k+1]-P[0])
                A = np.linalg.norm(n); n /= A+1e-12
                if p['keep']: out.append((p, i)); continue
                fc = C[(C-c)@n > 1e-3]
                if not len(fc): continue
                pts = [c]+[c+(q-c)*.93 for q in P]
                if A > .1:
                    pts += [c+(q-c)*.5 for q in P]
                    if len(f) == 4: pts += [P[0]+(P[1]-P[0])*u+(P[3]-P[0])*v for u in np.linspace(.06, .94, 7) for v in np.linspace(.06, .94, 7)]
                hit = False
                for q in pts:
                    o = Vector(q+n*.0015)
                    for cm in fc:
                        d = Vector(cm)-o; L_ = d.length; r = bvh.ray_cast(o, d, L_-.01)
                        if r[0] is None: hit = True; break
                    if hit: break
                if hit: out.append((p, i))
        print('visible %d / %d faces' % (len(out), tot), flush=True); return out
    # -- bake + export
    def bake(s, spp=128, res=2048, q=90, margin=3):
        glow = [p for p in s.prims if p['mat'].startswith('glow_')]; solid = [p for p in s.prims if not p['mat'].startswith('glow_')]
        if getattr(s, 'pv', None): bpy.data.objects.remove(s.pv); s.pv = None
        vis = s.visible(s.prims); vs = {(id(p), i) for p, i in vis}; faces = [(p, i) for p, i in vis if not p['mat'].startswith('glow_')]
        hidden = [(p, i) for p in solid for i in range(len(p['F'])) if (id(p), i) not in vs]
        print('meshing %.0fs' % (time.time()-s.t0), flush=True); ob, faces, dens = s.mesh('bake', None, faces); s.mesh('hidden', None, hidden) if hidden else 0; s.mesh('glow', glow) if glow else 0
        me = ob.data; me.uv_layers.new(name='bake'); me.uv_layers.active = me.uv_layers['bake']; me.uv_layers['bake'].active_render = False
        bpy.context.view_layer.objects.active = ob
        for o in s.sc.objects: o.select_set(o == ob)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(44), island_margin=0, area_weight=.2, scale_to_bounds=False); print('unwrapped %.0fs' % (time.time()-s.t0), flush=True); bpy.ops.object.mode_set(mode='OBJECT')
        uvl = me.uv_layers['bake'].data; a = np.zeros(len(uvl)*2, np.float32); uvl.foreach_get('uv', a); a = pack(a.reshape(-1, 2).astype(float), me, faces, dens, margin/res); uvl.foreach_set('uv', a.ravel().astype(np.float32))
        k = 0; ta = 0; wa = 0
        for (p, i) in faces:
            n = len(p['F'][i]); q_ = a[k:k+n]; k += n; P = p['V'][list(p['F'][i])]
            ta += abs(sum(np.cross(q_[j]-q_[0], q_[j+1]-q_[0]) if False else (q_[j]-q_[0])[0]*(q_[j+1]-q_[0])[1]-(q_[j]-q_[0])[1]*(q_[j+1]-q_[0])[0] for j in range(1, n-1)))/2
            wa += np.linalg.norm(sum(np.cross(P[j]-P[0], P[j+1]-P[0]) for j in range(1, n-1)))/2
        print('atlas fill %.0f%%, %.0f m2, avg %.0f px/m, packed %.0fs' % (ta*100, wa, math.sqrt(ta/wa)*res, time.time()-s.t0), flush=True)
        ims = {}
        def run(kind, spp, **kw):
            im = bpy.data.images.new('b'+kind, res, res, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; ims[kind] = im
            for sl in me.materials:
                nt = sl.node_tree; n = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = im; nt.nodes.active = n
                u = nt.nodes.get('BUV') or nt.nodes.new('ShaderNodeUVMap'); u.name = 'BUV'; u.uv_map = 'bake'; nt.links.new(u.outputs[0], n.inputs[0])
            s.cycles(spp); b = s.sc.render.bake; b.margin = 6; b.margin_type = 'EXTEND'; b.view_from = 'ACTIVE_CAMERA'; s.camera()
            s.sc.cycles.use_denoising = False
            for o in s.sc.objects: o.select_set(o == ob)
            bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type=kind, **kw)
            v = np.zeros(res*res*4, np.float32); im.pixels.foreach_get(v); print('baked', kind, '%.0fs' % (time.time()-s.t0), flush=True); return v.reshape(res, res, 4)[..., :3]
        C = run('COMBINED', spp); A = run('DIFFUSE', 4, pass_filter={'COLOR'}); N = run('NORMAL', 4)
        np.savez(os.path.join(TMP, s.id+'_raw.npz'), C=C, A=A, N=N)
        C = denoise(C, A, N*2-1); img = s.grade(C)[::-1]
        pil = Image.fromarray((img*255+.5).astype(np.uint8)); pil.save(os.path.join(TMP, s.id+'_atlas.png')); buf = io.BytesIO(); pil.save(buf, 'WEBP', quality=q, method=6); s.export(faces, a, [f for f in vis if f[0]['mat'].startswith('glow_')], buf.getvalue())
    def export(s, faces, uv, glow, tex):
        groups = {}; k = 0
        for p, i in faces:
            n = len(p['F'][i]); groups.setdefault((p['tgt'], '#'), []).append((p, i, uv[k:k+n])); k += n
        for p, i in glow: groups.setdefault((p['tgt'], p['mat']), []).append((p, i, None))
        B = bytearray(); acc = []; bv = []; meshes = {}; tris = 0
        def view(data, target=None):
            while len(B) % 4: B.append(0)
            bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(data), **({'target': target} if target else {}))); B.extend(data); return len(bv)-1
        matn = {'#': 0}; mats = [dict(name='baked', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=1), extensions=dict(KHR_materials_unlit={}))]
        nodes = {}
        for (tg, mt), fs in groups.items():
            # glow parts of the room become their own node
            nm = tg if mt == '#' or tg not in ('room', 'floor') else 'room_'+mt
            pv = s.pivots.get(tg, np.eye(4)); inv = np.linalg.inv(pv); vm = {}; P = []; Nn = []; Uu = []; I = []; big = tg in ('room', 'floor')
            for p, i, u in fs:
                idx = []
                for j, v in enumerate(p['F'][i]):
                    n = p['N'][i][j]; w = inv[:3, :3]@p['V'][v]+inv[:3, 3]; nl = inv[:3, :3]@n; nl = nl/(np.linalg.norm(nl)+1e-12)
                    key = (*np.round(w, 4), *np.round(nl, 2), *(np.round(u[j], 5) if u is not None else ()))
                    if key not in vm: vm[key] = len(P); P.append(w); Nn.append(nl); Uu.append((u[j][0], 1-u[j][1]) if u is not None else (0, 0))
                    idx.append(vm[key])
                for j in range(1, len(idx)-1): I += [idx[0], idx[j], idx[j+1]]
            P = np.array(P); tris += len(I)//3; sc = float(np.abs(P).max())*1.0001; q = np.zeros((len(P), 4), np.int16); q[:, :3] = np.round(P/sc*32767)
            nq = np.zeros((len(P), 4), np.int8); nq[:, :3] = np.round(np.array(Nn)*127); at = {}
            def accessor(arr, ct, ty, norm, mm=False):
                d = dict(bufferView=view(arr.tobytes(), 34962), componentType=ct, count=len(arr), type=ty, normalized=norm); bv[-1]['byteStride'] = arr.dtype.itemsize*arr.shape[1]
                if mm: d['min'] = [int(x) for x in arr[:, :3].min(0)]; d['max'] = [int(x) for x in arr[:, :3].max(0)]
                acc.append(d); return len(acc)-1
            at['POSITION'] = accessor(q, 5122, 'VEC3', True, True); at['NORMAL'] = accessor(nq, 5120, 'VEC3', True)
            if mt == '#': at['TEXCOORD_0'] = accessor(np.round(np.clip(np.array(Uu), 0, 1)*65535).astype(np.uint16), 5123, 'VEC2', True)
            ia = np.array(I, np.uint32 if len(P) > 65535 else np.uint16); acc.append(dict(bufferView=view(ia.tobytes(), 34963), componentType=5125 if len(P) > 65535 else 5123, count=len(I), type='SCALAR'))
            if mt not in matn:
                m = s.mats[mt]; matn[mt] = len(mats); al = m.get('alpha'); mats.append(dict(name=mt[5:] if al else mt, pbrMetallicRoughness=dict(baseColorFactor=[*[round(x, 4) for x in lin(m['show'])], al or 1], metallicFactor=0, roughnessFactor=1), extensions=dict(KHR_materials_unlit={}), **(dict(alphaMode='BLEND') if al else {})))
            nodes.setdefault(nm, dict(pv=pv, prims=[])); nodes[nm]['prims'].append((dict(attributes=at, indices=len(acc)-1, material=matn[mt]), sc))
        J = dict(asset=dict(version='2.0', generator='oopsularity env_lib'), extensionsUsed=['KHR_materials_unlit', 'KHR_mesh_quantization', 'EXT_texture_webp'], extensionsRequired=['KHR_mesh_quantization', 'EXT_texture_webp'], scene=0, scenes=[dict(name=s.id, nodes=[])], nodes=[], meshes=[], materials=mats)
        for nm, d in nodes.items():
            M = Matrix([list(r) for r in d['pv']]); q = M.to_quaternion(); t = M.to_translation(); kids = []
            simple = len(d['prims']) == 1
            for j, (pr, sc) in enumerate(d['prims']):
                J['meshes'].append(dict(name=nm, primitives=[pr])); nd = dict(name=nm if simple else nm+'_%d' % j, mesh=len(J['meshes'])-1, scale=[sc]*3)
                if simple: nd.update(translation=[round(x, 5) for x in t], rotation=[round(x, 6) for x in (q.x, q.y, q.z, q.w)]); J['nodes'].append(nd); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
                else: J['nodes'].append(nd); kids.append(len(J['nodes'])-1)
            if not simple: J['nodes'].append(dict(name=nm, children=kids, translation=[round(x, 5) for x in t], rotation=[round(x, 6) for x in (q.x, q.y, q.z, q.w)])); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
        iv = view(tex); J['images'] = [dict(name=s.id, mimeType='image/webp', bufferView=iv)]; J['samplers'] = [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]; J['textures'] = [dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=0)))]
        while len(B) % 4: B.append(0)
        J['bufferViews'] = bv; J['accessors'] = acc; J['buffers'] = [dict(byteLength=len(B))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
        out = os.path.join(ROOT, 'assets', 'env', s.id+'.glb')
        with open(out, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 12+8+len(js)+8+len(B))+struct.pack('<II', len(js), 0x4E4F534A)+js+struct.pack('<II', len(B), 0x004E4942)+bytes(B))
        with open(out[:-4]+'.json', 'w') as f: json.dump({k: v for k, v in s.info.items()}, f)
        print('wrote %s %.0f KB (tex %.0f KB) %d tris, nodes: %s, %.0fs' % (out, os.path.getsize(out)/1024, len(tex)/1024, tris, ' '.join(nodes), time.time()-s.t0), flush=True)
    def main(s):
        """env_x.py            quick path-traced preview;   env_x.py bake [spp]   the real thing"""
        a = sys.argv[1:]
        if a and a[0] == 'bake': s.bake(int(a[1]) if len(a) > 1 else 160, int(a[2]) if len(a) > 2 else 2048)
        else:
            for az in ([int(x) for x in a] or [45]): s.preview(os.path.join(TMP, '%s_pv%d.jpg' % (s.id, az)), az=az)

def pack(uv, me, faces, dens, gap):
    """Islands -> true world scale x density -> tightest rectangle -> skyline packing, biggest scale that fits."""
    vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); key = {}; par = list(range(len(faces)))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    st = np.cumsum([0]+[len(p['F'][i]) for p, i in faces])
    for f in range(len(faces)):
        n = st[f+1]-st[f]
        for k in range(n):        # faces belong together when they share an edge with equal uvs
            l0, l1 = st[f]+k, st[f]+(k+1) % n; q = tuple(sorted(((vi[l0], *np.round(uv[l0], 5)), (vi[l1], *np.round(uv[l1], 5)))))
            if q in key: par[find(f)] = find(key[q])
            else: key[q] = f
    isl = {}
    for f in range(len(faces)): isl.setdefault(find(f), []).append(f)
    out = np.zeros_like(uv); R_ = []
    for fs in isl.values():
        L = np.concatenate([np.arange(st[f], st[f+1]) for f in fs]); P = uv[L]; wa = ta = 0
        for f in fs:
            p, i = faces[f]; W = p['V'][list(p['F'][i])]; q = uv[st[f]:st[f+1]]
            for j in range(1, len(q)-1): c = np.cross(W[j]-W[0], W[j+1]-W[0]); wa += np.linalg.norm(c); e, g = q[j]-q[0], q[j+1]-q[0]; ta += abs(e[0]*g[1]-e[1]*g[0])
        P = (P-P.mean(0))*math.sqrt(wa/max(ta, 1e-14))*dens[fs[0]]; best = None
        for d in range(0, 90, 3):
            t = math.radians(d); c, s = math.cos(t), math.sin(t); Q = P@np.array([[c, -s], [s, c]]); w, h = np.ptp(Q, 0)
            if best is None or w*h < best[0]*.999: best = (w*h, Q)
        e = P[1]-P[0]; t = math.atan2(e[1], e[0]); c, s = math.cos(-t), math.sin(-t); Q = P@np.array([[c, s], [-s, c]])
        if np.prod(np.ptp(Q, 0)) <= best[0]*1.001: best = (0, Q)
        Q = best[1]-best[1].min(0); w, h = np.ptp(Q, 0)
        if h > w: Q = np.stack([Q[:, 1], w-Q[:, 0]], 1); w, h = h, w
        R_.append((w, h, L, Q))
    R_.sort(key=lambda r: (-r[1], -r[0]))
    def attempt(k):
        sky = [[0, 0, 1.0]]; pos = []       # x, y, width
        for w, h, _, _ in R_:
            bw, bh = w*k+gap, h*k+gap; bst = None
            for (rw, rh, rot) in ((bw, bh, 0), (bh, bw, 1)):
                for i in range(len(sky)):
                    x = sky[i][0]
                    if x+rw > 1: break
                    y = 0; j = i; rem = rw
                    while rem > 1e-9: y = max(y, sky[j][1]); rem -= sky[j][2]; j += 1
                    if y+rh <= 1 and (bst is None or (y+rh, x) < bst[:2]): bst = (y+rh, x, y, i, rw, rh, rot)
            if bst is None: return None
            _, x, y, i, rw, rh, rot = bst; pos.append((x, y, rot)); new = [x, y+rh, rw]; j = i; end = x+rw
            while j < len(sky) and sky[j][0]+sky[j][2] <= end+1e-9: j += 1
            tail = []
            if j < len(sky) and sky[j][0] < end: tail = [[end, sky[j][1], sky[j][0]+sky[j][2]-end]]; j += 1
            sky[i:j] = [new]+tail
            q = max(0, i-1)
            while q < len(sky)-1 and q <= i+1:
                if abs(sky[q][1]-sky[q+1][1]) < 1e-9: sky[q][2] += sky[q+1][2]; del sky[q+1]
                else: q += 1
        return pos
    hi = math.sqrt(1/sum(r[0]*r[1] for r in R_)); lo = hi*.4; pos = attempt(lo)
    for _ in range(9):
        m = (lo+hi)/2; r = attempt(m)
        if r: lo, pos = m, r
        else: hi = m
    if '-v' in sys.argv: print([(round(w, 1), round(h, 1), faces[0][0]['mat'] and me.materials[me.polygons[int(np.searchsorted(st, L[0], 'right')-1)].material_index].name, len(L)) for w, h, L, Q in sorted(R_, key=lambda r: -r[0]*r[1])[:14]])
    print('%d islands, %.0f px/m at density 1' % (len(R_), lo*2048), flush=True)
    for (w, h, L, Q), (x, y, rot) in zip(R_, pos):
        q = Q*lo
        if rot: q = np.stack([h*lo-q[:, 1], q[:, 0]], 1)
        out[L] = q+[x+gap/2, y+gap/2]
    return out

def denoise(C, A, N):
    """OIDN on the atlas through the compositor, guided by baked albedo and normals."""
    sc = bpy.data.scenes.new('dn'); H, W = C.shape[:2]
    ng = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); sc.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); dn = ng.nodes.new('CompositorNodeDenoise'); out = ng.nodes.new('NodeGroupOutput')
    for name, arr in (('Image', C), ('Albedo', A), ('Normal', N)):
        im = bpy.data.images.new('dn_'+name, W, H, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; v = np.ones((H, W, 4), np.float32); v[..., :3] = arr; im.pixels.foreach_set(v.ravel())
        p = os.path.join(TMP, 'dn_%s.exr' % name); im.filepath_raw = p; im.file_format = 'OPEN_EXR'; im.save(); im2 = bpy.data.images.load(p); im2.colorspace_settings.name = 'Non-Color'
        n = ng.nodes.new('CompositorNodeImage'); n.image = im2; ng.links.new(n.outputs[0], dn.inputs[name])
    ng.links.new(dn.outputs[0], out.inputs[0]); r = sc.render; r.resolution_x, r.resolution_y = W, H; r.engine = 'BLENDER_WORKBENCH' if False else 'CYCLES'; sc.cycles.samples = 1
    sc.camera = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(sc.camera); r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = os.path.join(TMP, 'dn_out.exr'); r.use_compositing = True; r.compositor_device = 'CPU'; r.compositor_denoise_device = 'CPU'
    bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(r.filepath); v = np.zeros(W*H*4, np.float32); im.pixels.foreach_get(v); print('denoised', flush=True); return v.reshape(H, W, 4)[..., :3]
