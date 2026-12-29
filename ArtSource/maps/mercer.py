"""The Mercer house, 14 Maple Court. One storey under a long roof, a garage on the side: what you see from the street is what you can walk through."""
from math import pi, sin, cos
import props as K, house as Hs
from house import O, room, openings, solids, skin, gable, upwin, corners
WALLP = '#c8bfae'
def rooms(g, H, ops):
    room(g, 0, 7, 5, 12, H, ops, 'wp_ray', 'carpet_blue'); room(g, 0, 3.5, 5, 7, H, ops, 'wp_sarah', 'carpet_pink'); room(g, 0, 0, 5, 3.5, H, ops, 'tile_bath', 'lino_green', base=None); room(g, 5, 0, 7, 12, H, ops, 'wp_hall', 'floor_wood', dado=('panel', '#c0b0a0'))
    room(g, 7, 7, 12.5, 12, H, ops, 'wp_living', 'carpet_brown'); room(g, 12.5, 7, 16, 12, H, ops, 'wp_parents', 'carpet_grey'); room(g, 7, 0, 16, 7, H, ops, 'wp_kitchen', 'lino', dado=('panel', '#c8b89c')); room(g, 16, 1, 22, 12, H, ops, 'cinder', 'concrete', 'wood_grey', base=None, ct='#908478')
    openings(g, ops)
    solids(g, ops, [('x', 12, 0, 22), ('x', 0, 0, 16), ('x', 1, 16, 22), ('z', 0, 0, 12), ('z', 22, 1, 12), ('z', 16, 0, 12), ('z', 5, 0, 12), ('z', 7, 0, 12), ('z', 12.5, 7, 12), ('x', 7, 0, 5), ('x', 3.5, 0, 5), ('x', 7, 7, 16)], H)
