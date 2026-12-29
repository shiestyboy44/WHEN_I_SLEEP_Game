"""The places he goes at night."""
from math import pi, sin, cos, hypot
import numpy as np, props as K, mercer as Me, strip as St, town as Tw
from house import O, room, openings, solids, skin, gable, upwin, corners
def heap(g, x, z, r=1.35, h=2.1):
    n = 9; R = np.random.default_rng(int(abs(x * 13 + z * 7)) % 999); prof = [(r, 0), (r * .86, h * .32), (r * .55, h * .68), (r * .2, h * .93), (.001, h)]
    ring = [[(x + sin(2 * pi * i / n) * p * (1 + .18 * (R.random() - .5)), y + (.08 * (R.random() - .5) if y else 0), z + cos(2 * pi * i / n) * p * (1 + .18 * (R.random() - .5))) for i in range(n)] for p, y in prof]
    for a, b in zip(ring[:-1], ring[1:]):
        for i in range(n): j = (i + 1) % n; g.quad(a[i], a[j], b[j], b[i], 'leafpile', sub=9)
    g.solid(x - r * .7, z - r * .7, x + r * .7, z + r * .7, 0, 2)
def redstreet(g):
    Me.mercer(g, dict(dream='red')); g.sub = 1.6
    for i, off in enumerate((-56, -28, 28, 56)):
        with g.at(off, 0, 0): Me.mercer(g, dict(shell=i + 1)); 
    for k in range(-2, 3):
        off = k * 28
        for cx, cz in Tw.LEAF: heap(g, cx + off, cz)
        with g.at(off + .7, 0, 16.9): K.tree(g, 6, bare=True, seed=3)
        with g.at(off + 7.8, 0, 19.4): K.mailbox(g)
        for i in range(4): g.box(off + 8.45, 0, 14.4 + i * 1.28, off + 9.55, .025, 15.6 + i * 1.28, 'sidewalk')
        with g.at(off + 13, 0, 20.75): K.streetlamp(g, 5, arm=1.4)
        g.light('lamp%d' % k, off + 13, 4.8, 22.3, '#ff4020', 1.2, 11, kind='always')
        for s in ((off - 5.8, 12.2, off - 5.8, 19), ): Tw.fence(g, *s) if k > -2 else None
    X = 76
    for a, b, m, y in ((12, 19.5, 'grass_leaves', 0), (19.5, 21, 'sidewalk', 0), (21, 27.6, 'asphalt', -.045), (27.6, 29, 'sidewalk', 0), (29, 60, 'grass', 0)): g.quad((-X, y, b), (X + 22, y, b), (X + 22, y, a), (-X, y, a), m, sub=3.5)
    g.quad((-X, -.045, 21), (X + 22, -.045, 21), (X + 22, 0, 21), (-X, 0, 21), 'concrete', sub=4) ; g.quad((X + 22, -.045, 27.6), (-X, -.045, 27.6), (-X, 0, 27.6), (X + 22, 0, 27.6), 'concrete', sub=4)
    g.quad((-3, 0, 0), (25, 0, 0), (25, 0, -30), (-3, 0, -30), 'grass_leaves', sub=3); g.quad((22, 0, 12), (25, 0, 12), (25, 0, 0), (22, 0, 0), 'grass_leaves', sub=3); g.quad((-6, 0, 12), (0, 0, 12), (0, 0, 0), (-6, 0, 0), 'grass_leaves', sub=3); g.quad((16, 0, 1), (22, 0, 1), (22, 0, 0), (16, 0, 0), 'grass_leaves')
    for a in ((-.5, -10, 24.5, -10), (-.5, -10, -.5, .4), (24.5, -10, 24.5, 1.2), (24.5, 1.2, 24.5, 12.2)): Tw.fence(g, *a)
    # the other side of the road: nothing but poles and trees with no leaves
    for x in range(-70, 96, 14):
        with g.at(x, 0, 31): K.pole(g)
    R = np.random.default_rng(6)
    for i in range(46):
        with g.at(-74 + i * 3.7 + R.random() * 1.2, 0, 34 + (i % 3) * 4.4 + R.random() * 3): K.tree(g, 7 + R.random() * 3, bare=True, seed=i, r=.18)
    with g.at(13.9, .12, -.9): g.cyl(0, 0, .09, 0, .12, .15, 10, 'metal')
    g.solid(-60, 29.2, 90, 29.6, 0, 4); g.solid(-60, 11.9, -.1, 12.3, 0, 4); g.solid(24.4, 11.9, 90, 12.3, 0, 4)
    g.anchor('bowl', 13.9, -.9, .2, 1.5); g.anchor('mailbox', 7.8, 19.4, 1.1, 1.6); g.zone('front', -60, 12, 60, 28); g.zone('backyard', -1, -10.5, 24.5, .99); g.zone('frontyard', -1, 12, 24, 19.6); g.spawn('front_walk', 9, 14, 0); g.J['bounds'] = [-30, -9.7, 60, 26]
