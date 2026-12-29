"""blender --background --python build_map.py -- <map> [preview]"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H, d)) for d in ('kit', 'maps')]
import time, geo, importlib
a = sys.argv[sys.argv.index('--') + 1:]; t = time.time(); import registry; fn, cams, kw = registry.MAPS[a[0]]; g = geo.Geo(a[0], sub=kw.pop('sub', 1.0)); fn(g)
if 'nobake' in a: g.bake = lambda f, *q: (setattr(g, 'stats', 0), [[(1, 1)] * len(x[0]) for x in f])[1]
g.export(ident='preview' in a, **kw); print('TIME', round(time.time() - t, 1))
if 'preview' in a: geo.preview(cams, os.path.join(geo.ROOT, 'ArtSource/_preview/map_%s.png' % a[0]))
