"""World kit. Everything is written in map space (x east, y up, z south, metres) and exported for Unity (x, y, -z).
Faces keep a material (= texture name), a tint and a group; groups become separate objects, dynamic ones with their own pivot."""
import bpy, math, json, os, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from px import hexc, rng
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORLD = os.path.join(ROOT, 'Assets/_Game/Art/World')
# metres one texture tile covers
TILE = dict(siding=1.7, brick=1.5, brick_dark=1.5, brick_tan=1.5, shingle=2.4, floor_wood=1.8, floor_wood_dark=1.8, wood=1.0, wood_dark=1.0, wood_red=1.0, wood_white=1.2, wood_grey=1.6, panel=1.3, barn=1.8, wp_kitchen=1.3, wp_hall=1.3, wp_sarah=1.3, wp_parents=1.3, wp_living=1.3,
    wp_ray=2.2, plaster=2.6, paint=2.0, ceiling=2.4, ceiling_tile=1.2, tile_bath=1.2, lino=1.6, lino_green=1.6, floor_tile_red=1.6, concrete=3, cinder=1.7, foundation=1.8, asphalt=4, sidewalk=2, grass=3.2, grass_leaves=3.2, forest=3.4, dirt=3, dirt_path=2.6, gravel=2.2, leafpile=1.6, water=5, cloth=.9, couch=.9,
    blanket=1.2, quilt=1.2, curtain=.9, metal=1.2, rust=1.4, plain=1.0, dark_plastic=.6, counter=1.0, pegboard=.6, corrugated=1.6, hedge=1.5, bark=1.0, redwall=2.4, velvet=2.0, roots=2.2, carpet_brown=1.4, carpet_blue=1.4, carpet_pink=1.4, carpet_red=1.4, carpet_grey=1.4, chainlink=.5, awning=1.0, stone_block=2.6, tunnel_wall=3, culvert=2.7, cell_wall=3.1, cell_wall_up=3.1, cell_floor=2.8, roof_tar=3.2, prison_wall=5, grate=.6)
NOSUB = {'glow', 'smoke', 'flame', 'blob'}
def col(c): return np.array([1., 1, 1]) if c is None else (hexc(c) if isinstance(c, str) else np.asarray(c, float))

