"""Where it ends: the courtroom, the block, the roof, and Tina's desk twenty years on."""
from math import pi, sin, cos
import numpy as np, props as K, mercer as Me, strip as St, town as Tw
from house import O, room, openings, solids, skin, gable, upwin, corners
def court(g):
    H = 4.4; ops = [O('x', 9, 0, 1.8, kind='arch', y1=2.6)]; room(g, -7, -10, 7, 9, H, ops, 'plaster', 'floor_wood_dark', 'ceiling', wt='#a8a088', dado=None, bt='#6a4a30'); solids(g, [], [('x', -10, -7, 7), ('x', 9, -7, 7), ('z', -7, -10, 9), ('z', 7, -10, 9)], H)
    # panelling to shoulder height, cornice
    for a in ((-6.94, 0, -9.94, 6.94, 2.1, -9.90), (-6.94, 0, -9.9, -6.90, 1.6, 8.9), (6.90, 0, -9.9, 6.94, 1.6, 8.9)): g.box(*a, 'panel', '#b89c78')
    for a in ((-6.94, 2.1, -9.94, 6.94, 2.2, -9.84), (-6.94, 1.6, -9.9, -6.84, 1.68, 8.9), (6.84, 1.6, -9.9, 6.94, 1.68, 8.9), (-6.94, 4.2, -9.94, 6.94, 4.36, -9.78), (-6.94, 4.2, -9.9, -6.78, 4.36, 8.9), (6.78, 4.2, -9.9, 6.94, 4.36, 8.9)): g.box(*a, 'wood_dark', '#a08a70')
    for z in (-6, -2, 2, 6):
        for s in (-1, 1):
            with g.at(s * 6.93, 2.95, z, -s * pi / 2): g.box(-.62, -1.05, 0, .62, 1.05, .05, 'wood_dark', '#a08a70', skip='n'); g.pic(0, 0, .055, 1.05, 1.9, 0, 'win_day')
    g.quad((-1.0, .012, 8.8), (1.0, .012, 8.8), (1.0, .012, -4.5), (-1.0, .012, -4.5), 'carpet_red', '#8a6a5a')
    # the bench
    g.box(-3.4, 0, -9.3, 3.4, .5, -6.6, 'panel', '#b89c78', solid=True); g.box(-2.3, .5, -7.9, 2.3, 1.55, -7.7, 'panel', '#a88a64', solid=True); g.box(-2.45, 1.55, -8.15, 2.45, 1.62, -7.55, 'wood_dark'); [g.box(x - .06, .55, -7.7, x + .06, 1.5, -7.66, 'wood_dark') for x in (-2.2, -.75, .75, 2.2)]
    g.pic(0, 3.05, -9.88, 1.5, 1.5, 0, 'seal'); g.box(-.5, .5, -9.1, .5, 2.2, -8.9, 'velvet', '#5a2018'); g.box(-.42, .5, -8.9, .42, .98, -8.3, 'velvet', '#5a2018')
    g.cyl(1.2, 1.62, 1.66, -7.9, .07, n=8, mat='wood_dark'); g.tube([(1.05, 1.70, -7.8), (1.35, 1.70, -8.0)], .014, 4, 'wood_dark'); g.box(.98, 1.67, -7.85, 1.10, 1.74, -7.72, 'wood_dark'); K.cup(g, -1.4, 1.62, -7.9, '#a8b0b0'); g.quad((-.4, 1.625, -7.65), (.2, 1.625, -7.65), (.2, 1.625, -8.05), (-.4, 1.625, -8.05), 'newspaper', '#c8c4b0', fit=True)
    for s in (-1, 1): g.cyl(s * 3.9, 0, 3.3, -9.3, .03, n=6, mat='metal', tint='#a8904a'); g.sph(s * 3.9, 3.36, -9.3, .07, 'metal', '#c8a850', 6, 4); g.cyl(s * 3.9, 0, .08, -9.3, .2, n=8, mat='wood_dark'); [g.quad((s * 3.9 + .03 + i * .14, 1.5 + .05 * i, -9.3 + .07 * (i % 2)), (s * 3.9 + .17 + i * .14, 1.55 + .05 * i, -9.3 + .07 * ((i + 1) % 2)), (s * 3.9 + .17 + i * .14, 3.15 - .12 * i, -9.3 + .07 * ((i + 1) % 2)), (s * 3.9 + .03 + i * .14, 3.2 - .12 * i, -9.3 + .07 * (i % 2)), 'flag' if s < 0 else 'velvet', '#a8a8a8' if s < 0 else '#2a3a6a', uv=[(0, i / 4), (0, (i + 1) / 4), (1, (i + 1) / 4), (1, i / 4)], sub=9) for i in range(4)]
    # witness stand, clerk
    g.box(-5.4, 0, -7.6, -3.9, .28, -6.3, 'panel', '#b89c78', solid=True); g.box(-5.4, .28, -6.4, -3.9, 1.15, -6.3, 'panel', '#a88a64'); g.box(-5.4, .28, -7.6, -5.3, 1.15, -6.4, 'panel', '#a88a64'); g.box(-5.45, 1.15, -6.48, -3.85, 1.2, -6.22, 'wood_dark'); g.tube([(-4.65, 1.2, -6.35), (-4.65, 1.45, -6.42)], .01, 4, 'metal'); g.sph(-4.65, 1.47, -6.44, .03, 'dark_plastic', None, 6, 4)
    with g.at(-4.65, .28, -7.0): K.chair(g, 'wood_dark', solid=False)
    with g.at(2.9 + .6, 0, -6.1): K.table(g, 1.4, .7, .74, 'wood_dark', t=.08); g.bevel(-.25, .74, -.12, .25, .90, .2, .04, 'plain', '#6a6a60'); g.quad((-.15, .905, -.1), (.15, .905, -.1), (.15, 1.05, -.13), (-.15, 1.05, -.13), 'newspaper', '#c8c4b0', fit=True, sub=9)
    # jury box
    g.box(4.75, 0, -5.9, 4.85, .95, .95, 'panel', '#a88a64', solid=True); g.box(4.70, .95, -5.95, 4.90, 1.0, 1.0, 'wood_dark'); g.box(4.85, 0, .85, 6.9, .95, .95, 'panel', '#a88a64', solid=True); g.box(5.95, 0, -5.9, 6.9, .22, .9, 'floor_wood_dark'); 
    for x, y in ((5.4, 0), (6.3, .22)):
        for i in range(6): g.J['marks']['jury%d_%d' % (x > 6, i)] = [x, y, round(-5.3 + 1.08 * i, 2)]; 
        for i in range(6):
            with g.at(x, y, -5.3 + 1.08 * i, -pi / 2): K.chair(g, 'wood_dark', seat='#5a2018', solid=False)
    # counsel tables, the bar, pews
    for x in (-2.6, 2.6):
        with g.at(x, 0, -3.35): K.table(g, 2.3, .95, .75, 'wood_dark', t=.1); g.box(-1.0, .3, .35, 1.0, .7, .38, 'panel', '#a88a64'); g.quad((-.5, .756, .2), (-.1, .756, .2), (-.1, .756, -.2), (-.5, .756, -.2), 'newspaper', '#c8c4b0', fit=True); g.box(.3, .75, -.2, .65, .80, .1, 'cloth', '#7a6a4a'); K.cup(g, .85, .75, .1, '#a8b0b0')
        for q in (-.55, .55):
            with g.at(x + q, 0, -2.35, pi): K.chair(g, 'wood_dark', seat='#5a2018', solid=False)
    for x0, x1 in ((-6.9, -.75), (.75, 6.9)): g.box(x0, 0, -.95, x1, .85, -.87, 'panel', '#a88a64', solid=True); g.box(x0, .85, -1.0, x1, .92, -.82, 'wood_dark'); [g.box(x - .05, 0, -.98, x + .05, .95, -.84, 'wood_dark') for x in np.linspace(x0 + .05, x1 - .05, 5)]
    for z in (.4, 1.65, 2.9, 4.15, 5.4, 6.65):
        for s in (-1, 1):
            c = s * 3.85; g.box(c - 2.6, .40, z, c + 2.6, .46, z + .45, 'wood', '#8a6a48'); g.box(c - 2.6, .46, z + .42, c + 2.6, .98, z + .48, 'wood', '#8a6a48'); [g.box(c + q * 2.6 - .04, 0, z - .03, c + q * 2.6 + .04, 1.05, z + .5, 'wood_dark') for q in (-1, 1)]; g.solid(c - 2.6, z, c + 2.6, z + .5, 0, 1)
            for i in range(4): g.J['marks']['pew_%d_%d_%d' % (round((z - .4) / 1.25), s > 0, i)] = [round(c - 1.8 + i * 1.2, 2), 0, round(z + .22, 2)]
    with g.at(0, 0, 8.94, pi): g.box(-1.05, 0, -.02, 1.05, 2.75, .05, 'wood_dark', '#a08a70', skip='n'); [g.quad((q * .46 - .44, .02, .06), (q * .46 + .44, .02, .06), (q * .46 + .44, 2.6, .06), (q * .46 - .44, 2.6, .06), 'door_wood', fit=True, sub=1.3) for q in (-1, 1)]; g.pic(0, 3.3, .02, .62, .62, 0, 'clock')
    g.light('dayl', -5.8, 3.0, -1, '#b8c8d8', .9, 9, kind='always'); g.light('dayr', 5.8, 3.0, -1, '#b8c8d8', .7, 9, kind='always')
    for z in (-6, -1, 4):
        for x in (-3.5, 3.5): g.cyl(x, 3.75, H, z, .012, n=4, mat='metal', cap=''); g.sph(x, 3.6, z, .19, 'lamp_glow', '#fff0d0', 10, 6); g.light('globe_%d_%d' % (z, x > 0), x, 3.4, z, '#ffe4b8', .75, 7, kind='always')
    g.spawn('defense', -2.05, -2.25, 0); g.J['marks']['judge'] = [0, .5, -8.6]; g.zone('court', -7, -10, 7, 9); g.J['bounds'] = [-6.8, -6.4, 6.8, 8.8]
