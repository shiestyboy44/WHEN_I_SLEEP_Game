"""The pictures on the walls. Each one is a small scene that is modelled, lit and rendered, then worked over with a brush filter
(oils) or faded and grained (snapshots). blender --background --python ArtSource/paintings.py [-- name name | i/n]"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, 'kit')); sys.path.insert(0, H)
import bpy, math, numpy as np; from math import sin, cos, pi; from mathutils import Matrix, Vector
from px import *; import figure as F, characters as C, anims as A
OUT = os.path.join(os.path.dirname(H), 'Assets/_Game/Art/Textures'); K = 4; ALL = {}
def pic(name, w, h, kind='oil', n=48, **k):
    def d(f): ALL[name] = (f, w, h, kind, n, k); return f
    return d
lin = lambda c: np.asarray(hexc(c) if isinstance(c, str) else c, float) ** 2.2
# ---------- building ----------
class Heap:
    """a pile of coloured quads that becomes one mesh"""
    def __init__(s, seed=1): s.q, s.c = [], []; s.r = np.random.default_rng(seed)
    def quads(s, q, c): q = np.asarray(q, float).reshape(-1, 4, 3); c = np.broadcast_to(np.asarray(c, float), (len(q), 3)); s.q.append(q); s.c.append(c); return s
    def quad(s, a, b, c, d, col): return s.quads([[a, b, c, d]], lin(col))
    def box(s, x0, y0, z0, x1, y1, z1, col, var=0):
        p = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); f = [(p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)), (p(1, 1, 0), p(0, 1, 0), p(0, 1, 1), p(1, 1, 1)), (p(0, 1, 0), p(0, 0, 0), p(0, 0, 1), p(0, 1, 1)), (p(1, 0, 0), p(1, 1, 0), p(1, 1, 1), p(1, 0, 1)), (p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1))]; return s.quads(f, lin(col) * (1 + (s.r.random() - .5) * 2 * var))
    def ring(s, prof, n, col, at=(0, 0, 0), k=(1, 1)):
        a = np.linspace(0, 2 * pi, n + 1); P = np.array([[(at[0] + sin(t) * r * k[0], at[1] - cos(t) * r * k[1], at[2] + z) for t in a] for r, z in prof]); q = [[P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]] for i in range(len(prof) - 1) for j in range(n)]; return s.quads(q, lin(col))
    def tube(s, pts, rad, col, n=7, var=.0):
        pts = [np.array(p, float) for p in pts]; rows = []
        for i, p in enumerate(pts): d = pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]; d /= np.linalg.norm(d) + 1e-9; a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); r = rad[i] if isinstance(rad, (list, tuple)) else rad; rows.append([p + (a * cos(2 * pi * q / n) + b * sin(2 * pi * q / n)) * r for q in range(n)])
        q = [[rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j]] for i in range(len(pts) - 1) for j in range(n)]; return s.quads(q, np.array([lin(col) * (1 + (s.r.random() - .5) * 2 * var) for _ in q]))
    def leaves(s, c, rad, n, size, cols, shell=.55, flat=0):
        r = s.r; d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = np.asarray(c) + d * np.asarray(rad) * (shell + (1 - shell) * r.random(n))[:, None]; a = r.normal(size=(n, 3)); a[:, 2] *= 1 - flat; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(size=(n, 3)) if not flat else np.tile((0, 0, 1.), (n, 1))); b /= np.linalg.norm(b, axis=1)[:, None]; z = size * (.6 + .8 * r.random(n))[:, None]
        L = np.array([lin(x) for x in cols]); col = L[r.integers(0, len(cols), n)] * (.75 + .5 * r.random(n))[:, None]; return s.quads(np.stack([p - a * z - b * z, p + a * z - b * z, p + a * z + b * z, p - a * z + b * z], 1), col)
    def ground(s, f, x0, x1, y0, y1, nx, ny, colf):
        X = np.linspace(x0, x1, nx + 1); Y = np.linspace(y0, y1, ny + 1); P = np.array([[(x, y, f(x, y)) for x in X] for y in Y]); q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3); m = q.mean(1); return s.quads(q, np.array([lin(colf(x, y)) * (.85 + .3 * s.r.random()) for x, y, z in m]))
    def make(s, name='heap', rough=.95, smooth=False):
        q = np.concatenate(s.q); c = np.concatenate(s.c); n = len(q); me = bpy.data.meshes.new(name); me.vertices.add(n * 4); me.vertices.foreach_set('co', q.astype('f').ravel()); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.arange(n * 4)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 4); me.update(calc_edges=True)
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.repeat(np.concatenate([np.clip(c, 0, 1), np.ones((n, 1))], 1), 4, 0).astype('f').ravel()); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; e = nt.nodes['Principled BSDF']; e.inputs['Roughness'].default_value = rough; e.inputs['Specular IOR Level'].default_value = .15 if rough > .6 else .6; nt.links.new(v.outputs[0], e.inputs['Base Color']); me.materials.append(m)
        if smooth: import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(me)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def water(z, x0, x1, y0, y1, col='#1c3a48', rough=.06, wave=.10, sc=(1.2, 5)):
    me = bpy.data.meshes.new('water'); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('water', me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree; e = nt.nodes['Principled BSDF']; e.inputs['Base Color'].default_value = (*lin(col), 1); e.inputs['Roughness'].default_value = rough; e.inputs['Specular IOR Level'].default_value = 1
    t = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc[0], sc[1], 1); ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = wave; b.inputs['Distance'].default_value = .4; nt.links.new(t.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], ns.inputs['Vector']); nt.links.new(ns.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], e.inputs['Normal']); me.materials.append(m); return o
def sky(low, mid, high, clouds=None, k=0, glow=None, az=0, el=8, k2=1.0, seed=3, strength=1.0):
    """az 0 is straight ahead (+y)"""
    W, H_ = 1024, 512; v = (np.arange(H_) + .5) / H_ * 180 - 90; u = ((np.arange(W) + .5) / W - .25) * 360; u = (u + 180) % 360 - 180; e = np.clip(v, 0, 90)[:, None]; L, M, T = lin(low), lin(mid), lin(high); a = np.clip(e / 14, 0, 1)[..., None]; b = np.clip((e - 14) / 45, 0, 1)[..., None]; im = np.tile((L * (1 - a) + M * a) * (1 - b) + T * b, (1, W, 1))
    if clouds: n = np.roll(noise(W, H_, 14, 18, seed, 4), 0); m = np.clip((n - .5) / .16, 0, 1) * np.clip(np.abs(v)[:, None] / 5, 0, 1); im += (lin(clouds) - im) * (m * k)[..., None]; im *= 1 - .22 * (np.clip((np.roll(n, 9, 0) - .55) / .2, 0, 1) * k)[..., None]
    if glow: d = np.hypot((u[None] - az) * .8, v[:, None] - el); im += lin(glow) * (np.exp(-(d / 9) ** 2) * 1.6 + np.exp(-(d / 34) ** 2) * .6)[..., None] * k2
    i = bpy.data.images.new('sky', W, H_, float_buffer=True); i.pixels.foreach_set(np.concatenate([im, np.ones((H_, W, 1))], 2).astype('f').ravel()); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = i; nt.links.new(t.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = strength
def sun(az, el, e=3, col='#fff0d8', size=2.0):
    """light from that direction; az 0 = from straight ahead, 180 = from behind the painter"""
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = e; l.color = lin(col); l.angle = math.radians(size); o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); a, b = math.radians(az), math.radians(el); d = Vector((sin(a) * cos(b), cos(a) * cos(b), sin(b))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def lamp(p, e, col='#ffe0b0', r=.4): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = lin(col); l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = p; bpy.context.scene.collection.objects.link(o)
def view(p, t, fov=45): c = bpy.data.cameras.new('c'); c.angle = math.radians(fov); o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
def haze(c, y, far=70, to='#a8b4b8', k=.75): u = min(1, max(0, y / far)) * k; a, b = hexc(c) if isinstance(c, str) else c, hexc(to); return a * (1 - u) + b * u
AUT = ['#b8621c', '#c8801e', '#8a3a14', '#a84a1a', '#c89a34', '#7a5a20']
def leafy(h, x, y, z, s, cols, n=900, bare=.34, trunk='#4a3a2c'):
    h.tube([(x, y, z), (x + .04 * s, y, z + bare * s), (x - .02 * s, y, z + .72 * s)], [.045 * s, .032 * s, .012 * s], trunk, var=.15); r = h.r
    for i in range(7): a = i * 2.4; q = (x + cos(a) * .26 * s, y + sin(a) * .22 * s, z + (.55 + .10 * (i % 4)) * s); h.tube([(x, y, z + (bare + .02 * i) * s), q], [.018 * s, .005 * s], trunk); h.leaves(q, (.20 * s, .20 * s, .15 * s), n // 8, .022 * s, cols)
    h.leaves((x, y, z + .70 * s), (.27 * s, .27 * s, .24 * s), n // 4, .024 * s, cols)
def conifer(h, x, y, z, s, col='#24382a', n=260): h.tube([(x, y, z), (x, y, z + s)], [.02 * s, .004 * s], '#2e241a'); [h.leaves((x, y, z + s * (.16 + .82 * k / 8)), (.24 * s * (1 - k / 8.6), .24 * s * (1 - k / 8.6), .05 * s), max(10, int(n / 8 * (1 - k / 11))), .03 * s, [col, np.clip(hexc(col) * 1.35, 0, 1), hexc(col) * .7] if isinstance(col, str) else [col, col * 1.3, col * .7], .3) for k in range(9)]
def tufts(h, f, x0, x1, y0, y1, n, s, cols):
    r = h.r; x = x0 + (x1 - x0) * r.random(n); y = y0 + (y1 - y0) * r.random(n) ** 1.6; z = np.array([f(a, b) for a, b in zip(x, y)]); a = r.random(n) * pi; w = s * .12; t = s * (.6 + .8 * r.random(n)); lx = (r.random(n) - .5) * s * .6; L = np.array([lin(c) for c in cols]); d = np.stack([np.cos(a) * w, np.sin(a) * w, 0 * a], 1); p = np.stack([x, y, z], 1); u = np.stack([lx, 0 * t, t], 1); h.quads(np.stack([p - d, p + d, p + u + d * .2, p + u - d * .2], 1), L[r.integers(0, len(cols), n)] * (.7 + .6 * r.random(n))[:, None])
# ---------- oils ----------
@pic('art_lake', 176, 116)
def _():
    sky('#f0a860', '#c88a78', '#4a6484', '#f4c49a', .75, '#ffc070', 9, 5, .55, seed=8, strength=.85); sun(-40, 14, 3.0, '#ffc890'); h = Heap(3); hill = lambda x, y: 9 * math.exp(-((x + 26) / 22) ** 2) + 12 * math.exp(-((x - 30) / 20) ** 2) + 5 * math.exp(-((x - 4) / 14) ** 2) - 1.2 + sin(x * .6) * .5 + sin(x * 1.7 + 1) * .25
    h.ground(lambda x, y: hill(x, y) * min(1, max(-.1, (y - 58) / 30)), -80, 80, 56, 110, 60, 16, lambda x, y: haze('#3a4a44', 50, 70, '#c08a78')); r = h.r
    for i in range(90): x = -46 + 92 * i / 90 + r.random(); y = 55 + r.random() * 5; conifer(h, x, y, -.2, 3.2 + r.random() * 3.4, haze('#26382e', 26, 70, '#a07868'), 60)
    for i in range(34): x = (-1 if i % 2 else 1) * (11 + r.random() * 14); leafy(h, x, 30 + r.random() * 16, -.3, 4.5 + r.random() * 3, [haze(c, 14, 70, '#c09070') for c in AUT], 240)
    f = lambda x, y: .16 * sin(x * .8) + (.7 if x < -2 else .1) * max(0, -(y - 2.0 + .35 * x)) * .25 - .28; h.ground(f, -9, 9, -5, 6, 40, 24, lambda x, y: '#4a4a26' if x < 1 else '#54452a'); tufts(h, f, -8, 0, -4, 3.6, 1500, .75, ['#6a6a2c', '#8a7a34', '#4a5426', '#a08a40']); conifer(h, -6.0, 5.5, -.2, 9.5, '#1c2c22', 900); conifer(h, -8.2, 8, -.2, 8, '#1e3026', 700)
    for i in range(9): h.box(1.7, -3.5 + i * .92, .30, 3.3, -2.64 + i * .92, .38, '#8a6a48', .18)   # the dock
    for x in (1.8, 3.2): [h.tube([(x, y, -1), (x, y, .75 if y > 4 else .45)], .07, '#5a4430') for y in (-2, 1, 4.6)]
    n = 14; hull = [[(-1.2 + .56 * sin(pi * i / n) ** .7 * s_ * w, 4.2 + 3.6 * i / n - 1.8, -.02 + .34 * z + .22 * abs(i / n * 2 - 1) ** 3 * z) for i in range(n + 1)] for s_, w, z in ((-1, 1, 1), (-1, .8, .3), (1, .8, .3), (1, 1, 1))]; [h.quad(hull[a][i], hull[a][i + 1], hull[a + 1][i + 1], hull[a + 1][i], c) for a, c in ((0, '#a8301c'), (1, '#4a2a1c'), (2, '#a8301c')) for i in range(n)]; h.box(-1.6, 3.6, .22, -.8, 3.85, .27, '#b08a58'); h.box(-1.6, 4.9, .22, -.8, 5.15, .27, '#b08a58'); h.tube([(3.1, 4.4, .6), (1.4, 4.6, .2), (-1.1, 5.6, .32)], .02, '#c8b890')
    h.make(); water(0, -80, 80, -6, 60, '#20343c', .14, .22, (.9, 4)); view((.5, -7.2, 2.3), (-.3, 20, 1.6), 50)
@pic('art_birches', 112, 144)
def _():
    sky('#f4e0b0', '#e8c890', '#a8b8b8', None, 0, '#ffe8b0', 3, 12, .25, strength=.62); sun(-128, 40, 2.6, '#ffe0a0'); h = Heap(5); r = h.r; path = lambda y: 1.1 * sin(y * .16) - .2; f = lambda x, y: .10 * min(6, abs(x - path(y))) + .05 * sin(x * 2 + y); GOLD = ['#d8a02c', '#e8b840', '#c87a1e', '#b85a1a', '#f0cc60']
    h.ground(f, -12, 12, -4, 44, 60, 90, lambda x, y: haze('#a8885a' if abs(x - path(y)) < .85 else ('#a8601e', '#b8782a', '#8a4a1a')[r.integers(3)], y, 60, '#c89a5a')); n = 5200; x = (r.random(n) - .5) * 20; y = -3 + 40 * r.random(n) ** 1.7; keep = (np.abs(x - np.array([path(q) for q in y])) > .75) | (r.random(n) < .25)
    for a, b in zip(x[keep][:3800], y[keep][:3800]): s = .06 + .05 * r.random(); z = f(a, b) + .02; h.quads([[(a - s, b - s, z), (a + s, b - s * .5, z + .03), (a + s, b + s, z + .02), (a - s, b + s * .6, z + .04)]], lin(haze(GOLD[r.integers(5)], b, 50, '#c89a5a')))
    for i in range(34):
        s = 1 if i % 2 else -1; y = .4 + i * 1.05; x = path(y) + s * (1.45 + r.random() * (1.2 + i * .10)); L = 9 + 3 * r.random(); w = .11 + .07 * r.random(); lean = (r.random() - .5) * .7; c = haze('#dcd6c6', y, 60, '#d8b888'); h.tube([(x, y, -.2), (x + lean * .3, y, L * .35), (x + lean, y, L)], [w * 1.25, w, w * .4], c, 9, .05)
        for q in range(16): t = r.random() * .62; a = r.random() * 2.4 - 1.2; cx, z = x + lean * .8 * t, L * t; ww = w * (1.15 - t * .6); h.quads([[(cx + sin(a - .5) * ww, y - cos(a - .5) * ww - .012, z), (cx + sin(a + .5) * ww, y - cos(a + .5) * ww - .012, z), (cx + sin(a + .5) * ww, y - cos(a + .5) * ww - .012, z + .05 + .06 * r.random()), (cx + sin(a - .5) * ww, y - cos(a - .5) * ww - .012, z + .05)]], lin(haze('#2c2620', y, 46, '#c8a470')))
        for q in range(5): a = r.random() * 6.3; z = L * (.42 + .11 * q); e = (x + cos(a) * 1.3, y + sin(a) * 1.0, z + .9); h.tube([(x + lean * .6, y, z), e], [.03, .008], haze('#6a5a48', y, 46, '#c8a470')); h.leaves(e, (.95, .95, .7), 60, .07, [haze(g, y, 46, '#d8a860') for g in GOLD], .2)
    h.make(); view((.15, -3.6, 1.55), (.1, 9, 2.5), 58)
def barn(h, x, y, ry, w=4.2, d=6, col='#9a2c20', trim='#d8d0bc'):
    q = Heap(2); P = [(-w, 0), (-w, 3.4), (-w * .62, 5.6), (0, 6.7), (w * .62, 5.6), (w, 3.4), (w, 0)]; n = 13
    for i in range(n):   # boards of the front
        a, b = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n; top = lambda u: float(np.interp(u, [p[0] for p in P[1:6]], [p[1] for p in P[1:6]])); q.quads([[(a, 0, 0), (b, 0, 0), (b, 0, top(b)), (a, 0, top(a))]], lin(col) * (.75 + .5 * q.r.random()))
    for (a, za), (b, zb), c in ((P[0], P[1], col), (P[1], P[2], '#6a6460'), (P[2], P[3], '#7a746e'), (P[3], P[4], '#7a746e'), (P[4], P[5], '#6a6460'), (P[5], P[6], col)): q.quad((a, 0, za), (a, d, za), (b, d, zb), (b, 0, zb), c)
    for a, b, c, e in ((-1.3, 0, 1.3, 2.9), (-.6, 3.9, .6, 5.1)): q.quad((a, -.03, b), (c, -.03, b), (c, -.03, e), (a, -.03, e), '#2a1410' if b else '#6a1c14'); [q.box(u - .07, -.08, b, u + .07, -.03, e, trim) for u in (a, c)]; [q.box(a, -.08, v_ - .07, c, -.03, v_ + .07, trim) for v_ in (b, e)]
    q.tube([(-1.2, -.06, .1), (0, -.06, 2.8)], .05, trim); q.tube([(1.2, -.06, .1), (0, -.06, 2.8)], .05, trim); q.tube([(-2.7, -.05, 1.4), (-1.9, -.05, 1.4)], .3, '#1c1412', 4); q.tube([(1.9, -.05, 1.4), (2.7, -.05, 1.4)], .3, '#1c1412', 4)
    A_ = np.concatenate(q.q); c, s = cos(ry), sin(ry); B = A_.copy(); B[..., 0] = x + A_[..., 0] * c - A_[..., 1] * s; B[..., 1] = y + A_[..., 0] * s + A_[..., 1] * c; h.quads(B, np.concatenate(q.c))
@pic('art_barn', 128, 100)
def _():
    sky('#d8d4c0', '#9ab4c0', '#5a80a0', '#f0ece0', .85, seed=12); sun(-128, 32, 4.0, '#ffe8c0'); h = Heap(7); r = h.r; f = lambda x, y: .35 * sin(x * .11 + y * .05) + .018 * y; h.ground(f, -60, 60, -6, 120, 90, 100, lambda x, y: haze('#a88a3c' if int((x + y * .35) / 1.1) % 2 else '#8a7a34', y, 130, '#a0b0a8')); tufts(h, f, -14, 14, -5, 14, 2600, .6, ['#b89a48', '#c8aa54', '#8a7a34', '#6a6a30'])
    barn(h, 4.2, 19, -.42); h.ring([(1.5, 0), (1.5, 8), (1.1, 9.0), (.1, 9.5)], 14, '#b8b4a8', (10.4, 23.5, 0)); [h.ring([(1.53, z), (1.53, z + .1)], 14, '#7a766c', (10.4, 23.5, 0)) for z in range(1, 8)]
    leafy(h, -5.2, 12, 0, 9.5, AUT, 2600); [leafy(h, -30 + i * 5.2 + r.random() * 2, 46 + r.random() * 8, .8, 5 + r.random() * 3, [haze(c, 44, 90, '#a8b0a4') for c in AUT + ['#5a6a34', '#4a5a30']], 260) for i in range(13)]
    for i in range(9): x = -13 + i * 3.1; y = 6.5 + .35 * i; h.box(x - .08, y - .08, f(x, y), x + .08, y + .08, f(x, y) + 1.25, '#8a8072', .2); [h.tube([(x, y, f(x, y) + z), (x + 3.1, y + .35, f(x + 3.1, y + .35) + z + (r.random() - .5) * .12)], .05, '#9a9082', 5) for z in (.5, 1.0)]
    h.make(); view((0, -5, 1.9), (1.0, 18, 2.9), 48)
@pic('art_bridge', 128, 100)
def _():
    sky('#e0d8c4', '#b0bcc0', '#7a96a8', '#f0ece0', .7, seed=5); sun(-140, 38, 3.6, '#ffe4b8'); h = Heap(9); r = h.r; bank = lambda x, y: 1.5 * min(1, max(0, (abs(x - .4 * sin(y * .2)) - 2.4) / 2.2)) - .5 + .1 * sin(x * 3 + y); h.ground(bank, -26, 26, -6, 50, 90, 70, lambda x, y: haze(('#6a6a30', '#8a7234', '#7a5228')[r.integers(3)], y, 70, '#b0a890')); tufts(h, bank, -9, 9, -4, 9, 2200, .5, ['#8a8438', '#a89444', '#5a6028'])
    for i in range(60): x = (r.random() - .5) * 6.4; y = -3 + 20 * r.random(); s = .16 + .3 * r.random(); h.ring([(s, 0), (s * .8, s * .5), (s * .2, s * .7)], 7, ('#8a8678', '#6a675c', '#a09a88')[i % 3], (x, y, max(-.45, bank(x, y)) - .05)) if abs(x) > 1.4 else None
    y0, y1 = 13.5, 17.5; X = 6.4   # the bridge runs across
    for i in range(26): a, b = -X + 2 * X * i / 26, -X + 2 * X * (i + 1) / 26; h.quads([[(a, y0, 1.35), (b, y0, 1.35), (b, y0, 2.25), (a, y0, 2.25)]], lin('#8a3222') * (.7 + .6 * r.random())); h.quads([[(a, y0, 2.95), (b, y0, 2.95), (b, y0, 3.7), (a, y0, 3.7)]], lin('#8a3222') * (.7 + .6 * r.random()))
    [h.box(x - .1, y0 - .06, 1.35, x + .1, y0 + .1, 3.7, '#5a2418') for x in np.linspace(-X, X, 8)]; h.quad((-X, y1, 1.35), (X, y1, 1.35), (X, y1, 3.7), (-X, y1, 3.7), '#2a140e'); h.quad((-X, y0, 1.35), (X, y0, 1.35), (X, y1, 1.35), (-X, y1, 1.35), '#4a3a2a'); h.box(-X - .4, y0 - .1, 1.05, X + .4, y1 + .1, 1.36, '#5a4a38')
    for i in range(22): a, b = -X - .5 + (2 * X + 1) * i / 22, -X - .5 + (2 * X + 1) * (i + 1) / 22; h.quads([[(a, y0 - .5, 3.55), (b, y0 - .5, 3.55), (b, 15.5, 5.2), (a, 15.5, 5.2)]], lin('#6a645c') * (.7 + .5 * r.random()))
    [h.box(x - .9, y0 - .2, -1, x + .9, y1 + .2, 1.1, '#8a8274', .1) for x in (-5.6, 5.6)]
    for i in range(26): x = (-1 if i % 2 else 1) * (6 + r.random() * 15); leafy(h, x, 18 + r.random() * 20, .8, 7 + r.random() * 4, [haze(c, 12 + i * .5, 60, '#b8b4a0') for c in AUT], 420)
    leafy(h, -5.8, 6.5, .9, 8.5, AUT, 1900); h.make(); water(-.18, -5, 5, -7, 50, '#2c3a36', .05, .22, (2, 6)); view((.4, -5.5, 2.0), (.0, 14, 2.4), 50)
@pic('art_sea', 100, 132)
def _():
    sky('#c8c4b4', '#8a98a0', '#4a5a6a', '#d8d4c8', .95, '#f4e4b8', 24, 9, .7, seed=21); sun(30, 26, 2.6, '#ffe8c0'); h = Heap(11); r = h.r; cl = lambda x, y: (5.6 * min(1, max(0, (x + 1.6 + .9 * sin(y * .7) + .4 * sin(y * 2.1)) / 1.6)) - .8 + .25 * sin(x * 1.3) * cos(y)) * min(1, max(0, (27 - y) / 5)); h.ground(cl, -10, 16, -4, 28, 90, 90, lambda x, y: ('#6a6a3a', '#7a7440', '#565a30')[r.integers(3)] if cl(x, y) > 4.2 else ('#6a6258', '#7a7064', '#544c44')[r.integers(3)]); tufts(h, lambda x, y: cl(x, y) if cl(x, y) > 4.2 else -3, 1, 10, 2, 20, 2600, .45, ['#8a8444', '#a09450', '#5a6030'])
    L = (3.4, 16, 4.6); h.ring([(1.25, 0), (1.05, 3.2), (.92, 5.6), (.85, 7.4)], 16, '#e4dfd2', L); [h.ring([(q + .02, z), (q - .04, z + 1.2)], 16, '#a83424', L) for q, z in ((1.12, 1.6), (.97, 4.3))]; h.ring([(1.15, 7.4), (1.15, 7.55), (.6, 7.55), (.6, 8.5), (.85, 8.5), (.1, 9.3)], 14, '#2a2a2c', L); h.ring([(.5, 7.6), (.62, 7.6), (.62, 8.45)], 12, '#ffe8a0', L); h.box(4.8, 15, 4.4, 7.4, 17.4, 6.0, '#d8d2c2', .03); [h.quad((4.6, 14.8, 5.9), (7.6, 14.8, 5.9), (7.6, 16.2, 7.2), (4.6, 16.2, 7.2), '#8a3a2a'), h.quad((5.5, 14.97, 4.9), (6.1, 14.97, 4.9), (6.1, 14.97, 5.5), (5.5, 14.97, 5.5), '#2a3a44')]
    for i in range(420): x = -2.6 + .9 * sin((y := -3 + 28 * r.random()) * .7) * -1 + (r.random() - .5) * 1.4; h.leaves((x, y, -.35 + r.random() * .3), (.5, .5, .12), 3, .12, ['#e8ece8', '#c8d4d4'])
    for i in range(16): z = 4 + r.random() * 12; b = (-5 + r.random() * 9, 24 + r.random() * 10, 7 + r.random() * 5); [h.quad(b, (b[0] + s * .35, b[1], b[2] + .16), (b[0] + s * .7, b[1], b[2] + .06), (b[0] + s * .35, b[1], b[2] + .10), '#e8e8e4') for s in (-1, 1)] if i < 7 else None
    h.make(); water(-.5, -200, 60, -10, 400, '#2c4650', .12, .8, (.35, .9)); view((-1.6, -8, 5.8), (1.0, 14, 6.6), 46)
def table_(h, cloth='#7a6a54', wall='#3a3a2c', z=0): h.quad((-6, -3, z), (6, -3, z), (6, 1.6, z), (-6, 1.6, z), cloth); h.quad((-8, 2.6, -2), (8, 2.6, -2), (8, 2.6, 8), (-8, 2.6, 8), wall)
def drape(h, col, seed=2, x0=-3.0, x1=-.6): f = lambda x, y: .02 + .10 * abs(sin(x * 5 + y * 2.2 + seed)) * (.4 + .6 * abs(sin(y * 2 + seed))) + (0 if y > -1.5 else (y + 1.5) * 1.6); h.ground(f, x0, x1, -2.2, .8, 60, 60, lambda x, y: col)
@pic('art_flowers', 100, 126, dab=4)
def _():
    sky('#3a342a', '#3a342a', '#3a342a', strength=.5); h = Heap(4); r = h.r; table_(h, '#7a5a40', '#6a6a52'); g = Heap(5); g.ring([(.001, 0), (.42, 0), (.56, .25), (.60, .6), (.46, .98), (.32, 1.16), (.36, 1.28), (.40, 1.31)], 22, '#4a6a78'); g.ring([(.605, .55), (.61, .62), (.60, .68)], 22, '#c8b888'); drape(h, '#a89a80', 1, -2.6, .2)
    def flower(p, n, R, col, mid, k):
        n = np.array(n, float); n /= np.linalg.norm(n); a = np.cross(n, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(n, a); p = np.array(p, float); h.tube([(p[0] * .12, 0, 1.0), (p[0] * .5, p[1] * .4, 1.0 + (p[2] - 1.0) * .55), p - n * .05], [.022, .02, .016], '#4a5a28', 5)
        for lay in range(2):
            for i in range(k): t = 2 * pi * (i + .5 * lay) / k + r.random() * .12; d = a * cos(t) + b * sin(t); s = np.cross(n, d); R_ = R * (1 - .22 * lay) * (.9 + .2 * r.random()); w = R * 1.9 / k; h.quads([[p + d * R * .16 - s * w * .4, p + d * R * .16 + s * w * .4, p + d * R_ + s * w * .75 + n * R * (.10 + .14 * lay), p + d * R_ - s * w * .75 + n * R * (.12 + .14 * lay)]], lin(col) * (.75 + .45 * r.random()))
        h.leaves(p + n * .04, (R * .24, R * .24, R * .24), 60, R * .05, [mid, '#3a2410'], .5)
    for p, n, R, c, m, k in (((-.55, -.35, 1.75), (-.5, -1, .5), .40, '#e8e2d0', '#d89a28', 13), ((.10, -.50, 1.98), (.1, -1, .35), .46, '#e8b030', '#4a2a14', 15), ((.70, -.30, 1.70), (.7, -1, .4), .38, '#c84a2a', '#e8b84a', 11), ((-.25, -.2, 2.45), (-.3, -1, .8), .38, '#d86a34', '#5a2a14', 12), ((.45, -.15, 2.50), (.4, -1, .7), .36, '#e8e2d0', '#d89a28', 13), ((-.90, -.1, 2.20), (-.9, -.8, .5), .33, '#a83a4a', '#e0b050', 10), ((.98, -.05, 2.18), (1, -.8, .5), .32, '#e8c050', '#5a3014', 12), ((.12, -.52, 1.45), (.1, -1, 0), .30, '#c85a6a', '#e8c060', 10)): flower(p, n, R, c, m, k)
    for i in range(26): a = r.random() * 6.3; e = (cos(a) * (.5 + .5 * r.random()), -.25 + .5 * sin(a), 1.35 + r.random() * 1.2); h.tube([(0, 0, 1.15), (e[0] * .5, e[1] * .5, 1.2 + (e[2] - 1.2) * .6), e], [.014, .012, .006], '#3e4e24', 4); h.leaves(e, (.22, .16, .18), 9, .10, ['#4a6030', '#3a4a24', '#6a7a3a'], .2)
    h.leaves((.9, -1.0, .03), (.35, .25, .02), 9, .10, ['#e8b030', '#d8d0b8', '#c84a2a'], .3, 1); h.make(); g.make('vase', .25, True); lamp((-3.0, -4.6, 4.4), 1500, '#ffe8c4', .5); lamp((4, -4, 2.5), 260, '#b8c4d8', 1); view((0, -6.2, 2.0), (0, 0, 1.52), 33)
@pic('art_fruit', 100, 126, dab=4)
def _():
    sky('#2a241c', '#2a241c', '#2a241c', strength=.45); h = Heap(4); r = h.r; table_(h, '#7a5030', '#5a4a34'); drape(h, '#c0b498', 4, -2.2, 1.4); s = Heap(6); s.ring([(.001, 0), (.30, 0), (.34, .06), (.34, 1.35), (.26, 1.62), (.11, 1.82), (.10, 2.35), (.13, 2.36), (.13, 2.46), (.09, 2.47)], 20, '#2c5a30', (-.55, .45, .02)); s.ring([(.342, .45), (.343, 1.05)], 20, '#c8b888', (-.55, .45, .02)); s.ring([(.09, 2.45), (.085, 2.62), (.001, 2.62)], 10, '#a88458', (-.55, .45, .02))
    s.ring([(.001, .02), (.28, .02), (.30, .10), (.68, .36), (.84, .56), (.80, .56), (.60, .36), (.001, .20)], 26, '#8a6a48', (.55, .05, .04)); ap = lambda R: [(.12 * R, .10 * R), (.55 * R, -.02 * R), (.92 * R, .42 * R), (1.0 * R, .95 * R), (.82 * R, 1.42 * R), (.42 * R, 1.62 * R), (.10 * R, 1.46 * R)]
    for x, y, z, R, c in ((.32, -.18, .36, .27, '#b0281c'), (.86, -.12, .36, .27, '#c84a24'), (.60, .30, .38, .28, '#8a9a34'), (.58, .02, .66, .26, '#a8241c'), (-.62, -.85, .08, .28, '#c8a834')): s.ring(ap(R), 18, c, (x, y, z)); h.tube([(x, y, z + 1.4 * R), (x + .05, y, z + 1.85 * R)], .015, '#3a2414', 5)
    s.ring([(.001, 0), (.18, .02), (.27, .18), (.26, .36), (.15, .56), (.10, .70), (.04, .78)], 18, '#b8a43c', (.02, -1.12, .08)); h.tube([(.02, -1.12, .85), (.07, -1.12, 1.0)], .015, '#3a2414', 5)
    for i in range(34): a = r.random() * 6.3; q = r.random() ** .5; x, y, z = 1.22 + .34 * q * cos(a) + .1 * i / 34, -.62 + .22 * q * sin(a), .14 + .30 * r.random() * (1 - q * .6); s.ring([(.001, -.085), (.06, -.06), (.088, 0), (.06, .06), (.001, .085)], 10, ('#4a2040', '#3a1a38', '#5a2a4a')[i % 3], (x, y, z))
    h.quad((-.4, -1.62, .10), (.55, -1.50, .10), (.55, -1.44, .10), (-.4, -1.54, .10), '#b8b8b4'); h.tube([(-.82, -1.65, .10), (-.4, -1.58, .10)], .035, '#3a2014', 6); h.make(); s.make('fruit', .32, True); lamp((-3.2, -4.2, 3.8), 1400, '#ffe0b0', .5); lamp((4, -3.4, 2), 170, '#a8b4c8', 1); view((.12, -6.4, 1.9), (.12, 0, 1.12), 31)
# ---------- snapshots ----------
def person(o, x, y, face=0, pose=None, seat=0, k=1.0):
    """face 0 looks at the camera (toward -y)"""
    o = dict(o); o.setdefault('seed', 5); m, J, _k = F.build(o); rig = F.armature(J, 'Rig'); ob = F.mesh_object(m, 'p', rig); a = list(F.atlas(o).items())[0][1].a[::-1]; hh, ww = a.shape[:2]; im = bpy.data.images.new('skin', ww, hh); im.pixels.foreach_set(np.concatenate([np.clip(a[..., :3], 0, 1), np.ones((hh, ww, 1))], 2).astype('f').ravel()); mt = bpy.data.materials.new('skin'); ob.data.materials[0] = mt; mt.use_nodes = True; nt = mt.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; e = nt.nodes['Principled BSDF']; e.inputs['Roughness'].default_value = .85; e.inputs['Specular IOR Level'].default_value = .2; nt.links.new(t.outputs[0], e.inputs['Base Color'])
    ps = A.add(A.ARMS, pose or {})
    for pb in rig.pose.bones:
        rest = pb.bone.matrix_local.to_3x3(); q = A.quat(pb.name, ps.get(pb.name, (0, 0, 0))); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (rest.inverted() @ q @ rest).to_quaternion()
        if pb.name == 'Hips': px_, py, pz = ps.get('pos', (0, 0, 0)); pb.location = rest.inverted() @ Vector((px_, -py, pz))
    rig.location = (x, y, seat); rig.rotation_euler = (0, 0, math.radians(face)); rig.scale = (k,) * 3; return rig
P, v, D, CA = A.P, C.v, dict, C.CAST
KID = v(CA['ray_kid'], torso='tee', to=D(col='#b8582c'), sleeve=.42, collar='#b8582c', legcol='#3a4660'); LADY = v(CA['mom'], to=D(col='#c8a84a'), dress=(.215, .215, '#b8983e'), collar='#c8a84a')
def porch(h):
    for i in range(16): h.box(-4, 2, i * .19, 4, 2.04 - .012 * (i % 2), i * .19 + .175, '#c8c4b4', .05)
    h.box(-.55, 1.94, .2, .55, 2.0, 2.35, '#8a8678'); h.box(-.47, 1.9, .2, .47, 1.95, 2.27, '#2c5038'); h.box(-.3, 1.88, 1.4, .3, 1.91, 2.1, '#2a3432'); h.box(-2.6, .7, -.02, 2.6, 2, .2, '#7a6a54'); [h.box(x - .08, .72, .2, x + .08, .88, 3, '#d8d4c4') for x in (-2.0, 2.0)]; h.box(1.2, 1.93, 1.0, 1.9, 1.99, 2.1, '#d8d4c4'); h.box(1.27, 1.91, 1.07, 1.83, 1.94, 2.03, '#3a4648'); h.box(-1.9, 1.93, 1.0, -1.2, 1.99, 2.1, '#d8d4c4'); h.box(-1.83, 1.91, 1.07, -1.27, 1.94, 2.03, '#3a4648'); h.ground(lambda x, y: 0, -6, 6, -4, .8, 40, 24, lambda x, y: ('#5a6a34', '#6a7038', '#4a5a2c')[h.r.integers(3)])
@pic('photo_family', 112, 92, 'photo')
def _():
    sky('#c8d4dc', '#a8c0d0', '#7a9ab8'); sun(-150, 42, 3.4, '#fff0d8'); h = Heap(3); porch(h); h.make(); person(CA['dad'], -.62, .35, 6, P(UpperArm_R=(8, 6, 0), UpperArm_L=(14, 20, 0), Forearm_L=(30, 0, 20))); person(CA['mom'], .56, .38, -6, P(UpperArm_=(12, 2, 0), Forearm_=(46, 0, 24))); person(CA['ray'], -.02, .62, 0, P(Head=(6, 0, 0))); person(CA['sarah'], .02, -.15, 0, P(UpperArm_=(4, 14, 0), Head=(-4, 5, 0))); view((0, -3.8, 1.35), (0, 0, 1.06), 36)
@pic('photo_lake', 84, 98, 'photo', year=77)
def _():
    sky('#d8dcd8', '#a8c4d4', '#6a94b8', '#f0f0ec', .5, seed=6); sun(-140, 48, 3.8, '#fff0d0'); h = Heap(6); r = h.r; [conifer(h, -14 + i * .8 + r.random(), 30 + r.random() * 3, -.3, 3 + r.random() * 2.4, haze('#2c4430', 20, 60, '#90a8b0'), 60) for i in range(36)]; h.ground(lambda x, y: 0 - .06 * max(0, y - 1.2), -8, 8, -4, 5, 50, 30, lambda x, y: ('#a89468', '#b8a478', '#988458')[r.integers(3)]); h.make(); water(-.12, -40, 40, 1.8, 32, '#2c5468', .08, .3, (1, 4))
    person(v(CA['dad'], torso='tee', to=D(col='#c8c0a8'), sleeve=.4, collar='#c8c0a8', legcol='#5a5a48'), -.40, .1, 8, P(UpperArm_L=(6, 30, 0), Forearm_L=(20, 0, 40))); person(LADY, .55, .15, -8, P(UpperArm_=(10, 2, 0), Forearm_=(40, 0, 22))); person(KID, .06, -.16, 0, P(UpperArm_=(2, 6, 0), Head=(-3, -4, 0))); view((.02, -3.4, 1.22), (.06, 0, .98), 40)
@pic('photo_wedding', 88, 108, 'photo', year=64)
def _():
    sky('#d8dcd4', '#b8c8cc', '#8aa4b4'); sun(-140, 44, 3.0, '#fff0d8'); h = Heap(4); r = h.r
    for i in range(16): h.box(-4, 1.6, i * .22, 4, 1.64 - .012 * (i % 2), i * .22 + .205, '#d0ccbe', .04)
    h.box(-.95, 1.5, 0, .95, 1.6, 2.5, '#b8b4a4'); [h.box(s - .42, 1.46, 0, s + .42, 1.52, 2.35, '#6a2c20', .1) for s in (-.43, .43)]; h.ground(lambda x, y: 0, -5, 5, -4, 1.6, 30, 16, lambda x, y: ('#9a968a', '#8a867a')[r.integers(2)])
    for i in range(40): a = pi * i / 39; h.leaves((-cos(a) * 1.15, 1.2, max(.2, .4 + sin(a) * 2.2)), (.17, .12, .17), 16, .05, ['#4a6a3a', '#3a5a30', '#e8e0d0', '#d8a8a0'], .3)
    h.make(); person(v(CA['dad'], torso='suit', to=D(col='#1c1c22', tie='#8a8a92'), collar='#d8d4c8', legcol='#1c1c22', shoes='#0c0c0c'), -.28, .1, 10, P(UpperArm_L=(14, 6, 0), Forearm_L=(70, 0, 20))); person(v(CA['mom'], to=D(col='#e0dcd2'), dress=(.05, .30, '#dcd8ce'), collar='#e0dcd2', sleeve=1.0), .30, .06, -10, P(UpperArm_=(16, 2, 0), Forearm_=(62, 0, 28))); b = Heap(8); b.leaves((.27, -.24, 1.03), (.13, .1, .12), 90, .028, ['#e8e2d4', '#d89a9a', '#4a6a3a', '#e8d8b0'], .3); b.make(); view((0, -3.6, 1.35), (0, 0, 1.08), 34)
def studio(col): h = Heap(2); n = noise(64, 64, 5, 5, 4, 3); h.ground(lambda x, y: 0, -4, 4, -4, 2, 2, 2, lambda x, y: hexc(col) * .7); X = np.linspace(-3, 3, 33); q = [[(X[i], 1.4, X[j] + 2), (X[i + 1], 1.4, X[j] + 2), (X[i + 1], 1.4, X[j + 1] + 2), (X[i], 1.4, X[j + 1] + 2)] for i in range(32) for j in range(32)]; h.quads(q, np.array([lin(col) * (.45 + 1.0 * n[j * 2, i * 2]) for i in range(32) for j in range(32)])); h.make(); sky('#8a8a8a', '#8a8a8a', '#8a8a8a', strength=.45); lamp((-1.6, -2.4, 2.9), 120, '#fff0dc', .5); lamp((1.8, -2.2, 1.8), 40, '#e0e8ff', .7)
def portrait(o, col, z, face=8, pose=None, fov=17): studio(col); person(o, 0, 0, face, pose); view((0, -3.4, z), (0, 0, z - .06), fov)
@pic('photo_school', 76, 96, 'photo', year=85)
def _(): portrait(v(CA['ray'], torso='shirt', to=D(col='#6a86a8', tie='#3a2a3a'), collar='#7a96b8'), '#5a7a94', 1.60, 10, P(Head=(4, -3, 0)), 14)
@pic('photo_sarah', 76, 96, 'photo', year=88)
def _(): portrait(CA['sarah'], '#a87a6a', 1.03, -8, P(Head=(-2, 5, 0)), 13)
@pic('photo_kids', 112, 92, 'photo', year=83)
def _():
    sky('#d8dcd8', '#b0c4d0', '#7a9ab8'); sun(-130, 36, 3.6, '#ffe8c4'); h = Heap(9); r = h.r; h.ground(lambda x, y: 0, -8, 8, -4, 9, 60, 50, lambda x, y: ('#5a6a34', '#7a6a34', '#a8662a', '#6a7038')[r.integers(4)]); h.leaves((0, .5, .05), (1.6, .8, .34), 900, .07, AUT, .3, .5); [h.box(-6 + i * .31, 6, 0, -5.72 + i * .31, 6.05, 1.75 + .05 * r.random(), '#7a6a58', .15) for i in range(40)]; leafy(h, -2.6, 4.2, 0, 5.5, AUT, 1500); h.make()
    person(v(CA['ray'], h=1.62, torso='tee', to=D(col='#3a6a8a'), collar='#3a6a8a', sleeve=.42, legcol='#3a4660'), -.34, .35, 10, P(UpperArm_L=(10, 24, 0), Forearm_L=(24, 0, 30), Head=(5, 3, 0))); person(v(CA['sarah'], h=.92, to=D(col='#c8a83a', collar='#d8d2c4', btn='#d8d2c4'), dress=(.33, .15, '#b8983a')), .22, .1, -6, P(UpperArm_=(20, 60, 0), Head=(-6, 0, 0))); view((0, -3.3, 1.05), (0, 0, .82), 36)
@pic('photo_dog', 112, 92, 'photo', year=86)
def _():
    sky('#d8dcd8', '#b0c4d0', '#7a9ab8'); sun(-130, 40, 3.8, '#ffeccc'); h = Heap(12); r = h.r; g_ = lambda x, y: 0; h.ground(g_, -6, 6, -3, 8, 50, 50, lambda x, y: ('#5a6a34', '#6a7438', '#4a5a2c')[r.integers(3)]); tufts(h, g_, -2.4, 2.4, -1.2, 3, 2400, .09, ['#6a7a3a', '#7a8444', '#4a5a2c']); [h.box(-5 + i * .31, 5, 0, -4.72 + i * .31, 5.05, 1.75 + .05 * r.random(), '#8a7a66', .15) for i in range(34)]
    c, d, w, k = '#a86a34', '#8a5226', '#c89a64', '#16100c'; E = lambda p, rad, col, n=460, s=.030: h.leaves(p, rad, n * 3, s * .55, [col, hexc(col) * .82, np.clip(hexc(col) * 1.15, 0, 1)], .86)   # Rusty, sitting
    E((.10, .30, .24), (.24, .28, .23), c, 800); E((.02, .02, .42), (.17, .20, .28), c, 800); E((0, -.10, .40), (.12, .10, .20), w); E((-.02, -.06, .74), (.145, .15, .14), c, 700, .024); E((-.02, -.24, .70), (.070, .11, .060), w, 300, .018); [E((q - .02, -.02, .74), (.045, .07, .14), d, 260, .022) for q in (-.145, .145)]; [h.tube([(q, -.14, .30), (q, -.16, .04)], [.052, .045], c, 8, .1) for q in (-.09, .10)]; [E((q, -.20, .035), (.055, .08, .035), w, 160, .016) for q in (-.09, .10)]; E((.30, .06, .09), (.11, .16, .08), c, 300)
    [h.leaves(p_, (.020,) * 3, 40, .010, [k], .5) for p_ in ()]; [h.ring([(.001, -.022), (.020, -.010), (.022, .0), (.020, .010), (.001, .022)], 9, k, p_) for p_ in ((-.080, -.208, .785), (.040, -.208, .785))]; [h.ring([(.001, -.007), (.007, 0), (.001, .007)], 6, '#f0ece0', p_) for p_ in ((-.086, -.230, .793), (.034, -.230, .793))]; h.ring([(.001, -.022), (.026, -.010), (.034, .006), (.022, .020), (.001, .024)], 9, k, (-.02, -.352, .728)); h.leaves((-.02, -.32, .645), (.026, .03, .035), 40, .012, ['#b85a5a'], .5); h.ring([(.158, .56), (.162, .60)], 14, '#a82a22', (0, 0, 0), (.95, 1.0)); h.leaves((-.02, -.17, .54), (.022, .01, .022), 20, .012, ['#d8b848'], .5); h.make(); view((-.35, -2.3, .66), (.05, 0, .44), 34)
@pic('photos', 136, 68, 'strip')
def _():
    X = 0
    for o, c, z, f in ((CA['abbott'], '#6a7a8a', 1.44, 8), (v(CA['benny'], hat=None), '#8a6a5a', 1.55, -8), (CA['kid'], '#5a7a6a', 1.10, 6), (CA['halloran'], '#7a6a80', 1.42, -6)): yield (lambda o=o, c=c, z=z, f=f: portrait(o, c, z, f, None, 15))
# ---------- posters ----------
@pic('poster_moon', 96, 130, 'poster', word='TRANQUILITY', col='#e8dcb8')
def _():
    sky('#0c1420', '#0a101c', '#060a14'); r = np.random.default_rng(3); me = bpy.data.meshes.new('m'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=2); cr = r.normal(size=(150, 3)); cr /= np.linalg.norm(cr, axis=1)[:, None]; R = .03 + .20 * r.random(150) ** 3.2
    for q in bm.verts: d = np.array(q.co) / 2; t = np.arccos(np.clip(cr @ d, -1, 1)) / R; q.co *= 1 + float((np.where(t < 1, (t * t - 1) * .020, np.exp(-((t - 1.08) / .16) ** 2) * .010) * np.minimum(1, R * 9)).sum())
    [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(me); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) / 2; m = np.zeros(len(co))
    for c, s in (((-.45, -.8, .35), .42), ((.25, -.9, .30), .34), ((-.1, -.95, -.15), .26), ((.5, -.75, .05), .3), ((-.65, -.7, -.05), .34)): c = np.array(c) / np.linalg.norm(c); m = np.maximum(m, np.clip(1.25 - np.arccos(np.clip(co @ c, -1, 1)) / s, 0, 1))
    n = np.sin(co[:, 0] * 9 + co[:, 2] * 5) * np.sin(co[:, 2] * 11 - co[:, 1] * 4) * .12; g = np.clip(.62 - .34 * np.clip(m * 1.6, 0, 1) + n * .4, 0, 1); a.data.foreach_set('color', np.stack([g, g * .96, g * .84, np.ones_like(g)], 1).astype('f').ravel()); mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; vv = nt.nodes.new('ShaderNodeVertexColor'); vv.layer_name = 'Col'; e = nt.nodes['Principled BSDF']; e.inputs['Roughness'].default_value = 1; e.inputs['Specular IOR Level'].default_value = 0; nt.links.new(vv.outputs[0], e.inputs['Base Color']); me.materials.append(mt); o = bpy.data.objects.new('m', me); o.location = (0, 0, 2.3); bpy.context.scene.collection.objects.link(o); sun(-125, 28, 4.2, '#fff4dc', .5)
    h = Heap(3); [h.leaves((r.normal() * 5, 9, r.random() * 9 - 2), (.01, .01, .01), 1, .012 + .02 * r.random(), ['#ffffff']) for _ in range(150)]; h.make(); [lamp((x, 6, z), 60, '#ffffff', .1) for x in (-3, 3) for z in (1, 5)]; view((0, -9, 1.75), (0, 0, 1.75), 41)
@pic('poster_band', 84, 114, 'poster', word='HOLLOW', col='#e8c89a', sub='AUTUMN TOUR 88')
def _():
    sky('#d8481c', '#8a1c14', '#1c0a14', None, 0, '#ffa038', 0, 9, .95); h = Heap(7); r = h.r; h.ground(lambda x, y: .22 * sin(x * .5) + .1 * sin(x * 1.7), -30, 30, -5.5, 30, 40, 16, lambda x, y: '#080406')
    def br(p, d, L, w, k):
        d = np.array(d) / np.linalg.norm(d); e = np.array(p) + d * L; h.tube([p, (np.array(p) + e) / 2 + r.normal(size=3) * L * .07, e], [w, w * .8, w * .55], '#080406', 5)
        if k: [br(tuple(e), d + r.normal(size=3) * .62 + np.array((0, 0, .10)), L * (.62 + .2 * r.random()), w * .55, k - 1) for _ in range(3)]
    br((0, 12, 0), (.05, 0, 1), 2.7, .34, 5); [br((x, y, 0), ((r.random() - .5) * .5, 0, 1), 1.9 * s, .15 * s, 4) for x, y, s in ((-6.5, 20, 1.1), (6.8, 19, 1.0), (-11, 26, 1.2), (12, 27, 1.2))]; h.tube([(3.2, 10, .0), (3.2, 10, 1.25)], [.20, .13], '#080406', 6); h.ring([(.001, 1.2), (.15, 1.3), (.16, 1.45), (.001, 1.6)], 8, '#080406', (3.2, 10, 0)); h.make(); view((0, -6, 1.5), (0, 12, 4.0), 40)
# ---------- finishing ----------
def box_(a, r): c = np.cumsum(np.pad(a, ((r + 1, r), (r + 1, r)) + ((0, 0),) * (a.ndim - 2), 'edge'), 0); c = np.cumsum(c, 1); n = 2 * r + 1; return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n])
def brush(a, r):
    """each spot takes the calmest patch next to it, so edges stay and the rest turns to dabs of paint"""
    P_ = 16; a = np.pad(a, ((P_, P_), (P_, P_), (0, 0)), 'edge'); q = max(1, r // 2); n = (2 * q + 1) ** 2; m = box_(a, q) / n; l = a.mean(2); s = np.maximum(box_(l * l, q) / n - (box_(l, q) / n) ** 2, 0); num = 0; den = 0
    for dy, dx in ((-q, -q), (-q, q), (q, -q), (q, q), (0, -r), (0, r), (-r, 0), (r, 0)): sh = lambda t: np.roll(np.roll(t, dy, 0), dx, 1); w = 1 / (sh(s) * 1e4 + .02) ** 4; num = num + sh(m) * w[..., None]; den = den + w
    return (num / den[..., None])[P_:-P_, P_:-P_]
def shrink(a, w, h): H_, W = a.shape[:2]; ky, kx = H_ // h, W // w; return a[:h * ky, :w * kx].reshape(h, ky, w, kx, 3).mean((1, 3))
def render(w, h, samples=36):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = w * K, h * K; f = os.path.join(bpy.app.tempdir, 'r.png'); sc.render.filepath = f; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); b = np.empty(w * h * K * K * 4, 'f'); im.pixels.foreach_get(b); return b.reshape(h * K, w * K, 4)[::-1, :, :3].astype(float)
def contrast(a, k): return np.clip((a - .45) * k + .45, 0, 1)
def make(name):
    f, w, h, kind, n, k = ALL[name]; r = np.random.default_rng(len(name))
    if kind == 'strip':
        p = Pic(w, h, '#20150e', 3); gen = f(); i = 0
        for g in gen: F.clear(); g(); a = shrink(render(28, 48), 28, 48); a = photo(a, 80 + i, r); p.rect(3 + i * 33, 4, 35 + i * 33 - 1, 64, '#d8d2c0'); p.a[7:55, 5 + i * 33:33 + i * 33, :3] = a; i += 1
        p.quant(n); save_png(os.path.join(OUT, name + '.png'), p.a[..., :3]); print('PICTURE', name); return
    F.clear(); f(); a = render(w, h)
    if kind == 'oil':
        a = contrast(a * k.get('ev', 1), 1.08); g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.18, 0, 1); a = brush(brush(a, k.get('dab', 5)), 3); H_, W = a.shape[:2]; a *= 1 + (noise(W, H_, W // 5, H_ // 16, 3, 2)[..., None] - .5) * .16; a = shrink(a, w, h); yy, xx = np.mgrid[0:h, 0:w]; a *= (1 + .035 * (((xx + yy) % 2) - .5))[..., None]; a *= np.array([1.03, .985, .90]); e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); a *= (.80 + .20 * np.clip(e / 9, 0, 1))[..., None]
    elif kind == 'photo':
        a = shrink(a, w, h); a = photo(a, k.get('year', 89), r); b = 4; q = np.ones((h, w, 3)) * hexc('#d8d2c0'); q[b:h - b, b:w - b] = a[b:h - b, b:w - b]; a = q
    else:
        a = shrink(contrast(a, 1.15), w, h); p = Pic(w, h, '#000000', 3); p.a[..., :3] = np.clip(a, 0, 1); s_ = 2 if len(k['word']) < 9 else 1; c = k['col']
        if s_ == 2: text(p, w / 2, h - 28, k['word'], c, 2, center=True)
        else: text(p, w / 2, h - 18, k['word'], c, 1, center=True)
        if k.get('sub'): text(p, w / 2, h - 11, k['sub'], c, 1, gap=0, center=True)
        a = p.a[..., :3]; a = a * .93 + .03; [a.__setitem__((slice(None), x), a[:, x] * f_) for x, f_ in ((w // 2, .8), (w // 2 + 1, 1.18))]; a[h // 2] *= .8; a[h // 2 + 1] = np.clip(a[h // 2 + 1] * 1.18, 0, 1)   # it was folded once
    p = Pic(w, h, '#000000', 3); p.a[..., :3] = np.clip(a, 0, 1); p.quant(n); save_png(os.path.join(OUT, name + '.png'), p.a[..., :3]); print('PICTURE', name)
def photo(a, year, r):
    """the colour goes out of a print: blacks lift, the blue leaves first; the oldest are nearly brown"""
    old = min(1, max(0, (90 - year) / 28)); g = a.mean(2, keepdims=True); a = contrast(np.clip(a, 0, 1), 1.12); a = g + (a - g) * (1.0 - .75 * old); a = a * (.86 - .06 * old) + np.array([.085, .068, .050]) * (1 + old); a = a * np.array([1.05, 1.0, .90 - .10 * old]); return np.clip(a * (1 + (r.random(a.shape[:2]) - .5)[..., None] * .07), 0, 1)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; names = a or list(ALL)
    if a and '/' in a[0]: i, m = map(int, a[0].split('/')); names = list(ALL)[i::m]
    for q in names: make(q)
