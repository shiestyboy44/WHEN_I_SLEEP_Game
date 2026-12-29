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
    for x0, x1 in ((-6.9, -.75), (.75, 4.72)): g.box(x0, 0, -.95, x1, .85, -.87, 'panel', '#a88a64', solid=True); g.box(x0, .85, -1.0, x1, .92, -.82, 'wood_dark'); [g.box(x - .05, 0, -.98, x + .05, .95, -.84, 'wood_dark') for x in np.linspace(x0 + .05, x1 - .05, 5)]
    for z in (.4, 1.65, 2.9, 4.15, 5.4, 6.65):
        for s in (-1, 1):
            c = s * 3.85; g.box(c - 2.6, .40, z, c + 2.6, .46, z + .45, 'wood', '#8a6a48'); g.box(c - 2.6, .46, z + .42, c + 2.6, .98, z + .48, 'wood', '#8a6a48'); [g.box(c + q * 2.6 - .04, 0, z - .03, c + q * 2.6 + .04, 1.05, z + .5, 'wood_dark') for q in (-1, 1)]; g.solid(c - 2.6, z, c + 2.6, z + .5, 0, 1)
            for i in range(4): g.J['marks']['pew_%d_%d_%d' % (round((z - .4) / 1.25), s > 0, i)] = [round(c - 1.8 + i * 1.2, 2), 0, round(z + .22, 2)]
    with g.at(0, 0, 8.94, pi): g.box(-1.05, 0, -.02, 1.05, 2.75, .05, 'wood_dark', '#a08a70', skip='n'); [g.quad((q * .46 - .44, .02, .06), (q * .46 + .44, .02, .06), (q * .46 + .44, 2.6, .06), (q * .46 - .44, 2.6, .06), 'door_wood', fit=True, sub=1.3) for q in (-1, 1)]; [g.knob(q * .10, 1.1, .06, 1, long=True) for q in (-1, 1)]; g.pic(0, 3.3, .02, .62, .62, 0, 'clock')
    g.light('dayl', -5.8, 3.0, -1, '#b8c8d8', .9, 9, kind='always'); g.light('dayr', 5.8, 3.0, -1, '#b8c8d8', .7, 9, kind='always')
    for z in (-6, -1, 4):
        for x in (-3.5, 3.5): g.cyl(x, 3.75, H, z, .012, n=4, mat='metal', cap=''); g.sph(x, 3.6, z, .19, 'lamp_glow', '#fff0d0', 10, 6); g.light('globe_%d_%d' % (z, x > 0), x, 3.4, z, '#ffe4b8', .75, 7, kind='always')
    g.spawn('defense', -2.05, -2.25, 0); g.J['marks']['judge'] = [0, .5, -8.6]; g.zone('court', -7, -10, 7, 9); g.J['bounds'] = [-6.8, -6.4, 6.8, 8.8]