def cellblock(g):
    H = 3.0; C = 'cinder'; T = '#a8a898'
    g.quad((-13, 0, 3.2), (16, 0, 3.2), (16, 0, 0), (-13, 0, 0), 'concrete', '#a0a098', sub=1.2); g.quad((-13, H, 0), (16, H, 0), (16, H, 3.2), (-13, H, 3.2), 'concrete', '#7a7a72', sub=1.5); g.wall('x', -13, 16, 3.2, 0, H, -1, C, (), T); g.wall('z', 0, 3.2, -13, 0, H, 1, C, (), T); g.wall('z', 0, 3.2, 15.94, 0, H, -1, C, (), T)
    g.box(-13, 1.05, 3.17, 16, 1.17, 3.2, 'plain', '#5a6a5a'); g.quad((-13, .008, .62), (16, .008, .62), (16, .008, .5), (-13, .008, .5), 'road_line', '#a8883a', sub=2)
    def bars(x0, x1, z, y1=2.3, skip=None):
        n = round((x1 - x0) / .13)
        for i in range(n + 1): g.cyl(x0 + (x1 - x0) * i / n, 0, y1, z, .015, n=4, mat='metal', tint='#5a5e58', cap='')
        for y in (.05, 1.05, y1 - .06): g.box(x0, y, z - .022, x1, y + .05, z + .022, 'metal', '#5a5e58')
    for i in range(-5, 6):
        x0 = i * 2.6; x1 = x0 + 2.6; own = i == 0; g.box(x0 - .1, 0, -3.4, x0 + .1, H, .04, C, T, sub=1.2); g.quad((x0, 0, 0), (x1, 0, 0), (x1, 0, -3.4), (x0, 0, -3.4), 'concrete', '#8a8a82'); g.quad((x0, 2.6, -3.4), (x1, 2.6, -3.4), (x1, 2.6, 0), (x0, 2.6, 0), 'concrete', '#6a6a64'); g.wall('x', x0, x1, -3.4, 0, H, 1, C, [(x0 + 1.3, .6, 2.05, 2.55)] if False else (), T); g.box(x0, 2.3, -.05, x1, H, .05, 'concrete', '#8a8a82')
        bars(x0 + .1, x0 + 1.1, 0); 
        if not own: bars(x0 + 1.1, x1 - .1, 0.0)
        with g.at(x0 + .55, 0, -2.35, 0):
            g.box(-.40, .38, -.95, .40, .44, .95, 'metal', '#5a5e58'); g.bevel(-.38, .44, -.93, .38, .54, .93, .04, 'cloth', '#7a7a6a'); g.quad((-.39, .545, .9), (.39, .545, .9), (.39, .545, -.35), (-.39, .545, -.35), 'blanket', '#6a6a5a'); g.hull4([(-.28, .54, -.55), (.28, .54, -.55), (.28, .54, -.9), (-.28, .54, -.9)], [(-.22, .63, -.6), (.22, .63, -.6), (.22, .63, -.85), (-.22, .63, -.85)], 'cloth', '#a8a498'); [g.box(-.4, 0, q * .85 - .02, -.36, .4, q * .85 + .02, 'metal', '#5a5e58') for q in (-1, 1)]; [g.box(.36, 0, q * .85 - .02, .4, .4, q * .85 + .02, 'metal', '#5a5e58') for q in (-1, 1)]
            if own: g.solid(-.4, -.95, .4, .95, 0, .55)
        with g.at(x0 + 2.12, 0, -3.08): g.lathe([(.12, 0), (.11, .2), (.19, .38), (.2, .42)], 8, 'metal', '#8a8c88'); g.box(-.22, .42, -.3, .22, .95, -.14, 'metal', '#8a8c88'); g.cyl(0, .95, .97, -.22, .1, n=8, mat='metal', tint='#6a6c68')
        if not own: g.box(x0 + .95, 1.7, -3.36, x0 + 1.65, 2.3, -3.33, 'plain', '#0c1018')
    g.solid(1.95, -3.35, 2.35, -2.7, 0, .6)
    # Ray's cell
    with g.part('cell_door', 1.1, 0, .06, kind='slide', width=1.42):
        n = 11
        for i in range(n + 1): g.cyl(1.42 * i / n, 0, 2.3, 0, .015, n=4, mat='metal', tint='#6a6e66', cap='')
        [g.box(0, y, -.022, 1.42, y + .06, .022, 'metal', '#6a6e66') for y in (.05, 1.0, 2.22)]; g.box(.05, .95, -.05, .25, 1.2, .05, 'metal', '#4a4e48')
    with g.part('cell_window', 1.3, 2.2, -3.335): g.quad((-.32, -.26, 0), (.32, -.26, 0), (.32, .26, 0), (-.32, .26, 0), 'lamp_glow', '#0a0e18', fit=True, sub=9)
    g.box(.93, 1.89, -3.40, 1.67, 1.94, -3.28, 'concrete'); [g.cyl(1.3 + i * .16, 1.94, 2.46, -3.31, .013, n=4, mat='metal', tint='#3a3c38', cap='') for i in range(-1, 2)]
    g.box(2.22, 1.42, -2.7, 2.5, 1.46, -1.6, 'metal', '#5a5e58'); 
    with g.part('letters', 2.36, 1.46, -2.35): [g.box(-.09, i * .014, -.13 + i * .01, .09, .012 + i * .014, .13 + i * .01, 'plain', ('#d8d0b8', '#c8c0a8')[i % 2]) for i in range(4)]
    with g.part('book', 2.36, 1.46, -1.86, hidden=True): g.box(-.1, 0, -.14, .1, .035, .14, 'cloth', '#5a1a1a'); g.box(-.095, .005, -.135, .102, .03, .135, 'plain', '#c8c0a8')
    with g.part('tally', .105, 1.35, -1.1, pi / 2, kind='tally'): g.quad((-.75, -.42, 0), (.75, -.42, 0), (.75, .42, 0), (-.75, .42, 0), 'tally', fit=True, sub=9)
    g.pic(2.495, 1.25, -1.0, .30, .24, -pi / 2, 'drawing0'); g.pic(.106, 1.75, -2.6, .22, .3, pi / 2, 'photos')
    g.box(1.2, 2.5, -1.8, 1.4, 2.6, -1.6, 'lamp_glow', '#d8d8b0'); g.light('cell', 1.3, 2.4, -1.7, '#d8d8b0', .7, 4.5, (0, 0, -3.4, 2.6, 2.7, .3), kind='cell')
    for i, x in enumerate((-10, -4, 2, 8, 13.5)):
        with g.part('block_lamp%d' % i, x, H - .08, 1.6): g.box(-.6, 0, -.08, .6, .06, .08, 'lamp_glow', '#e0ecd8')
        g.box(x - .65, H - .03, 1.48, x + .65, H, 1.72, 'metal'); g.light('block%d' % i, x, H - .25, 1.6, '#d0e0c8', .85, 7, (-13, 0, -.4, 16, 3.1, 3.2), kind='block', flicker=.4 if i == 1 else 0)
    for i, x in enumerate((-6, 5, 15.3)): g.lathe([(.08, 2.42), (.1, 2.5), (.05, 2.6)], 8, 'lamp_glow', '#ff3020', x, 3.08); g.light('red%d' % i, x, 2.5, 2.9, '#ff2010', 1.1, 8, kind='red', on=False)
    with g.at(13.7, 0, 2.65, pi): K.table(g, 1.9, .7, .8, 'metal', '#8a9088', t=.06); g.box(-.4, .8, -.1, .0, .83, .15, 'newspaper', fit='u'); K.cup(g, .5, .8, 0, '#8a8a80'); 
    with g.at(14.1, .8, 2.6, pi): K.radio(g, 0)
    with g.part('door_stair', 15.90, 0, 1.05, -pi / 2, kind='door', auto=False, width=1.1, swing=-1): g.box(0, .01, -.03, 1.1, 2.1, .03, 'door_metal', fit='ns', sub=1)
    g.pic(15.93, 2.45, 1.6, .8, .35, -pi / 2, 'sign_stairc'); g.box(15.88, 0, .95, 15.94, 2.2, 1.05, 'metal'); g.box(15.88, 0, 2.15, 15.94, 2.2, 2.25, 'metal'); g.box(15.88, 2.1, .95, 15.94, 2.2, 2.25, 'metal'); g.box(15.95, 0, 1.0, 17.4, 2.4, 2.2, 'black') if False else None
    for b in ((-13.2, 3.15, 16.2, 3.5), (-13.3, -.1, -12.95, 3.3), (15.85, -.1, 16.2, 3.3), (-13, -.12, 1.1, .08), (2.52, -.12, 16, .08), (-.1, -3.5, .1, 0), (2.5, -3.5, 2.7, 0), (0, -3.6, 2.6, -3.35)): g.solid(*b, 0, 3)
    g.solid(1.1, -.06, 2.52, .14, 0, 3, tag='cell_col'); g.anchor('stairdoor', 15.5, 1.6, 1.1, 1.6); g.anchor('cot', .55, -2.3, .6, 1.4); g.zone('corridor', -13, .2, 16, 3.2); g.zone('cell', 0, -3.4, 2.6, 0); g.spawn('cot', 1.6, -1.9, pi); g.J['bounds'] = [-12.8, -3.25, 15.75, 3.05]
