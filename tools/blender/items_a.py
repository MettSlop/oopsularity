"""COMPUTE machines"""
import math, numpy as np
from items_lib import *


def calc(g):
    with g.at((-.01, 0, -.01), sc=.95): calc_(g)


def calc_(g):
    # milk crate
    for y in (.0, .16):
        for a in range(4):
            with g.at((0, y, 0), (0, 90 * a, 0)):
                g.add(box(.7, .07, .03, .01), 'tomato', 'satin', (0, 0, .34))
    for sx in (-1, 1):
        for sz in (-1, 1): g.add(box(.06, .26, .06, .015), 'tomato', 'satin', (sx * .33, 0, sz * .33))
    for a in range(4):
        for i in range(5):
            with g.at((0, 0, 0), (0, 90 * a, 0)): g.add(box(.03, .14, .018, .005), 'tomato', 'satin', (-.24 + .12 * i, .05, .34))
    g.add(box(.62, .02, .62, .004), 'ink', pos=(0, .1, 0))
    # pizza box, tipped forward so the camera can read it
    with g.at((0, .25, .04), (9, 0, 0)):
        g.add(box(.84, .02, .84, .005), 'card')
        for a in range(4):
            with g.at((0, 0, 0), (0, 90 * a, 0)): g.add(box(.84, .08, .016, .005), 'woodl' if a % 2 else 'card', pos=(0, 0, .415), rot=(-5, 0, 0))
        g.add(sheet(.8, .8, 4, 4, lambda u, v: (u * .39, .024, -v * .39), two=False), 'tan')
        g.add(ball(.12, .004, .09, 10, 4), mix('card', 'brick', .5), pos=(.22, .024, -.2))
        cols = ['teal', 'mustard', 'cream', 'tomato', 'mint']
        spots = [(-.25, .22, 8), (.0, .25, -6), (.26, .2, 5), (-.26, -.16, -9), (-.01, -.13, 4)]
        for i, (x, z, r) in enumerate(spots):
            with g.at((x, .025, z), (0, r, 0)):
                g.add(box(.2, .05, .29, .016), cols[i], 'satin', rot=(4, 0, 0))
                with g.at((0, .052, 0), (-86, 0, 0)):
                    g.add(box(.165, .066, .01, .003, cen=True), 'ink', 'satin', (0, .095, 0))
                    g.text(['80085', '404', '1+1=3', '7', '0.0'][i], (0, .095, .008), .042, ['glow_mint', 'glow_mustard', 'glow_mint', 'glow_tomato', 'glow_mustard'][i], w=.17, mat=['glow_mint', 'glow_mustard', 'glow_mint', 'glow_tomato', 'glow_mustard'][i], wob=0)
                    for r_ in range(4):
                        for c in range(4): g.add(box(.032, .028, .016, .005, (1, 1, 1), cen=True), 'tomato' if (c == 3 and i != 3) else ('ink' if i in (1, 2, 4) else 'cream'), 'satin', (-.063 + .042 * c, .035 - .045 * r_, .003))
                g.tape((-.0, .056, .15), (4, 90, 0), .11, .05)
        # the last slice, load-bearing
        with g.at((.27, .03, -.2), (0, -30, 0)):
            g.add(ext([(-.1, .13), (0, -.17), (.1, .13)], .022, .006), 'mustard', 'satin', rot=(-90, 0, 0)); g.add(tube([(-.105, .012, -.135), (0, .02, -.155), (.105, .012, -.135)], .024, 7), 'woodl')
            for p in ((-.03, -.06), (.035, -.03), (0, .05)): g.add(cyl(.028, .012, .004, 10), 'brick', 'satin', (p[0], .01, p[1]))
        # lid
        with g.at((0, .075, -.42), (-14, 0, 0)):
            g.add(box(.84, .84, .018, .005), 'card'); 
            for sx in (-1, 1): g.add(box(.014, .8, .07, .004), 'woodl', pos=(sx * .41, .02, .035))
            g.add(box(.82, .014, .07, .004), 'woodl', pos=(0, .815, .035))
            g.add(torus(.3, .011, 24, 4), 'tomato', pos=(0, .43, .012)); g.text('BIG', (0, .52, .016), .15, 'tomato', w=.2); g.text('BRAIN', (0, .35, .016), .095, 'tomato', w=.2)
            g.tape((.35, .8, .02), (90, 40, 0), .2, .06); 
    pts = [(-.25, .37, .1), (-.12, .43, .06), (0, .36, .1)]; g.wire(pts, 'tomato', .008); g.wire([(0, .36, .1), (.12, .44, .04), (.26, .37, .06)], 'ink', .008)
    g.wire([(-.28, .42, -.15), (-.38, .4, -.4), (-.3, .12, -.4), (-.2, .07, -.39)], 'ink', .011)
    g.plug((-.2, .07, -.37), (0, 180, 0)); g.empty('smoke', (0, .5, 0))


def laptop_(g, w, d, c, ang, screen=None, sc='glow_mint'):
    """hinge at the back; screen(g) draws in lid space facing the user"""
    g.add(box(w, .028, d, .01), c, 'satin'); g.add(box(w * .9, .004, d * .5, .001), 'ink', pos=(0, .027, -d * .12))
    for r in range(4):
        for k in range(8): g.add(box(w * .085, .009, d * .085, .002, (1, 1, 1)), 'plum', 'satin', (w * (-.36 + .103 * k), .028, d * (-.3 + .11 * r)))
    g.add(box(w * .26, .003, d * .2, .001), 'grey', 'satin', (0, .027, d * .32))
    with g.at((0, .03, -d / 2), (90 - ang, 0, 0)):
        g.add(box(w, d * .98, .02, .008), c, 'satin', (0, 0, -.004)); g.add(box(w * .92, d * .86, .004, .001), 'ink', 'satin', (0, .06 * d, .007))
        if screen: g.add(box(w * .84, d * .74, .004, .001, (1, 1, 1)), mat=sc, pos=(0, .12 * d, .009)); screen(g)


