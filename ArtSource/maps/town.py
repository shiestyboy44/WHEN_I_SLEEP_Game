"""Halbrook: Maple Court, Route 9, the strip, the church, the police station, the gas station and the woods."""
from math import pi, sin, cos, atan2, hypot
import numpy as np, props as K, mercer as Me, strip as St
from house import O, room, openings, solids, skin, gable, upwin, corners
X0, X1, Z0, Z1 = -80, 92, -128, 128; SX, SZ = 72, 88; ZP = 122  # the hillsides start here; Route 9 goes into them
LEAF = [[2.8, 15.3], [6.2, 17.6], [13.4, 14.6], [14.4, 17.7]]
PATHS = [[(10.6, -10), (14, -25), (20, -44)], [(20, -44), (32, -42), (41, -40)], [(14, -25), (-10, -50), (-38, -66)], [(-10, -50), (-10, -92), (-10, -106)]]
def tiles(g, rects, step=4.0, y=None):
    """cover the bounds with the first rect that contains each cell; nothing overlaps, so nothing flickers"""
    y = y or {}; xs = sorted({X0, X1} | {r[i] for r in rects for i in (0, 2) if X0 <= r[i] <= X1}); zs = sorted({Z0, Z1} | {r[i] for r in rects for i in (1, 3) if Z0 <= r[i] <= Z1}); cell = {}
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2; cell[i, j] = next((r[4] for r in rects if r[0] < cx < r[2] and r[1] < cz < r[3]), 'grass')
    def edge(i, j, di, dj):
        a, b = cell[i, j], cell.get((i + di, j + dj), 'grass'); ha, hb = y.get(a, 0), y.get(b, 0)
        if ha >= hb: return
        lo, hi = ha - .01, hb
        if di: x = xs[i + (di > 0)]; q = [(x, lo, zs[j]), (x, lo, zs[j + 1]), (x, hi, zs[j + 1]), (x, hi, zs[j])]; q = q if di < 0 else [q[1], q[0], q[3], q[2]]
        else: z = zs[j + (dj > 0)]; q = [(xs[i], lo, z), (xs[i + 1], lo, z), (xs[i + 1], hi, z), (xs[i], hi, z)]; q = q if dj < 0 else [q[1], q[0], q[3], q[2]]
        g.quad(*q, 'concrete', '#8a867c', sub=4)
    [edge(i, j, *d) for i in range(len(xs) - 1) for j in range(len(zs) - 1) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    done = set()
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            if (i, j) in done: continue
            m = cell[i, j]; e = i
            while e + 1 < len(xs) - 1 and cell[e + 1, j] == m and (e + 1, j) not in done: e += 1
            f = j
            while f + 1 < len(zs) - 1 and all(cell[k, f + 1] == m and (k, f + 1) not in done for k in range(i, e + 1)): f += 1
            done |= {(a, b) for a in range(i, e + 1) for b in range(j, f + 1)}
            if m: h = y.get(m, 0); g.quad((xs[i], h, zs[f + 1]), (xs[e + 1], h, zs[f + 1]), (xs[e + 1], h, zs[j]), (xs[i], h, zs[j]), m, sub=step)
    g.noao = True; g.quad((X0, -.10, Z1), (X1, -.10, Z1), (X1, -.10, Z0), (X0, -.10, Z0), 'concrete', '#6e6a60', sub=16); g.noao = False  # whatever a seam lets through is this, never the sky
def near(x, z, pts):
    d = 1e9
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]): L = (bx - ax) ** 2 + (bz - az) ** 2; t = max(0, min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / L)); d = min(d, hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)))
    return d
def ribbon(g, pts, w, mat, y=.02, seed=0, tint=None):
    R = np.random.default_rng(seed); P = []
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]): n = max(1, int(hypot(bx - ax, bz - az) / 1.6)); P += [(ax + (bx - ax) * i / n, az + (bz - az) * i / n) for i in range(n)]
    P.append(pts[-1]); E = []; L = 0
    for i, (x, z) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = np.array([b[0] - a[0], b[1] - a[1]]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); L += hypot(x - P[i - 1][0], z - P[i - 1][1]) if i else 0; q = w / 2 * (1 + .22 * (R.random(2) - .5)); E.append(((x + n[0] * q[0], z + n[1] * q[0]), (x - n[0] * q[1], z - n[1] * q[1]), L))
    for (a0, b0, l0), (a1, b1, l1) in zip(E[:-1], E[1:]): g.quad((b0[0], y, b0[1]), (a0[0], y, a0[1]), (a1[0], y, a1[1]), (b1[0], y, b1[1]), mat, uv=[(0, l0 / 2.6), (w / 2.6, l0 / 2.6), (w / 2.6, l1 / 2.6), (0, l1 / 2.6)], sub=1.7, tint=tint)
def neighbor(g, name, x0, x1, z0, z1, south, num, tint, two, dx, door='door_red', roof='#a09890', porch=True, parts=None, chimney=True, extra=True):
    """a lived-in outside: skins, windows that can be lit, dark or watched, porch, garden"""
    s = 1 if south else -1; zf = z1 if south else z0; H = 5.4 if two else 2.9; U = []; ry = 0 if south else pi
    for ax, a, b, l, sd in (('x', x0 - .06, x1 + .06, z1, 1), ('x', x0 - .06, x1 + .06, z0, -1), ('z', z0 - .06, z1 + .06, x0, -1), ('z', z0 - .06, z1 + .06, x1, 1)): skin(g, ax, a, b, l, sd, U, 'siding', 0, H, tint)
    corners(g, [(x0, z0), (x1, z0), (x0, z1), (x1, z1)], 0, H); gable(g, x0, z0, x1, z1, H, 2.6 if two else 2.3, 'x', .4, rt=roof, wt=tint)
    if two: g.box(x0 - .1, 2.72, zf + (0 if s > 0 else -.1), x1 + .1, 2.86, zf + (.1 if s > 0 else 0), 'wood_white', '#a8a294')
    n = max(2, round((x1 - x0) / 3.2)); xs = [x0 + (x1 - x0) * (i + .5) / n for i in range(n)]; spots = [(x, y) for y in ((1.55, 4.15) if two else (1.55,)) for x in xs if y > 2 or abs(x - dx) > 1.3]
    for x, y in spots:
        with g.at(x, y, zf + s * .06, ry): g.box(-.57, -.72, 0, .57, .72, .03, 'wood_white', '#a8a294', skip='n'); g.box(-.62, -.76, 0, .62, -.68, .09, 'wood_white', '#a8a294'); [g.box(q * .76 - .16, -.68, 0, q * .76 + .16, .68, .035, 'corrugated', '#30383a' if num % 2 else '#4a2a24', skip='n') for q in (-1, 1)]
    with g.part((parts or '') + 'win_' + name, 0, 0, 0, kind='housewin', house=name):
        for x, y in spots: g.pic(x, y, zf + s * .094, 1.0, 1.3, ry, 'win_curtain')
    for x in (xs[0], xs[-1]): upwin(g, x, 4.15 if two else 1.55, (z0 - .06) if south else (z1 + .06), pi if south else 0, mat='win_dark', shutters=False)
    for q, x in ((-1, x0 - .06), (1, x1 + .06)): upwin(g, x, 1.6, (z0 + z1) / 2, q * pi / 2, mat='win_curtain', shutters=False)
    with g.at(dx, 0, zf + s * .06, ry):
        g.box(-.62, .12, 0, .62, 2.36, .04, 'wood_white', '#a8a294', skip='n'); g.quad((-.48, .14, .045), (.48, .14, .045), (.48, 2.24, .045), (-.48, 2.24, .045), door, fit=True, sub=1.2); g.knob(.39, 1.10, .045, 1); g.pic(.82, 1.62, .04, .26, .16, 0, 'plain', '#2a2a26'); g.text(.82, 1.62, .045, .10, str(num), 0, '#d8c890')
        if porch: g.box(-1.5, 0, 0, 1.5, .14, 1.7, 'wood_grey', '#8a8070'); g.box(-.8, 0, 1.7, .8, .07, 2.05, 'concrete'); [g.box(q * 1.38 - .06, .14, 1.52, q * 1.38 + .06, 2.45, 1.64, 'wood_white', '#a8a294', solid=True) for q in (-1, 1)]; g.box(-1.55, 2.45, 0, 1.55, 2.58, 1.75, 'wood_white', '#a8a294'); g.hull4([(-1.7, 2.58, 1.9), (1.7, 2.58, 1.9), (1.7, 2.58, 0), (-1.7, 2.58, 0)], [(-1.7, 3.05, .02), (1.7, 3.05, .02), (1.7, 3.05, 0), (-1.7, 3.05, 0)], 'shingle', roof); g.quad((-.4, .152, 1.2), (.4, .152, 1.2), (.4, .152, .7), (-.4, .152, .7), 'carpet_brown', '#6a6050')
        for x in (-2.6, 2.6):
            with g.at(x, 0, .62): K.bush(g, 1.6, .75 + .1 * (num % 3), .8, '#a0a8a0') if x0 < dx + (x if south else -x) < x1 else None
    if chimney: cx = x0 + (x1 - x0) * .28; g.box(cx - .35, H + .8, (z0 + z1) / 2 - .32, cx + .35, H + 3.4, (z0 + z1) / 2 + .32, 'brick'); g.box(cx - .42, H + 3.4, (z0 + z1) / 2 - .39, cx + .42, H + 3.52, (z0 + z1) / 2 + .39, 'concrete')
    if extra: g.solid(x0, z0, x1, z1, 0, 3.5); wz = 19.6 if south else 28.9; g.at
    g.light('porch_' + name, dx, 2.2, zf + s * 1.3, '#ffd090', .8, 6, kind='night') if porch else None
def ruin(g, x0, x1, z0, z1):
    """what is left of the Muldoon house after the fire"""
    R = np.random.default_rng(3); blk = '#3a3430'
    g.quad((x0, .03, z1), (x1, .03, z1), (x1, .03, z0), (x0, .03, z0), 'leafpile', '#2a2624')
    for ax, a, b, l, sd in (('x', x0, x1, z1, 1), ('x', x0, x1, z0, -1), ('z', z0, z1, x0, -1), ('z', z0, z1, x1, 1)):
        n = int((b - a) / .8)
        for i in range(n):
            u0, u1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; h0, h1 = [max(.3, 1.3 + 1.9 * abs(sin(u * 1.7 + l)) + R.random() * .5) for u in (u0, u1)]
            for f in (1, -1): P = [(u0, 0), (u1, 0), (u1, h1), (u0, h0)]; P = P if (sd * f > 0) == (ax == 'x') else [P[1], P[0], P[3], P[2]]; c = l + sd * f * .05; g.quad(*[(u, y, c) if ax == 'x' else (c, y, u) for u, y in P], 'siding' if f > 0 else 'wood_dark', blk)
    for i in range(14): x, z = x0 + 1 + R.random() * (x1 - x0 - 2), z0 + 1 + R.random() * (z1 - z0 - 2); L = 1.5 + R.random() * 3; a = R.random() * 6; g.tube([(x, .1, z), (x + cos(a) * L, .3 + R.random() * 2.2, z + sin(a) * L)], .07, 4, 'wood_dark', '#2c2826')
    g.box(x0 + 3, 0, z0 + 4, x0 + 3.8, 6.2, z0 + 4.8, 'brick', '#5a4a44'); 
    with g.at(x1 - 3, 0, z0 + 3): g.box(-.4, 0, -.3, .4, .9, .3, 'rust', '#6a5a50')
    with g.at(x0 + 6, 0, z1 - 3, .4): g.box(-.8, .1, -.4, .8, .5, .4, 'couch', '#2a2624')
def police_tape(g, x0, z0, x1, z1):
    L = hypot(x1 - x0, z1 - z0); a = atan2(-(z1 - z0), x1 - x0)
    with g.at(x0, 0, z0, a): [g.box(L * i / 4 - .03, 0, -.03, L * i / 4 + .03, 1.1, .03, 'wood') for i in range(5)]; g.quad((0, .85, .035), (L, .85, .035), (L, .95, .035), (0, .95, .035), 'plain', '#c8a820'); g.quad((L, .85, -.035), (0, .85, -.035), (0, .95, -.035), (L, .95, -.035), 'plain', '#c8a820')