class Geo:
    def __init__(s, name, sub=1.0, seed=1):
        s.name = name; s.sub = sub; s.F = []; s.M = [np.eye(4)]; s.group = 'static'; s.tint = None; s.r = rng(seed); s.dyn = {}; s.noao = False; s.basic = False
        s.J = dict(name=name, anchors={}, spawns={}, zones={}, lights=[], solids=[], doors=[], dyn=[], windows=[], paths={}, bounds=None, marks={})
    # ---- transforms
    class _At:
        def __init__(s, g, m): s.g, s.m = g, m
        def __enter__(s): s.g.M.append(s.g.M[-1] @ s.m); return s.g
        def __exit__(s, *a): s.g.M.pop()
    def at(s, x=0, y=0, z=0, ry=0, rx=0, rz=0, k=1):
        kx, ky, kz = k if isinstance(k, tuple) else (k, k, k); m = np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z')) @ np.diag([kx, ky, kz, 1.0]); return Geo._At(s, m)
    class _Grp:
        def __init__(s, g, n): s.g, s.n = g, n
        def __enter__(s): s.o = s.g.group; s.g.group = s.n; return s.g
        def __exit__(s, *a): s.g.group = s.o
    def part(s, name, x=0, y=0, z=0, ry=0, **meta):
        """a separate object with its own pivot; geometry inside is written relative to the pivot"""
        full = s.w((x, y, z)); s.dyn[name] = full; s.J['dyn'].append(dict(name=name, pos=[round(float(c), 4) for c in full], ry=float(ry + s.yaw()), **meta)); g = s
        class Both:
            def __enter__(q): q.a = Geo._Grp(g, name); q.b = g.at(x, y, z, ry); q.a.__enter__(); q.b.__enter__(); return g
            def __exit__(q, *a): q.b.__exit__(); q.a.__exit__()
        s.J['dyn'][-1]['m'] = None; s._pm = getattr(s, '_pm', {}); s._pm[name] = s.M[-1] @ np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y')); return Both()
    def yaw(s): m = s.M[-1]; return math.atan2(m[0, 2], m[2, 2])
    def w(s, p): m = s.M[-1]; return (m @ np.array([p[0], p[1], p[2], 1.0]))[:3]
    # ---- faces
    def poly(s, pts, uv, mat, tint=None, sub=None):
        t = col(tint) * (col(s.tint) if s.tint is not None else 1); s.F.append(([s.w(p) for p in pts], [tuple(u) for u in uv], mat, t, s.group, sub, s.noao, s.basic))
    def quad(s, a, b, c, d, mat, tint=None, uv=None, fit=False, sub=None):
        """a b c d run counter-clockwise seen from the front; a = lower left"""
        a, b, c, d = map(lambda p: np.array(p, float), (a, b, c, d))
        if uv is None:
            if fit: uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            else:
                k = TILE.get(mat, 1.0); W = [s.w(p) for p in (a, b, c, d)]; n = np.cross(W[1] - W[0], W[3] - W[0]); n = n / (np.linalg.norm(n) + 1e-9)
                if abs(n[1]) > .8: uv = [(p[0] / k, -p[2] / k) for p in W]
                else: u = np.array([n[2], 0, -n[0]]); u /= np.linalg.norm(u) + 1e-9; vv = np.cross(n, u); uv = [(p @ u / k, p @ vv / k) for p in W]
        s.poly([a, b, c, d], uv, mat, tint, sub)
    def box(s, x0, y0, z0, x1, y1, z1, mat, tint=None, skip='', solid=False, fit='', mats=None, sub=None):
        """skip / fit: letters of faces w(est) e(ast) d(own) u(p) n(orth, -z) s(outh, +z)"""
        mats = mats or {}; f = lambda k: k in fit; q = lambda k, *p: None if k in skip else s.quad(*p, mats.get(k, mat), tint, fit=f(k), sub=sub)
        q('w', (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)); q('e', (x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)); q('s', (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)); q('n', (x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))
        q('u', (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)); q('d', (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
        if solid: s.solid(x0, z0, x1, z1, y0, y1)
    def cbox(s, x, y, z, w, h, d, mat, tint=None, **k): s.box(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, mat, tint, **k)
    def bevel(s, x0, y0, z0, x1, y1, z1, b, mat, tint=None, **k):
        """a box with its top edges cut, for cushions, cars, appliances"""
        s.box(x0, y0, z0, x1, y1 - b, z1, mat, tint, skip='u'); s.hull4([(x0, y1 - b, z1), (x1, y1 - b, z1), (x1, y1 - b, z0), (x0, y1 - b, z0)], [(x0 + b, y1, z1 - b), (x1 - b, y1, z1 - b), (x1 - b, y1, z0 + b), (x0 + b, y1, z0 + b)], mat, tint)
    def hull4(s, lo, hi, mat, tint=None, cap=True, base=False):
        for i in range(4): j = (i + 1) % 4; s.quad(lo[i], lo[j], hi[j], hi[i], mat, tint)
        if cap: s.quad(hi[0], hi[1], hi[2], hi[3], mat, tint)
        if base: s.quad(lo[3], lo[2], lo[1], lo[0], mat, tint)
    def cyl(s, x, y0, y1, z, r0, r1=None, n=8, mat='metal', tint=None, cap='ud', vtile=None, open_=False):
        r1 = r0 if r1 is None else r1; k = TILE.get(mat, 1.0); P = lambda r, y, i: (x + math.sin(2 * math.pi * i / n) * r, y, z + math.cos(2 * math.pi * i / n) * r); per = max(1, round(2 * math.pi * max(r0, r1) / k)); 
        for i in range(n): u0, u1 = i / n * per, (i + 1) / n * per; s.poly([P(r0, y0, i), P(r0, y0, i + 1), P(r1, y1, i + 1), P(r1, y1, i)], [(u0, 0), (u1, 0), (u1, (y1 - y0) / (vtile or k)), (u0, (y1 - y0) / (vtile or k))], mat, tint)
        for t, r, y in (('u', r1, y1), ('d', r0, y0)):
            if t in cap and r > .001:
                for i in range(n): a, b = P(r, y, i), P(r, y, i + 1); q = [(x, y, z), a, b] if t == 'u' else [(x, y, z), b, a]; s.poly(q, [((p[0] - x) / k + .5, (p[2] - z) / k + .5) for p in q], mat, tint)
    def lathe(s, prof, n=10, mat='plain', tint=None, x=0, z=0):
        for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]): s.cyl(x, y0, y1, z, max(r0, .0005), max(r1, .0005), n, mat, tint, cap='')
    def sph(s, x, y, z, r, mat, tint=None, n=8, m=5, k=(1, 1, 1)):
        P = lambda i, j: (x + math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n) * r * k[0], y + math.cos(math.pi * j / m) * r * k[1], z + math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n) * r * k[2])
        for j in range(m):
            for i in range(n): p = [P(i, j + 1), P(i + 1, j + 1), P(i + 1, j), P(i, j)]; uv = [(i / n, 1 - (j + 1) / m), ((i + 1) / n, 1 - (j + 1) / m), ((i + 1) / n, 1 - j / m), (i / n, 1 - j / m)]; q = [0, 1, 2, 3] if 0 < j < m - 1 else ([0, 1, 2] if j == 0 else [0, 2, 3]); s.poly([p[a] for a in q], [uv[a] for a in q], mat, tint)
    def tube(s, pts, r, n=6, mat='metal', tint=None, caps=True):
        pts = [np.array(p, float) for p in pts]; rr = r if isinstance(r, (list, tuple)) else [r] * len(pts); rows = []; k = TILE.get(mat, 1.0); L = 0; vs = [0]
        for i, p in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; a = np.cross(d, (0, 1, 0)) if abs(d[1]) < .95 else np.cross(d, (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); rows.append([p + (a * math.cos(2 * math.pi * q / n) + b * math.sin(2 * math.pi * q / n)) * rr[i] for q in range(n)])
            if i: L += np.linalg.norm(p - pts[i - 1]); vs.append(L / k)
        for i in range(len(pts) - 1):
            for q in range(n): e = (q + 1) % n; s.poly([rows[i][q], rows[i][e], rows[i + 1][e], rows[i + 1][q]], [(q / n, vs[i]), ((q + 1) / n, vs[i]), ((q + 1) / n, vs[i + 1]), (q / n, vs[i + 1])], mat, tint)
        if caps: s.poly(rows[0][::-1], [(.5 + math.cos(q) * .3, .5 + math.sin(q) * .3) for q in range(n)], mat, tint); s.poly(rows[-1], [(.5 + math.cos(q) * .3, .5 + math.sin(q) * .3) for q in range(n)], mat, tint)
    def pic(s, x, y, z, w, h, ry, mat, tint=None, rx=0, two=False):
        """a flat picture, centre at x y z, facing +z turned by ry"""
        with s.at(x, y, z, ry, rx):
            s.quad((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), mat, tint, fit=True, sub=99)
            if two: s.quad((w / 2, -h / 2, 0), (-w / 2, -h / 2, 0), (-w / 2, h / 2, 0), (w / 2, h / 2, 0), mat, tint, uv=[(1, 0), (0, 0), (0, 1), (1, 1)], sub=99)
    def flat(s, x, y, z, w, d, ry, mat, tint=None): s.pic(x, y, z, w, d, 0, mat, tint) if False else s._flat(x, y, z, w, d, ry, mat, tint)
    def _flat(s, x, y, z, w, d, ry, mat, tint=None):
        with s.at(x, y, z, ry): s.quad((-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, -d / 2), mat, tint, fit=True, sub=99)
    def text(s, x, y, z, h, txt, ry=0, tint=None):
        """small raised lettering from the pixel letters"""
        from px import F57
        u = h / 7; w = len(txt) * 6 * u - u
        with s.at(x, y, z, ry):
            for i, ch in enumerate(txt):
                for r, row in enumerate(F57.get(ch, [0] * 7)):
                    c = 0
                    while c < 5:
                        if row >> (4 - c) & 1:
                            e = c
                            while e < 5 and row >> (4 - e) & 1: e += 1
                            X0, X1, Y = -w / 2 + (i * 6 + c) * u, -w / 2 + (i * 6 + e) * u, h / 2 - r * u; s.quad((X0, Y - u, 0), (X1, Y - u, 0), (X1, Y, 0), (X0, Y, 0), 'plain', tint, sub=9); c = e
                        else: c += 1
    def cards(s, x, y, z, w, h, mat, n=2, tint=None, ry=0):
        for i in range(n): s.pic(x, y + h / 2, z, w, h, ry + math.pi * i / n, mat, tint, two=True)
    # ---- walls with holes
    def wall(s, axis, a0, a1, c, y0, y1, side, mat, holes=(), tint=None):
        """one-sided wall face. axis 'x': runs along x at z = c; axis 'z': runs along z at x = c. side: +1 faces +axis, -1 the other way. holes: (centre, width, y0, y1)"""
        cuts = sorted(holes, key=lambda h: h[0]); x = a0; parts = []
        for hc, w, h0, h1 in cuts:
            l, r = hc - w / 2, hc + w / 2
            if l > x + 1e-4: parts.append((x, l, y0, y1))
            if h0 > y0 + 1e-4: parts.append((l, r, y0, h0))
            if h1 < y1 - 1e-4: parts.append((l, r, h1, y1))
            x = r
        if x < a1 - 1e-4: parts.append((x, a1, y0, y1))
        for l, r, b, t in parts:
            if axis == 'x': q = [(l, b, c), (r, b, c), (r, t, c), (l, t, c)] if side > 0 else [(r, b, c), (l, b, c), (l, t, c), (r, t, c)]
            else: q = [(c, b, r), (c, b, l), (c, t, l), (c, t, r)] if side > 0 else [(c, b, l), (c, b, r), (c, t, r), (c, t, l)]
            s.quad(*q, mat, tint)
    def reveal(s, axis, hc, w, h0, h1, c0, c1, mat, tint=None, sill=True):
        """the inside faces of a hole through a wall from c0 to c1"""
        l, r = hc - w / 2, hc + w / 2
        if axis == 'x':
            s.quad((l, h0, c1), (l, h0, c0), (l, h1, c0), (l, h1, c1), mat, tint); s.quad((r, h0, c0), (r, h0, c1), (r, h1, c1), (r, h1, c0), mat, tint); s.quad((l, h1, c0), (r, h1, c0), (r, h1, c1), (l, h1, c1), mat, tint)
            if sill: s.quad((l, h0, c1), (r, h0, c1), (r, h0, c0), (l, h0, c0), mat, tint)
        else:
            s.quad((c0, h0, l), (c1, h0, l), (c1, h1, l), (c0, h1, l), mat, tint); s.quad((c1, h0, r), (c0, h0, r), (c0, h1, r), (c1, h1, r), mat, tint); s.quad((c0, h1, l), (c1, h1, l), (c1, h1, r), (c0, h1, r), mat, tint)
            if sill: s.quad((c0, h0, r), (c1, h0, r), (c1, h0, l), (c0, h0, l), mat, tint)
    def solid(s, x0, z0, x1, z1, y0=0, y1=2.4, tag=None):
        a = s.w(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); m = s.M[-1]; k = np.linalg.norm(m[:3, 0]); d = dict(c=[round(float(v), 3) for v in a], s=[round(abs(x1 - x0) * k, 3), round(max(.05, abs(y1 - y0) * np.linalg.norm(m[:3, 1])), 3), round(abs(z1 - z0) * np.linalg.norm(m[:3, 2]), 3)], ry=round(s.yaw(), 4))
        if tag: d['tag'] = tag
        s.J['solids'].append(d)
    # ---- data
    def anchor(s, n, x, z, y=0, r=1.4): p = s.w((x, y, z)); s.J['anchors'][n] = dict(p=[round(float(c), 3) for c in p], r=r)
    def spawn(s, n, x, z, yaw=0): p = s.w((x, 0, z)); s.J['spawns'][n] = dict(p=[round(float(c), 3) for c in p], yaw=yaw)
    def zone(s, n, x0, z0, x1, z1): a, b = s.w((x0, 0, z0)), s.w((x1, 0, z1)); s.J['zones'][n] = [round(float(v), 3) for v in (min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2]))]
    def light(s, n, x, y, z, color, i=1.0, r=6.0, box=None, flicker=0, spot=None, on=True, kind='lamp'):
        p = s.w((x, y, z)); d = dict(name=n, p=[round(float(c), 3) for c in p], color=color, i=i, r=r, flicker=flicker, on=on, kind=kind)
        if box: a, b = s.w(box[:3]), s.w(box[3:]); d['box'] = [round(float(v), 3) for v in (*np.minimum(a, b), *np.maximum(a, b))]
        if spot: d['spot'] = spot
        s.J['lights'].append(d)
    def knob(s, x, y, z, d, tint='#c8a040', long=False):
        """a door knob on a plate, standing out from a face at z toward d (+1 or -1). It belongs at the edge away from the hinge"""
        def b(x0, y0, a0, x1, y1, a1, c): s.box(x0, y0, min(z + d * a0, z + d * a1), x1, y1, max(z + d * a0, z + d * a1), 'metal', c, sub=9)
        if long: b(x - .015, y - .17, .05, x + .015, y + .17, .075, tint); [b(x - .012, y + e * .14 - .012, 0, x + .012, y + e * .14 + .012, .05, tint) for e in (-1, 1)]; return
        b(x - .024, y - .075, 0, x + .024, y + .06, .008, '#8a7438'); b(x - .011, y - .011, .008, x + .011, y + .011, .036, '#a08434'); s.sph(x, y, z + d * .052, .029, 'metal', tint, 6, 4)
    def door(s, n, x, z, axis, w, h, mat, hinge=-1, y=0, swing=1, t=.045, auto=True, locked=False, wall=.06, more=None):
        """a hinged leaf filling a hole centred on x, z. axis = direction the wall runs. The pivot sits on the face of the wall it opens toward,
        so an open leaf stands clear of the frame. more(g, w, h, t) adds things to the leaf; +z is the side it does not open toward for swing 1"""
        hx, hz = (x + hinge * w / 2, z) if axis == 'x' else (x, z + hinge * w / 2); ry = (0 if hinge < 0 else math.pi) if axis == 'x' else (-math.pi / 2 if hinge < 0 else math.pi / 2)
        off = -swing * (wall - .004); hx += math.sin(ry) * off; hz += math.cos(ry) * off; z0, z1 = min(0, swing * t), max(0, swing * t)
        with s.part('door_' + n, hx, y, hz, ry, kind='door', width=w, swing=swing, auto=auto, locked=locked):
            s.box(.010, .012, z0, w - .010, h - .010, z1, mat, fit='ns', skip='', sub=.6); [s.knob(w - .075, h * .47, z0 if sg < 0 else z1, sg) for sg in (-1, 1)]
            if more: more(s, w, h, z0, z1)
        s.J['doors'].append(n)
    # ---- finish
    def split(s, maxlen):
        out = []
        for P, U, mat, t, grp, sub, nao, bas in s.F:
            L = sub or maxlen
            if mat in NOSUB: L = 99
            if len(P) == 4:
                P = np.array(P); U = np.array(U); nu = max(1, math.ceil(max(np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[3])) / L - .05)); nv = max(1, math.ceil(max(np.linalg.norm(P[3] - P[0]), np.linalg.norm(P[2] - P[1])) / L - .05)); f = lambda A, u, v: (A[0] * (1 - u) + A[1] * u) * (1 - v) + (A[3] * (1 - u) + A[2] * u) * v
                if nu * nv == 1: out.append((P, U, mat, t, grp, nao, bas)); continue
                for i in range(nu):
                    for j in range(nv): c = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]; out.append((np.array([f(P, *q) for q in c]), np.array([f(U, *q) for q in c]), mat, t, grp, nao, bas))
            else: out.append((np.array(P), np.array(U), mat, t, grp, nao, bas))
        return out
    def bake(s, faces, rays=18, ao=1.3, far=45.0, skyfn=None):
        """ambient shade and sky exposure per corner"""
        V = []; T = []
        for P, U, mat, t, grp, nao, bas in faces:
            if mat in ('glow', 'smoke', 'flame', 'blob', 'tuft', 'chainlink', 'razor', 'branches', 'cornrow', 'dirt_path') or mat.startswith('foliage') or mat == 'pine' or bas: continue
            b = len(V); V.extend(map(tuple, P)); T.append(tuple(range(b, b + len(P))))
        bvh = BVHTree.FromPolygons(V, T) if T else None; ga = math.pi * (3 - math.sqrt(5)); D = np.array([(math.cos(ga * i) * math.sqrt((i + .5) / rays), math.sqrt(1 - (i + .5) / rays), math.sin(ga * i) * math.sqrt((i + .5) / rays)) for i in range(rays)]); cache = {}; out = []
        for P, U, mat, t, grp, nao, bas in faces:
            n = np.cross(P[1] - P[0], P[-1] - P[0]); L = np.linalg.norm(n); n = n / L if L > 1e-9 else np.array([0, 1., 0]); ctr = P.mean(0); cc = []
            if nao or bvh is None: out.append([(1, 1)] * len(P)); continue
            a = np.cross(n, (0, 1, 0)) if abs(n[1]) < .9 else np.cross(n, (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); W = D[:, 0:1] * a + D[:, 1:2] * n + D[:, 2:3] * b; two = mat in ('tuft', 'branches', 'pine', 'cornrow') or mat.startswith('foliage')
            for p in P:
                key = (round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2), round(float(n[0]), 1), round(float(n[1]), 1), round(float(n[2]), 1)); r = cache.get(key)
                if r is None:
                    o = Vector(p + n * (.07 if n[1] > .9 and p[1] < .1 else .025) + (ctr - p) * .10); occ = 0; sky = 0; ns = 0
                    for d in W:
                        if two: d = np.array([d[0], abs(d[1]) + .2, d[2]]); d /= np.linalg.norm(d)
                        h = bvh.ray_cast(o, Vector(d), far if d[1] > .05 else ao)[3]; occ += 1 if h is None or h > ao else (h / ao) ** .6
                        if d[1] > .05: ns += 1; sky += h is None
                    r = (occ / rays, sky / ns if ns else (occ / rays) * .35); cache[key] = r
                cc.append(r)
            out.append(cc)
        s.stats = len(cache); return out
    def export(s, path=None, ao=1.3, rays=18, chunk=None, sky=1.0, ident=False):
        faces = s.split(s.sub)
        if getattr(s, 'warp', None): faces = [(np.array([s.warp(q) for q in f[0]]),) + tuple(f[1:]) if f[4] == 'static' else f for f in faces]
        shade = s.bake(faces, rays, ao); bpy.ops.wm.read_factory_settings(use_empty=True); mats = {}; groups = {}
        for f, c in zip(faces, shade):
            g = f[4]
            if g == 'static' and chunk: m = f[0].mean(0); g = 'static_%d_%d' % (math.floor(m[0] / chunk), math.floor(m[2] / chunk))
            groups.setdefault(g, []).append((f, c))
        tot = 0
        for g, fs in groups.items():
            inv = np.linalg.inv(s._pm[g]) if g in s.dyn and not ident else np.eye(4); vs, ps, uv, cl, mi, names = [], [], [], [], [], []; idx = {}
            for (P, U, mat, t, _, nao, bas), cc in fs:
                if mat not in names: names.append(mat)
                q = []
                for p in P:
                    l = (inv @ np.array([*p, 1.0]))[:3]; key = (round(float(l[0]), 4), round(float(l[1]), 4), round(float(l[2]), 4))
                    if key not in idx: idx[key] = len(vs); vs.append((-l[0], l[2], l[1]))
                    q.append(idx[key])
                keep = [i for i in range(len(q)) if q[i] != q[i - 1]]
                if len(set(q)) < 3: continue
                ps.append([q[i] for i in keep]); uv += [U[i] for i in keep]; cl += [(*(np.clip(t * (.34 + .66 * cc[i][0]), 0, 1)), cc[i][1] * sky) for i in keep]; mi.append(names.index(mat))
            # doubled faces (cards) need their own vertices, so do not let Blender merge them away
            seen = set(); 
            for k_, f in enumerate(ps):
                key = tuple(sorted(f))
                if key in seen: n0 = len(vs); vs += [vs[i] for i in f]; ps[k_] = list(range(n0, n0 + len(f)))
                else: seen.add(key)
            me = bpy.data.meshes.new(g); me.from_pydata(vs, [], ps); ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.array(uv, 'f').ravel()); ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color_srgb', np.array(cl, 'f').ravel()); me.polygons.foreach_set('material_index', mi)
            for n in names: me.materials.append(mats.setdefault(n, bpy.data.materials.new(n)))
            me.update(); ob = bpy.data.objects.new(g, me); bpy.context.scene.collection.objects.link(ob); tot += sum(len(p) - 2 for p in ps)
            if g in s.dyn and not ident: p = s.dyn[g]; m = s._pm[g]; ry = math.atan2(m[0, 2], m[2, 2]); ob.location = (-p[0], p[2], p[1]); ob.rotation_euler = (0, 0, ry)
        path = path or os.path.join(WORLD, s.name + '.fbx'); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.object.select_all(action='SELECT')
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, axis_forward='-Z', axis_up='Y', apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE', colors_type='SRGB', bake_anim=False, path_mode='STRIP')
        for d in s.J['dyn']: d.pop('m', None)
        if not ident: json.dump(s.J, open(path[:-4] + '.json', 'w'), indent=None, separators=(',', ':'))
        print('MAP', s.name, 'objects', len(groups), 'tris', tot, 'shaded', s.stats, 'materials', len(mats))