def laptop(g):
    # splay-legged stool
    g.add(cyl(.33, .05, .015, 24), 'woodl', 'satin', (0, .44, 0)); g.add(cyl(.27, .02, .005, 20), 'woodd', pos=(0, .425, 0))
    for a in range(4):
        with g.at(rot=(0, 45 + 90 * a, 0)):
            g.add(rod((0, .44, .22), (0, 0, .4), .032, 8, .022), 'wood', 'satin'); g.add(rod((0, .16, .345), (.345, .16, 0), .014, 6), 'wood', 'satin')
    y = .49
    st = [(.62, .44, 'silver', 6), (.56, .42, 'plum', -14), (.6, .42, 'mustard', 10)]
    for i, (w, d, c, r) in enumerate(st):
        with g.at((g.u(.02), y, g.u(.015)), (0, r, 0)):
            g.add(box(w, .03, d, .01), c, 'satin'); 
            with g.at((0, .032, -d / 2), (-4, 0, 0)): g.add(box(w, .026, d, .01), c, 'satin', (0, 0, d / 2)); g.add(cyl(.045, .003, .001, 12), 'cream', 'satin', (0, .026, d / 2))
            g.led((-w * .4, .015, d / 2), ['mint', 'tomato', 'mustard'][i], .01); g.led((-w * .34, .015, d / 2), 'mustard', .01)
        y += .075
    def crack(g):
        for p in ([(.05, .3), (.13, .23), (.2, .24), (.27, .16)], [(.13, .23), (.1, .13), (.03, .07)], [(.13, .23), (.15, .33), (.23, .38)], [(.05, .3), (-.06, .33)], [(.05, .3), (.06, .38)], [(.05, .3), (-.02, .2), (-.12, .17)]):
            g.add(tube([(a, b, .0125) for a, b in p], .0045, 3, 0), 'ink')
        g.text('HALP', (-.13, .29, .013), .075, 'ink', w=.2)
        with g.at((.2, .335, .014), (0, 0, 35)): g.add(box(.15, .05, .006, .002, (1, 1, 1), cen=True), 'pink'); g.add(box(.05, .05, .009, .002, (1, 1, 1), cen=True), 'cream')
    with g.at((0, y, .0), (0, 4, 0)):
        laptop_(g, .66, .45, 'teal', 112, crack)
        g.note((-.29, .12, -.238), (0, 0, -8), .1, 'mustard')
        g.add(ball(.02, .012, .02, 8, 4), 'mustard', pos=(.1, .036, .12)); g.add(ball(.014, .01, .02, 8, 4), 'mustard', pos=(.17, .036, .16))
    # mug of cold coffee balanced on the corner
    with g.at((.24, y + .03, .13)):
        g.add(lathe([(0, 0), (.045, 0), (.052, .01), (.056, .1), (.05, .1), (.047, .02), (0, .02)], 14), 'tomato', 'satin'); g.add(cyl(.05, .004, .001, 12), 'woodd', 'satin', (0, .08, 0)); g.add(torus(.03, .009, 10, 5), 'tomato', 'satin', (.07, .05, 0))
    g.wire([(-.25, .52, -.2), (-.4, .5, -.25), (-.38, .2, -.33), (-.2, .05, -.4)], 'ink', .011); g.wire([(.27, .6, -.18), (.42, .5, -.12), (.4, .3, -.1), (.3, .47, -.22)], 'cream', .009)
    g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, y + .1, -.1))


def phone(g, w, h, c, scr, style=0):
    """hangs from its top edge at the origin, facing +Z"""
    with g.at((0, -h, 0)):
        if style == 2:   # brick phone
            g.add(box(w, h, .07, .014), c, 'satin'); g.add(cyl(.013, .14, .005, 7), 'ink', 'satin', (w * .32, h, 0)); g.add(box(w * .74, h * .2, .01, .002), mat='glow_' + scr, pos=(0, h * .66, .035)); g.add(box(w * .5, .012, .01, .003), 'ink', pos=(0, h * .91, .035))
            for r in range(4):
                for k in range(3): g.add(box(w * .2, h * .07, .016, .004, (1, 1, 1)), 'cream', 'satin', (w * (-.27 + .27 * k), h * (.1 + .125 * r), .036))
        elif style == 1:  # flip phone
            g.add(box(w, h * .48, .035, .012), c, 'satin', (0, h * .52, 0), (0, 0, 0)); g.add(box(w * .74, h * .33, .006, .002), mat='glow_' + scr, pos=(0, h * .6, .017)); g.add(rod((-w * .4, h * .5, .012), (w * .4, h * .5, .012), .02, 8), 'silver', 'satin')
            with g.at((0, h * .48, .02), (-32, 0, 0)):
                g.add(box(w, h * .46, .03, .012), c, 'satin', (0, -h * .46, 0))
                for r in range(4):
                    for k in range(3): g.add(box(w * .2, h * .06, .01, .003, (1, 1, 1)), 'cream', 'satin', (w * (-.27 + .27 * k), -h * (.42 - .09 * r), .016))
        else:
            g.add(box(w, h, .026, .011), c, 'satin'); g.add(box(w * .86, h * .74, .006, .002), mat='glow_' + scr, pos=(0, h * .14, .012)); g.add(cyl(w * .09, .006, .002, 10), 'ink', 'satin', (0, h * .07, .012), (90, 0, 0)); g.add(box(w * .3, .008, .006, .002), 'ink', pos=(0, h * .93, .012))
    for sx in (-w * .25, w * .25):  # pegs
        for z in (-1, 1): g.add(box(.02, .1, .014, .004), 'woodl', pos=(sx, -.045, z * .024), rot=(z * 8, 0, 0))


def phones(g):
    W = .44
    for x in (-W, W):  # X frame
        g.add(rod((x, 0, .43), (x, .92, -.36), .019, 8), 'cream', 'satin'); g.add(rod((x, 0, -.43), (x, .92, .36), .019, 8), 'cream', 'satin'); g.add(ball(.032, seg=8, rows=6), 'tomato', 'satin', (x, .46, 0))
        for z in (-.43, .43): g.add(cyl(.028, .05, .01, 8), 'ink', pos=(x, 0, z * .985))
    rods = [(.92, .36), (.92, 0), (.92, -.36), (.6, .085), (.3, .30)]
    for y, z in rods: g.add(rod((-W, y, z), (W, y, z), .012, 6), 'silver', 'metal')
    for x in (-W, W): g.add(rod((x, .92, -.37), (x, .92, .37), .015, 6), 'cream', 'satin')
    A = [(-.29, .36, .2, .3, 'ink', 'mint', 0, 0), (.0, .36, .17, .31, 'tomato', 'mustard', 1, 6), (.28, .36, .17, .33, 'mustard', 'mint', 2, -4),
         (-.24, 0, .19, .34, 'cream', 'tomato', 0, 8), (.05, 0, .2, .33, 'teal', 'mustard', 0, -6), (.31, 0, .18, .3, 'plum', 'mint', 0, 5),
         (-.3, -.36, .17, .32, 'teal', 'mint', 2, 4), (-.03, -.36, .2, .3, 'cream', 'mint', 0, -5)]
    for x, z, w, h, c, s, st, r in A:
        with g.at((x, .925, z), (g.u(7), r, g.u(3))): phone(g, w, h, c, s, st)
    # one honest sock
    with g.at((.27, .93, -.36), (0, 0, 0)):
        g.add(tube([(0, .01, 0), (0, -.14, .0), (0, -.25, .01), (.0, -.31, .06), (0, -.32, .13)], [.05, .05, .052, .055, .035], 9, 3), 'tomato'); 
        for y in (-.04, -.09): g.add(tube([(0, y, 0), (0, y - .025, 0)], .053, 9, 0), 'cream')
        for z in (-1, 1): g.add(box(.02, .1, .014, .004), 'woodl', pos=(0, -.04, z * .052))
    # charging spaghetti into one overworked brick
    for i, (x, z, c) in enumerate([(-.29, .36, 'ink'), (0, .36, 'cream'), (.05, 0, 'tomato'), (-.24, 0, 'mustard'), (.31, 0, 'ink')]):
        g.wire([(x, .6, z), (x * .9, .4, z * .7 + .04), (x * .4 + g.u(.05), .18, g.u(.1)), (-.02 + .05 * (i - 2), .07, 0)], c, .008, 4)
    g.add(box(.34, .08, .16, .018), 'ink', 'satin', (0, 0, 0)); g.led((.12, .05, .083), 'tomato', .014); g.led((.08, .05, .083), 'mustard', .014)
    g.wire([(-.1, .04, -.06), (-.2, .02, -.2), (-.2, .05, -.4)], 'ink', .012); g.plug((-.2, .05, -.42), (0, 180, 0)); g.empty('smoke', (0, .95, 0))


