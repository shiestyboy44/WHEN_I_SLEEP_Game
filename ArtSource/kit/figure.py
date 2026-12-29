"""Low-poly people: sculpted head, lofted body, one shared skeleton, weights, atlas UVs."""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector
from px import *
import figure_paint as FP
A = 256
R = dict(face=(0, 0, 128, 128), hair=(128, 0, 192, 64), skin=(192, 0, 256, 64), torso=(0, 128, 128, 256), sleeve=(128, 128, 192, 256), leg=(192, 128, 256, 256), shoe=(128, 64, 160, 96), acc=(160, 64, 192, 96), hat=(128, 96, 192, 128), skirt=(192, 64, 256, 128))
HW = .082
Zr = np.array([-1.66, -1.48, -1.22, -.95, -.72, -.50, -.20, .02, .28, .60, 1.0, 1.36, 1.58])
RX = np.array([.26, .38, .53, .70, .79, .885, .97, 1.0, .985, .97, .90, .62, .20])
RF = np.array([.52, .90, .98, 1.0, 1.0, 1.0, 1.0, .95, 1.06, 1.05, .92, .60, .16])
RB = np.array([.30, .42, .62, .86, 1.0, 1.12, 1.24, 1.30, 1.32, 1.30, 1.16, .80, .22])
ANG = [0, 12, 26, 42, 62, 88, 115, 145, 180, -145, -115, -88, -62, -42, -26, -12]
BUMP = {(2, 0): .10, (2, 12): .06, (3, 0): .10, (3, 12): .07, (4, 0): .20, (4, 12): .08, (5, 0): .40, (5, 12): .15, (6, 0): .26, (6, 12): .08, (7, 0): .10, (7, 26): -.10, (7, 42): -.10, (8, 0): .05, (8, 26): .06, (8, 42): .04, (6, 42): .05, (6, 62): .03}
def headx(ang, z, jaw=1.0):
    a = np.radians(ang); r = np.interp(z, Zr, RX); j = np.where(np.asarray(z) < -.4, jaw, 1.0); return np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .9 * r * j
def heady(ang, z):
    c = np.cos(np.radians(ang)); return np.where(c > 0, np.abs(c) ** .75 * np.interp(z, Zr, RF), -np.abs(c) ** .85 * np.interp(z, Zr, RB))