def housedream(g):
    Me.mercer(g, dict(day=3, dream='kitchen', noskin=True))
    for b in ((6.9, 0, 3.4, 7.08, 2.2, 4.6), (9.8, 0, 6.92, 11.8, 2.2, 7.08), (15.92, 0, 2.5, 16.08, 2.2, 3.5)): g.box(*b, 'black', solid=True)
    g.box(8.6, .9, -.2, 10.4, 2.1, -.12, 'black'); g.J['bounds'] = [7.2, -5.4, 15.8, 6.8]
    # behind the back door there is no yard: a piece of the corridor with the carpet tiles
    ops = [O('x', -.05, 13, 1.0, trim=False), O('x', -5.6, 13, .9, name='further', mat='door_wood', auto=False)]
    room(g, 12.2, -5.6, 13.8, -.05, 2.5, ops, 'panel', 'carpet_grey', 'ceiling_tile'); openings(g, ops[1:], 'wood_dark', '#8a7a68'); solids(g, [], [('z', 12.2, -5.6, -.05), ('z', 13.8, -5.6, -.05), ('x', -5.6, 12.2, 13.8)], 2.5)
    for z in (-1.6, -4.0):
        with g.at(13, 0, z, pi / 2): K.ceilinglamp(g, 2.5, 'tube')
    g.light('passage', 13, 2.25, -2.6, '#e0f0d8', 1.0, 6.5, (12.2, 0, -5.6, 13.8, 2.6, .4), kind='always', flicker=.35); g.zone('backyard', 12.2, -5.6, 13.8, -.9)
