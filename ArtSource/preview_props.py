"""contact sheets of the props: -- world | hands"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H, d)) for d in ('kit', 'maps', '.')]; sys.path.insert(0, H)
import geo, props_out as P, contextlib
which = sys.argv[-1]; g = geo.Geo('sheet', sub=9); g.bake = lambda f, *q: (setattr(g, 'stats', 0), [[(1, 1)] * len(x[0]) for x in f])[1]; cams = []
if which == 'hands':
    for i, n in enumerate(n for n in P.P if n.startswith('vm_')):
        with g.at(i * 6, 0, 0): P.P[n][0](g)
        cams.append(((i * 6, 0, 0), (i * 6, 0, -1)))
elif which == 'big':
    for i, (n, cc) in enumerate((('bus', [((-6, 2.2, 8), (0, 1.3, 0)), ((6, 2, -8), (0, 1.3, 0)), ((0, 1.9, 2.8), (0, 1.5, -4)), ((-.1, 1.9, -3.6), (.2, 1.5, 4)), ((-4.2, 1.7, 3.75), (0, 1.2, 3.75))]), ('police_car', [((-4, 1.7, 4), (0, .7, 0))]), ('dog', [((-1.2, .8, 1.2), (0, .45, 0)), ((.1, 1.2, 1.5), (0, .5, 0))]), ('bear', [((-.4, .5, 1.0), (0, .25, 0))]), ('bear_torn', [((-.4, .8, 1.0), (0, .1, 0))]))):
        with g.at(i * 30, 0, 0): P.P[n][0](g)
        cams += [((a[0] + i * 30, a[1], a[2]), (b[0] + i * 30, b[1], b[2])) for a, b in cc]
else:
    ns = ['rake', 'trash_bin', 'dog_food', 'film_carton', 'paper_ream', 'bundle', 'plate_food', 'milk_carton', 'polaroid', 'leaf_heap', 'leaf_scatter', 'flashlight', 'spoon', 'gavel', 'shoe', 'rope', 'car_door', 'monkey', 'umbrella', 'stopwatch', 'book_closed']; big = dict(rake=2.4, trash_bin=1.8, bundle=2.2, leaf_heap=3, leaf_scatter=4, rope=5, car_door=2.6, umbrella=1.8, dog_food=1.2, film_carton=1, paper_ream=.9, monkey=.8, plate_food=.6)
    for i, n in enumerate(ns):
        with g.at(i * 12, 0, 0): P.P[n][0](g)
        k = big.get(n, .35); y = {'rope': -1.4, 'rake': .8, 'car_door': .6, 'bundle': .1, 'dog_food': .25, 'umbrella': .2, 'monkey': .08, 'trash_bin': .4}.get(n, .02); cams.append(((i * 12 - k * .5, y + k * .5, k * .75), (i * 12, y, 0)))
g.export(os.path.join(geo.ROOT, 'ArtSource/_preview/_tmp_%s.fbx' % which), ident=True); geo.preview(cams, os.path.join(geo.ROOT, 'ArtSource/_preview/props_%s.png' % which), 420, 280)
