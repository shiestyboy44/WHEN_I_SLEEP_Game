"""Halbrook Photography and the Qwik Stop. Local origin = the lab's north-west corner; the fronts face -x."""
from math import pi, sin, cos
import props as K
from house import O, room, openings, solids, skin, corners
def rack(g, w, h, d, fills, two=False, mat='metal', tint='#a8a8a0', solid=True, open_=False):
    n = len(fills); g.box(-w / 2, 0, -d / 2 + .03, w / 2, .10, d / 2 - .03, 'dark_plastic', skip='d')
    for s in (-1, 1): x = s * w / 2; g.box(x - .02, 0, -d / 2, x + .02, h + .03, d / 2, mat, tint)
    if not open_: z = 0 if two else -d / 2 + .02; g.box(-w / 2, .1, z - .012, w / 2, h, z + .012, 'pegboard', '#c0b8a0')
    g.box(-w / 2, h, -d / 2, w / 2, h + .03, d / 2, mat, tint)
    for i, f in enumerate(fills):
        y = .10 + (h - .12) / n * i; hh = (h - .12) / n - .06
        g.box(-w / 2, y - .02, -d / 2 + (0 if two or i == 0 else .0), w / 2, y, d / 2, mat, tint)
        for s in ((1, -1) if two else (1,)):
            zf = s * (d / 2 - .012); zi = 0 if two else -d / 2 + .04
            with g.at(0, 0, 0, 0 if s > 0 else pi):
                g.quad((-w / 2, y - .035, d / 2 + .004), (w / 2, y - .035, d / 2 + .004), (w / 2, y + .012, d / 2 + .004), (-w / 2, y + .012, d / 2 + .004), 'plain', '#b8b090')
                if f:
                    m = max(1, round(w / .9)); z = d / 2 - .07 - (i % 2) * .03; hf = min(hh, .30 if f != 'filmboxes' else .26)
                    for j in range(m):
                        if (j * 7 + i * 3 + n) % 11 == 4: continue
                        a, b = -w / 2 + .03 + (w - .06) * j / m, -w / 2 + .03 + (w - .06) * (j + 1) / m; g.quad((a, y, z), (b, y, z), (b, y + hf, z), (a, y + hf, z), f, fit=True, sub=9); g.quad((a, y + hf, z), (b, y + hf, z), (b, y + hf, z - .10), (a, y + hf, z - .10), 'cloth', '#7a6a50'); g.quad((a, y, z - .1), (a, y, z), (a, y + hf, z), (a, y + hf, z - .1), 'cloth', '#7a6a50'); g.quad((b, y, z), (b, y, z - .1), (b, y + hf, z - .1), (b, y + hf, z), 'cloth', '#7a6a50')
    if solid: g.solid(-w / 2 - .02, -d / 2, w / 2 + .02, d / 2, 0, h)
def cooler(g, w, h=2.05, d=.7):
    g.box(-w / 2, 0, -d / 2, w / 2, .24, d / 2, 'metal', '#6a7074'); g.box(-w / 2, h - .28, -d / 2, w / 2, h, d / 2, 'metal', '#b0b8b8'); g.box(-w / 2, .24, -d / 2, w / 2, h - .28, -d / 2 + .04, 'plain', '#a8b8bc'); n = round(w / 1.0); cw = w / n; g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, h)
    for i in range(4):
        y = .26 + i * .38; g.box(-w / 2, y - .015, -d / 2 + .04, w / 2, y, d / 2 - .09, 'metal', '#a8b0b0')
        for j in range(n): a, b = -w / 2 + cw * j + .03, -w / 2 + cw * (j + 1) - .03; g.quad((a, y, d / 2 - .16), (b, y, d / 2 - .16), (b, y + .29, d / 2 - .16), (a, y + .29, d / 2 - .16), 'milk' if (i + j * 2) % 3 == 0 else 'groceries', '#c8d0d0', fit=True, sub=9)
    g.box(-w / 2, h - .30, d / 2 - .16, w / 2, h - .28, d / 2 - .08, 'lamp_glow', '#e8fff8')
    for j in range(n):
        a, b = -w / 2 + cw * j, -w / 2 + cw * (j + 1)
        for x in (a + .02, b - .02): g.box(x - .02, .24, d / 2 - .05, x + .02, h - .28, d / 2, 'metal', '#9aa0a0')
        g.box(a, .24, d / 2 - .05, b, .29, d / 2, 'metal', '#9aa0a0'); g.box(b - .12, .9, d / 2, b - .09, 1.4, d / 2 + .04, 'metal', '#c0c0b8'); g.pic((a + b) / 2, (h - .04) / 2, d / 2 - .02, cw - .08, h - .56, 0, 'glass')