def d2(g):
    """his room, and a hall that gets longer, thinner and taller the further he walks"""
    H = 2.6; ops = [O('z', 5, 8, .9, name='owen', mat='door_white', hinge=1, swing=-1), O('x', 12, 2.5, 1.4, .9, 2.0, 'window'), O('x', -40, 6, 1.4, kind='arch', y1=2.3)]
    room(g, 0, 7, 5, 12, H, ops, 'wp_ray', 'carpet_blue'); room(g, 5, -40, 7, 12, H, ops, 'wp_hall', 'floor_wood', dado=('panel', '#c0b0a0')); openings(g, ops); solids(g, ops, [('x', 12, 0, 7), ('z', 0, 7, 12), ('x', 7, 0, 5), ('z', 5, -40, 12), ('z', 7, -40, 12), ('x', -40, 5, 7)], 4)
    g.box(1.6, .8, 12.08, 3.4, 2.1, 12.1, 'plain', '#0a0e1a')
    with g.at(.68, 0, 10.72, pi): K.bed(g, 1.08, 2.2, 'blanket', '#6a7488', messy=True)
    with g.at(1.47, 0, 11.68, pi): K.drawers(g, .44, .42, .55, 2)
    with g.at(1.47, .55, 11.66, pi):
        g.box(-.16, 0, -.07, .16, .11, .07, 'panel')
        with g.part('clock', 0, .055, .073, kind='clock'): g.quad((-.14, -.045, 0), (.14, -.045, 0), (.14, .045, 0), (-.14, .045, 0), 'clockface', fit=True, sub=9)
    with g.at(4.2, 0, 11.55, pi): K.table(g, 1.42, .66, .76, 'wood', t=.05)
    with g.at(4.05, 0, 10.80, 2.7): K.chair(g, 'wood_dark')
    with g.at(.40, 0, 8.25, pi / 2):
        K.drawers(g, 1.3, .52, .82, 3, 2)
        with g.at(.05, .82, 0): K.tv(g, 'owen', .52, console=False)
    g.pic(.075, 1.62, 10.25, .72, .98, pi / 2, 'poster_moon'); g.pic(.075, 1.72, 9.25, .52, .70, pi / 2, 'poster_band'); Me.closet(g, 2.6, 7.07, 1.2, 'wood_white')
    with g.at(2.5, .84, 11.93, pi): K.curtains(g, 1.4, 1.26, tint='#4a5468', gap=.62)
    with g.at(2.6, 0, 9.3): K.rug(g, 1.9, 1.7, 'carpet_grey', '#8a7a9a')
    with g.at(6, 0, 0): g.quad((-.42, .010, 11.4), (.42, .010, 11.4), (.42, .010, -39.8), (-.42, .010, -39.8), 'carpet_red', '#a09080')
    for st in range(4): pass
    zs = []; z = 10.5
    while z > -37: zs.append(z); z -= 1.6
    for i, z in enumerate(zs):
        if abs(z - 8) > .75: g.pic(5.078, 1.42 + (i % 3) * .12, z, .45, .34, pi / 2, 'drawing%d' % min(3, int(max(0, (8 - z) / 46 / .27))))
        g.pic(6.922, 1.38 + ((i + 1) % 3) * .12, z - .8, .45, .34, -pi / 2, 'drawing%d' % min(3, int(max(0, (8.8 - z) / 46 / .27))))
    for z in (6, -4, -14, -24, -34):
        with g.at(6, 0, z): K.ceilinglamp(g, H)
    g.quad((5.085, 0, -38.05), (5.085, 0, -38.95), (5.085, 2.05, -38.95), (5.085, 2.05, -38.05), 'door_white', '#c8a8b0', fit=True, sub=1)
    with g.at(5.085, 0, -38.5, pi / 2): g.knob(.37, .97, 0, 1)
    g.box(5.1, 0, -42.3, 6.9, 3, -40.2, 'black')
    # the stretch
    def warp(p):
        x, y, z = p; k = max(0, min(1, (2 - z) / 41)); k = k * k * (3 - 2 * k)
        return p if z > 2 or x < 4.9 else np.array([6 + (x - 6) * (1 - .30 * k) + .22 * sin(k * 7) * k, y * (1 + .75 * k), z])
    g.warp = warp
    for i in range(20): z = 1 - i * 2.05; a, b = warp(np.array([5.06, 0, z - 1])), warp(np.array([6.94, 0, z - 1])); g.solid(a[0] - .3, z - 2.05, a[0], z, 0, 4); g.solid(b[0], z - 2.05, b[0] + .3, z, 0, 4)
    g.solid(5, -40.4, 7, -40.0, 0, 4, tag='stair_block')
    for i, (z, k) in enumerate(((4, .5), (-10, .5), (-22, .45), (-31, .5), (-38, .6))): g.light('hall%d' % i, 6, 2.4, z, '#7084b0', k, 9, kind='always', flicker=.2 if i == 2 else 0)
    g.light('moon', 2.5, 1.8, 11.4, '#506090', .6, 6, (0, 0, 7, 5, 2.7, 12), kind='always')
    g.zone('owen', 0, 7, 5, 12); g.zone('hall', 5, -40, 7, 12); g.zone('hallEnd', 5, -41, 7, -38.9); g.spawn('bed', 1.75, 10.6, 0); g.anchor('owen_bed', .9, 10.4, .6, 1.5); g.anchor('owen_radio', 1.47, 11.6, .62, 1.3); g.anchor('hallend', 6, -39.4, 1.2, 2); g.J['bounds'] = [.2, -40.5, 6.8, 11.8]
def labdream(g):
    St.strip(g, dict(dream=True)); g.sub = 1.6
    g.quad((10.06, -.03, 14), (18, -.03, 14), (18, -.03, -3), (10.06, -.03, -3), 'asphalt'); g.quad((-14, -.03, 40), (0, -.03, 40), (0, -.03, -14), (-14, -.03, -14), 'asphalt', sub=4)
    g.quad((17.5, 0, -3), (17.5, 0, 14), (17.5, 4.4, 14), (17.5, 4.4, -3), 'brick_dark') if False else g.quad((17.5, 0, 14), (17.5, 0, -3), (17.5, 4.4, -3), (17.5, 4.4, 14), 'brick_dark')
    g.quad((18, 0, 13.4), (10, 0, 13.4), (10, 4.4, 13.4), (18, 4.4, 13.4), 'brick_dark'); g.quad((10, 0, -1.4), (18, 0, -1.4), (18, 4.4, -1.4), (10, 4.4, -1.4), 'brick_dark')
    Tw.dumpster(g, 15.0, 5.9); Me.box3(g, 16.6, 1.0, .7, .6, .6); Me.box3(g, 16.7, 1.1, .5, .4, .4, .6); [g.tube([(17.44, .0, z), (17.44, 4.2, z)], .06, 6, 'rust') for z in (0, 10.6)]
    with g.at(16.8, 0, 11): K.bin_(g)
    g.box(10.06, 2.6, 5.6, 10.3, 2.8, 6.4, 'lamp_glow', '#ff5030'); g.light('alley', 12.2, 3, 6, '#ff2a10', 1.1, 9, kind='always')
    for b in ((17.4, -2, 17.8, 14), (10, 13.2, 18, 13.6), (10, -1.6, 18, -1.2), (-.2, 1.5, .1, 3.0)): g.solid(*b, 0, 4)
    g.anchor('dumpster', 14.2, 5.9, 1.1, 1.9); g.zone('alley', 10.1, -1, 17.4, 13); g.J['bounds'] = [.2, -1.2, 17.4, 13.2]