def shelter(g, name, x, z, east, sign=True):
    """a bus stop you cannot miss: lit shelter, bench, sign, letters on the road"""
    ry = -pi / 2 if not east else pi / 2; x = x - .25 if not east else x + .25
    with g.at(x, 0, z, -ry):
        g.box(-1.6, 0, -.70, 1.6, .05, .55, 'concrete', '#a0a090'); [g.box(q * 1.52 - .04, 0, p - .04, q * 1.52 + .04, 2.35, p + .04, 'metal', '#3e4a42') for q in (-1, 1) for p in (-.62, .45)]; g.box(-1.66, 2.35, -.78, 1.66, 2.47, .75, 'metal', '#3e4a42'); g.box(-1.5, 1.95, -.66, 1.5, 2.05, -.60, 'metal', '#3e4a42'); g.pic(0, 1.2, -.62, 3.0, 1.5, 0, 'glass', two=True); g.box(-1.5, .30, -.65, 1.5, .42, -.59, 'metal', '#3e4a42'); [g.pic(q * 1.52, 1.2, -.08, 1.0, 1.5, pi / 2, 'glass', two=True) for q in (-1, 1)]
        g.box(-.5, 2.29, -.2, .5, 2.35, .1, 'lamp_glow', '#fff0c8'); 
        with g.at(0, 0, -.36): K.benchseat(g, 2.2, '#8a6a44')
        g.box(-1.1, 2.47, .66, 1.1, 2.83, .74, 'metal', '#2c3830'); g.quad((-1.05, 2.50, .745), (1.05, 2.50, .745), (1.05, 2.80, .745), (-1.05, 2.80, .745), 'plain', '#c8a02c'); g.text(0, 2.65, .75, .17, 'BUS STOP', 0, '#1c1a14'); g.pic(.95, 1.35, -.60, .5, .7, 0, 'sign_route'); g.pic(-.9, 1.35, -.60, .45, .62, 0, 'poster_missing')
        with g.at(1.95, 0, .5): K.busstop(g, False)
        g.solid(-1.6, -.72, 1.6, -.58, 0, 2.3); g.light(name, 0, 2.2, .1, '#ffe8b0', 1.1, 7, kind='night'); g.light(name + '_d', 0, 2.2, .1, '#ffe8b0', .25, 5, kind='always')
    g.anchor(name, x, z, 1.1, 2.6); lane = 56.3 if east else 51.7; g.flat_text = None
    with g.at(lane, -.038, z, pi / 2 if east else -pi / 2, -pi / 2): g.text(0, 0, 0, .9, 'BUS', 0, '#b8b090'); g.text(0, -1.1, 0, .5, 'STOP', 0, '#b8b090')