class Fig:
    def __init__(s): s.v = []; s.w = []; s.f = []; s.uv = []
    def pt(s, p, w): s.v.append(tuple(float(c) for c in p)); s.w.append(dict(w)); return len(s.v) - 1
    def face(s, idx, uv):
        q = [i for i in idx]; 
        if len(set(q)) < 3: return
        s.f.append(q); s.uv.append([(u / A, 1 - v / A) for u, v in uv])
    def reg(s, name, u, v): x0, y0, x1, y1 = R[name]; return (x0 + .5 + u * (x1 - x0 - 1), y0 + .5 + v * (y1 - y0 - 1))
    def loft(s, rings, n, reg, vs=None, caps=(False, False), sq=.8, urep=1.0, uoff=0.0, flip=False, skip=()):
        """rings: (centre, rx, rfront, rback, weights or f(x, y, z)). Angle 0 = back seam so the front sits at u = .5"""
        ids = []; f0 = len(s.f)
        for (c, rx, rf, rb, w) in rings:
            row = []
            for k in range(n):
                a = 2 * math.pi * k / n; sx = math.sin(a); cy = math.cos(a); x = -math.copysign(abs(sx) ** sq, sx) * rx if abs(sx) > 1e-6 else 0; y = math.copysign(abs(cy) ** sq, cy) * (rb if cy > 0 else rf) if abs(cy) > 1e-6 else 0
                p = (c[0] + x, c[1] + y, c[2]); row.append(s.pt(p, w(p) if callable(w) else w))
            ids.append(row)
        vs = vs or [i / (len(rings) - 1) for i in range(len(rings))]
        for i in range(len(rings) - 1):
            for k in range(n):
                k2 = (k + 1) % n; u0, u1 = (k / n * urep + uoff), ((k + 1) / n * urep + uoff); 
                if urep > 1: u0 %= 1; u1 = u0 + urep / n
                q = [ids[i][k], ids[i][k2], ids[i + 1][k2], ids[i + 1][k]]; t = [s.reg(reg, u0, vs[i]), s.reg(reg, min(u1, 1), vs[i]), s.reg(reg, min(u1, 1), vs[i + 1]), s.reg(reg, u0, vs[i + 1])]
                if k not in skip: s.face(q, t)
        s.outward(f0, [r[0] for r in rings], ids, flip)
        for e, on in enumerate(caps):
            if on:
                row = ids[0] if e == 0 else ids[-1]; r = rings[0] if e == 0 else rings[-1]; w = r[4](r[0]) if callable(r[4]) else r[4]; c = s.pt(r[0], w); v = vs[0] if e == 0 else vs[-1]
                fc = len(s.f); d = np.array(rings[0][0], float) - np.array(rings[1][0], float) if e == 0 else np.array(rings[-1][0], float) - np.array(rings[-2][0], float)
                for k in range(n): k2 = (k + 1) % n; s.face([c, row[k2], row[k]], [s.reg(reg, .5, v), s.reg(reg, k2 / n, v), s.reg(reg, k / n, v)])
                s.toward(fc, -d if flip else d)
        return ids
    def area(s, i): q = [np.array(s.v[j]) for j in s.f[i]]; return sum(np.cross(q[a] - q[0], q[a + 1] - q[0]) for a in range(1, len(q) - 1))
    def turn(s, a): 
        for i in range(a, len(s.f)): s.f[i].reverse(); s.uv[i].reverse()
    def toward(s, a, d):
        """make the faces from number a on look in direction d: the game only draws the front of a face"""
        if sum(float(np.dot(s.area(i), d)) for i in range(a, len(s.f))) < 0: s.turn(a)
    def outward(s, a, cs, rows, flip=False):
        """make the faces from number a on look away from the line of centres cs (or towards it, with flip)"""
        own = {j: np.array(c, float) for c, r in zip(cs, rows) for j in r}; t = 0
        for i in range(a, len(s.f)): m = sum(np.array(s.v[j]) for j in s.f[i]) / len(s.f[i]); c = sum(own[j] for j in s.f[i]) / len(s.f[i]); t += float(np.dot(s.area(i), m - c))
        if (t < 0) != flip: s.turn(a)
    def tube(s, pts, radii, n, reg, w, vs=None, caps=(True, True), flat=1.0, up=(0, -1, 0)):
        """a tube along a line of points; w is a list or one weight"""
        pts = [np.array(p, float) for p in pts]; rows = []; f0 = len(s.f)
        for i, p in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; a = np.cross(d, up); a = a / (np.linalg.norm(a) + 1e-9) if np.linalg.norm(a) > 1e-4 else np.array([1., 0, 0]); b = np.cross(a, d); ww = w[i] if isinstance(w, list) else w; r = radii[i] if isinstance(radii[i], tuple) else (radii[i], radii[i] * flat)
            rows.append([s.pt(p + a * math.cos(2 * math.pi * k / n + math.pi / n) * r[0] + b * math.sin(2 * math.pi * k / n + math.pi / n) * r[1], ww) for k in range(n)])
        vs = vs or [i / (len(pts) - 1) for i in range(len(pts))]
        for i in range(len(pts) - 1):
            for k in range(n): k2 = (k + 1) % n; s.face([rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k]], [s.reg(reg, k / n, vs[i]), s.reg(reg, (k + 1) / n, vs[i]), s.reg(reg, (k + 1) / n, vs[i + 1]), s.reg(reg, k / n, vs[i + 1])])
        s.outward(f0, pts, rows)
        if caps[0]: fc = len(s.f); s.face(rows[0], [s.reg(reg, .1 + .8 * (k % 2), .1 + .1 * k) for k in range(n)]); s.toward(fc, pts[0] - pts[1])
        if caps[1]: fc = len(s.f); s.face(rows[-1], [s.reg(reg, .1 + .8 * (k % 2), .9 - .1 * k) for k in range(n)]); s.toward(fc, pts[-1] - pts[-2])
        return rows
    def box(s, c, d, reg, w, uv=(0, 0, 1, 1)):
        x, y, z = c; a, b, e = d; q = [s.pt((x + i * a / 2, y + j * b / 2, z + k * e / 2), w) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]; u0, v0, u1, v1 = uv; t = [s.reg(reg, u0, v1), s.reg(reg, u1, v1), s.reg(reg, u1, v0), s.reg(reg, u0, v0)]
        for f in ((0, 1, 5, 4), (3, 2, 6, 7), (2, 0, 4, 6), (1, 3, 7, 5), (4, 5, 7, 6), (2, 3, 1, 0)): s.face([q[i] for i in f], t)

def skeleton(o):
    """joint positions in Blender space (x to the figure's left, -y forward, z up), metres"""
    h = o['h']; hd = 1.06 * o.get('head', 1.0 if h > 1.4 else .80 + .1 * (h - 1.0)); neck = o.get('neck', 1.0); lk = o.get('legk', 1.0); headlen = .30 * hd
    base = 1.48; sb = (h - headlen) / base; w = o.get('wide', 1.0) * (.92 if o.get('fem') else 1.0) * (sb ** .85); hip = .90 * sb * lk; T = lambda z: hip + (z - .90) * sb * (1 if lk == 1 else (1.48 * sb - hip) / ((1.48 - .90) * sb))
    ak = o.get('armk', 1.0); sx = (.185 if not o.get('fem') else .165) * w; ex = sx + .022 * sb; wx = sx + .048 * sb; zs = T(1.415); ze = zs - .265 * sb * ak; zw = ze - .255 * sb * ak
    nz = T(1.49); hz = nz + .055 * sb * neck
    J = dict(Hips=(0, 0, hip), Spine=(0, .004, T(1.03)), Chest=(0, .006, T(1.22)), Neck=(0, .012, nz), Head=(0, .004, hz), HeadEnd=(0, .004, hz + .27 * hd))
    for s, n in ((1, 'L'), (-1, 'R')):
        J['UpperArm.' + n] = (s * sx, .008, zs); J['Forearm.' + n] = (s * ex, .012, ze); J['Hand.' + n] = (s * wx, .004, zw); J['HandEnd.' + n] = (s * (wx + .006), -.004, zw - .16 * sb)
        J['Thigh.' + n] = (s * .088 * w, 0, hip - .04 * sb); J['Shin.' + n] = (s * .095 * w, -.006, hip * .515); J['Foot.' + n] = (s * .10 * w, .012, .075 * sb); J['FootEnd.' + n] = (s * .105 * w, -.15 * sb, .02 * sb)
    return J, dict(h=h, hd=hd, sb=sb, w=w, T=T, hip=hip, ak=ak)