def pad(g, c):
    p = [(-.13, -.06), (-.09, -.075), (-.05, -.02), (.05, -.02), (.09, -.075), (.13, -.06), (.12, .03), (.08, .055), (-.08, .055), (-.12, .03)]
    g.add(ext(p, .04, .012), c, 'satin')
    g.add(box(.045, .014, .01, .002, cen=True), 'ink', 'satin', (-.07, .015, .022)); g.add(box(.014, .045, .01, .002, cen=True), 'ink', 'satin', (-.07, .015, .022))
    for q, k in (((.055, .015), 'tomato'), ((.085, .015), 'mint'), ((.07, .032), 'mustard')): g.add(cyl(.01, .012, .003, 7), k, 'satin', (*q, .018), (90, 0, 0))


def consoles(g):
    # trolley basket, wider at the top and the front
    def P(u, v, y): return ((.29 + .09 * y) * u, .36 + .42 * y, v * .3 + (.1 * y + .02) * v + .03)
    c, m = 'silver', 'metal'
    for y in (0, .33, .66, 1):
        q = [P(-1, -1, y), P(1, -1, y), P(1, 1, y), P(-1, 1, y)]; g.add(tube(q, .017 if y == 1 else .009, 5, 0, True), 'tomato' if y == 1 else c, 'satin' if y == 1 else m)
    for i in range(7):
        t = -1 + i / 3
        for v in (-1, 1):
            g.add(rod(P(t, v, 0), P(t, v, 1), .007, 4), c, m); g.add(rod(P(v, t, 0), P(v, t, 1), .007, 4), c, m)
        g.add(rod(P(t, -1, 0), P(t, 1, 0), .007, 4), c, m)
    g.add(tube([P(-1, -1, 1), (-.39, .93, -.42), (.39, .93, -.42), P(1, -1, 1)], .018, 6, 0), c, m); g.add(rod((-.36, .93, -.42), (.36, .93, -.42), .03, 9), 'tomato', 'satin')
    for x in (-.27, .27): g.add(tube([(x, .36, .28), (x, .3, -.2), (x, .14, -.32), (x, .13, .33)], .017, 6, 3), c, m); 
    g.add(rod((-.27, .14, -.3), (.27, .14, -.3), .012, 6), c, m); g.add(rod((-.27, .13, .3), (.27, .13, .3), .012, 6), c, m)
    for i, (x, z) in enumerate(((-.27, -.3), (.27, -.3), (-.27, .32), (.27, .32))):   # one wheel has opinions
        with g.at((x, .065, z), (0, 65 if i == 3 else g.u(8), 0)): g.add(cyl(.065, .04, .012, 14), 'ink', pos=(.02, 0, 0), rot=(0, 0, 90)); g.add(cyl(.03, .05, .006, 8), 'cream', 'satin', (.025, 0, 0), (0, 0, 90)); g.add(box(.05, .06, .05, .01), c, m, (0, .045, 0))
    # generic consoles, thrown in
    with g.at((-.08, .4, -.05), (0, 8, 5)): g.add(box(.44, .16, .4, .02), 'plum', 'satin'); g.led((-.1, .06, .2), 'tomato')
    with g.at((.02, .57, -.04), (6, -14, -7)):  # cartridge machine
        g.add(box(.52, .13, .4, .025), 'cream', 'satin'); g.add(box(.3, .05, .22, .012), 'grey', 'satin', (0, .125, -.04)); g.add(box(.2, .17, .05, .01), 'teal', 'satin', (0, .13, -.04)); g.add(box(.15, .09, .004, .001), 'mustard', pos=(0, .19, -.013))
        for x in (-.19, .19): g.add(box(.06, .03, .1, .008), 'tomato', 'satin', (x, .125, .06))
        g.add(box(.4, .012, .006, .002), 'ink', pos=(0, .06, .2)); g.led((.19, .035, .203), 'mint', .014)
    with g.at((-.24, .52, .16), (16, 28, 68)):  # thin standing one
        g.add(box(.42, .08, .3, .015), 'ink', 'satin'); g.add(box(.42, .012, .31, .003), mat='glow_mint', pos=(0, .036, 0))
    with g.at((.2, .62, .22), (30, -25, 14)):  # disc one with lid open
        g.add(box(.28, .08, .26, .03), 'mustard', 'satin'); g.add(cyl(.1, .008, .002, 18), 'silver', 'metal', (0, .08, 0)); g.add(cyl(.03, .014, .003, 10), 'ink', 'satin', (0, .08, 0))
        with g.at((0, .08, -.12), (-62, 0, 0)): g.add(cyl(.12, .015, .005, 18), 'mustard', 'satin', (0, 0, .12))
    # pads dangling over the side
    g.wire([(.2, .7, .1), (.36, .84, .14), (.42, .7, .16), (.42, .5, .16)], 'ink', .008); 
    with g.at((.43, .44, .16), (0, 90, 8)): pad(g, 'tomato')
    g.wire([(-.1, .7, .3), (-.12, .83, .42), (-.12, .72, .46), (-.1, .56, .46)], 'ink', .008); 
    with g.at((-.1, .5, .46), (0, 0, -10)): pad(g, 'teal')
    g.wire([(0, .5, -.2), (0, .3, -.4), (-.1, .1, -.42)], 'ink', .011); g.plug((-.1, .08, -.42), (0, 180, 0)); g.empty('smoke', (0, .85, 0))


def tower(g):
    with g.at((0, .014, .05), sc=.97): tower_(g)