def roof(g):
    g.quad((-18, 0, 12), (18, 0, 12), (18, 0, -12), (-18, 0, -12), 'gravel', '#7a7a74', sub=1.8); PC = 'concrete'
    for b in ((-18.3, 0, -12.3, 18.3, 1.05, -12), (-18.3, 0, 12, 18.3, 1.05, 12.3), (-18.3, 0, -12, -18, 1.05, 12), (18, 0, -12, 18.3, 1.05, .4), (18, 0, 2.6, 18.3, 1.05, 12), (18, 0, .4, 18.3, .42, 2.6)): g.box(*b, PC, '#8a8a84', sub=1.6); g.solid(b[0], b[2], b[3], b[5], 0, 2.4)
    for b in ((-18.35, 1.05, -12.35, 18.35, 1.12, -11.95), (-18.35, 1.05, 11.95, 18.35, 1.12, 12.35), (-18.35, 1.05, -12, -17.95, 1.12, 12), (17.95, 1.05, -12, 18.35, 1.12, .4), (17.95, 1.05, 2.6, 18.35, 1.12, 12)): g.box(*b, PC, '#6a6a66', sub=3)
    def razor(x0, z0, x1, z1):
        L = abs(x1 - x0) + abs(z1 - z0); n = round(L / 1.5)
        for i in range(n): a, b = i / n, (i + 1) / n; g.quad((x0 + (x1 - x0) * a, 1.12, z0 + (z1 - z0) * a), (x0 + (x1 - x0) * b, 1.12, z0 + (z1 - z0) * b), (x0 + (x1 - x0) * b, 1.75, z0 + (z1 - z0) * b), (x0 + (x1 - x0) * a, 1.75, z0 + (z1 - z0) * a), 'razor', fit=True, sub=9); g.quad((x0 + (x1 - x0) * b, 1.12, z0 + (z1 - z0) * b), (x0 + (x1 - x0) * a, 1.12, z0 + (z1 - z0) * a), (x0 + (x1 - x0) * a, 1.75, z0 + (z1 - z0) * a), (x0 + (x1 - x0) * b, 1.75, z0 + (z1 - z0) * b), 'razor', fit=True, sub=9)
    razor(-18, -12.15, 18, -12.15); razor(-18, 12.15, 18, 12.15); razor(-18.15, -12, -18.15, 12); razor(18.15, -12, 18.15, -1); razor(18.15, 4, 18.15, 12)
    # the stair hut
    ops = [O('z', -14.2, -10.15, 1.1, name='hut', mat='door_metal', hinge=-1, swing=1, y1=2.1, auto=False)]
    skin(g, 'z', -11.76, -8.54, -14.2, 1, ops, 'brick_dark', 0, 2.8); skin(g, 'x', -17.76, -14.14, -11.7, -1, [], 'brick_dark', 0, 2.8); skin(g, 'x', -17.76, -14.14, -8.6, 1, [], 'brick_dark', 0, 2.8); skin(g, 'z', -11.76, -8.54, -17.7, -1, [], 'brick_dark', 0, 2.8); g.box(-17.9, 2.8, -11.9, -14.0, 2.95, -8.4, PC); openings(g, ops, 'metal', '#6a6a60'); g.box(-14.4, 0, -10.75, -14.3, 2.15, -9.55, 'black'); g.solid(-17.7, -11.7, -14.15, -8.6, 0, 3); g.pic(-14.12, 2.45, -10.15, .9, .32, pi / 2, 'sign_stairc'); g.box(-14.1, 2.3, -9.2, -13.95, 2.5, -9.0, 'lamp_glow', '#ffd090'); g.light('hut', -13.7, 2.3, -9.4, '#ffd090', .8, 6, kind='always')
    for x, z, w, d, h in ((-6, -6, 2.6, 1.8, 1.5), (4, 6, 3.0, 2.0, 1.7), (9, -7, 2.2, 1.6, 1.3)):
        with g.at(x, 0, z): g.box(-w / 2, .15, -d / 2, w / 2, h, d / 2, 'metal', '#7a807c', solid=True); g.box(-w / 2 + .1, 0, -d / 2 + .1, w / 2 - .1, .15, d / 2 - .1, 'concrete'); g.quad((-w / 2 + .2, .4, d / 2 + .01), (w / 2 - .2, .4, d / 2 + .01), (w / 2 - .2, h - .25, d / 2 + .01), (-w / 2 + .2, h - .25, d / 2 + .01), 'grille', fit=True); g.cyl(0, h, h + .18, 0, .5, n=12, mat='metal', tint='#4a4e4a'); g.box(-.45, h + .18, -.04, .45, h + .2, .04, 'dark_plastic'); g.box(-.04, h + .18, -.45, .04, h + .2, .45, 'dark_plastic'); g.tube([(w / 2, .4, 0), (w / 2 + 1.4, .3, 0), (w / 2 + 1.4, .05, 0)], .09, 6, 'metal')
    for x, z in ((-11, 3), (-2, 9), (1, -3), (12, 3.5), (13.5, 9)): g.cyl(x, 0, .8, z, .13, n=8, mat='metal', tint='#6a6e6a'); g.cyl(x, .8, .95, z, .2, .08, 8, 'metal', '#7a7e7a'); g.solid(x - .13, z - .13, x + .13, z + .13, 0, 1)
    for i, (x, z) in enumerate(((-17.2, -3), (-17.2, 11.2), (17.2, 11.2), (17.2, -11.2))): g.cyl(x, 0, 5.5, z, .08, n=6, mat='metal', tint='#4a4e4a'); g.box(x - .35, 5.3, z - .15, x + .35, 5.7, z + .15, 'metal', '#4a4e4a'); g.box(x - .28, 5.35, z + (.15 if z < 0 else -.17), x + .28, 5.65, z + (.17 if z < 0 else -.15), 'lamp_glow', '#e8f0ff'); g.solid(x - .1, z - .1, x + .1, z + .1); g.light('mast%d' % i, x * .9, 5, z * .9, '#a8b8d8', .75, 13, kind='always')
    for x, z, w, d in ((3, -9.5, 3, 1.6), (-9, 7.5, 2.4, 1.5), (14, 1.8, 2.6, 1.8)): g.quad((x - w / 2, .012, z + d / 2), (x + w / 2, .012, z + d / 2), (x + w / 2, .012, z - d / 2), (x - w / 2, .012, z - d / 2), 'water', '#4a545c')
    # the walls going down, the yard, the town far off
    Y = -26; [g.quad(*q, 'cinder', '#5a5a56', sub=5) for q in (((18.3, Y, 12.3), (18.3, Y, -12.3), (18.3, 0, -12.3), (18.3, 0, 12.3)), ((-18.3, Y, 12.3), (18.3, Y, 12.3), (18.3, 0, 12.3), (-18.3, 0, 12.3)), ((18.3, Y, -12.3), (-18.3, Y, -12.3), (-18.3, 0, -12.3), (18.3, 0, -12.3)))]
    for y in range(-4, Y + 2, -4): [g.pic(18.34, y, z, 1.0, .8, pi / 2, 'win_lit' if (y * 3 + z) % 5 == 0 else 'win_dark') for z in range(-10, 12, 3)]
    g.quad((-60, Y, 60), (110, Y, 60), (110, Y, -60), (-60, Y, -60), 'concrete', '#4a4e4c', sub=9); [g.box(x - .3, Y, z - .1 * (z0 == z1) - .1, x + .3, Y + 5, z + .1, 'concrete', '#3a3c3a') for x, z, z0, z1 in ()]
    g.box(46, Y, -40, 46.4, Y + 6, 40, 'concrete', '#4a4c48', sub=6); g.box(44, Y, -22, 48, Y + 12, -18, 'concrete', '#4a4c48'); g.box(44.3, Y + 9, -21.7, 47.7, Y + 11, -18.3, 'lamp_glow', '#ffe0a0')
    R = np.random.default_rng(3)
    for i in range(90): x, z = 60 + R.random() * 48, -52 + R.random() * 104; h = 3 + R.random() * 3; g.box(x - 3, Y, z - 2.5, x + 3, Y + h, z + 2.5, 'siding', '#1c2024', sub=9); [g.box(x - 3.04, Y + 1.6, z + q - .5, x - 3.0, Y + 2.6, z + q + .5, 'lamp_glow', '#ffc870' if R.random() < .5 else '#28241c', sub=9) for q in (-1.3, 1.3)]
    with g.at(84, Y, -8): g.box(-5, 0, -4, 5, 7, 4, 'siding', '#2a2e30', sub=9); g.hull4([(-1.5, 7, 1.5), (1.5, 7, 1.5), (1.5, 7, -1.5), (-1.5, 7, -1.5)], [(-.1, 25, .1), (.1, 25, .1), (.1, 25, -.1), (-.1, 25, -.1)], 'shingle', '#2a2c2e'); g.sph(0, 25.3, 0, .35, 'lamp_glow', '#ff3020', 6, 4)
    g.anchor('edge', 17.1, 1.5, .8, 1.6); g.zone('roof', -18, -12, 18, 12); g.zone('east', 11, -12, 18, 12); g.spawn('hut', -13.4, -10.15, -pi / 2); g.J['bounds'] = [-17.55, -11.55, 17.55, 11.55]