def mercer(g, o=None):
    o = o or {}; day = o.get('day', 1); dream = o.get('dream'); H = 2.6
    ops = [O('z', 5, 8, .9, name='owen', mat='door_white', hinge=1, swing=-1), O('z', 5, 5.5, .9, name='lily', mat='door_white', hinge=-1, swing=-1), O('z', 5, 2.6, .9, name='bath', mat='door_white', hinge=1, swing=-1), O('z', 7, 7.9, 1.2, kind='arch', y1=2.15), O('z', 7, 4, 1.2, kind='arch', y1=2.15), O('x', 12, 9, 1.0, name='front', mat='door_green', hinge=-1, swing=-1), O('x', 7, 10.8, 2.0, kind='arch', y1=2.15), O('z', 12.5, 8.2, .9, name='parents', mat='door_white', hinge=1, swing=1), O('x', 0, 13, 1.0, name='back', mat='door_red', hinge=-1, swing=1), O('z', 16, 3, .9, name='garage', mat='door_wood', hinge=1, swing=1), O('z', 22, 4, .9, name='side', mat='door_metal', hinge=-1, swing=1),
        O('x', 12, 2.5, 1.4, .9, 2.0, 'window'), O('z', 0, 5.25, 1.2, .9, 2.0, 'window'), O('z', 0, 1.75, .8, 1.4, 2.0, 'window', cross=False), O('x', 12, 11.3, 1.1, .9, 2.0, 'window'), O('x', 12, 14.2, 1.3, .9, 2.0, 'window'), O('x', 0, 9.5, 1.4, 1.05, 1.95, 'window')]
    if o.get('shell'): ops = []
    else: rooms(g, H, ops)
    # ---------- outside
    if not o.get('noskin'):
        skin(g, 'x', -.06, 16.06, 12, 1, ops, 'siding'); skin(g, 'x', -.06, 16.06, 0, -1, ops, 'siding'); skin(g, 'z', -.06, 12.06, 0, -1, ops, 'siding'); skin(g, 'x', 16.06, 22.06, 12, 1, ops, 'siding'); skin(g, 'z', .94, 12.06, 22, 1, ops, 'siding'); skin(g, 'x', 16.06, 22.06, 1, -1, ops, 'siding'); skin(g, 'z', 0, 1, 16, 1, ops, 'siding')
        # the eaves sit on a band just above the ceilings
        E = 2.78; [skin(g, ax, a, b, l, s, [], 'siding', 2.6, E, base=None) for ax, a, b, l, s in (('x', -.06, 16.06, 12, 1), ('x', -.06, 16.06, 0, -1), ('z', -.06, 12.06, 0, -1), ('z', -.06, 12.06, 16, 1), ('x', 16.06, 22.06, 12, 1), ('z', .94, 12.06, 22, 1), ('x', 16.06, 22.06, 1, -1))]
        for z, s in ((12.06, 1), (-.06, -1)): lo, hi = min(z, z + s * .04), max(z, z + s * .04); g.box(-.1, 2.56, lo, 16.1, E, hi, 'wood_white', '#a8a294')
        corners(g, [(0, 12), (16, 12), (0, 0), (16, 0)], 0, E); corners(g, [(22, 12), (22, 1)], 0, E)
        gable(g, 0, 0, 16, 12, E, 2.75, 'x', .45); gable(g, 16.0, 1, 22.0, 12, E - .04, 1.35, 'z', .3, ends=False); [g.poly([(16 if q > 0 else 22.06, E - .04, z), (22.06 if q > 0 else 16, E - .04, z), (19, E + 1.31, z)], [(0, 0), (3.5, 0), (1.75, .8)], 'siding') for z, q in ((12.06, 1), (.94, -1))]
        # louvres in the gable ends
        for x, r in ((-.06, -pi / 2), (16.06, pi / 2)):
            with g.at(x, 4.35, 6, r): g.box(-.42, -.40, 0, .42, .40, .03, 'wood_white', '#a8a294', skip='n'); g.quad((-.34, -.32, .034), (.34, -.32, .034), (.34, .32, .034), (-.34, .32, .034), 'corrugated', '#5a5c54', sub=9)
        with g.at(5, E, 5): g.box(-.4, 1.6, -.35, .4, 3.7, .35, 'brick'); g.box(-.48, 3.7, -.43, .48, 3.85, .43, 'concrete'); g.cyl(0, 3.85, 4.1, 0, .13, n=7, mat='rust')
        # gutters along the eaves, and the pipe down
        for z, s in ((12.52, 1), (-.52, -1)): g.box(-.42, 2.50, min(z, z + s * .1), 16.42, 2.60, max(z, z + s * .1), 'wood_white', '#9a9688')
        # the porch
        g.box(7.3, 0, 12.06, 10.7, .16, 14.0, 'wood_grey', '#9a9080'); g.box(8.2, 0, 14.0, 9.8, .08, 14.35, 'concrete'); 
        for x in (7.45, 10.55):
            for z in (13.85, 12.2): g.box(x - .07, .16, z - .07, x + .07, 2.45, z + .07, 'wood_white', '#b0ac9c', solid=z > 13); g.box(x - .11, .16, z - .11, x + .11, .30, z + .11, 'wood_white', '#b0ac9c'); g.box(x - .11, 2.33, z - .11, x + .11, 2.45, z + .11, 'wood_white', '#b0ac9c')
            for i in range(8): zz = 12.42 + i * .18; g.box(x - .02, .22, zz - .02, x + .02, .95, zz + .02, 'wood_white', '#b0ac9c', skip='ud')
            g.box(x - .04, .92, 12.2, x + .04, .99, 13.85, 'wood_white', '#b0ac9c'); g.solid(x - .08, 12.1, x + .08, 13.95, 0, 1)
        g.box(7.25, 2.45, 12.06, 10.75, 2.62, 14.05, 'wood_white', '#a8a294'); gable(g, 7.3, 10.3, 10.7, 14.0, 2.72, .72, 'z', .2, ends=False); g.box(7.25, 2.62, 13.9, 10.75, 2.74, 14.05, 'wood_white', '#a8a294'); g.poly([(7.2, 2.72, 14.02), (10.8, 2.72, 14.02), (9, 3.46, 14.02)], [(0, 0), (2.1, 0), (1.05, .44)], 'siding')
        with g.at(9, 2.45, 13): K.ceilinglamp(g, 0)
        g.pic(8.2, 1.62, 12.075, .26, .16, 0, 'plain', '#2a2a26'); g.text(8.2, 1.62, 12.08, .20, '14', 0, '#d8c890'); g.quad((8.55, .172, 13.0), (9.45, .172, 13.0), (9.45, .172, 12.45), (8.55, .172, 12.45), 'carpet_brown', '#8a8070')
        with g.at(10.1, .16, 12.6): pumpkin(g, .17, lit=True)
        with g.at(7.85, .16, 13.4): pumpkin(g, .13)
        # garage door
        for i in range(4): g.box(16.55, .04 + i * .55, 12.06, 21.45, .56 + i * .55, 12.10, 'wood_white', '#a8a698', skip='n')
        g.box(16.45, 0, 12.06, 16.55, 2.3, 12.13, 'wood_white', '#8a8678'); g.box(21.45, 0, 12.06, 21.55, 2.3, 12.13, 'wood_white', '#8a8678'); g.box(16.45, 2.24, 12.06, 21.55, 2.36, 12.13, 'wood_white', '#8a8678')
        g.box(12, 0, -1.6, 14.5, .12, -.06, 'concrete'); g.tube([(16.2, 2.52, 12.56), (16.2, 2.38, 12.2), (16.2, .3, 12.14), (16.2, .1, 12.4)], .045, 5, 'metal', '#8a887c')
        with g.at(5.9, 0, 12.1): g.box(-.35, .25, 0, .35, .95, .25, 'metal', '#74766e')
        for x, w in ((2.5, 3.2), (13.6, 3.0)):
            with g.at(x, 0, 12.75): K.bush(g, w, .85, .8, '#b0b0b0')
        with g.at(4.82, 0, 12.7): K.bush(g, .95, 1.25, .8, '#909890')
    if o.get('shell'):
        g.solid(0, 0, 22, 12, 0, 4)
        with g.part('win_copy%d' % o['shell'], 0, 0, 0, kind='housewin', house='copy'): [g.pic(x, 1.45, 12.10, w, 1.1, 0, 'win_curtain') for x, w in ((2.5, 1.4), (11.3, 1.1), (14.2, 1.3))]
        g.quad((8.5, .16, 12.09), (9.5, .16, 12.09), (9.5, 2.1, 12.09), (8.5, 2.1, 12.09), 'door_green', fit=True, sub=1.2)
        with g.at(9, .16, 12.09): g.knob(.42, .97, 0, 1)
        return
    # ---------- Ray's room
    with g.at(.68, 0, 10.72, pi): K.bed(g, 1.08, 2.2, 'blanket', '#6a7488', messy=True)
    with g.at(1.47, 0, 11.68, pi): K.drawers(g, .44, .42, .55, 2)
    with g.at(1.47, .55, 11.66, pi):
        g.box(-.16, 0, -.07, .16, .11, .07, 'panel')
        with g.part('clock', 0, .055, .073, kind='clock'): g.quad((-.14, -.045, 0), (.14, -.045, 0), (.14, .045, 0), (-.14, .045, 0), 'clockface', fit=True, sub=9)
    with g.at(4.2, 0, 11.55, pi):
        K.table(g, 1.42, .66, .76, 'wood', t=.05); 
        with g.at(.42, 0, .02): K.drawers(g, .42, .56, .70, 3, mat='wood', front='drawer', solid=False)
        g.box(.36, .76, -.10, .62, .765, .10, 'plain', '#b8b49c'); g.quad((-.30, .763, .12), (.02, .763, .16), (.05, .763, -.06), (-.27, .763, -.10), 'newspaper', fit=True); g.pic(.48, .87, -.16, .19, .22, 0, 'photo_lake', rx=-.2); g.box(.38, .76, -.19, .58, .775, -.13, 'wood_dark')
        with g.at(-.50, .76, -.15): K.tablelamp(g, 0, '#7a8a70', '#3a4038')
        with g.at(-.12, .76, -.17, .3): camera(g)
        K._shelffill(g, .32, .76, .22, .1, 'books') if False else [g.box(.02 + i * .04, .76, -.28, .055 + i * .04, .96 - (i % 3) * .02, -.12, 'cloth', c) for i, c in enumerate(('#7a2c24', '#2c4a5c', '#8a7434', '#3c4c34', '#5a3c54'))]
    with g.at(4.05, 0, 10.80, 2.7): K.chair(g, 'wood_dark')
    with g.at(.40, 0, 8.25, pi / 2):
        K.drawers(g, 1.3, .52, .82, 3, 2)
        with g.at(.05, .82, 0): K.tv(g, 'owen', .52, console=False)
        g.box(-.55, .82, -.12, -.38, .84, .10, 'plain', '#8a2a20'); g.cyl(-.46, .84, .95, -.02, .035, n=7, mat='plain', tint='#a83a2a')
    g.pic(.075, 1.62, 10.25, .72, .98, pi / 2, 'poster_moon'); g.pic(.075, 1.72, 9.25, .52, .70, pi / 2, 'poster_band', rx=0); g.pic(4.925, 1.55, 9.6, .46, .38, -pi / 2, 'photo_dog'); g.pic(4.925, 1.52, 10.6, .45, .55, -pi / 2, 'poster_missing') if day >= 5 else None
    closet(g, 2.6, 7.07, 1.2, 'wood_white'); K.curtains.__call__ if False else None
    with g.at(2.5, .84, 11.93, pi): K.curtains(g, 1.4, 1.26, tint='#4a5468', gap=.62)
    with g.at(2.6, 0, 9.3): K.rug(g, 1.9, 1.7, 'carpet_grey', '#8a7a9a')
    for x, z, a, c in ((3.5, 8.6, .4, '#6a3a30'), (1.9, 9.0, 1.2, '#4a5a6a'), (3.1, 10.2, 2.2, '#8a8474')): clothes(g, x, z, a, c)
    for i in range(9): g.box(1.0 + (i * 1.7 % 3.4), 2.592, 7.8 + (i * 2.3 % 3.6), 1.06 + (i * 1.7 % 3.4), 2.594, 7.86 + (i * 2.3 % 3.6), 'lamp_glow', '#3a4a30', skip='uwnse')
    with g.at(2.5, 0, 9.5): K.ceilinglamp(g, H)
    with g.part('sill_leaf', 2.0, .925, 11.93, .5): g._flat(0, .004, 0, .14, .14, .4, 'leaf')
    A = g.anchor; [A(*q) for q in (('owen_bed', .9, 10.4, .6, 1.5), ('owen_window', 2.5, 11.8, 1.4, 1.6), ('owen_desk', 4.3, 11.4, .8), ('owen_photo', 3.72, 11.6, .9, 1.3), ('owen_tv', .45, 8.2, 1.05, 1.6), ('owen_radio', 1.47, 11.6, .62, 1.3), ('owen_closet', 2.6, 7.2, 1.1), ('sill_leaf', 2.0, 11.9, .93))]
    # ---------- Sarah's room
    with g.at(.62, 0, 4.60, 0): K.bed(g, .98, 1.9, 'quilt', '#d0a0a8', wood='wood_white', tint='#b8aca0', hb=.80)
    with g.at(.45, .53, 4.3, .5): plush(g, '#8a6a4a')
    with g.at(.50, 0, 6.55, pi / 2):
        g.box(-.35, .05, -.26, .35, .46, .26, 'wood_white', '#b89c5c', solid=True); g.box(-.37, .46, -.28, .37, .52, .28, 'wood_white', '#c8ac6c'); g.box(-.35, .16, .26, .35, .26, .268, 'plain', '#a84a5a'); g.box(-.05, .38, .26, .05, .48, .29, 'metal', '#b8a060')
    with g.at(4.68, 0, 4.45, -pi / 2): K.drawers(g, .8, .42, .74, 3, 1, 'wood_white', '#b8a8a0'); g.box(-.24, .74, -.1, .24, 1.20, -.08, 'plain', '#b8a8b0'); [g.box(-.2 + i * .13, .74, .02, -.12 + i * .13, .90, .08, 'cloth', c) for i, c in enumerate(('#b85a6a', '#5a8aa8', '#c8a848', '#7aa06a'))]
    with g.at(2.7, 0, 5.5): K.rug(g, 2.1, 2.0, 'carpet_red', '#c87a90')
    for i, (x, z) in enumerate(((2.4, 5.1), (2.9, 5.35), (2.6, 5.8))):
        with g.part('cup%d' % i, x, .016, z, i * 1.3): K.cup(g, 0, 0, 0, '#c8c8d8'); g.tube([(.035, .07, 0), (.062, .055, 0), (.035, .025, 0)], .006, 4, 'plain', '#c8c8d8', caps=False)
    with g.at(2.62, .016, 5.42): g.lathe([(.04, 0), (.075, .05), (.06, .10), (.02, .12), (.001, .14)], 8, 'plain', '#c8c8d8')
    for (x, z, a), p in zip(((3.35, 5.9, -2.4), (2.05, 6.15, 2.6)), ('#7a5a3a', '#9a8a9a')):
        with g.at(x, 0, z, a): plush(g, p, 1.2)
    for i, (y, z) in enumerate(((1.45, 6.2), (1.72, 6.62), (1.32, 6.7))): g.pic(.075, y, z, .30, .24, pi / 2, 'drawing%d' % i)
    dollhouse(g, 3.0, 3.86); g.pic(1.4, 1.6, 3.575, .5, .4, 0, 'drawing0'); g.pic(5.075, 1.30, 6.45, .30, .24, pi / 2, 'drawing0'); 
    with g.at(.07, .84, 5.25, pi / 2): K.curtains(g, 1.2, 1.26, tint='#b88a94', gap=.6)
    with g.at(2.5, 0, 5.2): K.ceilinglamp(g, H)
    A('lily_door', 5.11, 6.4, 1.3, 1.3); A('sarah_bed', .8, 4.6, .6)
    # ---------- bathroom
    with g.at(.52, 0, 1.02): K.tub(g)
    g.tube([(.94, 2.0, .1), (.94, 2.0, 1.9)], .012, 5, 'metal'); 
    with g.at(.94, .35, .42, pi / 2): curtainsheet(g, .62, 1.63, '#7a9a9c')
    with g.at(2.35, 0, .34): K.cabinet(g, .74, .44, .85, 2, 'cabinet', '#c8c8c0', 'counter', '#b0b0a4', drawer=False); g.cyl(0, .853, .858, .02, .17, n=10, mat='plain', tint='#8a9090'); g.tube([(0, .85, -.16), (0, 1.0, -.16), (0, .98, -.04)], .014, 5, 'metal')
    g.box(2.0, 1.12, .06, 2.7, 1.88, .12, 'metal', '#a0a098'); 
    with g.part('bath_mirror', 2.35, 1.5, .124): g.quad((-.32, -.35, 0), (.32, -.35, 0), (.32, .35, 0), (-.32, .35, 0), 'mirror', fit=True, sub=9)
    g.box(2.05, 1.95, .06, 2.65, 2.05, .14, 'lamp_glow', '#c8c0a0')
    with g.at(3.62, 0, .40): K.toilet(g)
    g.box(4.3, 1.1, .06, 4.34, 1.14, .14, 'metal'); g.box(4.1, .62, .07, 4.5, 1.12, .11, 'cloth', '#8aa0a0'); g.quad((1.05, .014, 1.6), (1.7, .014, 1.6), (1.7, .014, .8), (1.05, .014, .8), 'carpet_blue', '#8ab0b0'); hamper(g, 4.55, 1.35)
    A('bath_mirror', 2.35, .3, 1.5)
    # ---------- hall
    for z, w, h, p in ((6.55, .46, .38, 'photo_kids'), (2.55, .34, .43, 'photo_school'), (10.2, .46, .38, 'photo_family'), (11.0, .34, .43, 'art_flowers')): K.frame(g, 6.935, 1.55, z, w, h, -pi / 2, p)
    K.frame(g, 5.065, 1.55, 10.6, .64, .50, pi / 2, 'art_barn'); 
    with g.at(5.28, 0, 10.6, pi / 2): K.table(g, .8, .3, .72, 'wood_dark', t=.04); K.tablelamp(g, .72, '#c8a878', '#5a4a3a')
    with g.at(6, 0, 6.0): g.quad((-.45, .010, 5.4), (.45, .010, 5.4), (.45, .010, -5.2), (-.45, .010, -5.2), 'carpet_red', '#a09080')
    with g.at(6, 0, 6): K.ceilinglamp(g, H)
    K.frame(g, 6, 1.55, .07, .70, .90, 0, 'art_birches'); g.box(5.6, 1.6, 11.88, 6.4, 1.66, 11.93, 'wood_dark'); [coat(g, 5.75 + i * .25, 11.84, c) for i, c in enumerate(('#4a3a2a', '#6a2a24', '#3a4a5a'))]; g.light('hall', 6, 2.3, 6, '#ffe0b0', .75, 7, (5, 0, 0, 7, 2.7, 12))
    # ---------- kitchen
    with g.at(8.75, 0, .37): K.cabinet(g, 3.28, .62, .94, 6)
    with g.at(11.82, 0, .37): K.cabinet(g, 1.18, .62, .94, 2)
    with g.at(10.80, 0, .39): K.stove(g)
    with g.at(9.5, 0, .38): K.sinkunit(g, .941)
    for x, w, n in ((7.95, 1.7, 3), (11.35, 2.1, 4)):
        with g.at(x, 0, .25): K.cabinet(g, w, .36, .74, n, drawer=False, y0=1.58, top='wood', solid=False)
    with g.at(14.4, 0, .46): K.fridge(g); [g.box(x - .02, y - .02, .382, x + .02, y + .02, .40, 'plain', c) for x, y, c in ((.22, 1.62, '#c04028'), (-.14, 1.0, '#3a5a98'), (.18, .8, '#c8a030'))]; g.pic(.0, 1.38, .392, .22, .26, 0, 'groceries'); g.pic(-.22, 1.52, .391, .20, .16, 0, 'drawing1')
    with g.at(7.75, 0, .38): K.toaster(g, .94)
    g.box(8.24, .94, .22, 8.42, 1.24, .30, 'fridge' if False else 'plain', '#b8482c'); K.cup(g, 8.95, .94, .3, '#8a6a4a'); K.cup(g, 9.06, .94, .42, '#5a7a7a'); [g.lathe([(.05, .94), (.055, 1.08 + i * .03), (.03, 1.11 + i * .03), (.001, 1.13 + i * .03)], 8, 'plain', c, 12.0 + i * .13, .25) for i, c in enumerate(('#8a4a34', '#a06a44', '#7a5a3c'))]
    with g.at(12, 0, 4.25): K.table(g, 2.0, 1.5, .75, 'wood', cloth='#8a4438')
    for x, z, a in ((11.5, 3.05, 0), (12.5, 3.05, 0), (11.5, 5.45, pi), (12.5, 5.45, pi)) + (((13.45, 4.25, -pi / 2),) if dream == 'kitchen' else ()):
        with g.at(x, 0, z, a): K.chair(g, 'wood', seat='#6a7048')
    for x, z in ((11.5, 3.82), (12.5, 3.82), (11.5, 4.70), (12.5, 4.70)): K.plate(g, x, .76, z, .12, ((0, 0, .06, '#a8782c'), (.05, .04, .03, '#7a3a20')) if day < 5 and dream is None else None); g.box(x + .15, .76, z - .06, x + .165, .764, z + .07, 'metal')
    K.cup(g, 12.05, .758, 4.2, '#8a9aa0', .05, .10); g.lathe([(.05, .76), (.06, .88), (.035, .95), (.04, .97)], 8, 'plain', '#c8c0a8', 12.2, 4.35)
    g.pic(15.92, 1.55, 5.0, .42, .60, -pi / 2, 'calendar'); g.cyl if False else None
    with g.at(15.93, 2.0, 1.9, -pi / 2):
        g.box(-.17, -.17, 0, .17, .17, .03, 'wood_dark')
        g.pic(0, 0, .035, .3, .3, 0, 'clock')
    with g.at(15.55, 0, 5.9, -pi / 2): K.cabinet(g, 1.3, .5, .92, 2, 'cabinet', '#a08a6a', 'wood'); K.bookshelf(g, 1.2, .8, .26, 2) if False else None
    [K.plate(g, 15.7, .93 + i * .02, 5.6, .13) for i in range(3)]; K.frame(g, 15.93, 1.55, 6.1, .44, .55, -pi / 2, 'art_fruit')
    with g.at(9.5, 1.0, .07): K.curtains(g, 1.4, 1.05, tint='#a08a4a', gap=.7)
    with g.at(12, 0, 4.25): pendant(g, H, 1.75)
    with g.at(9.0, 0, 3.4): K.ceilinglamp(g, H)
    broom(g, 15.45, .24); g.quad((12.5, .012, 1.2), (13.5, .012, 1.2), (13.5, .012, .5), (12.5, .012, .5), 'carpet_brown', '#7a7060')
    with g.at(7.35, 0, 6.3, pi / 2): K.bin_(g)
    [A(*q) for q in (('fridge', 14.4, .86, 1.3, 1.5), ('counter', 8.3, .5, 1.0), ('sink', 9.5, .4, 1.0), ('stove', 10.8, .4, 1.0, 1.3), ('table', 12, 4.25, .8, 1.9), ('bulbdrawer', 11.9, .5, .85), ('calendar', 15.9, 5, 1.55), ('broom', 15.45, .35, .8))]
    # ---------- living room
    with g.at(7.62, 0, 10.5, pi / 2): K.couch(g, 2.3, tint='#a89c80', cushions=3); g.quad((-.5, .885, -.24), (.3, .885, -.24), (.3, .885, -.44), (-.5, .885, -.44), 'quilt', '#c89a70'); g.quad((-.5, .50, -.13), (.3, .50, -.13), (.3, .89, -.235), (-.5, .89, -.235), 'quilt', '#c89a70')
    with g.at(9.9, 0, 10.5, pi / 2): K.table(g, 1.1, .6, .40, 'wood_dark', t=.06, shelf=True); g.quad((-.35, .405, .15), (-.05, .405, .18), (-.02, .405, -.12), (-.32, .405, -.15), 'magazine', fit=True); K.cup(g, .3, .40, .05, '#8a5a3a'); g.cyl(.12, .40, .425, -.1, .07, .08, 8, 'plain', '#5a4a34'); g.box(-.4, .17, -.15, -.05, .21, .15, 'newspaper')
    with g.at(12.12, 0, 10.3, -pi / 2): K.tv(g, 'living', .74)
    with g.at(12.05, 0, 7.42, -pi / 2): K.table(g, .60, .56, .72, 'wood_dark', t=.05, shelf=True); g.at
    with g.at(12.02, .72, 7.40, -pi / 2): K.phone(g, 0); g.box(.14, 0, -.12, .27, .055, .10, 'dark_plastic')
    with g.part('machine_light', 11.90, .782, 7.60): g.cbox(0, 0, 0, .02, .012, .02, 'lamp_glow', '#ff3020')
    with g.at(7.45, 0, 11.68): K.floorlamp(g)
    with g.at(9.9, 0, 9.9): K.rug(g, 2.7, 2.9, 'carpet_red', '#b0a090')
    with g.at(8.0, 0, 7.24): K.bookshelf(g, 1.0, 1.5, .3, 4) if False else None
    with g.at(12.28, 0, 11.70, pi): None
    K.frame(g, 7.07, 1.62, 10.5, 1.0, .66, pi / 2, 'art_lake'); [K.frame(g, 12.43, 1.62 - .1 * (i % 2), 9.0 + i * .36, .25, .31, -pi / 2, ('photo_sarah', 'photo_lake')[i]) for i in range(2)]; 
    with g.at(11.3, .84, 11.93, pi): K.curtains(g, 1.1, 1.26, tint='#7a5a3a', gap=.55)
    with g.at(9.8, 0, 9.5): K.ceilinglamp(g, H)
    with g.at(10.55, 0, 11.62, pi): K.chair(g, 'wood_dark', seat='#7a4a34') if False else None
    with g.at(8.68, 0, 11.65): umbrella(g)
    shoes(g, 9.85, 11.62); shoes(g, 10.12, 11.60, '#5a3a24')
    [A(*q) for q in (('phone', 11.98, 7.4, .8, 1.5), ('tv_living', 12.0, 10.3, .85, 2.6), ('couch', 7.8, 10.5, .6, 1.3), ('umbrella', 8.7, 11.6, .5))]
    # ---------- parents
    with g.at(14.15, 0, 10.72, pi): K.bed(g, 2.0, 2.24, 'quilt', '#9a8a98', pillows=2)
    with g.at(15.60, 0, 8.0, -pi / 2): K.drawers(g, 1.5, .5, .98, 4, 2, front='drawer'); g.box(-.55, .98, -.12, -.3, 1.08, .06, 'wood_red'); g.box(.2, .98, -.19, .8 - .15, 1.5, -.17, 'mirror', fit='s'); g.pic(-.05, 1.09, .0, .16, .2, 0, 'photo_sarah', rx=-.15); [g.lathe([(.025, .98), (.03, 1.04), (.012, 1.07), (.015, 1.10)], 6, 'plain', c, .3 + i * .1, .1) for i, c in enumerate(('#8a6a7a', '#a8906a'))]
    for x in (12.82, 15.55):
        with g.at(x, 0, 11.65, pi): K.drawers(g, .42, .42, .52, 2); K.tablelamp(g, .52)
    with g.at(14.15, .84, 11.93, pi): K.curtains(g, 1.3, 1.26, tint='#7a6a74', gap=.6)
    with g.at(14.2, 0, 9.3): K.ceilinglamp(g, H); K.rug(g, 2.2, .9, 'carpet_brown') if False else None
    K.frame(g, 14.2, 1.7, 7.07, .5, .62, 0, 'photo_wedding'); g.box(13.0, 1.0, 7.07, 13.3, 1.5, 7.10, 'plain', '#5a3a24'); suitcase(g, 12.85, 7.38); A('parents_door', 12.45, 8.2, 1.2); A('parents_bed', 14.1, 10.6, .6, 1.8)
    # ---------- garage
    with g.at(18.3, 0, 6.8, 0): K.car(g, '#4a5a64')
    g.box(21.88, 1.0, 1.55, 21.94, 2.0, 3.40, 'pegboard'); 
    with g.at(21.87, 1.5, 2.48, -pi / 2): tools(g, hammer=day < 2)
    with g.at(21.35, 0, 6.0, -pi / 2): K.table(g, 2.0, 1.1, .88, 'wood_grey', t=.09, shelf=True); [g.cyl(-.7 + i * .3, .17, .40, .1, .10, n=8, mat='metal', tint=c) for i, c in enumerate(('#a8a498', '#4a6a7a', '#8a3a2a'))]; g.box(-.9, .88, .3, -.7, 1.0, .5, 'metal', '#4a5058'); g.box(.2, .88, -.2, .7, .98, .1, 'metal', '#8a2c20'); K.cup(g, .85, .88, .1, '#a8a090')
    with g.at(19.0, 0, 3.0): K.ceilinglamp(g, H, 'bulb')
    ladder(g, 19.45, 3.35); [box3(g, *b) for b in ((16.45, 11.4, .6, .45, .5), (16.45, 11.4, .5, .4, .45, .45), (17.2, 11.5, .55, .5, .45), (21.4, 11.4, .7, .5, .6), (21.5, 10.5, .5, .6, .5), (21.45, 11.4, .5, .35, .5, .5))]; 
    with g.at(21.55, 0, 8.6, -pi / 2): K.bookshelf(g, 1.4, 1.7, .4, 4, 'wood_grey', None); [g.cbox(-.5 + (i % 4) * .33, .085 + (i // 4) * .4, .02, .24, .2, .22, 'cloth', c) for i, c in enumerate(('#6a5a44', '#7a3a2a', '#4a5a4a', '#8a7a5a', '#5a5a5e', '#8a6a3a', '#3a4a5a', '#6a4a3a'))]
    with g.at(21.2, 0, 5.8 - .9): None
    sack(g, 20.55, 1.45, '#8a5a34'); bike(g, 16.5, 9.2); g.quad((17.4, .008, 9.4), (19.2, .008, 9.4), (19.2, .008, 7.6), (17.4, .008, 7.6), 'blob', '#101010', fit=True)
    A('garage_light', 19.2, 3.3, 2.0, 1.7); A('pegboard', 21.85, 2.5, 1.5, 1.8); A("dogfood", 20.55, 1.45, 1.1); 
    # ---------- lights, zones, spawns
    L = [('kitchen', 9.0, 2.35, 3.4, '#ffe4b8', 1.0, 6.5, (7, 0, 0, 16, 2.7, 7)), ('table', 12, 1.70, 4.25, '#ffd898', 1.1, 4.6, (7, 0, 0, 16, 2.7, 7)), ('living', 9.8, 2.35, 9.5, '#ffc880', .85, 6.0, (7, 0, 7, 12.5, 2.7, 12)), ('owen', 2.5, 2.35, 9.5, '#ffd090', .85, 5.5, (0, 0, 7, 5, 2.7, 12)), ('lily', 2.5, 2.35, 5.2, '#ffd0c0', .8, 5, (0, 0, 3.5, 5, 2.7, 7)), ('bath', 2.35, 2.0, .4, '#f0f0d0', .8, 4.5, (0, 0, 0, 5, 2.7, 3.5)), ('parents', 14.2, 2.35, 9.3, '#ffd090', .75, 5, (12.5, 0, 7, 16, 2.7, 12))]
    for n, x, y, z, c, i, r, b in L: g.light('house_' + n, x, y, z, c, i, r, b, kind='house')
    g.J['lights'][:] = [dict(l, name='house_hall', kind='house') if l['name'] == 'hall' else l for l in g.J['lights']]
    g.light('garage', 19, 2.25, 3, '#fff0c0', 1.2, 8, (16, 0, 1, 22, 2.7, 12), on=False, kind='garage'); g.light('porch', 9, 2.3, 13, '#ffd898', .9, 6, (6, 0, 12, 12, 3, 20), kind='night')
    for n, b in dict(owen=(0, 7, 5, 12), lily=(0, 3.5, 5, 7), bath=(0, 0, 5, 3.5), hall=(5, 0, 7, 12), living=(7, 7, 12.5, 12), parents=(12.5, 7, 16, 12), kitchen=(7, 0, 16, 7), garage=(16, 1, 22, 12), house=(0, 0, 22, 12)).items(): g.zone(n, *b)
    for n, x, z, a in (('owen_bed', 1.7, 10.4, -pi / 2), ('owen_door', 4.3, 8, -pi / 2), ('kitchen_d3', 8, 4, -pi / 2), ('lily_room', 3.2, 5.0, pi / 2)): g.spawn(n, x, z, a)
def pumpkin(g, r, lit=False):
    n = 8
    for i in range(n): a = 2 * pi * i / n; g.sph(cos(a) * r * .55, r * .78, sin(a) * r * .55, r * .62, 'plain', '#a85a1c', 6, 4, (1, 1.25, 1))
    g.tube([(0, r * 1.4, 0), (.02, r * 1.85, .01)], r * .13, 4, 'wood', '#6a7a3a')
    if lit: [g.poly([(a - .035, y, r * 1.14), (a + .035, y, r * 1.14), (a, y + .06, r * 1.08)], [(0, 0), (1, 0), (.5, 1)], 'lamp_glow', '#ffb040') for a, y in ((-.065, r), (.065, r))]; g.quad((-.08, r * .55, r * 1.12), (.08, r * .55, r * 1.12), (.06, r * .75, r * 1.16), (-.06, r * .75, r * 1.16), 'lamp_glow', '#ffa030', fit=True)
def camera(g, k=1):
    g.box(-.07 * k, 0, -.025 * k, .07 * k, .085 * k, .025 * k, 'dark_plastic'); g.box(-.03 * k, .085 * k, -.02 * k, .03 * k, .105 * k, .02 * k, 'metal', '#90908a')
    with g.at(0, .042 * k, .025 * k, 0, pi / 2): g.cyl(0, 0, .045 * k, 0, .032 * k, .029 * k, 9, 'dark_plastic', cap=''); g.cyl(0, .040 * k, .042 * k, 0, .026 * k, n=9, mat='mirror', cap='u')
def closet(g, x, z, w, mat, h=2.0):
    g.box(x - w / 2 - .08, 0, z, x - w / 2, h + .08, z + .04, 'wood_white', '#a8a294'); g.box(x + w / 2, 0, z, x + w / 2 + .08, h + .08, z + .04, 'wood_white', '#a8a294'); g.box(x - w / 2, h, z, x + w / 2, h + .08, z + .04, 'wood_white', '#a8a294')
    for i in range(2): a = x - w / 2 + i * w / 2; g.box(a + .01, .02, z, a + w / 2 - .01, h - .01, z + .028, 'corrugated', '#b8b0a0', skip='n'); g.box(a + .01, .95, z + .028, a + w / 2 - .01, 1.05, z + .04, mat, '#b8b0a0')
def clothes(g, x, z, a, c):
    with g.at(x, 0, z, a): g.hull4([(-.24, .013, .20), (.20, .013, .24), (.26, .013, -.18), (-.18, .013, -.22)], [(-.08, .06, .08), (.08, .075, .05), (.10, .05, -.06), (-.06, .07, -.10)], 'cloth', c)
def plush(g, c, k=1, torn=False):
    """a stuffed bear, sitting"""
    s = .16 * k; g.sph(0, s * .72, 0, s * .62, 'carpet_brown', c, 7, 5, (1, 1.1, .9)); g.sph(0, s * 1.65, .01, s * .50, 'carpet_brown', c, 7, 5); g.sph(0, s * 1.55, s * .45, s * .2, 'carpet_brown', '#b89a78', 6, 4)
    for q in (-1, 1): g.sph(q * s * .38, s * 2.05, 0, s * .18, 'carpet_brown', c, 5, 4); g.sph(q * s * .62, s * .95, s * .18, s * .24, 'carpet_brown', c, 5, 4, (1, 1.5, 1)); g.sph(q * s * .42, s * .22, s * .62, s * .26, 'carpet_brown', c, 5, 4, (1, 1, 1.6)); g.sph(q * s * .18, s * 1.75, s * .44, s * .055, 'dark_plastic', None, 4, 3)
def dollhouse(g, x, z):
    with g.at(x, 0, z): K.table(g, .8, .45, .34, 'wood_white', '#b8a898', t=.04, solid=False); g.box(-.3, .34, -.16, .3, .72, .12, 'siding', '#c8a8b0'); g.hull4([(-.34, .72, .16), (.34, .72, .16), (.34, .72, -.20), (-.34, .72, -.20)], [(-.34, .94, -.01), (.34, .94, -.01), (.34, .94, -.03), (-.34, .94, -.03)], 'shingle', '#a86a70'); [g.pic(a, b, .125, .12, .13, 0, 'win_lit' if (a > 0 and b > .6) else 'win_dark') for a in (-.16, .16) for b in (.47, .63)]; g.solid(-.4, -.22, .4, .22, 0, .9)
def curtainsheet(g, w, h, c):
    n = 7
    for i in range(n): a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; za, zb = .04 * (i % 2), .04 * ((i + 1) % 2); q = [(a, 0, za), (b, 0, zb), (b, h, zb), (a, h, za)]; g.quad(*q, 'curtain', c); g.quad(q[1], q[0], q[3], q[2], 'curtain', c)
def hamper(g, x, z): g.cyl(x, 0, .55, z, .20, .24, 9, 'corkboard', '#a08a64'); clothes(g, x, z, .4, '#8a8a84') if False else g.sph(x, .55, z, .2, 'cloth', '#8a8478', 7, 4, (1, .4, 1)); g.solid(x - .2, z - .2, x + .2, z + .2, 0, .6)
def coat(g, x, z, c): g.hull4([(x - .10, .85, z + .02), (x + .10, .85, z + .02), (x + .10, .85, z - .10), (x - .10, .85, z - .10)], [(x - .06, 1.6, z + .02), (x + .06, 1.6, z + .02), (x + .06, 1.6, z - .05), (x - .06, 1.6, z - .05)], 'cloth', c, base=True)
def pendant(g, H, y): g.cyl(0, y + .1, H, 0, .006, n=4, mat='dark_plastic', cap=''); g.cyl(0, y - .06, y + .10, 0, .24, .05, 10, 'plain', '#7a4a2a', cap=''); g.cyl(0, y - .055, y - .05, 0, .22, n=10, mat='lamp_glow', cap='d')
def broom(g, x, z): g.tube([(x, .22, z + .12), (x - .06, 1.45, z - .10)], .013, 5, 'wood'); g.hull4([(x - .13, .0, z + .20), (x + .13, .0, z + .20), (x + .13, .0, z + .08), (x - .13, .0, z + .08)], [(x - .06, .28, z + .15), (x + .06, .28, z + .15), (x + .06, .28, z + .09), (x - .06, .28, z + .09)], 'corkboard', '#b89a54')
def umbrella(g): g.cyl(0, 0, .42, 0, .10, .12, 9, 'metal', '#5a5a50'); g.tube([(0, .1, 0), (.02, .72, .03)], [.045, .02], 6, 'cloth', '#2c3440'); g.tube([(.02, .72, .03), (.03, .86, .04), (.07, .90, .04), (.10, .86, .04)], .011, 4, 'wood')
def shoes(g, x, z, c='#2a2622'): [g.bevel(x + i * .11 - .045, 0, z - .13, x + i * .11 + .045, .08, z + .13, .02, 'cloth', c) for i in (0, 1)]
def suitcase(g, x, z): g.box(x - .3, 0, z - .1, x + .3, .42, z + .1, 'cloth', '#5a3a26'); g.tube([(x - .08, .42, z), (x - .06, .47, z), (x + .06, .47, z), (x + .08, .42, z)], .01, 4, 'dark_plastic')
def tools(g, hammer=True):
    g.box(-.7, -.25, 0, -.66, .15, .03, 'metal'); g.box(-.74, .12, 0, -.62, .22, .03, 'metal'); g.box(-.45, -.28, 0, -.40, .0, .03, 'wood_red'); g.box(-.44, .0, .005, -.41, .28, .02, 'metal'); g.poly([(.0, .22, .01), (.0, -.05, .01), (.42, .16, .01), (.42, .22, .01)], [(0, 1), (0, 0), (1, .8), (1, 1)], 'metal'); g.box(.42, .06, 0, .54, .24, .03, 'wood'); g.box(-.2, -.3, 0, -.16, .2, .02, 'metal', '#5a5a5a')
    if hammer: g.box(.64, -.25, 0, .68, .12, .03, 'wood'); g.box(.58, .12, 0, .76, .19, .05, 'metal')
    else: g.quad((.57, -.26, .004), (.77, -.26, .004), (.77, .2, .004), (.57, .2, .004), 'plain', '#4a3c28')
def ladder(g, x, z):
    with g.at(x, 0, z):
        for s in (-1, 1): g.tube([(s * .24, 0, .32), (s * .19, 1.35, 0)], .02, 4, 'metal'); g.tube([(s * .24, 0, -.34), (s * .19, 1.35, 0)], .018, 4, 'metal')
        for i in range(4): k = (i + 1) / 5; g.box(-.22 + .01 * i, 1.35 * k - .015, .32 * (1 - k) - .04, .22 - .01 * i, 1.35 * k + .012, .32 * (1 - k) + .05, 'metal')
        g.box(-.2, 1.34, -.09, .2, 1.38, .1, 'metal'); g.solid(-.26, -.36, .26, .36, 0, 1.3)
def box3(g, x, z, w, h, d, y=0):
    with g.at(x, y, z, (x * 7 % 1) * .3 - .15): K.box_(g, w, h, d); g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, h)
def sack(g, x, z, c): g.hull4([(x - .19, 0, z + .12), (x + .19, 0, z + .12), (x + .19, 0, z - .12), (x - .19, 0, z - .12)], [(x - .17, .58, z + .05), (x + .17, .58, z + .05), (x + .17, .60, z - .05), (x - .17, .60, z - .05)], 'cloth', c); g.pic(x, .30, z + .098, .22, .22, 0, 'plain', '#b8a878', rx=-.1)
def bike(g, x, z):
    with g.at(x, 0, z, 0, 0, -.12):
        for q in (-.42, .42): 
            with g.at(0, .28, q, 0, 0, pi / 2): g.lathe([(.25, -.012), (.28, -.012), (.28, .012), (.25, .012), (.25, -.012)], 14, 'dark_plastic', '#909090')
        F = (0, .28, -.42), (0, .56, -.18), (0, .28, -.05), (0, .60, .30), (0, .28, .42); R = '#8a2c30'
        for a, b in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (3, 4)): g.tube([F[a], F[b]], .014, 4, 'plain', R, caps=False)
        g.tube([(-.22, .80, .22), (0, .76, .30), (.22, .80, .22)], .012, 4, 'metal'); g.tube([(0, .60, .30), (0, .76, .30)], .012, 4, 'metal'); g.box(-.05, .64, -.28, .05, .68, -.08, 'dark_plastic'); g.tube([(0, .56, -.18), (0, .66, -.18)], .012, 4, 'metal')
    g.solid(x - .2, z - .7, x + .2, z + .7, 0, .8)