def preview(cams, out, w=640, h=400):
    """quick look: texture x vertex colour, no lights. cams: (eye, target) in map space"""
    sc = bpy.context.scene; tx = os.path.join(ROOT, 'Assets/_Game/Art/Textures')
    for m in bpy.data.materials:
        m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); f = os.path.join(tx, m.name.split('.')[0] + '.png'); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(vc.outputs['Color'], mx.inputs[2])
        if os.path.exists(f):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.interpolation = 'Closest'; nt.links.new(t.outputs['Color'], mx.inputs[1]); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .45; nt.links.new(t.outputs['Alpha'], gt.inputs[0]); nt.links.new(gt.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], o.inputs[0])
        else: mx.inputs[1].default_value = (1, 0, 1, 1); nt.links.new(em.outputs[0], o.inputs[0]); print('NO TEXTURE', m.name)
        nt.links.new(mx.outputs[0], em.inputs[0]); m.use_backface_culling = True
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 4; wo = bpy.data.worlds.new('w'); sc.world = wo; wo.use_nodes = True; wo.node_tree.nodes['Background'].inputs[0].default_value = (.35, .4, .5, 1); cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; cd.angle = math.radians(78); cd.clip_start = .03; cd.clip_end = 400; sc.render.resolution_x, sc.render.resolution_y = w, h; ims = []
    for i, (e, t) in enumerate(cams):
        E, T_ = Vector((-e[0], e[2], e[1])), Vector((-t[0], t[2], t[1])); co.location = E; co.rotation_euler = (T_ - E).to_track_quat('-Z', 'Y').to_euler(); f = os.path.join(bpy.app.tempdir, 'pv%d.png' % i); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); ims.append(a.reshape(h, w, 4)[::-1, :, :3])
    from px import save_png
    cols = 3; rows = (len(ims) + cols - 1) // cols; ims += [np.zeros((h, w, 3))] * (rows * cols - len(ims)); save_png(out, np.concatenate([np.concatenate(ims[r * cols:(r + 1) * cols], 1) for r in range(rows)], 0))