def office(g):
    L = 45; H = 2.5; ops = [O('x', -L, 0, 1.0, kind='arch')]
    room(g, -1, -L, 1, 0, H, ops, 'panel', 'carpet_grey', 'ceiling_tile'); room(g, -3, -L - 6, 3, -L, H, ops, 'panel', 'carpet_grey', 'ceiling_tile'); openings(g, ops, 'wood_dark', '#8a7a68'); solids(g, ops, [('z', -1, -L, 0), ('z', 1, -L, 0), ('x', 0, -1, 1), ('x', -L, -3, 3), ('z', -3, -L - 6, -L), ('z', 3, -L - 6, -L), ('x', -L - 6, -3, 3)], H)
    z = -2.0; i = 0
    while z > -L + 1.2:
        for s in (-1, 1):
            zz = z - (1.5 if s > 0 else 0)
            if zz < -L + .8: continue
            with g.at(s * .94, 0, zz, -s * pi / 2): g.box(-.52, 0, 0, .52, 2.16, .03, 'wood_dark', '#8a7a68', skip='n'); g.quad((-.45, .01, .035), (.45, .01, .035), (.45, 2.08, .035), (-.45, 2.08, .035), 'door_wood', fit=True, sub=1.2); g.knob(.37, 1.0, .035, 1); g.box(-.18, 1.55, .035, .18, 1.66, .04, 'metal', '#c8b070'); g.text(0, 1.605, .042, .06, 'KESSLER', 0, '#2a2418')
        z -= 3 * (1 - .012 * i); i += 1
    for i, z in enumerate(range(-4, -L + 1, -8)):
        with g.at(0, 0, z, pi / 2): K.ceilinglamp(g, H, 'tube')
        g.light('flick%d' % i, 0, 2.3, z, '#e0f0d8', .95, 7.5, (-1, 0, -L, 1, 2.6, 0), kind='always', flicker=.9 if i == 2 else .15)
    with g.at(0, 0, -L - 4.5):
        K.table(g, 2.4, 1.0, .75, 'wood_dark', t=.08); g.quad((-.25, .757, .2), (.1, .757, .2), (.1, .757, -.25), (-.25, .757, -.25), 'clipboard', fit=True, sub=9)
        with g.at(-.85, .75, -.2): K.tablelamp(g, 0, '#4a7a4a', '#8a7038')
        with g.at(.7, .75, -.1): K.phone(g, 0)
    with g.at(0, 0, -L - 5.45): St.officechair(g)
    with g.at(-2.55, 0, -L - 5.55): St.filecab(g)
    K.frame(g, 0, 1.75, -L - 5.93, 1.1, .9, 0, 'photo_family'); 
    with g.at(2.5, 0, -L - 5.5): St.plant(g, True)
    g.light('office', 0, 2.2, -L - 3, '#e8e0c0', .95, 6, (-3, 0, -L - 6, 3, 2.6, -L), kind='always'); g.anchor('clipboard', -.07, -L - 4.5, .8, 1.6); g.anchor('rocketdoor', 0, -L, 1.1, 1.6); g.zone('corridor', -1, -L, 1, 0); g.zone('office', -3, -L - 6, 3, -L - .3); g.spawn('start', 0, -.8, 0); g.J['bounds'] = [-2.8, -L - 5.8, 2.8, -.3]