PARENT = dict(Hips=None, Spine='Hips', Chest='Spine', Neck='Chest', Head='Neck')
for n in 'LR': PARENT.update({f'UpperArm.{n}': 'Chest', f'Forearm.{n}': f'UpperArm.{n}', f'Hand.{n}': f'Forearm.{n}', f'Thigh.{n}': 'Hips', f'Shin.{n}': f'Thigh.{n}', f'Foot.{n}': f'Shin.{n}'})
NEXT = dict(Hips='Spine', Spine='Chest', Chest='Neck', Neck='Head', Head='HeadEnd')
for n in 'LR': NEXT.update({f'UpperArm.{n}': f'Forearm.{n}', f'Forearm.{n}': f'Hand.{n}', f'Hand.{n}': f'HandEnd.{n}', f'Thigh.{n}': f'Shin.{n}', f'Shin.{n}': f'Foot.{n}', f'Foot.{n}': f'FootEnd.{n}'})

def build(o):
    m = Fig(); J, k = skeleton(o); T, sb, w, hd = k['T'], k['sb'], k['w'], k['hd']; fem = o.get('fem', False); hw = HW * hd; ey = J['Head'][2] + 1.42 * hw + .02 * hd; cy = J['Head'][1] - .008 * hd; jaw = o.get('jaw', 1.0); H = {'Head': 1}
    # ---- head
    rows = []
    for i, z in enumerate(Zr):
        row = []
        for a in ANG:
            b = BUMP.get((i, abs(a)), 0) * (o.get('nose', 1.0) if abs(a) < 20 else 1); x = float(headx(a, z, jaw)) * hw; y = -(float(heady(a, z)) + b) * hw; wgt = H if i > 0 or abs(a) < 100 else {'Head': .6, 'Neck': .4}; row.append(m.pt((x, cy + y, ey + z * hw), wgt))
        rows.append(row)
    def fuv(a, z): return m.reg('face', (a / FP.AMAX + 1) / 2, np.clip((FP.ZHI - z) / (FP.ZHI - FP.ZLO), 0, 1))
    n = len(ANG)
    for i in range(len(Zr) - 1):
        for c in range(n):
            c2 = (c + 1) % n; a0, a1 = ANG[c], ANG[c2]; ids = [rows[i][c], rows[i][c2], rows[i + 1][c2], rows[i + 1][c]]
            if max(abs(a0), abs(a1)) > 112 or Zr[i] > 1.05: uv = [m.reg('hair', (abs(a) / 180) * .9, .2 + .6 * (1.6 - z) / 3.3) for a, z in ((a0, Zr[i]), (a1, Zr[i]), (a1, Zr[i + 1]), (a0, Zr[i + 1]))] if (not o.get('bald') and Zr[i] > -.9) else [m.reg('skin', .5 + a / 400, .5 - z / 5) for a, z in ((a0, Zr[i]), (a1, Zr[i]), (a1, Zr[i + 1]), (a0, Zr[i + 1]))]
            else: uv = [fuv(a0, Zr[i]), fuv(a1, Zr[i]), fuv(a1, Zr[i + 1]), fuv(a0, Zr[i + 1])]
            m.face(ids, uv)
    m.face(rows[-1], [m.reg('hair' if not o.get('bald') else 'skin', .5, .3)] * n)
    for s in (-1, 1):
        if o.get('ears', True): m.tube([(s * hw * .96, cy + .06 * hw, ey - .42 * hw), (s * hw * 1.09, cy + .1 * hw, ey - .1 * hw), (s * hw * 1.08, cy + .16 * hw, ey + .18 * hw)], [(.10 * hw, .13 * hw), (.09 * hw, .24 * hw), (.06 * hw, .15 * hw)], 4, 'skin', H, up=(1, 0, 0))
    hairdo(m, o, hw, ey, cy, H, jaw)
    # ---- neck and collar
    nz = J['Neck'][2]; nr = .053 * (.86 if fem else 1) * (sb ** .7) * o.get('neckr', 1)
    m.loft([((0, .012, ey - 1.18 * hw), nr * .98, nr * .95, nr * 1.05, {'Head': .7, 'Neck': .3}), ((0, .012, (nz + ey - 1.4 * hw) / 2), nr, nr, nr * 1.05, {'Neck': 1}), ((0, .012, nz - .035 * sb), nr * 1.15, nr * 1.1, nr * 1.15, {'Chest': 1})], 8, 'skin', [.1, .5, .9])
    if o.get('collar'):
        op = (3, 4) if o['torso'] == 'flannel' else (); cr = nr * 1.28; m.loft([((0, .014, nz + .035 * sb), cr * .98, cr * .92, cr * 1.0, {'Neck': .5, 'Chest': .5}), ((0, .012, nz - .006 * sb), cr * 1.32, cr * 1.36, cr * 1.2, {'Chest': 1}), ((0, .012, nz - .028 * sb), cr * 1.40, cr * 1.42, cr * 1.25, {'Chest': 1})], 8, 'acc', [.05, .3, .45], skip=op); m.loft([((0, .014, nz + .034 * sb), cr * .95, cr * .88, cr * .96, {'Neck': .5, 'Chest': .5}), ((0, .012, nz - .01 * sb), cr * .98, cr * .95, cr, {'Chest': 1})], 8, 'acc', [.05, .3], flip=True, skip=op)
    # ---- torso
    ww = o.get('waist', .80 if fem else .97); bust = o.get('bust', .018 if fem and k['h'] > 1.4 else 0); belly = o.get('belly', 0); hem = o.get('hem', .95 if not o.get('tuck') else 1.0); c = J['Chest'][1]
    def tw(p):
        z = p[2]; a, b, d = T(.99), T(1.12), T(1.24)
        if z < a: return {'Hips': 1}
        if z < b: u = (z - a) / (b - a); return {'Hips': 1 - u, 'Spine': u}
        if z < d: u = (z - b) / (d - b); return {'Spine': 1 - u, 'Chest': u}
        return {'Chest': 1}
    dl = o.get('dress'); tr = [(1.485, .070, .066, .070), (1.462, .130, .082, .088), (1.428, .178, .094, .100), (1.35, .186, .112 + bust, .112), (1.25, .176, .118 + bust * .8 + belly * .4, .108), (1.13, .160 * ww, .108 + belly, .098), (1.03, .158 * ww, .106 + belly * .9, .098)]
    if dl: tr[-1] = (1.045, .150 * ww, .098, .092); tr.append((.98, .130 * ww, .085, .080))
    else: tr.append((hem, .168 * (1.0 if o.get('tuck') else 1.08), .112 + belly * .6 if o.get('tuck') else .124 + belly * .6, .108 if o.get('tuck') else .118))
    m.loft([((0, c, T(z)), rx * w, rf * sb, rb * sb, tw) for z, rx, rf, rb in tr], 12, 'torso', [(1.485 - z) / (1.485 - tr[-1][0]) for z, *_ in tr], caps=(False, False), sq=.78)
    # ---- skirt or trousers
    def lw(side):
        def f(p):
            hz = J['Thigh.L'][2]; kz = J['Shin.L'][2]; z = p[2]; S = 'L' if side > 0 else 'R'
            if z > hz + .02: return {'Hips': 1}
            if z > hz - .07 * sb: u = (hz + .02 - z) / (.09 * sb); return {'Hips': 1 - u * .85, f'Thigh.{S}': u * .85}
            if z > kz + .05 * sb: return {f'Thigh.{S}': 1}
            if z > kz - .05 * sb: u = (kz + .05 * sb - z) / (.10 * sb); return {f'Thigh.{S}': 1 - u, f'Shin.{S}': u}
            if z > .10 * sb: return {f'Shin.{S}': 1}
            return {f'Shin.{S}': .55, f'Foot.{S}': .45}
        return f
    if dl:
        z0 = T(1.055); z1 = dl[0] * k['h']; fl = dl[1]
        def sw(p):
            u = min(1, max(0, (z0 - p[2]) / (z0 - z1))); side = p[0] / (.16 * w); l = min(1, max(0, .5 + side * .7)); kz = J['Shin.L'][2]; th = min(.92, u * 1.5); d = {'Hips': 1 - th, 'Thigh.L': th * l, 'Thigh.R': th * (1 - l)}
            if p[2] < kz: q = min(.8, (kz - p[2]) / (.25 * sb)); d = {'Hips': d['Hips'], 'Thigh.L': d['Thigh.L'] * (1 - q), 'Thigh.R': d['Thigh.R'] * (1 - q), 'Shin.L': d['Thigh.L'] * q, 'Shin.R': d['Thigh.R'] * q}
            return d
        rs = []; N = 6
        for i in range(N): u = i / (N - 1); e = 1 - (1 - u) ** 1.5; rx = .156 * ww * w * (1 - e) + fl * e; ry = .104 * sb * (1 - e) + fl * .84 * e; z = z0 + (z1 - z0) * u; rs.append(((0, c * (1 - u), z), rx, ry, ry, sw))
        m.loft(rs, 12, 'skirt', sq=.9); m.loft([rs[-1], ((0, 0, z1 + .10 * sb), rs[-1][1] * .72, rs[-1][2] * .72, rs[-1][3] * .72, sw)], 12, 'skirt', [.98, .8], sq=.9, flip=True)
    else:
        m.loft([((0, .002, T(1.02)), .150 * w * ww, .102 * sb, .096 * sb, {'Hips': .6, 'Spine': .4}), ((0, .002, T(.94)), .160 * w, .108 * sb + belly * .4, .106 * sb, {'Hips': 1}), ((0, .004, T(.86)), .160 * w, .104 * sb, .110 * sb, {'Hips': 1}), ((0, .004, T(.79)), .085 * w, .070 * sb, .078 * sb, {'Hips': 1})], 12, 'leg', [0, .02, .08, .16], caps=(False, True), sq=.8)
    for s, S in ((1, 'L'), (-1, 'R')):
        th, kn, ft = J[f'Thigh.{S}'], J[f'Shin.{S}'], J[f'Foot.{S}']; f = lw(s); bare = bool(dl) or o.get('shorts'); g = .70 if bare else 1.0; thin = o.get('legthin', 1.0) * g; q = lambda a, b, u: tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
        cuff = 1.0 if bare else 1.22 * o.get('flare', 1.0)
        rs = [((th[0], .002, th[2] + .02 * sb), .080 * w * thin, .092 * sb * thin, .094 * sb * thin, f), (q(th, kn, .45), .076 * w * thin, .084 * sb * thin, .084 * sb * thin, f), (q(th, kn, .88), .062 * w * thin, .068 * sb * thin, .064 * sb * thin, f), (q(kn, ft, .10), .060 * w * thin, .066 * sb * thin, .064 * sb * thin, f), (q(kn, ft, .38), .061 * w * thin * (cuff ** .4), .060 * sb * thin, .070 * sb * thin * (1.08 if bare else 1), f), (q(kn, ft, .82), .052 * w * thin * cuff, .056 * sb * thin * cuff, .056 * sb * thin * cuff, f)]
        if not bare: rs.append(((ft[0], ft[1] - .008, .035 * sb), .060 * w * cuff, .070 * sb * cuff, .064 * sb * cuff, f))
        else: rs.append(((ft[0], ft[1], .05 * sb), .040 * w, .042 * sb, .042 * sb, f))
        m.loft(rs, 8, 'leg', [.04, .30, .48, .56, .70, .90, 1.0], sq=.88)
        fw = {f'Foot.{S}': 1}; x = ft[0] + s * .004; L = sb * o.get('foot', 1.0); m.loft([((x, .012, .082 * sb), .036 * w, .045 * L, .050 * L, fw), ((x, .002, .052 * sb), .043 * w, .085 * L, .062 * L, fw), ((x, -.020, .022 * sb), .049 * w, .152 * L, .080 * L, fw), ((x, -.020, 0), .050 * w, .156 * L, .082 * L, fw)], 8, 'shoe', caps=(True, True), sq=.72)
    # ---- arms
    sl = o.get('sleeve', 1.0)
    for s, S in ((1, 'L'), (-1, 'R')):
        a, e, h = J[f'UpperArm.{S}'], J[f'Forearm.{S}'], J[f'Hand.{S}']; thin = o.get('armthin', .84 if fem else 1.0) * w ** .5; q = lambda a, b, u: tuple(a[i] + (b[i] - a[i]) * u for i in range(3)); puff = o.get('puff', 0)
        U, Fo, Ha = f'UpperArm.{S}', f'Forearm.{S}', f'Hand.{S}'
        st = [((a[0] - s * .055 * w, a[1], a[2] - .034 * sb), .034, .0, {'Chest': 1}), ((a[0] - s * .012 * w, a[1], a[2] - .036 * sb), .044, .05, {'Chest': .7, U: .3}), ((a[0] + s * .010, a[1], a[2] - .070 * sb), .051, .12, {U: .8, 'Chest': .2}), (q(a, e, .36), .055, .22, {U: 1}), (q(a, e, .85), .048, .46, {U: .8, Fo: .2}), (q(e, h, .12), .046, .56, {U: .2, Fo: .8}), (q(e, h, .45), .044, .72, {Fo: 1}), (q(e, h, .98), .036, 1.0, {Fo: .8, Ha: .2})]
        P, Rr, V, Wt = [], [], [], []; done = False
        for i, (p, r, v, wt) in enumerate(st):
            if v <= sl + 1e-6: r2 = r * (1.16 + (puff if .1 < v < sl * .9 else 0))
            else: r2 = r
            if not done and v > sl - 1e-6 and i > 0 and sl < 1:
                pv = st[i - 1]; u = (sl - pv[2]) / (v - pv[2]); pp = q(pv[0], p, u); rr = pv[1] + (r - pv[1]) * u; ww_ = pv[3] if u < .5 else wt; P += [pp, pp]; Rr += [rr * 1.2, rr * .98]; V += [sl - .01, sl + .012]; Wt += [ww_, ww_]; done = True
            P.append(p); Rr.append(r2 * thin * 1.0); V.append(v); Wt.append(wt)
        Rr = [r if i < 0 else r for i, r in enumerate(Rr)]; m.tube(P, Rr, 6, 'sleeve', Wt, V, caps=(False, True))
        hs = sb ** .8 * o.get('hand', 1.0); hx = h[0]; hz = h[2]; hwgt = {Ha: 1}; glove = 'acc' if o.get('gloves') else 'skin'
        m.tube([(hx, h[1], hz + .012), (hx + s * .003, h[1] - .002, hz - .035 * hs), (hx + s * .004, h[1] - .004, hz - .085 * hs), (hx + s * .000, h[1] - .008, hz - .135 * hs), (hx - s * .006, h[1] - .012, hz - .172 * hs)], [(.026 * hs, .020 * hs), (.040 * hs, .021 * hs), (.043 * hs, .019 * hs), (.036 * hs, .016 * hs), (.022 * hs, .010 * hs)], 6, glove, hwgt, up=(1, 0, 0))
        m.tube([(hx - s * .004, h[1] - .032 * hs, hz - .025 * hs), (hx - s * .010, h[1] - .052 * hs, hz - .062 * hs), (hx - s * .014, h[1] - .050 * hs, hz - .098 * hs)], [.015 * hs, .014 * hs, .009 * hs], 5, glove, hwgt, up=(1, 0, 0))
    return m, J, k

