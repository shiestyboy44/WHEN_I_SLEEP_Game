"""Everything that moves or is held: one file each in Art/Props."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H_, d)) for d in ('kit', 'maps')]
from math import pi, sin, cos; import numpy as np, geo, props as K, mercer as Me, strip as St, dreams as Dr
OUT = os.path.join(geo.ROOT, 'Assets/_Game/Art/Props'); P = {}
def prop(name, sub=1.2, **kw):
    def d(f): P[name] = (f, sub, kw); return f
    return d
def seg(g, a, b, ra, rb, mat, tint=None, n=6): g.tube([a, b], [ra, rb], n, mat, tint)
def hand(g, curl=(20, 20, 15), left=False, spread=1.0, thumb=30, sleeve='flannel', tc=None, st=None, arm=.36):
    """wrist at the origin, fingers toward -z, palm down"""
    m = -1 if left else 1; S = 'skin'
    lo = [(-.036, -.014, -.004), (.036, -.014, -.004), (.043, -.015, -.088), (-.043, -.015, -.088)]; hi = [(-.032, .014, -.004), (.032, .014, -.004), (.040, .012, -.088), (-.040, .012, -.088)]
    g.quad(hi[0], hi[1], hi[2], hi[3], S, tc); g.quad(lo[3], lo[2], lo[1], lo[0], S, tc)
    for i in range(4): j = (i + 1) % 4; g.quad(lo[i], lo[j], hi[j], hi[i], S, tc)
    for f, (x, k) in enumerate(((-.031, .92), (-.0105, 1.04), (.0105, 1.0), (.031, .82))):
        p = np.array([x, -.001, -.086]); a = 0; r = .0105
        for q, L in enumerate((.042 * k, .029 * k, .023 * k)): a += np.radians(curl[q]); d = np.array([x * .12 * spread * (q == 0), -sin(a), -cos(a)]); e = p + d * L; g.tube([p, e], [r, r * .9], 5, S, tc); p = e; r *= .92
    p = np.array([-.034 * m, -.006, -.026]); a = np.radians(thumb)
    for q, L in enumerate((.040, .030)): d = np.array([-m * cos(a) * .8, -sin(a) * .9, -.55 - .2 * q]); d /= np.linalg.norm(d); e = p + d * L; g.tube([p, e], [.0125, .010], 5, S, tc); p = e; a += .5
    g.tube([(0, 0, .0), (0, 0, .07)], [.027, .030], 7, S, tc); g.tube([(0, 0, .055), (0, -.004, .10), (0, -.012, arm)], [.040, .043, .058], 8, sleeve, st); g.tube([(0, 0, .050), (0, 0, .075)], [.043, .044], 8, sleeve, '#8a9a8a')
def held(g, x, y, z, ry=0, rx=0, rz=0, **k):
    with g.at(x, y, z, ry, rx, rz): hand(g, **k)
GRIP = (62, 78, 60)
def rake(g, L=1.65): g.tube([(0, 0, 0), (0, L, 0)], .014, 6, 'wood', '#c0a070'); g.tube([(0, 0, 0), (0, -.10, .02)], .012, 5, 'metal'); g.box(-.24, -.13, 0, .24, -.10, .03, 'metal', '#6a4a30'); [g.tube([(x * .03, -.11, .015), (x * .042, -.20, .03), (x * .044, -.225, .075)], .0045, 3, 'metal', '#5a4030') for x in range(-7, 8)]
@prop('rake')
def _(g): rake(g)
@prop('vm_rake')
def _(g):
    with g.at(.22, -.27, -.66, 0, 1.08, .22):
        with g.at(0, -1.42, 0): rake(g, 1.72)
        held(g, .012, .06, .032, ry=pi / 2, rx=0, rz=0, curl=GRIP); held(g, .010, -.42, .034, ry=pi / 2 + .5, rx=0, curl=GRIP, left=True)
@prop('vm_mop')
def _(g):
    with g.at(.22, -.27, -.66, 0, 1.02, .20):
        g.tube([(0, -1.5, 0), (0, .3, 0)], .014, 6, 'wood', '#a09880'); g.box(-.10, -1.56, -.03, .10, -1.48, .03, 'metal'); [g.tube([(x * .018, -1.52, .02 * (x % 2)), (x * .03, -1.72, .05 * (x % 3 - 1)), (x * .036, -1.80, .11 * (x % 3 - 1))], .012, 4, 'cloth', '#a8a08c') for x in range(-6, 7)]; held(g, .012, .06, .032, ry=pi / 2, curl=GRIP); held(g, .010, -.42, .034, ry=pi / 2 + .5, curl=GRIP, left=True)
@prop('vm_sponge')
def _(g):
    with g.at(0, 0.1, -0.12):
        g.bevel(.08, -.335, -.62, .22, -.285, -.51, .012, 'cloth', '#c8a83a'); g.box(.08, -.345, -.62, .22, -.333, -.51, 'cloth', '#3a6a3a'); held(g, .15, -.262, -.50, rx=-.12, curl=(18, 34, 30)); held(g, -.17, -.34, -.50, ry=-.25, rx=.05, curl=(40, 45, 30), left=True);
@prop('vm_plate')
def _(g):
    with g.at(0, 0.09, -0.1):
        with g.at(-.10, -.32, -.60, 0, .30): K.plate(g, 0, 0, 0, .13); g.cyl(0, .012, .013, 0, .08, n=10, mat='water', cap='u')
@prop('vm_brush')
def _(g): held(g, .16, -.22, -.40, ry=.55, rx=.5, curl=(55, 60, 40)); g.box(.07, -.178, -.62, .088, -.163, -.42, 'plain', '#4a7ac0') ; g.box(.068, -.163, -.62, .090, -.140, -.57, 'plain', '#d8d8d0')
@prop('vm_fork')
def _(g):
    with g.at(0, 0.08, -0.12):
        held(g, .17, -.30, -.42, ry=.35, rx=.18, curl=(50, 62, 45)); g.tube([(.13, -.29, -.44), (.09, -.265, -.62)], .006, 4, 'metal', '#b0b0a8'); g.box(.066, -.268, -.67, .106, -.262, -.62, 'metal', '#b0b0a8'); [g.box(.066 + i * .012, -.268, -.71, .072 + i * .012, -.263, -.67, 'metal', '#b0b0a8') for i in range(4)]; g.cbox(.086, -.262, -.69, .035, .026, .035, 'cloth', '#b0883c')
@prop('vm_twist')
def _(g): held(g, .12, -.16, -.46, rx=1.15, curl=(34, 44, 34), thumb=10); g.sph(.12, -.005, -.51, .055, 'lamp_off', '#fff8e0', 9, 6, (1, 1.15, 1)); g.cyl(.12, .05, .10, -.51, .024, n=7, mat='metal')
@prop('vm_camera')
def _(g):
    with g.at(.13, -.20, -.44, pi + .10, -.06): Me.camera(g, 1.25)
    held(g, .235, -.17, -.40, ry=.75, rx=.22, curl=(48, 60, 40)); held(g, .03, -.24, -.38, ry=-.55, rx=.45, curl=(35, 45, 30), left=True)
@prop('vm_reach')
def _(g): held(g, .20, -.24, -.52, ry=.22, rx=.10, curl=(12, 16, 14))
@prop('vm_carry')
def _(g):
    with g.at(0, 0.08, -0.1):
        held(g, .27, -.40, -.50, ry=.32, rx=.18, rz=1.15, curl=(16, 24, 20)); held(g, -.27, -.40, -.50, ry=-.32, rx=.18, rz=-1.15, curl=(16, 24, 20), left=True)
@prop('vm_phone')
def _(g): held(g, .30, -.12, -.36, ry=.9, rx=.5, curl=GRIP); g.tube([(.20, -.22, -.42), (.22, -.12, -.46), (.24, .06, -.44), (.22, .14, -.40)], [.032, .022, .022, .032], 7, 'dark_plastic')
@prop('vm_paper')
def _(g):
    with g.at(0, 0.08, -0.1):
     
        with g.at(0, -.20, -.52, 0, -.25): g.quad((-.17, -.22, 0), (.17, -.22, 0), (.17, .22, 0), (-.17, .22, 0), 'newspaper', fit=True, sub=9)
        held(g, .20, -.30, -.42, ry=.5, rx=.2, curl=(30, 40, 30)); held(g, -.20, -.30, -.42, ry=-.5, rx=.2, curl=(30, 40, 30), left=True)
@prop('trash_bin')
def _(g): K.bin_(g)
def bag(g): g.hull4([(-.17, 0, .11), (.17, 0, .11), (.17, 0, -.11), (-.17, 0, -.11)], [(-.19, .26, .13), (.19, .26, .13), (.19, .26, -.13), (-.19, .26, -.13)], 'cloth', '#8a3424', cap=False, base=True); g.hull4([(-.19, .26, .13), (.19, .26, .13), (.19, .26, -.13), (-.19, .26, -.13)], [(-.16, .52, .02), (.16, .52, .02), (.16, .53, -.02), (-.16, .53, -.02)], 'cloth', '#8a3424'); g.quad((-.12, .08, .127), (.12, .08, .127), (.12, .28, .136), (-.12, .28, .136), 'plain', '#c8b070', fit=True); g.text(0, .20, .145, .055, 'DOG', 0, '#5a2014')
@prop('dog_food')
def _(g): bag(g)
@prop('film_carton')
def _(g): K.box_(g, .46, .30, .34, '#b8922c'); g.pic(0, .15, .173, .40, .2, 0, 'filmboxes')
@prop('paper_ream')
def _(g): g.box(-.21, 0, -.15, .21, .11, .15, 'plain', '#b8b8a8'); g.box(-.212, .02, -.152, .212, .085, .152, 'plain', '#3a5a80')
@prop('bundle')
def _(g): g.tube([(-.78, .02, 0), (-.62, .04, 0), (-.2, .05, .02), (.25, .04, -.01), (.62, .05, .01), (.76, .02, 0)], [.10, .21, .25, .24, .19, .09], 9, 'curtain', '#2c2c30'); [g.tube([(x, .04 + cos(a) * .255, sin(a) * .255) for a in np.linspace(0, 2 * pi, 10)], .010, 4, 'wood', '#a8906a', caps=False) for x in (-.45, 0, .42)]
@prop('plate')
def _(g): K.plate(g, 0, 0, 0, .13)
@prop('plate_food')
def _(g): K.plate(g, 0, 0, 0, .13, ((0, 0, .062, '#a8782c'), (.05, .04, .034, '#7a3a20'), (-.045, .045, .03, '#5a7a34')))
@prop('milk_carton')
def _(g): g.box(-.045, 0, -.045, .045, .17, .045, 'plain', '#c8c8c0'); g.box(-.046, .05, -.046, .046, .11, .046, 'plain', '#3a68a8'); g.hull4([(-.045, .17, .045), (.045, .17, .045), (.045, .17, -.045), (-.045, .17, -.045)], [(-.045, .225, .004), (.045, .225, .004), (.045, .225, -.004), (-.045, .225, -.004)], 'plain', '#c8c8c0')
@prop('polaroid')
def _(g): g.quad((-.05, 0, .06), (.05, 0, .06), (.05, 0, -.06), (-.05, 0, -.06), 'plain', '#d8d4c4', fit=True); g.quad((-.04, .002, .035), (.04, .002, .035), (.04, .002, -.052), (-.04, .002, -.052), 'black', fit=True)
@prop('leaf_heap', sub=9)
def _(g): Dr.heap(g, 0, 0, 1.0, 1.0)
@prop('leaf_scatter', sub=9)
def _(g):
    R = np.random.default_rng(3)
    for i in range(150): a, r = R.random() * 6.3, 1.55 * R.random() ** .6; g._flat(cos(a) * r, .014 + R.random() * .02, sin(a) * r, .15, .15, R.random() * 6, 'leaf', ('#ffffff', '#ffc060', '#c08040', '#ffa050')[i % 4])
@prop('leaf')
def _(g): g.pic(0, 0, 0, .13, .13, 0, 'leaf', two=True)
@prop('flashlight')
def _(g): g.tube([(0, 0, .12), (0, 0, -.08)], .02, 7, 'dark_plastic'); g.tube([(0, 0, -.08), (0, 0, -.13)], [.022, .038], 8, 'metal'); g.sph(0, 0, -.128, .03, 'lamp_glow', None, 7, 4, (1, 1, .3))
@prop('cigarette')
def _(g): g.tube([(0, 0, 0), (0, 0, -.055)], .005, 4, 'plain', '#d8d4c4'); g.tube([(0, 0, .02), (0, 0, 0)], .005, 4, 'plain', '#b88a50'); g.sph(0, 0, -.057, .006, 'lamp_glow', '#ff5020', 4, 3)
@prop('spoon')
def _(g): g.tube([(0, .05, 0), (0, -.20, 0)], .009, 5, 'wood'); g.sph(0, -.23, 0, .032, 'wood', None, 6, 4, (.8, 1.2, .35))
@prop('gavel')
def _(g): g.tube([(0, 0, 0), (0, .24, 0)], .012, 5, 'wood_dark'); g.tube([(-.07, .25, 0), (.07, .25, 0)], .035, 8, 'wood_dark')
@prop('shoe')
def _(g): g.hull4([(-.045, 0, .14), (.045, 0, .14), (.04, 0, -.13), (-.04, 0, -.13)], [(-.035, .05, .11), (.035, .05, .11), (.035, .085, -.11), (-.035, .085, -.11)], 'cloth', '#a8a498', base=True); g.box(-.047, 0, -.132, .047, .02, .142, 'plain', '#c8c4b4'); g.box(-.04, .05, -.13, .04, .11, -.02, 'cloth', '#a8a498'); [g.box(-.03, .06 + i * .012, .02 + i * -.025, .03, .066 + i * .012, .03 - i * .025, 'plain', '#d8d4c4') for i in range(3)]
@prop('rope')
def _(g):
    """hangs from its origin; loop at the bottom"""
    g.tube([(0, .35, 0), (.015, -.9, 0), (0, -2.0, 0), (.01, -2.55, 0)], .022, 6, 'wood', '#b09a70'); g.tube([(0, -2.5, 0), (0, -2.72, 0)], .042, 7, 'wood', '#a08a64'); g.tube([(sin(a) * .15, -2.92 + cos(a) * .20, 0) for a in np.linspace(0, 2 * pi, 15)], .02, 6, 'wood', '#b09a70', caps=False); g.tube([(sin(a) * .17, .16 + cos(a) * .15, sin(a * 2) * .03) for a in np.linspace(0, 2 * pi, 9)], .024, 5, 'wood', '#a08a64', caps=False)
@prop('candle_flame')
def _(g): g.cards(0, 0, 0, .13, .22, 'flame', 2); g.cards(0, -.32, 0, .85, .85, 'glow', 2, tint='#a04c20')
@prop('car_door')
def _(g): g.box(-.03, .24, -1.15, .03, .90, 0, 'plain', '#6a6e70'); g.box(-.03, .90, -1.15, .03, .93, 0, 'plain', '#6a6e70'); g.tube([(0, .9, -.05), (0, 1.33, -.45), (0, 1.33, -1.05), (0, .9, -1.13)], .02, 4, 'plain', '#6a6e70'); g.box(.03, .62, -1.0, .06, .66, -.8, 'metal'); g.box(-.05, .4, -.95, -.03, .7, -.2, 'cloth', '#3a3830')
@prop('police_car')
def _(g):
    K.car(g, '#d0d0cc', solid=False); [g.box(q * .885 - .004, .28, -.95, q * .885 + .004, .88, .62, 'plain', '#26262a') for q in (-1, 1)]; g.box(-.5, 1.42, -.65, .5, 1.48, -.45, 'metal')
    for n, x, c in (('red', -.28, '#ff3020'), ('blue', .28, '#3060ff')):
        with g.part('light_' + n, x, 1.48, -.55): g.box(-.18, 0, -.09, .18, .12, .09, 'lamp_glow', c)
    for x in (-.66, .66): g.box(x - .11, .58, 2.29, x + .11, .70, 2.31, 'lamp_glow', '#fff0c8')
@prop('sedan')
def _(g):
    K.car(g, '#ffffff', solid=False)
    for x in (-.66, .66): g.box(x - .11, .58, 2.29, x + .11, .70, 2.31, 'lamp_glow', '#fff0c8')
@prop('bus', sub=1.0)
def bus(g):
    """9.6 m, nose toward +z, door on the -x side at the front; floor at .62"""
    W, L0, L1, F, H = 1.27, -4.9, 4.9, .62, 2.85; body = 'plain'; YL = '#b8b4a0'; zD = 3.75
    # sides with window band
    for s in (-1, 1):
        x = s * W; door = s < 0; segs = [(L0, L1)] if not door else [(L0, 3.25), (4.25, L1)]
        for a, b in segs:
            def f(y0, y1, mat, tint, ins=0): 
                q = [(x, y0, a), (x, y0, b), (x, y1, b), (x, y1, a)]; q = q if s < 0 else [q[1], q[0], q[3], q[2]]; g.quad(*q, mat, tint, sub=1.2); xi = x - s * .05; q = [(xi, y0, a), (xi, y0, b), (xi, y1, b), (xi, y1, a)]; q = q if s > 0 else [q[1], q[0], q[3], q[2]]; g.quad(*q, 'metal' if y0 < 1 else 'plain', '#7a8478', sub=1.2)
            f(.32, 1.28, 'metal', YL); f(2.28, 2.72, body, YL)
            q = [(x + s * .006, .78, a), (x + s * .006, .78, b), (x + s * .006, .98, b), (x + s * .006, .98, a)]; q = q if s < 0 else [q[1], q[0], q[3], q[2]]; g.quad(*q, 'plain', '#2a5a48')
            n = max(1, round((b - a) / 1.16)); 
            for i in range(n + 1): z = a + (b - a) * i / n; g.box(min(x, x - s * .06), 1.28, z - .045, max(x, x - s * .06), 2.28, z + .045, 'metal', '#8a8c84')
            for i in range(n): z0, z1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; g.pic(x - s * .03, 1.78, (z0 + z1) / 2, z1 - z0, 1.0, pi / 2, 'glass', two=True); g.box(min(x, x - s * .05), 1.92, z0, max(x, x - s * .05), 1.95, z1, 'metal', '#8a8c84')
        for zc in (-3.0, 3.0 if s > 0 else 2.4):
            with g.at(s * (W - .10), .48, zc, 0, 0, pi / 2): g.cyl(0, -.14, .14, 0, .47, n=12, mat='dark_plastic', tint='#a0a0a0'); g.cyl(0, -s * .14 - .015, -s * .14 + .015, 0, .24, n=8, mat='metal')
    for sg in (1, -1): x = -W + (0 if sg > 0 else .05); q = [(x, 2.28, 3.25), (x, 2.28, 4.25), (x, 2.72, 4.25), (x, 2.72, 3.25)]; g.quad(*(q if sg > 0 else [q[1], q[0], q[3], q[2]]), body, YL)
    # ends
    g.quad((-W, .32, L1), (W, .32, L1), (W, 1.25, L1), (-W, 1.25, L1), 'metal', YL); g.quad((-W, 2.36, L1), (W, 2.36, L1), (W, 2.80, L1 - .1), (-W, 2.80, L1 - .1), body, YL); g.pic(0, 1.8, L1 - .01, 2 * W, 1.12, 0, 'glass', two=True); [g.box(q * (W - .04) - .05, 1.25, L1 - .05, q * (W - .04) + .05, 2.36, L1 + .01, 'metal', '#8a8c84') for q in (-1, 1)]; g.box(-.03, 1.25, L1 - .04, .03, 2.36, L1 + .01, 'metal', '#8a8c84'); g.pic(0, 2.56, L1 - .02, 1.7, .30, 0, 'sign_busroute', rx=-.2); g.box(-W - .02, .30, L1, W + .02, .52, L1 + .12, 'metal', '#a0a098'); [g.box(q * .95 - .17, .62, L1, q * .95 + .17, .86, L1 + .02, 'lamp_glow', '#fff0c8') for q in (-1, 1)]; g.quad((-.6, .60, L1 + .012), (.6, .60, L1 + .012), (.6, 1.12, L1 + .012), (-.6, 1.12, L1 + .012), 'grille', fit=True, sub=9)
    g.quad((W, .32, L0), (-W, .32, L0), (-W, 2.80, L0), (W, 2.80, L0), 'metal', YL); g.pic(0, 1.85, L0 - .01, 1.8, .85, pi, 'win_dark'); [g.box(q * 1.0 - .1, .7, L0 - .02, q * 1.0 + .1, 1.0, L0, 'lamp_glow', '#c02010') for q in (-1, 1)]; g.box(-W - .02, .30, L0 - .12, W + .02, .52, L0, 'metal', '#a0a098')
    # roof outside and in, floor
    g.hull4([(-W, 2.72, L1), (W, 2.72, L1), (W, 2.72, L0), (-W, 2.72, L0)], [(-W + .25, H, L1 - .2), (W - .25, H, L1 - .2), (W - .25, H, L0 + .1), (-W + .25, H, L0 + .1)], 'metal', '#a8a898'); g.quad((-W + .05, 2.66, L0), (W - .05, 2.66, L0), (W - .05, 2.66, L1), (-W + .05, 2.66, L1), 'plain', '#9a9a88'); g.quad((-W + .05, F, 3.2), (W - .05, F, 3.2), (W - .05, F, L0 + .03), (-W + .05, F, L0 + .03), 'corrugated', '#4a4a44'); g.quad((-.55, F, L1 - .05), (W - .05, F, L1 - .05), (W - .05, F, 3.2), (-.55, F, 3.2), 'corrugated', '#4a4a44'); g.quad((W - .05, F, L0 + .04), (-W + .05, F, L0 + .04), (-W + .05, 2.66, L0 + .04), (W - .05, 2.66, L0 + .04), 'metal', '#7a8478') if False else g.quad((-W + .05, F, L0 + .04), (W - .05, F, L0 + .04), (W - .05, 2.66, L0 + .04), (-W + .05, 2.66, L0 + .04), 'metal', '#7a8478')
    [g.box(-W + .02, .30 * (i / 2) + .02, 3.25, -.55 - .32 * (1 - i), .30 * (i / 2) + .33, 4.25, 'corrugated', '#4a4a44') for i in (0, 1)]
    for z in np.arange(-4.0, 2.6, 1.0): [g.box(q * .52 - .5 * 0 - .05, 2.62, z, q * .52 + .05, 2.655, z + .55, 'lamp_glow', '#c8d0b0') for q in (-1, 1)] if int(z) % 2 == 0 else None
    # seats
    for i, z in enumerate(np.arange(-4.1, 2.6, .92)):
        for q in (-1, 1):
            c = q * .80; g.bevel(c - .42, F + .30, z - .22, c + .42, F + .45, z + .24, .03, 'cloth', '#7a9684'); g.box(c - .42, F + .45, z - .30, c + .42, F + .90, z - .22, 'cloth', '#6a8674'); g.tube([(c - .42, F + .90, z - .27), (c - .36, F + .98, z - .27), (c + .36, F + .98, z - .27), (c + .42, F + .90, z - .27)], .016, 5, 'metal'); g.box(c - .3, F, z - .12, c - .26, F + .3, z + .1, 'metal'); g.box(c + .26, F, z - .12, c + .3, F + .3, z + .1, 'metal')
    for z in (-2.5, .6, 2.9): [g.tube([(q * .36, F, z), (q * .36, 2.66, z)], .016, 6, 'metal', '#b8b0a0') for q in (-1, 1)]
    [g.tube([(q * .36, 2.42, -4.6), (q * .36, 2.42, 3.0)], .014, 5, 'metal', '#b8b0a0') for q in (-1, 1)]; [g.pic(q * (W - .055), 2.47, z, 1.0, .28, -q * pi / 2, m) for q in (-1, 1) for z, m in ((-3.2, 'sign_photo'), (-1.6, 'poster_missing' if False else 'sign_church'), (.2, 'sign_qwik'), (1.7, 'photos'))]
    # the driver's corner
    with g.at(.68, F, 3.55): g.bevel(-.27, .42, -.25, .27, .56, .25, .03, 'cloth', '#3a3428'); g.box(-.26, .56, -.30, .26, 1.18, -.22, 'cloth', '#3a3428'); g.box(-.06, 0, -.06, .06, .42, .06, 'metal')
    g.box(-.5, F, 4.35, W - .06, F + .62, L1 - .04, 'metal', '#5a5e58'); g.quad((.25, F + .63, 4.38), (1.1, F + .63, 4.38), (1.1, F + .72, 4.75), (.25, F + .72, 4.75), 'dial', fit=True, sub=9)
    with g.at(.68, F + .78, 4.22, 0, -.95): g.tube([(cos(a) * .23, 0, sin(a) * .23) for a in np.linspace(0, 2 * pi, 13)], .016, 5, 'dark_plastic', caps=False); g.tube([(-.22, 0, 0), (.22, 0, 0)], .012, 4, 'dark_plastic'); g.tube([(0, 0, 0), (0, -.32, 0)], .025, 5, 'dark_plastic')
    g.box(-.42, F, 3.95, -.12, F + .95, 4.25, 'metal', '#4a5a6a'); g.box(-.36, F + .95, 4.0, -.18, F + 1.1, 4.2, 'glass' if False else 'metal', '#8a9088'); g.box(.2, F, 3.18, W - .06, F + 1.05, 3.22, 'metal', '#7a8478'); g.pic(.1, 2.42, L1 - .16, .55, .16, pi, 'mirror')
    for i, n in enumerate(('door_a', 'door_b')):
        with g.part(n, -W, .34, 3.25 + i * 1.0): d = 1 if i == 0 else -1; z0, z1 = (0, .5) if i == 0 else (-.5, 0); g.box(-.015, 0, z0 + .01, .015, .5, z1 - .01, 'metal', YL); g.box(-.015, 1.9, z0 + .01, .015, 1.98, z1 - .01, 'metal', '#8a8c84'); [g.box(-.015, .5, z - .03, .015, 1.9, z + .03, 'metal', '#8a8c84') for z in (z0 + .04, z1 - .04)]; g.pic(0, 1.2, (z0 + z1) / 2, .44, 1.4, pi / 2, 'glass', two=True)
@prop('dog', sub=9)
def _(g):
    """Rusty: body, head, tail and legs are separate so he can move"""
    F = 'fur'; g.tube([(0, .50, .36), (0, .52, .22), (0, .50, -.05), (0, .47, -.30), (0, .45, -.38)], [.10, .165, .155, .13, .07], 8, F); g.tube([(0, .53, .30), (0, .62, .42)], [.12, .095], 7, F); g.tube([(0, .44, .31), (0, .42, .36)], [.11, .05], 6, F, '#f0d8b8'); g.tube([(0, .60, .345), (0, .545, .40)], [.112, .118], 8, 'plain', '#7a2a20', caps=False); g.sph(0, .50, .47, .02, 'metal', '#c8a840', 5, 3)
    with g.part('head', 0, .64, .42):
        g.sph(0, .06, .05, .105, F, None, 8, 6, (.95, .95, 1.1)); g.tube([(0, .035, .10), (0, .015, .25)], [.068, .045], 7, F, '#e8c8a0'); g.sph(0, .035, .255, .022, 'dark_plastic', None, 6, 4); [g.sph(q * .048, .095, .135, .014, 'black', None, 5, 3) for q in (-1, 1)]
        for q in (-1, 1): e = [(q * .06, .135, .04), (q * .125, .12, .02), (q * .135, .0, .045), (q * .095, .0, .08)]; e = e if q < 0 else e[::-1]; g.quad(*e, F, '#7a5a48'); g.quad(*e[::-1], F, '#7a5a48')
    with g.part('jaw', 0, .635, .52): g.tube([(0, -.012, .0), (0, -.022, .115)], [.034, .024], 6, F, '#d8b890'); g.box(-.014, -.006, .02, .014, 0, .125, 'plain', '#b05a5a')
    with g.part('tail', 0, .50, -.37): g.tube([(0, 0, 0), (0, .10, -.10), (0, .23, -.13), (0, .30, -.08)], [.035, .045, .038, .012], 6, F, '#f0d0a0')
    for n, x, z in (('leg_fl', -.085, .24), ('leg_fr', .085, .24), ('leg_bl', -.08, -.28), ('leg_br', .08, -.28)):
        with g.part(n, x, .42, z): b = z < 0; g.tube([(0, .06, 0), (0, -.10, .03 if b else 0), (0, -.24, -.05 if b else -.005), (0, -.385, -.03 if b else 0)], [.075 if b else .06, .058, .032, .030], 6, F); g.tube([(0, -.40, -.03 if b else -.01), (0, -.40, .05 if b else .06)], [.034, .028], 6, F, '#f0d8b8')
@prop('bear')
def _(g): Me.plush(g, '#a8784c', 1.25)
@prop('bear_torn')
def _(g):
    s = .2; F, c = 'carpet_brown', '#8a6440'; g.sph(0, s * .5, 0, s * .60, F, c, 7, 5, (1, .8, 1)); [g.sph(-.18 + i * .05, .02, .14 + (i % 3) * .06, .035, 'plain', '#d8d4c4', 5, 3) for i in range(8)]
    with g.at(.30, .02, .12, .8, 0, 1.3): g.sph(0, s * .5, 0, s * .5, F, c, 7, 5); [g.sph(q * s * .38, s * .9, 0, s * .18, F, c, 5, 4) for q in (-1, 1)]; g.sph(.03, s * .55, s * .44, .011, 'dark_plastic', None, 4, 3); g.sph(0, s * .4, s * .45, s * .2, F, '#b89a78', 6, 4)
    g.sph(-.24, .04, -.06, .05, F, c, 5, 4, (1.6, 1, 1)); g.sph(.05, .04, .20, .05, F, c, 5, 4, (1, 1, 1.5)); g.sph(.1, s * .45, .05, .05, 'plain', '#d8d4c4', 5, 4)
@prop('monkey')
def _(g):
    """what the Child carries"""
    F, c = 'cloth', '#5a4434'; g.sph(0, .13, 0, .062, F, c, 7, 5, (1, 1.3, .9)); g.sph(0, .255, .005, .058, F, c, 7, 5); g.sph(0, .245, .045, .040, F, '#b8a078', 7, 4, (1.1, .9, .6)); [g.sph(q * .062, .265, 0, .024, F, '#b8a078', 5, 3, (.5, 1, 1)) for q in (-1, 1)]; [g.box(q * .022 - .007, .262, .062, q * .022 + .007, .276, .068, 'black') for q in (-1, 1)]; [g.tube([(q * .05, .18, 0), (q * .10, .08, .02), (q * .11, -.02, .02)], [.020, .017, .020], 5, F, c) for q in (-1, 1)]; [g.tube([(q * .03, .07, 0), (q * .045, -.06, .01), (q * .045, -.16, .02)], [.024, .019, .022], 5, F, c) for q in (-1, 1)]
@prop('umbrella')
def _(g): n = 8; [g.poly([(0, .55, 0), (sin(2 * pi * i / n) * .55, .36, cos(2 * pi * i / n) * .55), (sin(2 * pi * (i + 1) / n) * .55, .36, cos(2 * pi * (i + 1) / n) * .55)][::k], [(.5, 1), (0, 0), (1, 0)][::k], 'cloth', '#2c3440') for i in range(n) for k in (1, -1)]; g.tube([(0, -.25, 0), (0, .58, 0)], .008, 5, 'metal')
@prop('stopwatch')
def _(g): 
    with g.at(0, 0, 0, 0, pi / 2): g.cyl(0, -.008, .008, 0, .035, n=12, mat='metal', tint='#c0b890')
    g.pic(0, 0, .010, .056, .056, 0, 'clock'); g.tube([(0, .035, 0), (0, .05, 0)], .007, 5, 'metal')
@prop('book_closed')
def _(g): g.box(-.09, 0, -.125, .09, .035, .125, 'cloth', '#5a1a1a'); g.box(-.085, .004, -.12, .092, .031, .12, 'plain', '#c8c0a8')
@prop('caution_mud')
def _(g): R = np.random.default_rng(2); [g._flat((R.random() - .5) * .5, .004 + i * .002, (R.random() - .5) * .5, .28 + R.random() * .3, .28 + R.random() * .3, R.random() * 6, 'blob', '#4a3420') for i in range(7)]
@prop('glow_card')
def _(g): g.pic(0, 0, 0, 1, 1, 0, 'glow', two=True)
@prop('swing_kid_seat')
def _(g): g.box(-.16, 0, -.28, .16, .05, .28, 'dark_plastic')
# ---------- what the story asks for on single days ----------
def tape(g, x0, x1, z, y, sag=.05, w=.075):
    n = 14; P_ = lambda i: (x0 + (x1 - x0) * i / n, y - sag * sin(pi * i / n) + .012 * sin(i * 2.1), z + .015 * sin(i * 1.7))
    for i in range(n):
        a, b = P_(i), P_(i + 1); c = '#e0b820' if i % 2 else '#26221a'
        for q in ((a, b), (b, a)): g.quad((q[0][0], q[0][1] - w / 2, q[0][2]), (q[1][0], q[1][1] - w / 2, q[1][2]), (q[1][0], q[1][1] + w / 2, q[1][2]), (q[0][0], q[0][1] + w / 2, q[0][2]), 'plain', c)
@prop('police_tape')
def _(g): tape(g, -1.3, 2.6, .02, 1.05); tape(g, -1.3, 2.6, .03, .72, .09)
@prop('rocket_door')
def _(g):
    """the bedroom wallpaper, grown over a door"""
    for s_ in (0, 1):
        with g.at(0, 0, 0, pi * s_): g.quad((-.75, 0, .035), (.75, 0, .035), (.75, 2.5, .035), (-.75, 2.5, .035), 'wp_ray')
    for x in (-.49, .43): g.box(x, 0, -.05, x + .06, 2.09, .075, 'wood_white', '#b8b4a8')
    g.box(-.49, 2.03, -.05, .49, 2.09, .075, 'wood_white', '#b8b4a8'); g.box(-.43, .01, .03, .43, 2.03, .058, 'wp_ray', '#e0e4f0'); g.sph(.34, 1.0, .09, .034, 'metal', '#c8a860', 8, 5)
@prop('umbrella_closed')
def _(g): g.tube([(0, 0, 0), (0, .06, 0), (0, .62, 0), (0, .66, 0)], [.008, .03, .045, .012], 8, 'cloth', '#1c1c22'); g.tube([(0, .66, 0), (0, .80, 0), (.03, .85, 0), (.07, .83, 0), (.075, .79, 0)], .011, 6, 'wood', '#6a4424')
@prop('shoebox')
def _(g): g.box(-.17, 0, -.11, .17, .11, .11, 'cloth', '#b0563a', skip='u'); g.quad((-.165, .02, .105), (.165, .02, .105), (.165, .02, -.105), (-.165, .02, -.105), 'plain', '#3a2a20'); g._flat(-.03, .10, 0, .24, .18, .1, 'drawing0'); g._flat(.05, .104, .02, .09, .10, -.4, 'photo_lake'); 
@prop('print_boot')
def _(g): g._flat(0, 0, 0, .13, .30, 0, 'print_boot')
@prop('print_sock')
def _(g): g._flat(0, 0, 0, .11, .26, 0, 'print_sock')
@prop('stuffing')
def _(g):
    R = np.random.default_rng(5)
    for i in range(34): a = R.random() * 6.3; d = .55 * R.random() ** .8; r = .012 + R.random() ** 2 * .034; g.sph(cos(a) * d, r * .3, sin(a) * d, r, 'cloth', ('#b8b2a2', '#a49c8a', '#c6c0b0')[i % 3], 5, 3, (1.2 + R.random(), .55, .8 + R.random() * .8))
    for i in range(3): a = i * 2.1; g.quad((cos(a) * .3 - .06, .012, sin(a) * .3 + .05), (cos(a) * .3 + .06, .012, sin(a) * .3 + .04), (cos(a) * .3 + .05, .02, sin(a) * .3 - .05), (cos(a) * .3 - .05, .015, sin(a) * .3 - .04), 'fur')
@prop('camera_ground')
def _(g): g.box(-.075, 0, -.04, .075, .09, .03, 'dark_plastic'); g.box(-.03, .09, -.03, .03, .115, .02, 'dark_plastic'); g.box(-.075, .068, -.041, .075, .09, .031, 'metal', '#a0a0a0'); g.tube([(0, .045, .03), (0, .045, .085)], [.033, .030], 9, 'dark_plastic'); g.tube([(0, .045, .078), (0, .045, .087)], .023, 9, 'glass' if False else 'black'); g.tube([(-.075, .07, 0), (-.16, .012, .05), (-.13, .01, .16), (.04, .01, .19), (.12, .012, .08), (.075, .07, 0)], .006, 4, 'cloth', '#3a2a1c')
@prop('radio_dial')
def _(g): g.box(-.11, -.035, -.02, .11, .035, 0, 'dark_plastic'); g.quad((-.07, -.006, .002), (.07, -.006, .002), (.07, .026, .002), (-.07, .026, .002), 'dial', fit=True); [g.tube([(x, -.020, 0), (x, -.020, .018)], .012, 8, 'metal', '#8a8a8a') for x in (-.09, .09)]; [g.box(-.05 + i * .024, -.028, 0, -.032 + i * .024, -.014, .008, 'metal') for i in range(5)]
@prop('bowl_cereal')
def _(g):
    g.cyl(0, 0, .022, 0, .035, .04, 10, 'plain', '#d8d4c4'); g.cyl(0, .02, .065, 0, .04, .085, 12, 'plain', '#d8d4c4', cap='', open_=True) if True else None; g.cyl(0, .02, .056, 0, .038, .076, 12, 'milk' if False else 'plain', '#e8e4d6'); R = np.random.default_rng(2)
    for i in range(26): a = R.random() * 6.3; d = .062 * R.random() ** .5; g.sph(cos(a) * d, .058, sin(a) * d, .0085, 'plain', ('#c88a3a', '#b0702a', '#d8a04c')[i % 3], 5, 3)
    g.tube([(.03, .062, .02), (.13, .10, .06)], .005, 5, 'metal')
@prop('army_truck')
def _(g):
    """front looks along -z, like the sedan and the bus"""
    G_, D_, C_ = '#4a5238', '#343a28', '#5c5c42'; g.box(-1.05, .62, -3.3, 1.05, .80, 3.4, 'metal', D_); g.bevel(-.85, .80, -3.45, .85, 1.52, -2.15, .12, 'plain', G_); g.box(-1.12, .66, -3.25, -.80, 1.06, -2.2, 'plain', G_); g.box(.80, .66, -3.25, 1.12, 1.06, -2.2, 'plain', G_); g.quad((.5, .92, -3.46), (-.5, .92, -3.46), (-.5, 1.42, -3.46), (.5, 1.42, -3.46), 'grille', '#8a8a78', fit=True)
    [g.cyl(x, 1.02, 1.24, -3.47, .11, .11, 8, 'lamp_glow', '#ffe8b0') for x in ()]; [g.tube([(x, 1.12, -3.44), (x, 1.12, -3.50)], .11, 9, 'lamp_glow', '#fff0c8') for x in (-.68, .68)]; g.box(-1.15, .52, -3.62, 1.15, .72, -3.48, 'metal', D_)
    g.box(-1.02, .80, -2.15, 1.02, 1.50, -1.0, 'plain', G_); g.box(-1.0, 1.50, -1.10, 1.0, 2.25, -1.0, 'plain', G_); g.box(-1.02, 2.22, -2.10, 1.02, 2.30, -.98, 'plain', G_)
    for s_ in (-1, 1): g.tube([(s_ * .98, 1.5, -2.12), (s_ * .96, 2.24, -1.95)], .035, 4, 'plain', G_); g.box(s_ * 1.0 - .02, 1.5, -1.95, s_ * 1.0 + .02, 2.24, -1.12, 'carglass'); g.box(s_ * 1.03 - .012, 1.05, -1.85, s_ * 1.03 + .012, 1.32, -1.60, 'plain', '#c8c4b0')
    g.quad((.94, 1.5, -2.13), (-.94, 1.5, -2.13), (-.93, 2.23, -1.97), (.93, 2.23, -1.97), 'carglass')
    g.box(-1.15, .80, -.90, 1.15, 1.42, 3.45, 'wood', '#6a7050', skip='u'); n = 8; T_ = [(sin(-pi / 2 + pi * i / n) * 1.16, 1.42 + .5 + cos(-pi / 2 + pi * i / n) * .75) for i in range(n + 1)]; T_ = [(-1.16, 1.42)] + T_ + [(1.16, 1.42)]
    for i in range(len(T_) - 1): (xa, ya), (xb, yb) = T_[i], T_[i + 1]; g.quad((xa, ya, 3.45), (xb, yb, 3.45), (xb, yb, -.9), (xa, ya, -.9), 'cloth', C_); g.quad((xb, yb, 3.45), (xa, ya, 3.45), (xa, ya, -.9), (xb, yb, -.9), 'black')
    g.poly([(x, y, -.9) for x, y in T_], [(x, y) for x, y in T_], 'cloth', C_); g.poly([(x, y, -.88) for x, y in T_[::-1]], [(x, y) for x, y in T_], 'black')
    for nme, z in (('wheel_f', -2.72), ('wheel_m', 1.35), ('wheel_b', 2.60)):
        with g.part(nme, 0, .50, z):
            for s_ in (-1, 1): g.tube([(s_ * .78, 0, 0), (s_ * 1.10, 0, 0)], .50, 12, 'dark_plastic', '#8a8a8a'); g.tube([(s_ * 1.09, 0, 0), (s_ * 1.12, 0, 0)], .24, 8, 'metal', C_)
@prop('hand_rake')
def _(g):
    with g.at(0, .32, 0, 0, -.5): rake(g, 1.7) if False else None
    with g.at(0, 0, 0, 0, pi - .35):
        with g.at(0, -.55, 0): rake(g, 1.7)
@prop('hand_mop')
def _(g):
    with g.at(0, 0, 0, 0, pi - .35): g.tube([(0, -1.1, 0), (0, .6, 0)], .014, 6, 'wood', '#a09880'); g.box(-.10, -1.16, -.03, .10, -1.08, .03, 'metal'); [g.tube([(x * .018, -1.12, .02 * (x % 2)), (x * .03, -1.32, .05 * (x % 3 - 1)), (x * .036, -1.40, .11 * (x % 3 - 1))], .012, 4, 'cloth', '#a8a08c') for x in range(-6, 7)]
@prop('light_cone')
def _(g):
    """what a guard's torch does to the dust: one sheet, nine metres long, along +z; the game keeps it turned to the player"""
    n = 10; w = lambda k: .04 + 2.2 * k; z = lambda k: .1 + 8.9 * k
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for q in (-1, 1): u = .5 + q * .5; P_ = [(0, 0, z(a)), (q * w(a), 0, z(a)), (q * w(b), 0, z(b)), (0, 0, z(b))]; U_ = [(.5, 1 - a), (u, 1 - a), (u, 1 - b), (.5, 1 - b)]; g.poly(P_ if q > 0 else P_[::-1], U_ if q > 0 else U_[::-1], 'light_cone')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; names = [n for n in (P if not a or '/' in a[0] else a)]
    if a and '/' in a[0]: i, n = map(int, a[0].split('/')); names = sorted(P)[i::n]
    import contextlib, io, bpy
    for n in names: f, sub, kw = P[n]; g = geo.Geo(n, sub=sub); f(g); g.export(os.path.join(OUT, n + '.fbx'), ao=.6, rays=14, sky=0 if n.startswith('vm_') else 1, **kw); j = os.path.join(OUT, n + '.json'); os.path.exists(j) and os.remove(j)
    if 'sheet' in a: pass
