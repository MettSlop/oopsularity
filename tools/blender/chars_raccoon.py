"""The hero: a raccoon who has not slept, plus four outfits and two tools."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars_kit import *
FUR, DARK, SKIN = '#8f8a96', '#3b3440', '#7d5f73'
C = dict(hips=(0, .24, 0), spine=(0, .32, 0), chest=(0, .40, 0), neck=[(0, .47, 0)], head=(0, .53, 0),
         arm=[(.115, .435, 0), (.20, .345, .01), (.28, .255, .03)], leg=[(.078, .195, 0), (.085, .12, .012), (.09, .05, 0)],
         eye=(.098, .712, .135), eye_r=.078, brow=(.10, .81, .16), ear=[(.16, .85, -.02), (.215, .99, -.03)], mouth=(0, .614, .262),
         tail=[(0, .2, -.10), (.06, .19, -.24), (.14, .26, -.36), (.20, .40, -.42), (.22, .56, -.40), (.21, .70, -.32)], tailk=(120, 7, 42),
         extra=[('hood', (0, .47, -.10), 'chest', (0, .47, -.26), 200, 9, 22), ('tie', (0, .43, .14), 'chest', (0, .22, .17), 120, 6, 40)])
sk = biped(C)
def head():
    b = Blob(.045); h = 'head'
    b.ell(h, (0, .708, 0), (.242, .198, .195)); b.ell(h, (0, .655, .02), (.255, .13, .165), k=.05)
    for s in (1, -1):
        b.cap(h, (s * .20, .665, .0), (s * .312, .618, -.015), .062, .014, k=.035, flat=((0, 0, 1), 1.25)); b.cap(h, (s * .19, .62, .01), (s * .262, .560, -.005), .055, .014, k=.03, flat=((0, 0, 1), 1.3))
        b.cap('ear_L' if s > 0 else 'ear_R', (s * .155, .85, -.02), (s * .204, .945, -.03), .080, .054, k=.03, flat=((0, 0, 1), 1.75))
    b.ell(h, (0, .632, .17), (.098, .074, .098), k=.04)
    ears = [(lambda p, s=s: np.maximum(ell2(s * .190, .915, .042, .055, -s * 26)(p[:, 0], p[:, 1]), -.02 - p[:, 2]), 'pink') for s in (1, -1)]
    rimf = [(lambda p, s=s: np.maximum(ell2(s * .187, .912, .062, .078, -s * 26)(p[:, 0], p[:, 1]), -.03 - p[:, 2]), 'cream') for s in (1, -1)]
    band = absx(union(ell2(.12, .728, .16, .100, -14), ell2(.24, .65, .10, .05, -30)))
    mask = absx(union(ell2(.105, .705, .118, .078, -16), ell2(.215, .645, .12, .042, -28)))
    paints = rimf + ears + [(front(band, -.03), 'cream'), (front(mask, -.03), DARK), (front(ell2(0, .618, .118, .074), .06), 'cream'), (front(poly2([(-.017, .66), (.017, .66), (.03, .80), (.012, .90), (-.012, .90), (-.03, .80)], .004), .03), DARK)]
    p = blob_mesh(b, .0105, 1350, FUR, paints); return b, p
def body():
    b = Blob(.04)
    b.ell('hips', (0, .245, 0), (.125, .10, .115)); b.ell('spine', (0, .33, 0), (.125, .10, .11)); b.ell('chest', (0, .405, 0), (.112, .085, .095)); b.cap('neck', (0, .45, 0), (0, .56, 0), .07)
    for s, d in ((1, 'L'), (-1, 'R')):
        f = lambda q: (s * q[0], q[1], q[2]); a, e, w = map(f, C['arm']); l, kn, an = map(f, C['leg'])
        b.cap('arm_' + d, a, e, .044, .038, k=.025); b.cap('fore_' + d, e, w, .038, .034, k=.02); H = 'hand_' + d
        b.ell(H, f((.302, .232, .038)), (.042, .044, .038), k=.015)
        for x, y, z in ((.352, .207, .062), (.336, .183, .040), (.350, .192, .012)): b.cap(H, f((.312, .222, .036)), f((x, y, z)), .018, .0125, k=.008)
        b.cap(H, f((.295, .235, .055)), f((.300, .222, .095)), .017, .013, k=.008)
        b.cap('leg_' + d, l, kn, .058, .05, k=.03); b.cap('shin_' + d, kn, an, .048, .042, k=.02); F = 'foot_' + d
        b.ell(F, f((.095, .036, .035)), (.055, .036, .082), k=.02)
        for x in (-.03, 0, .03): b.ell(F, f((.097 + x, .028, .105 - abs(x) * .3)), (.019, .022, .026), k=.01)
    dk = lambda p: np.minimum(np.abs(p[:, 0]) * -1 + .235 + .25 * (p[:, 1] - .3), p[:, 1] - .10)
    return blob_mesh(b, .010, 1000, FUR, [(dk, DARK), (front(ell2(0, .32, .08, .12), .02), 'cream')])
def tail():
    b = Blob(.02); T = np.array(C['tail']); R = [.05, .085, .098, .10, .092, .028]
    for i in range(5): b.cap(f'tail{i+1}', T[i], T[i + 1], R[i], R[i + 1], k=.015)
    D = catmull(T, 12); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]); 
    A, B = D[:-1], np.diff(D, axis=0); LL = (B * B).sum(1)
    def arcl(p):
        q = p[:, None] - A; u = np.clip((q * B).sum(2) / LL, 0, 1); d = np.linalg.norm(q - u[..., None] * B, axis=2); w = np.exp(-(d - d.min(1, keepdims=True)) / .012); return (w * (L[:-1] + u * np.sqrt(LL))).sum(1) / w.sum(1)
    st = [(lambda p, c=.150 + .112 * i: np.abs(arcl(p) - c) - .030, DARK) for i in range(4)] + [(lambda p: 0.578 - arcl(p), DARK)]
    return blob_mesh(b, .014, 620, '#a19ca6', st, smooth=5, tol=.005)
def hero_body():
    hb, h = head(); P = [h, body(), tail()] + eyes(C['eye'], C['eye_r'], '#6a5c70', lidb=SKIN)
    # eye bags: two saggy sausages each
    for s in (1, -1):
        for k, (r, dy, cc) in enumerate(((.0135, .002, SKIN), (.009, -.020, '#64506a'))):
            a = np.radians(np.linspace(228 + 8 * k, 318 - 8 * k, 7)) if s > 0 else np.radians(np.linspace(312 - 8 * k, 222 + 8 * k, 7)); pts = [(s * .098 + (.087 - k * .006) * np.cos(x), .712 + dy + .083 * np.sin(x)) for x in a]
            P.append(line(hb, pts, r, cc, off=.003, n=1, seg=6))
    for s, d in ((1, 'L'), (-1, 'R')):
        br = patch(ell2(s * .104, .818, .055, .018, s * -10), (s * .104 - .06, .785), (s * .104 + .06, .85), .014, hb, .012, 'white', bone='brow_' + d, edge=.004); br.noao = True; P.append(br)
    nose = sphere((0, .665, .266), (.034, .025, .022), 'ink', 'head', 14, 8, 'gloss'); P.append(nose)
    P.append(line(hb, [(-.052, .622), (-.03, .605), (0, .616), (.03, .605), (.052, .622)], .0045, 'ink', n=3)); P.append(line(hb, [(0, .645), (0, .616)], .004, 'ink', n=3))
    P.append(mouth(hb, poly2([(-.052, .609), (0, .617), (.052, .609), (.048, .580), (.030, .552), (0, .542), (-.030, .552), (-.048, .580)], .004), C['mouth'], (-.062, .53), (.062, .625), tongue=ell2(0, .546, .032, .024), h=.007))
    # one slipper (right foot): tomato, fluffy trim
    b = Blob(.02); b.ell('foot_R', (-.097, .042, .04), (.073, .05, .105)); b.box('foot_R', (-.097, .012, .03), (.066, .012, .098), .012, k=.01); b.torus('foot_R', (-.094, .076, .0), .046, .021, k=.004)
    P.append(blob_mesh(b, .010, 260, 'tomato', [(lambda p: np.maximum(.066 - p[:, 1], np.hypot(p[:, 0] + .094, p[:, 2]) - .078), 'cream'), (lambda p: p[:, 1] - .019, 'cream')]))
    return hb, P

def torso(b, r0, r1, y0, y1, z=.92, r=.05):
    """Garment body, split across hips/spine/chest so it bends."""
    ys = np.linspace(y0, y1, 4); f = lambda y: r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    for bn, a, c in (('hips', ys[0], ys[1]), ('spine', ys[1], ys[2]), ('chest', ys[2], ys[3])):
        rr = f((a + c) / 2); b.box(bn, (0, (a + c) / 2, 0), (rr, (c - a) / 2 + .03, rr * z), min(r, (c - a) / 2 + .028), k=.035)
def sleeves(b, r, end=1.0, rc=None, cuff=.012, hand=0):
    A = [np.array(q) for q in C['arm']]
    for s, d in ((1, 'L'), (-1, 'R')):
        f = lambda q: vec(s * q[0], q[1], q[2]); w = A[1] + (A[2] - A[1]) * end
        b.cap('arm_' + d, f(A[0] - (.01, 0, 0)), f(A[1]), r, r * .98, k=.03); b.cap('fore_' + d, f(A[1]), f(w), r * .98, rc or r, k=.03)
        if hand: b.cap('hand_' + d, f(A[2]), f(A[2] + unit(A[2] - A[1]) * hand), rc or r, (rc or r) * 1.04, k=.02)
        if cuff: b.torus('fore_' + d, f(w + unit(A[2] - A[1]) * .012), (rc or r) * .82, cuff, R=arc((0, 1, 0), f(A[2] - A[1])), k=.008)
def cuffpaint(at):
    A = [np.array(q) for q in C['arm']]; d = unit(A[2] - A[1]); o = A[1] + (A[2] - A[1]) * at
    return lambda p: -((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - o) @ d)
def armonly(f): return lambda p: np.maximum(f(p), .19 - np.abs(p[:, 0]))

def hoodie():
    b = Blob(.035); torso(b, .178, .150, .155, .46, r=.075); sleeves(b, .067, .92, .060, .017)
    b.torus('hips', (0, .158, 0), .145, .026, k=.012, sz=.94); b.torus('chest', (0, .490, -.022), .125, .050, R=rot(14), k=.02)
    b.ell('hood', (0, .475, -.175), (.135, .115, .085), k=.05); b.cap('hood', (0, .42, -.19), (0, .375, -.215), .05, .025, k=.04)
    dm = '#d08f22'; hem = lambda p: np.maximum(p[:, 1] - .180, np.abs(p[:, 0]) - .2)
    P = [blob_mesh(b, .0125, 1500, 'mustard', [(hem, dm), (armonly(cuffpaint(.93)), dm)])]
    P.append(patch(poly2([(-.105, .20), (.105, .20), (.108, .24), (.062, .318), (-.062, .318), (-.108, .24)], .006), (-.12, .19), (.12, .33), .022, b, .012, '#e3a02f', edge=.006))
    for s in (1, -1):
        P.append(line(b, [(s * .040, .455), (s * .046, .41), (s * .038, .36 - (.03 if s > 0 else 0))], .0068, 'cream', bone='chest', off=.004, n=3)); y = .355 - (.03 if s > 0 else 0)
        P.append(tube([(s * .038, y, .163), (s * .037, y - .025, .166)], .010, 'tape', 'chest', 6))
    P.append(patch(poly2([(-.03, -.026), (.03, -.02), (.028, .024), (-.032, .02)], .003), (-.05, -.04), (.05, .04), .02, _shift(b, .095, .37), .006, 'tomato', edge=.003).xf(T=(.095, .37, 0)))
    P.append(patch(poly2([(-.012, -.045), (.010, -.048), (.013, .045), (-.010, .048)], .001), (-.05, -.06), (.05, .06), .02, _shift(b, .115, .372), .010, 'tape', edge=.002).xf(T=(.115, .372, 0)))
    return P
def _shift(b, x, y):
    q = Blob(b.k); q.__class__ = type('SB', (Blob,), dict(__call__=lambda s, p: b(p + [x, y, 0]), weights=lambda s, p, sh=.022: b.weights(p + [x, y, 0], sh))); return q

def suit(cloth, dark, y0, r0, r1, sl, hand, shirt='cream', tie='tomato', sh=.03):
    b = Blob(.03); torso(b, r0, r1, y0, .455, r=.055)
    for s, d in ((1, 'L'), (-1, 'R')): b.box('chest', (s * .115, .432, 0), (.085, .045, .098), .035, R=rot(0, 0, -s * 8), k=.03)
    sleeves(b, sl, 1.0, sl * 1.02, 0, hand); b.torus('chest', (0, .478, -.012), .092, .03, R=rot(14), k=.02); return b
def blazer():
    cl, dk = '#454a78', '#33375e'; b = suit(cl, dk, .105, .195, .165, .066, .062)
    V1 = poly2([(-.062, .53), (.062, .53), (.004, .285), (-.004, .285)])
    btm = poly2([(-.045, .06), (.045, .06), (.004, .20), (-.004, .20)])
    P = [blob_mesh(b, .0125, 1200, cl, [(front(V1, .02), 'cream'), (armonly(cuffpaint(1.80)), 'cream')], tol=.005)]
    for s in (1, -1):
        P.append(patch(poly2([(s * .004, .275), (s * .066, .50), (s * .118, .455), (s * .098, .415), (s * .118, .405)][::s]), (min(0, s * .13), .26), (max(0, s * .13), .51), .024, b, .010, dk, edge=.004))
        P.append(patch(poly2([(s * .065, .205), (s * .15, .205), (s * .15, .228), (s * .065, .228)], .002), (min(0, s * .16), .19), (max(0, s * .16), .24), .03, b, .009, dk, edge=.004))
    for y in (.262, .215): P.append(rigid([sphere((.012, y, 0), (.012, .012, .006), 'mustard', 'x', 10, 6, 'gloss')], 'spine')[0]); q = P[-1]; z = vec(.012, y, .5); 
    for q, y in ((P[-2], .262), (P[-1], .215)):
        z = np.array([[.012, y, .5]]); 
        for _ in range(40): z[:, 2] -= b(z) * .8
        q.xf(T=(0, 0, z[0, 2] + .003))
    t = patch(poly2([(-.017, .452), (.017, .452), (.036, .24), (0, .195), (-.036, .24)], .002), (-.05, .18), (.05, .46), .02, b, .016, 'tomato', edge=.004, bone='tie', paints=[(lambda u, v: np.abs(((v + u * .7) % .06) - .03) - .008, 'cream')]); P.append(t)
    P.append(patch(poly2([(-.026, .488), (.026, .488), (.016, .446), (-.016, .446)], .004), (-.04, .43), (.04, .5), .015, b, .026, 'tomato', edge=.008)); return P
def labcoat():
    b = suit('white', 'cream', .085, .205, .150, .062, 0); 
    V1 = poly2([(-.07, .53), (.07, .53), (.052, .30), (.075, .05), (-.075, .05), (-.052, .30)])
    P = [blob_mesh(b, .0125, 1300, 'white', [(front(V1, .02), 'teal'), (front(inter(V1, lambda u, v: v - .215), .02), 'plum')])]
    lc = '#e4dcc8'
    for s in (1, -1):
        P.append(patch(poly2([(s * .054, .30), (s * .070, .505), (s * .125, .46), (s * .108, .425), (s * .128, .41)][::s]), (min(0, s * .14), .28), (max(0, s * .14), .515), .024, b, .010, lc, edge=.004))
        P.append(patch(poly2([(s * .095, .165), (s * .170, .165), (s * .165, .245), (s * .092, .245)], .003), (min(0, s * .18), .15), (max(0, s * .18), .26), .025, b, .009, lc, edge=.004))
    for x, c in ((.105, 'tomato'), (.122, 'mint'), (.139, 'mustard')): P.append(tube([(x, .22, .178), (x + .004, .285, .176)], .0075, c, 'hips', 6))
    P.append(patch(ell2(.0, .345, .026, .026), (-.03, .31), (.03, .38), .02, b, .006, 'mustard', edge=.003))
    P.append(patch(ell2(-.155, .30, .024, .017, 20), (-.19, .27), (-.12, .33), .02, b, .003, '#a9bd8a', edge=.002)); return P
def space():
    b = Blob(.025); torso(b, .170, .150, .17, .45, r=.07); b.torus('chest', (0, .468, 0), .122, .026, k=.008)
    for i, (y, bn) in enumerate(((.20, 'hips'), (.255, 'hips'), (.31, 'spine'))): b.torus(bn, (0, y, 0), .147 - i * .003, .030, k=.012, sz=.93)
    A = [np.array(q) for q in C['arm']]
    for s, d in ((1, 'L'), (-1, 'R')):
        f = lambda q: vec(s * q[0], q[1], q[2])
        for bn, a, c in (('arm_', A[0], A[1]), ('fore_', A[1], A[2])):
            for t in (.15, .62): b.torus(bn + d, f(a + (c - a) * t), .034, .032, R=arc((0, 1, 0), f(c - a)), k=.012)
        b.torus('fore_' + d, f(A[2]), .036, .020, R=arc((0, 1, 0), f(A[2] - A[1])), k=.006)
        b.ell('hand_' + d, f((.306, .226, .040)), (.060, .060, .055), k=.01); b.cap('hand_' + d, f((.295, .235, .055)), f((.300, .222, .112)), .028, .025, k=.01); b.cap('hand_' + d, f((.31, .22, .036)), f((.352, .182, .036)), .040, .036, k=.01)
        l, kn, an = (f(q) for q in C['leg'])
        b.torus('leg_' + d, (l + kn) / 2 - (0, .01, 0), .040, .032, k=.012); b.torus('shin_' + d, (kn + an) / 2 - (0, -.01, 0), .036, .030, k=.012)
        b.ell('foot_' + d, f((.099, .050, .040)), (.082, .058, .116), k=.015); b.box('foot_' + d, f((.099, .014, .036)), (.076, .014, .110), .014, k=.008); b.torus('foot_' + d, f((.092, .098, 0)), .044, .018, k=.006)
    hand = armonly(cuffpaint(1.06)); boot = lambda p: p[:, 1] - .088
    ring = lambda p: np.abs(p[:, 1] - .468) - .024 + np.maximum(0, np.hypot(p[:, 0], p[:, 2]) - .155) * 9
    P = [blob_mesh(b, .0125, 1500, '#aab3b8', [(hand, 'tomato'), (boot, 'tomato'), (lambda p: np.maximum(boot(p), p[:, 1] - .026), 'cream'), (ring, 'mustard')], mat='metal', tol=.006)]
    bx = [rbox((0, .345, .158), (.068, .046, .026), .012, 'cream', 'chest', 2), sphere((-.036, .358, .186), (.013, .013, .010), 'tomato', 'chest', 10, 6, 'gloss'), sphere((0, .358, .186), (.013, .013, .010), 'mint', 'chest', 10, 6, 'gloss'), rbox((.036, .345, .185), (.016, .024, .006), .004, 'ink', 'chest', 1), rbox((-.018, .328, .185), (.03, .006, .004), .003, 'plum', 'chest', 1)]
    P += bx + [rbox((0, .355, -.185), (.105, .115, .052), .028, 'cream', 'chest', 2), rbox((0, .355, -.236), (.11, .020, .006), .005, 'tape', 'chest', 1), sphere((.052, .475, -.19), (.03, .02, .03), 'tomato', 'chest', 10, 6), sphere((-.052, .475, -.19), (.03, .02, .03), 'mustard', 'chest', 10, 6)]
    P.append(tube([(.10, .43, -.19), (.17, .40, -.12), (.175, .345, .04), (.12, .31, .145), (.065, .335, .165)], .014, 'mustard', 'chest', 7, n=4))
    for x, y, a in ((.09, .245, 24), (.075, .243, -38)): P.append(patch(poly2([(-.05, -.011), (.05, -.013), (.048, .012), (-.052, .010)]), (-.06, -.02), (.06, .02), .02, _shift(b, -x, y), .004 + .003 * (a < 0), 'mustard', edge=.002).xf(T=(-x, y, 0)))
    # fishbowl: open at the neck, painted reflections
    R0 = .345; c = vec(0, .765, .0); gl = sphere(c, (R0, R0 * .93, R0 * .96), '#cfeee6', 'head', 22, 11, 'glass', 26, 180); gl.a[:] = .13; gl.noao = True
    G = [gl, lathe([(.150, 0), (.168, .004), (.172, .02), (.160, .036), (.146, .036)], 24, 'mustard', 'head').xf(T=(0, .452, 0))]
    for th, a0, a1, w in ((128, 74, 112, 6.5), (120, 118, 126, 5)):
        q = []
        for i in range(13):
            for j in (-1, 0, 1): u = np.radians(a0 + (a1 - a0) * i / 12); v = np.radians(th + j * w * np.sin(np.pi * min(1, (i + .6) / 12.6)) ** .5); q.append(vec(np.sin(v) * np.sin(u), -np.cos(v), np.sin(v) * np.cos(u)))
        n = np.array(q); pt = Part(c + n * vec(R0, R0 * .93, R0 * .96) * 1.004, _grid(12, 2, False), n, 'white', 'head', mat='glass'); pt.a[:] = .75; pt.noao = True; G.append(pt)
    P.append(tube([(0, 1.075, 0), (.015, 1.16, -.01)], .006, 'tape', 'head', 5)); P.append(sphere((.016, 1.175, -.01), .021, 'tomato', 'head', 10, 7, 'gloss')); return P + G
from chars_core import _grid
def grip(d='R'): return vec(-.325, .20, .055)
def tape_prop():
    c = grip() + (-.012, -.02, .03); R = rot(90, 0, 0) @ rot(0, 0, 0)
    P = [lathe([(.036, -.024), (.066, -.024), (.070, -.020), (.070, .020), (.066, .024), (.036, .024), (.036, -.024)], 22, 'tape', 'hand_R').xf(rot(0, 0, 90) @ np.eye(3), c), lathe([(.037, -.027), (.043, -.027), (.043, .027), (.037, .027), (.033, .02), (.033, -.02), (.037, -.027)], 18, 'cardboard', 'hand_R').xf(rot(0, 0, 90), c)]
    P.append(tube([c + (0, .068, 0), c + (.0, .075, .05), c + (.004, .050, .10), c + (.012, .055, .15), c + (.0, .03, .19)], .023, '#cdd3d6', 'hand_R', 4, .12, up=(0, 1, 0), n=3)); return P
def wrench_prop():
    c = grip(); R = arc((0, 1, 0), unit(vec(-.10, .42, 1))); m = '#98a2a7'
    P = [rbox((0, -.01, 0), (.017, .085, .013), .011, 'tomato', 'hand_R', 1), rbox((0, .115, 0), (.012, .05, .009), .006, m, 'hand_R', 1), rbox((0, .172, 0), (.047, .026, .014), .010, m, 'hand_R', 1),
         rbox((.036, .213, 0), (.0145, .032, .013), .008, m, 'hand_R', 1, R=rot(0, 0, 9)), rbox((-.036, .210, 0), (.0145, .029, .013), .008, m, 'hand_R', 1, R=rot(0, 0, -9)), lathe([(.018, -.012), (.021, 0), (.018, .012)], 12, 'mustard', 'hand_R').xf(T=(0, .083, 0))]
    for p in P: p.xf(R * 1.3, c)
    return P
def hero_clips():
    st = dict(lid=.27, tilt=-7, brow=(0, -6), slouch=8, stride=.25, walkT=.52, lift=.075, fl=.10, sway=8, bob=.024, armsw=.6)
    cl, N, g, u, lg, tm = clips(sk, st)
    def run(t):
        p = N(); step(p, t, .36, .42, .13, .10, -.015, 55, 4); b = S(t, -.02, 2); c = S(t, .08); a = S(t, .25)
        p.set(hip=V(c * .02, .018 * b + .012, .03), hipr=(14, -a * 14, c * 9), spine=(8, a * 10, -c * 9), chest=(4 + 4 * b, a * 12, -c * 3), head=(-26 - 7 * S(t, -.1, 2), -a * 8, c * 9)); w = S(t, .1, 2)
        p.hL = (.55 + .18 * S(t, .1), .92 + .16 * w, .05 + .32 * S(t, .3)); p.hR = (.55 - .18 * S(t, .1), .92 + .16 * w, .05 - .32 * S(t, .3)); p.pole = (1, .2, -.5); p.hrL = (0, 0, 32 * S(t, .3, 2)); p.hrR = (0, 0, 32 * S(t, .55, 2))
        p.set(lid=(.05, .05), tilt=-8, brow=(.6, -14), pup=.75); p.sq = 1 + .06 * b
        for i in range(1, 6): p.x[f'tail{i}'] = ((K(i, (1, -18), (3, -34), (5, -16)) + 13 * S(t, -.09 * i, 2), -7 + 17 * S(t, -.1 * i), 0), (0, 0, 0), 1)
        return tm(p, .8 + .2 * w)
    def tape(t):
        q = t * 3; a = TAU * q; b = S(t, 0, 3); n = S(t); p = N(); r = .42
        p.hR = (.02 + r * np.cos(a) * 1.0, .02 + r * np.sin(a) * 1.05, .86); p.hL = (.05 - r * .55 * np.cos(a), -.08 - r * .6 * np.sin(a), .80); p.pole = (1, -.1, -.5); p.hrR = (0, 0, 40 * np.sin(a))
        h = abs(S(t, 0, 1.5)); p.set(hip=V(.028 * np.cos(a), .012 * b - .012, .01), hipr=(4, 11 * np.cos(a), 6 * n), spine=(5, 9 * np.cos(a), -4 * n), chest=(7 + 4 * b, 12 * np.cos(a), 5 * b), head=(-14 + 8 * S(t, .1, 3), -14 * np.cos(a + .5), 13 * S(t, .15)))
        p.fL = (.02, max(0, n) * .07, 0, max(0, n) * 25, 14); p.fR = (.02, max(0, -n) * .07, 0, max(0, -n) * 25, 14); p.set(lid=(.0, .45 + .3 * max(0, b)), tilt=10, brow=(.25, 10), brow2=-.4, gaze=(12 * np.cos(a), 10 * np.sin(a)), pup=.8); p.sq = 1 + .035 * b
        return tm(p, .28 + .2 * b)
    def fix(t):
        k = K(t, (0, 0), (.16, -.3), (.27, 1, 'out'), (.36, .85), (.5, -.3), (.61, 1, 'out'), (.70, .88), (.80, -.65), (.90, 1.2, 'inn'), (.95, .95), (1, 0)); sh = S(t, 0, 14) * .5 * (k > .8); p = N()
        p.hR = (.12, .52 - .92 * k, .80 + .06 * sh); p.hL = (-.02, -.45, .78); p.pole = (1, -.1, -.4); p.hrR = (-12 + 42 * k, 0, 0)
        p.set(hip=V(-.02, -.028 - .016 * k, .02 * k), hipr=(8 + 5 * k, 9 - 11 * k, -5), spine=(5 + 6 * k, 6 - 8 * k, 0), chest=(4 + 9 * k, 7 - 12 * k, 2 * sh), head=(-15 - 8 * k, -8 + 9 * k, 9 + 3 * sh), fL=(.035, 0, .06, 0, 16), fR=(.035, 0, -.04, 0, 26))
        sq = np.clip(k, 0, 1); p.set(lid=(.30 + .32 * sq, .16 + .22 * sq), lidb=.45 * sq, tilt=14, brow=(-.05 - .2 * sq, 16), gaze=(-6, -12)); p.sq = 1 - .035 * k; return tm(p, .14 + .22 * sq, .4)
    def think(t):
        a = S(t, 0, 8) * smooth(bump(t, .06, .52) * 2); b = S(t); p = N(); tp = max(0, S(t, 0, 5)) if t > .5 else 0
        p.hR = (.72, 1.18 + .07 * a, .20 + .05 * a); p.pole = (1, .15, -.2); p.hrR = (0, 0, 55 + 22 * a); p.hL = (-.10, -.22, .72); p.hrL = (0, 0, 30)
        p.set(hipr=(0, -4, 4), hip=V(.016, -.006 + .003 * S(t, 0, 2), 0), chest=(1, -4, -3), head=(-11 + 1.5 * a + 2 * b, K(t, (0, 12), (.5, 12), (.58, -14, 'back'), (.92, -14), (1, 12)), -11 - 1.5 * a)); p.fL = (0, .0, 0, 0, 8); p.fR = (0, .012 * tp, .0, -18 * tp, 10)
        gz = K(t, (0, 16), (.46, 16), (.52, -18, 'back'), (.94, -18), (1, 16)); p.set(gaze=(gz, 20), lid=(max(.26, blink(t, .5, .53)), max(.10, blink(t, .5, .53))), brow=(.30, -10), brow2=.35); return tm(p, .10 + .08 * b, 1.2)
    def sleep(t):
        b = S(t, -.25); q = (b + 1) / 2; p = N(); p.sit = 1; h = -(C['hips'][1] - .112)
        p.fL = (.035, .03, .185, -72, 16); p.fR = (.03, .03, .185, -78, 12); p.hip = V(0, h + .02, -.02); p.hipr = (-7, 0, 0); p.fL = (.035, .02, .20, -70, 16); p.fR = (.03, .02, .20, -76, 12)
        p.set(spine=(9 - 3 * q, 0, 2), chest=(9 - 6 * q, 0, 3), neck=(8, 0, 4), head=(16 - 9 * q, 6, 15 - 2 * q), lid=(1, .97), lidb=0, tilt=-10, brow=(.05 + .1 * q, -14), hL=(.42, -.72, .42), hR=(.42, -.74, .40), hrL=(0, 0, 0)); p.sq = 1 + .035 * b
        for i in range(1, 6): p.x[f'tail{i}'] = ((K(i, (1, 14), (2, 0), (5, 4)), 22 + 3 * b, 0), (0, 0, 0), 1)
        tw = bump(t, .62, .66) + bump(t, .69, .72); p.x['ear_R'] = ((0, 0, 24 * tw), (0, 0, 0), 1); return tm(p, .18 + .34 * q, 1.0)
    cl.update(run=(.36, True, run), tape=(.9, True, tape), fix=(1.5, True, fix), think=(2.6, True, think), sleep=(3.0, True, sleep)); return cl, st
if __name__ == '__main__':
    hb, B = hero_body(); objs = dict(body=B); only = sys.argv[1:] 
    for n, f in dict(outfit_hoodie=hoodie, outfit_blazer=blazer, outfit_labcoat=labcoat, outfit_space=space, prop_tape=tape_prop, prop_wrench=wrench_prop).items():
        if not only or n in only: objs[n] = f()
    cl, st = hero_clips(); export('raccoon', sk, objs, cl, 1.05, dict(walkSpeed=speed(st['stride'], st['walkT']), runSpeed=speed(.36, .36, .42), carrySpeed=speed(st['stride'], st['walkT'] * 1.12)))