def tower_(g):
    # rides on RC-car wheels
    for x in (-1, 1):
        for z in (-.24, .24):
            with g.at((x * .27, .13, z), (0, 0, -90 * x)):
                g.add(lathe([(0, 0), (.09, 0), (.13, .02), (.135, .06), (.13, .1), (.085, .12), (.075, .09), (0, .09)], 16), 'ink', 'matte')
                g.add(cyl(.045, .11, .01, 6), 'mustard', 'satin')
                for k in range(8): g.add(box(.03, .1, .02, .005, (1, 1, 1)), 'ink', pos=(.134 * math.sin(k * math.pi / 4), .01, .134 * math.cos(k * math.pi / 4)), rot=(0, k * 45, 0))
    g.add(rod((-.27, .13, .24), (.27, .13, .24), .02, 6), 'silver', 'metal'); g.add(rod((-.27, .13, -.24), (.27, .13, -.24), .02, 6), 'silver', 'metal')
    g.add(box(.44, .06, .82, .02), 'ink', 'satin', (0, .15, 0))
    W, H, D = .42, .72, .68
    with g.at((0, .2, 0)):
        c = 'tomato'
        g.add(box(W, .05, D, .015), c, 'satin'); g.add(box(W, .05, D, .015), c, 'satin', (0, H - .05, 0)); g.add(box(.03, H, D, .012), c, 'satin', (-W / 2 + .015, 0, 0)); g.add(box(W, H, .03, .012), c, 'satin', (0, 0, -D / 2 + .015))
        for z in (-1, 1): g.add(box(.04, H, .04, .012), c, 'satin', (W / 2 - .02, 0, z * (D / 2 - .02)))
        g.add(box(.05, H, .03, .01), c, 'satin', (W / 2 - .025, 0, D / 2 - .015)); g.add(box(.04, H, .03, .01), c, 'satin', (-W / 2 + .02, 0, D / 2 - .015))
        g.add(box(.02, H - .08, D - .08, .004), 'plum', pos=(-W / 2 + .045, .04, 0))
        # guts behind the window
        g.add(box(W - .08, .01, D - .08, .002), 'ink', 'satin', (0, .052, 0)); g.add(box(W - .08, H - .1, .01, .002), 'ink', 'satin', (0, .05, -D / 2 + .037))
        with g.at((-W / 2 + .06, .08, 0), (0, 90, 0)): g.pcb(.5, .55, (0, 0, 0), chips=9)
        with g.at((.08, .1, -.02), (0, 90, 0)):   # a graphics card with its best side out
            g.add(box(.5, .2, .07, .02), 'mustard', 'satin'); g.add(box(.46, .012, .012, .003), mat='glow_mint', pos=(0, .2, .03))
            for x in (-.13, .13): g.add(cyl(.085, .01, .004, 16), 'ink', 'satin', (x, .1, .033), (90, 0, 0)); g.rotor(.078, 7, 'cream', None, (x, .1, .045))
        g.casefan(.1, (.0, .5, -.08), (0, 90, 0), 'spin_cpu', 'silver', 'tomato', ring='glow_mustard')
        for i, k in enumerate(('glow_mint', 'glow_mustard', 'glow_tomato', 'glow_mint')): g.add(box(.07, .17, .014, .003), mat=k, pos=(-.02, .41, .1 + .04 * i))
        g.wire([(-.1, .32, -.24), (.05, .36, -.27), (.06, .27, -.22)], 'tomato', .012)
        for z in (-1, 1): g.add(box(.012, H - .14, .012, .002), mat='glow_tomato', pos=(W / 2 - .045, .07, z * (D / 2 - .05)))
        g.add(box(.008, H - .1, D - .08, .002), 'mint', 'glass', (W / 2 - .012, .05, 0), a=.16)
        # front fans + one too many everywhere else
        g.casefan(.145, (0, .19, D / 2 + .02), (0, 0, 0), 'spin_a', 'ink', 'mint', ring='glow_mint'); g.casefan(.145, (0, .53, D / 2 + .02), (0, 0, 0), 'spin_b', 'ink', 'mustard', ring='glow_tomato')
        g.casefan(.15, (-.03, H + .03, .15), (-90, 0, 0), 'spin_c', 'ink', 'cream', ring='glow_mint')
        with g.at((.13, H, .28), (0, 0, 0)):   # desk-lamp arm fan, just in case
            g.add(tube([(0, 0, 0), (.06, .14, 0), (.03, .26, .0)], .014, 6, 4), 'silver', 'metal'); g.casefan(.095, (.03, .33, .02), (-12, 40, 0), 'spin_d', 'mustard', 'tomato')
        # spoiler
        for x in (-.12, .12): g.add(ext([(-.03, 0), (.05, 0), (-.03, .2), (-.09, .2)], .02, .004), 'ink', 'satin', (x, H, -.24), (0, -90, 0))
        def wing(u, v): return (u * .37, .03 * math.sin((v + 1) * 1.3) - .05 * v, -v * .11)
        with g.at((0, H + .22, -.27), (0, 0, 0)):
            g.add(sheet(1, 1, 4, 4, wing), 'mustard', 'satin'); g.add(box(.02, .16, .25, .008), 'ink', 'satin', (-.375, -.07, 0)); g.add(box(.02, .16, .25, .008), 'ink', 'satin', (.375, -.07, 0))
            g.add(sheet(1, 1, 1, 4, lambda u, v: (wing(u * .1, v)[0], wing(0, v)[1] + .004, wing(0, v)[2])), 'ink', 'satin')
        for x in (-.09, .09): g.add(lathe([(.03, 0), (.042, 0), (.046, .16), (.036, .16), (.032, .02)], 10), 'silver', 'metal', (x, .06, -D / 2 - .01), (-78, 0, 0))
        g.text('7', (-.0, .36, D / 2 + .004), .06, 'cream')
    g.plug((-.12, .3, -.36), (0, 180, 0)); g.empty('smoke', (0, .95, -.1))


def shelf(g):
    W, H, D = .84, 1.6, .42
    with g.at((0, 0, -.06), (0, 0, -1.5)):
        for x in (-1, 1): g.add(box(.045, H, D, .01), 'wood', 'satin', (x * (W / 2 - .02), .02, 0))
        g.add(box(W, H - .06, .02, .004), 'woodd', pos=(0, .05, -D / 2 + .012)); g.add(box(W + .06, .045, D + .05, .014), 'woodl', 'satin', (0, H, 0)); g.add(box(W, .09, D - .02, .01), 'woodd', 'satin', (0, .02, -.01))
        ys = [.1, .5, .87, 1.24]
        for i, y in enumerate(ys): g.add(box(W - .07, .03, D - .02, .006, (6, 1, 2)).d(lambda x, yy, z: (x, yy - [.0, .035, .02, .012][i] * (1 - (x / .39) ** 2), z)), 'woodl', 'satin', (0, y, 0))
        cs = ['tomato', 'teal', 'mustard', 'cream', 'brick', 'navy', 'leafd', 'plum', 'pink']
        def books(x, y, n, lean=0, hmax=.29):
            for i in range(n):
                t = g.u(.032, .055); h = g.u(hmax * .75, hmax); d = g.u(.24, .31); c = g.rng.choice(cs)
                with g.at((x + t / 2, y, .16 - d / 2 + g.u(.015)), (0, 0, lean)):
                    g.add(box(t, h, d, .008, (1, 1, 1)), c, 'satin'); g.add(box(t * .8, h - .02, d * .9, .002, (1, 1, 1)), 'white', pos=(0, .013, -.02)); g.add(box(t + .002, .014, .02, .002, (1, 1, 1)), 'gold', 'satin', (0, h * .75, d / 2 - .008))
                x += t + .004
            return x
        # top shelf
        x = books(-.37, 1.27, 4); g.server(.38, .1, .4, (x + .21, 1.265, .06), (0, -4, 0), 'dark', 'mu'); g.server(.36, .1, .38, (x + .2, 1.37, .05), (0, 5, 0), 'teal', 'tm', 'silver'); books(x + .43, 1.27, 2, -8)
        # second: server on its side, elbowing books aside
        x = books(-.37, .885, 3, 6); 
        with g.at((-.06, .9, .08), (0, 0, 90)): g.server(.3, .1, .42, (.15, 0, 0), (0, 0, 0), 'ink', 'mmt')
        with g.at((.06, .9, .06), (0, 0, 90)): g.server(.29, .1, .4, (.15, 0, 0), (0, 0, 0), 'mustard', 'mum', 'ink')
        books(.09, .885, 6, -5, .26)
        # third
        g.server(.5, .13, .44, (-.1, .5, .09), (0, 3, 0), 'silver', 'mumt', 'ink'); g.server(.46, .11, .4, (-.12, .63, .07), (0, -5, 0), 'dark', 'uum'); books(.17, .5, 4, 0)
        # bottom: big one sticking out, propped by an encyclopedia
        books(-.37, .13, 4, 0, .33); g.server(.5, .15, .5, (.12, .13, .13), (0, -2, 0), 'teal', 'mmmu', 'ink'); g.server(.48, .14, .44, (.13, .28, .08), (0, 2, 0), 'dark', 'tum')
        # on top
        g.book(.26, .05, .2, 'tomato', (-.22, H + .045, .02), (0, 12, 0)); g.book(.24, .045, .18, 'mustard', (-.21, H + .095, .02), (0, -6, 0))
        with g.at((.2, H + .045, .02)):   # cactus, unbothered
            g.add(lathe([(0, 0), (.06, 0), (.08, .1), (.085, .1), (.085, .12), (.065, .12), (.06, .09), (0, .09)], 12), 'brick'); g.add(blob([('c', (0, .1, 0), (0, .28, 0), .05, .045, 'leaf'), ('c', (.05, .18, 0), (.1, .2, 0), .02, .022, 'leaf'), ('c', (.1, .2, 0), (.1, .26, 0), .022, .024, 'leaf')], .012, .022), 'leaf')
            g.add(ball(.022, .016, .022, 8, 5), 'pink', pos=(0, .325, 0))
        g.wire([(.3, 1.32, .27), (.36, 1.2, .3), (.3, 1.0, .25), (.33, .75, .27), (.28, .42, .3), (.3, .36, .3)], 'tomato', .009); g.wire([(-.05, 1.3, .27), (-.13, 1.18, .28), (-.02, 1.02, .28)], 'mint', .008)
    g.add(box(.2, .03, .3, .005), 'mustard', 'satin', (.33, 0, .1), (0, 12, 0))
    g.wire([(-.25, .45, .22), (-.44, .4, .2), (-.45, .15, -.1), (-.3, .07, -.36)], 'ink', .011)
    g.plug((-.25, .08, -.3), (0, 180, 0)); g.empty('smoke', (0, 1.5, .1))


