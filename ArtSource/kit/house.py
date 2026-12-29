"""Buildings from a plan: rooms, openings and outside skins. Walls are .12 thick; every opening gets jambs, casing, colliders."""
import math; from math import pi
import props as K
T = .06
def on(o, axis, line, a, b): return o['axis'] == axis and abs(o['line'] - line) < .01 and a - .01 <= o['c'] <= b + .01
def O(axis, line, c, w, y0=0, y1=2.05, kind='door', **k): return dict(axis=axis, line=line, c=c, w=w, y0=y0, y1=y1, kind=kind, **k)
def hole(o): return (o['c'], o['w'], o['y0'], o['y1'])
def room(g, x0, z0, x1, z1, H, ops, wall, floor, ceil='ceiling', wt=None, ft=None, ct=None, base='wood_white', bt='#a8a294', dado=None, y=0, walls='nswe'):
    ins = [('n', 'x', x0, x1, z0 + T, 1, z0), ('s', 'x', x0, x1, z1 - T, -1, z1), ('w', 'z', z0, z1, x0 + T, 1, x0), ('e', 'z', z0, z1, x1 - T, -1, x1)]
    for k, ax, a, b, c, sd, line in ins:
        if k not in walls: continue
        hs = [o for o in ops if on(o, ax, line, a, b)]; g.wall(ax, a + T, b - T, c, y, y + H, sd, wall, [hole(o) for o in hs], wt)
        if base:
            x = a + T
            for o in sorted([o for o in hs if o['y0'] < .1], key=lambda o: o['c']) + [None]:
                e = b - T if o is None else o['c'] - o['w'] / 2 - .07
                if e > x + .02: lo, hi = min(c, c + sd * .016), max(c, c + sd * .016); g.box(*((x, y, lo, e, y + .11, hi) if ax == 'x' else (lo, y, x, hi, y + .11, e)), base, bt, skip='d')
                if o: x = o['c'] + o['w'] / 2 + .07
        if dado:
            x = a + T
            for o in sorted([o for o in hs if o['y0'] < .95], key=lambda o: o['c']) + [None]:
                e = b - T if o is None else o['c'] - o['w'] / 2 - .07
                if e > x + .02: lo, hi = min(c, c + sd * .012), max(c, c + sd * .012); g.box(*((x, y + .1, lo, e, y + .92, hi) if ax == 'x' else (lo, y + .1, x, hi, y + .92, e)), *dado, skip='d')
                if o: x = o['c'] + o['w'] / 2 + .07
    if floor: g.quad((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), floor, ft)
    if ceil: g.quad((x0, y + H, z0), (x1, y + H, z0), (x1, y + H, z1), (x0, y + H, z1), ceil, ct)
def casing(g, o, side, mat='wood_white', tint='#a8a294', w=.07, d=.018):
    c0 = o['line'] + side * T; lo, hi = min(c0, c0 + side * d), max(c0, c0 + side * d); a, b, y0, y1 = o['c'] - o['w'] / 2, o['c'] + o['w'] / 2, o['y0'], o['y1']; B = lambda u0, v0, u1, v1: g.box(*((u0, v0, lo, u1, v1, hi) if o['axis'] == 'x' else (lo, v0, u0, hi, v1, u1)), mat, tint)
    B(a - w, y0, a, y1 + w); B(b, y0, b + w, y1 + w); B(a, y1, b, y1 + w)
    if y0 > .1: lo, hi = min(c0, c0 + side * .06), max(c0, c0 + side * .06); B(a - w, y0 - .05, b + w, y0)
def openings(g, ops, jamb='wood_white', jt='#a8a294', door='door_wood', glass=True):
    for o in ops:
        l = o['line']; g.reveal(o['axis'], o['c'], o['w'], o['y0'], o['y1'], l - T, l + T, o.get('jamb', jamb), o.get('jt', jt), sill=o['y0'] > .05)
        if o.get('trim', True):
            for s in (-1, 1): casing(g, o, s, o.get('jamb', jamb), o.get('jt', jt))
        if o['kind'] == 'window':
            K.windowframe(g, o['axis'], o['c'], o['w'], o['y0'], o['y1'], l, cross=o.get('cross', True)) if glass else None
        if o['kind'] == 'door' and o.get('name'): x, z = (o['c'], l) if o['axis'] == 'x' else (l, o['c']); g.door(o['name'], x, z, o['axis'], o['w'], o['y1'], o.get('mat', door), o.get('hinge', -1), 0, o.get('swing', 1), auto=o.get('auto', True), locked=o.get('locked', False), more=o.get('more'))
