"""The rest of the cast: pigeon, capybara, goose, possum, shark. usage: chars_cast.py [id ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars_kit import *
def sd(s): return 'L' if s > 0 else 'R'
def both(f): return [f(s, sd(s)) for s in (1, -1)]
def m_(s): return lambda q: vec(s * q[0], q[1], q[2])
def soft(p, b, sharp=.022): p.bones, p.w = b.weights(p.v, sharp); return p
def onto(b, x, y, z0=2.0):
    q = np.array([[x, y, z0]], float)
    for _ in range(80): q[:, 2] -= np.clip(b(q), -.05, .3) * .8
    return q[0]

# ------------------------------------------------------------------ pigeon, the intern
def pigeon():
    C = dict(browk=.3, hips=(0, .13, 0), spine=(0, .18, 0), chest=(0, .235, .01), neck=[(0, .285, .02)], head=(0, .355, .025), arm=[(.105, .262, 0), (.155, .195, -.02), (.172, .125, -.045)],
             leg=[(.052, .095, 0), (.055, .06, .012), (.055, .028, 0)], knee=(.05, .1, -1), eye=(.058, .447, .068), eye_r=.040, brow=(.055, .50, .08), mouth=(0, .40, .12), jaw=(0, .412, .095),
             tail=[(0, .15, -.12), (0, .15, -.27)], extra=[('badge', (0, .255, .135), 'chest', (0, .15, .15), 150, 5, 45), ('tuft', (0, .51, .02), 'head', (.0, .57, -.03), 240, 6, 40)])
    sk = biped(C); G, D, L = '#8c98ab', '#59637a', '#b9c3cf'
    b = Blob(.03); b.ell('hips', (0, .172, -.02), (.122, .102, .135)); b.ell('chest', (0, .222, .028), (.122, .098, .112)); b.ell('spine', (0, .19, .02), (.12, .08, .11)); b.cap('neck', (0, .275, .022), (0, .36, .025), .082, .070)
    for s, d in ((1, 'L'), (-1, 'R')): b.ell('leg_' + d, m_(s)((.055, .092, 0)), (.045, .04, .045), k=.02)
    P = [blob_mesh(b, .0085, 900, G, [(lambda p: np.maximum(.285 - p[:, 1] - .02 * np.cos(p[:, 0] * 30), -9), '#3f8f7f'), (lambda p: np.abs(p[:, 1] - .292) - .0115, '#7d5b8c'), (front(ell2(0, .185, .085, .075), .04), L)])]
    h = Blob(.02); h.ell('head', (0, .437, .025), (.092, .085, .088)); h.cap('neck', (0, .345, .025), (0, .40, .025), .069, .072, k=.03); P.append(blob_mesh(h, .008, 600, G, [(lambda p: p[:, 1] - .362, '#3f8f7f')]))
    t = Blob(.012)
    for x in (-.045, 0, .045): t.cap('tail1', (x * .5, .155, -.11), (x * 1.5, .15, -.262 + abs(x) * .4), .034, .030, flat=((0, 1, 0), 2.6))
    P.append(blob_mesh(t, .009, 260, G, [(lambda p: p[:, 2] + .215, D)]))
    w = Blob(.018); A = C['arm']
    for s, d in ((1, 'L'), (-1, 'R')):
        f = m_(s); n = f((1, .12, 0)); w.cap('arm_' + d, f(A[0]), f(A[1]), .052, .056, flat=(n, 1.8)); w.cap('fore_' + d, f(A[1]), f(A[2]), .056, .044, flat=(n, 2))
        for k, (y, z, r) in enumerate(((.062, -.058, .021), (.075, -.092, .019), (.098, -.118, .017))): w.cap('hand_' + d, f((A[2][0] - .004, .125, -.05)), f((A[2][0] + .006, y, z)), .026, r, k=.008, flat=(n, 1.6))
    wb = lambda y: (lambda p: np.abs(p[:, 1] + .35 * p[:, 2] - y) - .0115)
    P.append(blob_mesh(w, .008, 700, G, [(wb(.178), D), (wb(.142), D), (lambda p: p[:, 1] - .098, D)], tol=.0035))
    for s, d in ((1, 'L'), (-1, 'R')):
        f = m_(s); q = Blob(.008); pk = '#e8836f'; q.cap('leg_' + d, f((.055, .09, 0)), f(C['leg'][1]), .012); q.cap('shin_' + d, f(C['leg'][1]), f(C['leg'][2]), .012, .013)
        for a in (-32, 0, 32): q.cap('foot_' + d, f((.055, .014, 0)), f((.055 + .062 * np.sin(np.radians(a)), .011, .062 * np.cos(np.radians(a)))), .012, .0105)
        q.cap('foot_' + d, f((.055, .014, 0)), f((.055, .011, -.035)), .012, .009); P.append(blob_mesh(q, .007, 240, pk, smooth=1))
    P += eyes(C['eye'], C['eye_r'], '#76839a', iris='mustard', pup=.70, outd=20)
    bk = Blob(.012); bk.cap('head', (0, .428, .095), (0, .408, .162), .026, .010); bk.cap('head', (0, .408, .155), (0, .396, .166), .010, .007); P.append(blob_mesh(bk, .006, 180, '#4d4754', smooth=0)); P.append(sphere((0, .440, .112), (.024, .014, .017), 'white', 'head', 10, 6))
    j = Blob(.01); j.cap('jaw', (0, .413, .092), (0, .400, .148), .020, .008); P.append(blob_mesh(j, .006, 110, '#6b5f69', smooth=0)); P.append(sphere((0, .413, .098), (.017, .006, .022), 'tomato', 'jaw', 8, 4))
    for s, d in ((1, 'L'), (-1, 'R')): P.append(tube([m_(s)((.030, .497, .088)), m_(s)((.055, .506, .083)), m_(s)((.078, .498, .066))], [.005, .008, .005], D, 'brow_' + d, 5))
    P += [tube([(0, .505, .02), (.008, .545, .015), (-.006, .575, -.015)], [.014, .010, .003], D, 'tuft', 5, n=2), tube([(.012, .505, .01), (.030, .535, .0), (.036, .555, -.03)], [.012, .008, .003], G, 'tuft', 5, n=2)]
    # lanyard and a badge that is far too big
    a = np.linspace(-np.pi, np.pi, 19); ring = [vec(.104 * np.sin(x), .295 - .020 * np.cos(x) - .012, .030 + .096 * np.cos(x)) for x in a]; P.append(tube(ring, .0085, 'tomato', 'chest', 5, .6))
    for s in (1, -1): P.append(tube([(s * .050, .270, .122), (s * .02, .235, .146), (0, .218, .150)], .0065, 'tomato', 'badge', 5))
    P += [rbox((0, .168, .158), (.040, .050, .006), .006, 'white', 'badge', 1), rbox((0, .205, .163), (.040, .013, .003), .003, 'tomato', 'badge', 1), rbox((-.013, .168, .164), (.017, .018, .002), .002, 'mint', 'badge', 1), sphere((-.013, .166, .166), (.009, .010, .003), D, 'badge', 8, 4), rbox((.020, .174, .164), (.010, .004, .002), .002, 'ink', 'badge', 1), rbox((.020, .160, .164), (.010, .004, .002), .002, 'ink', 'badge', 1), rbox((0, .136, .164), (.028, .004, .002), .002, 'tape', 'badge', 1), rbox((0, .219, .155), (.012, .008, .007), .004, 'tape', 'badge', 1)]
    st = dict(lid=.12, tilt=-4, slouch=2, e=1.3, walkT=.40, stride=.13, lift=.045, fl=.05, sway=9, bob=.012, armsw=.2, arm=(.42, -.88, -.25), pole=(.8, -.2, -.8), jaw=26)
    cl, N, g, u, lg, tm = clips(sk, st); w0 = cl['walk'][2]; i0 = cl['idle'][2]; bk = lambda p, z, y=0: p.x.__setitem__('neck', ((0, 0, 0), (0, y, z), 1))
    def walk(t):
        p = w0(t); q = (t * 2) % 1; z = K(q, (0, .034), (.62, -.016, 'lin'), (1, .034, 'back')); bk(p, z); p.head = (z * 200, 0, 0); return p
    def idle(t):
        p = i0(t); j = K(t, (0, 0), (.08, 0), (.10, 1, 'back'), (.22, 1), (.24, -.4, 'back'), (.40, -.4), (.42, .5, 'back'), (.62, .5), (.64, -1, 'back'), (.80, -1), (.83, 0, 'back'), (1, 0)); pk = bump(t, .46, .56) + bump(t, .88, .96)
        p.head = (4 * pk, j * 34, j * 13); p.gaze = (0, 0); bk(p, .022 * pk, -.006 * pk); p.chest = (2 + 5 * pk, 0, 0); return p
    def work(t):
        k = K((t * 3) % 1, (0, 0), (.35, -.35), (.55, 1, 'inn'), (.72, .8), (1, 0)); p = N(); p.set(hipr=(14 + 17 * k, 0, 0), chest=(8 + 10 * k, 0, 0), head=(6 + 14 * k, 6 * S(t), 5 * S(t)), hL=(.55, -.55, -.5 - .3 * k), hR=(.55, -.55, -.5 - .3 * k), hip=V(0, -.008 * k, -.01 * k), lid=(.25, .25), tilt=12); bk(p, .030 * k); p.jaw = 22 * (k > .3) * (1 - k); return p
    cl['walk'] = (.40, True, walk); cl['idle'] = (3.4, True, idle); cl['work'] = (1.0, True, work)
    export('pigeon', sk, dict(body=P), cl, .55, dict(walkSpeed=speed(.13, .40), carrySpeed=speed(.13, .448)), warp=(1.02, .90, 1.32))

# ------------------------------------------------------------------ capybara, the sysadmin
def capybara():
    C = dict(browk=.5, hips=(0, .25, 0), spine=(0, .36, 0), chest=(0, .47, 0), neck=[(0, .575, .02)], head=(0, .625, .035), arm=[(.165, .515, .02), (.248, .415, .045), (.285, .315, .08)], leg=[(.10, .185, 0), (.112, .115, .012), (.115, .055, 0)],
             eye=(.120, .785, .125), eye_r=.045, brow=(.122, .852, .13), ear=[(.112, .85, -.05), (.140, .915, -.055)], mouth=(0, .672, .29), extra=[('tangerine', (0, .858, .01), 'head', (0, .97, .01), 170, 4, 16), ('towel', (.13, .57, .13), 'chest', (.15, .36, .20), 160, 7, 30)])
    sk = biped(C); F, D, L = '#b5814f', '#7b5136', '#d3a878'
    b = Blob(.05); b.ell('hips', (0, .285, 0), (.212, .165, .19)); b.ell('spine', (0, .40, .0), (.215, .15, .19)); b.ell('chest', (0, .505, 0), (.182, .115, .158)); b.cap('neck', (0, .55, .01), (0, .66, .03), .125, .115)
    for s, d in ((1, 'L'), (-1, 'R')):
        f = m_(s); a, e, w = map(f, C['arm']); l, kn, an = map(f, C['leg']); b.cap('arm_' + d, a, e, .064, .056, k=.03); b.cap('fore_' + d, e, w, .056, .048, k=.02); H = 'hand_' + d; b.ell(H, f((.292, .292, .092)), (.05, .05, .046), k=.015)
        for x, z in ((.268, .118), (.292, .128), (.316, .118)): b.cap(H, f((.29, .285, .10)), f((x, .252, z)), .021, .016, k=.008)
        b.cap('leg_' + d, l, kn, .082, .07, k=.04); b.cap('shin_' + d, kn, an, .068, .058, k=.02); b.ell('foot_' + d, f((.12, .042, .045)), (.068, .042, .098), k=.02)
        for x in (-.036, 0, .036): b.ell('foot_' + d, f((.121 + x, .030, .132 - abs(x) * .3)), (.022, .024, .026), k=.01)
    P = [blob_mesh(b, .013, 1700, F, [(front(ell2(0, .36, .125, .165), .04), L), (lambda p: np.minimum(p[:, 1] - .075, np.maximum(p[:, 1] - .272, .225 - np.abs(p[:, 0]))), D)])]
    h = Blob(.05); h.box('head', (0, .748, .035), (.142, .122, .150), .10); h.box('head', (0, .715, .20), (.112, .094, .108), .068, k=.04)
    for s, d in ((1, 'L'), (-1, 'R')): h.cap('ear_' + d, (s * .115, .850, -.05), (s * .140, .890, -.055), .040, .033, k=.02, flat=((0, 0, 1), 1.9)); h.ell('head', (s * .122, .783, .11), (.045, .05, .05), k=.03); h.ell('head', (s * .040, .765, .318), (.020, .013, .02), k=.012, op='-')
    P.append(blob_mesh(h, .012, 1300, F, [(lambda p: np.maximum(.225 + .10 * (.75 - p[:, 1]) - p[:, 2], -9), D)] + [(lambda p, s=s: np.maximum(ell2(s * .134, .882, .022, .026, -s * 20)(p[:, 0], p[:, 1]), -.05 - p[:, 2]), 'pink') for s in (1, -1)] + [(front(ell2(s * .040, .766, .018, .012), .1), 'ink') for s in (1, -1)]))
    P += eyes(C['eye'], C['eye_r'], '#96673f', pup=.76, outd=30)
    for s, d in ((1, 'L'), (-1, 'R')): P.append(tube([m_(s)((.092, .846, .158)), m_(s)((.124, .857, .146)), m_(s)((.152, .846, .112))], [.006, .010, .006], D, 'brow_' + d, 5))
    P += [line(h, [(-.062, .690), (-.035, .672), (0, .680), (.035, .672), (.062, .690)], .0055, 'ink', n=3), line(h, [(0, .735), (0, .680)], .0045, 'ink', n=2), mouth(h, ell2(0, .655, .036, .026), C['mouth'], (-.05, .62), (.05, .69), tongue=ell2(0, .636, .024, .014))]
    # tangerine
    t = [sphere((0, .918, .01), (.066, .058, .066), '#f08a2c', 'tangerine', 16, 9), sphere((0, .974, .01), (.011, .006, .011), '#5d7a3a', 'tangerine', 7, 4), tube([(0, .972, .01), (.022, .995, .016), (.052, .998, .024)], [.004, .022, .002], '#6f9a45', 'tangerine', 6, .25, up=(0, 0, 1), n=3)]; P += t
    # towel over the left shoulder
    tb = Blob(.05); tb.p = b.p; pts = [(.128, .395, .213), (.128, .50, .187), (.125, .572, .135), (.122, .617, .05), (.122, .615, -.04), (.125, .56, -.125), (.13, .47, -.178), (.13, .36, -.20)]
    w = tube(pts, .072, 'mint', None, 10, .17, up=(0, 0, 1), n=3); s_ = lambda y0, z: (lambda p: np.abs(p[:, 1] - y0) - .010 + (np.sign(p[:, 2]) != z) * 1.0)
    for y0, z, c in ((.425, 1, 'white'), (.455, 1, 'tomato'), (.40, -1, 'white')): w.paint(s_(y0, z), c)
    w.bones = ['chest', 'towel']; q = np.clip((.585 - w.v[:, 1]) / .12, 0, 1) * (w.v[:, 2] > 0); w.w = np.stack([1 - q, q], 1); P.append(w)
    st = dict(lid=.25, headup=-9, tilt=-4, slouch=2, e=.45, walkT=.84, stride=.24, lift=.045, fl=.10, sway=6, bob=.012, armsw=.3, arm=(.40, -.86, .22), mouthw=.8, brow=(0, -3))
    cl, N, g, u, lg, tm = clips(sk, st)
    def calm(t, look=0):
        b = S(t); p = N(); p.add(chest=(b * 1.5, 0, 0), spine=(b, 0, 0)); p.head = (-8 - b * 1.2, look, 0); x = max(g['lid'], blink(t, .72, w=.10)); p.lid = (x, x); p.sq = 1 + .008 * b; return p
    def idle(t): p = calm(t, K(t, (0, 0), (.2, 0), (.42, 13), (.6, 13), (.85, 0), (1, 0))); p.x['ear_L'] = ((0, 0, -26 * (bump(t, .5, .53) + bump(t, .54, .57))), (0, 0, 0), 1); return p
    def panic(t):  # everyone else is screaming
        p = calm(t, K(t, (0, 0), (.12, 0), (.24, 17), (.40, 17), (.55, -17), (.80, -17), (.93, 0), (1, 0))); x = max(.27, blink(t, .46, w=.07)); p.lid = (x, x); e = bump(t, .60, .63) + bump(t, .64, .67); p.x['ear_R'] = ((0, 0, 30 * e), (0, 0, 0), 1); p.x['tangerine'] = ((0, 0, 7 * S(t, 0, 6)), (0, 0, 0), 1); return p
    def cheer(t):
        k = K(t, (0, 0), (.22, 1), (.72, 1), (1, 0)); p = calm(t); p.hR = np.array((.40, -.86, .22)) * (1 - k) + np.array((.72, .62, .42)) * k; p.hrR = (0, 0, k * 14 * S(t, 0, 3)); p.head = (-8 - 5 * k + 3 * k * S(t, 0, 3), 0, -5 * k); p.lidb = .55 * k; p.lid = (.27, .27); return tm(p, .22 * k)
    def work(t):
        n = S(t); a = S(t, 0, 2); p = calm(t); p.hL = (-.02, -.16 + .05 * max(0, a), .86); p.hR = (-.02 + .05 * n, -.16 + .07 * max(0, -a), .86); p.pole = (1, -.5, -.3); p.head = (9 + a, 5 * n, 0); p.chest = (5, 3 * n, 0); p.gaze = (4 * n, -12); return p
    cl.update(idle=(4.4, True, idle), panic=(4.0, True, panic), cheer=(2.2, True, cheer), work=(1.8, True, work)); t0 = cl['talk'][2]
    def talk(t):
        p = calm(t); q = t0(t); p.hL = np.array(q.hL) * .35 + np.array(p.hL) * .65; p.head = (-7 + 2 * S(t, 0, 2), 4 * S(t), 3 * S(t, .2)); return tm(p, q.mouth[1] * .7)
    cl['talk'] = (2.6, True, talk); export('capybara', sk, dict(body=P), cl, 1.0, dict(walkSpeed=speed(.24, .84), carrySpeed=speed(.24, .84 * 1.12)), warp=(1.0, .88, 1.17))

# ------------------------------------------------------------------ goose, head of security
def goose():
    C = dict(browk=.4, hips=(0, .23, -.01), spine=(0, .30, -.01), chest=(0, .37, 0), neck=[(0, .45, .045), (0, .55, .07), (0, .645, .065)], head=(0, .73, .055), arm=[(.135, .405, .0), (.200, .305, -.03), (.215, .20, -.065)], leg=[(.066, .165, 0), (.07, .10, .015), (.07, .038, 0)], knee=(.05, .1, -1),
             eye=(.049, .800, .098), eye_r=.031, brow=(.045, .842, .115), mouth=(0, .76, .13), jaw=(0, .772, .115), tail=[(0, .31, -.17), (0, .39, -.32)], extra=[('radio', (-.10, .39, .14), 'chest', (-.10, .30, .165), 200, 8, 14)])
    sk = biped(C); W, G, O = 'white', '#cfcdc8', '#ee8a2e'
    b = Blob(.05); b.ell('hips', (0, .265, -.03), (.158, .135, .185)); b.ell('spine', (0, .32, .0), (.152, .12, .165)); b.ell('chest', (0, .385, .025), (.135, .11, .135))
    b.cap('neck', (0, .45, .045), (0, .55, .068), .078, .060); b.cap('neck2', (0, .55, .068), (0, .645, .065), .058, .052, k=.03); b.cap('neck3', (0, .645, .065), (0, .74, .058), .052, .052, k=.03); b.ell('head', (0, .790, .065), (.076, .070, .086), k=.03)
    b.cap('tail1', (0, .30, -.16), (0, .385, -.295), .082, .022, k=.04, flat=((0, 1, 0), 1.4))
    for s, d in ((1, 'L'), (-1, 'R')): b.ell('leg_' + d, m_(s)((.068, .155, 0)), (.055, .05, .055), k=.03)
    strap = lambda p: np.maximum(np.abs((p[:, 0] * .62 + (p[:, 1] - .345) * .78)) - .021, np.maximum(np.maximum(p[:, 1] - .462, -.15 - p[:, 2]), .15 - p[:, 1]))
    P = [blob_mesh(b, .011, 1500, W, [(strap, 'night'), (lambda p: np.maximum(np.abs(p[:, 1] - .478 + .10 * p[:, 2]) - .021, np.hypot(p[:, 0], p[:, 2] - .05) - .13), 'night')], tol=.004)]
    w = Blob(.02); A = C['arm']
    for s, d in ((1, 'L'), (-1, 'R')):
        f = m_(s); n = f((1, .25, 0)); w.cap('arm_' + d, f(A[0]), f(A[1]), .066, .070, flat=(n, 1.8)); w.cap('fore_' + d, f(A[1]), f(A[2]), .070, .054, flat=(n, 2))
        for y, z, r in ((.105, -.085, .027), (.120, -.130, .025), (.155, -.165, .022)): w.cap('hand_' + d, f((A[2][0] - .004, .205, -.065)), f((A[2][0] + .008, y, z)), .034, r, k=.008, flat=(n, 1.6))
    arm = lambda p: np.maximum(np.abs(p[:, 1] - .345 + .35 * (np.abs(p[:, 0]) - .18)) - .026, -p[:, 0]); P.append(blob_mesh(w, .0105, 1000, W, [(lambda p: p[:, 1] - .165, G), (arm, 'tomato')]))
    for s, d in ((1, 'L'), (-1, 'R')):
        f = m_(s); q = Blob(.012); q.cap('leg_' + d, f((.07, .15, 0)), f(C['leg'][1]), .020); q.cap('shin_' + d, f(C['leg'][1]), f((.07, .03, 0)), .019, .021); F = 'foot_' + d
        for a in (-34, 0, 34): q.cap(F, f((.07, .017, -.01)), f((.07 + .105 * np.sin(np.radians(a)), .013, .105 * np.cos(np.radians(a)))), .017, .0135)
        q.ell(F, f((.07, .010, .045)), (.045, .010, .052), k=.012); P.append(blob_mesh(q, .008, 300, O, smooth=1))
    P += eyes(C['eye'], C['eye_r'], '#e9e2d6', pup=.62, outd=26, look=(0, 0))
    bk = Blob(.02); bk.cap('head', (0, .790, .125), (0, .772, .225), .040, .030, flat=((0, 1, 0), 1.25)); bk.ell('head', (0, .806, .135), (.026, .022, .03)); P.append(blob_mesh(bk, .008, 300, O, [(lambda p: .238 - p[:, 2], '#c9661d')], smooth=0))
    j = Blob(.01); j.cap('jaw', (0, .766, .115), (0, .756, .212), .031, .023, flat=((0, 1, 0), 1.8)); P.append(blob_mesh(j, .008, 170, '#d9751f', smooth=0)); P.append(sphere((0, .770, .165), (.022, .007, .05), 'tomato', 'jaw', 8, 5))
    for s, d in ((1, 'L'), (-1, 'R')): P.append(rigid([tube([m_(s)((.016, .838, .138)), m_(s)((.048, .846, .128)), m_(s)((.080, .846, .095))], [.009, .012, .008], 'ink', 'brow_' + d, 6)], 'brow_' + d)[0])
    # tiny peaked cap, perched
    cap = [lathe([(.060, 0), (.066, .004), (.064, .026), (.088, .050), (.086, .060), (.05, .074), (.0, .078)], 20, 'night', 'head'), lathe([(.0665, .006), (.0685, .010), (.0675, .021), (.0650, .025)], 20, 'mustard', 'head')]
    v = Blob(); v.add(lambda p: np.maximum(np.abs(p[:, 1] + (p[:, 2] - .05) * .45 - .004) - .005, np.maximum(np.hypot(p[:, 0], p[:, 2] - .022) - .070, .045 - p[:, 2])), 'head', lo=vec(-.08, -.05, .03), hi=vec(.08, .03, .10)); cap.append(blob_mesh(v, .006, 200, 'ink', mat='gloss', smooth=0)); st_ = sphere((0, .036, .076), (.017, .019, .007), 'mustard', 'head', 6, 4, 'gloss'); cap.append(st_)
    for p in cap: p.xf(rot(-7, 0, -8), (.006, .853, .036))
    P += cap
    z = onto(b, .062, .385); P.append(lathe([(.030, 0), (.028, .008), (.0, .012)], 6, 'mustard', 'chest', 'gloss').xf(rot(80), z)); P.append(sphere(z + (0, .001, .012), (.010, .010, .005), 'tomato', 'chest', 8, 4, 'gloss'))
    P += [rbox((-.100, .345, .158), (.027, .046, .017), .008, 'ink', 'radio', 2), tube([(-.115, .385, .155), (-.117, .455, .150)], .006, 'ink', 'radio', 5), rbox((-.100, .362, .176), (.017, .012, .002), .002, 'mint', 'radio', 1), sphere((-.086, .394, .158), (.007, .007, .007), 'tomato', 'radio', 7, 4), rbox((-.100, .328, .176), (.017, .010, .002), .002, 'plum', 'radio', 1)]
    st = dict(lid=.30, tilt=17, brow=(-.10, 17), slouch=0, e=1.1, walkT=.50, stride=.19, lift=.05, fl=.08, sway=12, bob=.014, armsw=.16, arm=(.42, -.90, -.22), pole=(.8, -.2, -.8), jaw=24, headup=0, pup=.85)
    cl, N, g, u, lg, tm = clips(sk, st)
    def nk(p, k, y=0, r=0): p.neck = [(-18 + 40 * k, y * .4, r * .4), (4 + 26 * k, y * .3, r * .3), (16 - 34 * k, y * .3, r * .3)]; p.head = (p.head[0] * .3 - 2 - 32 * k, y * .3, r * .4); return p
    def wrap(fn, k=lambda t: 0.0, y=lambda t: 0.0):
        def f(t): p = fn(t); q = p.head; p.head = (0, 0, 0); return nk(p, k(t), q[1] * 1.3 + y(t), q[2])
        return f
    for n, k in (('idle', lambda t: .12 * S(t, 0, 2)), ('walk', lambda t: .30 + .22 * S(t, .1, 2)), ('talk', lambda t: .25 + .25 * S(t, 0, 3)), ('panic', lambda t: .1 + .3 * S(t, 0, 4)), ('cheer', lambda t: -.15 + .2 * S(t, 0, 2)), ('carry', lambda t: .05)): d, l, f = cl[n]; cl[n] = (d, l, wrap(f, k))
    def work(t):  # interrogating whatever is in front of it
        k = K((t * 2) % 1, (0, 0), (.3, -.25), (.48, 1, 'out'), (.7, .85), (1, 0)); p = N(); p.set(hipr=(6 + 10 * k, 0, 0), hL=(.7, -.62, -.35 - .2 * k), hR=(.7, -.62, -.35 - .2 * k), hip=V(0, -.01, -.01), lid=(.34, .34)); nk(p, k * 1.05, 14 * S(t), 10 * S(t, .1)); p.jaw = 26 * (k > .5); return p
    def honk(t):
        k = K(t, (0, 0), (.24, -.75), (.34, 1.25, 'out'), (.72, 1.05), (1, 0)); o = K(t, (0, 0), (.25, 0), (.32, 1, 'out'), (.70, 1), (.78, 0), (1, 0)); sh = o * S(t, 0, 13); p = N(); w = K(t, (0, 0), (.24, -.2), (.36, 1, 'back'), (.72, 1), (1, 0)); a = np.array(g['arm'])
        up = np.array((1.0, .42 + .10 * sh, -.25)); p.hL = a * (1 - w) + up * w; p.hR = a * (1 - w) + up * w; p.set(hipr=(-8 * (k < 0) * abs(k) + 14 * max(k, 0), 0, 0), hip=V(0, -.014 + .008 * k, -.02 * k), lid=(.30 - .15 * o, .30 - .15 * o), brow=(-.1 + .3 * o, 22), pup=.85 - .25 * o); nk(p, k * .85, 2.5 * sh, 0); p.head = (p.head[0] - 24 * max(k, 0), p.head[1], 0); p.jaw = 44 * o + 3 * sh; p.sq = K(t, (0, 1), (.24, .90), (.36, 1.08, 'back'), (.72, 1.03), (.85, .98), (1, 1)); return p
    cl['work'] = (1.3, True, work); cl['honk'] = (.95, False, honk); export('goose', sk, dict(body=P), cl, .95, dict(walkSpeed=speed(.19, .50), carrySpeed=speed(.19, .56)), warp=(1.05, .90, 1.38))

# ------------------------------------------------------------------ possum, PR
def possum():
    C = dict(hips=(0, .225, 0), spine=(0, .30, 0), chest=(0, .375, 0), neck=[(0, .445, .005)], head=(0, .50, .015), arm=[(.098, .41, 0), (.175, .32, .01), (.235, .225, .035)], leg=[(.062, .185, 0), (.068, .115, .012), (.07, .045, 0)],
             eye=(.074, .672, .094), eye_r=.062, brow=(.078, .757, .11), ear=[(.115, .765, -.03), (.178, .88, -.04)], mouth=(0, .576, .19), tail=[(0, .19, -.08), (-.02, .11, -.20), (-.11, .09, -.32), (-.23, .13, -.36), (-.29, .24, -.32), (-.24, .33, -.27)], tailk=(150, 8, 34),
             extra=[('scarf1', (.045, .425, .105), 'chest', (.065, .25, .15), 130, 5, 45), ('scarf2', (.085, .43, .085), 'chest', (.125, .29, .13), 150, 5, 45)])
    sk = biped(C); W, G, K_, PK, SW = '#f4ece0', '#8b8791', '#38323d', '#e79a98', '#5f5273'
    b = Blob(.035); b.ell('hips', (0, .235, 0), (.112, .095, .10)); b.ell('spine', (0, .31, 0), (.105, .09, .092)); b.ell('chest', (0, .385, 0), (.098, .075, .08)); b.cap('neck', (0, .42, 0), (0, .53, .01), .055)
    for s, d in ((1, 'L'), (-1, 'R')):
        f = m_(s); a, e, w = map(f, C['arm']); l, kn, an = map(f, C['leg']); b.cap('arm_' + d, a, e, .042, .038, k=.02); b.cap('fore_' + d, e, w, .038, .036, k=.02); H = 'hand_' + d; b.ell(H, f((.246, .205, .042)), (.032, .034, .028), k=.008)
        for x, y, z in ((.282, .180, .062), (.268, .160, .044), (.276, .170, .022)): b.cap(H, f((.248, .200, .042)), f((x, y, z)), .015, .010, k=.006)
        b.cap('leg_' + d, l, kn, .046, .036, k=.03); b.cap('shin_' + d, kn, an, .034, .030, k=.02); b.ell('foot_' + d, f((.074, .028, .032)), (.044, .028, .074), k=.015)
        for x in (-.026, 0, .026): b.ell('foot_' + d, f((.075 + x, .021, .098 - abs(x) * .3)), (.015, .016, .024), k=.008)
    Ah, Aw = np.array(C['arm'][1]), np.array(C['arm'][2]); u_ = unit(Aw - Ah); cu = lambda o: (lambda p: np.maximum(-((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - (Aw + u_ * o)) @ u_), .17 - np.abs(p[:, 0])))
    P = [blob_mesh(b, .0095, 1500, SW, [(lambda p: np.maximum(p[:, 1] - .185, np.abs(p[:, 0]) - .17), '#4a3f5c'), (lambda p: np.maximum(p[:, 1] - .165, np.abs(p[:, 0]) - .17), G), (lambda p: p[:, 1] - .068, PK), (cu(-.022), '#4a3f5c'), (cu(.0), PK)])]
    h = Blob(.04); h.ell('head', (0, .665, -.01), (.162, .142, .150)); h.ell('head', (0, .615, .03), (.140, .095, .13), k=.05); h.cap('head', (0, .628, .09), (0, .610, .222), .078, .032, k=.05)
    for s, d in ((1, 'L'), (-1, 'R')): h.cap('head', (s * .115, .60, .02), (s * .180, .565, -.01), .05, .012, k=.03, flat=((0, 0, 1), 1.3)); h.cap('ear_' + d, (s * .118, .775, -.03), (s * .158, .838, -.04), .058, .056, k=.02, flat=((0, 0, 1), 2.1))
    ear = lambda s: (lambda p: np.maximum(ell2(s * .150, .826, .036, .040, -s * 25)(p[:, 0], p[:, 1]), -.045 - p[:, 2])); earall = lambda p: .755 + .35 * np.maximum(0, .135 - np.abs(p[:, 0])) * 3 - p[:, 1] + 0 * p[:, 0]
    P.append(blob_mesh(h, .0105, 1200, W, [(lambda p: np.maximum(.752 - .9 * np.abs(p[:, 0]) + .55 * p[:, 2] * 0 - p[:, 1] + .02, -9) if 0 else np.minimum(.755 - p[:, 1] + .35 * (p[:, 2] - .02), p[:, 2] + .045), G), (front(absx(ell2(.080, .672, .082, .086, -20)), .02), '#6d6070'), (lambda p: np.maximum(np.maximum(.768 - p[:, 1], .078 - np.abs(p[:, 0])), -9), K_), (ear(1), PK), (ear(-1), PK)]))
    P += eyes(C['eye'], C['eye_r'], '#857686', pup=.30, outd=9, hi=False)
    for s, d in ((1, 'L'), (-1, 'R')):
        P.append(line(h, [(s * .074 + .068 * np.cos(a), .672 + .068 * np.sin(a)) for a in np.radians(np.linspace(235, 305, 6))], .008, '#b59aa6', off=.002, n=1)); br = patch(ell2(s * .080, .762, .034, .011, s * -14), (s * .08 - .04, .74), (s * .08 + .04, .785), .014, h, .008, K_, bone='brow_' + d, edge=.003); br.noao = True; P.append(br)
        for k in range(2): P.append(tube([(s * .040, .608 - .012 * k, .185), (s * .10, .612 - .030 * k, .195), (s * .150, .600 - .045 * k, .175)], [.0025, .002, .001], 'ink', 'head', 3))
    P += [sphere((0, .622, .250), (.024, .019, .018), PK, 'head', 12, 7, 'gloss'), line(h, [(-.058, .588), (-.030, .578), (0, .582), (.030, .578), (.058, .588)], .0045, 'ink', n=2)]
    Mm = rot(12); P.append(mouth(h, lambda u, v: poly2([(-.040, .0), (.040, .0), (.034, -.030), (.014, -.050), (-.014, -.050), (-.034, -.030)], .003)(u, v - .577), C['mouth'], (-.05, .515), (.05, .59), teeth=lambda u, v: np.maximum(.570 + np.abs((u + .5) % .02 - .01) * .9 - v, -9), h=.005))
    t = Blob(.015); T = C['tail']; R = [.036, .031, .026, .022, .017, .010]
    for i in range(5): t.cap(f'tail{i+1}', T[i], T[i + 1], R[i], R[i + 1])
    P.append(blob_mesh(t, .010, 420, PK, smooth=4))
    # the scarf
    sc = Blob(.012); sc.torus('chest', (0, .452, .008), .086, .035, R=rot(9, 0, 4), sz=.95); sc.torus('chest', (0, .425, .012), .096, .030, R=rot(6, 0, -5), sz=.95); sc.ell('chest', (.060, .425, .10), (.036, .034, .028)); rd = '#c9432a'
    P.append(blob_mesh(sc, .010, 520, 'tomato', [(lambda p, a=a: np.abs(((np.degrees(np.arctan2(p[:, 0], p[:, 2])) - a + 180) % 360 - 180)) / 57 * .1 - .012, 'cream') for a in (-150, -90, -35, 25, 95, 155)], smooth=0, tol=.009))
    for bn, a in (('scarf1', [(.052, .430, .118), (.055, .36, .140), (.065, .255, .155)]), ('scarf2', [(.075, .430, .108), (.100, .37, .125), (.128, .300, .132)])):
        e = tube(a, [.030, .036, .040], 'tomato', bn, 8, .28, up=(0, 0, 1), n=3); y = a[-1][1]
        for q in (.018, .045): e.paint(lambda p, q=q: np.abs(p[:, 1] - y - q) - .007, 'cream')
        P.append(e)
        for x in (-.024, 0, .024): P.append(tube([(a[-1][0] + x, y + .003, a[-1][2]), (a[-1][0] + x * 1.15, y - .022, a[-1][2] + .002)], .006, 'cream', bn, 4))
    st = dict(lid=.0, tilt=-10, brow=(.25, -14), slouch=7, e=.9, walkT=.60, stride=.21, lift=.05, fl=.075, sway=5, bob=.014, armsw=.3, arm=(.36, -.86, .24), pup=1)
    cl, N, g, u, lg, tm = clips(sk, st); far = (4, 1, 3, 1)
    def idle(t):  # nobody home; one eyelid twitches
        b = S(t); p = N(); p.add(chest=(b, 0, 0), hipr=(0, 0, b)); p.head = (-7 - b, 3 * S(t, .2), 2 * b); p.gaze = (5, 2, -5, 2); tw = blink(t, .30, .335, .37, w=.014) * .7; x = blink(t, .72, w=.03); p.lid = (max(.02, x), max(.04, tw, blink(t, .745, w=.03))); p.x['ear_R'] = ((0, 0, 20 * bump(t, .5, .53)), (0, 0, 0), 1); p.mouth = (.55, .10); p.pup = 1 - .12 * bump(t, .3, .4); return p
    def stare(fn, m=None):
        def f(t): p = fn(t); q = p.gaze; p.gaze = (q[0] * .4 + 5, 2, q[0] * .4 - 5, 2); p.lid = tuple(min(x, .9) if x > .5 else 0.0 for x in p.lid); return p
        return f
    for n in ('walk', 'work', 'talk', 'carry', 'cheer'): d, l, f = cl[n]; cl[n] = (d, l, stare(f))
    def panic(t):  # frozen solid, vibrating
        v = S(t, 0, 9); p = N(); p.set(hL=(.30, .10 + .03 * v, .42), hR=(.30, .10 - .03 * v, .42), hrL=(-50, 0, 0), hrR=(-50, 0, 0), pole=(1, -.6, -.4), hip=V(.004 * v, 0, 0), chest=(-5, 0, 1.4 * v), head=(-7, 2 * v, 1.5 * S(t, .3, 9)), pup=.55, brow=(.7, -20), gaze=(7, 3, -7, 3), lid=(0, 0)); p.sq = 1.03 + .01 * S(t, 0, 2); p.mouth = (1.1, .75 + .2 * v); return p
    def playdead(t):
        q = K(t, (0, 0), (.09, -.10), (.13, -.07), (.30, 1, 'inn'), (.36, .93, 'out'), (.42, 1, 'inn'), (1, 1)); f = np.clip(q, 0, 1); s0 = smooth((t - .05) / .1); p = N(); H = C['hips'][1]; p.sit = 1 if t > .13 else 0
        p.hipr = (-90 * q, 0, 0); y = H * np.cos(np.radians(90 * f)) * 1.0 + .108 * np.sin(np.radians(90 * f)); p.hip = V(0, y - H, -.02 - H * .55 * np.sin(np.radians(90 * f))); tw = bump(t, .66, .70) + bump(t, .72, .75); up = smooth((t - .30) / .12)
        p.fL = (.012, .05 * up, .085 * up + .03 * tw, 20 * up + 25 * tw, 0); p.fR = (.012, .035 * up, .070 * up, 14 * up, 0); a = np.array(g['arm']); st_ = np.array((.55, .20, .72)); p.hL = a * (1 - s0) + st_ * s0; p.hR = p.hL + np.array((-.05, .1, .0)) * s0; p.hrL = (40 * up, 0, 0); p.hrR = (46 * up, 0, 0)
        p.chest = (0, 0, 0); p.head = (-7 * (1 - f) + 4 * f, 30 * up, 9 * up); p.lid = (0, 0) if t < .34 else (.0, .55); p.gaze = (5 + 14 * up, 2 + 16 * up, -5 - 14 * up, 2 - 14 * up); p.pup = K(t, (0, 1), (.08, .5), (.4, .5), (.5, 1), (1, 1)); p.mouth = (1, K(t, (0, .1), (.06, .9, 'out'), (.3, .9), (.42, .6), (1, .55))); p.brow = (.25 + .4 * s0, -18)
        for i in range(1, 6): p.x[f'tail{i}'] = ((K(i, (1, 62), (2, 26), (5, 0)) * f, 0, -8 * f), (0, 0, 0), 1)
        return p
    cl['idle'] = (4.0, True, idle); cl['panic'] = (.9, True, panic); cl['playdead'] = (2.6, False, playdead); export('possum', sk, dict(body=P), cl, .9, dict(walkSpeed=speed(.21, .60), carrySpeed=speed(.21, .60 * 1.12)), warp=(1.06, .93, 1.12))

# ------------------------------------------------------------------ shark, the investor
def shark():
    C = dict(browk=.45, hips=(0, .52, 0), spine=(0, .70, 0), chest=(0, .90, 0), neck=[(0, 1.10, .0)], head=(0, 1.17, .01), arm=[(.255, 1.02, 0), (.385, .85, .02), (.445, .66, .07)], leg=[(.125, .45, 0), (.140, .27, .02), (.145, .09, 0)],
             eye=(.160, 1.420, .170), eye_r=.054, brow=(.158, 1.488, .19), mouth=(0, 1.285, .27), tail=[(0, .52, -.18), (0, .42, -.40), (0, .50, -.60)], tailk=(110, 7, 30), extra=[('tie', (0, 1.02, .22), 'chest', (0, .72, .27), 160, 8, 22), ('fin', (0, 1.53, -.08), 'head', (0, 1.72, -.22), 300, 10, 14)])
    sk = biped(C); SU, SD, G, B = '#443a5e', '#2f2743', '#6f8a9c', '#eee6d8'
    b = Blob(.07); b.ell('hips', (0, .545, 0), (.268, .19, .232)); b.ell('spine', (0, .75, .01), (.275, .19, .240)); b.box('chest', (0, .97, 0), (.285, .125, .20), .115, k=.09)
    for s, d in ((1, 'L'), (-1, 'R')):
        f = m_(s); a, e, w = map(f, C['arm']); l, kn, an = map(f, C['leg']); b.cap('arm_' + d, a, e, .104, .090, k=.05); b.cap('fore_' + d, e, w, .090, .086, k=.03); b.cap('leg_' + d, l, kn, .122, .100, k=.05); b.cap('shin_' + d, kn, an + (0, .01, 0), .100, .094, k=.03)
    Ah, Aw = np.array(C['arm'][1]), np.array(C['arm'][2]); u_ = unit(Aw - Ah); cu = lambda p: np.maximum(-((np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - (Aw + u_ * .020)) @ u_), .30 - np.abs(p[:, 0]))
    V1 = poly2([(-.095, 1.16), (.095, 1.16), (.006, .73), (-.006, .73)]); hem = lambda p: np.maximum(np.maximum(np.abs(p[:, 1] - .455 - .10 * np.abs(p[:, 0])) - .010, np.abs(p[:, 0]) - .27), -9)
    P = [blob_mesh(b, .020, 1400, SU, [(front(V1, .02), 'white'), (cu, 'white'), (hem, SD)], tol=.006)]
    for s, d in ((1, 'L'), (-1, 'R')):
        P.append(patch(poly2([(s * .006, .715), (s * .100, 1.115), (s * .185, 1.045), (s * .150, .985), (s * .182, .965)][::s]), (min(0, s * .2), .70), (max(0, s * .2), 1.13), .040, b, .014, SD, edge=.006))
        P.append(patch(poly2([(s * .09, .60), (s * .205, .612), (s * .205, .645), (s * .09, .633)], .003), (min(0, s * .22), .58), (max(0, s * .22), .66), .05, b, .012, SD, edge=.005))
        f = m_(s); q = Blob(.02); q.ell('foot_' + d, f((.150, .058, .062)), (.090, .062, .165)); q.box('foot_' + d, f((.150, .014, .055)), (.072, .012, .134), .011, k=.01); P.append(blob_mesh(q, .015, 230, 'ink', [(lambda p: p[:, 1] - .020, 'brick')], mat='gloss', smooth=0))
        n = f((.95, .2, -.3)); q = Blob(.02); H = 'hand_' + d; q.cap(H, f(Aw), f((.475, .545, .105)), .064, .072, flat=(n, 1.35)); q.cap(H, f((.475, .545, .105)), f((.485, .455, .110)), .070, .030, flat=(n, 1.5)); q.cap(H, f((.450, .590, .12)), f((.440, .535, .190)), .034, .022); P.append(blob_mesh(q, .014, 300, G, smooth=0))
    P.append(patch(poly2([(.105, .985), (.160, .995), (.165, 1.02), (.145, 1.045), (.130, 1.02), (.112, 1.05)][::-1]), (.09, .97), (.18, 1.06), .03, b, .016, 'tomato', edge=.004))
    for y in (.695, .625): P.append(sphere(onto(b, .02, y) + (0, 0, .004), (.017, .017, .009), 'mustard', 'spine', 10, 5, 'gloss'))
    P.append(patch(poly2([(-.024, 1.075), (.024, 1.075), (.055, .775), (0, .715), (-.055, .775)], .003), (-.07, .70), (.07, 1.09), .032, b, .020, 'mustard', edge=.007, bone='tie', paints=[(lambda u, v: np.abs(((v + u * .7) % .10) - .05) - .012, '#c98722')]))
    P.append(patch(poly2([(-.042, 1.105), (.042, 1.105), (.026, 1.045), (-.026, 1.045)], .005), (-.06, 1.03), (.06, 1.12), .03, b, .034, 'mustard', edge=.012))
    P.append(lathe([(.080, -.016), (.090, -.012), (.090, .012), (.080, .016)], 16, 'mustard', 'fore_L', 'gloss').xf(arc((0, 1, 0), u_), Aw - u_ * .004)); P.append(sphere(Aw + (.080, .03, .03), (.018, .028, .028), 'cream', 'fore_L', 10, 6, 'gloss'))
    h = Blob(.07); h.ell('head', (0, 1.325, .0), (.232, .200, .225)); h.cap('neck', (0, 1.06, 0), (0, 1.24, .0), .165, .19, k=.06); h.cap('head', (0, 1.375, .03), (0, 1.425, .43), .180, .046, k=.10); h.ell('head', (0, 1.265, .10), (.200, .110, .175), k=.05)
    h.cap('fin', (0, 1.47, .0), (0, 1.660, -.185), .125, .036, k=.03, flat=((1, 0, 0), 3.2)); under = lambda p: np.maximum(p[:, 1] - 1.352 - .11 * np.clip(p[:, 2], 0, .5), -.02 - p[:, 2] - .10 * (1.35 - p[:, 1]))
    P.append(blob_mesh(h, .018, 1300, G, [(under, B)]))
    P += eyes(C['eye'], C['eye_r'], '#5d7789', pup=.60, outd=30, look=(0, 0))
    for s, d in ((1, 'L'), (-1, 'R')):
        P.append(tube([m_(s)((.108, 1.474, .238)), m_(s)((.160, 1.489, .212)), m_(s)((.212, 1.476, .150))], [.010, .016, .010], '#4e6473', 'brow_' + d, 6)); P.append(sphere((s * .036, 1.445, .445), (.012, .008, .010), 'ink', 'head', 8, 5))
        for k in range(3):
            y = np.linspace(1.20 + .012 * k, 1.315 - .012 * k, 5); z = .030 - .038 * k; x = np.full(5, .5)
            for _ in range(50): x -= np.clip(h(np.stack([x, y, np.full(5, z)], 1)), -.05, .3) * .8
            P.append(tube(np.stack([s * (x + .001), y, z - .02 * np.sin(np.linspace(0, np.pi, 5))], 1), [.002, .006, .007, .006, .002], '#93a4a8', 'head', 5))
    Z = lambda u, w: np.abs((u + 5) % w - w / 2); shape = poly2([(-.150, 1.318), (-.075, 1.296), (0, 1.290), (.075, 1.296), (.150, 1.318), (.128, 1.255), (.070, 1.205), (0, 1.190), (-.070, 1.205), (-.128, 1.255)], .003)
    top = lambda u: 1.290 + 1.25 * u * u; bot = lambda u: 1.190 + 3.6 * u * u
    P.append(mouth(h, shape, C['mouth'], (-.165, 1.175), (.165, 1.335), .026, teeth=union(lambda u, v: top(u) - .042 + Z(u, .044) * 1.7 - v, lambda u, v: v - bot(u) - .032 + Z(u + .022, .044) * 1.5), h=.006))
    P.append(line(h, [(-.168, 1.330), (-.150, 1.312), (-.075, 1.290), (0, 1.284), (.075, 1.290), (.150, 1.312), (.168, 1.330)], .008, '#a99fa0', n=2)); 
    t = Blob(.04); t.cap('hips', (0, .53, -.12), (0, .47, -.26), .13, .11); t.cap('tail1', (0, .52, -.18), (0, .42, -.40), .125, .080); t.cap('tail2', (0, .42, -.40), (0, .49, -.58), .078, .045); t.cap('tail2', (0, .47, -.55), (0, .74, -.74), .062, .020, flat=((1, 0, 0), 2)); t.cap('tail2', (0, .47, -.55), (0, .30, -.70), .050, .016, flat=((1, 0, 0), 2)); P.append(blob_mesh(t, .018, 560, G, [(lambda p: p[:, 1] - .40 - .45 * np.maximum(0, -.42 - p[:, 2]) * 0 + (p[:, 2] < -.5) * 1.0, B)], smooth=4))
    st = dict(lid=.36, tilt=10, brow=(0, 9), slouch=-2, e=.8, walkT=.86, stride=.52, lift=.09, fl=.15, sway=4, bob=.022, armsw=.45, arm=(.42, -.84, .18), headup=-9, mouthw=1, pup=1)
    cl, N, g, u, lg, tm = clips(sk, st); grin = lambda p, a=.42: p.set(mouth=(1, max(a, p.mouth[1])))
    def gr(n, a=.42): d, l, f = cl[n]; cl[n] = (d, l, lambda t: grin(f(t), a))
    for n in ('idle', 'walk', 'carry', 'talk'): gr(n)
    gr('work', .3); gr('cheer', .6)
    def panic(t):  # tugging at the tie, sweating money
        a = S(t, 0, 4); b = S(t); p = N(); w = S(t, 0, 2); p.set(hR=(-.30 + .04 * a, -.02 + .05 * abs(b), .62), hL=(.62, .75 + .12 * w, .3), hrL=(0, 0, 25 * a), pole=(1, -.5, -.3), hip=V(.014 * w, -.02, 0), hipr=(0, 0, 3 * w), chest=(-3, 10 * b, 2 * a), head=(-6 + 2 * a, -24 * b, 5 * a), lid=(0, 0), tilt=-10, brow=(.8, -18), pup=.5, gaze=(-18 * b, 0), mouth=(.92, .88 + .12 * a)); p.x['tie'] = ((-16, 0, 14 * a), (0, 0, 0), 1); p.sq = 1 + .015 * S(t, 0, 4); return p
    cl['panic'] = (.9, True, panic); d, l, f = cl['cheer']; cl['cheer'] = (1.05, l, f); d, l, f = cl['talk']; cl['talk'] = (2.3, l, f)
    export('shark', sk, dict(body=P), cl, 1.7, dict(walkSpeed=speed(.52, .86), carrySpeed=speed(.52, .86 * 1.12)), warp=(1.04, .80, 1.36))
if __name__ == '__main__':
    for n in sys.argv[1:] or ('pigeon', 'capybara', 'goose', 'possum', 'shark'): globals()[n]()