def gpu(g, w, h, c, bc, n, spin, acc):
    """hangs from a clothes hanger whose hook is at the origin; card is in XY facing +Z"""
    g.add(tube([(0, -.09, 0), (0, -.02, 0), (.0, .022, 0), (-.03, .034, 0), (-.045, .01, 0)], .007, 5, 3), 'silver', 'metal')
    g.add(tube([(0, -.08, 0), (-w * .5, -.19, 0), (w * .5, -.19, 0)], .013, 6, 0, True), 'woodl', 'satin')
    with g.at((0, -.2 - h, 0)):
        g.add(ext([(-w / 2, .03), (-w / 2 + .03, 0), (w / 2, 0), (w / 2, h - .04), (w / 2 - .04, h), (-w / 2, h)], .075, .012), c, 'satin'); g.add(box(w * .96, h * .96, .012, .003), 'pcb', 'satin', (0, h * .02, -.045))
        g.add(box(.012, h * .8, .1, .003), 'silver', 'metal', (-w / 2 - .008, h * .1, -.01)); g.add(box(.02, h * .5, .03, .003), 'gold', 'metal', (w / 2 + .004, h * .2, -.045))
        r = min(w * .43, h / n * .42)
        for i in range(n):
            y = h * (i + .5) / n
            with g.at((0, y, .04 + r * .2)): g.casefan(r, (0, 0, 0), (0, 0, 0), f'spin_{acc}{i}' if spin else None, 'ink', bc, 7, 'glow_' + acc if i == 0 else None)
        for x in (-w * .3, w * .3): g.add(box(.02, .11, .016, .004), 'tomato', pos=(x, h - .03, .04)); g.add(box(.02, .11, .016, .004), 'tomato', pos=(x, h - .03, -.06))


def gpuwall(g):
    X, Y = .9, 1.55
    for x in (-X, X):
        g.add(rod((x, .1, 0), (x, Y, 0), .024, 8), 'silver', 'metal'); g.add(box(.07, .05, .74, .015), 'ink', 'satin', (x, .08, 0)); g.add(ball(.038, seg=10, rows=6), 'tomato', 'satin', (x, Y + .02, 0))
        for z in (-.32, .32): g.add(cyl(.042, .035, .01, 10), 'ink', pos=(x + .017, .042, z), rot=(0, 0, 90))
    g.add(tube([(-X, Y, 0), (-.4, Y - .035, 0), (0, Y - .05, 0), (.4, Y - .035, 0), (X, Y, 0)], .022, 8, 3), 'silver', 'metal'); g.add(rod((-X, .13, 0), (X, .13, 0), .02, 8), 'silver', 'metal')
    L = [(-.64, .36, .66, 'cream', 'tomato', 2, True, 'mint', 12), (-.2, .38, .92, 'tomato', 'cream', 3, True, 'mustard', 6), (.63, .36, .74, 'teal', 'mustard', 2, True, 'tomato', 14)]
    for x, w, h, c, bc, n, sp, acc, yaw in L:
        with g.at((x, Y - .04, 0), (0, yaw, g.u(2))): gpu(g, w, h, c, bc, n, sp, acc)
    # someone's actual T-shirt
    with g.at((.23, Y - .045, -.02), (0, 24, 1)):
        g.add(tube([(0, -.09, 0), (0, -.02, 0), (.0, .022, 0), (-.03, .034, 0), (-.045, .01, 0)], .007, 5, 3), 'silver', 'metal')
        S = [(-.07, -.1), (-.24, -.17), (-.3, -.36), (-.2, -.4), (-.16, -.32), (-.17, -.7), (.17, -.7), (.16, -.32), (.2, -.4), (.3, -.36), (.24, -.17), (.07, -.1), (0, -.14)]
        g.add(ext([(a * .82, b) for a, b in S], .07, .022).d(lambda x, y, z: (x * (1 + .02 * math.sin(y * 20)), y, z)), 'mustard'); g.text('GPU', (0, -.36, .058), .1, 'ink', w=.2); g.text('POOR', (0, -.49, .058), .08, 'ink', w=.2)
    # laundry basket of spare cards
    with g.at((.42, 0, .2), (0, 10, 0)):
        g.add(lathe([(0, .01), (.17, .01), (.2, .26), (.215, .26), (.215, .29), (.185, .29), (.165, .04), (0, .04)], 18), 'mint', 'satin')
        for a in range(14): g.add(box(.03, .15, .01, .003, (1, 1, 1)), 'teal', pos=(.188 * math.sin(a * .4488), .06, .188 * math.cos(a * .4488)), rot=(-6.5, math.degrees(a * .4488), 0))
        g.pcb(.2, .3, (-.05, .1, .02), (-14, 15, 8)); g.pcb(.18, .3, (.06, .1, -.04), (10, -30, -12), 'tomato'); g.pcb(.18, .27, (0, .08, -.1), (12, 10, 4), 'teal')
    # wires sagging to a brick on the base
    for x, c in ((-.7, 'ink'), (-.25, 'tomato'), (.58, 'mustard')): g.wire([(x, .75, -.07), (x + .05, .45, -.12), (x * .7, .25, -.1), (x * .4 - .1, .17, -.03)], c, .012)
    g.add(box(.5, .1, .16, .015), 'ink', 'satin', (-.15, .14, 0)); g.led((.02, .19, .082), 'mint', .014); g.led((-.03, .19, .082), 'mustard', .014); g.led((-.08, .19, .082), 'mint', .014)
    g.wire([(-.3, .19, -.07), (-.45, .1, -.2), (-.5, .07, -.33)], 'ink', .012); g.plug((-.5, .07, -.36), (0, 180, 0)); g.empty('smoke', (0, Y - .1, 0))