def tina(g):
    H = 2.5; ops = [O('z', 5, 1.6, 1.3, .9, 2.0, 'window')]; room(g, 0, 0, 5, 4.4, H, ops, 'wp_living', 'floor_wood', wt='#a8a898'); openings(g, ops); g.box(5.9, .2, -.6, 5.95, 2.9, 3.8, 'orange_sky', '#8a9ab8')
    with g.at(1.95, 0, .52): K.table(g, 1.9, .82, .75, 'wood', t=.06); g.box(.5, 0, -.35, .92, .7, .35, 'wood')
    with g.at(1.85, .75, .50, 0):
        g.box(-.19, 0, -.14, .19, .018, .13, 'dark_plastic'); g.quad((-.17, .02, .11), (.17, .02, .11), (.17, .02, -.08), (-.17, .02, -.08), 'keys', '#6a6a70', fit=True, sub=9)
        with g.at(0, .02, -.14, 0, -.32): g.box(-.19, 0, -.012, .19, .26, 0, 'dark_plastic')
        with g.part('laptop', 0, .15, -.18): g.quad((-.17, -.11, .035), (.17, -.11, .035), (.17, .11, -.035), (-.17, .11, -.035), 'laptop', fit=True, sub=9)
    g.box(1.15, .75, .30, 1.42, .84, .66, 'plain', '#c8c4b4'); g.quad((1.15, .842, .66), (1.42, .842, .66), (1.42, .842, .30), (1.15, .842, .30), 'manuscript', fit=True, sub=9); K.cup(g, 2.30, .75, .58, '#8a5a4a', .042, .095); g.box(2.45, .75, .18, 2.78, .86, .36, 'dark_plastic')
    with g.part('clock', 2.615, .805, .365, kind='clock'): g.quad((-.13, -.045, 0), (.13, -.045, 0), (.13, .045, 0), (-.13, .045, 0), 'clockface', fit=True, sub=9)
    with g.at(2.72, .75, .72): K.tablelamp(g, 0, '#c89a58', '#5a6a5a') if False else None
    with g.at(1.02, .75, .22): K.tablelamp(g, 0, '#c8a060', '#5a4a3a')
    with g.at(1.82, 0, 1.22, pi): g.box(-.02, 0, -.02, .02, .4, .02, 'metal'); K.chair(g, 'wood_dark', seat='#6a3a30', solid=False)
    g.pic(2.0, 1.62, .068, 1.7, .95, 0, 'corkboard'); g.box(1.12, 1.12, .06, 2.88, 1.15, .09, 'wood_dark'); g.box(1.12, 2.09, .06, 2.88, 2.12, .09, 'wood_dark')
    with g.at(.24, 0, 2.6, pi / 2): K.bookshelf(g, 1.7, 2.0, .32, 5)
    with g.at(.24, 1.30, 3.05, pi / 2): Me.camera(g, 1.3)
    with g.at(4.2, 0, 3.4, -2.4): K.couch(g, .95, tint='#8a7a68', cushions=1)
    with g.at(4.35, 0, 2.55): K.floorlamp(g)
    with g.at(2.6, 0, 2.6): K.rug(g, 2.4, 2.0, 'carpet_red', '#9a8a7a')
    with g.at(4.90, .84, 1.6, -pi / 2): K.curtains(g, 1.3, 1.2, tint='#6a7a70', gap=.55)
    with g.at(4.6, 0, .45): St.plant(g)
    K.frame(g, 3.6, 1.6, .07, .4, .5, 0, 'photos'); K.frame(g, 2.4, 1.6, 4.33, .9, .6, pi, 'painting'); g.pic(.075, 1.7, 1.1, .4, .3, pi / 2, 'drawing3') if False else None
    g.light('lamp', 1.3, 1.25, .8, '#ffd090', 1.2, 4.5, kind='always'); g.light('floor', 4.3, 1.6, 2.5, '#ffc880', .8, 4, kind='always'); g.light('dawn', 4.6, 1.6, 1.6, '#90a0c8', .5, 4, kind='always'); g.J['marks']['steam'] = [2.30, .86, .58]; g.J['marks']['tina'] = [1.82, 0, 1.22]
    g.spawn('view', 3.6, 2.8, pi * .8); g.zone('room', 0, 0, 5, 4.4); g.J['bounds'] = [.5, .9, 4.8, 4.2]; solids(g, [], [('x', 0, 0, 5), ('x', 4.4, 0, 5), ('z', 0, 0, 4.4), ('z', 5, 0, 4.4)], H)
