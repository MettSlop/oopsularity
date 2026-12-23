"""Crumb, the AI, in six ever larger kitchen appliances. Static node trees: `screen`, `plug`, spin_* (about Z), spinY_* (about Y), arm_L / arm_R, toast_*."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars_kit import *
CR, MI, MU, TO, INK, NI, TE, TP, CB = 'cream', 'mint', 'mustard', 'tomato', 'ink', 'night', 'teal', 'tape', 'cardboard'
STEEL, DK = '#8f9aa0', '#2c2932'
def B(c, h, r, cc, m=2, R=None, mat='vinyl', sub=0):
    """Rounded box; thin or tiny ones become plain boxes to save triangles."""
    if min(h) < .0075 or max(h) < .032:
        s = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); v, t, n = [], [], []
        for a in range(3):
            for g in (-1, 1):
                f = s[s[:, a] == g]; i = len(v); v += list(f * h); n += [g * np.eye(3)[a]] * 4; t += [(i, i + 1, i + 3), (i, i + 3, i + 2)]
        return fix_winding(Part(v, t, n, cc, mat=mat)).xf(np.eye(3) if R is None else R, c)
    return rbox(c, h, r, cc, None, m, R, mat, sub)
def cyl(r, y0, y1, c, seg=14, mat='vinyl', bev=.006, r1=None):
    r1 = r if r1 is None else r1; return lathe([(0, y0), (r - bev, y0), (r, y0 + bev), (r1, y1 - bev), (r1 - bev, y1), (0, y1)], seg, c, mat=mat)
def disc(r, d, c, seg=16, mat='vinyl', bev=.005): return cyl(r, -d, d, c, seg, mat, bev).xf(rot(90))  # faces +Z
def ring(r0, r1, d, c, seg=18, mat='vinyl', arc_=(0, 360)):
    b = min(d, (r1 - r0) / 2) * .7; return lathe([(r0, -d), (r1 - b, -d), (r1, -d + b), (r1, d - b), (r1 - b, d), (r0 + b, d), (r0, d - b), (r0, -d)], seg, c, mat=mat, a0=arc_[0], a1=arc_[1]).xf(rot(90))
def P(parts, T=(0, 0, 0), R=np.eye(3), s=1.0):
    for p in parts: p.xf(np.asarray(R) * s, T)
    return parts
def extrude(pts, d, c, side=None, bev=.006, mat='vinyl'):
    """Star-shaped outline, thickness 2d, small bevel, facing +Z."""
    q = np.array(pts, float); a = (np.roll(q, -1, 0) - q); ar = (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum(); q = q if ar > 0 else q[::-1]; n = len(q)
    t = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0)); nr = np.stack([t[:, 1], -t[:, 0]], 1); v, nn, T, C = [], [], [], []
    def loop(off, z, nz): i = len(v); [(v.append((*(q[k] + nr[k] * off), z)), nn.append(unit(vec(*(nr[k] * (1 - abs(nz))), nz)))) for k in range(n)]; return i
    def strip(i, j, cc): [(T.extend([(i + k, i + (k + 1) % n, j + (k + 1) % n), (i + k, j + (k + 1) % n, j + k)]), C.extend([col(cc)] * 2)) for k in range(n)]
    A, B_ = loop(0, -d + bev, 0), loop(0, d - bev, 0); strip(A, B_, side or c)
    for s in (1, -1):
        e = loop(0, s * (d - bev), .0 * s); f = loop(-bev, s * d, s * .85); strip(*((e, f) if s > 0 else (f, e)), side or c); m = len(v); v.append((*q.mean(0), s * d)); nn.append(vec(0, 0, s))
        for k in range(n): T.append((m, f + k, f + (k + 1) % n)[::s]); C.append(col(c))
    return fix_winding(Part(v, T, nn, np.array(C), mat=mat))
def toast(s=1.0, bite=False):
    o = [(-.075, -.08), (.075, -.08), (.078, .03), (.095, .052), (.088, .085), (.055, .10), (0, .104), (-.055, .10), (-.088, .085), (-.095, .052), (-.078, .03)]
    if bite: o = o[:3] + [(.070, .040), (.045, .045), (.040, .070), (.016, .078), (.012, .104)] + o[7:]
    p = extrude(o, .018, '#e8b46a', '#a8622c', .008); q = extrude(np.array(o) * .72 + [0, .004], .0195, '#f0c988', '#e8b46a', .002); return P([p, q], s=s)
def fork(l=.16, s=1.0):
    q = [tube([(0, 0, 0), (0, l, 0)], [.011, .008], TP, None, 6, .5, mat='metal', up=(0, 0, 1)), B((0, l + .018, 0), (.026, .018, .005), .005, TP, 1, mat='metal')]
    return P(q + [B((x, l + .06, 0), (.0048, .034, .0042), .004, TP, 1, mat='metal') for x in (-.021, -.007, .007, .021)], s=s)
def spoon(l=.16, s=1.0): return P([tube([(0, 0, 0), (0, l, 0)], [.011, .008], TP, None, 6, .5, mat='metal', up=(0, 0, 1)), sphere((0, l + .042, 0), (.034, .048, .012), TP, None, 9, 5, 'metal')], s=s)
def spatula(l=.17, s=1.0): return P([tube([(0, 0, 0), (0, l * .55, 0)], .013, TO, None, 7), tube([(0, l * .5, 0), (0, l, 0)], .007, TP, None, 6, mat='metal'), B((0, l + .05, 0), (.045, .055, .006), .006, INK, 1)] + [B((x, l + .055, .004), (.006, .034, .004), .003, STEEL, 1) for x in (-.021, 0, .021)], s=s)
def whisk(l=.15, s=1.0):
    q = [tube([(0, 0, 0), (0, l, 0)], .014, MI, None, 7)]
    for a in (0, 60, 120): c, d = np.cos(np.radians(a)), np.sin(np.radians(a)); q.append(tube([(x * c, l + y, x * d) for x, y in ((0, 0), (.032, .05), (.036, .095), (0, .125), (-.036, .095), (-.032, .05), (0, 0))], .0042, TP, None, 4, mat='metal', n=1, up=(-d, .01, c), caps=False))
    return P(q, s=s)
def arm(side, tool, L=.13, r=.014, c=INK, bend=.05, a=35, s=1.0):
    """Bendy hose with a piece of cutlery for a hand, from the origin outwards."""
    u = [vec(0, 0, 0), vec(side * L * .55, -bend, .02), vec(side * L, bend * .2, .05)]; q = [tube(u, r, c, None, 7, n=4), disc(r * 1.9, r * .7, STEEL, 12, 'metal').xf(rot(0, 90 * side, 0))]
    return q + P(tool, u[-1], rot(12, 0, -side * a)) + [sphere(u[-1], r * 1.5, c, None, 10, 6)]
def knob(r, c=INK, mark=MU): return [ring(0, r * 1.28, .006, TP, 16, 'metal'), lathe([(0, 0), (r, 0), (r * .86, .026), (r * .7, .032), (0, .032)], 14, c).xf(rot(90)), B((0, r * .42, .034), (r * .12, r * .42, .004), .003, mark, 1)]
def fan(r, n=5, c=MI):
    q = [lathe([(0, .0), (r * .24, 0), (r * .22, .03), (r * .10, .045), (0, .048)], 12, MU).xf(rot(90))]
    for i in range(n): b = extrude([(-.10 * r, .12 * r), (.12 * r, .12 * r), (.42 * r, .55 * r), (.32 * r, .90 * r), (-.02 * r, .95 * r), (-.22 * r, .6 * r)], .005, c, None, .002); q += P([b], (0, 0, .012), rot(0, 0, 360 / n * i) @ rot(0, 22, 0))
    return q
def grille(r, n=3, c=TP): return [ring(r, r * 1.10, .022, c, 18, 'metal')] + [tube([vec(np.cos(a) * r * 1.03, np.sin(a) * r * 1.03, .030), vec(0, 0, .050), vec(-np.cos(a) * r * 1.03, -np.sin(a) * r * 1.03, .030)], .005, c, None, 4, mat='metal', n=2) for a in np.pi * (np.arange(n) + .5) / n]
def tapeX(x, y, z, l, w, a=0, c=TP, R=np.eye(3)): return B((x, y, z), (l, w, .0035), .003, c, 1, R=np.asarray(R) @ rot(0, 0, a))
def band(w, d, r, y, h, c=TP, off=.004, tilt=0, mat='vinyl'):
    """Tape or strap around a rounded box of half-size w,d."""
    q = []; 
    for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, 4)): q.append((cx * (w - r) + np.cos(a) * (r + off), cz * (d - r) + np.sin(a) * (r + off), np.cos(a), np.sin(a)))
    q = np.array(q); n = len(q); v = [(x, y + s * h + tilt * x, z) for x, z, _, _ in q for s in (-1, 1)]; nn = [(a, 0, b) for _, _, a, b in q for s in (-1, 1)]; T = []
    for i in range(n): a, b = 2 * i, 2 * ((i + 1) % n); T += [(a, b, b + 1), (a, b + 1, a + 1)]
    return fix_winding(Part(v, T, nn, c, mat=mat))
def heart(s, c): a = np.linspace(0, 2 * np.pi, 15)[:-1]; return extrude(np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)], 1) * s / 16, .006, c, None, .003)
def star(s, c): a = np.radians(90 + 36 * np.arange(10)); r = np.where(np.arange(10) % 2, .5, 1) * s; return extrude(np.stack([np.cos(a) * r, np.sin(a) * r], 1), .006, c, None, .003)
def bolt(s, c): return extrude(np.array([(.1, 1), (-.55, -.05), (-.08, -.05), (-.2, -1), (.55, .22), (.10, .22), (.42, 1)]) * s, .006, c, None, .002)
def note(w, h, c, lines=3): return [B((0, 0, 0), (w, h, .003), .002, c, 1)] + [B((-.1 * w * (i % 2), h * (.45 - .45 * i), .0035), (w * (.72 - .12 * (i % 2)), h * .07, .002), .001, 'plum', 1) for i in range(lines)]
def led(x, y, z, r, k): return sphere((x, y, z), (r, r, r * .7), 'white', None, 7, 3, 'glow_' + k)
def cord(z, y, pts=None, r=.013): return [tube([(0, y, z), (.02, y - .02, z - .05), (.0, y - .05, z - .09)], r, INK, None, 6, n=3), cyl(.024, 0, .035, INK, 10).xf(rot(-90), (0, y, z))], vec(0, y - .05, z - .09)
def bezel(w, h, d=.03, t=.035, c=INK, r=.03): return [B((0, 0, 0), (w / 2 + t, h / 2 + t, d), r, c, 2)]
def antenna(h, k='tomato'): return [tube([(0, 0, 0), (.012, h * .5, 0), (-.01, h, 0)], .006, TP, None, 5, mat='metal', n=2), sphere((-.01, h + .012, 0), .020, 'white', None, 8, 5, 'glow_' + k), cyl(.022, 0, .016, INK, 10)]
def kettle(c=MI):
    return [lathe([(0, 0), (.095, 0), (.105, .012), (.095, .09), (.062, .135), (.055, .14), (.0, .155)], 16, c), sphere((0, .162, 0), .016, INK, None, 8, 5), tube([(.085, .06, 0), (.13, .085, 0), (.155, .13, 0)], [.024, .017, .014], c, None, 7, n=3), tube([(-.055, .135, 0), (-.05, .20, 0), (.05, .20, 0), (.055, .135, 0)], .010, INK, None, 5, n=2), lathe([(.106, .012), (.107, .022), (.104, .030)], 16, TP, mat='metal')]
def basin(r): return [lathe([(.012, 0), (r * .5, .015), (r, .07), (r * .97, .076), (r * .45, .028), (0, .02)], 18, CR), tube([(0, .02, 0), (0, .10, 0)], .006, TP, None, 5, mat='metal'), sphere((0, .108, 0), .014, 'white', None, 8, 5, 'glow_tomato')]
def dish(r): return P(basin(r), (0, .06, 0), rot(42)) + [cyl(.022, 0, .07, STEEL, 10, 'metal')]
def sock(c, c2): return [tube([(0, .05, 0), (0, -.02, .004), (.012, -.05, .004), (.055, -.062, .004)], [.024, .023, .026, .020], c, None, 7, .55, up=(0, 0, 1), n=3), tube([(0, .062, 0), (0, .04, 0)], .027, c2, None, 7, .55, up=(0, 0, 1))]
def eyes_none(): return []

class Tree:
    def __init__(s, id): s.id = id; s.n = []; s.plug = None; s.scr = None
    def add(s, name, parts, T=(0, 0, 0), R=np.eye(3)): s.n.append((name, parts, vec(*T), np.asarray(R))); return s
    def screen(s, w, h, T, tilt=0, yaw=0): s.scr = (w, h, vec(*T), rot(-tilt, yaw, 0)); return s
    def save(s, extra=None):
        w, h, T, R = s.scr; q = Part([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2), (0, 2, 3)], [(0, 0, 1)] * 4, (1, 1, 1), mat='screen')
        occ = [p.copy().xf(R_, t) for _, ps, t, R_ in s.n for p in ps]
        for n, ps, t, R_ in s.n:
            for p in ps:
                fix_winding(p); p.noao = p.mat.startswith('glow'); p.xf(R_, t)
                if p.noao: p.c[:] = 1
            bake_ao(ps, occ, .35, 36, .8)
            for p in ps: p.v = p.v - t; p.xf(R_.T)
        g = GLB(); root = g.node(s.id); tr = 0
        for n, ps, t, R_ in s.n: m, k = g.mesh(n, ps); tr += k; g.node(n, root, mesh=m, translation=t, **({} if np.allclose(R_, np.eye(3)) else dict(rotation=quat(R_))))
        m, k = g.mesh('screen', [q], shade=False, uv=lambda p: np.stack([p[:, 0] / w + .5, .5 - p[:, 1] / h], 1)); g.node('screen', root, mesh=m, translation=T, rotation=quat(R)); g.node('plug', root, translation=s.plug); z = g.save(os.path.join(OUT, s.id + '.glb'))
        ys = np.concatenate([(p.v @ R_.T)[:, 1] + t[1] for _, ps, t, R_ in s.n for p in ps]); xs = np.concatenate([(p.v @ R_.T)[:, 0] + t[0] for _, ps, t, R_ in s.n for p in ps]); f = os.path.join(OUT, 'chars.json'); j = json.load(open(f)) if os.path.exists(f) else {}
        j[s.id] = dict(height=round(float(ys.max()), 3), width=round(float(np.ptp(xs)), 3), tris=tr + 2, bytes=z, screenAspect=round(w / h, 3), screenSize=[w, h], screenY=round(float(T[1]), 3), plug=[round(float(x), 3) for x in s.plug], spin=[n for n, *_ in s.n if n.startswith('spin')], parts=[n for n, *_ in s.n if not n.startswith('spin') and n != 'body']); json.dump(j, open(f, 'w'), indent=1); print(s.id, z, tr, j[s.id]['height'], flush=True)

def toaster_shell(c=CR, det=True):
    q = [B((0, .175, 0), (.245, .135, .140), .085, c, 3 if det else 2, sub=2 if det else 0), B((0, .040, 0), (.222, .026, .125), .02, DK, 1)] + [B((x, .014, z), (.026, .014, .026), .010, INK, 1) for x in (-.16, .16) for z in (-.08, .08)]
    return q + [B((0, .309, z), (.150, .006, .024), .005, TP, 1, mat='metal') for z in (-.045, .050)] + [B((0, .313, z), (.135, .004, .014), .003, INK, 1) for z in (-.045, .050)]
def crumb1():
    t = Tree('crumb1'); R = rot(-14); b = toaster_shell(); c0 = vec(-.030, .180, .137)
    b += P(bezel(.27, .205, .022, .022, TE, .026), c0, R)
    b += [tapeX(-.180, .270, .136, .055, .015, 38, R=rot(-20)), B((.247, .20, .02), (.006, .075, .012), .005, INK, 1)] + P([bolt(.026, MU)], (.192, .240, .138), rot(-18, 8, -10)) + P([heart(.020, TO)], (.160, .278, .118), rot(-40, 0, 12))
    b += P(antenna(.10), (-.17, .295, -.02), rot(0, 0, 18)) + [led(.196, .118, .143, .0095, 'mint'), led(.168, .118, .146, .0095, 'mustard')]
    b += [sphere((x, .300 + .004 * k, z), .008, '#a8622c', None, 6, 4) for k, (x, z) in enumerate(((.20, .03), (.185, .005), (-.10, .098)))]
    c, t.plug = cord(-.135, .11); b += c; t.add('body', b); t.screen(.27, .205, c0 + R @ vec(0, 0, .0235), 14)
    t.add('toast_1', P(toast(1.18), (0, .015, 0)), (-.015, .355, -.045)); t.add('toast_2', P(toast(1.12, True), (.02, -.03, 0), rot(0, 0, -5)), (.0, .345, .050))
    t.add('lever', [B((.012, 0, 0), (.022, .012, .026), .010, TO, 2)], (.258, .235, .02)); t.add('spin_dial', knob(.026), (.182, .172, .142))
    t.add('arm_L', arm(1, fork(.05, .95), .085, .011, INK, .035, 28), (.243, .125, .03)); t.add('arm_R', arm(-1, spoon(.05, .95), .085, .011, INK, .035, 28), (-.243, .125, .03)); t.save()

def crumb2():
    t = Tree('crumb2'); W, H, D = .37, .215, .25; y = H + .04; R = rot(-8); b = [B((0, y, 0), (W, H, D), .045, MI, 3, sub=4)] + [cyl(.032, 0, .045, INK, 10).xf(T=(x, 0, z)) for x in (-.28, .28) for z in (-.17, .17)]
    c0 = vec(-.095, y + .002, D + .004); b += P([B((0, 0, 0), (.245, .185, .022), .035, CR, 2, sub=1), B((0, 0, .012), (.212, .165, .018), .026, INK, 2)], c0, R)
    b += [tube([(.158, y + .12, D + .034), (.168, y + .12, D + .064), (.168, y - .12, D + .056), (.158, y - .12, D + .012)], .011, STEEL, None, 7, mat='metal', n=2)]
    b += [B((.268, y, D), (.080, .180, .010), .018, NI, 2)] + P([B((0, 0, 0), (.058, .024, .006), .005, INK, 1)] + [B((-.036 + .024 * i, 0, .006), (.0075, .013, .003), .002, 'white', 1, mat='glow_mustard') for i in range(4)], (.268, y + .135, D + .010))
    for i in range(6): b.append(B((.238 + .030 * (i % 3), y + .080 - .032 * (i // 3), D + .011), (.0115, .0105, .006), .004, [CR, CR, TO, CR, MU, CR][i], 1))
    b += [B((.268, y - .148, D + .010), (.050, .014, .007), .006, TO, 1), led(.330, y + .085, D + .012, .007, 'tomato')]
    b += [tapeX(-.31, y + .165, D + .012, .075, .019, 40), band(W, D, .045, y - .165, .017, TP, .003, .05)] + P([star(.030, MU)], (-.335, y - .11, D + .003), rot(0, 0, 14)) + P(note(.040, .044, '#f7e08a'), (W + .003, y + .06, .08), rot(0, 90, 0) @ rot(0, 0, 7)) + P([heart(.022, TO)], (W + .006, y + .105, .08), rot(0, 90, 0))
    b += [B((W + .001, y - .06 + .028 * k, -.07), (.004, .008, .085), .004, TE, 1) for k in range(4)]
    b += P(antenna(.13, 'mustard'), (-.29, y + H - .005, -.12), rot(0, 0, 16)) + P(antenna(.10, 'mint'), (-.22, y + H - .005, -.16), rot(0, 0, -14))
    # toast in a mug
    b += P([lathe([(0, 0), (.044, 0), (.048, .006), (.050, .085), (.044, .085), (.042, .070), (0, .068)], 14, TO), tube([(.046, .070, 0), (.080, .062, 0), (.078, .026, 0), (.045, .018, 0)], .008, TO, None, 6, n=3)], (.27, y + H, -.08)) + P(toast(.62), (.27, y + H + .10, -.08), rot(8, 25, 10))
    c, t.plug = cord(-D, .16); b += c; t.add('body', b); t.screen(.40, .305, c0 + R @ vec(0, 0, .0315), 8)
    pl = [lathe([(0, 0), (.110, .004), (.142, .018), (.138, .026), (.105, .014), (0, .011)], 22, '#cfe9e4'), sphere((.012, .058, 0), (.078, .050, .054), '#b98a4e', None, 12, 7), sphere((-.055, .075, .010), (.020, .018, .02), '#a87a42', None, 8, 5), sphere((-.02, .094, .034), (.007, .007, .007), INK, None, 6, 4), sphere((-.02, .094, -.02), (.007, .007, .007), INK, None, 6, 4)] + P(fork(.05, .7), (.05, .095, 0), rot(0, 30, -28) @ rot(180) ) 
    t.add('spinY_plate', pl, (-.02, y + H + .012, .02)); t.add('spin_dial', knob(.036, INK, TO), (.268, y - .062, D + .012))
    t.add('arm_L', arm(1, spatula(.09, 1.0), .13, .014, INK, .05, 25), (W, y - .06, .10)); t.add('arm_R', arm(-1, whisk(.07, 1.0), .13, .014, INK, .05, 25), (-W, y - .06, .10)); t.save()

def washer(W, H, D, c=CR, rr=.045, y0=.05, sub=3): return [B((0, y0 + H, 0), (W, H, D), rr, c, 2, sub=sub)] + [cyl(.042, 0, y0 + .01, INK, 10).xf(T=(x, 0, z)) for x in (-W + .09, W - .09) for z in (-D + .09, D - .09)]
def drum(r, n=7, seed=1):
    g = np.random.default_rng(seed); cs = [TO, MU, 'white', TE, MI, 'pink', '#7d5b8c']; q = [disc(r, .004, INK, 24)]
    for i in range(n): a = 2 * np.pi * i / n + g.uniform(-.1, .1); rr = r * .84; q += P(sock(cs[i % 7], cs[(i + 2) % 7]) if i % 2 == 0 else [sphere((0, 0, 0), (.055, .035, .018), cs[i % 7], None, 9, 6), sphere((.03, .018, 0), (.032, .028, .018), cs[i % 7], None, 8, 5)], (np.cos(a) * rr, np.sin(a) * rr, .018), rot(0, 0, np.degrees(a) + 90 + g.uniform(-25, 25)), r / .3)
    return q
def crumb3():
    t = Tree('crumb3'); W, H, D = .40, .43, .36; b = washer(W, H, D); y = .44; top = .05 + 2 * H; R = rot(-6)
    b += [B((0, top - .085, D + .002), (W - .012, .070, .012), .012, TE, 2, sub=1), B((-.265, top - .085, D + .018), (.105, .044, .012), .012, CR, 2), B((-.265, top - .108, D + .030), (.05, .008, .006), .005, INK, 1)]
    b += [B((.035, top - .070, D + .014), (.085, .026, .006), .005, INK, 1)] + [B((-.022 + .038 * i, top - .070, D + .020), (.012, .016, .003), .002, 'white', 1, mat='glow_mustard') for i in range(4)] + [led(-.02 + .036 * i, top - .118, D + .016, .009, k) for i, k in enumerate(('mint', 'mint', 'tomato', 'mustard'))]
    c0 = vec(0, y, D + .012); b += P([ring(.292, .362, .034, TP, 30, 'metal'), ring(.352, .378, .016, INK, 30)] + [B((.372, 0, .022), (.026, .062, .020), .012, INK, 2), B((-.372, .10, .010), (.018, .030, .020), .008, STEEL, 1), B((-.372, -.10, .010), (.018, .030, .020), .008, STEEL, 1)], c0, R)
    b += P(bezel(.40, .38, .010, .014, INK, .02), c0 + R @ vec(0, 0, .034), R)
    b += [tapeX(-.27, .125, D + .004, .115, .022, 34), tapeX(-.25, .118, D + .006, .10, .022, -30), band(W, D, .045, .17, .022, TP, .003, -.04)]
    # hanging sock, a puddle of suds, magnets on the side
    b += P(sock(MU, TO), (.33, .765, D + .040), rot(0, 0, -8), 1.25) + [sphere((x, .025 * s, z), (.06 * s, .035 * s, .05 * s), 'white', None, 9, 6) for x, z, s in ((.30, D + .06, 1), (.37, D + .02, .75), (.24, D + .10, .6))]
    b += P(note(.055, .06, '#f7e08a'), (W + .003, .66, .10), rot(0, 90, 0) @ rot(0, 0, -6)) + P([star(.035, TO)], (W + .006, .73, .10), rot(0, 90, 0)) + P([bolt(.045, MU)], (W + .005, .52, .20), rot(0, 90, 0) @ rot(0, 0, 12)) + P([heart(.032, MI)], (W + .005, .60, -.08), rot(0, 90, 0))
    # basket on top: toast, detergent
    b += P([lathe([(0, 0), (.115, 0), (.135, .09), (.142, .094), (.137, .102), (.125, .098), (.105, .02), (0, .02)], 18, CB)], (.20, top, -.06)) + P(toast(1.05), (.20, top + .115, -.09), rot(-12, 14, 6)) + P(toast(.95, True), (.24, top + .100, -.02), rot(-4, -20, -14)) + P(antenna(.13, 'tomato'), (-.33, top - .004, -.10), rot(0, 0, 14))
    b += P([B((0, .075, 0), (.065, .075, .035), .018, TO, 2), cyl(.024, .15, .185, 'white', 10), B((0, .075, .034), (.045, .040, .004), .003, 'white', 1), ], (-.17, top, -.09), rot(0, 18, 0)) + P([bolt(.03, MU)], (-.156, top + .078, -.049), rot(0, 18, 0))
    c, t.plug = cord(-D, .22); b += c; t.add('body', b); t.screen(.40, .38, c0 + R @ vec(0, 0, .0455), 6)
    t.add('spin_drum', drum(.292), c0 + vec(0, 0, .004), R); t.add('spin_dial', knob(.046, INK, TO), (.300, top - .085, D + .014))
    t.add('arm_L', arm(1, fork(.11, 1.35), .16, .019, INK, .06, 22), (W, .50, .16)); t.add('arm_R', arm(-1, spatula(.11, 1.25), .16, .019, INK, .06, 22), (-W, .50, .16)); t.save()

def magnets(items, z, R=np.eye(3)):
    q = []
    for k, x, y, s, c, a in items: q += P({'h': lambda: [heart(s, c)], 's': lambda: [star(s, c)], 'b': lambda: [bolt(s, c)], 'n': lambda: note(s, s * 1.15, c), 'd': lambda: [disc(s, .008, c, 12)], 't': lambda: toast(s / .09)}[k](), (x, y, z), rot(0, 0, a))
    return q
def crumb4():
    t = Tree('crumb4'); W, D = .40, .35; b = [B((0, .80, -.02), (W, .74, D), .06, TE, 2, sub=4)] + [B((x, .03, .16), (.06, .03, .06), .015, INK, 1) for x in (-.29, .29)] + [B((x, .03, -.24), (.06, .03, .06), .015, INK, 1) for x in (-.29, .29)]
    zf = D + .005; b += [B((0, 1.150, zf), (W - .006, .372, .042), .040, MI, 3, sub=3), B((0, .425, zf), (W - .006, .325, .042), .040, MI, 3, sub=3)]
    z = zf + .042; R = rot(-7); c0 = vec(-.020, 1.185, z + .012); b += P(bezel(.52, .46, .026, .026, CR, .035), c0, R) + P(bezel(.52, .46, .004, .006, INK, .012), c0 + R @ vec(0, 0, .024), R)
    for y0, y1 in ((.86, 1.02), (.56, .72)): b += [tube([(.345, y0, z - .004), (.345, y0 + .02, z + .042), (.345, y1 - .02, z + .042), (.345, y1, z - .004)], .015, STEEL, None, 8, mat='metal', n=2)]
    b += magnets([('n', -.27, .585, .060, '#f7e08a', 6), ('h', -.262, .655, .026, TO, 0), ('s', -.12, .665, .038, MU, 12), ('n', -.13, .565, .048, 'white', -7), ('d', -.125, .612, .016, TE, 0), ('b', .03, .640, .046, TO, -10), ('t', .16, .600, .055, MU, 8), ('d', .24, .69, .018, TO, 0), ('h', -.31, .86, .030, TO, -12), ('d', -.24, .85, .020, MU, 0), ('s', .10, .86, .028, CR, 20)], z + .004)
    b += [tapeX(-.30, 1.47, z + .002, .10, .024, 42), tapeX(.31, 1.465, z + .002, .10, .024, -40), tapeX(0, .782, z + .003, .33, .024, 2), tapeX(-.05, .770, z + .006, .16, .024, -9)]
    b += [B((0, .165, z + .004), (.30, .010, .006), .005, TE, 1), led(-.33, .95, z, .013, 'mint'), led(-.33, .985, z, .013, 'mustard')]
    b += [ring(.0, .128, .010, INK, 24).xf(T=(.19, .32, z + .004))] + P(grille(.118), (.19, .32, z + .006))
    # last season's body, glued on as a hat
    b += P(toaster_shell(CR, False) + P(toast(1.1), (0, .36, -.045)), (-.08, 1.535, -.04), rot(0, 14, 0) @ rot(0, 0, 4), .88) + [tapeX(-.20, 1.565, .125, .10, .02, 60, R=rot(-30)), tapeX(.07, 1.56, .10, .09, .02, -55, R=rot(-30))]
    b += P([cyl(.062, 0, .17, CB, 14), cyl(.064, .05, .11, TO, 14)], (.27, 1.54, .10)) 
    b += P(note(.07, .085, 'white', 4), (W + .003, 1.10, .08), rot(0, 90, 0) @ rot(0, 0, 5)) + P([bolt(.055, MU)], (W + .004, .88, .10), rot(0, 90, 0)) + P([heart(.04, TO)], (W + .006, 1.20, .08), rot(0, 90, 0))
    c, t.plug = cord(-D - .02, .30); b += c + [B((-.02 + .0 * k, .95 + .09 * k, -D - .028), (.30, .012, .010), .008, INK, 1) for k in range(5)]; t.add('body', b); t.screen(.52, .46, c0 + R @ vec(0, 0, .0285), 7)
    t.add('spin_fan', fan(.110, 5, MU), (.19, .32, z + .014)); t.add('spinY_dish', dish(.115), (.22, 1.535, -.16))
    t.add('arm_L', arm(1, spoon(.17, 1.75), .20, .024, INK, .09, 20), (W, .93, .12)); t.add('arm_R', arm(-1, fork(.16, 1.75), .20, .024, INK, .09, 20), (-W, .93, .12)); t.save()

def crumb5():
    t = Tree('crumb5'); b = P(washer(.46, .33, .40, CR, .05, .05), R=rot(0, 5, 0)); R5 = rot(0, 5, 0); top = .71
    b += P([ring(.205, .262, .030, TP, 28, 'metal'), B((-.29, .235, .0), (.10, .035, .012), .01, TE, 1), led(.20, .235, .012, .013, 'mint'), led(.25, .235, .012, .013, 'mustard'), led(.30, .235, .012, .013, 'tomato')], (0, .37, .41)); dr = vec(0, .37, .412)
    b += [band(.46, .40, .05, .14, .024, TP, .012, .05)]
    # fridge slab, slightly twisted
    F = rot(0, -7, 1.5); b += P([B((0, .25, 0), (.41, .25, .35), .05, TE, 2, sub=2), B((0, .25, .345), (.395, .235, .035), .035, MI, 2, sub=1), tube([(.33, .12, .375), (.33, .13, .42), (.33, .37, .42), (.33, .38, .375)], .015, STEEL, None, 7, mat='metal', n=2)] + magnets([('n', -.25, .30, .058, '#f7e08a', 8), ('h', -.245, .365, .026, TO, 0), ('s', -.09, .36, .042, MU, 10), ('b', .02, .14, .05, TO, -8), ('t', -.10, .17, .06, MU, -10), ('d', .22, .39, .02, TO, 0)], .384), (0, top - .01, 0), F)
    fc = vec(0, top, 0) + F @ vec(.155, .25, .386); b += P(grille(.098) + [disc(.098, .004, INK, 20)], fc, F)
    # the big microwave, with the face
    M = rot(0, 3, -2); my = top + .49; b += P([B((0, .30, 0), (.50, .30, .36), .06, CR, 3, sub=3), B((.395, .31, .358), (.080, .235, .012), .02, NI, 2)] + [B((.360 + .036 * (i % 3), .44 - .042 * (i // 3), .370), (.013, .014, .008), .004, [CR, MU, CR, TO, CR, CR, MI, CR, CR][i], 1) for i in range(9)] + [B((.396, .505, .370), (.058, .024, .005), .004, 'white', 1, mat='glow_mustard'), led(.36, .29, .372, .012, 'tomato'), led(.396, .29, .372, .012, 'mint'), tapeX(-.42, .52, .366, .12, .026, 42), tapeX(.42, .06, .366, .11, .026, 36)] + [B((-.502, .16 + .045 * k, -.02), (.005, .012, .14), .004, TE, 1) for k in range(5)] + [B((.502, .16 + .045 * k, -.02), (.005, .012, .14), .004, TE, 1) for k in range(5)], (0, my, 0), M)
    R = M @ rot(-6); c0 = vec(0, my, 0) + M @ vec(-.095, .305, .362); b += P(bezel(.66, .50, .026, .026, INK, .04), c0, R); b += P([band(.50, .36, .06, .045, .026, TP, .004, 0)], (0, my, 0), M)
    # crown: toaster, kettle ears, pan, wires
    ty = my + .585; b += P(toaster_shell(MU, False) + P(toast(1.15), (.01, .37, -.045), rot(0, 0, 5)) + P(toast(1.1, True), (-.01, .345, .05)) + [B((.252, .235, .02), (.024, .012, .026), .01, TO, 1), tapeX(-.13, .20, .143, .10, .02, 30), led(.17, .13, .146, .012, 'mint')] + P(knob(.034), (.17, .20, .142)), (-.06, ty, -.02), rot(0, -10, 3), 1.05)
    b += P(kettle(MI), (.36, ty, .02), rot(0, -25, -6), 1.05) + P(antenna(.24, 'tomato'), (-.40, ty, -.06), rot(0, 0, 18)) + P(antenna(.18, 'mustard'), (-.34, ty, -.16), rot(0, 0, -10))
    b += [tube([(.40, .95, .20), (.56, .86, .22), (.55, .50, .24), (.45, .42, .20)], .022, MU, None, 7, n=5), tube([(-.40, 1.05, .10), (-.58, 1.10, .12), (-.57, 1.42, .12), (-.49, 1.46, .10)], .022, TO, None, 7, n=5), tube([(-.30, .60, .38), (-.42, .78, .44), (-.36, .95, .38)], .014, INK, None, 6, n=4)]
    b += P([bolt(.10, TO)], (.468, .40, .02), rot(0, 95, 0)) + P(note(.09, .10, '#f7e08a', 4), (.425, .97, .02), rot(0, 83, 0))
    c, t.plug = cord(-.40, .26); b += c; t.add('body', b); t.scr = (.66, .50, c0 + R @ vec(0, 0, .0275), R)
    t.add('spin_drum', drum(.205, 6, 3) + [sphere((0, 0, .004), (.07, .07, .02), MI, None, 12, 6)], R5 @ dr, R5); t.add('spin_fan', fan(.090, 5, TO), fc + F @ vec(0, 0, .010), F); t.add('spinY_dish', dish(.14), (.20, ty - .004, -.20))
    t.add('arm_L', arm(1, fork(.24, 2.1), .24, .030, INK, .13, 18), (.50, my + .15, .10)); t.add('arm_R', arm(-1, spoon(.24, 2.1), .24, .030, INK, .13, 18), (-.50, my + .15, .10)); t.save()

def crumb6():
    t = Tree('crumb6'); C0 = vec(0, 1.6, 0); g = np.random.default_rng(12); b = [sphere((0, 0, 0), .70, DK, None, 16, 9)]
    def look(d): z = unit(d); x = np.cross([0, 1, 0], z); x = unit(x) if np.linalg.norm(x) > .05 else vec(1, 0, 0); return np.stack([x, np.cross(z, x), z], 1)
    def micro(c): return [B((0, 0, 0), (.24, .17, .16), .035, c, 1, sub=1), B((-.045, 0, .157), (.150, .115, .010), .02, INK, 1), B((-.045, 0, .166), (.12, .085, .003), .003, 'white', 1, mat='glow_' + ('mint' if c != MI else 'mustard')), B((.17, .06, .160), (.035, .04, .006), .006, CR, 1), led(.17, -.03, .163, .012, 'tomato'), led(.17, -.075, .163, .012, 'mustard')]
    def wash(c): return [B((0, 0, 0), (.23, .23, .16), .04, c, 1, sub=1), ring(.105, .15, .022, TP, 20, 'metal').xf(T=(0, -.02, .165)), disc(.108, .006, TE, 18).xf(T=(0, -.02, .165)), sphere((.03, -.05, .165), (.06, .045, .02), TO, None, 9, 5), sphere((-.04, .02, .165), (.045, .05, .02), MU, None, 9, 5), B((0, .185, .160), (.19, .028, .006), .005, TE, 1), led(.15, .185, .165, .012, 'mint')]
    def toas(c): return P(toaster_shell(c, False)[:2] + toaster_shell(c, False)[6:] + P(toast(1.1), (0, .35, -.045)) + P(toast(1.05, True), (0, .34, .05)), (0, -.02, -.12), rot(90), .95)
    def fanb(c): return [B((0, 0, 0), (.20, .20, .12), .04, c, 1, sub=1), disc(.150, .006, INK, 20).xf(T=(0, 0, .118))] + P(grille(.145), (0, 0, .118))
    def frid(c): return [B((0, 0, 0), (.20, .33, .14), .04, c, 1, sub=1), B((0, .19, .135), (.185, .125, .022), .02, c, 1), B((0, -.13, .135), (.185, .185, .022), .02, c, 1), tube([(.14, -.08, .155), (.14, -.07, .19), (.14, .03, .19), (.14, .04, .155)], .012, STEEL, None, 5, mat='metal', n=1)] + magnets([('n', -.06, -.08, .045, '#f7e08a', 8), ('h', -.058, -.03, .022, TO, 0), ('s', .05, -.18, .035, MU, 10), ('b', -.08, .20, .045, TO, -8)], .162)
    def kett(c): return P(kettle(c), (0, -.02, -.02), rot(62) @ np.eye(3), 1.35)
    spots = [(-62, 8, wash, CR), (66, 4, fanb, MI), (118, -14, micro, MU), (-116, 12, fanb, CR), (180, 6, frid, TE), (148, 40, micro, CR), (-150, 42, toas, MU), (-34, 50, micro, TO), (34, 53, toas, CR), (96, 42, kett, MI), (-94, 50, kett, TO), (0, 86, fanb, MU), (-44, -42, frid, MI), (40, -44, micro, TE), (-128, -38, micro, CR), (120, -52, wash, MI), (178, -48, toas, TO), (0, -84, wash, MU)]
    fans = []
    for i, (az, el, f, c) in enumerate(spots):
        a, e = np.radians(az), np.radians(el); d = vec(np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)); R = look(d) @ rot(0, 0, g.uniform(-14, 14)); r = .70 + g.uniform(0, .06) + (.05 if f is fanb else 0); b += P(f(c), d * r, R)
        if f is fanb: fans.append((d * r, R))
    R = rot(-9); c0 = vec(0, .02, .86); b += P([B((0, 0, -.10), (.50, .43, .16), .09, CR, 3, sub=2), B((0, 0, .055), (.455, .385, .022), .045, INK, 2), tapeX(-.44, .36, .068, .13, .03, 42), tapeX(.44, -.36, .068, .13, .03, 40), tapeX(.42, .38, .068, .10, .03, -38), led(.475, .10, .055, .014, 'mint'), led(.475, .05, .055, .014, 'mustard'), led(.475, .0, .055, .014, 'tomato')] + magnets([('h', -.476, -.10, .026, TO, -10), ('s', -.474, -.20, .030, MU, 12), ('b', .474, -.12, .036, TO, 6)], .064), c0, R)
    for p0, p1, p2, cc in (((.35, .72, .30), (.75, .75, .40), (.78, .25, .35), MU), ((-.30, .70, .35), (-.75, .72, .45), (-.80, .20, .40), TO), ((.3, -.6, .45), (.62, -.62, .55), (.70, -.2, .45), INK), ((-.7, -.3, -.4), (-.95, .1, -.5), (-.6, .55, -.5), TE)): b.append(tube([p0, p1, p2], .026, cc, None, 7, n=5))
    for x, z, l, cc in ((-.20, .15, .34, TO), (.10, .22, .26, INK), (.24, -.08, .38, MU), (-.06, -.20, .30, INK)): b += [tube([(x, -.72, z), (x * 1.1, -.72 - l * .5, z + .03), (x * 1.0, -.72 - l, z)], .016, cc, None, 6, n=3), B((x, -.72 - l - .02, z), (.026, .030, .018), .008, cc, 1)] + [B((x + s * .010, -.72 - l - .060, z), (.004, .018, .006), .003, TP, 1, mat='metal') for s in (-1, 1)]
    b += P(antenna(.26, 'tomato'), (-.24, .92, .02), rot(0, 0, 18)) + P(antenna(.20, 'mint'), (-.12, .96, -.10), rot(0, 0, 4))
    t.add('body', b, C0); t.plug = C0 + vec(0, -.22, -1.0); t.scr = (.82, .68, C0 + c0 + R @ vec(0, 0, .0785), R)
    for i, (d, RR) in enumerate(fans): t.add(f'spin_fan_{i+1}', fan(.135, 5, [TO, MU, MI][i]), C0 + d + RR @ vec(0, 0, .128), RR)
    # orbiting kitchen debris
    o = []; n = 11
    for i in range(n):
        a = 2 * np.pi * i / n; k = [toast, fork, lambda s: toast(s, True), spoon, lambda s: P(kettle(MU), (0, -.08, 0), s=s * .9), spatula, toast, whisk, lambda s: sock(TO, 'white'), fork, lambda s: [star(.07, MU)]][i]
        q = k(s=1.25) if k in (fork, spoon, spatula, whisk) else k(1.25); y = .10 * np.sin(a * 3 + 1); o += P(q, (np.cos(a) * 1.16, y, np.sin(a) * 1.16), rot(g.uniform(-40, 40), g.uniform(0, 360), g.uniform(-70, 70)))
    t.add('spinY_orbit', P(o, R=rot(0, 0, 0)), C0 + vec(0, -.70, 0)); t.add('arm_L', arm(1, fork(.26, 2.4), .24, .034, INK, .12, 18), C0 + vec(.86, -.18, .28)); t.add('arm_R', arm(-1, spoon(.26, 2.4), .24, .034, INK, .12, 18), C0 + vec(-.86, -.18, .28)); t.save()
if __name__ == '__main__':
    for n in sys.argv[1:] or '123456': globals()['crumb' + n[-1]]()