def hairdo(m, o, hw, ey, cy, H, jaw):
    st = o.get('hair', 'short')
    if st == 'none': return
    def shell(zl, th, n=6, ztop=1.62, rag=0.0, uo=0):
        """zl(angle) = where the hair ends, th(angle, u) = how far it stands off"""
        rows = []; r = rng(o.get('seed', 3) + 11)
        for i in range(n + 1):
            u = i / n; row = []
            for a in ANG:
                zz = ztop + .10 + (zl(abs(a)) - ztop) * u + (r.random() - .5) * rag * (u > .3); t = th(abs(a), u); zc = min(max(zz, -.35), 1.58); rx, ry = abs(float(headx(a, zc))), float(heady(a, zc)); 
                if zz < -.35 and abs(a) > 55: g = min(1, (-.35 - zz) / 2.2); rx, ry = rx * (1 - .1 * g), ry * (1 - .12 * g)
                L = math.hypot(rx, ry) + 1e-6; k = (L + t) / L; row.append(m.pt((math.copysign(rx, math.sin(math.radians(a)) + 1e-9) * k * hw if a not in (0, 180) else 0, cy - ry * k * hw, ey + (zz + t * .5 * (1 - u)) * hw), H if zz > -1.7 else {'Head': .55, 'Chest': .45}))
            rows.append(row)
        for i in range(n):
            for c in range(len(ANG)): c2 = (c + 1) % len(ANG); m.face([rows[i + 1][c], rows[i + 1][c2], rows[i][c2], rows[i][c]], [m.reg('hair', (ANG[q] % 360) / 360 if not (ANG[c2] == 0 and q == c2) else 1, v) for q, v in ((c, (i + 1) / n), (c2, (i + 1) / n), (c2, i / n), (c, i / n))])
        inner = [m.pt((m.v[v][0] * .88, cy + (m.v[v][1] - cy) * .88, m.v[v][2] + .02 * hw), m.w[v]) for v in rows[-1]]
        for c in range(len(ANG)): c2 = (c + 1) % len(ANG); m.face([inner[c], inner[c2], rows[-1][c2], rows[-1][c]], [m.reg('hair', .5, .98)] * 4)
        m.face(rows[0], [m.reg('hair', .5, .05)] * len(ANG))
    I = np.interp
    if st == 'short': shell(lambda a: I(a, [0, 42, 62, 88, 115, 180], [1.02, .98, .62, -.18, -.75, -1.0]), lambda a, u: I(u, [0, .5, .85, 1], [.16, .15, .10, .02]) * I(a, [0, 60, 180], [1.15, 1, .9]))
    elif st == 'flat': shell(lambda a: I(a, [0, 42, 62, 88, 115, 180], [.98, 1.02, .70, .0, -.7, -.95]), lambda a, u: I(u, [0, .35, .8, 1], [.20, .20, .10, .02]))
    elif st == 'balding': shell(lambda a: I(a, [0, 62, 88, 115, 180], [1.35, 1.0, -.05, -.7, -.95]), lambda a, u: I(u, [0, .6, 1], [.01, .06, .02]) * (1 if a > 50 else .2), ztop=1.45)
    elif st == 'curly': shell(lambda a: I(a, [0, 26, 42, 62, 88, 180], [1.0, .82, .25, -.95, -1.15, -1.25]), lambda a, u: I(u, [0, .3, .7, .95, 1], [.26, .32, .40, .34, .18]) * I(a, [0, 42, 62, 180], [.7, .9, 1.1, 1.05]) + .05 * ((a * 7 + u * 31) % 3 - 1), n=7, rag=.10)
    elif st == 'bob': shell(lambda a: I(a, [0, 26, 42, 62, 88, 180], [.92, .86, .55, -1.25, -1.45, -1.40]), lambda a, u: I(u, [0, .3, .7, .95, 1], [.20, .22, .26, .24, .10]) * I(a, [0, 42, 62, 180], [.7, .9, 1.1, 1.0]), n=8, rag=.06)
    elif st == 'long': shell(lambda a: I(a, [0, 26, 42, 62, 88, 180], [1.0, .86, .35, -2.2, -2.7, -2.9]), lambda a, u: I(u, [0, .3, .7, 1], [.20, .22, .22, .12]) * I(a, [0, 42, 62, 180], [.8, .9, 1.1, 1.05]), n=9, rag=.10)
    elif st == 'verylong': shell(lambda a: I(a, [0, 26, 42, 62, 88, 180], [.8, .6, -.6, -4.2, -5.0, -5.4]), lambda a, u: I(u, [0, .3, .7, 1], [.16, .20, .22, .12]) * I(a, [0, 26, 42, 62, 180], [.8, 1.0, 1.35, 1.2, 1.05]), n=12, rag=.16)
    elif st == 'bun':
        shell(lambda a: I(a, [0, 42, 62, 88, 115, 180], [1.02, .95, .5, -.25, -.7, -.95]), lambda a, u: I(u, [0, .5, .85, 1], [.16, .16, .10, .02]))
        c = (0, cy + 1.45 * hw, ey + 1.0 * hw); m.loft([((c[0], c[1], c[2] + z * hw), r * hw, r * hw, r * hw, H) for z, r in ((.5, .1), (.32, .42), (0, .55), (-.32, .42), (-.5, .1))], 8, 'hair', caps=(True, True), sq=1)
    elif st == 'pigtails':
        shell(lambda a: I(a, [0, 26, 42, 62, 88, 115, 180], [.72, .72, .7, .3, -.4, -.7, -.9]), lambda a, u: I(u, [0, .5, .85, 1], [.18, .18, .12, .03]))
        for s in (-1, 1): m.tube([(s * 1.0 * hw, cy + .5 * hw, ey + .1 * hw), (s * 1.42 * hw, cy + .55 * hw, ey - .3 * hw), (s * 1.45 * hw, cy + .5 * hw, ey - 1.1 * hw), (s * 1.25 * hw, cy + .42 * hw, ey - 2.0 * hw)], [.12 * hw, .30 * hw, .30 * hw, .06 * hw], 6, 'hair', H)
    hat = o.get('hat')
    if hat:
        t = .30 if st != 'none' else .12
        def ring(z, e, reg='hat'): rx, rf, rb = I(z, Zr, RX) + e, I(z, Zr, RF) + e, I(z, Zr, RB) + e; return ((0, cy, ey + z * hw), rx * hw, rf * hw, rb * hw, H)
        if hat == 'cap': m.loft([((0, cy, ey + 1.95 * hw), .25 * hw, .25 * hw, .25 * hw, H), ring(1.0, .55), ring(.98, t)][:1] + [((0, cy, ey + 1.72 * hw), .85 * hw, .85 * hw, 1.05 * hw, H), ((0, cy, ey + 1.2 * hw), 1.12 * hw, 1.18 * hw, 1.42 * hw, H), ((0, cy, ey + .66 * hw), 1.16 * hw, 1.24 * hw, 1.45 * hw, H)], 12, 'hat', [.05, .3, .6, .9], caps=(True, False), sq=.95); m.tube([(0, cy - 1.0 * hw, ey + .74 * hw), (0, cy - 1.6 * hw, ey + .72 * hw), (0, cy - 2.1 * hw, ey + .58 * hw)], [(.95 * hw, .05 * hw), (.92 * hw, .05 * hw), (.55 * hw, .04 * hw)], 4, 'hat', H, [.92, .95, 1], up=(1, 0, 0)) if False else m.box((0, cy - 1.62 * hw, ey + .68 * hw), (1.7 * hw, .95 * hw, .07 * hw), 'hat', H, (0, .92, 1, 1))
        if hat in ('brim', 'police'):
            wide = 2.15 if hat == 'brim' else 1.0
            if hat == 'brim': m.loft([((0, cy, ey + 2.25 * hw), .70 * hw, .55 * hw, .8 * hw, H), ((0, cy, ey + 2.20 * hw), .92 * hw, 1.0 * hw, 1.1 * hw, H), ((0, cy, ey + .85 * hw), 1.14 * hw, 1.2 * hw, 1.42 * hw, H), ((0, cy, ey + .80 * hw), 1.95 * hw, 2.1 * hw, 2.2 * hw, H), ((0, cy, ey + .74 * hw), 1.95 * hw, 2.1 * hw, 2.2 * hw, H), ((0, cy, ey + .74 * hw), 1.1 * hw, 1.15 * hw, 1.35 * hw, H)], 12, 'hat', [0, .1, .75, .8, .95, 1], caps=(True, False), sq=1)
            else: m.loft([((0, cy, ey + 1.95 * hw), 1.0 * hw, 1.1 * hw, 1.1 * hw, H), ((0, cy, ey + 1.80 * hw), 1.52 * hw, 1.65 * hw, 1.65 * hw, H), ((0, cy, ey + 1.25 * hw), 1.12 * hw, 1.18 * hw, 1.42 * hw, H), ((0, cy, ey + .80 * hw), 1.14 * hw, 1.2 * hw, 1.44 * hw, H)], 12, 'hat', [0, .3, .6, .95], caps=(True, False), sq=1); m.box((0, cy - 1.45 * hw, ey + .80 * hw), (1.6 * hw, .75 * hw, .06 * hw), 'hat', H, (0, .96, 1, 1)); m.box((0, cy - 1.36 * hw, ey + 1.45 * hw), (.34 * hw, .1 * hw, .36 * hw), 'acc', H, (.55, .55, .95, .95))