def register(g, y): g.hull4([(-.21, y, .20), (.21, y, .20), (.21, y, -.20), (-.21, y, -.20)], [(-.20, y + .10, .20), (.20, y + .10, .20), (.20, y + .22, -.14), (-.20, y + .22, -.14)], 'plain', '#6a6458'); g.quad((-.15, y + .115, .18), (.15, y + .115, .18), (.15, y + .20, -.09), (-.15, y + .20, -.09), 'keys', fit=True, sub=9); g.box(-.12, y + .22, -.17, .12, y + .36, -.10, 'dark_plastic'); g.box(-.10, y + .26, -.10, .10, y + .33, -.095, 'lamp_glow', '#50e070', skip='nwedu')
def doorcard(g, w, h, z0, z1):
    """the card on the shop door: a string over a hook, OPEN to the street and CLOSED to the room"""
    for z, d, m, r in ((z1, 1, 'sign_card', 0), (z0, -1, 'sign_closed', pi)):
        a, b = sorted((z + d * .006, z + d * .016)); g.box(w / 2 - .23, 1.38, a, w / 2 + .23, 1.62, b, 'plain', '#b8ae94', sub=9); g.pic(w / 2, 1.5, z + d * .018, .46, .24, r, m)
        g.box(w / 2 - .014, 1.755, min(z, z + d * .02), w / 2 + .014, 1.785, max(z, z + d * .02), 'metal', '#8a8a80', sub=9); [g.tube([(w / 2 + q * .19, 1.615, z + d * .012), (w / 2, 1.775, z + d * .012)], .006, 3, 'plain', '#5a5244', caps=False) for q in (-1, 1)]
def taped(g, x, y, z, w, h, mat):
    """paper on the inside of a window: the picture to the street, a blank back to the room"""
    g.pic(x, y, z, w, h, -pi / 2, mat); g.pic(x + .004, y, z, w, h, pi / 2, 'plain', '#c0b8a0')