def child(g):
    H = 2.5; ops = [O('z', 0, 2.3, 1.1, .9, 1.9, 'window')]; room(g, 0, 0, 4.5, 4.5, H, ops, 'wp_ray', 'carpet_blue'); openings(g, ops); solids(g, [], [('x', 0, 0, 4.5), ('x', 4.5, 0, 4.5), ('z', 0, 0, 4.5), ('z', 4.5, 0, 4.5)], H)
    g.box(-1.3, .2, .6, -1.28, 2.6, 4.0, 'orange_sky')
    with g.at(.72, 0, 3.32, 0):
        for s in (-1, 1): g.box(s * .54 - .035, .10, -1.0, s * .54 + .035, .52, 1.08, 'racebed', '#c8c8c8', fit='we', sub=2)
        g.box(-.54, .10, 1.02, .54, .62, 1.1, 'plain', '#a02018'); g.box(-.54, .10, -1.06, .54, .40, -.98, 'plain', '#a02018'); g.bevel(-.5, .2, -.98, .5, .46, 1.02, .04, 'cloth', '#c0c0c8'); g.quad((-.5, .47, .45), (.5, .47, .45), (.5, .47, -.95), (-.5, .47, -.95), 'quilt', '#8aa0c8'); g.hull4([(-.3, .45, .95), (.3, .45, .95), (.3, .45, .6), (-.3, .45, .6)], [(-.24, .56, .9), (.24, .56, .9), (.24, .56, .64), (-.24, .56, .64)], 'cloth', '#d8d4c8'); [g.sph(sx * .56, .16, sz, .17, 'dark_plastic', None, 9, 5, (.4, 1, 1)) for sx in (-1, 1) for sz in (-.62, .68)]; g.solid(-.56, -1.06, .56, 1.1, 0, .6)
    with g.at(3.25, 0, 4.12, pi): g.box(-.45, .04, -.24, .45, .44, .24, 'wood', '#5a80a8', solid=True); g.box(-.48, .44, -.27, .48, .50, .27, 'wood', '#6a90b8'); g.text(0, .24, .245, .16, 'RAY', 0, '#d8c040')
    with g.at(3.9, 0, .45): K.drawers(g, .85, .46, 1.0, 4, 1, 'wood', '#c8b080'); K.tablelamp(g, 1.0, '#d8a860', '#a03a2a')
    for x, z, c in ((1.9, 1.3, '#b83a30'), (2.12, 1.38, '#3a60a8'), (3.1, 2.7, '#3a9a48'), (2.0, 1.55, '#c8a830')): g.cbox(x, 0, z, .17, .17, .17, 'wood', c)
    with g.at(1.2, 0, 1.0, .5): [g.tube([(cos(i * .5) * .5, .02, sin(i * .5) * .35), (cos(i * .5 + .5) * .5, .02, sin(i * .5 + .5) * .35)], .015, 4, 'metal', '#6a5a4a', caps=False) for i in range(13)]; g.box(-.1, .03, .30, .1, .12, .40, 'plain', '#a02018'); g.box(-.28, .03, .29, -.13, .10, .39, 'plain', '#3a60a8')
    g.pic(2.2, 1.55, .075, .62, .84, 0, 'poster_moon'); g.pic(4.425, 1.4, 2.0, .45, .36, -pi / 2, 'drawing0'); g.pic(4.425, 1.5, 2.7, .45, .36, -pi / 2, 'drawing1'); 
    with g.at(2.35, 0, 2.3): K.rug(g, 1.8, 1.8, 'carpet_red', '#8a9ac0'); K.ceilinglamp(g, H)
    with g.at(.07, .84, 2.3, pi / 2): K.curtains(g, 1.1, 1.16, tint='#b8683a', gap=.6)
    for i in range(7): g.box(.7 + (i * 1.7 % 3.2), H - .008, .6 + (i * 2.3 % 3.2), .77 + (i * 1.7 % 3.2), H - .006, .67 + (i * 2.3 % 3.2), 'lamp_glow', '#6a7a50', skip='uwnse')
    g.quad((3.45, .01, .02), (4.35, .01, .02), (4.35, .012, .0), (3.45, .012, 0), 'black') if False else None
    g.light('lamp', 3.9, 1.35, .6, '#ffd8a0', 1.0, 6, kind='always'); g.light('dusk', .5, 1.6, 2.3, '#ff9a50', 1.1, 5, kind='always')
    for n, x, z, y, r in (('racebed', .7, 3.4, .5, 1.5), ('toybox', 3.25, 4.0, .5, 1.4), ('cwindow', .1, 2.3, 1.4, 1.6)): g.anchor(n, x, z, y, r)
    g.zone('room', 0, 0, 4.5, 4.5); g.spawn('door', 3.6, 1.3, pi * .8); g.J['bounds'] = [.2, .2, 4.3, 4.3]