def atlas(o):
    """returns {'': base, '_blink': ..., '_talk': ...}"""
    hx = lambda a, z: headx(a, z, o.get('jaw', 1.0)); f = o['face']; sd = o.get('seed', 3)
    if f == 'dial': face = FP.dial(o.get('cracked', False), headx=hx)
    else:
        face = FP.face(f, hx, mirror=o.get('mirror', False), sat=o.get('sat', 1), tone=o.get('tone'), wx=o.get('wx', 1), my=o.get('my', 1), gain=o.get('gain', 1))
        if o.get('shave'): FP.shave(face)
        if o.get('wrinkle'): FP.wrinkle(face, o['wrinkle'])
    fx = o.get('fx'); c = face.cheek
    if fx == 'blank': FP.erase(face); FP.erase(face); face.a[..., :3] = face.a[..., :3] * .5 + c * .5 * (.9 + .2 * noise(128, 128, 3, 40, 4, 2)[..., None])
    if fx == 'smear':
        q = face.a.copy()
        for j in range(40, 118): face.a[j, 28:100] = q[j, 28:100] * .25 + face.a[j - 1, 28:100] * .75
        face.streak(.25, 6, 30)
    if fx == 'man':
        for s in (-1, 1): FP.soft(face, s * .57, .02, .34, .26, '#0a0808'); FP.blot(face, s * .57, .0, .035, .035, '#e8e4d8')
        FP.blot(face, 0, FP.MZ, .62, .03, '#140a08'); FP.soft(face, 0, .33, .9, .1, c * .5, .6)
    if fx == 'woman':
        for s in (-1, 1):
            FP.soft(face, s * .57, .02, .32, .22, '#0c0606'); FP.blot(face, s * .57, .02, .045, .045, '#d8d0c0')
            for d in (-.12, 0, .13): face.mask((np.abs(face.xh - s * .57 - d - .03 * np.sin(face.z * 14)) < .03) & (face.z < -.05) & (face.z > -.05 - .8 - d) & (np.abs(face.ang) < 75), '#1c0c0c', .75)
    if fx == 'child':
        for s in (-1, 1): FP.soft(face, s * .57, .02, .3, .24, '#060404'); FP.blot(face, s * .57, .05, .04, .04, '#f0ece0')
    if fx == 'stare':
        for s in (-1, 1): FP.soft(face, s * .57, .03, .30, .17, '#0a0806'); FP.blot(face, s * .57, .05, .20, .105, '#c9c0a8'); FP.blot(face, s * .57 * .99, .09, .095, .10, '#0a0806'); FP.blot(face, s * .57 + .03, .11, .022, .022, '#f4f0e0'); FP.soft(face, s * .57, .16, .34, .05, '#120c08'); FP.soft(face, s * .57, -.16, .26, .05, c * .5, .7)
    out = {}
    def comp(fp):
        a = Pic(A, A, '#808080'); 
        def put(n, p): x0, y0, x1, y1 = R[n]; a.a[y0:y1, x0:x1, :3] = p.a[..., :3]
        hc = o.get('haircol', '#1e1812'); put('face', fp); put('hair', FP.hair(64, 64, hc, sd)); put('skin', FP.skin(64, 64, c, sd)); to = dict(o.get('to', {})); to.setdefault('seed', sd); to.setdefault('skin', c * .95)
        tk = o['torso']; T_ = FP.torso(tk, o=to); put('torso', T_); col = to.get('col', '#808080'); sl = o.get('sleeve', 1.0); W, Hh = 64, 128
        sp = FP.plaid(W, Hh, sd + 3) if tk == 'flannel' else FP.knit(W, Hh, col, sd) if tk == 'cardigan' else FP.torso('pajama', W, Hh, dict(col=col, seed=sd)) if tk == 'pajama' else FP.cloth(W, Hh, col, sd + 5, .2)
        if tk == 'flannel': sp.rect(0, Hh - 12, W, Hh, '#1c301c').rect(0, Hh - 13, W, Hh - 12, '#0c140c')
        elif sl >= 1: sp.rect(0, Hh - 11, W, Hh - 10, hexc(col) * .5)
        if sl < 1: y = int(sl * Hh); sp.rect(0, y - 4, W, y, hexc(o.get('cuff', col)) * (1 if o.get('cuff') else .8)); s2 = FP.skin(W, Hh, c, sd); sp.a[y:, :, :3] = s2.a[y:, :, :3]
        put('sleeve', sp); lc = o.get('legcol', '#2a2a2c')
        if o.get('dress') or o.get('shorts'):
            lp = FP.skin(W, Hh, c, sd + 2); sock = o.get('sock')
            if sock: lp.rect(0, int(Hh * sock[1]), W, Hh, sock[0]); lp.rect(0, int(Hh * sock[1]), W, int(Hh * sock[1]) + 3, hexc(sock[0]) * .7); lp.streak(.08)
        else: lp = FP.denim(W, Hh, lc, sd) if o.get('denim') else FP.cloth(W, Hh, lc, sd + 6, .24); lp.rect(0, 0, W, 4, o.get('belt', hexc(lc) * .5)); lp.mul(1.05 - .3 * lp.Y / Hh)
        put('leg', lp); sh = Pic(32, 32, o.get('shoes', '#1c1814'), sd); sh.streak(.15).rect(0, 24, 32, 32, o.get('sole', '#0e0c0a')); sh.rect(12, 4, 20, 12, hexc(o.get('shoes', '#1c1814')) * 1.5, .5); put('shoe', sh)
        ac = Pic(32, 32, o.get('collar') or '#808080', sd); ac.streak(.08).rect(0, 14, 32, 15, hexc(o.get('collar') or '#808080') * .6); ac.rect(16, 16, 32, 32, o.get('badge', '#c8b050')); 
        if o.get('gloves'): ac.rect(0, 0, 32, 32, o['gloves'])
        put('acc', ac); ha = Pic(64, 32, o.get('hatcol', '#303030'), sd); ha.streak(.12).grain(.05).rect(0, 22, 64, 26, hexc(o.get('hatcol', '#303030')) * .4); put('hat', ha)
        sk = o.get('dress'); dc = sk[2] if sk else '#808080'; kp = FP.cloth(64, 64, dc, sd + 9, .24); kp.vstreak(.16, 2, 14).mul(1.05 - .25 * kp.Y / 64).rect(0, 58, 64, 59, hexc(dc) * .5)
        if sk and len(sk) > 3: kp.mask((kp.Y > 50) & (kp.Y < 56), sk[3])
        put('skirt', kp); return a.quant(80)
    out[''] = comp(face)
    if o.get('live', True) and f != 'dial' and fx not in ('blank', 'smear', 'man', 'woman', 'child'):
        if f != 'tina': out['_blink'] = comp(FP.blink(face))
        out['_talk'] = comp(FP.talk(face))
    return out