def cellblock(g):
    """Death row: one side cells, two tiers of them, the other side a blank wall with windows too high to see out of"""
    F, H, ZS = 3.1, 6.2, 4.4; C, U, ST = 'cell_wall', 'cell_wall_up', '#66726a'; R = np.random.default_rng(5)
    g.quad((-13, 0, ZS), (16, 0, ZS), (16, 0, 0), (-13, 0, 0), 'cell_floor', '#b8b8ae', sub=1.1); g.quad((-13, H, 0), (16, H, 0), (16, H, ZS), (-13, H, ZS), 'concrete', '#6e6e66', sub=1.5)
    wins = (-10.4, -6.2, -2.0, 2.2, 6.4, 10.6, 14.2); W0, W1 = 3.75, 5.55
    g.wall('x', -13, 16, ZS, 0, F, -1, C); g.wall('x', -13, 16, ZS, F, H, -1, U, [(x, 1.5, W0, W1) for x in wins])
    for x in wins:
        g.reveal('x', x, 1.5, W0, W1, ZS, ZS + .4, 'concrete', '#8a887c'); g.quad((x + .75, W0, ZS + .38), (x - .75, W0, ZS + .38), (x - .75, W1, ZS + .38), (x + .75, W1, ZS + .38), 'win_prison', '#a8b8c8', fit=True, sub=9)
        [g.cyl(x + q * .21, W0, W1, ZS + .16, .018, n=5, mat='metal', tint='#4a504a', cap='') for q in range(-3, 4)]; [g.box(x - .75, y, ZS + .14, x + .75, y + .05, ZS + .18, 'metal', '#4a504a') for y in (W0 + .5, W0 + 1.15)]; g.box(x - .85, W0 - .1, ZS - .05, x + .85, W0, ZS + .1, 'concrete', '#9a9888')
    for y0, y1, m in ((0, F, C), (F, H, U)): g.wall('z', 0, ZS, -13, y0, y1, 1, m); g.wall('z', 0, ZS, 15.94, y0, y1, -1, m)
    for i in range(-5, 7): x = i * 2.6; g.box(x - .12, H - .32, .04, x + .12, H, ZS, 'concrete', '#6a6a62', skip='u')   # roof beams
    g.quad((-13, .008, 1.44), (16, .008, 1.44), (16, .008, 1.34), (-13, .008, 1.34), 'plain', '#a8883a', sub=2)
    def bars(x0, x1, z, y0, y1, tint=ST):
        n = max(2, round((x1 - x0) / .15))
        for i in range(n + 1): g.cyl(x0 + (x1 - x0) * i / n, y0, y1, z, .019, n=5, mat='metal', tint=tint, cap='')
        for y in (y0 + .03, y0 + 1.02, y1 - .07): g.box(x0, y, z - .028, x1, y + .055, z + .028, 'metal', tint)
    def front(x0, y0, y1, own=False):
        """the bars of one cell: a fixed part, and a sliding gate with its lock box"""
        a, m, b = x0 + .1, x0 + 1.1, x0 + 2.5; bars(a, m, 0, y0, y1); g.box(m - .035, y0, -.045, m + .035, y1, .045, 'metal', '#58645c'); g.box(b - .03, y0, -.045, b + .02, y1, .045, 'metal', '#58645c'); g.box(a, y1 - .02, .045, b, y1 + .09, .12, 'metal', '#58645c')
        if not own: bars(m + .035, b - .03, 0, y0, y1); g.box(m + .05, y0 + .95, -.06, m + .26, y0 + 1.22, .06, 'metal', '#4e564e'); g.box(m + .62, y0 + .98, -.05, m + 1.06, y0 + 1.16, .05, 'metal', '#4e564e')
    def toilet():
        """a steel basin on a steel bowl, one piece, bolted to the wall"""
        g.box(-.24, 0, -.30, .24, .92, -.10, 'metal', '#9a9c98'); g.lathe([(.13, 0), (.12, .18), (.19, .36), (.205, .42)], 9, 'metal', '#9a9c98', 0, .06); g.cyl(0, .40, .405, .06, .15, n=9, mat='dark_plastic', cap='u'); g.box(-.24, .80, -.10, .24, .92, .10, 'metal', '#a4a6a2'); g.quad((-.17, .925, .07), (.17, .925, .07), (.17, .925, -.13), (-.17, .925, -.13), 'metal', '#4a4c4a', sub=9); g.tube([(0, .92, -.24), (0, 1.02, -.24), (0, 1.03, -.12)], .014, 5, 'metal', '#a4a6a2')
    def bunk(own):
        g.box(-.40, .36, -.97, .40, .43, .97, 'metal', ST); [g.box(q * .38 - .025, 0, w * .9 - .025, q * .38 + .025, .40, w * .9 + .025, 'metal', ST) for q in (-1, 1) for w in (-1, 1)]; g.box(-.40, .43, -.97, .40, .60, -.93, 'metal', ST)
        if own: g.bevel(-.37, .43, -.92, .37, .54, .92, .04, 'cloth', '#8a8a78'); g.quad((-.38, .545, .9), (.38, .545, .9), (.38, .545, -.35), (-.38, .545, -.35), 'blanket', '#6a6a5a'); g.quad((.38, .545, .9), (.40, .28, .9), (.40, .28, -.35), (.38, .545, -.35), 'blanket', '#5a5a4c'); g.hull4([(-.28, .54, -.55), (.28, .54, -.55), (.28, .54, -.9), (-.28, .54, -.9)], [(-.22, .63, -.6), (.22, .63, -.6), (.22, .63, -.85), (-.22, .63, -.85)], 'cloth', '#a8a498')
        else: g.bevel(-.34, .43, -.90, .34, .60, -.38, .07, 'cloth', '#6e6e60'); g.bevel(-.33, .60, -.86, .33, .74, -.44, .06, 'cloth', '#64645a')   # nobody: the mattress rolled up
    for i in range(-5, 6):
        x0 = i * 2.6; x1 = x0 + 2.6; own = i == 0
        for q in ([x0] if i < 5 else [x0, x1]): g.box(q - .1, 0, -3.4, q + .1, H, .06, C, sub=1.2, skip='du')
        g.quad((x0, 0, 0), (x1, 0, 0), (x1, 0, -3.4), (x0, 0, -3.4), 'cell_floor', '#9c9c92'); g.quad((x0, 2.6, -3.4), (x1, 2.6, -3.4), (x1, 2.6, 0), (x0, 2.6, 0), 'concrete', '#6a6a62'); g.wall('x', x0, x1, -3.4, 0, 2.6, 1, C); g.box(x0 + .1, 2.3, -.06, x1 - .1, F, .04, 'concrete', '#8a887c', skip='u')
        front(x0, 0, 2.3, own); g.box(x0 + 1.12, 2.46, .04, x0 + 1.48, 2.68, .055, 'metal', '#58645c'); g.quad((x0 + 1.16, 2.48, .058), (x0 + 1.44, 2.48, .058), (x0 + 1.44, 2.66, .058), (x0 + 1.16, 2.66, .058), 'cellnum', uv=[((i + 5) / 22, 0), ((i + 6) / 22, 0), ((i + 6) / 22, 1), ((i + 5) / 22, 1)], sub=9)
        with g.at(x0 + .55, 0, -2.35): bunk(own); g.solid(-.4, -.95, .4, .95, 0, .55) if own else None
        with g.at(x0 + 2.12, 0, -3.08): toilet()
        if not own: g.box(x0 + .95, 1.7, -3.37, x0 + 1.65, 2.3, -3.33, 'plain', '#0c1018'); [g.cyl(x0 + 1.3 + q * .16, 1.7, 2.3, -3.31, .013, n=4, mat='metal', tint='#3a3c38', cap='') for q in (-1, 0, 1)]
        # the tier above
        g.quad((x0, F, 0), (x1, F, 0), (x1, F, -3.4), (x0, F, -3.4), 'concrete', '#6a6a62'); g.wall('x', x0, x1, -3.4, F, 5.5, 1, C); g.quad((x0, 5.5, -3.4), (x1, 5.5, -3.4), (x1, 5.5, 0), (x0, 5.5, 0), 'concrete', '#4a4a44'); g.box(x0 + .1, 5.4, -.06, x1 - .1, H, .04, U, skip='u'); front(x0, F, 5.4)
        g.box(x0 + 1.12, 5.52, .04, x0 + 1.48, 5.74, .055, 'metal', '#58645c'); g.quad((x0 + 1.16, 5.54, .058), (x0 + 1.44, 5.54, .058), (x0 + 1.44, 5.72, .058), (x0 + 1.16, 5.72, .058), 'cellnum', uv=[((i + 16) / 22, 0), ((i + 17) / 22, 0), ((i + 17) / 22, 1), ((i + 16) / 22, 1)], sub=9)
        with g.at(x0 + .55, F, -2.35): g.box(-.40, .36, -.97, .40, .43, .97, 'metal', ST); g.bevel(-.34, .43, -.90, .34, .66, -.38, .07, 'cloth', '#6e6e60')
    # the catwalk: grating on brackets, two rails, a toe board
    e = 1.22; g.quad((-13, F, e), (15.94, F, e), (15.94, F, .06), (-13, F, .06), 'grate', '#8a928a', sub=1.3); g.box(-13, F - .16, e - .04, 15.94, F + .11, e + .02, 'metal', '#58645c', sub=1.6); g.box(-13, F - .10, .06, 15.94, F, .11, 'metal', '#4e564e', sub=2)
    for i in range(-10, 13):
        x = i * 1.3
        if x < -12.9 or x > 15.9: continue
        if i % 2 == 0: g.box(x - .03, F - .14, .06, x + .03, F - .01, e, 'metal', '#4e564e', sub=2); g.quad((x - .015, F - .7, .07), (x - .015, F - .14, .07), (x - .015, F - .14, .95), (x - .015, F - .62, .07), 'metal', '#58645c', sub=9) if False else g.tube([(x, F - .75, .07), (x, F - .14, .82)], .03, 4, 'metal', '#4e564e', caps=False)
        if x > -12: g.box(x - .022, F, e - .03, x + .022, F + 1.08, e + .014, 'metal', '#58645c')
    for y in (.56, 1.06): g.box(-12.0, F + y, e - .032, 15.94, F + y + .045, e + .016, 'metal', '#66726a', sub=1.6)
    # steel stairs up to it at the dark end
    g.quad((-13, F, 2.3), (-12.0, F, 2.3), (-12.0, F, e), (-13, F, e), 'grate', '#8a928a'); g.box(-13, F - .16, 2.26, -11.96, F, 2.32, 'metal', '#58645c'); g.box(-12.02, F - .16, 2.2, -11.96, F, 2.3, 'metal', '#58645c'); n = 13
    for k in range(n): x = -8.0 - 4.0 * (k + .5) / n; y = F * (k + 1) / n; g.box(x - .16, y - .04, 1.36, x + .16, y, 2.24, 'metal', '#7a827a', sub=2)
    for z in (1.33, 2.27): g.tube([(-7.85, .02, z), (-12.0, F - .06, z)], .055, 4, 'metal', '#58645c'); g.tube([(-7.95, 0, z), (-7.95, 1.0, z), (-12.0, F + 1.06, z)], .024, 5, 'metal', '#66726a'); [g.cyl(-8 - 4 * q, F * q, F * q + 1.02, z, .018, n=4, mat='metal', tint='#66726a', cap='') for q in (.3, .6, .97)]
    g.box(-12.98, F, 2.27, -12.02, F + 1.06, 2.30, 'chainlink', '#66726a', skip='du', sub=9); g.solid(-12.2, 1.25, -7.8, 2.35, 0, 3)
    # Ray's cell
    with g.part('cell_door', 1.1, 0, .06, kind='slide', width=1.42):
        n = 9
        for i in range(n + 1): g.cyl(.03 + 1.36 * i / n, .03, 2.26, 0, .019, n=5, mat='metal', tint='#6e7a72', cap='')
        [g.box(0, y, -.03, 1.42, y + .06, .03, 'metal', '#6e7a72') for y in (.03, 1.0, 2.21)]; g.box(.04, .93, -.06, .27, 1.24, .06, 'metal', '#4e564e'); g.box(.60, .98, -.05, 1.04, 1.16, .05, 'metal', '#4e564e')
    with g.part('cell_window', 1.3, 2.2, -3.335): g.quad((-.32, -.26, 0), (.32, -.26, 0), (.32, .26, 0), (-.32, .26, 0), 'lamp_glow', '#0a0e18', fit=True, sub=9)
    g.box(.93, 1.89, -3.40, 1.67, 1.94, -3.28, 'concrete'); g.box(.93, 2.46, -3.40, 1.67, 2.51, -3.30, 'concrete'); [g.box(x, 1.94, -3.40, x + .05, 2.46, -3.30, 'concrete') for x in (.93, 1.62)]; [g.cyl(1.3 + i * .16, 1.94, 2.46, -3.31, .015, n=4, mat='metal', tint='#3a3c38', cap='') for i in range(-1, 2)]
    g.box(2.22, 1.42, -2.7, 2.5, 1.46, -1.6, 'metal', ST); [g.tube([(2.49, 1.20, z), (2.26, 1.42, z)], .014, 4, 'metal', ST) for z in (-2.6, -1.7)]
    with g.part('letters', 2.36, 1.46, -2.35): [g.box(-.09, i * .014, -.13 + i * .01, .09, .012 + i * .014, .13 + i * .01, 'plain', ('#d8d0b8', '#c8c0a8')[i % 2]) for i in range(4)]
    with g.part('book', 2.36, 1.46, -1.86, hidden=True): g.box(-.1, 0, -.14, .1, .035, .14, 'cloth', '#5a1a1a'); g.box(-.095, .005, -.135, .102, .03, .135, 'plain', '#c8c0a8')
    with g.part('tally', .105, 1.35, -1.1, pi / 2, kind='tally'): g.quad((-.75, -.42, 0), (.75, -.42, 0), (.75, .42, 0), (-.75, .42, 0), 'tally', fit=True, sub=9)
    g.pic(2.495, 1.22, -1.05, .30, .24, -pi / 2, 'drawing0'); g.pic(.106, 1.75, -2.6, .22, .3, pi / 2, 'photo_family')
    g.box(2.16, .72, -1.50, 2.5, .755, -.75, 'metal', '#7a827a'); g.tube([(2.49, .45, -1.12), (2.2, .72, -1.12)], .018, 4, 'metal', ST); K.cup(g, 2.36, .755, -1.36, '#8a8a80'); g.quad((2.22, .758, -.86), (2.45, .758, -.90), (2.42, .758, -1.18), (2.20, .758, -1.14), 'newspaper', '#c8c4b0', fit=True, sub=9); g.solid(2.16, -1.5, 2.5, -.75, 0, .75)
    g.tube([(1.86, 1.62, -3.37), (1.86, 1.62, -3.33)], .012, 4, 'metal'); g.hull4([(1.74, 1.02, -3.33), (1.98, 1.02, -3.33), (1.98, 1.02, -3.38), (1.74, 1.02, -3.38)], [(1.82, 1.62, -3.33), (1.90, 1.62, -3.33), (1.90, 1.62, -3.38), (1.82, 1.62, -3.38)], 'cloth', '#8a8878')
    g.solid(1.86, -3.38, 2.38, -2.86, 0, .92); g.box(1.2, 2.5, -1.8, 1.4, 2.6, -1.6, 'lamp_glow', '#d8d8b0'); [g.box(1.18 + q * .22, 2.48, -1.82, 1.20 + q * .22, 2.6, -1.58, 'metal', '#4e564e') for q in (0, 1)]; g.light('cell', 1.3, 2.4, -1.7, '#d8d8b0', .7, 4.5, (0, 0, -3.4, 2.6, 2.7, .3), kind='cell')
    # long lamps on chains
    for i, x in enumerate((-10, -4, 2, 8, 13.5)):
        with g.part('block_lamp%d' % i, x, 4.62, 2.75): [g.box(-.78, -.03, q - .035, .78, .03, q + .035, 'lamp_glow', '#e0ecd8', sub=9) for q in (-.09, .09)]
        g.hull4([(x - .85, 4.62, 3.02), (x + .85, 4.62, 3.02), (x + .85, 4.62, 2.48), (x - .85, 4.62, 2.48)], [(x - .85, 4.80, 2.85), (x + .85, 4.80, 2.85), (x + .85, 4.80, 2.65), (x - .85, 4.80, 2.65)], 'metal', '#5a625a'); [g.cyl(x + q * .6, 4.8, H, 2.75, .012, n=4, mat='metal', tint='#3a3e3a', cap='') for q in (-1, 1)]
        g.light('block%d' % i, x, 4.3, 2.75, '#d0e0c8', 1.05, 8.5, (-13, 0, -.5, 16, 6.3, 4.9), kind='block', flicker=.4 if i == 1 else 0)
    for i, x in enumerate((-6, 5, 13.0)): g.box(x - .1, 2.62, ZS - .04, x + .1, 2.86, ZS, 'metal', '#4e564e'); g.lathe([(.08, 2.62), (.1, 2.70), (.09, 2.80), (.03, 2.85)], 8, 'lamp_glow', '#ff3020', x, ZS - .12); g.light('red%d' % i, x, 2.7, ZS - .4, '#ff2010', 1.15, 9, kind='red', on=False)
    g.lathe([(.07, 2.80), (.09, 2.88), (.08, 2.96), (.03, 3.0)], 8, 'lamp_glow', '#ff3020', 15.80, 1.6); g.light('red3', 15.4, 2.8, 1.6, '#ff2010', 1.0, 6, kind='red', on=False)
    for i, x in enumerate((-6.2, 2.2, 10.6)): g.light('moon%d' % i, x, 4.4, 3.5, '#5a7898', .42, 6.5, kind='always')
    # pipes, duct, stencils, what stands along the wall
    for y, r, c in ((2.96, .055, '#7a7466'), (2.80, .035, '#6a5a4a')): g.tube([(-13, y, ZS - .10), (16, y, ZS - .10)], r, 6, 'metal', c, caps=False)
    for x in (-11.6, 8.7): g.tube([(x, 2.96, ZS - .10), (x, 0, ZS - .10)], .05, 6, 'metal', '#7a7466', caps=False); g.lathe([(.075, 1.0), (.075, 1.08)], 8, 'rust', None, x, ZS - .10)
    g.box(-13, 5.30, 3.55, 16, 5.78, 4.05, 'metal', '#6a706a', sub=2.2) ; [g.box(x - .03, 5.26, 3.51, x + .03, 5.82, 4.09, 'metal', '#565c56') for x in np.arange(-12, 16, 2.1)]
    g.pic(1.3, 1.95, ZS - .012, 1.9, .95, pi, 'print_blockd'); g.pic(4.4, 1.85, ZS - .012, 1.7, .43, pi, 'print_stairs'); g.pic(11.9, 1.85, ZS - .012, 1.7, .43, pi, 'print_stairs')
    for x in (-3.4, 6.6): g.box(x - .9, .42, ZS - .42, x + .9, .47, ZS - .06, 'metal', '#7a827a'); [g.box(x + q * .7 - .03, 0, ZS - .38, x + q * .7 + .03, .42, ZS - .10, 'metal', '#58645c') for q in (-1, 1)]; g.solid(x - .9, ZS - .45, x + .9, ZS, 0, .5)
    g.box(-.62, .85, ZS - .18, -.02, 1.75, ZS, 'plain', '#8a2a20'); g.quad((-.07, .92, ZS - .185), (-.57, .92, ZS - .185), (-.57, 1.68, ZS - .185), (-.07, 1.68, ZS - .185), 'shopglass', '#6a7070', fit=True, sub=9); g.solid(-.65, ZS - .2, 0, ZS)
    for x in (2.6, 10.0):   # radiators
        [g.box(x + q * .11 - .04, .12, ZS - .20, x + q * .11 + .04, .78, ZS - .05, 'metal', '#8a887a', sub=2) for q in range(-5, 6)]; g.box(x - .62, .20, ZS - .16, x + .62, .26, ZS - .09, 'metal', '#7a7868'); g.solid(x - .62, ZS - .22, x + .62, ZS, 0, .8)
    with g.at(-6.4, 0, 3.72, .16): g.box(-.62, .22, -.34, .62, .90, .34, 'cloth', '#8a8672'); g.box(-.66, .88, -.38, .66, .94, .38, 'metal', '#7a827a', skip='u'); g.bevel(-.56, .86, -.28, .56, 1.04, .28, .10, 'cloth', '#a87a4a'); [g.cyl(a * .5, 0, .2, b * .26, .05, n=6, mat='dark_plastic') for a in (-1, 1) for b in (-1, 1)]; g.solid(-.66, -.38, .66, .38, 0, 1)
    with g.at(7.95, 0, 3.55, -.35):
        [g.box(-.50, y, -.28, .50, y + .035, .28, 'metal', '#9a9c98') for y in (.25, .85)]; [g.box(a * .48 - .02, 0, b * .26 - .02, a * .48 + .02, .95, b * .26 + .02, 'metal', '#8a8c88') for a in (-1, 1) for b in (-1, 1)]
        for q in range(3): g.box(-.42, .885 + q * .05, -.20, .02, .915 + q * .05, .20, 'plain', '#6a5a4a'); g.box(.10, .885 + q * .05, -.20, .46, .915 + q * .05, .20, 'plain', '#5a5248')
        g.solid(-.5, -.28, .5, .28, 0, 1)
    St.mopbucket(g, -2.0, 3.7); g.pic(8.9 + 3.9, 1.6, ZS - .012, 1.2, .8, pi, 'corkboard')
    for x, z, s in ((-4.6, 3.0, 1.9), (5.6, 2.9, 1.5), (10.4, 2.2, 1.7), (.4, 3.5, 1.1)): g._flat(x, .010, z, s, s * .8, x, 'wet_patch')
    for x in (-9, -3, 3, 9): g._flat(x, .009, 2.3, .34, .34, 0, 'black'); g._flat(x, .014, 2.3, .36, .36, 0, 'grate', '#9aa09a')
    # the officer's post and the way out
    with g.at(13.9, 0, 3.72, pi): K.table(g, 1.9, .7, .8, 'metal', '#8a9088', t=.06); g.box(-.4, .8, -.1, .0, .83, .15, 'newspaper', fit='u'); K.cup(g, .5, .8, 0, '#8a8a80'); g.box(-.92, .1, -.3, -.5, .78, .3, 'metal', '#7a827a')
    with g.at(14.4, .8, 3.7, pi): K.radio(g, 0)
    with g.part('door_stair', 15.90, 0, 1.05, -pi / 2, kind='door', auto=False, width=1.1, swing=-1): g.box(0, .01, -.03, 1.1, 2.1, .03, 'door_metal', fit='ns', sub=1); [g.knob(1.0, 1.0, sg * .03, sg, '#a8a89c', long=True) for sg in (-1, 1)]; g.box(.35, 1.35, -.034, .75, 1.85, .034, 'win_dark', '#6a7a80', fit='ns')
    g.pic(15.93, 2.36, 1.6, .8, .26, -pi / 2, 'sign_stairc'); g.pic(15.93, 2.64, 1.6, .52, .2, -pi / 2, 'sign_exit'); g.box(15.88, 0, .95, 15.94, 2.2, 1.05, 'metal'); g.box(15.88, 0, 2.15, 15.94, 2.2, 2.25, 'metal'); g.box(15.88, 2.1, .95, 15.94, 2.2, 2.25, 'metal')
    g.box(15.90, 1.0, 2.75, 15.95, 2.0, 4.05, 'metal', '#58645c'); g.quad((15.89, 1.07, 2.82), (15.89, 1.07, 3.98), (15.89, 1.93, 3.98), (15.89, 1.93, 2.82), 'win_dark', '#8a9aa0', fit=True, sub=9)
    # the shut end: a gate, and dark behind it
    g.box(-12.99, 0, 2.55, -12.97, 2.4, 4.1, 'black', skip='w'); bars(2.55, 4.1, 0, 0, .01) if False else [g.cyl(-12.90, 0, 2.4, z, .02, n=5, mat='metal', tint=ST, cap='') for z in np.linspace(2.6, 4.05, 10)]; [g.box(-12.93, y, 2.55, -12.87, y + .06, 4.1, 'metal', ST) for y in (.03, 1.1, 2.34)]
    for b in ((-13.2, ZS - .05, 16.2, ZS + .3), (-13.3, -.1, -12.8, ZS), (15.85, -.1, 16.2, ZS), (-13, -.12, 1.1, .08), (2.52, -.12, 16, .08), (-.1, -3.5, .1, 0), (2.5, -3.5, 2.7, 0), (0, -3.6, 2.6, -3.35), (12.9, 3.3, 14.9, ZS)): g.solid(*b, 0, 3)
    g.solid(1.1, -.06, 2.52, .14, 0, 3, tag='cell_col'); g.anchor('stairdoor', 15.5, 1.6, 1.1, 1.6); g.anchor('cot', .55, -2.3, .6, 1.4); g.zone('corridor', -13, .2, 16, ZS); g.zone('cell', 0, -3.4, 2.6, 0); g.spawn('cot', 1.6, -1.9, pi); g.J['bounds'] = [-12.7, -3.25, 15.75, ZS - .2]