def strip(g, o=None):
    o = o or {}; H = 2.8; dream = o.get('dream')
    ops = [O('z', 0, 2.2, 1.2, name='labfront', mat='door_metal', hinge=-1, swing=1, y1=2.2, more=doorcard), O('z', 0, 7.5, 4, .7, 2.2, 'window', cross=False), O('z', 7, 10.7, 1.0, kind='arch', y1=2.15), O('x', 4, 8.5, .9, name='office', mat='door_wood', hinge=-1, swing=1, auto=False), O('z', 10, 6, 1.0, name='backdoor', mat='door_metal', hinge=1, swing=1, auto=False), O('z', 0, 15, 1.2, name='qwik', mat='door_metal', hinge=1, swing=1, y1=2.2), O('z', 0, 22, 5, .7, 2.2, 'window', cross=False)]
    room(g, 0, 0, 7, 12, H, ops, 'paint', 'lino_green', 'ceiling_tile', dado=('panel', '#b0a08c')); room(g, 7, 4, 10, 12, H, ops, 'cinder', 'concrete', 'ceiling_tile', base=None); room(g, 7, 0, 10, 4, H, ops, 'panel', 'carpet_grey', 'ceiling_tile'); room(g, 0, 12, 10, 28, H, ops, 'paint', 'floor_tile_red', 'ceiling_tile', wt='#c8d0c0')
    openings(g, ops, 'metal', '#8a8a80'); solids(g, ops, [('z', 0, 0, 28), ('x', 0, 0, 10), ('z', 10, 0, 28), ('x', 28, 0, 10), ('x', 12, 0, 10), ('z', 7, 0, 12), ('x', 4, 7, 10)], H)
    skin(g, 'z', -.06, 12, 0, -1, ops, 'brick', 0, H); skin(g, 'z', 12, 28.06, 0, -1, ops, 'brick_dark', 0, H); skin(g, 'z', -.06, 12, 10, 1, ops, 'brick', 0, H); skin(g, 'z', 12, 28.06, 10, 1, ops, 'brick_dark', 0, H); skin(g, 'x', -.06, 10.06, 0, -1, ops, 'brick', 0, 5.6); skin(g, 'x', -.06, 10.06, 28, 1, ops, 'brick_dark', 0, 4.7)
    for a, b, m, t in ((-.06, 12, 'brick', 5.6), (12, 28.06, 'brick_dark', 4.7)): skin(g, 'z', a, b, 0, -1, [], m, H, t); skin(g, 'z', a, b, 10, 1, [], m, H, t); g.quad((-.06, t, b), (10.06, t, b), (10.06, t, a), (-.06, t, a), 'gravel', '#5a5650')
    skin(g, 'x', -.06, 10.06, 12, 1, [], 'brick', 4.7, 5.6)
    for a, b, t in ((-.2, 12.1, 5.6), (12.1, 28.2, 4.7)): g.box(-.26, t - .18, a, .0, t + .12, b, 'concrete', '#7a7468'); g.box(10, t - .1, a, 10.2, t + .12, b, 'concrete', '#7a7468'); g.box(-.14, t - .34, a, -.06, t - .18, b, 'brick_dark')
    from house import upwin
    for z in (1.5, 10.5): upwin(g, -.06, 4.15, z, -pi / 2, 1.0, 1.3, 'win_dark', False)
    for z in (14.5, 18, 21.5, 25): upwin(g, -.06, 3.95, z, -pi / 2, 1.0, .9, 'win_dark', False)
    # signs and awning
    g.box(-.16, 3.05, 3.2, -.06, 4.95, 8.8, 'wood', '#5a4a34'); g.pic(-.17, 4.0, 6, 5.4, 1.8, -pi / 2, 'sign_photo'); 
    for z in (4.2, 7.8): g.tube([(-.1, 5.2, z), (-.7, 5.3, z), (-.9, 5.15, z)], .02, 4, 'metal', '#3a3a34'); g.cyl(-.9, 5.0, 5.16, z, .13, .04, 7, 'metal', '#3a4038')
    n = 12
    for i in range(n): a, b = i, i + 1; g.quad((-1.35, 2.42, a), (-1.35, 2.42, b), (-.06, 2.98, b), (-.06, 2.98, a), 'awning'); g.quad((-1.35, 2.42, b), (-1.35, 2.42, a), (-.06, 2.98, a), (-.06, 2.98, b), 'awning', '#707070'); g.quad((-1.35, 2.22, a), (-1.35, 2.22, b), (-1.35, 2.42, b), (-1.35, 2.42, a), 'awning'); g.quad((-1.35, 2.22, b), (-1.35, 2.22, a), (-1.35, 2.42, a), (-1.35, 2.42, b), 'awning')
    g.box(-1.0, 2.86, 12.1, -.06, 2.96, 28.1, 'concrete', '#6a665c'); g.box(-1.06, 2.96, 14.8, -.92, 3.70, 25.2, 'metal', '#3a3a34'); g.pic(-1.07, 3.33, 20, 10, .70, -pi / 2, 'sign_qwik'); 
    for z in (14, 18, 22, 26): g.box(-.62, 2.84, z - .5, -.42, 2.86, z + .5, 'lamp_glow', '#e0f0e0')
    # in the windows: a lit sign on two chains, notices taped to the inside of the glass
    g.box(.04, 1.22, 6.75, .075, 1.74, 7.85, 'dark_plastic'); g.pic(.038, 1.48, 7.3, 1.04, .46, -pi / 2, 'sign_open'); [g.tube([(.058, 1.74, z), (.058, 2.16, z)], .008, 3, 'metal', caps=False) for z in (6.95, 7.65)]
    taped(g, .022, 1.70, 5.98, .5, .65, 'poster_missing'); taped(g, .022, 1.62, 24.05, .5, .65, 'poster_missing')
    # ---- the lab, customer side
    with g.at(1.95, 0, .30): rack(g, 2.6, 1.8, .42, ['filmboxes'] * 4)
    g.pic(1.95, 2.25, .075, 1.6, .5, 0, 'sign_photo'); g.pic(5.2, 1.7, .075, .52, .7, 0, 'poster_moon'); 
    for i, z in enumerate((4.2, 9.9, 11.0)): K.frame(g, .07, 1.55, z, .60, .47, pi / 2, ('art_bridge', 'photo_dog', 'art_barn')[i])
    with g.at(1.0, 0, 7.5, pi / 2): K.benchseat(g, 2.0, '#8a6a48')
    with g.at(.5, 0, 11.4): plant(g)
    with g.at(1.9, 0, 11.62, pi): K.table(g, 1.0, .5, .45, 'wood_dark', t=.05); [g.quad((-.35 + i * .28, .456, .15), (-.12 + i * .28, .456, .15), (-.12 + i * .28, .456, -.14), (-.35 + i * .28, .456, -.14), 'magazine', fit=True) for i in range(3)]
    g.pic(2.0, 1.62, 11.925, 1.5, .95, pi, 'corkboard'); [g.pic(1.5 + i * .33, 1.6 + (i % 2) * .16, 11.915, .22, .3, pi, p) for i, p in enumerate(('poster_missing', 'photo_kids', 'poster_missing', 'groceries'))]
    g.quad((.3, .012, 3.0), (1.6, .012, 3.0), (1.6, .012, 1.4), (.3, .012, 1.4), 'carpet_grey', '#6a6a60')
    # the counter
    g.box(3.48, 0, .15, 3.84, .10, 9.55, 'dark_plastic'); g.box(3.40, .10, .07, 3.90, .98, 9.60, 'panel', '#b89c78', solid=True); g.box(3.34, .98, .07, 3.96, 1.04, 9.66, 'counter', '#9a9284')
    with g.at(3.66, 0, 2.55, -pi / 2): register(g, 1.04)
    with g.at(3.62, 1.04, 5.2, -pi / 2): g.box(-.45, 0, -.2, .45, .02, .2, 'wood_dark'); [g.box(-.4 + i * .2, .02, -.13, -.24 + i * .2, .10, .08, 'filmboxes', fit='s') for i in range(4)]
    with g.at(3.62, 1.04, 7.6, -pi / 2): g.box(-.2, 0, -.14, .2, .34, .14, 'wood', '#6a5a40', skip='s'); g.quad((-.19, .02, .1), (.19, .02, .1), (.19, .32, .02), (-.19, .32, .02), 'photo_family', fit=True)
    g.cyl(3.62, 1.04, 1.10, 3.35, .06, .07, 8, 'metal', '#b8a060')
    # behind the counter
    with g.at(6.1, 0, 5.75, -pi / 2): K.table(g, 1.6, 1.05, .92, 'wood', t=.07); K.cabinet if False else None; g.box(-.55, .74, .40, .55, .88, .54, 'drawer', fit='s', sub=9); lightbox(g, .93); g.box(-.7, .92, -.35, -.35, .97, -.1, 'cloth', '#3a4a5a')
    g.box(6.86, 1.5, 7.75, 6.93, 1.58, 8.25, 'wood_dark'); [g.box(6.82, 1.50, 7.85 + i * .13, 6.86, 1.54, 7.87 + i * .13, 'metal') for i in range(3)]
    with g.part('keyring', 6.83, 1.50, 8.0): g.tube([(0, 0, -.03), (0, -.05, -.045), (0, -.09, 0), (0, -.05, .045), (0, 0, .03)], .006, 4, 'metal', '#c8b060', caps=False); [g.box(-.004, -.19, -.03 + i * .025, .004, -.08, -.012 + i * .025, 'metal', '#c8a840') for i in range(3)]
    g.pic(6.925, 1.9, 4.0, 1.3, .9, -pi / 2, 'filmboxes'); K.frame(g, 6.93, 1.65, 6.2, .5, .7, -pi / 2, 'calendar')
    with g.at(6.70, 0, 2.0, -pi / 2): K.bookshelf(g, 1.9, 2.0, .42, 5, 'wood_dark', ('photos', 'filmboxes', 'books', 'photos', 'filmboxes'))
    with g.at(5.4, 0, 11.6, pi): K.cabinet(g, 2.2, .6, .92, 4, 'cabinet', '#a89c84', 'counter', '#8a8478'); enlarger(g, .93, -.6); g.box(.1, .93, -.2, .5, .96, .1, 'plain', '#8a4a30'); g.box(.6, .93, -.2, 1.0, .96, .1, 'plain', '#3a5a6a')
    # ---- back room
    with g.at(9.44, 0, 8.42, -pi / 2, k=(.82, 1, 1)): minilab(g)  # clear of the back door
    with g.at(7.32, 0, 7.6, pi / 2): rack(g, 2.8, 2.0, .42, ['filmboxes', 'books', 'filmboxes', 'books'], mat='metal', tint='#6a6a60', open_=True)
    with g.at(9.68, 0, 10.9, -pi / 2): rack(g, 1.9, 2.0, .42, ['books', 'filmboxes', 'books', 'filmboxes'], mat='metal', tint='#6a6a60', open_=True)
    for x, z, w, h, d, y in ((7.95, 11.55, .5, .36, .5, 0), (8.35, 4.45, .0, .0, .0, 0), (9.6, 4.6, .5, .42, .5, 0), (9.6, 4.62, .4, .32, .4, .42)):
        if w: 
            with g.at(x, y, z, x % .2): K.box_(g, w, h, d); g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, h)
    g.pic(7.075, 1.65, 9.6, .45, .3, pi / 2, 'sign_staff') if False else None; g.pic(6.925, 1.9, 9.8, .5, .3, -pi / 2, 'sign_staff'); g.pic(9.925, 2.28, 6, .5, .2, -pi / 2, 'sign_exit'); mopbucket(g, 7.45, 4.55); pipes(g, H)
    # ---- the office
    with g.at(8.6, 0, .78): 
        K.table(g, 2.0, .85, .74, 'wood_dark', t=.07); 
        with g.at(.66, 0, 0): K.drawers(g, .5, .75, .69, 3, solid=False)
        g.box(-.32, .74, -.18, .06, .755, .30, 'wood', '#8a7450'); g.quad((-.28, .757, .26), (.02, .757, .26), (.02, .757, -.12), (-.28, .757, -.12), 'clipboard', fit=True, sub=9); g.cyl(.45, .74, .77, .1, .07, n=8, mat='metal'); K.cup(g, -.62, .74, .1, '#4a5a4a')
        with g.at(-.75, .74, -.22): K.tablelamp(g, 0, '#4a7a4a', '#8a7038')
        with g.at(.45, .74, -.2): K.phone(g, 0)
    with g.at(8.5, 0, 1.70, pi): officechair(g)
    with g.at(9.62, 0, 3.2, -pi / 2): filecab(g)
    K.frame(g, 8.5, 1.75, .07, 1.0, .66, 0, 'art_lake'); g.pic(7.075, 1.6, 1.6, .5, .66, pi / 2, 'calendar'); K.frame(g, 9.93, 1.65, 1.5, .6, .79, -pi / 2, 'art_sea')
    with g.at(7.35, 0, .5): plant(g, dead=True)
    with g.at(8.5, 1.7, 3.925, pi): g.box(-.17 - 1.1, -.17, 0, .17 - 1.1, .17, .03, 'wood_dark'); g.pic(-1.1, 0, .035, .3, .3, 0, 'clock')
    # ---- the Qwik Stop
    with g.at(2.15, 0, 17.75, -pi / 2):
        g.box(-1.25, 0, -.35, 1.25, .92, .35, 'panel', '#a8947c', solid=True); g.box(-1.29, .92, -.39, 1.29, .98, .39, 'counter', '#a09a8a')
        with g.at(-.5, 0, 0): register(g, .98)
        with g.at(.45, 0, .455): rack(g, 1.2, .85, .16, ['filmboxes', 'groceries', 'filmboxes'], solid=False)
        g.cyl(.9, .98, 1.22, 0, .08, n=8, mat='mirror'); g.box(.2, .98, -.25, .55, 1.0, .1, 'newspaper', fit='u')
    with g.at(.75, 0, 17.8, pi / 2): None
    for i, z in enumerate((18.25, 21.25, 24.25)):
        with g.at(5.75, 0, z): rack(g, 3.6, 1.45, .62, ['groceries', 'books' if i == 2 else 'groceries', 'groceries', 'filmboxes'][:4], two=True)
    with g.at(9.58, 0, 20.5, -pi / 2): cooler(g, 13)
    with g.at(4.4, 0, 27.6, pi): rack(g, 3.0, 1.7, .5, ['groceries', 'magazine', 'groceries', 'magazine'])
    with g.at(7.6, 0, 27.55, pi): K.cabinet(g, 1.6, .6, .92, 3, 'cabinet', '#9a9484', 'counter'); coffee(g, .93)
    with g.at(4.6, 0, 12.45): rack(g, 2.4, 1.7, .5, ['books', 'groceries', 'filmboxes', 'groceries'])
    with g.at(1.0, 0, 26.6, pi / 2): rack(g, 1.6, 1.3, .4, ['newspaper', 'newspaper', 'magazine'])
    g.pic(9.0, 1.7, 12.075, 1.2, .8, 0, 'poster_missing') if False else g.pic(8.2, 1.65, 12.075, .52, .7, 0, 'poster_missing'); g.quad((.3, .012, 15.9), (1.6, .012, 15.9), (1.6, .012, 14.1), (.3, .012, 14.1), 'carpet_grey', '#6a6a60')
    # ---- lights
    tubes = [(2.0, 2.6), (2.0, 7.6), (5.4, 2.6), (5.4, 7.6), (8.5, 8.2), (8.5, 2.0), (2.6, 15.4), (2.6, 20), (2.6, 24.6), (7.4, 15.4), (7.4, 20), (7.4, 24.6)]
    for x, z in tubes:
        with g.at(x, 0, z, pi / 2): K.ceilinglamp(g, H, 'tube')
    red = '#ff3018' if dream else None; bx = lambda *b: b
    for n, x, z, i, r, b, kd in (('lab1', 2.0, 5, 1.0, 8, bx(0, 0, 0, 7, 2.9, 12), 'lab'), ('lab2', 5.4, 5, 1.0, 8, bx(0, 0, 0, 7, 2.9, 12), 'lab'), ('back', 8.5, 8.2, .85, 6, bx(7, 0, 4, 10, 2.9, 12), 'back'), ('office', 8.5, 2.0, .8, 5, bx(7, 0, 0, 10, 2.9, 4), 'office'), ('qwik1', 3, 16.5, 1.0, 9, bx(0, 0, 12, 10, 2.9, 28), 'qwik'), ('qwik2', 5, 23.5, 1.0, 10, bx(0, 0, 12, 10, 2.9, 28), 'qwik')): g.light(n, x, H - .2, z, red or '#e4f4dc', i, r, b, kind=kd, flicker=.35 if n == 'back' else 0)
    if not dream: g.light('qwikfront', -1.2, 2.7, 20, '#d8f0e0', .8, 9, kind='sign'); g.light('photofront', -1.5, 4.2, 6, '#ffd8a0', .7, 8, kind='sign')
    for n, x, z, y, r in (('film_shelf', 1.8, .4, 1.1, 1.6), ('register', 3.6, 2.5, 1.2, 1.6), ('drawer', 5.6, 5.75, .85, 1.5), ('keyhook', 6.87, 8, 1.45, 1.4), ('counter_front', 3.0, 5, 1.0, 1.6), ('paper', 9.0, 7.5, 1.0, 1.5), ('clipboard', 8.45, .78, .8, 1.4), ('cabinet', 9.5, 3.2, 1.1, 1.3), ('officedoor', 8.5, 4.0, 1.1, 1.4), ('backdoor', 9.9, 6, 1.1, 1.4), ('milk', 9.17, 20, 1.2, 1.6), ('qwik_counter', 2.15, 17.7, 1.0, 1.6), ('carton', 7.95, 11.4, .4, 1.3), ('ream', 8.95, 11.3, .8, 1.3), ('polaroids', 8.4, 11.9, 1.4, 1.4)): g.anchor(n, x, z, y, r)
    for n, b in dict(lab=(0, 0, 7, 12), behind=(3.9, 0, 7, 12), backroom=(7, 4, 10, 12), office=(7, 0, 10, 4), qwik=(0, 12, 10, 28), labfront=(0, 0, 3.4, 12)).items(): g.zone(n, *b)
    g.spawn('backroom', 8.4, 10, pi); g.spawn('behind', 5, 3, -pi / 2)
    K.frame(g, 8.4, 1.5, 11.93, .9, .59, pi, 'art_lake')