def grove(g):
    px = lambda z: sin(z * .085) * 1.5 + sin(z * .21 + 1) * .3; pts = [(px(z), z) for z in np.arange(50, -12.5, -1.6)]; g.sub = 2.6
    g.quad((-46, -.02, 62), (46, -.02, 62), (46, -.02, -64), (-46, -.02, -64), 'forest', '#a8948a', sub=2.6); Tw.ribbon(g, pts, 3.0, 'dirt_path', .012, 5, '#86685c')
    n = 20
    for i in range(n): a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; r = 10.6 + .9 * sin(i * 2.7), 10.6 + .9 * sin((i + 1) * 2.7); r = (r[0], 10.6 + .9 * sin(((i + 1) % n) * 2.7)); g.poly([(0, .02, -22), (sin(a) * r[0], .02, -22 + cos(a) * r[0]), (sin(b) * r[1], .02, -22 + cos(b) * r[1])], [(0, 0), (sin(a) * r[0] / 3, cos(a) * r[0] / 3), (sin(b) * r[1] / 3, cos(b) * r[1] / 3)], 'dirt', '#a09080')
    R = np.random.default_rng(31); keep = lambda x, z, r: not ((-14 < z < 56 and abs(x - px(z)) < r + 2.6) or hypot(x, z + 22) < r + 12.2)
    for i in range(620):
        x, z = -44 + R.random() * 88, -60 + R.random() * 120
        if not keep(x, z, .4): continue
        with g.at(x, 0, z, R.random() * 6):
            if R.random() < .5 and keep(x, z, 2.6): K.pinetree(g, 8 + R.random() * 5, R.random())
            else: K.tree(g, 6.5 + R.random() * 4, bare=True, seed=i, r=.17 + R.random() * .1)
    # leaning rows: the trees bow over the path
    for k, z in enumerate(np.arange(47, -9, -3.3)):
        s = 1 if k % 2 else -1; x = px(z) + s * (3.0 + R.random() * .7)
        with g.at(x, 0, z, 0, 0, s * .17): K.tree(g, 6.4 + R.random() * 1.6, bare=True, seed=700 + k, r=.2)
    for i, z in enumerate(np.arange(41, -10, -6.4)):
        x = px(z) + (1.55 if i % 2 else -1.55); g.J['marks']['candle%d' % i] = [round(float(x), 3), 0, round(float(z), 3)]
        with g.at(x, 0, z): g.cyl(0, 0, .15, 0, .06, .07, 8, 'glass' if False else 'plain', '#b89058'); g.cyl(0, .10, .19, 0, .035, n=6, mat='plain', tint='#d8ccb0'); g.sph(.16, .05, .1, .11, 'concrete', '#6a6a60', 6, 4, (1.2, .6, 1))
    for i in range(260):
        x, z = -14 + R.random() * 28, -36 + R.random() * 84
        if abs(x - px(z)) < 1.5 and z > -13: continue
        g.cards(x, 0, z, .5 + R.random() * .5, .42, 'tuft', 2, tint='#8a7a58', ry=R.random() * 3)
    Tw.hang(g, 0, -22); g.J['marks']['rope'] = [2.6, 5.75, -22]; g.J['marks']['centre'] = [2.6, 0, -21.4]; g.J['paths']['px'] = [[round(float(a), 3), round(float(b), 3)] for a, b in pts]
    g.anchor('oak', 0, -22, 2, 3); g.anchor('rope', 2.6, -22, 2.2, 2.2); g.spawn('path', px(44), 44, 0); g.zone('clearing', -10, -33, 12, -12); g.J['bounds'] = [-9, -33, 11, 49]
def papers(g):
    with g.at(0, 0, 0): K.table(g, 4.4, 3.0, .75, 'wood_dark', t=.12)
    R = np.random.default_rng(12)
    for i in range(16): a = R.random() * 6.3; x, z = (R.random() - .5) * 3.6, (R.random() - .5) * 2.2; g._flat(x, .754 + i * .0022, z, .62, .84, a, 'newspaper')
    with g.at(-1.5, .76, -.9): K.tablelamp(g, 0, '#4a7a4a', '#8a7038')
    K.cup(g, 1.5, .76, -.7, '#8a8474'); g.quad((-8, 0, 8), (8, 0, 8), (8, 0, -8), (-8, 0, -8), 'floor_wood_dark', '#6a6058'); g.light('lamp', -.4, 1.9, -.3, '#ffe0b0', 1.25, 5, kind='always'); g.spawn('top', 0, 1.5, 0); g.J['bounds'] = [-5, -5, 5, 5]