def armature(J, name='Rig'):
    ar = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, ar); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    for b, par in PARENT.items():
        e = ar.edit_bones.new(b); e.head = J[b]; e.tail = J[NEXT[b]]; e.roll = 0
        if par: e.parent = ar.edit_bones[par]
    for e in ar.edit_bones: e.align_roll((0, -1, 0) if not e.name.startswith('Foot') else (0, 0, 1))
    bpy.ops.object.mode_set(mode='OBJECT'); return ob
def mesh_object(m, name, rig):
    me = bpy.data.meshes.new(name); me.from_pydata(m.v, [], m.f); uv = me.uv_layers.new(name='UVMap'); 
    for p, u in zip(me.polygons, m.uv):
        for li, c in zip(p.loop_indices, u): uv.data[li].uv = c
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); mat = bpy.data.materials.get('fig') or bpy.data.materials.new('fig'); me.materials.append(mat); me.validate(); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for i, w in enumerate(m.w):
        t = sum(w.values())
        for b, x in w.items():
            if x > .001: (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], x / t, 'REPLACE')
    if rig: ob.parent = rig; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    return ob
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def export(path, bake=False, sel=None):
    os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.object.select_all(action='DESELECT')
    for ob in (sel or bpy.context.scene.objects): ob.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'}, add_leaf_bones=False, bake_anim=bake, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='OFF', path_mode='STRIP')