def fryer(g):
    W, D = 1.7, .78; st = 'silver'
    for x in (-.78, .78):
        for z in (-.32, .32): g.add(cyl(.035, .1, .008, 8), 'ink', 'satin', (x, 0, z))
    g.add(box(W, .1, D, .015), 'steel', 'metal', (0, .08, 0)); g.add(box(W, .5, .05, .012), st, 'metal', (0, .16, D / 2 - .035)); g.add(box(W, .5, .04, .012), st, 'metal', (0, .16, -D / 2 + .03))
    for x in (-W / 2 + .025, W / 2 - .025): g.add(box(.05, .5, D, .012), st, 'metal', (x, .16, 0))
    # rim with two wells
    for z, d in ((D / 2 - .06, .12), (-D / 2 + .08, .16)): g.add(box(W + .04, .05, d, .014), st, 'metal', (0, .65, z))
    for x, w in ((-W / 2 + .05, .12), (0, .13), (W / 2 - .05, .12)): g.add(box(w, .048, D - .1, .012), st, 'metal', (x, .65, 0))
    for x in (-.4, .4):  # oil
        g.add(sheet(1, 1, 9, 7, lambda u, v: (x + u * .36, .635 + .006 * math.sin(u * 9 + v * 4) + .005 * math.cos(v * 11), -.01 - v * .27), two=False), 'f0a01e', 'satin')
        for i in range(12): g.add(ball(g.u(.012, .03), seg=8, rows=5), 'f7c45a', 'satin', (x + g.u(.32), .64, g.u(.22)))
    # backsplash
    with g.at((0, .69, -D / 2 + .05), (-5, 0, 0)):
        g.add(box(W, .4, .06, .015), st, 'metal'); g.add(box(.78, .3, .02, .008), 'tomato', 'satin', (-.32, .06, .03)); g.text('CHIPS', (-.32, .215, .044), .19, 'cream', w=.22, wob=.02)
        for i, x in enumerate((.25, .42, .59)):
            g.add(cyl(.055, .05, .012, 12), 'ink', 'satin', (x, .16, .03), (90, 0, 0)); g.add(box(.012, .045, .008, .002), 'cream', pos=(x, .165, .08), rot=(0, 0, 0)); g.led((x, .27, .035), ['mint', 'mustard', 'tomato'][i], .02)
    # doors
    for x in (-.42, .42): g.add(box(.72, .4, .02, .01), 'teal', 'satin', (x, .2, D / 2 - .01)); g.add(tube([(x - .16, .52, D / 2 - .01), (x - .16, .52, D / 2 + .0), (x + .16, .52, D / 2 + .0), (x + .16, .52, D / 2 - .01)], .014, 6, 0), 'ink', 'satin')
    g.note((.62, .42, D / 2 + .004), (0, 0, 6), .14, 'mustard', 'HOT', 'tomato')
    def basket(x, y, tilt, boards):
        with g.at((x, y, .0), (tilt, 0, 0)):
            w, h, d = .27, .2, .22
            for yy in (0, h * .5, h): g.add(tube([(-w, yy, -d), (w, yy, -d), (w, yy, d), (-w, yy, d)], .011 if yy == h else .006, 4, 0, True), 'gold', 'metal')
            for i in range(9):
                t = -1 + i / 4
                g.add(tube([(t * w, h, -d), (t * w, 0, -d), (t * w, 0, d), (t * w, h, d)], .005, 3, 0), 'gold', 'metal')
            for i in range(7): t = -1 + i / 3; g.add(tube([(-w, h, t * d), (-w, 0, t * d), (w, 0, t * d), (w, h, t * d)], .005, 3, 0), 'gold', 'metal')
            g.add(tube([(-.05, h, d), (0, h + .04, d + .06), (0, h + .07, .37)], .012, 5, 3), 'silver', 'metal'); g.add(tube([(0, h + .065, .31), (0, h + .085, .43)], .025, 7, 0), 'ink', 'satin')
            for i in range(boards): g.pcb(g.u(.2, .28), g.u(.32, .42), (-.19 + .38 * i / max(1, boards - 1), .02, g.u(.09)), (g.u(16), g.u(40), g.u(16)), ['pcb', 'teal', 'pcb', 'mustard', 'tomato'][i % 5], 4)
    basket(-.4, .55, 0, 5); basket(.4, .78, -6, 6)
    # hook rail holding the draining basket
    g.add(rod((.1, .99, -.2), (.7, .99, -.2), .012, 6), 'silver', 'metal')
    for x in (.12, .68): g.add(rod((x, .69, -.28), (x, .99, -.2), .012, 6), 'silver', 'metal')
    # salt shaker, essential
    with g.at((.02, .698, .24)): g.add(lathe([(0, 0), (.04, 0), (.045, .01), (.032, .1), (0, .1)], 10), 'white', 'satin'); g.add(lathe([(.035, .1), (.036, .12), (.02, .14), (0, .143)], 10), 'silver', 'metal')
    g.plug((-.6, .16, -D / 2 - .012), (0, 180, 0)); g.empty('smoke', (-.1, .85, 0))


def rack(g):
    with g.at((-.02, 0, -.02), sc=.97): rack_(g)