def solids(g, ops, lines, H=2.6):
    """colliders along wall lines, broken where there is a door"""
    for ax, line, a, b in lines:
        x = a
        for o in sorted([o for o in ops if on(o, ax, line, a, b) and o['y0'] < .3], key=lambda o: o['c']) + [None]:
            e = b if o is None else o['c'] - o['w'] / 2
            if e > x + .02: g.solid(*((x, line - .08, e, line + .08) if ax == 'x' else (line - .08, x, line + .08, e)), 0, H)
            if o: x = o['c'] + o['w'] / 2
def skin(g, ax, a, b, line, side, ops, mat, y0=0, y1=2.6, tint=None, base='foundation'):
    hs = [hole(o) for o in ops if on(o, ax, line, a, b)]; g.wall(ax, a, b, line + side * T, y0, y1, side, mat, hs, tint)
    if base and y0 <= 0:
        x = a
        for o in sorted([o for o in ops if on(o, ax, line, a, b) and o['y0'] < .3], key=lambda o: o['c']) + [None]:
            e = b if o is None else o['c'] - o['w'] / 2 - .07; c = line + side * T; lo, hi = min(c, c + side * .03), max(c, c + side * .03)
            if e > x + .02: g.box(*((x, 0, lo, e, .28, hi) if ax == 'x' else (lo, 0, x, hi, .28, e)), base, '#a0a0a0', skip='d')
            if o: x = o['c'] + o['w'] / 2 + .07
def corners(g, pts, y0, y1, mat='wood_white', tint='#a8a294', w=.10):
    for x, z in pts: g.box(x - w, y0, z - w, x + w, y1, z + w, mat, tint, skip='d')
def gable(g, x0, z0, x1, z1, y, h, axis='x', over=.35, roof='shingle', rt=None, wall='siding', wt=None, t=.10, fascia='wood_white', ends=True):
    """ridge along 'axis'"""
    if axis == 'x':
        zm = (z0 + z1) / 2; k = h / ((z1 - z0) / 2); e = over; a, b = x0 - over, x1 + over; ye = y - k * e
        for s in (-1, 1):
            ze = z0 - e if s < 0 else z1 + e
            P = [(a, ye, ze), (b, ye, ze), (b, y + h, zm), (a, y + h, zm)] if s > 0 else [(b, ye, ze), (a, ye, ze), (a, y + h, zm), (b, y + h, zm)]
            L = math.hypot(h, (z1 - z0) / 2) + e; q = (b - a) / 2.4; v = L / 2.4; up = lambda p, d=t: (p[0], p[1] + d, p[2]); g.quad(*[up(p) for p in P], roof, rt, uv=[(0, 0), (q, 0), (q, v), (0, v)]); g.quad(P[1], P[0], P[3], P[2], 'wood_white', '#807c70')
            g.quad(P[0], P[1], up(P[1]), up(P[0]), fascia, '#a8a294'); g.quad(P[1], P[2], up(P[2]), up(P[1]), fascia, '#a8a294'); g.quad(P[3], P[0], up(P[0]), up(P[3]), fascia, '#a8a294')
        if ends:
            for x, s in ((x0 - T, -1), (x1 + T, 1)): q = [(x, y, z0 - T), (x, y, z1 + T), (x, y + h, zm)] if s < 0 else [(x, y, z1 + T), (x, y, z0 - T), (x, y + h, zm)]; g.poly(q, [(p[2] / 1.7, p[1] / 1.7) for p in q], wall, wt)
    else:
        with g.at((x0 + x1) / 2, 0, (z0 + z1) / 2, pi / 2): w, d = (z1 - z0) / 2, (x1 - x0) / 2; gable(g, -w, -d, w, d, y, h, 'x', over, roof, rt, wall, wt, t, fascia, ends)
def upwin(g, x, y, z, ry, w=1.0, h=1.25, mat='win_dark', shutters=True, name=None):
    with g.at(x, y, z, ry):
        g.box(-w / 2 - .07, -h / 2 - .07, 0, w / 2 + .07, h / 2 + .07, .03, 'wood_white', '#a8a294', skip='n')
        if name:
            with g.part(name, 0, 0, .034): g.quad((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), mat, fit=True, sub=9)
        else: g.quad((-w / 2, -h / 2, .034), (w / 2, -h / 2, .034), (w / 2, h / 2, .034), (-w / 2, h / 2, .034), mat, fit=True, sub=9)
        g.box(-w / 2 - .1, -h / 2 - .11, 0, w / 2 + .1, -h / 2 - .06, .08, 'wood_white', '#a8a294')
        if shutters:
            for s in (-1, 1): a = s * (w / 2 + .24); g.box(a - .15, -h / 2 - .04, 0, a + .15, h / 2 + .04, .035, 'corrugated', '#26302a', skip='n')