def church(g):
    x0, x1, z0, z1 = 62, 72, 44, 57; H = 4.6; W = '#ccc8ba'
    for ax, a, b, l, sd in (('x', x0, x1, z1, 1), ('x', x0, x1, z0, -1), ('z', z0, z1, x0, -1), ('z', z0, z1, x1, 1)): skin(g, ax, a - .06, b + .06, l, sd, [], 'siding', 0, H, W)
    gable(g, x0, z0, x1, z1, H, 5.2, 'x', .4, wt=W); corners(g, [(x0, z0), (x1, z0), (x0, z1), (x1, z1)], 0, H)
    for x in (64.6, 67.2, 69.8):
        for z, r in ((z1 + .06, 0), (z0 - .06, pi)):
            with g.at(x, 2.5, z, r): g.box(-.55, -1.15, 0, .55, 1.0, .06, 'wood_white', '#a8a294', skip='n'); g.poly([(-.55, 1.0, .06), (.55, 1.0, .06), (0, 1.6, .06)], [(0, 0), (1, 0), (.5, .5)], 'wood_white', '#a8a294'); g.quad((-.43, -1.05, .065), (.43, -1.05, .065), (.43, .95, .065), (-.43, .95, .065), 'stained', fit=True, sub=9); g.poly([(-.43, .95, .065), (.43, .95, .065), (0, 1.42, .065)], [(0, .75), (1, .75), (.5, 1)], 'stained')
    tx0, tx1, tz0, tz1 = 59.6, 62, 49.3, 51.7
    for ax, a, b, l, sd in (('x', tx0, tx1, tz1, 1), ('x', tx0, tx1, tz0, -1), ('z', tz0, tz1, tx0, -1), ('z', tz0, tz1, tx1, 1)): skin(g, ax, a - .06, b + .06, l, sd, [], 'siding', 0, 8.8, W)
    corners(g, [(tx0, tz0), (tx1, tz0), (tx0, tz1), (tx1, tz1)], 0, 8.8); g.box(tx0 - .25, 8.8, tz0 - .25, tx1 + .25, 9.05, tz1 + .25, 'wood_white', '#a8a294'); cx, cz = (tx0 + tx1) / 2, (tz0 + tz1) / 2
    for sx in (-1, 1): [g.box(cx + sx * .95 - .12, 9.05, cz + sz * .95 - .12, cx + sx * .95 + .12, 10.7, cz + sz * .95 + .12, 'wood_white', '#a8a294') for sz in (-1, 1)]
    g.lathe([(.42, 9.35), (.38, 9.6), (.22, 9.95), (.05, 10.05)], 8, 'metal', '#7a6a3a', cx, cz); g.box(cx - 1.2, 10.7, cz - 1.2, cx + 1.2, 10.85, cz + 1.2, 'wood_white', '#a8a294'); g.hull4([(cx - 1.2, 10.85, cz + 1.2), (cx + 1.2, 10.85, cz + 1.2), (cx + 1.2, 10.85, cz - 1.2), (cx - 1.2, 10.85, cz - 1.2)], [(cx - .04, 17, cz + .04), (cx + .04, 17, cz + .04), (cx + .04, 17, cz - .04), (cx - .04, 17, cz - .04)], 'shingle', '#807a74'); g.box(cx - .04, 17, cz - .04, cx + .04, 18.3, cz + .04, 'metal', '#a8a08a'); g.box(cx - .04, 17.75, cz - .32, cx + .04, 17.83, cz + .32, 'metal', '#a8a08a')
    with g.at(tx0 - .06, 0, 50.5, -pi / 2): g.box(-.95, 0, 0, .95, 2.75, .08, 'wood_white', '#a8a294', skip='n'); [g.quad((q * .42 - .4, .16, .085), (q * .42 + .4, .16, .085), (q * .42 + .4, 2.55, .085), (q * .42 - .4, 2.55, .085), 'door_wood', fit=True, sub=1.2) for q in (-1, 1)]; [g.knob(q * .10, 1.2, .085, 1, long=True) for q in (-1, 1)]; g.pic(0, 3.9, .02, .9, 1.3, 0, 'stained'); [g.box(-1.3 + i * .1, 0, .08, 1.3 - i * .1, .14 - i * .0 if i == 0 else .14 * (1), 1.2 - i * .4, 'concrete') for i in range(1)]
    g.solid(x0, z0, x1, z1, 0, 5); g.solid(tx0, tz0, tx1, tz1, 0, 5); g.light('church', 59.0, 3.0, 50.5, '#ffd8a0', .9, 7, kind='night'); g.box(59.38, 2.95, 50.38, 59.54, 3.2, 50.62, 'lamp_glow', '#ffd8a0'); g.anchor('church_door', 59.6, 50.5, 1.2, 2.2)
    with g.at(60.6, 0, 46.2, -pi / 2): [g.box(q * .85 - .06, 0, -.06, q * .85 + .06, 1.7, .06, 'wood_white', '#a8a294') for q in (-1, 1)]; g.box(-.85, .65, -.05, .85, 1.6, .05, 'wood_white', '#a8a294'); g.pic(0, 1.13, .055, 1.6, .85, 0, 'sign_church'); g.solid(-.9, -.1, .9, .1, 0, 1.6)
    K.picket(g, 60.0, 42.2, 74, 42.2); K.picket(g, 60.0, 59.2, 74, 59.2)
    R = np.random.default_rng(8)
    for i in range(16):
        x, z = 75.6 + (i % 4) * 2.3, 44.6 + (i // 4) * 3.4
        with g.at(x, 0, z, -pi / 2 + (R.random() - .5) * .2, (R.random() - .5) * .16, (R.random() - .5) * .16): stone(g, i)
        g.solid(x - .15, z - .35, x + .15, z + .35, 0, 1)
def stone(g, i):
    c = ('#7a786c', '#6a6a64', '#86826f')[i % 3]; w, h = .33 + .04 * (i % 2), .75 + .1 * (i % 3); g.box(-w - .06, -.05, -.12, w + .06, .10, .14, 'concrete', c)
    if i % 5 == 4: g.box(-.07, .1, -.06, .07, 1.3, .06, 'concrete', c); g.box(-.32, .85, -.06, .32, 1.0, .06, 'concrete', c)
    else: g.box(-w, .1, -.07, w, h, .07, 'concrete', c, skip='u'); g.hull4([(-w, h, .07), (w, h, .07), (w, h, -.07), (-w, h, -.07)], [(-w * .5, h + .17, .07), (w * .5, h + .17, .07), (w * .5, h + .17, -.07), (-w * .5, h + .17, -.07)], 'concrete', c); [g.box(-w * .6, h * .55 + k * .09, .071, w * (.6 - .15 * k), h * .55 + k * .09 + .035, .075, 'plain', '#34322c') for k in range(3)]
def police(g):
    x0, x1, z0, z1, H = 62, 71, 70, 80, 3.7
    for ax, a, b, l, sd in (('x', x0, x1, z1, 1), ('x', x0, x1, z0, -1), ('z', z0, z1, x0, -1), ('z', z0, z1, x1, 1)): skin(g, ax, a - .06, b + .06, l, sd, [], 'brick_tan', 0, H)
    g.quad((x0, H, z1), (x1, H, z1), (x1, H, z0), (x0, H, z0), 'gravel', '#6a665e'); [g.box(*b, 'concrete', '#8a867a') for b in ((x0 - .16, H - .1, z0 - .16, x0 + .1, H + .35, z1 + .16), (x1 - .1, H - .1, z0 - .16, x1 + .16, H + .35, z1 + .16), (x0, H - .1, z0 - .16, x1, H + .35, z0 + .1), (x0, H - .1, z1 - .1, x1, H + .35, z1 + .16))]
    with g.at(x0 - .06, 0, 75, -pi / 2):
        g.box(-1.5, 2.55, 0, 1.5, 2.75, 1.5, 'concrete', '#8a867a'); [g.box(q * 1.35 - .1, 0, 1.25, q * 1.35 + .1, 2.55, 1.45, 'brick_tan', solid=True) for q in (-1, 1)]; g.box(-1.0, 0, 0, 1.0, 2.4, .06, 'metal', '#5a6068', skip='n'); [g.quad((q * .47 - .42, .1, .065), (q * .47 + .42, .1, .065), (q * .47 + .42, 2.3, .065), (q * .47 - .42, 2.3, .065), 'win_lit', fit=True, sub=1.2) for q in (-1, 1)]; g.pic(0, 3.25, .04, 4.2, .75, 0, 'sign_police'); [g.lathe([(.05, 2.0), (.16, 2.1), (.17, 2.35), (.05, 2.45)], 8, 'lamp_glow', '#6a90ff', q * 1.9, .25) for q in (-1, 1)]; g.pic(-2.6, 1.6, .02, .52, .7, 0, 'poster_missing')
    for z in (71.6, 73, 77, 78.4): upwin(g, x0 - .06, 1.7, z, -pi / 2, 1.0, 1.1, 'win_lit' if z < 73 else 'win_dark', False)
    for x in (64, 66.5, 69): upwin(g, x, 1.9, z1 + .06, 0, 1.0, .9, 'win_dark', False); upwin(g, x, 1.9, z0 - .06, pi, 1.0, .9, 'win_dark', False)
    g.solid(x0, z0, x1, z1, 0, 4); g.light('police', 60.5, 2.4, 75, '#a8c0ff', .9, 7, kind='night'); g.cyl(60.6, 0, 7, 71.2, .05, .03, 6, 'metal'); flag(g, 60.6, 6.2, 71.2); g.solid(60.5, 71.1, 60.7, 71.3)
    with g.at(66, 0, 82.6, pi / 2): K.car(g, '#d0d0cc'); g.box(-.5, 1.42, -.65, .5, 1.54, -.45, 'metal'); g.box(-.48, 1.44, -.64, -.1, 1.58, -.46, 'plain', '#b02018'); g.box(.1, 1.44, -.64, .48, 1.58, -.46, 'plain', '#2038a8'); [g.box(q * .885 - .004, .28, -.95, q * .885 + .004, .88, .62, 'plain', '#26262a') for q in (-1, 1)]
def flag(g, x, y, z): n = 4; [g.quad((x + .02 + i * .35, y - .02 * i, z + .06 * (i % 2)), (x + .02 + (i + 1) * .35, y - .02 * (i + 1), z + .06 * ((i + 1) % 2)), (x + .02 + (i + 1) * .35, y + .75 - .02 * (i + 1), z + .06 * ((i + 1) % 2)), (x + .02 + i * .35, y + .75 - .02 * i, z + .06 * (i % 2)), 'flag', uv=[(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)], sub=9) for i in range(n)]; [g.quad((x + .02 + (i + 1) * .35, y - .02 * (i + 1), z + .06 * ((i + 1) % 2)), (x + .02 + i * .35, y - .02 * i, z + .06 * (i % 2)), (x + .02 + i * .35, y + .75 - .02 * i, z + .06 * (i % 2)), (x + .02 + (i + 1) * .35, y + .75 - .02 * (i + 1), z + .06 * ((i + 1) % 2)), 'flag', uv=[((i + 1) / n, 0), (i / n, 0), (i / n, 1), ((i + 1) / n, 1)], sub=9) for i in range(n)]
def gas(g):
    H = 2.7; ops = [O('z', 34, 59, 1.2, name='gasfront', mat='door_metal', hinge=-1, swing=1, y1=2.15), O('z', 34, 56, 2, .9, 2.0, 'window', cross=False), O('z', 34, 62, 2, .9, 2.0, 'window', cross=False), O('z', 29, 56.5, .9, name='gasoffice', mat='door_wood', hinge=-1, swing=-1), O('z', 29, 61.5, .9, name='gasstore', mat='door_metal', hinge=-1, swing=-1), O('z', 26, 62, .9, name='gasback', mat='door_metal', hinge=1, swing=-1)]
    room(g, 29, 54, 34, 64, H, ops, 'paint', 'lino', 'ceiling_tile', wt='#c0c0a8'); room(g, 26, 54, 29, 59, H, ops, 'panel', 'carpet_brown', 'ceiling_tile'); room(g, 26, 59, 29, 64, H, ops, 'cinder', 'concrete', 'wood_grey', base=None); openings(g, ops, 'metal', '#8a8a80')
    solids(g, ops, [('z', 34, 54, 64), ('z', 26, 54, 64), ('z', 29, 54, 64), ('x', 54, 26, 34), ('x', 64, 26, 34), ('x', 59, 26, 29)], H)
    for ax, a, b, l, sd in (('x', 25.94, 34.06, 64, 1), ('x', 25.94, 34.06, 54, -1), ('z', 53.94, 64.06, 26, -1), ('z', 53.94, 64.06, 34, 1)): skin(g, ax, a, b, l, sd, ops, 'cinder', 0, 3.3, '#b8b4a0')
    for sd in (1,): g.box(34.06, 2.7, 53.9, 34.14, 3.3, 64.1, 'plain', '#8a2c20'); g.box(34.06, 2.62, 53.9, 34.16, 2.7, 64.1, 'plain', '#c0b8a0')
    g.quad((25.9, 3.3, 64.1), (34.1, 3.3, 64.1), (34.1, 3.3, 53.9), (25.9, 3.3, 53.9), 'gravel', '#5a564e'); g.pic(34.15, 3.0, 59, 3.4, .5, pi / 2, 'sign_gas') if False else g.text(34.15, 3.0, 59, .30, 'GAS  FOOD', pi / 2, '#d8d0b8')
    with g.at(31.2, 0, 61.4): St.rack(g, 2.2, 1.45, .6, ['groceries', 'groceries', 'filmboxes'], two=True)
    with g.at(31.4, 0, 54.42): St.rack(g, 3.0, 1.7, .5, ['groceries', 'magazine', 'groceries', 'books'])
    with g.at(30.4, 0, 57.3, pi / 2): g.box(-.9, 0, -.3, .9, .92, .3, 'panel', '#a8947c', solid=True); g.box(-.94, .92, -.34, .94, .98, .34, 'counter'); St.register(g, .98)
    with g.at(31.8, 0, 63.6, pi): St.cooler(g, 3)
    with g.at(26.7, 0, 54.5): K.table(g, .8, .6, .62, 'wood_dark', t=.05); g.at
    with g.at(26.7, .62, 54.5): K.tv(g, 'gas', .50, console=False)
    with g.at(28.3, 0, 54.5): K.drawers(g, .8, .5, .74, 3); K.phone(g, .74)
    with g.at(26.62, 0, 57.75, pi / 2): g.box(-.95, .22, -.38, .95, .30, .38, 'metal', '#5a5c54'); g.bevel(-.93, .30, -.36, .93, .42, .36, .04, 'blanket', '#8a8468'); [g.box(q * .9 - .02, 0, -.35, q * .9 + .02, .24, .35, 'metal', '#5a5c54') for q in (-1, 1)]; g.hull4([(-.9, .42, .2), (-.5, .42, .2), (-.5, .42, -.25), (-.9, .42, -.25)], [(-.86, .52, .15), (-.55, .50, .15), (-.55, .50, -.2), (-.86, .52, -.2)], 'cloth', '#a8a48e'); g.solid(-.95, -.38, .95, .38, 0, .5)
    g.pic(27.5, 1.65, 54.075, .5, .66, 0, 'calendar'); g.pic(26.075, 1.7, 56.6, .45, .32, pi / 2, 'sign_staff') if False else None
    Me.closet(g, 28.3, 59.07, .9, 'wood_grey') if False else None
    g.box(27.9, 0, 59.07, 28.9, 2.1, 59.09, 'wood_grey'); g.box(27.86, 0, 59.07, 27.92, 2.1, 60.1, 'wood_grey', solid=True); [g.box(28.0 + i * .3, 1.6, 59.1, 28.2 + i * .3, 1.62, 59.5, 'wood_grey') for i in range(3)]
    with g.at(26.4, 0, 60.4, pi / 2): St.rack(g, 1.8, 1.9, .45, ['filmboxes', None, 'books'], open_=True, tint='#6a6a5c')
    for x, z, w, h, d, y in ((28.4, 63.4, .6, .5, .5, 0), (28.4, 63.4, .45, .4, .4, .5), (27.6, 63.5, .5, .4, .5, 0)): Me.box3(g, x, z, w, h, d, y)
    # canopy and pumps
    g.box(36, 4.2, 53, 46, 4.75, 65, 'metal', '#b8b4a4'); g.box(35.95, 4.3, 52.95, 46.05, 4.5, 65.05, 'plain', '#8a2c20'); 
    for x, z in ((41, 55.5), (41, 62.5)): g.box(x - .15, 0, z - .15, x + .15, 4.2, z + .15, 'metal', '#a8a494', solid=True)
    g.box(40.2, 0, 56.5, 41.8, .14, 61.5, 'concrete', solid=False)
    for z in (57.6, 60.4):
        with g.at(41, .14, z, pi / 2): g.box(-.36, 0, -.25, .36, 1.45, .25, 'metal', '#a8a498', solid=True); g.box(-.36, 1.45, -.25, .36, 1.72, .25, 'plain', '#8a2c20'); [(g.quad((-.26, .85, q * .255), (.26, .85, q * .255), (.26, 1.3, q * .255), (-.26, 1.3, q * .255), 'dial', fit=True, sub=9) if q > 0 else g.quad((.26, .85, q * .255), (-.26, .85, q * .255), (-.26, 1.3, q * .255), (.26, 1.3, q * .255), 'dial', fit=True, sub=9)) for q in (1, -1)]; g.tube([(.36, 1.1, 0), (.50, .8, .08), (.46, .3, .1), (.40, .7, .12)], .018, 5, 'dark_plastic'); g.box(.36, .8, -.05, .44, 1.12, .05, 'dark_plastic')
    for x in (38.5, 43.5): [g.box(x - .5, 4.17, z - .25, x + .5, 4.2, z + .25, 'lamp_glow', '#d8e8d8') for z in (56, 62)]
    with g.at(46.6, 0, 51.5): g.cyl(0, 0, 5.2, 0, .09, n=7, mat='metal', tint='#8a8678'); g.box(-.9, 5.2, -.12, .9, 7.0, .12, 'metal', '#b8b4a0'); g.pic(0, 6.1, .125, 1.7, 1.7, 0, 'sign_gas'); g.pic(0, 6.1, -.125, 1.7, 1.7, pi, 'sign_gas'); g.solid(-.12, -.12, .12, .12, 0, 3)
    g.light('gas_in', 31.5, 2.5, 58.5, '#e0f0d8', .9, 8, (29, 0, 54, 34, 2.8, 64), kind='gasin', on=False, flicker=.5); g.light('gas_office', 27.5, 2.3, 56.5, '#ffd8a0', .7, 5, (26, 0, 54, 29, 2.8, 59), kind='gasin', on=False); g.light('gas_canopy', 41, 4.0, 59, '#d8f0e0', .9, 11, kind='night')
    for n, x, z, y, r in (('gas_tv', 26.7, 54.9, .85, 1.8), ('gas_closet', 28.4, 60.0, 1.0, 1.5), ('gas_cot', 27.2, 58, .5, 1.6), ('gas_back', 26, 62, 1.1, 1.8)): g.anchor(n, x, z, y, r)
def woods(g):
    R = np.random.default_rng(21); stems = []; keep = [(18, -48, 22, -44, 2.4), (37.5, -46.5, 49.5, -33.5, 1.2), (33.5, -39.5, 39, -34.5, .6), (-34, -73, -28.4, -66, 1.2), (-46, -76, -34, -66, 2.8), (-19, -117, -1, -97, .5)]; n = 0; g.sub_ = None
    zs = np.arange(-124, -12, 3.7)
    for zz in zs:
        for xx in np.arange(-76, 47, 3.7):
            x, z = xx + (R.random() - .5) * 2.6, zz + (R.random() - .5) * 2.6
            if any(a - m < x < c + m and b - m < z < d + m for a, b, c, d, m in keep) or min(near(x, z, p) for p in PATHS) < 2.1 or (z > -13.5): continue
            far = min(near(x, z, p) for p in PATHS); 
            if far > 34 and R.random() < .35 or z < -119 or any(hypot(x - a, z - b) < 1.7 for a, b in stems[-60:]): continue
            stems.append((x, z))
            with g.at(x, 0, z, R.random() * 6):
                k = R.random()
                if k < .60: K.pinetree(g, 7.5 + R.random() * 4.5, R.random())
                elif k < .86 and far < 26: K.tree(g, 6 + R.random() * 3, seed=int(R.random() * 900), bare=True, r=.17 + R.random() * .08)
                elif far < 26: K.tree(g, 5.5 + R.random() * 2, ('foliage_orange', 'foliage_brown')[int(R.random() * 2)], int(R.random() * 900), r=.16)
                else: K.pinetree(g, 9 + R.random() * 3, R.random())
            n += 1
    for i in range(130):
        p = PATHS[int(R.random() * 4)]; k = int(R.random() * (len(p) - 1)); t = R.random(); x = p[k][0] + (p[k + 1][0] - p[k][0]) * t; z = p[k][1] + (p[k + 1][1] - p[k][1]) * t; a = R.random() * 6.3; q = 1.7 + R.random() * 5; x += cos(a) * q; z += sin(a) * q
        if min(near(x, z, w) for w in PATHS) < 1.5 or any(a_ - .5 < x < c + .5 and b - .5 < z < d + .5 for a_, b, c, d, m in keep[:4]) or any(hypot(x - a, z - b) < 1.5 for a, b in stems): continue
        k = R.random()
        with g.at(x, 0, z, a):
            if k < .45: K.g_ = None; g.cards(0, 0, 0, .9, .5, 'tuft', 2)
            elif k < .62: g.sph(0, .06, 0, .28 + R.random() * .25, 'concrete', '#6a6a60', 6, 4, (1.2, .6, 1))
            elif k < .8: L = 1.4 + R.random() * 2; g.tube([(-L / 2, .14, 0), (0, .17, .1), (L / 2, .12, 0)], [.15, .13, .09], 6, 'bark', '#8a8074'); g.solid(-L / 2, -.15, L / 2, .15, 0, .3)
            else: g.cards(0, 0, 0, 1.2, .9, 'foliage_brown', 2)
    for p, w in zip(PATHS, (2.3, 2.1, 2.1, 2.3)): ribbon(g, p, w, 'dirt_path', seed=int(p[0][0] * 7) % 100)
    # the shed
    H = 2.3; ops = [O('x', -44, 20, .9, name='shed', mat='door_wood', hinge=-1, swing=-1, y1=2.0), O('z', 18, -46, .6, 1.2, 1.7, 'window')]
    room(g, 18, -48, 22, -44, H, ops, 'wood_grey', 'floor_wood_dark', 'wood_grey', base=None); openings(g, ops, 'wood_grey', '#8a8070'); solids(g, ops, [('x', -48, 18, 22), ('x', -44, 18, 22), ('z', 18, -48, -44), ('z', 22, -48, -44)], H); [skin(g, *q, ops, 'barn', 0, H, base=None) for q in (('x', 17.94, 22.06, -44, 1), ('x', 17.94, 22.06, -48, -1), ('z', -48.06, -43.94, 18, -1), ('z', -48.06, -43.94, 22, 1))]; gable(g, 18, -48, 22, -44, H, 1.1, 'x', .3, 'corrugated', '#7a6a5a', wall='barn')
    with g.at(18.5, 0, -47.2, pi / 2): K.table(g, 1.2, .55, .8, 'wood_grey', t=.07); g.box(-.3, .8, -.1, .0, .95, .1, 'rust'); K.cup(g, .3, .8, 0, '#6a6a60')
    with g.at(21.45, 0, -45.2, .2): K.bin_(g)
    [g.tube([(21.8, .1, -46.6 + i * .22), (21.9, 1.6, -46.7 + i * .22)], .018, 4, 'wood_grey') for i in range(3)]; g.quad((20.6, .02, -46.8), (21.8, .02, -46.8), (21.8, .02, -47.8), (20.6, .02, -47.8), 'blanket', '#5a5648'); Me.box3(g, 20.3, -47.6, .5, .5, .45); g.light('shed', 20, 2, -46, '#8090b0', .62, 5, (18, 0, -48, 22, 2.4, -44), kind='always')
    drain(g)
    pruitt(g)
    # the clearing and the tree
    ox, oz = -10, -110; hang(g, ox, oz)
    R = np.random.default_rng(4)
    for i in range(26): a = i / 26 * 6.28; q = 9.5 + R.random() * 2; 
    for i in range(40): a, q = R.random() * 6.28, 3 + R.random() * 7; x, z = ox + cos(a) * q, -106 + sin(a) * q; g.at; g.cards(x, 0, z, .8, .42, 'tuft', 2, tint='#a09068', ry=a)
def drain(g):
    """the storm drain under the bank of Route 9: a man-high concrete pipe, silted up, with a rusted grate at the road end"""
    zc, r, yc, x0, x1 = -40.0, 1.5, 1.05, 40.5, 48.45; R = np.random.default_rng(31); t0 = -.775; n = 14; an = [t0 + (pi - 2 * t0) * i / n for i in range(n + 1)]; P = [(zc + r * cos(a), yc + r * sin(a)) for a in an]   # south side, over the crown, north side
    half = lambda i: 1 - abs(i / n * 2 - 1)   # 0 at the floor, 1 at the crown
    xs = np.linspace(x0, x1, 8)
    for k, (xa, xb) in enumerate(zip(xs[:-1], xs[1:])):
        c = (.92, .80, .88, .74, .84, .72, .80)[k]
        for i, ((za, ya), (zb, yb)) in enumerate(zip(P[:-1], P[1:])): g.quad((xb, ya, za), (xa, ya, za), (xa, yb, zb), (xb, yb, zb), 'culvert', (c, c, c * .98), uv=[(xb / 2.7, half(i)), (xa / 2.7, half(i)), (xa / 2.7, half(i + 1)), (xb / 2.7, half(i + 1))], sub=.75)
        if k:   # the joint between two lengths of pipe
            for (za, ya), (zb, yb) in zip(P[:-1], P[1:]): f = lambda z, y, q: (zc + (z - zc) * q, yc + (y - yc) * q); (a1, b1), (a2, b2) = f(za, ya, .965), f(zb, yb, .965); g.quad((xa + .05, b1, a1), (xa - .05, b1, a1), (xa - .05, b2, a2), (xa + .05, b2, a2), 'concrete', '#4a473e', sub=9); [g.quad(*((xa + s * .05, b1, a1), (xa + s * .05, b2, a2), (xa + s * .05, yb, zb), (xa + s * .05, ya, za))[::s], 'concrete', '#3a372f', sub=9) for s in (1, -1)]
    # floor: silt left and right, water down the middle, out of the mouth and away between stones
    w = r * cos(t0); g.quad((x0 - .3, .02, zc + w + .1), (x1 + .1, .02, zc + w + .1), (x1 + .1, .02, zc - w - .1), (x0 - .3, .02, zc - w - .1), 'concrete', '#4e4b42', sub=1.2)
    for s in (-1, 1):
        for xa, xb in zip(xs[:-1], xs[1:]): wa, wb = .34 + .16 * sin(xa * 2.1 + s), .34 + .16 * sin(xb * 2.1 + s); q = [(xa, .03, zc + s * wa), (xb, .03, zc + s * wb), (xb, .16, zc + s * 1.17), (xa, .16, zc + s * 1.17)]; g.quad(*(q if s < 0 else q[::-1])[:4] if False else (q[1], q[0], q[3], q[2]) if s < 0 else (q[0], q[1], q[2], q[3]), 'dirt', '#6e675a')
    ribbon(g, [(48.4, zc), (44, zc + .06), (40.4, zc), (38.6, zc + .7), (36.6, zc + 2.6), (34.6, zc + 3.4)], 1.5, 'dirt', .028, 5, '#5a5244'); ribbon(g, [(48.4, zc), (46, zc - .05), (44, zc + .08), (40.4, zc), (38.6, zc + .7), (36.6, zc + 2.6), (35.2, zc + 3.2)], .72, 'water', .045, 6, '#66706c')
    for i in range(26):
        u = R.random(); x, z = 34.6 + 5.4 * u + (R.random() - .5) * .6, zc + 3.3 * (1 - u) ** 1.2 + (1 if R.random() < .5 else -1) * (.62 + .5 * R.random()); g.sph(x, .02, z, .12 + .2 * R.random() ** 2, 'concrete', ('#7a776c', '#66645a', '#8a8678')[i % 3], 6, 4, (1.3, .65, 1))
    # the bank over it
    bank = lambda z: 3.0 * (lambda t: 1 - t * t * (3 - 2 * t))(min(1, max(0, abs(z - zc) - 1.9) / 4.6)); Z = [zc + q for q in (-6.5, -5.4, -4.3, -3.2, -1.9, 0, 1.9, 3.2, 4.3, 5.4, 6.5)]; X = [x0 - .1, 42.5, 44.6, 46.6, 48.6]; hh = lambda x, z: max(.0, bank(z) * (1 - .10 * sin((x - 40) * 1.1)) + .10 * sin(x * 2.3 + z * 1.7) * min(1, bank(z)))
    for xa, xb in zip(X[:-1], X[1:]):
        for za, zb in zip(Z[:-1], Z[1:]): g.quad((xa, hh(xa, zb), zb), (xb, hh(xb, zb), zb), (xb, hh(xb, za), za), (xa, hh(xa, za), za), 'grass_leaves', '#b8b09a')
    for i in range(22): x, z = 41 + 7.2 * R.random(), zc + (R.random() - .5) * 10; g.cards(x, hh(x, z) - .04, z, .7, .42, 'tuft', 2, '#a09a70', ry=R.random() * 3)
    # a head wall at each end with the round mouth in it
    for x, d in ((x0 - .02, -1), (48.62, 1)):
        q = lambda a, b, c, e, m='stone_block', t=None: g.quad(*((a, b, c, e) if d < 0 else (b, a, e, c)), m, t, sub=.9); top = lambda z: max(.35, hh(x0 if d < 0 else 48.6, z) + .28); o = -.0
        zz = [zc - 6.2, zc - 5, zc - 3.8, zc - 2.7, zc - r]
        for za, zb in list(zip(zz[:-1], zz[1:])) + [(2 * zc - b, 2 * zc - a) for a, b in zip(zz[:-1], zz[1:])]: q((x, 0, za), (x, 0, zb), (x, top(zb), zb), (x, top(za), za))
        for (za, ya), (zb, yb) in zip(P[:-1], P[1:]):   # za > zb: from the south side to the north side
            if yb > yc - 1e-6 and ya > yc - 1e-6: q((x, yb, zb), (x, ya, za), (x, top(za), za), (x, top(zb), zb))
            else:
                lo, hi = (zb, za) if zb < za else (za, zb); yl, yh = (yb, ya) if zb < za else (ya, yb); q((x, 0, lo), (x, 0, hi), (x, yh, hi), (x, yl, lo))
                if max(ya, yb) > yc + .02: q((x, max(yl, yc), lo), (x, max(yh, yc), hi), (x, top(hi), hi), (x, top(lo), lo))
        for i, ((za, ya), (zb, yb)) in enumerate(zip(P[:-1], P[1:])):   # a raised collar round the mouth
            f = lambda z, y, k: (zc + (z - zc) * k, yc + (y - yc) * k); (a1, b1), (a2, b2) = f(za, ya, 1.17), f(zb, yb, 1.17); xf = x + d * .09; q((xf, yb, zb), (xf, ya, za), (xf, b1, a1), (xf, b2, a2), 'concrete', '#a09a8a'); q((x, b2, a2), (xf, b2, a2), (xf, b1, a1), (x, b1, a1), 'concrete', '#6e6a5e'); q((xf, ya, za), (xf, yb, zb), (x + d * -.05, yb, zb), (x + d * -.05, ya, za), 'concrete', '#5a574c')
        for za, zb in zip(np.linspace(zc - 6.2, zc + 6.2, 13)[:-1], np.linspace(zc - 6.2, zc + 6.2, 13)[1:]): g.hull4([(x - .17, top(zb) - .04, zb), (x + .17, top(zb) - .04, zb), (x + .17, top(za) - .04, za), (x - .17, top(za) - .04, za)], [(x - .17, top(zb) + .12, zb), (x + .17, top(zb) + .12, zb), (x + .17, top(za) + .12, za), (x - .17, top(za) + .12, za)], 'concrete', '#908b7e', base=True)
    # the grate, bent where someone once tried it
    for i in range(-4, 5): z = zc + i * .31; h = yc + (max(0, r * r - (z - zc) ** 2)) ** .5; b = .10 if i == 2 else 0; g.tube([(48.3, .0, z), (48.3 + b, 1.1, z + b * .8), (48.3, h, z)], .024, 5, 'rust')
    for y in (.55, 1.55): g.box(48.27, y, zc - 1.42, 48.33, y + .06, zc + 1.42, 'rust', '#8a7a6a')
    for i in range(6): g.cards(48.05 + R.random() * .15, .04, zc - .9 + i * .36, .5, .28, 'foliage_brown', 2, '#7a6a50', ry=R.random() * 3)
    g.hull4([(47.85, .03, zc + .95), (48.35, .03, zc + .95), (48.35, .03, zc - .95), (47.85, .03, zc - .95)], [(48.2, .24, zc + .7), (48.35, .26, zc + .7), (48.35, .26, zc - .7), (48.2, .24, zc - .7)], 'leafpile', '#5a4a38')
    # roots through the joints, a side pipe that drips, what people threw in
    for x, z, L in ((41.7, zc + .35, .5), (41.75, zc - .2, .8), (41.68, zc + .7, .35), (43.95, zc - .5, .6), (44.0, zc + .1, .4), (46.2, zc + .5, .55)): h = yc + (r * r - (z - zc) ** 2) ** .5; g.tube([(x, h, z), (x + .05, h - L * .5, z + .03), (x - .02, h - L, z - .02)], [.022, .014, .004], 4, 'bark', '#6a5a48', caps=False)
    with g.at(43.3, .95, zc - 1.42, 0, pi / 2): g.cyl(0, -.05, .22, 0, .17, n=9, mat='rust', tint='#8a8070', cap=''); g.cyl(0, .20, .21, 0, .15, n=9, mat='black', cap='u')
    g.quad((43.18, .15, zc - 1.16), (43.42, .15, zc - 1.16), (43.40, .86, zc - 1.43), (43.20, .86, zc - 1.43), 'rust', '#4a4438', sub=9)
    with g.at(42.6, .10, zc + .95, .3, 0, .25): g.cyl(0, -.09, .09, 0, .32, n=11, mat='dark_plastic', tint='#5a5a58', cap=''); g.cyl(0, .05, .09, 0, .32, .20, 11, 'dark_plastic', '#4a4a48', cap=''); g.cyl(0, .02, .03, 0, .21, n=11, mat='dirt', tint='#3a342a', cap='u')
    for x, z, a, c in ((45.1, zc + .8, .4, '#3a5a3a'), (45.4, zc + .95, 1.9, '#6a4a2a'), (41.3, zc - .85, 2.4, '#4a5a5a')): 
        with g.at(x, .13, z, a, 0, pi / 2): g.lathe([(.035, 0), (.037, .16), (.014, .22), (.016, .27)], 7, 'plain', c)
    # where somebody has slept: cardboard, a blanket, a jacket for a pillow
    g.box(46.35, .10, zc + .18, 47.75, .125, zc + 1.12, 'corkboard', '#a89470', sub=.6); g.box(46.6, .125, zc + .25, 48.0, .14, zc + 1.05, 'corkboard', '#97835f', sub=.6); g.hull4([(46.5, .14, zc + 1.0), (47.5, .14, zc + 1.0), (47.5, .14, zc + .28), (46.5, .14, zc + .28)], [(46.58, .22, zc + .92), (47.4, .20, zc + .92), (47.4, .21, zc + .36), (46.6, .19, zc + .36)], 'blanket', '#6a5a48'); g.hull4([(47.5, .14, zc + .95), (47.95, .14, zc + .95), (47.95, .14, zc + .40), (47.5, .14, zc + .40)], [(47.56, .28, zc + .85), (47.88, .26, zc + .85), (47.88, .26, zc + .5), (47.56, .29, zc + .5)], 'cloth', '#4a4a3e')
    # a name scratched on, and a painted eye that follows the curve of the wall
    for i, (u0, u1) in ((2, (0, .5)), (3, (.5, 1))): (za, ya), (zb, yb) = [(zc + (z - zc) * .99, yc + (y - yc) * .99) for z, y in (P[i], P[i + 1])]; g.quad((44.75, ya, za), (43.35, ya, za), (43.35, yb, zb), (44.75, yb, zb), 'print_graffiti', uv=[(0, u0), (1, u0), (1, u1), (0, u1)], sub=.7)
    # light: the day (or the moon) at the mouth, the road lamp through the bars
    g.light('tunnel', 39.9, 1.9, zc, '#7f97ac', .55, 6.5, kind='always'); g.light('tunnel_road', 48.5, 1.75, zc, '#ffb870', .75, 5.0, kind='night'); g.light('tunnel_day', 48.6, 1.7, zc, '#a8b8c0', .35, 4.5, kind='always')
    g.solid(40, zc - 6.2, 48.7, zc - 1.12, 0, 3); g.solid(40, zc + 1.12, 48.7, zc + 6.2, 0, 3); g.solid(48.15, zc - 2, 48.5, zc + 2)
def hang(g, x, z, h=9.5):
    """the hanging tree: a huge bare oak, one long branch toward +x"""
    r = .62; g.tube([(x, -.2, z), (x + .1, 1.6, z), (x - .15, 3.6, z + .1), (x + .1, 5.6, z), (x + .1, 7.6, z - .1)], [r * 1.5, r * 1.02, r * .9, r * .72, r * .4], 9, 'bark', '#8a8278')
    for i in range(7): a = i * .9; g.tube([(x + cos(a) * r, .7, z + sin(a) * r), (x + cos(a) * r * 2.4, .05, z + sin(a) * r * 2.4), (x + cos(a + .3) * r * 4, -.1, z + sin(a + .3) * r * 4)], [r * .5, r * .3, r * .1], 5, 'bark', '#8a8278', caps=False)
    g.tube([(x, 5.0, z), (x + 1.3, 5.75, z), (x + 2.9, 5.95, z + .05), (x + 4.4, 6.3, z - .1), (x + 5.6, 6.2, z)], [.34, .27, .20, .12, .04], 7, 'bark', '#8a8278')
    R = np.random.default_rng(9)
    for i in range(9):
        a = 1.2 + i * .62; y = 4.6 + (i % 4) * .85; L = 3.4 + R.random() * 1.6; p = [(x, y, z), (x + cos(a) * L * .5, y + .9 + R.random() * .5, z + sin(a) * L * .5), (x + cos(a + .2) * L, y + 1.3 + R.random(), z + sin(a + .2) * L)]; g.tube(p, [.24, .14, .04], 5, 'bark', '#8a8278', caps=False); g.cards(p[2][0], p[2][1] - 1.1, p[2][2], 2.6, 2.4, 'branches', 2, ry=a); g.cards(p[1][0], p[1][1] - .4, p[1][2], 2.0, 1.8, 'branches', 2, ry=a + .8)
    g.cards(x + 4.6, 5.3, z, 2.2, 1.9, 'branches', 2); g.solid(x - r, z - r, x + r, z + r, 0, 4)
def pruitt(g):
    H = 2.6; T = '#8a8478'; ops = [O('x', -66, -43, 1.0, name='pruitt', mat='door_dark', hinge=-1, swing=-1), O('z', -46, -71, 1.2, .9, 2.0, 'window', cross=True), O('z', -40, -69, .9, kind='arch', y1=2.05), O('x', -66, -37, 1.2, .9, 2.0, 'window')]
    room(g, -46, -76, -40, -66, H, ops, 'wp_living', 'floor_wood_dark', 'ceiling', wt='#7a7060', ct='#6a6458'); room(g, -40, -76, -34, -66, H, ops, 'wp_kitchen', 'lino', 'ceiling', wt='#77705c', ft='#6a6458', ct='#6a6458'); openings(g, ops, 'wood_grey', '#8a8070', glass=False)
    solids(g, ops, [('x', -66, -46, -34), ('x', -76, -46, -34), ('z', -46, -76, -66), ('z', -34, -76, -66), ('z', -40, -76, -66)], H)
    for q in (('x', -46.06, -33.94, -66, 1), ('x', -46.06, -33.94, -76, -1), ('z', -76.06, -65.94, -46, -1), ('z', -76.06, -65.94, -34, 1)): skin(g, *q, ops, 'siding', 0, H, T); skin(g, *q, [], 'siding', H, 5.0, T, base=None)
    gable(g, -46, -76, -34, -66, 5.0, 2.5, 'x', .3, rt='#6a6460', wt=T); corners(g, [(-46, -66), (-34, -66), (-46, -76), (-34, -76)], 0, 5, tint='#7a7468')
    for x in (-44, -40, -36): upwin(g, x, 3.8, -65.94, 0, mat='win_dark', shutters=False)
    for c, l, ax, w in ((-71, -46.1, 'z', 1.2), (-37, -65.9, 'x', 1.2)):
        for i in range(3): y = 1.05 + i * .33; g.box(*((l - .03, y, c - w * .7, l + .03, y + .2, c + w * .7) if ax == 'z' else (c - w * .7, y, l - .03, c + w * .7, y + .2, l + .03)), 'wood_grey', '#7a7264')
    g.box(-45, 0, -65.94, -41, .14, -64.4, 'wood_grey', '#6a6458'); [g.box(x - .06, .14, -64.6, x + .06, 2.4, -64.48, 'wood_grey', '#7a7468', solid=True) for x in (-44.9, -41.1)]; g.hull4([(-45.2, 2.4, -64.2), (-40.8, 2.4, -64.2), (-40.8, 2.4, -65.94), (-45.2, 2.4, -65.94)], [(-45.2, 2.9, -65.9), (-40.8, 2.9, -65.9), (-40.8, 2.9, -65.94), (-45.2, 2.9, -65.94)], 'shingle', '#6a6460', base=True)
    with g.at(-45.4, 0, -73.2, pi / 2): K.couch(g, 1.9, tint='#6a6458')
    with g.at(-43.4, 0, -73.4, .3): K.table(g, .9, .5, .4, 'wood_dark', t=.05); g.lathe([(.03, .4), (.035, .5), (.012, .56), (.015, .6)], 6, 'plain', '#4a5a3a', .1)
    with g.at(-45.55, 0, -69.2, pi / 2): K.table(g, .5, .35, .55, 'wood_dark', t=.04); g.quad((-.2, .556, .13), (.2, .556, .13), (.2, .556, -.13), (-.2, .556, -.13), 'newspaper', fit=True)
    with g.at(-43.0, 0, -71): K.rug(g, 2.6, 2.6, 'carpet_red', '#5a5048')
    K.frame(g, -43, 1.6, -75.93, .82, .64, 0, 'art_bridge'); K.frame(g, -40.07, 1.5, -72.5, .40, .52, -pi / 2, 'art_flowers')
    with g.at(-36.5, 0, -75.55): St.rack(g, 1.8, 2.0, .6, [None, 'groceries', None, 'filmboxes'][:4], tint='#6a6458', mat='wood_grey')
    with g.at(-38.9, 0, -75.6): K.cabinet(g, 1.6, .6, .92, 3, tint='#8a8070')
    with g.at(-34.45, 0, -72.5, -pi / 2): g.box(-.7, 0, -.3, -.64, 2.2, .3, 'wood_dark', solid=True); g.box(.64, 0, -.3, .7, 2.2, .3, 'wood_dark', solid=True); g.box(-.7, 2.2, -.3, .7, 2.26, .3, 'wood_dark'); g.box(-.64, 0, -.3, .64, 2.2, -.27, 'wood_dark'); g.tube([(-.64, 1.9, 0), (.64, 1.9, 0)], .015, 5, 'metal'); [g.box(-.4 + i * .25, .95, -.1, -.3 + i * .25, 1.86, .12, 'cloth', c) for i, c in enumerate(('#3a342c', '#4a3a30', '#2e342e'))]
    with g.at(-37.2, 0, -69.2, .2): K.table(g, 1.2, .8, .74, 'wood', '#7a7060'); K.plate(g, .2, .75, .1)
    with g.at(-37.4, 0, -70.2): K.chair(g, 'wood', '#7a7060')
    with g.at(-40.1, 1.35, -67.5, -pi / 2): 
        g.box(-.11, -.16, 0, .11, .16, .06, 'dark_plastic'); g.tube([(-.06, .1, .08), (-.06, -.1, .08)], .02, 5, 'dark_plastic')
    [Me.clothes(g, x, z, a, c) for x, z, a, c in ((-42, -75, 0, '#4a463c'), (-44.6, -67.2, 1, '#3c3a34'))]; g.light('pruitt', -43, 2.3, -71, '#8898a8', .62, 9, (-46, 0, -76, -34, 2.7, -66), kind='always'); g.quad((-46, 2.55, -72), (-44, 2.55, -72), (-44, 2.55, -75), (-46, 2.55, -75), 'roots') if False else None
    for n, x, z, y, r in (('pantry', -36.5, -75.2, 1.1, 1.6), ('ab_closet', -34.4, -72.5, 1.1, 1.5), ('ab_rest', -45, -74.2, .5, 1.6), ('ab_newspaper', -45.6, -69.2, .6, 1.4), ('ab_phone', -40.2, -67.5, 1.35, 1.4), ('pruitt', -43, -66, 1.1, 2)): g.anchor(n, x, z, y, r)
    K.car.__call__ if False else None
    with g.at(-31.2, 0, -69.5, .5): K.car(g, '#5a4438')
def town(g):
    Me.mercer(g, dict(day=1)); 
    with g.at(SX, 0, SZ): St.strip(g)
    g.sub = 1.5
    A_ = 'asphalt'; W_ = 'sidewalk'; N = None
    rects = [(0, 0, 16, 12, N), (16, 1, 22, 12, N), (SX, SZ, SX + 10, SZ + 28, N), (26, 54, 34, 64, N), (18, -48, 22, -44, N), (-46, -76, -34, -66, N), (40.3, -41.2, 48.5, -38.8, N),
        (16, 12, 22, 19.5, 'concrete'), (50, Z0, 58, Z1, A_), (-75, 21, 50, 27.6, A_), (48.5, 21, 50, 27.6, A_), (48.5, Z0, 50, Z1, W_), (58, Z0, 59.5, Z1, W_), (-75, 19.5, 48.5, 21, W_), (-75, 27.6, 48.5, 29, W_), (59.5, 84, 72, 122, A_), (72, 84, 88, 88, A_), (82, 88, 88, 118, A_), (34, 50, 48.5, 68, A_), (26, 64, 34, 68, 'gravel'), (59.5, 71, 62, 85, 'concrete'), (62, 80.2, 71, 84, A_), (59.5, 49.4, 59.6, 51.6, W_),
        (-10.2, 11, -5.8, 19.5, 'grass_leaves'), (-1, -10.5, 24.5, 19.5, 'grass_leaves'), (-46, -1, 42, 19.5, 'grass_leaves'), (-50, 29, 46, 44, 'grass_leaves'), (59.5, 29, 92, 64, 'grass_leaves'), (-19, -117, -1, -96, 'dirt'), (X0, Z0, 48.5, -10.5, 'forest'), (X0, 44, 26, Z1, 'grass')]
    tiles(g, rects, 3.6, {'asphalt': -.045})
    # lines, drains
    for z in range(Z0 + 2, Z1, 6): [g.quad((x - .07, -.035, z + 3.4), (x + .07, -.035, z + 3.4), (x + .07, -.035, z), (x - .07, -.035, z), 'road_line', '#c8a84a') for x in (54,)]
    for x in (50.35, 57.65): g.quad((x - .05, -.035, Z1), (x + .05, -.035, Z1), (x + .05, -.035, Z0), (x - .05, -.035, Z0), 'road_line', '#b8b4a0', sub=6)
    for z in (30.0, 100.0): g.quad((50.4, -.034, z + 1.3), (57.6, -.034, z + 1.3), (57.6, -.034, z - 1.3), (50.4, -.034, z - 1.3), 'crosswalk', uv=[(0, 0), (3, 0), (3, 1), (0, 1)])
    g.quad((49.2, -.034, 27.4), (49.6, -.034, 27.4), (49.6, -.034, 24.4), (49.2, -.034, 24.4), 'road_line', '#b8b4a0')
    for i in range(9): z = SZ - 2 + i * 3.4; g.quad((60.2, -.035, z + .05), (65.2, -.035, z + .05), (65.2, -.035, z - .05), (60.2, -.035, z - .05), 'road_line', '#b8b4a0')
    for x, z in ((-20, 24.3), (18, 24.3), (54.8, 10), (54.8, 70)): g.cyl(x, -.044, -.038, z, .42, n=10, mat='rust', tint='#5a5850', cap='u')
    for x, z in ((49.7, 45), (24, 20.6), (-36, 28.0)):
        with g.at(x, 0, z): g.lathe([(.13, 0), (.13, .08), (.09, .1), (.09, .52), (.12, .55), (.10, .64), (.03, .74)], 8, 'plain', '#8a2c20'); g.box(-.17, .36, -.05, .17, .46, .05, 'plain', '#8a2c20'); g.solid(-.12, -.12, .12, .12, 0, .7)
    # the houses of Maple Court
    neighbor(g, 'abernathy', -13, -3, 1, 11, True, 12, '#b8b494', False, -8, 'door_white'); neighbor(g, 'kowalski', -44, -30, 1, 11, True, 10, '#a8a8a0', False, -37, 'door_dark', '#8a9088')
    neighbor(g, 'reyes', -40, -28, 31, 41, False, 11, '#c0a88c', False, -34, 'door_green'); neighbor(g, 'whitfield', -16, -4, 31, 41, False, 13, '#a0a89c', True, -10, 'door_red'); neighbor(g, 'lindqvist', 6, 18, 31, 41, False, 15, '#b8a898', False, 12, 'door_dark', '#a08a80'); neighbor(g, 'harlan', 26, 38, 31, 41, False, 17, '#9a9c98', True, 32, 'door_white')
    with g.part('muldoon_ok', 0, 0, 0, kind='state'): neighbor(g, 'muldoon', 28, 40, 1, 11, True, 16, '#bcb8a4', True, 34, 'door_red', '#988a80')
    g.basic = True
    with g.part('muldoon_ash', 0, 0, 0, kind='state', hidden=True): ruin(g, 28, 40, 1, 11); police_tape(g, 27, 13.6, 41, 13.6)
    g.basic = False
    for x, n, s in ((-10.2, 12, 1), (-39.2, 10, 1), (31.6, 16, 1), (7.8, 14, 1), (-36.4, 11, 0), (-12.4, 13, 0), (9.6, 15, 0), (29.6, 17, 0)):
        with g.at(x, 0, 19.05 if s else 29.35, 0 if s else pi): K.mailbox(g); g.box(-.10, .70, .046, .10, .84, .05, 'plain', '#2a2a26'); g.text(0, .77, .052, .09, str(n), 0, '#d8c890'); g.solid(-.1, -.2, .1, .2, 0, 1.2)
    g.anchor('mailbox', 7.8, 19.4, 1.1, 1.6); g.anchor('abernathy_door', -8, 11.15, 1.2, 1.9)
    # paths to the doors
    for dx, zd, s in ((-8, 13.0, 1), (-37, 13.0, 1), (34, 13.0, 1), (-34, 29, 0), (-10, 29, 0), (12, 29, 0), (32, 29, 0)):
        a, b = (zd, 19.5) if s else (28.9, 29.0); n = 5
        if s: [g.box(dx - .55, 0, a + (b - a) * i / n + .05, dx + .55, .025, a + (b - a) * (i + 1) / n - .05, 'sidewalk') for i in range(n)]
    for i in range(4): g.box(8.45, 0, 14.4 + i * 1.28, 9.55, .025, 15.6 + i * 1.28, 'sidewalk')
    # yards: fences, hedges, trees, things people own
    K.picket(g, -1.2, 19.1, 7.0, 19.1); K.picket(g, 10.9, 19.1, 15.8, 19.1); K.picket(g, -1.2, 12.4, -1.2, 19.1)
    for a, b in (((-1, -10), (10.0, -10)), ((11.2, -10), (24.5, -10))): fence(g, *a, *b)
    fence(g, -1, -10, -1, .4); fence(g, 24.5, -10, 24.5, 1.2); fence(g, 22.1, 1.05, 24.5, 1.05) if False else None
    fence(g, 24.5, 1.2, 24.5, 12.2)
    with g.part('back_gate', 10.0, 0, -10, kind='door', auto=False, width=1.2, swing=1): g.box(.03, .08, -.03, 1.17, 1.72, .03, 'wood_grey', '#8a8070'); g.box(.05, .4, .03, 1.15, .5, .06, 'wood_grey', '#7a7060'); g.box(.05, 1.3, .03, 1.15, 1.4, .06, 'wood_grey', '#7a7060'); g.box(1.0, .95, .03, 1.14, 1.0, .08, 'metal')
    for x in (9.93, 11.27): g.box(x - .07, 0, -10.07, x + .07, 1.95, -9.93, 'wood_grey', '#7a7060')
    g.anchor('back_gate', 10.6, -10, 1.0, 1.6)
    for x0, x1 in ((-27, -15), (-48, -46), (42, 47)): hedge(g, x0, 19.0, x1)
    for x0, x1 in ((-26, -18), (-2.5, 4.5), (19.5, 24.5), (39.5, 46)): hedge(g, x0, 30.1, x1)
    for x, z, k, h, sd in ((-2.4, 17.3, 'foliage_orange', 7.2, 1), (18.6 + 6.6, 17, 'foliage_orange', 7.5, 2), (4.0, 13.9, None, 0, 0), (-18, 14, 'foliage_brown', 7, 3), (-26, 8, 'foliage_orange', 8, 4), (-46.5, 14, 'foliage_orange', 7, 5), (42.6, 14, 'foliage_brown', 7.4, 6), (45, 6, 'foliage_orange', 8, 7), (-22, 36, 'foliage_orange', 8, 8), (1, 35, 'foliage_brown', 7.5, 9), (22, 35.5, 'foliage_orange', 8, 10), (42, 33, 'foliage_brown', 7, 11), (-45, 35, 'foliage_orange', 8, 12), (3, -6, 'foliage_orange', 7.5, 13), (20.5, -6.5, 'foliage_brown', 7, 14), (62.5, 33, 'foliage_orange', 8, 15), (71, 33, 'foliage_brown', 7, 16), (76, 66, 'foliage_orange', 8, 17), (61.2, 65.5, 'foliage_brown', 7, 18), (46, 46, 'foliage_orange', 7.5, 19), (24, 48, 'foliage_brown', 7, 20), (-6, -5, 'foliage_orange', 7, 21), (-20, -4, None, 0, 0), (-60, 12, 'foliage_brown', 8, 22), (-62, 36, 'foliage_orange', 8, 23), (61.5, 14, 'foliage_orange', 8, 24), (66, 4, 'foliage_brown', 8, 25)):
        if k:
            with g.at(x, 0, z): K.tree(g, h, k, sd, r=.24)
    for i in range(4):
        with g.part('leaves%d' % (i + 1), LEAF[i][0], 0, LEAF[i][1], kind='leaves'): pass
        g.anchor('leaves%d' % (i + 1), *LEAF[i], .2, 2.1)
    # Rusty's corner, the truck, bins, washing line
    with g.at(3.2, 0, -3.2, .5): doghouse(g)
    with g.at(13.9, .12, -.9): g.cyl(0, 0, .09, 0, .12, .15, 10, 'metal'); 
    with g.part('bowl_food', 13.9, .20, -.9, hidden=True): g.cyl(0, 0, .015, 0, .13, n=9, mat='leafpile', tint='#8a5a34')
    g.anchor('bowl', 13.9, -.9, .2, 1.5)
    for i in range(2):
        with g.part('bin%d' % i, 23.0, 0, 6.1 + i * .8, kind='solid', size=[.5, 1, .5]): K.bin_(g)
    g.anchor('bins', 23, 6.6, .7, 1.6); g.anchor('curb', 22.9, 20.2, .4, 2.0)
    washing(g, 15, -5.2, 21, -5.2); washing(g, -30, 45.5, -23, 45.5) if False else None
    with g.at(18.4, 0, 16.0): K.car(g, '#7a3428')
    for x, z, r, c in ((-34, 26.45, pi / 2, '#4a5a4a'), (-6.0, 26.4, -pi / 2, '#8a8474'), (-24.5, 22.15, pi / 2, '#3e4650'), (34.5, 22.15, -pi / 2, '#6a6e70'), (62.8, 91.1, pi / 2, '#74684a'), (62.8, 107.95, pi / 2, '#4a3040'), (62.8, 111.6, -pi / 2, '#50606a'), (43.4, 52.4, pi / 2, '#6a6040') ):
        with g.at(x, -.045 if 21 < z < 27.6 or x > 50 else 0, z, r): K.car(g, c)
    g.anchor('carradio', 35.0, 20.6, 1.0, 2.2)
    playthings(g)
    # poles, wires, lamps, signs
    P = [(x, 29.45) for x in (-62, -43.5, -28, -9.4 + 1.9, 10.2, 27.6, 47.3 - 9.3)]
    for x, z in P:
        with g.at(x, 0, z, pi / 2): K.pole(g)
    K.wires(g, P, 8.2, 'x', .55)
    # along Route 9 the line runs on the west verge, clear of the lot, the church tower and the pumps
    R9 = [(47.3, z) for z in (-114, -88, -62, -31, -5, 14.5, 38, 69.5, 92, 113)]; K.wires(g, R9, 9.4, 'z', .8)
    for x, z in R9:
        with g.at(x, 0, z): K.pole(g, 9.4)
    for i, x in enumerate(range(-60, 41, 20)):
        with g.at(x, 0, 20.75): K.streetlamp(g, 5.0, arm=1.4)
        g.light('lamp_m%d' % i, x, 4.9, 22.3, '#ffcf80', 1.15, 11, kind='night')
    for i, z in enumerate((-100, -72, -44, -16, 12, 40, 68, 96, 117)):
        with g.at(58.7, 0, z, -pi / 2): K.streetlamp(g, 5.6, arm=1.6)
        g.light('lamp_r%d' % i, 57.0, 5.5, z, '#ffcf80', 1.2, 13, kind='night')
    shelter(g, 'stop_maple', 48.9, 33, False); shelter(g, 'stop_strip', 59.4, SZ + 14, True); g.anchor('stop_strip_sb', 49.2, SZ + 24, 1, 2.6); g.anchor('stop_maple_nb', 59.0, 31, 1, 2.6)
    for x, z in ((49.2, SZ + 24), (58.9, 31)):
        with g.at(x, 0, z, pi / 2 if x < 54 else -pi / 2): K.busstop(g, False)
    with g.at(48.1, 0, 20.3): g.cyl(0, 0, 2.5, 0, .035, n=6, mat='metal'); g.box(-.5, 2.3, -.015, .5, 2.5, .015, 'plain', '#245a38'); [g.text(0, 2.4, q * .018, .11, 'MAPLE CT', 0 if q > 0 else pi, '#d8d8c8') for q in (1, -1)]; g.box(-.015, 2.5, -.5, .015, 2.7, .5, 'plain', '#245a38'); [g.text(q * .018, 2.6, 0, .11, 'ROUTE 9', q * pi / 2, '#d8d8c8') for q in (1, -1)]
    with g.at(48.1, 0, 28.6, pi / 2): g.cyl(0, 0, 2.2, -.03, .03, n=6, mat='metal'); g.poly([(cos(pi / 8 + i * pi / 4) * .36, 2.15 + sin(pi / 8 + i * pi / 4) * .36, .01) for i in range(8)], [(0, 0)] * 8, 'plain', '#a02018'); g.text(0, 2.15, .015, .16, 'STOP', 0, '#d8d4c4'); g.solid(-.05, -.08, .05, .05, 0, 2)
    with g.at(60.6, 0, 20, -pi / 2): [g.box(q * 1.0 - .06, 0, -.06, q * 1.0 + .06, 2.7, .06, 'wood_grey') for q in (-1, 1)]; g.box(-1.4, 1.5, .06, 1.4, 2.6, .1, 'wood_white', '#a8a294'); g.pic(0, 2.05, .105, 2.7, 1.05, 0, 'sign_town'); g.solid(-1.4, -.1, 1.4, .1, 0, 2.5)
    # yellow arrows and lamps lead along Route 9 to the strip; guard rail on the far side
    for z0, z1 in ((-121.7, 17), ): rail(g, 60.0, z0, z1)
    rail(g, 48.0, -121.7, -47); rail(g, 48.0, -33, 16)
    church(g); police(g); gas(g); swings(g); dumpster(g, 85.6, 94.0); 
    for x, z in ((82.8, 92), (82.7, 108)): Me.box3(g, x, z, .6, .5, .5); 
    with g.at(82.6, 0, 97): K.bin_(g)
    fence(g, 88, 84, 88, 120); g.light('alley', 82.6, 3.2, 94, '#ffd090', .9, 7, kind='night'); g.box(82.06, 3.0, 93.8, 82.3, 3.2, 94.2, 'lamp_glow', '#ffd090'); g.anchor('dumpster', 85, 94, 1.1, 2)
    with g.at(71.4, 0, 101.5, -pi / 2): phonebooth(g)
    with g.at(71.5, 0, 113.5, -pi / 2): K.box_(g, 1.4, 1.5, .7, '#8a9498'); g.pic(0, 1.1, .356, .6, .4, 0, 'plain', '#3a5a8a'); g.text(0, 1.1, .36, .24, 'ICE', 0, '#d8e0e8'); g.solid(-.7, -.35, .7, .35, 0, 1.5)
    for z in (91.1, 94.5, 97.9, 104.7, 108.1, 111.5): 
        with g.at(65.6, -.045, z): g.box(-.12, 0, -.9, .12, .12, .9, 'concrete')
    woods(g); hills(g); road_tunnel(g, 1); road_tunnel(g, -1); horizon(g); watertower(g, -58, 86); dead_end(g, -75.4)
    tufts(g)
    # nobody leaves Halbrook
    for b in ((X0 - 1, Z0, X0 + 1.5, Z1), (X1 - 1.5, Z0, X1 + 1, Z1), (X0, Z0 - 1, 48.3, -ZP + .3), (59.7, Z0 - 1, X1, -ZP + .3), (X0, ZP - .3, 48.3, Z1 + 1), (59.7, ZP - .3, X1, Z1 + 1), (48, Z0 - 1, 60, Z0 + 1.5), (48, Z1 - 1.5, 60, Z1 + 1)): g.solid(*b, 0, 5)
    for n, b in dict(backyard=(-1, -10.5, 24.5, .99), side=(22, 1, 25, 12), frontyard=(-1, 12, 24, 19.6), maple=(-75, 19.5, 50, 29), route9=(48.5, -128, 59.5, 128), church=(62, 44, 72, 57), lawn=(20, 29, 48.5, 50), churchLawn=(59.5, 29, 74, 64), gasStore=(26, 54, 34, 64), gasOffice=(26, 54, 29, 59), gasLot=(34, 50, 48.5, 68), woods=(-80, -128, 48, -10.5), shed=(18, -48, 22, -44), tunnel=(41, -43, 48.3, -37), abhouse=(-46, -76, -34, -66), clearing=(-25, -120, 5, -92), stripLot=(59.5, 84, 72, 122)).items(): g.zone(n, *b)
    for n, x, z, a in (('front_walk', 9, 14, 0), ('street_bus', 57.6, 28, pi / 2), ('shed', 19.5, -46, 0), ('tunnel', 46.5, -40, -pi / 2), ('abhouse', -38, -70, 0), ('gas', 27.5, 57.5, -pi / 2), ('backgate', 10.6, -11.5, 0)): g.spawn(n, x, z, a)
    g.anchor('shed_hide', 21.2, -47.2, .9, 1.5); g.anchor('tunnel_sleep', 47.4, -40, .5, 1.9); g.anchor('swings', 66, 37, 1, 3); g.anchor('leafporch', 34, 13.4, .5, 2.6); g.anchor('oak', -10, -110, 2, 3)
    g.J['bounds'] = [X0, Z0, X1, Z1]; g.J['paths'] = dict(woods=[[list(p) for p in q] for q in PATHS])
def fence(g, x0, z0, x1, z1, h=1.75):
    L = hypot(x1 - x0, z1 - z0)
    with g.at(x0, 0, z0, atan2(-(z1 - z0), x1 - x0)):
        g.quad((0, .04, .03), (L, .04, .03), (L, h, .03), (0, h, .03), 'wood_grey', '#8a8070', uv=[(0, 0), (h / 1.6, 0), (h / 1.6, 0), (0, 0)] if False else None); g.quad((L, .04, -.03), (0, .04, -.03), (0, h, -.03), (L, h, -.03), 'wood_grey', '#7a7264'); g.quad((0, h, .03), (L, h, .03), (L, h, -.03), (0, h, -.03), 'wood_grey')
        for i in range(int(L / .3) + 1): x = min(L, i * .3); g.box(x - .012, .04, .03, x + .012, h, .036, 'dark_plastic', skip='nud', sub=9)
        for i in range(int(L / 2.4) + 2): x = min(L, i * 2.4); g.box(x - .055, 0, -.10, x + .055, h + .1, -.03, 'wood_grey', '#7a7060')
        g.solid(0, -.1, L, .06, 0, 2.2)
def hedge(g, x0, z, x1):
    with g.at((x0 + x1) / 2, 0, z): K.bush(g, x1 - x0, 1.05, .75, '#a0a8a0')
def doghouse(g): g.box(-.5, 0, -.6, .5, .7, .6, 'barn', skip='s', solid=True); g.quad((-.5, 0, .6), (-.22, 0, .6), (-.22, .7, .6), (-.5, .7, .6), 'barn'); g.quad((.22, 0, .6), (.5, 0, .6), (.5, .7, .6), (.22, .7, .6), 'barn'); g.quad((-.22, .55, .6), (.22, .55, .6), (.22, .7, .6), (-.22, .7, .6), 'barn'); g.quad((-.22, 0, .58), (.22, 0, .58), (.22, .55, .58), (-.22, .55, .58), 'plain', '#080706'); gable(g, -.5, -.6, .5, .6, .7, .45, 'z', .1, wall='barn', t=.03); g.text(0, .86, .67, .09, 'RUSTY', 0, '#d8c890')
def washing(g, x0, z0, x1, z1):
    for x, z in ((x0, z0), (x1, z1)): g.cyl(x, 0, 2.1, z, .045, n=6, mat='metal'); g.box(x - .03, 2.05, z - .5, x + .03, 2.1, z + .5, 'metal'); g.solid(x - .06, z - .06, x + .06, z + .06)
    g.tube([(x0, 2.05, z0), ((x0 + x1) / 2, 1.92, z0), (x1, 2.05, z1)], .008, 3, 'plain', '#a8a490', caps=False)
    for i, (w, h, c) in enumerate(((1.5, 1.15, '#c0bcae'), (.45, .6, '#6a7a8a'), (1.4, 1.1, '#b0a898'), (.5, .7, '#8a4a40'))): x = x0 + .9 + i * 1.45; g.pic(x, 1.95 - h / 2, z0, w, h, 0, 'cloth', c, two=True, rx=.06 * (i % 2 * 2 - 1))
def playthings(g):
    """things left out on the lawns"""
    with g.at(-41, 0, 16.5, .6): g.box(-.35, .18, -.55, .35, .42, .55, 'plain', '#9a2a20'); [g.at and g.sph(sx * .37, .12, sz * .38, .12, 'dark_plastic', None, 7, 4, (.35, 1, 1)) for sx in (-1, 1) for sz in (-1, 1)]; g.tube([(0, .25, .55), (0, .2, .9), (0, .5, 1.25)], .016, 4, 'metal')
    for x, z, r, l in ((-7.05, 12.25, .2, 1), (-8.95, 12.2, .15, 0), (-36.05, 12.25, .19, 1), (34.95, 12.25, .16, 1), (33.05, 12.2, .2, 0), (-10.95, 29.75, .18, 1), (12.95, 29.75, .2, 1), (31.05, 29.75, .17, 1), (-33.05, 29.75, .2, 0)):
        with g.at(x, .14 if 12 < z < 13 or 29 < z < 30 else 0, z, 0 if z < 20 else pi): Me.pumpkin(g, r, bool(l))
    with g.at(-5.3, 0, 14.2): scarecrow(g)
    for x, z in ((2.6, 32.8), (-24, 33.5)): 
        with g.at(x, 0, z, 1): g.cyl(0, .0, .22, 0, .75, .8, 12, 'plain', '#4a6a7a'); g.cyl(0, .12, .125, 0, .72, n=12, mat='water', cap='u')
    with g.at(20.6, 0, 33, 2): g.box(-.6, .32, -.35, .6, .38, .35, 'wood_grey'); [g.box(-.6, .5 + i * .16, -.42, .6, .62 + i * .16, -.38, 'wood_grey') for i in range(3)]; [g.box(q * .62 - .04, 0, -.4, q * .62 + .04, .58, .4, 'wood_grey') for q in (-1, 1)]; g.solid(-.6, -.4, .6, .4, 0, .9)
    with g.at(43.5, 0, 31, pi - .3): [g.box(q * .5 - .04, 0, -.03, q * .5 + .04, 1.3, .03, 'wood_white') for q in (-1, 1)]; g.pic(0, .95, .035, 1.05, .65, 0, 'sign_forsale'); g.solid(-.5, -.05, .5, .05, 0, 1.2)
def scarecrow(g): g.box(-.03, 0, -.03, .03, 1.5, .03, 'wood_grey'); g.box(-.6, 1.12, -.02, .6, 1.17, .02, 'wood_grey'); g.hull4([(-.2, .6, .1), (.2, .6, .1), (.2, .6, -.1), (-.2, .6, -.1)], [(-.24, 1.25, .09), (.24, 1.25, .09), (.24, 1.25, -.09), (-.24, 1.25, -.09)], 'cloth', '#7a3a2c', base=True); [g.hull4([(s * .24 - .07 * 0, 1.08, .07), (s * .56, 1.08, .06), (s * .56, 1.08, -.06), (s * .24, 1.08, -.07)][::s], [(s * .24, 1.22, .07), (s * .56, 1.20, .06), (s * .56, 1.20, -.06), (s * .24, 1.22, -.07)][::s], 'cloth', '#7a3a2c', base=True) for s in (1, -1)]; g.sph(0, 1.45, 0, .16, 'cloth', '#b89a68', 8, 6); g.cyl(0, 1.52, 1.54, 0, .3, n=10, mat='cloth', tint='#5a4a30'); g.cyl(0, 1.54, 1.74, 0, .16, .1, 8, 'cloth', '#5a4a30'); g.solid(-.15, -.15, .15, .15)
def swings(g):
    for z in (35.2, 38.8):
        for s in (-1, 1): g.tube([(66 + s * 1.1, 0, z), (66, 2.55, z)], .045, 6, 'metal', '#7a4a3a')
        g.solid(65.0, z - .1, 67.0, z + .1, 0, 2)
    g.tube([(66, 2.55, 35.0), (66, 2.55, 39.0)], .05, 6, 'metal', '#7a4a3a')
    for i, z in enumerate((36.2, 37.8)):
        with g.part('swing%d' % i, 66, 2.5, z, kind='swing'): [g.tube([(0, 0, d), (0, -2.02, d)], .012, 4, 'metal', caps=False) for d in (-.25, .25)]; g.box(-.16, -2.07, -.28, .16, -2.02, .28, 'dark_plastic')
def phonebooth(g): [g.box(a * .42 - .03, 0, b * .42 - .03, a * .42 + .03, 2.2, b * .42 + .03, 'metal', '#5a6a70') for a in (-1, 1) for b in (-1, 1)]; g.box(-.48, 2.2, -.48, .48, 2.42, .48, 'metal', '#3a5a7a'); g.text(0, 2.31, .485, .12, 'PHONE', 0, '#d8e0e8'); [g.pic(*q, .8, 1.7, r, 'glass', two=True) for q, r in (((-.42, 1.2, 0), pi / 2), ((.42, 1.2, 0), pi / 2), ((0, 1.2, -.42), 0))]; g.box(-.15, 1.1, -.40, .15, 1.6, -.28, 'dark_plastic'); g.quad((-.08, 1.3, -.275), (.08, 1.3, -.275), (.08, 1.5, -.275), (-.08, 1.5, -.275), 'keys', fit=True, sub=9); g.box(-.1, 2.17, -.1, .1, 2.2, .1, 'lamp_glow', '#d8e8f0'); g.solid(-.46, -.46, .46, .46, 0, 2.2); g.light('phonebooth', 0, 2.0, .2, '#c8e0f0', .7, 4.5, kind='night')
def dumpster(g, x, z):
    with g.at(x, 0, z, -pi / 2):
        g.hull4([(-1.0, .12, .55), (1.0, .12, .55), (1.0, .12, -.55), (-1.0, .12, -.55)], [(-1.05, 1.25, .75), (1.05, 1.25, .75), (1.05, 1.25, -.6), (-1.05, 1.25, -.6)], 'rust', '#6a8a70', cap=False); g.quad((-1.0, 1.0, .7), (1.0, 1.0, .7), (1.0, 1.0, -.55), (-1.0, 1.0, -.55), 'leafpile', '#3a3834'); g.solid(-1.05, -.6, 1.05, .75, 0, 1.3)
        with g.part('dump_lid', 0, 1.26, -.6): g.box(-1.06, 0, 0, 1.06, .04, 1.4, 'dark_plastic', '#8a9a8a')
def rail(g, x, z0, z1):
    n = int((z1 - z0) / 3); [g.box(x - .05, 0, z0 + (z1 - z0) * i / n - .05, x + .05, .62, z0 + (z1 - z0) * i / n + .05, 'wood_grey') for i in range(n + 1)]; s = -1 if x > 54 else 1; g.quad(*(((x + s * .06, .35, z1), (x + s * .06, .35, z0), (x + s * .06, .66, z0), (x + s * .06, .66, z1)) if s > 0 else ((x + s * .06, .35, z0), (x + s * .06, .35, z1), (x + s * .06, .66, z1), (x + s * .06, .66, z0))), 'metal', '#8a8a80', sub=6); g.solid(x - .1, z0, x + .1, z1, 0, 1.5)
def watertower(g, x, z):
    for a in range(4): t = a * pi / 2 + .78; g.tube([(x + cos(t) * 5, 0, z + sin(t) * 5), (x + cos(t) * 3.4, 15, z + sin(t) * 3.4)], .28, 6, 'metal', '#6a6c64')
    g.lathe([(.01, 14), (3.2, 15), (4.4, 17), (4.4, 20.5), (3.6, 22.4), (.01, 23.8)], 14, 'metal', '#8a8c82', x, z); g.cyl(x, 0, 15, z, .5, n=8, mat='metal', tint='#6a6c64', cap=''); g.text(x + 4.42, 18.8, z, 1.2, 'HALBROOK', pi / 2, '#2a2c28')
def land(x, z): return max(_land(x, z), knoll(min(max(x, X0), 200), min(z, ZP)) if z > 50 else -1)
def _land(x, z):
    """height of the hills round the town: 0 at its edge, a steep cutting where Route 9 goes in"""
    dx = max(X0 - x, x - X1, 0); dz = max(abs(z) - ZP, 0); d = hypot(dx, dz)
    if d <= 0: return 0 if dz <= 0 and abs(z) < ZP else rim(x)
    t = min(1, d / 46); wave = sin(x * .047 + 1.3) * cos(z * .039 - .7) + .55 * sin(x * .021 + z * .031 + 2); up = t * t * (3 - 2 * t) * (15 + 5 * wave); up += min(1, d / 10) * (.7 * sin(x * .31 + z * .17) + .5 * sin(x * .13 - z * .27))
    return max(.2, up) + (rim(x) * max(.35, 1 - dz / 60) if dz > 0 else 0)
def knoll(x, z):
    """the wooded hill that fills the south-west, from behind the gardens and the gas station to the road; below 0 where there is none"""
    if z <= 50 or x >= 43 or (x > 19 and z <= 71): return -1
    d = min(z - 50, 43 - x, hypot(max(19 - x, 0), max(z - 71, 0))); t = min(1, d / 24); return -.08 + t * t * (3 - 2 * t) * (8.6 + 1.8 * sin(x * .09 + 1) * cos(z * .07)) + min(1, d / 8) * .5 * sin(x * .37 + z * .21)
def rim(x): return 9.4 * min(1, max(0, (21 - abs(x - 54)) / 13.0))
def hills(g):
    out = [0, 6, 13, 21, 30, 41, 54, 70, 90]; near_ = [q for q in range(30, 80, 4)]
    xs = sorted({X0 - o for o in out} | {X1 + o for o in out} | {float(q) for q in range(X0 + 9, 29, 9)} | {float(q) for q in near_}); zs = sorted({-ZP - o for o in out} | {ZP + o for o in out} | {float(q) for q in range(-ZP + 9, ZP - 4, 9)}); R = np.random.default_rng(12); g.noao = False
    for x0, x1 in zip(xs[:-1], xs[1:]):
        for z0, z1 in zip(zs[:-1], zs[1:]):
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            if X0 < cx < X1 and abs(cz) < ZP: continue
            hs = [land(*p) for p in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]; h = sum(hs) / 4; k = .78 + .3 * R.random(); warm = .5 + .5 * sin(cx * .06 + cz * .045)
            t = (k * (.92 + .22 * warm), k * (.86 + .02 * warm), k * (.70 - .10 * warm)) if h > 2.2 else (k * .95, k * .95, k * .82); g.quad((x0, hs[0], z1), (x1, hs[1], z1), (x1, hs[2], z0), (x0, hs[3], z0), 'forest' if h > 2.2 else 'grass', t, sub=99)
    # woods on the slopes, thinner higher up; the first row stands low and hides the seam
    X = [float(q) for q in range(-76, 16, 7)] + [19., 24., 30., 36., 43.]; X[0] = float(X0); Z = [50., 54., 59., 65., 71., 78., 86., 95., 105., 114., float(ZP)]; out_ = lambda x, z: x > 43 or z < 50 or (x > 19 and z < 71)
    for x0, x1 in zip(X[:-1], X[1:]):
        for z0, z1 in zip(Z[:-1], Z[1:]):
            if x0 >= 19 and z1 <= 71: continue
            hs = [max(-.08, knoll(*p)) for p in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]; k = .78 + .3 * R.random(); w = .5 + .5 * sin(x0 * .06 + z0 * .045); f = sum(hs) / 4 > 1.6; g.quad((x0, hs[0], z1), (x1, hs[1], z1), (x1, hs[2], z0), (x0, hs[3], z0), 'forest' if f else 'grass', (k * (.92 + .22 * w), k * (.86 + .02 * w), k * (.70 - .10 * w)) if f else (k * .95, k * .95, k * .82), sub=99)
    for _ in range(150):
        x, z = X0 + 4 + R.random() * (38 - X0), 61 + R.random() * (ZP - 62); y = knoll(x, z) - .4
        if y < .9 or abs(x + 58) < 9 and abs(z - 86) < 9: continue
        h = 7 + R.random() * 5; a = R.random() * 3
        if R.random() < .6: [g.pic(x, y + h * .5, z, h * .48, h, a + pi * i / 2, 'pine', (.8 + .25 * R.random(),) * 3, two=True) for i in range(2)]
        else: h *= .85; g.cards(x, y, z, h * .85, h, ('foliage_brown', 'foliage_orange')[int(R.random() * 2)], 2, (.8 + .3 * R.random(),) * 3, ry=a)
    n = 0
    for _ in range(4000):
        if n > 330: break
        x, z = X0 - 60 + R.random() * (X1 - X0 + 120), -ZP - 60 + R.random() * (2 * ZP + 120); dx = max(X0 - x, x - X1, 0); dz = max(abs(z) - ZP, 0); d = hypot(dx, dz)
        if d < 3 or d > 56 or R.random() < d / 80 or abs(x - 54) < 21 and dz < 7: continue
        y = land(x, z) - .4; h = 7 + R.random() * 6; a = R.random() * 3; n += 1
        if R.random() < .62: [g.pic(x, y + h * .5, z, h * .48, h, a + pi * i / 2, 'pine', (.8 + .25 * R.random(),) * 3, two=True) for i in range(2)]
        else: h *= .85; g.cards(x, y, z, h * .85, h, ('foliage_brown', 'foliage_orange')[int(R.random() * 2)], 2, (.8 + .3 * R.random(),) * 3, ry=a)
def road_tunnel(g, s):
    """Route 9 leaves the valley through the hillside: a stone front, and a bore that is dark after a few steps. s = 1 south, -1 north"""
    cx, hw, sp, up, N = 54, 5.75, 3.0, 3.5, 12; F = s * ZP; arc = [(cx - hw * cos(pi * i / N), sp + up * sin(pi * i / N)) for i in range(N + 1)]
    q = lambda a, b, c, d, *k, **m: g.quad(*((a, b, c, d) if s < 0 else (b, a, d, c)), *k, **m)      # written for the north front (faces south, +z)
    # the front: beside the mouth, above it, and out along the wings as they step down with the slope
    top = 9.4; xs = [33, 37, 40, 43, 46, cx - hw]; st = 'stone_block'
    for side in (-1, 1):
        X = xs if side < 0 else [2 * cx - x for x in xs][::-1]
        for a, b in zip(X[:-1], X[1:]): q((a, -.2, F), (b, -.2, F), (b, max(rim(b), .05), F), (a, max(rim(a), .05), F), st)
        for a, b in zip(X[:-1], X[1:]): q((a, max(rim(a), .05) - .04, F - s * .35), (b, max(rim(b), .05) - .04, F - s * .35), (b, max(rim(b), .05) + .28, F - s * .35), (a, max(rim(a), .05) + .28, F - s * .35), 'concrete', '#8a877c'); g.quad(*([(a, rim(a) + .28, F + .35), (b, rim(b) + .28, F + .35), (b, rim(b) + .28, F - .35), (a, rim(a) + .28, F - .35)]), 'concrete', '#a09c90')
        x = cx + side * (hw + .95); g.box(x - .6, -.1, F - .45, x + .6, top + .15, F + .45, st, '#d8d4c8', skip='d'); g.box(x - .72, top + .15, F - .57, x + .72, top + .5, F + .57, 'concrete', '#a09c90')
    for (xa, ya), (xb, yb) in zip(arc[:-1], arc[1:]): q((xa, ya, F), (xb, yb, F), (xb, top, F), (xa, top, F), st)
    g.box(cx - hw - .4, top - .1, F - .42, cx + hw + .4, top + .3, F + .42, 'concrete', '#a09c90')
    # the ring of cut stones round the mouth
    ring = [(cx - hw, 0), (cx - hw, 1.5)] + arc + [(cx + hw, 1.5), (cx + hw, 0)]
    for i, ((xa, ya), (xb, yb)) in enumerate(zip(ring[:-1], ring[1:])):
        o = lambda x, y: (x + (x - cx) / hw * .62, y + max(0, (y - sp) / up) * .66); (ua, va), (ub, vb) = o(xa, ya), o(xb, yb); z = F - s * .16; c = ('#c8c2b2', '#b0aa9a')[i % 2]; q((ua, va, z), (xa, ya, z), (xb, yb, z), (ub, vb, z), 'concrete', c) if False else q(*((xa, ya, z), (xb, yb, z), (ub, vb, z), (ua, va, z)), 'concrete', c)
        q((ua, va, z), (ub, vb, z), (ub, vb, F), (ua, va, F), 'concrete', '#6e6a60')
    g.box(cx - .45, sp + up - .1, F - .34, cx + .45, sp + up + 1.0, F + .1, 'concrete', '#c0baa8'); 
    with g.at(cx, sp + up + 1.55, F - s * .03, 0 if s < 0 else pi): g.box(-1.5, -.32, -.05, 1.5, .32, .06, 'concrete', '#8a8678'); g.text(0, 0, .066, .34, '1931', 0, '#26241e')
    # inside
    D = [0, 2.5, 5, 7.5, 10, 13, 16, 20, 25, 31, 40, 52, 70]; bore = [(cx - hw, 0), (cx - hw, 1.5)] + arc + [(cx + hw, 1.5), (cx + hw, 0)]; F0 = F - s * .16
    for d0, d1 in zip(D[:-1], D[1:]):
        za, zb = (F0 if d0 == 0 else F + s * d0), F + s * d1
        for i, ((xa, ya), (xb, yb)) in enumerate(zip(bore[:-1], bore[1:])): v = [i * .8, i * .8 + .8]; q((xa, ya, za), (xa, ya, zb), (xb, yb, zb), (xb, yb, za), 'tunnel_wall', uv=[(d0 / 3, v[0]), (d1 / 3, v[0]), (d1 / 3, v[1]), (d0 / 3, v[1])] if s < 0 else [(d1 / 3, v[0]), (d0 / 3, v[0]), (d0 / 3, v[1]), (d1 / 3, v[1])], sub=99)
        a, b = min(za, zb), max(za, zb)
        if d1 > 6: a, b = (max(a, Z1), b) if s > 0 else (a, min(b, Z0)); [g.quad((x0, y, b), (x1, y, b), (x1, y, a), (x0, y, a), m, sub=9) for x0, x1, y, m in ((50, 58, -.045, 'asphalt'), (cx - hw, 50, 0, 'sidewalk'), (58, cx + hw, 0, 'sidewalk'))]; g.quad((50, -.06, b), (50, -.06, a), (50, 0, a), (50, 0, b), 'concrete', '#8a867c', sub=9); g.quad((58, -.06, a), (58, -.06, b), (58, 0, b), (58, 0, a), 'concrete', '#8a867c', sub=9)
    for d in range(6, 40, 6): z = F + s * d; g.quad((53.93, -.035, z + 1.7), (54.07, -.035, z + 1.7), (54.07, -.035, z - 1.7), (53.93, -.035, z - 1.7), 'road_line', '#c8a84a', sub=9)
    q((cx - hw - 1, -.6, F + s * 66), (cx + hw + 1, -.6, F + s * 66), (cx + hw + 1, 7, F + s * 66), (cx - hw - 1, 7, F + s * 66), 'black', sub=9)
    # and a black floor under the floor, so no hairline between two slabs ever shows the sky
    a, b = sorted((F - s * 1, F + s * 67)); g.quad((cx - hw - .9, -.1, b), (cx + hw + .9, -.1, b), (cx + hw + .9, -.1, a), (cx - hw - .9, -.1, a), 'black', sub=6)
    # a cable tray, dead lamps, and one that still works, too far in to help
    for x in (cx - hw + .5, cx + hw - .5): g.box(x - .1, 3.6, min(F + s * 1, F + s * 40), x + .1, 3.68, max(F + s * 1, F + s * 40), 'metal', '#3a3a36', sub=8)
    for i, d in enumerate((5, 12, 19, 26)): g.box(cx - .25, sp + up - .32, F + s * d - .6, cx + .25, sp + up - .1, F + s * d + .6, 'metal', '#4a4a44'); g.box(cx - .2, sp + up - .36, F + s * d - .5, cx + .2, sp + up - .32, F + s * d + .5, 'lamp_off')
    # a sign before it: headlights on
    with g.at(59.9 if s > 0 else 47.9, 0, F - s * 9, pi if s > 0 else 0): g.cyl(0, 0, 2.9, -.04, .04, n=6, mat='metal'); g.box(-.5, 2.0, -.015, .5, 2.9, .015, 'plain', '#c8a02c'); g.text(0, 2.68, .02, .13, 'TUNNEL', 0, '#1c1a14'); g.text(0, 2.42, .02, .13, 'TURN ON', 0, '#1c1a14'); g.text(0, 2.2, .02, .13, 'LIGHTS', 0, '#1c1a14'); g.solid(-.05, -.09, .05, .05, 0, 2)
def dead_end(g, x):
    """Maple Court stops at the hill"""
    for z in (21.6, 24.3, 27.0): g.box(x - .06, -.05, z - .06, x + .06, 1.15, z + .06, 'wood_grey')
    for y in (.45, .85):
        for i in range(9): z0 = 21.2 + i * .69; g.box(x + .06, y, z0, x + .10, y + .24, z0 + .69, 'plain', ('#c8c2b0', '#8a2418')[i % 2], sub=9)
    g.box(x + .10, 1.0, 23.7, x + .13, 1.6, 24.9, 'plain', '#c8a02c'); g.text(x + .135, 1.42, 24.3, .15, 'DEAD', pi / 2, '#1c1a14'); g.text(x + .135, 1.18, 24.3, .15, 'END', pi / 2, '#1c1a14'); g.solid(x - .1, 20.8, x + .14, 27.8, 0, 1.6)
def horizon(g):
    """rows of trees close the edges of town"""
    R = np.random.default_rng(77)
    def row(xs, zs, dens=4.2):
        for x, z in zip(xs, zs):
            h = 8 + R.random() * 5; 
            with g.at(x + (R.random() - .5) * 2, max(0, knoll(x, z) - .3), z + (R.random() - .5) * 2, R.random() * 3):
                if R.random() < .7: [g.pic(0, h * .52, 0, h * .5, h, pi * i / 2, 'pine', two=True) for i in range(2)]
                else: g.cards(0, 0, 0, h * .7, h * .9, 'foliage_brown', 2)
    z = np.arange(-6, 118, 3.4)
    for o in (0, 4): row([-77 + o] * len([q for q in z if not 17 < q < 31]), [q for q in z if not 17 < q < 31]); 
    z2 = np.arange(-116, 118, 3.6); row([90.5] * len(z2), z2); z3 = np.arange(-116, 24, 4.2); row([64.5] * len(z3), z3); row([71] * len(z3), z3)
    x = np.arange(-74, 18, 3.6)
    for o in (0, 4.5, 9): row(x, [49.5 + o] * len(x))
    x = np.arange(-70, 34, 5); row(x, [119.5] * len(x)); x = np.arange(76, 90, 3.4); row(x, [123.5] * len(x)); x = np.arange(26, 44, 3.6); row(x, [73] * len(x)); z = np.arange(76, 116, 3.6); row([42] * len(z), z); row([37.5] * len(z), z)
    for b in ((-76, 47.5, 24, 48.2), (18.6, 48, 19.2, 70), (18.6, 69, 48, 69.8), (43.8, 70, 44.6, 126), (61, -126, 61.6, 18)): g.solid(*b, 0, 4)
def tufts(g):
    R = np.random.default_rng(5); n = 0
    areas = [(-1, 12.2, 15.6, 19), (-1, -9.6, 24, -.6), (-27, 1, -14, 18.6), (-48, 12, -14, 18.6), (24.8, 12, 47, 18.6), (-48, 29.4, 47, 31), (60, 29.6, 90, 43), (60, 58, 88, 69), (-28, 31, -17, 44), (-3, 31, 5, 44), (19, 31, 25, 44), (39, 31, 47, 44)]
    tot = sum((c - a) * (d - b) for a, b, c, d in areas)
    for a, b, c, d in areas:
        for _ in range(int(620 * (c - a) * (d - b) / tot)):
            x, z = a + R.random() * (c - a), b + R.random() * (d - b)
            if 8.2 < x < 9.8 and 12 < z < 19.6 or 15.8 < x < 22.2 and z > 11: continue
            s = .34 + R.random() * .3; g.cards(x, 0, z, s, s * .55, 'tuft', 2, tint=('#b0a878', '#a0a070', '#c0b080')[int(R.random() * 3)], ry=R.random() * 3)
