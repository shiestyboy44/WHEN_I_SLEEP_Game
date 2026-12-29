"""blender --background --python check_clip.py -- <map> [min depth in metres]
Finds things that stand inside each other: every prop of a map is tested against every other prop and against the walls."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H, d)) for d in ('kit', 'maps')]
import types, traceback, numpy as np, geo, registry, props as K, mercer as Me, strip as St, house as Hs
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; name = a[0]; MIN = float(a[1]) if len(a) > 1 else .04
FLAT = {'tuft', 'branches', 'pine', 'cornrow', 'dirt_path', 'glow', 'smoke', 'flame', 'blob', 'leafpile', 'grass', 'grass_leaves', 'forest', 'dirt', 'chainlink', 'razor', 'glass'}
depth = 0; objs = []; cur = None
def wrap(mod, fn, nm):
    def f(g, *p, **k):
        global depth, cur
        if depth == 0:
            fr = sys._getframe(1)
            while fr and os.path.basename(fr.f_code.co_filename) in ('check_clip.py', 'props.py'): fr = fr.f_back
            objs.append(dict(n=nm, line='%s:%d' % (os.path.basename(fr.f_code.co_filename), fr.f_lineno), a=len(g.F), grp=g.group)); 
        depth += 1
        try: return fn(g, *p, **k)
        finally:
            depth -= 1
            if depth == 0: objs[-1]['b'] = len(g.F)
    setattr(mod, nm, f)
for mod, only in ((K, None), (Me, ('closet', 'camera', 'clothes', 'box3', 'pumpkin')), (St, ('rack', 'cooler', 'register', 'plant', 'lightbox'))):
    for nm in list(vars(mod)):
        fn = getattr(mod, nm)
        if isinstance(fn, types.FunctionType) and fn.__module__ == mod.__name__ and (only is None or nm in only) and fn.__code__.co_varnames[:1] == ('g',): wrap(mod, fn, nm)
made = []
def wrapm(nm):
    fn = getattr(geo.Geo, nm)
    def f(g, *p, **k):
        global depth
        if depth: return fn(g, *p, **k)
        fr = sys._getframe(1)
        while os.path.basename(fr.f_code.co_filename) in ('check_clip.py', 'geo.py'): fr = fr.f_back
        if os.path.basename(fr.f_code.co_filename) == 'house.py': return fn(g, *p, **k)
        o = dict(line='%s:%d' % (os.path.basename(fr.f_code.co_filename), fr.f_lineno), a=len(g.F)); depth += 1
        try: return fn(g, *p, **k)
        finally: depth -= 1; o['b'] = len(g.F); made.append(o)
    setattr(geo.Geo, nm, f)
[wrapm(n) for n in ('box', 'bevel', 'hull4', 'cyl', 'tube', 'lathe', 'sph')]
fn, cams, kw = registry.MAPS[name]; g = geo.Geo(name, sub=1); fn(g)
own = np.full(len(g.F), -1)
for i, o in enumerate(objs): own[o['a']:o['b']] = i
def tree(fs):
    V, T = [], []
    for f in fs: b = len(V); V += [tuple(p) for p in f[0]]; T.append(tuple(range(b, b + len(f[0]))))
    return BVHTree.FromPolygons(V, T), np.array(V)
for i, o in enumerate(objs):
    fs = [f for f in g.F[o['a']:o['b']] if f[2] not in FLAT and not f[2].startswith('foliage')]
    if fs: o['t'], v = tree(fs); o['lo'], o['hi'] = v.min(0), v.max(0)
def rep(d): return ' '.join('%.2f' % x for x in d)
live = [o for o in objs if 't' in o]; seen = {}
for i, o in enumerate(live):
    for q in live[i + 1:]:
        lo, hi = np.maximum(o['lo'], q['lo']), np.minimum(o['hi'], q['hi']); d = hi - lo
        if (d < MIN).any() or o['line'] == q['line'] and o['n'] == q['n'] and np.allclose(o['lo'], q['lo']): continue
        if o['t'].overlap(q['t']): c = (lo + hi) / 2; seen.setdefault((o['n'], o['line'], q['n'], q['line']), []).append((float(d.min()), rep(c), rep(d)))
for k, v in sorted(seen.items(), key=lambda kv: -max(x[0] for x in kv[1])): v.sort(reverse=True); print('CLIP', name, '%s@%s  x  %s@%s' % k, 'x%d' % len(v), 'depth %.2f at (%s) size (%s)' % v[0])
# props against walls: a big upright face with part of the prop behind it
walls = []
for i, f in enumerate(g.F):
    if own[i] >= 0 or f[2] in FLAT or len(f[0]) != 4: continue
    P = np.array(f[0]); n = np.cross(P[1] - P[0], P[3] - P[0]); A = np.linalg.norm(n)
    if A > .5 and abs(n[1]) < .1 * A: walls.append((P, n / A, f[2]))
for o in live:
    Q = np.concatenate([np.array(f[0]) for f in g.F[o['a']:o['b']] if f[2] not in FLAT and not f[2].startswith('foliage')]); worst = None
    for P, n, m in walls:
        lo, hi = P.min(0) - 1e-3, P.max(0) + 1e-3; ax = 0 if abs(n[0]) > .7 else 2 if abs(n[2]) > .7 else None
        if ax is None: continue
        if (o['hi'] < lo).any() or (o['lo'] > hi).any(): continue
        s = (Q - P[0]) @ n; ot = 2 - ax; inside = (Q[:, ot] > lo[ot]) & (Q[:, ot] < hi[ot]) & (Q[:, 1] > lo[1]) & (Q[:, 1] < hi[1]); back = s[inside]
        if len(back) and back.min() < -MIN and s.max() > MIN: d = min(-back.min(), s.max()); worst = max(worst or (0,), (float(d), m, rep(P.mean(0)), rep(n)))
    if worst: print('WALL', name, o['n'], o['line'], 'at (%s)' % rep((o['lo'] + o['hi']) / 2), 'goes %.2f through %s at (%s) n (%s)' % worst)
# hand-made pieces (boxes, tubes) against props
for o in made:
    fs = [f for f in g.F[o['a']:o['b']] if f[2] not in FLAT]
    if not fs: continue
    t, v = tree(fs); lo0, hi0 = v.min(0), v.max(0)
    for q in live:
        lo, hi = np.maximum(lo0, q['lo']), np.minimum(hi0, q['hi']); d = hi - lo
        if (d < max(MIN, .05)).any() or not t.overlap(q['t']): continue
        print('MADE', name, o['line'], fs[0][2], ' x ', q['n'], q['line'], 'depth %.2f at (%s) size (%s)' % (d.min(), rep((lo + hi) / 2), rep(d)))
# flat pictures and lettering that hang in the air: nothing behind them
flat = [f for f in g.F if len(f[0]) == 4 and f[5] in (9, 99) and abs(np.cross(f[0][1] - f[0][0], f[0][3] - f[0][0])[1]) < 1e-3 * 1 + .3 * np.linalg.norm(np.cross(f[0][1] - f[0][0], f[0][3] - f[0][0]))]; ft = {}
allt, _ = tree([f for f in g.F if f[2] not in ('glass', 'chainlink', 'razor')])
for f in flat:
    if f[2] in FLAT or f[2].startswith('foliage') or f[2] in ('stained', 'lamp_glow', 'plain'): continue
    P = np.array(f[0]); n = np.cross(P[1] - P[0], P[3] - P[0]); A = np.linalg.norm(n); n /= A; hit = 0
    for u, v in ((.1, .1), (.9, .1), (.5, .5), (.1, .9), (.9, .9)):
        p = P[0] + (P[1] - P[0]) * u + (P[3] - P[0]) * v; r = allt.ray_cast(tuple(p - n * .002), tuple(-n), .09); hit += r[0] is not None
    if hit < 3: ft.setdefault((f[2], rep(P.mean(0))), hit)
for (m, c), h in ft.items(): print('FLOAT', name, m, 'at', c, 'hits', h)
print('DONE', name, len(live), 'props')