def rack_(g):
    W, H, D = .74, 1.85, .8
    for x in (-.3, .3):
        for z in (-.32, .32): g.add(cyl(.045, .04, .01, 12), 'ink', pos=(x + .02, .045, z), rot=(0, 0, 90)); g.add(box(.05, .05, .05, .01), 'silver', 'metal', (x, .05, z))
    with g.at((0, .09, 0)):
        c = 'dark'; h = H - .09
        g.add(box(W, .07, D, .015), c, 'satin'); g.add(box(W, .08, D, .02), c, 'satin', (0, h - .08, 0))
        for x in (-1, 1):
            for z in (-1, 1): g.add(box(.06, h, .06, .014), c, 'satin', (x * (W / 2 - .03), 0, z * (D / 2 - .03)))
            g.add(box(.02, h - .12, D - .09, .004, (1, 6, 3)), 'plum', 'satin', (x * (W / 2 - .02), .06, 0))
            for i in range(9): g.add(box(.03, .02, D * .55, .004, (1, 1, 1)), 'ink', pos=(x * (W / 2 - .018), .35 + .13 * i, 0))
        g.add(box(W - .08, h - .1, .02, .004), 'ink', pos=(0, .05, -D / 2 + .03)); g.add(box(W - .08, h - .1, .02, .004), 'ink', pos=(0, .05, .12))
        y = .09; un = [(.17, 'ink', 'mmu', 'silver', 0), (.12, 'dark', 'mu', 'grey', 0), (.12, 'dark', 'mm', 'grey', .1), (.17, 'teal', 'mut', 'ink', 0), (.12, 'dark', 'mmm', 'grey', 0), (.12, 'dark', 'um', 'grey', 0), (.17, 'ink', 'mmt', 'silver', .0), (.12, 'dark', 'mu', 'grey', .05), (.17, 'mustard', 'mmu', 'ink', 0), (.12, 'dark', 'mm', 'grey', 0)]
        for i, (u, cc, l, f, out) in enumerate(un):
            g.server(W - .14, u - .012, .26, (0, y, .25 + out), (0, 0, 0), cc, l, f)
            for x in (-1, 1): g.add(tube([(x * .28, y + u * .25, .385 + out), (x * .28, y + u * .25, .41 + out * .3), (x * .28, y + u * .7, .41 + out * .3), (x * .28, y + u * .7, .385 + out)], .007, 4, 0), 'silver', 'metal') if out == 0 else None
            y += u
        g.add(box(W - .14, .1, .02, .004), 'ink', 'satin', (0, y, .36)); 
        # name plate, note, sock
        g.text('REAL ONE', (0, h - .038, D / 2 + .003), .055, 'mint', w=.2, wob=.01)
        g.note((-.13, .84, .402), (0, 0, 7), .2, 'mustard', 'WHY?', 'ink'); 
        # cables bulging out of the front
        for a, b, cc in ((.18, .82, 'tomato'), (.5, 1.28, 'mint'), (.6, 1.0, 'mustard')): g.wire([(.2, a, .385), (.24, a + .06, .395), (.22, (a + b) / 2, .398), (.25, b - .05, .395), (.17, b, .385)], cc, .009, 5)
        # top fans
        for i, x in enumerate((-.17, .17)): g.casefan(.13, (x, h + .02, -.12), (-90, 0, 0), f'spin_{i}', 'ink', 'mint' if i else 'mustard')
        # the sock, drying on the warm corner
        with g.at((W / 2 - .06, h + .0, .24), (0, 90, 0)):
            g.add(tube([(0, .012, -.12), (0, .03, -.02), (0, .02, .06), (0, -.06, .088), (0, -.2, .085), (0, -.27, .088), (.05, -.31, .09), (.11, -.32, .09)], [.045, .052, .052, .05, .052, .056, .052, .03], 9, 3, flat=1).d(lambda x, y, z: (x, y, z if y > .0 else .06 + (z - .06) * .75)), 'tomato')
            g.add(tube([(0, -.1, .085), (0, -.13, .085)], [.055, .055], 9, 0).d(lambda x, y, z: (x, y, .06 + (z - .06) * .78)), 'cream'); g.add(tube([(0, -.16, .085), (0, -.19, .085)], [.055, .055], 9, 0).d(lambda x, y, z: (x, y, .06 + (z - .06) * .78)), 'cream')
    g.plug((-.2, .2, -D / 2 - .02), (0, 180, 0)); g.empty('smoke', (0, H, 0))


def paw(g, pos, rot=(0, 0, 0), s=1, c='cream'):
    with g.at(pos, rot, s):
        def oval(x, y, a, b, r=0): g.add(M([(x + a * math.cos(t) * math.cos(r) - b * math.sin(t) * math.sin(r), y + a * math.cos(t) * math.sin(r) + b * math.sin(t) * math.cos(r), 0) for t in np.linspace(0, 2 * math.pi, 11)[:-1]], [tuple(range(10))]), c, ao=.2)
        oval(0, 0, .05, .042)
        for x, y, r in ((-.068, .05, .5), (-.036, .085, .2), (.0, .098, 0), (.036, .085, -.2), (.068, .05, -.5)): oval(x, y, .013, .03, r)


def monolith(g):
    g.add(box(1.9, .1, 1.9, .03), 'plum', 'satin'); g.add(box(1.6, .06, 1.6, .02), 'ink', 'satin', (0, .1, 0)); 
    for a in range(4):
        with g.at(rot=(0, 90 * a, 0)): g.add(box(1.5, .014, .012, .003), mat='glow_mint', pos=(0, .125, .802))
    S = [(-.42, -.42, .56, .46, 1.55), (.24, -.44, .6, .42, 2.0), (-.5, .14, .4, .5, 1.05), (.52, .12, .4, .52, 1.3), (.0, .06, .5, .38, 1.55), (.04, .5, .62, .34, .8)]
    for i, (x, z, w, d, h) in enumerate(S):
        with g.at((x, .16, z), (0, g.u(1.2), 0)):
            g.add(box(w, h, d, .012, .24), 'ink', 'satin', jit=.0)
            k = ['mint', 'mint', 'mustard', 'mint', 'mint', 'mint'][i]
            g.add(box(.014, h * .72, .008, .003, (1, 1, 1)), mat='glow_' + k, pos=(-w * .32, h * .14, d / 2 + .001)); g.add(box(.008, h * .72, .014, .003, (1, 1, 1)), mat='glow_' + k, pos=(w / 2 + .001, h * .14, d * .3))
            for j in range(4): g.add(box(.05, .01, .008, .002, (1, 1, 1)), mat='glow_' + k, pos=(-w * .32 + .05, h * (.3 + .1 * j), d / 2 + .001))
            g.add(box(w * .8, .01, .012, .003), mat='glow_' + k, pos=(0, h - .001, -d * .3))
    # raccoon prints exactly where the sign says not to
    zf = .16
    paw(g, (.12, .82, .674), (0, 0, 12), 1.15); paw(g, (.26, .66, .674), (0, 0, -18), 1.05); paw(g, (.74, .98, .14), (0, 90, 15), 1.2); paw(g, (.74, 1.2, .02), (0, 90, -14), 1.2); paw(g, (.742, .62, .26), (0, 90, 5), 1.1); paw(g, (.12, 1.4, .256), (0, 0, -8), 1.2); paw(g, (-.4, 1.0, .396), (0, 0, 20), 1.1); paw(g, (.42, 1.75, -.224), (0, 0, 8), 1.3)
    # sign on a post
    with g.at((-.62, .1, .7), (0, 14, 0)):
        g.add(cyl(.12, .04, .015, 14), 'silver', 'metal'); g.add(rod((0, .03, 0), (0, .5, 0), .018, 7), 'silver', 'metal')
        with g.at((0, .62, .02), (-10, 0, -5)): g.add(box(.46, .32, .025, .008, cen=True), 'cream', 'satin'); g.add(box(.42, .28, .012, .004, cen=True), 'tomato', 'satin', (0, 0, .01)); g.text('DO NOT', (0, .06, .02), .085, 'cream', w=.21, wob=.02); g.text('TOUCH', (0, -.06, .02), .095, 'cream', w=.21, wob=.02)
    # velvet rope with a knot in it
    pp = [(.8, .1, .84), (.84, .1, .3)]
    for x, y, z in ((.34, .1, .84), (.84, .1, .84), (.84, .1, .24)): g.add(lathe([(0, 0), (.08, 0), (.08, .02), (.02, .04), (.016, .42), (.03, .44), (.035, .47), (.02, .5), (0, .505)], 10), 'gold', 'metal', (x, y, z))
    g.wire([(.34, .53, .84), (.46, .42, .85), (.6, .38, .85), (.72, .43, .85), (.84, .53, .84)], 'tomato', .024, 7); g.wire([(.84, .53, .84), (.85, .4, .7), (.85, .36, .54), (.85, .41, .38), (.84, .53, .24)], 'tomato', .024, 7)
    g.tape((.24, 2.163, -.4), (0, 40, 0), .3, .08)
    g.plug((-.5, .1, -.9), (0, 180, 0)); g.empty('smoke', (.1, 1.9, -.2))