# ---------- the roof, and everything you can see from it ----------
Y0 = -26.0
def ground(x, z):
    """the valley: flat round the prison, a little lower where the town is, hills all the way round"""
    sm = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t))); e = ((x - 66) / 1.28) ** 2 + z * z; r = e ** .5; h = 40 * sm((r - 104) / 74) * (.72 + .20 * sin(x * .047 + 1) + .16 * sin(z * .061 + x * .013) + .08 * sin(x * .11 - z * .09)); return Y0 - 3.4 * sm((x - 56) / 22) * (1 - sm((r - 104) / 40)) + h
def far_house(g, x, z, ry, w, d, h, rh, tint, roof, lit, R, dark=False):
    y = ground(x, z) - .3
    with g.at(x, y, z, ry):
        g.box(-w / 2, 0, -d / 2, w / 2, h, d / 2, 'plain', tint, skip='ud', sub=99); o = .5; k = rh / (d / 2)
        for s in (-1, 1): P = [(-w / 2 - o, h - k * o, s * (d / 2 + o)), (w / 2 + o, h - k * o, s * (d / 2 + o)), (w / 2 + o, h + rh, 0), (-w / 2 - o, h + rh, 0)]; g.quad(*(P if s > 0 else (P[1], P[0], P[3], P[2])), 'plain', roof, sub=99); q = [(s * w / 2, h, d / 2), (s * w / 2, h, -d / 2), (s * w / 2, h + rh, 0)]; g.poly(q if s > 0 else [q[1], q[0], q[2]], [(p[2] / 1.7, p[1] / 1.7) for p in q], 'plain', tint)
        g.box(w * .22, h + rh * .3, -.4, w * .22 + .8, h + rh + 1.0, .4, 'brick_dark', skip='d', sub=99)
        for fl in range(max(1, int(h // 2.7))):
            for s in (-1, 1):
                for q in (-.28, .28):
                    on = (not dark) and R.random() < lit; c = ('#ffb860', '#ffca80', '#e8a048', '#b8c8ff')[int(R.integers(0, 4)) if R.random() < .4 else 0] if on else '#0c1014'; m = 'lamp_glow' if on else 'plain'; yy = 1.0 + fl * 2.8; ww, hh = .62, 1.35
                    g.quad(*((lambda a: a if s > 0 else (a[1], a[0], a[3], a[2]))(((q * w - ww, yy, s * (d / 2 + .05)), (q * w + ww, yy, s * (d / 2 + .05)), (q * w + ww, yy + hh, s * (d / 2 + .05)), (q * w - ww, yy + hh, s * (d / 2 + .05))))), m, c, sub=99, fit=True)
                    g.quad(*((lambda a: a if s > 0 else (a[1], a[0], a[3], a[2]))(((s * (w / 2 + .05), yy, -q * d + ww), (s * (w / 2 + .05), yy, -q * d - ww), (s * (w / 2 + .05), yy + hh, -q * d - ww), (s * (w / 2 + .05), yy + hh, -q * d + ww)))), m, c, sub=99, fit=True)
def gl(g, x, y, z, r, c, flat=None):
    """a light seen from far away: a bright point, a halo toward the roof, and what it throws on the ground"""
    o = g.noao; g.noao = True; g.pic(x - .3, y, z, r, r, -pi / 2, 'glow', c); g.pic(x - .32, y, z, .45, .45, -pi / 2, 'lamp_glow', c)
    if flat: yy = ground(x, z) + .22; f = flat / 2; g.quad((x - f, yy, z + f), (x + f, yy, z + f), (x + f, yy, z - f), (x - f, yy, z - f), 'glow', tuple(np.array(col3(c)) * .42), fit=True)
    g.noao = o
def col3(c): return [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def road(g, pts, w, lamps=None, col='#9a9aa4', every=17, side=1):
    P = [np.array(p, float) for p in pts]; out = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.hypot(*(b - a)) / 8))
        for i in range(n): out.append(a + (b - a) * i / n)
    out.append(P[-1]); L = 0
    for a, b in zip(out[:-1], out[1:]):
        d = (b - a) / (np.hypot(*(b - a)) + 1e-9); q = np.array([-d[1], d[0]]) * w / 2; h = lambda p: (p[0], ground(p[0], p[1]) + .12, p[1]); g.quad(*[h(p) for p in (a + q, b + q, b - q, a - q)], 'asphalt', col, sub=99); L += np.hypot(*(b - a))
        if lamps and L >= every: L = 0; p = a - q * 1.5 * side; y = ground(*p); g.box(p[0] - .09, y, p[1] - .09, p[0] + .09, y + 7, p[1] + .09, 'metal', '#3a3c3e', sub=99); gl(g, p[0], y + 7, p[1], 5.2, lamps, 15); side = -side
def town_far(g):
    R = np.random.default_rng(11); step = 15.0; xs = np.arange(-120, 252, step); zs = np.arange(-180, 181, step)
    for xa in xs:
        for za in zs:
            xb, zb = xa + step, za + step
            if xa > -20 and xb < 20 and za > -14 and zb < 14: continue
            c = .5 * (ground(xa, za) + ground(xb, zb)); far = c > Y0 + 3; g.quad((xa, ground(xa, zb), zb), (xb, ground(xb, zb), zb), (xb, ground(xb, za), za), (xa, ground(xa, za), za), 'forest' if far else 'grass', '#5a6458' if far else '#5c6456', sub=99)
    # Route 9 comes over the hill, runs past the prison road and through the town
    AM, WH = '#ffb050', '#dfe8ff'
    road(g, [(74, -150), (78, -90), (80, -40), (80, 40), (77, 90), (70, 150)], 8, AM, every=15); road(g, [(46, 8), (62, 8), (80, 6)], 6, AM, every=13)
    for z, x1 in ((-2, 132), (-34, 128), (32, 130)): road(g, [(80, z), (104, z - 1), (x1, z - 4)], 6.5, AM, every=15)
    road(g, [(112, -34), (113, 32)], 6, AM, every=17); road(g, [(132, -6), (150, -13), (186, -22)], 6, None)
    tints = ('#8a9094', '#7a8288', '#8c8674', '#70787a', '#80766a', '#6c7468')
    def H(x, z, ry, dark=False, lit=.5): two = R.random() < .45; far_house(g, x, z, ry + (R.random() - .5) * .1, 9 + R.random() * 3, 7.5 + R.random() * 1.5, 5.6 if two else 3.0, 2.6 + R.random() * .8, tints[int(R.integers(6))] if not dark else '#4a4e50', ('#4a4a50', '#544a48', '#40444a')[int(R.integers(3))] if not dark else '#2c2c30', lit, R, dark)
    for z, xs_ in ((-34, (88, 99, 122)), (32, (88, 99.5, 122))):
        for x in xs_: H(x, z - 9.5, 0); H(x + 2, z + 8.5, 0)
    for x in (121, 131.5): H(x, -13, 0); H(x - 1, 6.5, 0)
    for z in (-74, -61, -48, 54, 66, 78, 90): H(70.5 + abs(z) * .02, z, pi / 2); H(90, z + 4, pi / 2)
    for x, z in ((104, -56), (116, -58), (102, 52), (115, 50), (127, 20), (134, 40), (122, -48), (106, 14)): H(x, z, R.random() * 3, lit=.35)
    # Maple Court, where the lights stop
    for x, z in ((149, -3), (161, -6), (173, -9), (152, -23), (164, -27), (176, -31)): H(x, z, -.24, dark=True)
    # First Church, floodlit
    cx, cz = 98, -14; y = ground(cx, cz) - .3; W = '#c8ccd0'
    with g.at(cx, y, cz):
        g.box(-3, 0, -5, 15, 8, 5, 'plain', W, skip='du', sub=3.5)
        for s in (-1, 1): P = [(-3.4, 7.6, s * 5.6), (15.5, 7.6, s * 5.6), (15.5, 14, 0), (-3.4, 14, 0)]; g.quad(*(P if s > 0 else (P[1], P[0], P[3], P[2])), 'shingle', '#5a5c64', sub=6)
        g.poly([(-3, 8, -5), (-3, 8, 5), (-3, 13.6, 0)], [(-3, 5), (3, 5), (0, 8)], 'plain', W); g.poly([(15, 8, 5), (15, 8, -5), (15, 13.6, 0)], [(-3, 5), (3, 5), (0, 8)], 'plain', W)
        g.box(-7, 0, -2.4, -2.4, 17, 2.4, 'plain', W, sub=3.5); g.box(-7.3, 16.8, -2.7, -2.1, 17.4, 2.7, 'wood_white', sub=9); g.box(-6.3, 17.4, -1.7, -3.1, 21, 1.7, 'plain', W, sub=9); g.box(-6.5, 20.8, -1.9, -2.9, 21.3, 1.9, 'wood_white', sub=9)
        g.quad((-6.32, 17.9, -.8), (-6.32, 17.9, .8), (-6.32, 20.3, .8), (-6.32, 20.3, -.8), 'black', sub=9); g.hull4([(-6.5, 21.3, 1.8), (-2.9, 21.3, 1.8), (-2.9, 21.3, -1.8), (-6.5, 21.3, -1.8)], [(-4.75, 34, .05), (-4.65, 34, .05), (-4.65, 34, -.05), (-4.75, 34, -.05)], 'shingle', '#8a8e98')
        g.box(-4.8, 34, -.1, -4.6, 36.6, .1, 'metal', '#c8c8c0', sub=9); g.box(-4.8, 35.4, -.9, -4.6, 35.7, .9, 'metal', '#c8c8c0', sub=9); [g.quad((-7.04, .3, q * .95 - .85), (-7.04, .3, q * .95 + .85), (-7.04, 3.6, q * .95 + .85), (-7.04, 3.6, q * .95 - .85), 'door_red', fit=True, sub=9) for q in (-1, 1)]
        g.quad((-7.05, 5.2, -1.1), (-7.05, 5.2, 1.1), (-7.05, 9.6, 1.1), (-7.05, 9.6, -1.1), 'lamp_glow', '#ffb458', sub=9); g.quad((-7.06, 11.6, -.9), (-7.06, 11.6, .9), (-7.06, 13.4, .9), (-7.06, 13.4, -.9), 'clock', fit=True, sub=9)
        for s in (-1, 1):
            for x in (0, 4, 8, 12): q = [(x - .7, 2, s * 5.05), (x + .7, 2, s * 5.05), (x + .7, 6.2, s * 5.05), (x - .7, 6.2, s * 5.05)]; g.quad(*(q if s > 0 else (q[1], q[0], q[3], q[2])), 'lamp_glow', '#e89a40', sub=9)
        for s in (-1, 1): q = [(-3.04, 2.2, s * 3.7 - .6), (-3.04, 2.2, s * 3.7 + .6), (-3.04, 5.6, s * 3.7 + .6), (-3.04, 5.6, s * 3.7 - .6)]; g.quad(*q, 'lamp_glow', '#e89a40', sub=9)
    g.noao = True; g.pic(cx - 4.9, y + 36.9, cz, 9, 9, -pi / 2, 'glow', '#ff2418'); g.pic(cx - 5.0, y + 36.9, cz, .9, .9, -pi / 2, 'lamp_glow', '#ff5040'); g.pic(cx - 7.4, y + 7.4, cz, 13, 13, -pi / 2, 'glow', '#5a3c18'); g.noao = False
    g.light('church', cx - 13, y + 5, cz + 3, '#ffe0b0', 1.15, 27, kind='always'); g.light('town_a', 90, Y0 + 7, 18, '#ffb060', .6, 30, kind='always'); g.light('town_b', 90, Y0 + 7, -40, '#ffb060', .6, 30, kind='always')
    # gas station, a row of shops, the police, the water tower, the radio mast
    y = ground(87, 14); g.box(83, y + 4.6, 9, 91, y + 5.4, 19, 'plain', '#a83a2a', sub=4); g.quad((83, y + 4.58, 9), (91, y + 4.58, 9), (91, y + 4.58, 19), (83, y + 4.58, 19), 'lamp_glow', '#e8f0ff', sub=9); [g.box(87 - .2, y, z - .2, 87 + .2, y + 4.6, z + .2, 'metal', sub=9) for z in (11, 17)]; g.box(93, y, 9, 100, y + 3.8, 19, 'siding', '#8a8c90', sub=5); g.quad((92.95, y + .6, 10), (92.95, y + .6, 18), (92.95, y + 2.8, 18), (92.95, y + 2.8, 10), 'lamp_glow', '#dfe8d8', sub=9); g.noao = True; g.quad((78, y + .3, 24), (94, y + .3, 24), (94, y + .3, 4), (78, y + .3, 4), 'glow', '#6a7078', fit=True); g.pic(82, y + 4.6, 14, 15, 9, -pi / 2, 'glow', '#4a5058'); g.noao = False
    y = ground(66, -24); g.box(62, y, -44, 70, y + 4.4, -18, 'brick_dark', '#a09a94', sub=5); g.box(61.4, y + 3.0, -44, 62, y + 4.9, -18, 'plain', '#6a5a44', sub=6); [g.quad((61.95, y + .5, z), (61.95, y + .5, z + 4.6), (61.95, y + 2.7, z + 4.6), (61.95, y + 2.7, z), 'lamp_glow', c, sub=9) for z, c in ((-43, '#141a20'), (-37.5, '#ffd890'), (-32, '#141a20'), (-26.5, '#c8d8e8'), (-21.5, '#141a20'))]
    y = ground(104, 22) ; g.box(100, y, 19.5, 109, y + 4.6, 26, 'brick', '#8a8a90', sub=5); [g.quad((99.95, y + 1.2, z), (99.95, y + 1.2, z + 1.4), (99.95, y + 2.8, z + 1.4), (99.95, y + 2.8, z), 'lamp_glow', '#d8e4c8', sub=9) for z in (20.4, 23.4)]; gl(g, 99.8, y + 4.4, 22.6, 4.5, '#5a8aff')
    x, z = 142, 26; y = ground(x, z); [g.tube([(x + a * 4, y, z + b * 4), (x + a * 2.6, y + 17, z + b * 2.6)], .35, 4, 'metal', '#6a7074', caps=False) for a in (-1, 1) for b in (-1, 1)]; g.lathe([(.8, y + 15.6), (4.6, y + 17.4), (5.0, y + 19), (5.0, y + 23.4), (3.4, y + 26), (.3, y + 27.4)], 10, 'metal', '#9aa4aa', x, z); g.text(x - 5.15, y + 21.2, z, 1.5, 'HALBROOK', -pi / 2, '#1c2024'); gl(g, x, y + 28, z, 6, '#ff3020')
    x, z = 108, 74; y = ground(x, z); [g.tube([(x + 1.5 * sin(q), y, z + 1.5 * cos(q)), (x + .5 * sin(q), y + 52, z + .5 * cos(q))], .22, 3, 'metal', '#7a3a34', caps=False) for q in (0, 2.09, 4.19)]; [g.box(x - 1.4 + k * .017, y + k, z - .1, x + 1.4 - k * .017, y + k + .25, z + .1, 'metal', '#8a8a84', sub=99) for k in range(3, 52, 5)]; [gl(g, x, y + k, z, r, '#ff2a1c') for k, r in ((18, 4), (35, 4.5), (52, 7))]
    # cars with their lights on, trees
    for x, z, s in ((82, -66, 1), (77.5, 58, -1), (82, 34, 1), (100, -4, -1)): y = ground(x, z); g.box(x - .9, y + .2, z - 2.1, x + .9, y + 1.4, z + 2.1, 'plain', '#2a2c34', sub=99); [gl(g, x + q, y + .8, z + 2.2 * s, 2.6, WH if s > 0 else '#ff3a24') for q in (-.6, .6)]
    road_x = lambda x, z: abs(x - 79) < 8 or (56 < x < 134 and min(abs(z + 2), abs(z + 34), abs(z - 32)) < 6) or (44 < x < 82 and abs(z - 8) < 7) or abs(x - 112.5) < 6 or (130 < x < 190 and abs(z + 13 + (x - 150) * .25) < 24)
    k = 0
    while k < 210:
        x, z = 50 + R.random() * 150, (R.random() - .5) * 250; e = ground(x, z) - Y0
        if road_x(x, z) or (86 < x < 122 and -34 < z < 30 and R.random() < .8): continue
        s = 7 + R.random() * 6; g.cards(x, ground(x, z) - .4, z, s * .62, s, 'pine', 2, '#5c6a5c' if e < 4 else '#4a564c', ry=R.random() * 3); k += 1
    for k in range(150):   # the tree line along the ridges
        a = 2 * pi * k / 150 + R.random() * .04; r = 150 + 22 * R.random(); x, z = 66 + 1.28 * r * cos(a), r * sin(a); s = 12 + R.random() * 7
        if abs(z) < 178 and -118 < x < 250: g.cards(x, ground(x, z) - .8, z, s * .75, s, 'pine', 1, '#3c463e', ry=np.arctan2(-(x - 10), -z) + 0)
def prison_grounds(g):
    Y = Y0; R = np.random.default_rng(4)
    def block(x0, z0, x1, z1, h, face, lit=.22):
        g.box(x0, Y, z0, x1, Y + h, z1, 'prison_wall', '#8a8a84', sub=7, skip='d'); g.box(x0 - .3, Y + h, z0 - .3, x1 + .3, Y + h + 1.0, z1 + .3, 'concrete', '#6a6a64', sub=12)
        for ax, c, a, b, s in (('z', x1, z0, z1, 1), ('z', x0, z0, z1, -1), ('x', z1, x0, x1, 1), ('x', z0, x0, x1, -1)):
            if (ax, s) not in face: continue
            for q in np.arange(a + 2.2, b - 1.4, 3.1):
                for y in np.arange(Y + 2.4, Y + h - 1.4, 3.3):
                    on = R.random() < lit; g.pic(*((c + s * .06, y, q) if ax == 'z' else (q, y, c + s * .06)), .95, 1.2, (s * pi / 2 if ax == 'z' else (0 if s > 0 else pi)), 'lamp_glow' if on else 'plain', '#ffc880' if on else '#0c1012')
    # our own walls going down
    for q in (((18.3, Y, 12.3), (18.3, Y, -12.3), (18.3, 0, -12.3), (18.3, 0, 12.3)), ((-18.3, Y, 12.3), (18.3, Y, 12.3), (18.3, 0, 12.3), (-18.3, 0, 12.3)), ((18.3, Y, -12.3), (-18.3, Y, -12.3), (-18.3, 0, -12.3), (18.3, 0, -12.3)), ((-18.3, Y, -12.3), (-18.3, Y, 12.3), (-18.3, 0, 12.3), (-18.3, 0, -12.3))): g.quad(*q, 'prison_wall', '#8a8a84', sub=5)
    for y in np.arange(-3.2, Y + 2, -3.3):
        for z in np.arange(-10.5, 11, 3.0): on = R.random() < .15; g.box(18.28, y - .75, z - .62, 18.42, y - .62, z + .62, 'concrete', '#6a6a64', sub=9); g.pic(18.33, y, z, .95, 1.2, pi / 2, 'lamp_glow' if on else 'plain', '#ff4a34' if on else '#0c1012')
    # the other blocks, the powerhouse and its chimney
    block(-20, -62, 22, -40, 22, (('x', 1), ('z', 1))); block(-22, 38, 18, 58, 22, (('x', -1), ('z', 1))); block(-70, -34, -46, 34, 19, (('z', 1),)); block(26, 52, 40, 64, 9, (('z', 1), ('x', -1)), .5)
    g.lathe([(2.2, Y), (1.5, Y + 40), (1.7, Y + 40.2), (1.7, Y + 41.4)], 10, 'brick_dark', '#8a8480', 33, 58); g.noao = True; g.pic(31, Y + 42, 58, 6, 6, -pi / 2, 'glow', '#ff2a1c'); g.noao = False
    # the yard: asphalt, a court, a worn ring, tables, lamps
    g.quad((18.3, Y + .06, 40), (45.8, Y + .06, 40), (45.8, Y + .06, -40), (18.3, Y + .06, -40), 'asphalt', '#7a7c80', sub=6)
    for a in ((24, -8, 38, -7.8), (24, 6.8, 38, 7), (24, -8, 24.2, 7), (37.8, -8, 38, 7), (24, -.6, 38, -.4)): g.quad((a[0], Y + .1, a[3]), (a[2], Y + .1, a[3]), (a[2], Y + .1, a[1]), (a[0], Y + .1, a[1]), 'plain', '#9a988a', sub=9)
    for z, s in ((-8.6, 1), (7.6, -1)): g.box(30.9, Y, z - .1, 31.1, Y + 3.2, z + .1, 'metal', sub=9); g.box(30, Y + 2.8, z + s * .3 - .04, 32, Y + 4, z + s * .3 + .04, 'plain', '#b0aca0', sub=9)
    for x, z in ((27, 16), (33, 18), (27, -18), (34, -22)): g.box(x - 1, Y + .7, z - .4, x + 1, Y + .8, z + .4, 'metal', '#8a8c88', sub=9); [g.box(x - 1, Y + .4, z + q - .15, x + 1, Y + .46, z + q + .15, 'metal', '#7a7c78', sub=9) for q in (-.75, .75)]
    for x, z in ((22, 26), (22, -28), (40.5, 12), (40.5, -14)): g.box(x - .1, Y, z - .1, x + .1, Y + 9, z + .1, 'metal', '#4a4e4a', sub=9); g.box(x - .7, Y + 8.9, z - .25, x + .7, Y + 9.2, z + .25, 'lamp_glow', '#e8f0ff', sub=9); g.noao = True; g.quad((x - 9, Y + .16, z + 9), (x + 9, Y + .16, z + 9), (x + 9, Y + .16, z - 9), (x - 9, Y + .16, z - 9), 'glow', '#586070', fit=True); g.pic(x - .8, Y + 9, z, 5, 5, -pi / 2, 'glow', '#8a98b0'); g.noao = False
    # inner fence, dead ground, outer wall with towers and a gate
    for z0, z1 in ((-40, 3), (13, 40)): n = 9 if z1 > 20 else 14; [g.pic(42.4, Y + 1.9, z0 + (z1 - z0) * (i + .5) / n, (z1 - z0) / n, 3.8, -pi / 2, 'chainlink', '#8a9090', two=True) for i in range(n)]
    for z0, z1 in ((-70, 3.6), (12.4, 70)): g.box(45.8, Y, z0, 46.6, Y + 7.5, z1, 'prison_wall', '#8a8a84', sub=8); g.box(45.6, Y + 7.5, z0, 46.8, Y + 7.8, z1, 'concrete', '#6a6a64', sub=14); L = z1 - z0; n = round(L / 5); [g.pic(46.2, Y + 8.4, z0 + L * (i + .5) / n, L / n, 1.3, -pi / 2, 'razor', two=True) for i in range(n)]
    for z in (-70, 70): g.box(-72, Y, z - .4, 46.6, Y + 7.5, z + .4, 'prison_wall', '#7a7a74', sub=14)
    g.box(-72.6, Y, -70, -72, Y + 7.5, 70, 'prison_wall', '#7a7a74', sub=14); [g.box(45.4, Y, z - 1, 47, Y + 9, z + 1, 'prison_wall', '#8a8a84', sub=9) for z in (3.4, 12.6)]; g.box(46, Y + 7.2, 4, 46.6, Y + 8.4, 12, 'metal', '#6a706a', sub=9); [g.box(46.1, Y, z - .08, 46.3, Y + 7.2, z + .08, 'metal', '#6a706a', sub=99) for z in np.arange(4.8, 12, .8)]
    for z in (-30, 34):
        g.hull4([(43.8, Y, z + 2.4), (48.6, Y, z + 2.4), (48.6, Y, z - 2.4), (43.8, Y, z - 2.4)], [(44.6, Y + 11, z + 1.6), (47.8, Y + 11, z + 1.6), (47.8, Y + 11, z - 1.6), (44.6, Y + 11, z - 1.6)], 'prison_wall', '#8a8a84'); g.box(43.6, Y + 11, z - 2.6, 48.8, Y + 11.4, z + 2.6, 'concrete', sub=9); g.box(44.2, Y + 11.4, z - 2, 48.2, Y + 12.3, z + 2, 'metal', '#58645c', sub=9); g.box(44.3, Y + 12.3, z - 1.9, 48.1, Y + 13.9, z + 1.9, 'lamp_glow', '#c8b070', sub=9); [g.box(46.2 + a * 1.95 - .1, Y + 12.3, z + b * 1.95 - .1, 46.2 + a * 1.95 + .1, Y + 13.9, z + b * 1.95 + .1, 'metal', '#3a3e3a', sub=9) for a in (-1, 0, 1) for b in (-1, 1)]
        g.hull4([(43.4, Y + 13.9, z + 2.8), (49, Y + 13.9, z + 2.8), (49, Y + 13.9, z - 2.8), (43.4, Y + 13.9, z - 2.8)], [(46, Y + 15.8, z + .2), (46.4, Y + 15.8, z + .2), (46.4, Y + 15.8, z - .2), (46, Y + 15.8, z - .2)], 'shingle', '#6a6a70', base=True); g.noao = True; g.pic(43.2, Y + 13, z, 8, 8, -pi / 2, 'glow', '#8a7440'); g.noao = False
    g.light('yard_a', 30, Y + 7, -14, '#a8b8d8', .8, 24, kind='always'); g.light('yard_b', 30, Y + 7, 16, '#a8b8d8', .8, 24, kind='always')
def roof(g):
    PC = 'prison_wall'; tar = 'roof_tar'
    g.quad((-18, 0, 12), (18, 0, 12), (18, 0, -12), (-18, 0, -12), tar, '#c8ccd0', sub=1.5)
    for b in ((-18.3, 0, -12.3, 18.3, 1.05, -12), (-18.3, 0, 12, 18.3, 1.05, 12.3), (-18.3, 0, -12, -18, 1.05, 12), (18, 0, -12, 18.3, 1.05, .4), (18, 0, 2.6, 18.3, 1.05, 12), (18, 0, .4, 18.3, .42, 2.6)): g.box(*b, PC, '#a8a89e', sub=1.6, skip='u'); g.solid(b[0], b[2], b[3], b[5], 0, 2.4)
    for b in ((-18.38, 1.05, -12.38, 18.38, 1.13, -11.92), (-18.38, 1.05, 11.92, 18.38, 1.13, 12.38), (-18.38, 1.05, -11.92, -17.92, 1.13, 11.92), (17.92, 1.05, -11.92, 18.38, 1.13, .4), (17.92, 1.05, 2.6, 18.38, 1.13, 11.92)): g.box(*b, 'metal', '#7a7e7c', sub=2)
    g.box(17.98, .42, .4, 18.34, .47, 2.6, 'concrete', '#a8a498', sub=.6)   # where a length of the wall came down, and only the footing is left
    for z, h in ((.4, 1.05), (2.6, 1.05)): s = 1 if z < 1 else -1; g.hull4([(18.0, .42, z + (.34 if s > 0 else 0)), (18.3, .42, z + (.34 if s > 0 else 0)), (18.3, .42, z + (0 if s > 0 else -.34)), (18.0, .42, z + (0 if s > 0 else -.34))], [(18.0, .86, z + (.06 if s > 0 else 0)), (18.3, .98, z + (.10 if s > 0 else 0)), (18.3, .98, z + (0 if s > 0 else -.10)), (18.0, .86, z + (0 if s > 0 else -.06))], 'concrete', '#7a766a')
    for i in range(9): x, z = 17.3 + .6 * sin(i * 2.7), 1.5 + 1.7 * sin(i * 4.1); g.box(x - .07, 0, z - .06, x + .06, .07, z + .06, 'concrete', '#8a867a', sub=9) if abs(z - 1.5) > .7 else None
    for b in ((-17.95, .02, -11.97, 17.95, .16, -11.8), (-17.95, .02, 11.8, 17.95, .16, 11.97), (17.8, .02, -11.8, 17.97, .16, .4), (17.8, .02, 2.6, 17.97, .16, 11.8), (-17.97, .02, -8.4, -17.8, .16, 11.8)): g.box(*b, 'dark_plastic', '#8a8a8a', sub=3)
    def razor(x0, z0, x1, z1):
        L = abs(x1 - x0) + abs(z1 - z0); n = round(L / 1.5); q = lambda a, y: (x0 + (x1 - x0) * a, y, z0 + (z1 - z0) * a)
        for i in range(n): a, b = i / n, (i + 1) / n; g.quad(q(a, 1.13), q(b, 1.13), q(b, 1.78), q(a, 1.78), 'razor', fit=True, sub=9); g.quad(q(b, 1.13), q(a, 1.13), q(a, 1.78), q(b, 1.78), 'razor', fit=True, sub=9)
        for i in range(0, n + 1, 3): p = q(i / n, 0); g.cyl(p[0], 1.05, 1.9, p[2], .02, n=4, mat='metal', tint='#6a6e6a', cap='')
    razor(-18, -12.15, 18, -12.15); razor(-18, 12.15, 18, 12.15); razor(-18.15, -12, -18.15, 12); razor(18.15, -12, 18.15, .1); razor(18.15, 2.9, 18.15, 12); g.tube([(18.15, 1.5, .1), (18.3, 1.1, .5), (18.45, .5, .7), (18.42, -.3, .75)], .012, 4, 'metal', '#8a8e8a'); g.tube([(18.15, 1.5, 2.9), (18.35, 1.2, 2.5), (18.5, .7, 2.35)], .012, 4, 'metal', '#8a8e8a')
    # the stair hut
    ops = [O('z', -14.2, -10.15, 1.1, name='hut', mat='door_metal', hinge=-1, swing=1, y1=2.1, auto=False)]; BW = '#a8a49a'
    skin(g, 'z', -11.76, -8.54, -14.2, 1, ops, 'cinder', 0, 2.8, BW); skin(g, 'x', -17.76, -14.14, -11.7, -1, [], 'cinder', 0, 2.8, BW); skin(g, 'x', -17.76, -14.14, -8.6, 1, [], 'cinder', 0, 2.8, BW); skin(g, 'z', -11.76, -8.54, -17.7, -1, [], 'cinder', 0, 2.8, BW); g.box(-17.9, 2.8, -11.9, -14.0, 2.95, -8.4, 'concrete'); openings(g, ops, 'metal', '#6a6a60'); g.box(-14.4, 0, -10.75, -14.3, 2.15, -9.55, 'black'); g.solid(-17.7, -11.7, -14.15, -8.6, 0, 3); g.pic(-14.12, 2.45, -10.15, .9, .32, pi / 2, 'sign_stairc'); g.box(-14.12, 2.28, -9.25, -13.92, 2.5, -8.95, 'lamp_glow', '#ffd090'); g.box(-14.14, 2.5, -9.3, -13.88, 2.54, -8.9, 'metal', '#4a4e4a'); g.light('hut', -13.7, 2.3, -9.4, '#ffd090', .9, 7, kind='always')
    g.lathe([(.05, 2.95), (.04, 5.6)], 5, 'metal', '#8a8e8a', -16.8, -11); [g.box(-17.2 + k * .06, 4.3 + k * .35, -11.02, -16.4 - k * .06, 4.33 + k * .35, -10.98, 'metal', '#8a8e8a') for k in range(4)]
    # slabs laid across the tar, the way the men walk it: from the door to where the wall is down
    pts = [(-13.4, -10.0), (-10.5, -8.2), (-6.5, -4.4), (-1.0, -3.2), (6.0, -3.0), (11.0, -1.0), (14.2, 1.0), (17.0, 1.5)]
    for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
        L = np.hypot(xb - xa, zb - za); n = round(L / 1.02); a = np.arctan2(-(zb - za), xb - xa)
        for i in range(n):
            t = (i + .5) / n
            with g.at(xa + (xb - xa) * t, 0, za + (zb - za) * t, a + .05 * sin(i * 7.7 + xa)): g.box(-.47, 0, -.42, .47, .035, .42, 'sidewalk', ('#a8a69c', '#94928a', '#b0aea2')[i % 3], skip='d', sub=2)
    # skylights over the block, red with the alarm
    for i, x in enumerate((-6.6, 3.4)):
        with g.at(x, 0, .9):
            g.box(-2.7, 0, -1.1, 2.7, .46, 1.1, 'concrete', '#8a887c', skip='u'); [g.quad(*((-2.6, .46, s * 1.0), (2.6, .46, s * 1.0), (2.6, 1.02, 0), (-2.6, 1.02, 0)) if s > 0 else ((2.6, .46, -1.0), (-2.6, .46, -1.0), (-2.6, 1.02, 0), (2.6, 1.02, 0)), 'lamp_glow', '#7a1810', sub=9) for s in (-1, 1)]
            for s in (-1, 1): g.poly([(s * 2.6, .46, s * 1.0), (s * 2.6, .46, -s * 1.0), (s * 2.6, 1.02, 0)], [(0, 0), (1, 0), (.5, 1)], 'lamp_glow', '#5a120c'); [g.tube([(q * .52, .48, s * 1.02), (q * .52, 1.04, 0)], .03, 4, 'metal', '#3a3e3c', caps=False) for q in range(-5, 6)]
            g.box(-2.66, 1.0, -.05, 2.66, 1.06, .05, 'metal', '#3a3e3c'); g.solid(-2.7, -1.1, 2.7, 1.1, 0, 1); g.light('sky%d' % i, x, 1.6, .9, '#ff2a18', .8, 6.5, kind='always')
    # machines
    for x, z, w, d, h in ((-9, 7, 2.8, 1.9, 1.6), (8.5, 7.4, 3.2, 2.0, 1.8), (8, -8.4, 2.4, 1.7, 1.4)):
        with g.at(x, 0, z):
            g.box(-w / 2, .22, -d / 2, w / 2, h, d / 2, 'metal', '#8a908c', solid=True, sub=1); [g.box(q * (w / 2 - .2) - .08, 0, -d / 2 + .05, q * (w / 2 - .2) + .08, .22, d / 2 - .05, 'wood_grey') for q in (-1, 1)]; [g.quad((-w / 2 + .15 + k * (w - .3) / 2 + .04, .45, s * (d / 2 + .01)) if s > 0 else (-w / 2 + .15 + (k + 1) * (w - .3) / 2 - .04, .45, s * (d / 2 + .01)), (-w / 2 + .15 + (k + 1) * (w - .3) / 2 - .04, .45, s * (d / 2 + .01)) if s > 0 else (-w / 2 + .15 + k * (w - .3) / 2 + .04, .45, s * (d / 2 + .01)), (-w / 2 + .15 + (k + 1) * (w - .3) / 2 - .04, h - .22, s * (d / 2 + .01)) if s > 0 else (-w / 2 + .15 + k * (w - .3) / 2 + .04, h - .22, s * (d / 2 + .01)), (-w / 2 + .15 + k * (w - .3) / 2 + .04, h - .22, s * (d / 2 + .01)) if s > 0 else (-w / 2 + .15 + (k + 1) * (w - .3) / 2 - .04, h - .22, s * (d / 2 + .01)), 'grille', fit=True, sub=9) for k in (0, 1) for s in (-1, 1)]
            g.box(-w / 2 - .02, h, -d / 2 - .02, w / 2 + .02, h + .04, d / 2 + .02, 'metal', '#6a706c'); g.cyl(0, h + .04, h + .26, 0, .55, n=12, mat='metal', tint='#4a4e4a', cap=''); g.cyl(0, h + .1, h + .11, 0, .54, n=12, mat='black', cap='u'); [g.box(-.5 if q else -.05, h + .24, -.05 if q else -.5, .5 if q else .05, h + .27, .05 if q else .5, 'metal', '#5a5e5a') for q in (0, 1)]
            g.tube([(w / 2, .5, 0), (w / 2 + .9, .5, 0), (w / 2 + .9, .0, 0)], .11, 7, 'metal', '#7a7e7a', caps=False); g.solid(w / 2, -.15, w / 2 + 1.05, .15, 0, .7)
    g.box(-12.5, .35, 6.8, -10.6, .75, 7.2, 'metal', '#7a807c', sub=1); g.box(-15.4, .30, 4.0, -15.0, .7, 10.5, 'metal', '#7a807c', sub=1.4); [g.box(-15.5, 0, z, -14.9, .3, z + .12, 'wood_grey') for z in (4.4, 7, 9.8)]; g.solid(-15.5, 4, -14.9, 10.5, 0, .8)
    for x, z in ((-11, 2), (-1.6, 9.5), (12.6, 4.6), (13.8, 9.2), (-3, -8.6), (3.6, -10)): g.cyl(x, 0, .10, z, .24, n=8, mat='dark_plastic', cap='u'); g.cyl(x, 0, .85, z, .12, n=8, mat='metal', tint='#7a7e7a', cap=''); g.cyl(x, .80, 1.0, z, .22, .06, 8, 'metal', '#8a8e8a'); g.solid(x - .13, z - .13, x + .13, z + .13, 0, 1)
    # the old water tank, on legs
    with g.at(13.2, 0, -8.2):
        [g.tube([(a * 1.25, 0, b * 1.25), (a * 1.05, 2.4, b * 1.05)], .085, 5, 'rust', None, caps=False) for a in (-1, 1) for b in (-1, 1)]; [g.tube([(a * 1.22, .3, -1.2), (a * 1.08, 2.2, 1.05)], .035, 4, 'rust', None, caps=False) for a in (-1, 1)]; [g.tube([(-1.2, .3, a * 1.22), (1.05, 2.2, a * 1.08)], .035, 4, 'rust', None, caps=False) for a in (-1, 1)]
        g.cyl(0, 2.4, 2.5, 0, 1.55, n=12, mat='wood_grey', cap='ud'); g.cyl(0, 2.5, 4.9, 0, 1.42, 1.36, 12, 'wood_grey', '#a89a88', cap=''); [g.cyl(0, y, y + .05, 0, 1.45, n=12, mat='rust', cap='ud') for y in (2.7, 3.4, 4.1, 4.7)]; g.cyl(0, 4.9, 5.9, 0, 1.6, .08, 12, 'roof_tar', '#a0a0a0', cap='d'); g.tube([(0, 2.4, 0), (0, 0, 0)], .09, 6, 'rust', None, caps=False); [g.solid(a * 1.2 - .12, b * 1.2 - .12, a * 1.2 + .12, b * 1.2 + .12, 0, 2) for a in (-1, 1) for b in (-1, 1)]; g.solid(-.12, -.12, .12, .12, 0, 2)
    # lamps on the corners
    for i, (x, z) in enumerate(((-17.2, -3), (-17.2, 11.2), (17.2, 11.2), (17.2, -11.2))):
        a = np.arctan2(-x, -z); g.box(x - .2, 0, z - .2, x + .2, .12, z + .2, 'concrete'); g.cyl(x, 0, 5.6, z, .085, .06, 7, 'metal', '#5a5e5a')
        with g.at(x, 5.6, z, a): g.box(-.75, -.04, -.04, .75, .04, .04, 'metal', '#5a5e5a'); [(g.hull4([(q - .28, -.16, .12), (q + .28, -.16, .12), (q + .28, -.16, -.12), (q - .28, -.16, -.12)], [(q - .24, .22, .26), (q + .24, .22, .26), (q + .24, .22, -.02), (q - .24, .22, -.02)], 'metal', '#4a4e4a'), g.quad((q - .23, -.13, .135), (q + .23, -.13, .135), (q + .21, .19, .262), (q - .21, .19, .262), 'lamp_glow', '#e8f0ff', sub=9)) for q in (-.45, .45)]
        g.solid(x - .12, z - .12, x + .12, z + .12); g.light('mast%d' % i, x * .9, 5, z * .9, '#a8b8d8', .8, 13, kind='always')
    # somebody meant to mend the wall: a trestle with a lamp on it
    with g.at(16.9, 0, 3.75, .3): g.box(-.75, .72, -.03, .75, .92, .03, 'plain', '#c8b8a0', sub=9); [g.box(-.75 + k * .3, .72, -.034, -.60 + k * .3, .92, .034, 'plain', '#a83a20', sub=9) for k in range(5)]; [g.tube([(q * .6, .85, 0), (q * .6, 0, w * .28)], .025, 4, 'wood_grey', None) for q in (-1, 1) for w in (-1, 1)]; g.lathe([(.05, .92), (.075, .96), (.075, 1.06), (.03, 1.12)], 8, 'lamp_glow', '#ffa030', -.5, 0); g.solid(-.75, -.2, .75, .2, 0, 1)
    g.light('trestle', 16.2, 1.2, 3.6, '#ffa030', .75, 4.5, kind='always')
    for x, z, s in ((2, -7, 3.4), (-9.5, -1.6, 2.8), (14.0, 3.0, 2.6), (-3, 5, 3.6), (10.5, -4.6, 3.0), (-14, 1, 2.4), (15.5, -1.4, 2.0)): g._flat(x, .014, z, s, s * .7, x * .7, 'wet_patch', '#c8d8e8')
    prison_grounds(g); town_far(g)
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
    K.frame(g, 3.6, 1.6, .07, .4, .5, 0, 'photo_sarah'); K.frame(g, 2.4, 1.6, 4.33, .9, .59, pi, 'art_lake'); g.pic(.075, 1.7, 1.1, .4, .3, pi / 2, 'drawing3') if False else None
    g.light('lamp', 1.3, 1.25, .8, '#ffd090', 1.2, 4.5, kind='always'); g.light('floor', 4.3, 1.6, 2.5, '#ffc880', .8, 4, kind='always'); g.light('dawn', 4.6, 1.6, 1.6, '#90a0c8', .5, 4, kind='always'); g.J['marks']['steam'] = [2.30, .86, .58]; g.J['marks']['tina'] = [1.82, 0, 1.22]
    g.spawn('view', 3.6, 2.8, pi * .8); g.zone('room', 0, 0, 5, 4.4); g.J['bounds'] = [.5, .9, 4.8, 4.2]; solids(g, [], [('x', 0, 0, 5), ('x', 4.4, 0, 5), ('z', 0, 0, 4.4), ('z', 5, 0, 4.4)], H)