def plant(g, dead=False): g.cyl(0, 0, .34, 0, .15, .20, 8, 'plain', '#8a4a2c'); g.cards(0, .28, 0, .8, 1.0, 'foliage_brown' if dead else 'foliage_green', 3); g.solid(-.2, -.2, .2, .2, 0, .8)
def lightbox(g, y): g.box(-.1, y, -.3, .5, y + .08, .1, 'metal', '#8a8a80'); g.box(-.06, y + .08, -.26, .46, y + .085, .06, 'lamp_glow', '#d8e8e0'); g.box(.02, y + .086, -.12, .40, y + .088, -.06, 'filmboxes' if False else 'plain', '#4a2a18')
def enlarger(g, y, x): g.box(x - .18, y, -.16, x + .18, y + .03, .18, 'wood_dark'); g.box(x - .025, y + .03, -.14, x + .025, y + .8, -.10, 'metal'); g.hull4([(x - .05, y + .38, .10), (x + .05, y + .38, .10), (x + .05, y + .38, 0), (x - .05, y + .38, 0)], [(x - .11, y + .58, .16), (x + .11, y + .58, .16), (x + .11, y + .58, -.10), (x - .11, y + .58, -.10)], 'dark_plastic'); g.cyl(x, y + .58, y + .76, .03, .09, .06, 8, 'metal', '#5a5c58')
def minilab(g): g.box(-1.75, 0, -.44, 1.75, 1.25, .42, 'metal', '#8a9298', solid=True); g.box(-1.7, .06, .42, 1.7, .30, .44, 'grille'); g.box(-1.5, 1.25, -.3, -.3, 1.5, .2, 'metal', '#7a8288'); g.box(-1.2, .98, .42, -.5, 1.2, .46, 'dark_plastic'); [g.box(-1.12 + i * .12, 1.06, .46, -1.06 + i * .12, 1.12, .465, 'lamp_glow', c) for i, c in enumerate(('#40e060', '#e0c040', '#e04030', '#40e060'))]; g.box(.2, .92, .42, 1.2, .98, .43, 'dark_plastic'); g.box(.2, .74, .42, 1.2, .78, .75, 'metal', '#b0b0a8'); g.quad((.3, .785, .70), (.55, .785, .70), (.55, .785, .5), (.3, .785, .5), 'photos', fit=True); g.pic(-.0, 1.1, .425, .4, .16, 0, 'dial')
def mopbucket(g, x, z): g.cyl(x, 0, .3, z, .15, .19, 8, 'plain', '#a89030'); g.tube([(x + .05, .1, z), (x - .12, 1.4, z - .05)], .014, 5, 'wood'); g.solid(x - .2, z - .2, x + .2, z + .2, 0, .6)
def pipes(g, H): [g.tube([(7.1 + .12 * i, H - .15, 4.1), (7.1 + .12 * i, H - .15, 11.9)], .035, 6, 'rust' if i else 'metal') for i in range(2)]
def officechair(g): g.cyl(0, 0, .42, 0, .03, n=6, mat='metal'); [g.box(-.26 if i == 0 else -.03, .02, -.03 if i == 0 else -.26, .26 if i == 0 else .03, .07, .03 if i == 0 else .26, 'metal', '#4a4a44') for i in (0, 1)]; g.bevel(-.25, .42, -.25, .25, .52, .24, .03, 'cloth', '#3a3428'); g.box(-.23, .56, -.27, .23, 1.05, -.21, 'cloth', '#3a3428'); g.solid(-.25, -.25, .25, .25, 0, 1)
def filecab(g):
    g.box(-.4, 0, -.3, .4, 1.38, .27, 'metal', '#74786c', solid=True)
    for i in range(4): g.box(-.37, .05 + i * .33, .27, .37, .35 + i * .33, .29, 'metal', '#84887a'); g.box(-.08, .20 + i * .33, .29, .08, .23 + i * .33, .32, 'metal', '#c0bca8'); g.box(-.06, .27 + i * .33, .29, .06, .32 + i * .33, .295, 'plain', '#c8c0a0')
def coffee(g, y): g.box(-.5, y, -.2, -.1, y + .42, .15, 'metal', '#4a4a46'); g.cyl(-.3, y + .05, y + .2, .1, .07, .08, 8, 'glass' if False else 'plain', '#2c1c12'); [K.cup(g, .1 + i * .1, y, 0, '#c8c4b4') for i in range(4)]; g.box(-.08, y, -.2, .6, y + .02, .2, 'metal')