def brainjar(g):
    g.add(lathe([(0, 0), (.86, 0), (.9, .03), (.9, .1), (.84, .14), (.8, .3), (.74, .36), (0, .36)], 28), 'brick', 'satin')
    g.add(lathe([(.905, .05), (.93, .07), (.905, .1)], 28), 'gold', 'metal'); g.add(lathe([(.73, .34), (.77, .36), (.77, .42), (.7, .44), (0, .44)], 28), 'gold', 'metal')
    for a in range(12): b = a * math.pi / 6; g.add(cyl(.022, .016, .005, 6), 'gold', 'metal', (.86 * math.sin(b), .115, .86 * math.cos(b)))
    # brain: wrinkled two-lobed sphere
    def wr(x, y, z):
        n = np.array([x, y, z]); l = np.linalg.norm(n) + 1e-9; n = n / l; sd = 1 if x >= 0 else -1; x_ = abs(n[0])
        w = math.sin(9 * n[2] + 2.6 * math.sin(6 * n[1] + sd) + 2 * x_) * math.cos(7 * n[1] + 2.2 * math.sin(7 * n[2] + 1.3 * sd) + 3 * x_)
        gr = math.exp(-(n[0] / .1) ** 2) * (1 if n[1] > -.4 else 0); r = 1 + .085 * math.tanh(2.6 * w) - .2 * gr
        p = n * r * [.36, .33, .43]; p[1] = max(p[1], -.2 - .25 * (p[1] + .2) * 0) if p[1] < -.2 else p[1]; return p[0], p[1], p[2], w - 3 * gr
    B = ball(1, seg=32, rows=22); q = [wr(*v) for v in B.V]; B.V = np.array([a[:3] for a in q]); B.C = np.array([mix('a8323c', 'ee7f78', np.clip(.55 + a[3] * .6, 0, 1)) for a in q])
    g.add(B, mat='satin', pos=(0, 1.16, 0), rot=(0, 12, 0), sc=1.12, ang=80); g.add(blob([('c', (0, .85, -.08), (0, .56, -.05), .1, .06, 'e59a8c'), ('s', (0, .9, -.24), (.2, .12, .15), 'e59a8c')], .05, .05), mat='satin')
    g.add(cyl(.16, .1, .02, 14), 'gold', 'metal', (0, .44, -.05))
    # glass and lid
    g.add(lathe([(.66, .44), (.69, .5), (.69, 1.5), (.6, 1.68), (.42, 1.78)], 28), 'mint', 'glass', a=.2); g.add(lathe([(.655, .46), (.665, .5), (.665, 1.5), (0, 1.5)], 28), '4fc79c', 'glass', a=.3)
    g.add(lathe([(.41, 1.75), (.44, 1.77), (.44, 1.84), (.38, 1.87), (.15, 1.9), (.13, 1.95), (.07, 1.97), (0, 1.97)], 20), 'gold', 'metal'); g.add(torus(.075, .02, 12, 6), 'tomato', 'satin', (0, 2.0, 0))
    for i in range(16):
        a = g.u(math.pi); r = g.u(.42, .6); g.add(ball(g.u(.018, .045), seg=8, rows=6), mat='glow_mint', pos=(r * math.sin(a), g.u(.55, 1.48), r * math.cos(a)))
    # wires from lid to brain
    for a in (30, 150, 270): t = math.radians(a); g.wire([(.2 * math.sin(t), 1.7, .2 * math.cos(t)), (.3 * math.sin(t), 1.6, .3 * math.cos(t)), (.17 * math.sin(t), 1.4, .17 * math.cos(t))], 'ink', .014); g.add(ball(.03, seg=8, rows=6), 'silver', 'metal', (.17 * math.sin(t), 1.41, .17 * math.cos(t)))
    # novelty disguise, taped on, aimed at the camera
    with g.at((0, 1.0, 0), (0, 38, 0)):
        with g.at((0, 0, .7)):
            def rim(x): return [(x + .15 * math.cos(t), .1 + .125 * math.sin(t), -.045 * ((x + .15 * math.cos(t)) / .3) ** 2 * 1.6) for t in np.linspace(0, 2 * math.pi, 19)[:-1]]
            for x in (-.19, .19): g.add(tube(rim(x), .03, 7, 0, True), 'ink', 'satin'); g.add(tube([(x * 1.8, .32 - .05 * 1, -.07), (x, .335, .0), (x * .3, .28, .02)], [.012, .04, .028], 7, 4), 'ink')
            g.add(tube([(-.05, .13, .01), (0, .15, .02), (.05, .13, .01)], .024, 7, 3), 'ink', 'satin')
            g.add(blob([('c', (0, .1, .03), (0, -.06, .08), .045, .07, 'skin'), ('s', (-.06, -.08, .05), .045, 'skin'), ('s', (.06, -.08, .05), .045, 'skin')], .02, .026), mat='satin')
            for sx in (-1, 1): g.add(tube([(0, -.15, .06), (sx * .1, -.17, .055), (sx * .2, -.19, .02), (sx * .25, -.15, -.02)], [.05, .055, .04, .008], 8, 4), 'ink')
            for sx in (-1, 1): g.tape((sx * .38, .1, -.11), (90, sx * 32, 0), .16, .07)
    # front panel
    with g.at((0, 0, 0), (0, 40, 0)):
        with g.at((0, .24, .81), (-10, 0, 0)): g.add(box(.76, .17, .03, .01, cen=True), 'cream', 'satin'); g.text('NOT A BRAIN', (0, 0, .018), .085, 'ink', w=.2)
    with g.at((0, 0, 0), (0, -14, 0)): g.gauge(.085, (0, .24, .79), (-10, 0, 0), 60)
    with g.at((0, 0, 0), (0, 92, 0)): g.gauge(.085, (0, .24, .79), (-10, 0, 0), -30); g.led((.15, .24, .8), 'tomato', .028); g.led((-.15, .24, .8), 'mustard', .028)
    g.add(tube([(-.38, 1.82, -.1), (-.7, 1.86, -.2), (-.82, 1.5, -.3), (-.82, .6, -.3), (-.78, .2, -.3)], .05, 9, 5), 'copper', 'metal'); g.add(torus(.1, .018, 14, 6), 'tomato', 'satin', (-.82, 1.0, -.22)); g.add(rod((-.92, 1.0, -.22), (-.72, 1.0, -.22), .012, 5), 'tomato', 'satin'); g.add(rod((-.82, 1.0, -.3), (-.82, 1.0, -.21), .014, 5), 'gold', 'metal')
    g.plug((.3, .1, -.88), (0, 180, 0)); g.empty('smoke', (0, 1.95, 0))
