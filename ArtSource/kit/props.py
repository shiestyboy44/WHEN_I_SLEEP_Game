"""Furniture, fittings and street things. Local origin at the middle of the footprint on the floor; the front faces +z."""
import math; from math import pi, sin, cos
WD, W_, DK, WH = 'wood_dark', 'wood', 'dark_plastic', 'wood_white'
def legs(g, w, d, h, t, mat, tint=None, i=.0):
    for sx in (-1, 1):
        for sz in (-1, 1): x, z = sx * (w / 2 - t / 2 - i), sz * (d / 2 - t / 2 - i); g.box(x - t / 2, 0, z - t / 2, x + t / 2, h, z + t / 2, mat, tint, skip='ud')
def chair(g, mat=W_, tint=None, seat=None, solid=True):
    legs(g, .40, .40, .43, .045, mat, tint); g.box(-.22, .43, -.21, .22, .47, .22, mat, tint)
    if seat: g.bevel(-.19, .47, -.18, .19, .515, .19, .02, 'cloth', seat)
    for x in (-.19, .19): g.box(x - .022, .47, -.21, x + .022, .98, -.17, mat, tint)
    g.box(-.21, .86, -.215, .21, .98, -.175, mat, tint); g.box(-.17, .64, -.205, .17, .70, -.18, mat, tint)
    for x in (-.1, 0, .1): g.box(x - .014, .47, -.20, x + .014, .86, -.18, mat, tint)
    g.box(-.19, .18, -.012, .19, .205, .012, mat, tint)
    if solid: g.solid(-.2, -.2, .2, .2, 0, .9)
def table(g, w, d, h=.74, mat=W_, tint=None, cloth=None, t=.07, shelf=False, solid=True):
    legs(g, w, d, h - .04, t, mat, tint, .03); g.box(-w / 2, h - .04, -d / 2, w / 2, h, d / 2, mat, tint); g.box(-w / 2 + .07, h - .13, -d / 2 + .06, w / 2 - .07, h - .04, d / 2 - .06, mat, tint, skip='ud')
    if shelf: g.box(-w / 2 + .05, .14, -d / 2 + .05, w / 2 - .05, .17, d / 2 - .05, mat, tint)
    if cloth: 
        e = .012; g.box(-w / 2 - e, h, -d / 2 - e, w / 2 + e, h + .008, d / 2 + e, 'cloth', cloth); n = 7
        for sx in (-1, 1): g.quad((sx * (w / 2 + e), h - .22, sx * (d / 2 + e)), (sx * (w / 2 + e), h - .22, -sx * (d / 2 + e)), (sx * (w / 2 + e), h, -sx * (d / 2 + e)), (sx * (w / 2 + e), h, sx * (d / 2 + e)), 'cloth', cloth); g.quad((-sx * (w / 2 + e), h - .22, sx * (d / 2 + e)), (sx * (w / 2 + e), h - .22, sx * (d / 2 + e)), (sx * (w / 2 + e), h, sx * (d / 2 + e)), (-sx * (w / 2 + e), h, sx * (d / 2 + e)), 'cloth', cloth)
    if solid: g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, h)
def bed(g, w, l, quilt='quilt', qt=None, pillows=1, wood=WD, tint=None, sheet='#c8c4b8', messy=False, hb=.95):
    """head end at -z"""
    g.box(-w / 2, .0, -l / 2 - .05, w / 2, hb, -l / 2 + .01, wood, tint); g.box(-w / 2 - .02, hb, -l / 2 - .065, w / 2 + .02, hb + .04, -l / 2 + .02, wood, tint); g.box(-w / 2, 0, l / 2 - .01, w / 2, .52, l / 2 + .04, wood, tint); g.box(-w / 2 + .08, .55, -l / 2 + .01, w / 2 - .08, hb - .12, -l / 2 + .022, wood, '#c0c0c0')
    for s in (-1, 1): g.box(s * w / 2 - .03 * (s > 0), .16, -l / 2, s * w / 2 + .03 * (s < 0), .32, l / 2, wood, tint)
    g.bevel(-w / 2 + .03, .24, -l / 2 + .01, w / 2 - .03, .52, l / 2 - .01, .04, 'cloth', sheet)
    e = .035; top = .56; z0 = -l / 2 + .58; W2 = w / 2 + e
    pts = 5
    for i in range(pts):
        za, zb = z0 + (l / 2 - .01 - z0) * i / pts, z0 + (l / 2 - .01 - z0) * (i + 1) / pts; h = lambda z, q: top + .018 * sin(z * 5 + q) + (.05 * max(0, sin(z * 2.2 + q)) if messy else 0)
        g.quad((-W2 + .05, h(zb, 0), zb), (0, h(zb, 2), zb), (0, h(za, 2), za), (-W2 + .05, h(za, 0), za), quilt, qt); g.quad((0, h(zb, 2), zb), (W2 - .05, h(zb, 1), zb), (W2 - .05, h(za, 1), za), (0, h(za, 2), za), quilt, qt)
        g.quad((W2 - .05, h(zb, 1), zb), (W2, .26, zb), (W2, .26, za), (W2 - .05, h(za, 1), za), quilt, qt); g.quad((-W2, .26, zb), (-W2 + .05, h(zb, 0), zb), (-W2 + .05, h(za, 0), za), (-W2, .26, za), quilt, qt)
    g.box(-W2 + .05, .54, z0 - .16, W2 - .05, .585, z0 + .02, 'cloth', sheet)
    for i in range(pillows): x = 0 if pillows == 1 else (-w / 4 if i == 0 else w / 4); g.hull4([(x - .30, .52, -l / 2 + .44), (x + .30, .52, -l / 2 + .44), (x + .30, .52, -l / 2 + .06), (x - .30, .52, -l / 2 + .06)], [(x - .22, .645, -l / 2 + .36), (x + .22, .645, -l / 2 + .36), (x + .22, .665, -l / 2 + .12), (x - .22, .665, -l / 2 + .12)], 'cloth', '#d8d4c8')
    g.solid(-w / 2, -l / 2 - .05, w / 2, l / 2, 0, .6)
def drawers(g, w, d, h, rows, cols=1, mat=WD, tint=None, front='drawer', solid=True):
    g.box(-w / 2, .06, -d / 2, w / 2, h - .03, d / 2, mat, tint, skip='d'); g.box(-w / 2 + .03, 0, -d / 2 + .02, w / 2 - .03, .06, d / 2 - .03, mat, '#606060'); g.box(-w / 2 - .015, h - .03, -d / 2, w / 2 + .015, h, d / 2 + .02, mat, tint); cw, rh = (w - .04) / cols, (h - .13) / rows
    for r in range(rows):
        for c in range(cols): x = -w / 2 + .02 + cw * (c + .5); y = .09 + rh * (r + .5); g.box(x - cw / 2 + .012, y - rh / 2 + .01, d / 2, x + cw / 2 - .012, y + rh / 2 - .01, d / 2 + .018, front, tint, fit='s', sub=9)
    if solid: g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, h)
def cabinet(g, w, d, h, cols, mat='cabinet', tint=None, top='counter', toptint=None, drawer=True, y0=0, solid=True):
    """base unit (y0 = 0) or wall unit"""
    b = .09 if y0 == 0 else 0; g.box(-w / 2, y0 + b, -d / 2, w / 2, y0 + h - .04, d / 2, W_, tint, skip=''); 
    if y0 == 0: g.box(-w / 2, 0, -d / 2, w / 2, .09, d / 2 - .06, W_, '#403830')
    g.box(-w / 2 - .005, y0 + h - .04, -d / 2, w / 2 + .005, y0 + h, d / 2 + .03, top, toptint); cw = w / cols; hd = .17 if drawer else 0
    for c in range(cols):
        x = -w / 2 + cw * (c + .5); g.box(x - cw / 2 + .012, y0 + b + .015, d / 2, x + cw / 2 - .012, y0 + h - .055 - hd, d / 2 + .018, mat, tint, fit='s', sub=9)
        if drawer: g.box(x - cw / 2 + .012, y0 + h - .045 - hd, d / 2, x + cw / 2 - .012, y0 + h - .055, d / 2 + .018, 'drawer', tint, fit='s', sub=9)
    if solid: g.solid(-w / 2, -d / 2, w / 2, d / 2, y0, y0 + h)
def couch(g, w, mat='couch', tint=None, d=.92, cushions=2):
    a = .18; g.box(-w / 2, .10, -d / 2, w / 2, .30, d / 2 - .04, mat, tint); g.bevel(-w / 2, .30, -d / 2, w / 2, .88, -d / 2 + .24, .06, mat, tint)
    for s in (-1, 1): x = s * (w / 2 - a / 2); g.bevel(x - a / 2, .10, -d / 2 + .06, x + a / 2, .62, d / 2 - .02, .05, mat, tint)
    cw = (w - 2 * a) / cushions
    for i in range(cushions): x = -w / 2 + a + cw * (i + .5); g.bevel(x - cw / 2 + .008, .30, -d / 2 + .2, x + cw / 2 - .008, .46, d / 2, .04, mat, tint); g.hull4([(x - cw / 2 + .01, .46, -d / 2 + .40), (x + cw / 2 - .01, .46, -d / 2 + .40), (x + cw / 2 - .01, .46, -d / 2 + .2), (x - cw / 2 + .01, .46, -d / 2 + .2)], [(x - cw / 2 + .03, .84, -d / 2 + .32), (x + cw / 2 - .03, .84, -d / 2 + .32), (x + cw / 2 - .03, .84, -d / 2 + .2), (x - cw / 2 + .03, .84, -d / 2 + .2)], mat, tint)
    for sx in (-1, 1):
        for sz in (-1, 1): g.cbox(sx * (w / 2 - .07), 0, sz * (d / 2 - .1), .06, .1, .06, WD)
    g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, .75)
def tv(g, name, w=.62, console=True, y=0):
    """a wood-cabinet television; the screen is its own part so the story can switch it"""
    h = w * .80; d = w * .62; yb = y
    if console: g.box(-w * .62, .10, -d / 2, w * .62, .54, d / 2, 'panel'); legs(g, w * 1.2, d, .10, .05, WD); g.box(-w * .60, .16, d / 2, w * .60, .48, d / 2 + .012, 'cloth', '#4a3a28'); yb = .54; g.solid(-w * .62, -d / 2, w * .62, d / 2, 0, 1.1)
    g.box(-w / 2, yb, -d / 2 + .06, w / 2, yb + h, d / 2 - .02, 'panel'); g.hull4([(w / 2 - .08, yb + .06, -d / 2 + .06), (-w / 2 + .08, yb + .06, -d / 2 + .06), (-w / 2 + .08, yb + h - .06, -d / 2 + .06), (w / 2 - .08, yb + h - .06, -d / 2 + .06)], [(w / 4, yb + .14, -d / 2 - .04), (-w / 4, yb + .14, -d / 2 - .04), (-w / 4, yb + h - .14, -d / 2 - .04), (w / 4, yb + h - .14, -d / 2 - .04)], DK)
    zf = d / 2 - .02; sw = w * .68; g.box(-w / 2 + .02, yb + .025, zf, w / 2 - .02, yb + h - .025, zf + .015, DK); 
    with g.part('tv_' + name, -w / 2 + .045 + sw / 2, yb + h / 2, zf + .017, 0, kind='tv'): 
        s, t = sw / 2, h / 2 - .055; b = .02
        for (x0, x1), (u0, u1) in (((-s, 0), (0, .5)), ((0, s), (.5, 1))): z0_, z1_ = (0, b) if x0 < 0 else (b, 0); g.quad((x0, -t, z0_), (x1, -t, z1_), (x1, t, z1_), (x0, t, z0_), 'screen_off', uv=[(u0, 0), (u1, 0), (u1, 1), (u0, 1)], sub=9)
    for i, r in enumerate((.034, .034, .018, .018)): g.with_knob(w / 2 - .09, yb + h - .10 - i * .085, zf + .015, r) if hasattr(g, 'with_knob') else g.box(w / 2 - .09 - r, yb + h - .10 - i * .085 - r, zf + .015, w / 2 - .09 + r, yb + h - .10 - i * .085 + r, zf + .035, 'metal', '#c0b8a0')
    for s in (-1, 1): g.tube([(0, yb + h, -.02), (s * .24, yb + h + .36, -.06)], .006, 3, 'metal', caps=False)
    return yb + h
def floorlamp(g, shade='#c8a868', h=1.5): g.cyl(0, 0, .03, 0, .14, .13, 10, WD); g.cyl(0, .03, h, 0, .013, n=5, mat='metal', tint='#8a7850', cap=''); g.cyl(0, h - .06, h + .20, 0, .19, .12, 10, 'cloth', shade, cap=''); g.cyl(0, h - .05, h + .19, 0, .12 - .001, .185, 10, 'cloth', shade, cap='') if False else None; g.solid(-.12, -.12, .12, .12, 0, 1.4)
def tablelamp(g, y, shade='#d8b878', base='#6a7a6a'): g.lathe([(.05, y), (.075, y + .05), (.055, y + .15), (.02, y + .2), (.012, y + .27)], 8, 'plain', base); g.cyl(0, y + .22, y + .40, 0, .13, .08, 10, 'cloth', shade, cap='')
def bookshelf(g, w, h, d=.28, shelves=4, mat=WD, fill='books', solid=True):
    g.box(-w / 2, 0, -d / 2, -w / 2 + .03, h, d / 2, mat); g.box(w / 2 - .03, 0, -d / 2, w / 2, h, d / 2, mat); g.box(-w / 2, h - .03, -d / 2, w / 2, h, d / 2, mat); g.box(-w / 2 + .03, .02, -d / 2, w / 2 - .03, h, -d / 2 + .015, mat, '#707070')
    for i in range(shelves):
        y = .06 + (h - .1) / shelves * i; g.box(-w / 2 + .03, y, -d / 2, w / 2 - .03, y + .025, d / 2 - .01, mat); hh = (h - .1) / shelves - .06; ww = w - .1
        if fill: f = fill if isinstance(fill, str) else fill[i % len(fill)]; g.box(-ww / 2, y + .025, -d / 2 + .02, ww / 2, y + .025 + min(hh, .27 if f == 'books' else hh), d / 2 - .06, f, skip='nd', sub=9, mats={}) if False else _shelffill(g, ww, y + .025, min(hh, .27), d, f)
    if solid: g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, h)
def _shelffill(g, w, y, h, d, f):
    n = max(1, round(w / .55)); z = d / 2 - .06
    for i in range(n): x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; g.quad((x0, y, z), (x1, y, z), (x1, y + h, z), (x0, y + h, z), f, fit=True, sub=9)
    g.quad((-w / 2, y + h, z), (w / 2, y + h, z), (w / 2, y + h, -d / 2 + .02), (-w / 2, y + h, -d / 2 + .02), 'plain', '#6a6048')
def fridge(g): g.bevel(-.40, .05, -.35, .40, 1.80, .32, .03, 'plain', '#b0ae98', skip='s') ; g.box(-.40, .06, .32, .40, 1.77, .38, 'fridge', fit='s', sub=.7); g.box(-.38, 0, -.3, .38, .06, .33, DK); g.solid(-.4, -.35, .4, .38, 0, 1.8)
def stove(g): g.box(-.40, .06, -.32, .40, .90, .32, 'plain', '#c0bca8', skip='s'); g.box(-.40, .06, .32, .40, .90, .34, 'oven', fit='s', sub=.5); g.quad((-.40, .905, .34), (.40, .905, .34), (.40, .905, -.26), (-.40, .905, -.26), 'stovetop', fit=True, sub=.5); g.box(-.40, .90, -.32, .40, 1.08, -.26, 'plain', '#c0bca8'); g.box(-.30, .68, .36, .30, .70, .38, 'metal'); g.solid(-.4, -.32, .4, .34, 0, .95)
def sinkunit(g, y): g.box(-.40, y, -.25, .40, y + .012, .25, 'metal'); [g.box(x - .16, y + .012, -.17, x + .16, y + .014, .19, 'metal', '#50524e') for x in (-.19, .19)]; g.tube([(0, y, -.21), (0, y + .24, -.21), (0, y + .28, -.15), (0, y + .24, -.05)], .014, 5, 'metal'); [g.cyl(x, y, y + .06, -.21, .02, n=5, mat='metal') for x in (-.1, .1)]
def toaster(g, y): g.bevel(-.15, y + .015, -.09, .15, y + .19, .09, .03, 'metal'); g.box(-.11, y + .19, -.05, .11, y + .192, -.02, DK); g.box(-.11, y + .19, .02, .11, y + .192, .05, DK); g.box(.15, y + .10, -.02, .17, y + .12, .02, DK)
def cup(g, x, y, z, c='#c8c4b4', r=.038, h=.09): g.cyl(x, y, y + h, z, r * .85, r, 8, 'plain', c, cap='d'); g.cyl(x, y + h * .8, y + h * .81, z, r * .9, n=8, mat='plain', tint='#2a1a10', cap='u')
def plate(g, x, y, z, r=.12, food=None):
    g.cyl(x, y, y + .012, z, r * .7, r, 10, 'plain', '#c8c4b4')
    if food: [g.sph(x + dx, y + .018, z + dz, rr, 'plain', c, 6, 4, (1, .45, 1)) for dx, dz, rr, c in food]
def tub(g): g.box(-.40, 0, -.85, .40, .16, .85, 'plain', '#b8b8ae'); [g.box(*b, 'plain', '#b8b8ae') for b in ((-.40, .16, -.85, -.32, .56, .85), (.32, .16, -.85, .40, .56, .85), (-.32, .16, -.85, .32, .56, -.77), (-.32, .16, .77, .32, .56, .85))]; g.tube([(0, .62, -.85), (0, .62, -.72), (0, .58, -.68)], .02, 5, 'metal'); g.solid(-.4, -.85, .4, .85, 0, .56)
def toilet(g): g.bevel(-.20, .38, -.29, .20, .78, -.10, .02, 'plain', '#b8b8ae'); g.lathe([(.11, 0), (.10, .18), (.19, .36), (.20, .40)], 10, 'plain', '#b8b8ae', 0, .12); g.cyl(0, .40, .43, .12, .205, n=10, mat='plain', tint='#a8a89c'); g.solid(-.2, -.29, .2, .32, 0, .7)
def rug(g, w, d, mat='carpet_red', tint=None, y=.012): g._flat(0, y, 0, w, d, 0, mat, tint) if False else g.quad((-w / 2, y, d / 2), (w / 2, y, d / 2), (w / 2, y, -d / 2), (-w / 2, y, -d / 2), mat, tint); e = .06; [g.quad((-w / 2 + a, y + .003, d / 2 - b), (w / 2 - a, y + .003, d / 2 - b), (w / 2 - a, y + .003, d / 2 - b - .03), (-w / 2 + a, y + .003, d / 2 - b - .03), mat, '#d0c090') for a, b in ((e, e), (e, d - e - .03))]
def curtains(g, w, h, mat='curtain', tint='#a08860', gap=.55, y=0):
    """hangs in front of a window: centre x, bottom y, facing +z"""
    g.tube([(-w / 2 - .12, y + h + .03, .05), (w / 2 + .12, y + h + .03, .05)], .012, 5, 'metal', '#8a7040'); pw = (w * (1 - gap)) / 2 + .10
    for s in (-1, 1):
        x0 = s * (w / 2 + .10); n = 6
        for i in range(n): a, b = x0 - s * pw * i / n, x0 - s * pw * (i + 1) / n; za, zb = .03 + .035 * (i % 2), .03 + .035 * ((i + 1) % 2); q = [(a, y, za), (b, y, zb), (b, y + h, zb), (a, y + h, za)]; q = q if s < 0 else [q[1], q[0], q[3], q[2]]; g.quad(*q, mat, tint); g.quad(q[1], q[0], q[3], q[2], mat, tint)
def frame(g, x, y, z, w, h, ry, pic, wood=WD): 
    with g.at(x, y, z, ry): g.box(-w / 2 - .025, -h / 2 - .025, 0, w / 2 + .025, h / 2 + .025, .02, wood); g.quad((-w / 2, -h / 2, .022), (w / 2, -h / 2, .022), (w / 2, h / 2, .022), (-w / 2, h / 2, .022), pic, fit=True, sub=9)
def windowframe(g, axis, c, w, y0, y1, line, tint='#b0ac9c', cross=True):
    """bars and glass standing in a hole of the wall that lies on 'line'"""
    t = .03; b = (lambda u0, v0, u1, v1, d=.03: g.box(c + u0, v0, line - d, c + u1, v1, line + d, WH, tint)) if axis == 'x' else (lambda u0, v0, u1, v1, d=.03: g.box(line - d, v0, c + u0, line + d, v1, c + u1, WH, tint)); h = w / 2
    b(-h, y0, -h + t * 1.4, y1); b(h - t * 1.4, y0, h, y1); b(-h, y0, h, y0 + t * 1.4, .06); b(-h, y1 - t * 1.4, h, y1)
    if cross: m = (y0 + y1) / 2; b(-h, m - t / 2, h, m + t / 2, .02); b(-t / 2, y0, t / 2, y1, .02)
    if axis == 'x': g.pic(c, (y0 + y1) / 2, line, w, y1 - y0, 0, 'glass', two=True)
    else: g.pic(line, (y0 + y1) / 2, c, w, y1 - y0, pi / 2, 'glass', two=True)
def ceilinglamp(g, H, kind='dome', name=None): 
    if kind == 'dome': g.cyl(0, H - .03, H, 0, .15, n=10, mat='metal', tint='#a89868'); g.lathe([(.001, H - .13), (.09, H - .11), (.14, H - .03)], 10, 'lamp_glow', None)
    elif kind == 'bulb': g.cyl(0, H - .22, H, 0, .006, n=4, mat=DK, cap=''); g.sph(0, H - .28, 0, .05, 'lamp_glow', None, 8, 5)
    elif kind == 'tube': g.box(-.62, H - .07, -.14, .62, H, .14, 'plain', '#a8a89c'); g.box(-.58, H - .085, -.08, .58, H - .07, .08, 'lamp_glow', '#e8f0e0')
def radio(g, y): g.bevel(-.17, y, -.06, .17, y + .17, .06, .02, 'panel'); g.quad((-.155, y + .02, .061), (.155, y + .02, .061), (.155, y + .155, .061), (-.155, y + .155, .061), 'dial', fit=True, sub=9)
def phone(g, y): g.hull4([(-.11, y, .10), (.11, y, .10), (.11, y, -.10), (-.11, y, -.10)], [(-.09, y + .05, .08), (.09, y + .05, .08), (.09, y + .10, -.08), (-.09, y + .10, -.08)], DK); g.quad((-.05, y + .058, .055), (.05, y + .058, .055), (.05, y + .085, -.03), (-.05, y + .085, -.03), 'keys', fit=True, sub=9); g.tube([(-.13, y + .11, -.055), (-.10, y + .14, -.055), (.10, y + .14, -.055), (.13, y + .11, -.055)], [.026, .02, .02, .026], 6, DK)
def box_(g, w, h, d, tint='#8a6a44', open_=False): g.box(-w / 2, 0, -d / 2, w / 2, h, d / 2, 'cloth', tint); g.box(-w / 2 - .001, h * .999, -.03, w / 2 + .001, h + .002, .03, 'plain', '#a08a5c')
def bin_(g): g.lathe([(.22, 0), (.26, .62), (.28, .64), (.28, .67)], 10, 'metal', '#7a7c74'); g.lathe([(.29, .67), (.27, .72), (.10, .78), (.001, .79)], 10, 'metal', '#8a8c84'); g.tube([(-.06, .78, 0), (0, .84, 0), (.06, .78, 0)], .012, 4, 'metal', caps=False)
def mailbox(g, num=None): g.box(-.045, 0, -.045, .045, 1.02, .045, 'wood_grey'); g.box(-.05, .98, -.16, .05, 1.02, .22, 'wood_grey'); n = 6; r = .10; L = .24; pr = [(-r, 1.02), (-r, 1.14)] + [(-cos(pi * i / n) * r, 1.14 + sin(pi * i / n) * r) for i in range(1, n)] + [(r, 1.14), (r, 1.02)]; [g.quad((a[0], a[1], -L), (a[0], a[1], L), (b[0], b[1], L), (b[0], b[1], -L), 'metal', '#8a8c94') for a, b in zip(pr[:-1], pr[1:])]; [g.poly([(p[0], p[1], s * L) for p in (pr if s < 0 else pr[::-1])], [(p[0] / .24, p[1] / .24) for p in (pr if s < 0 else pr[::-1])], 'metal', '#74767e') for s in (-1, 1)]; g.box(.10, 1.10, -.05, .115, 1.30, -.02, 'plain', '#a02820')
def streetlamp(g, h=5.2, name=None, arm=1.0, wood=False):
    # thick enough that no part is ever thinner than a pixel: a thin arm vanishes far away and leaves the lamp hanging in the air
    g.cyl(0, 0, .6, 0, .15, .12, 8, 'metal', '#4a4c44'); g.cyl(0, .6, h + .02, 0, .095, .08, 7, 'metal', '#4a4c44', cap='u'); g.tube([(0, h - .12, 0), (0, h + .10, arm * .30), (0, h + .13, arm + .05)], [.075, .07, .06], 6, 'metal', '#4a4c44'); g.tube([(0, h - .75, 0), (0, h + .06, arm * .55)], .04, 5, 'metal', '#4a4c44'); g.hull4([(-.11, h + .02, arm + .28), (.11, h + .02, arm + .28), (.11, h + .02, arm - .12), (-.11, h + .02, arm - .12)], [(-.07, h + .16, arm + .20), (.07, h + .16, arm + .20), (.07, h + .16, arm - .06), (-.07, h + .16, arm - .06)], 'metal', '#5a5c54'); g.box(-.09, h - .03, arm - .10, .09, h + .02, arm + .26, 'lamp_glow', '#ffd890'); g.solid(-.12, -.12, .12, .12, 0, 3)
def pole(g, h=8.2): g.cyl(0, 0, h, 0, .15, .11, 8, 'bark', '#a09080'); g.box(-1.1, h - .75, -.07, 1.1, h - .61, .07, 'wood_grey'); [g.tube([(q * .62, h - .70, .08), (0, h - 1.25, .13)], .025, 4, 'metal', '#5a5c54', caps=False) for q in (-1, 1)]; [g.cyl(x, h - .63, h - .50, 0, .035, n=6, mat='plain', tint='#5a6a60') for x in (-1, -.5, .5, 1)]; g.solid(-.16, -.16, .16, .16, 0, 3)
def wires(g, pts, h=8.2, axis='z', sag=.7, sub=5):
    """four lines from pole to pole, resting on the insulators"""
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        for o in (-1, -.5, .5, 1): g.tube([(ax + (bx - ax) * t + (o if axis == 'z' else 0), h - .49 - sag * (1 - (2 * t - 1) ** 2), az + (bz - az) * t + (o if axis == 'x' else 0)) for t in [i / (sub - 1) for i in range(sub)]], .016, 3, 'dark_plastic', caps=False)
def busstop(g, bench=True):
    g.cyl(.0, 0, 2.7, 0, .035, n=6, mat='metal', tint='#8a8a7c'); g.box(-.30, 1.95, -.02, .30, 2.72, .02, 'metal', '#3a3a30'); g.pic(0, 2.335, .024, .58, .75, 0, 'sign_busstop'); g.pic(0, 2.335, -.024, .58, .75, pi, 'sign_busstop'); g.solid(-.06, -.06, .06, .06, 0, 2)
    if bench:
        with g.at(1.5, 0, 0): benchseat(g, 1.6)
def benchseat(g, w=1.5, tint='#8a7a5c'):
    for i in range(3): g.box(-w / 2, .43, -.18 + i * .14, w / 2, .465, -.07 + i * .14, 'wood_grey', tint)
    for i in range(2): g.box(-w / 2, .60 + i * .17, -.25, w / 2, .72 + i * .17, -.215, 'wood_grey', tint)
    for s in (-1, 1): x = s * (w / 2 - .18); g.box(x - .03, 0, -.20, x + .03, .43, -.14, 'metal', '#3a3c38'); g.box(x - .03, 0, .16, x + .03, .43, .22, 'metal', '#3a3c38'); g.box(x - .03, .38, -.20, x + .03, .43, .22, 'metal', '#3a3c38'); g.box(x - .03, .43, -.215, x + .03, .92, -.17, 'metal', '#3a3c38')
    g.solid(-w / 2, -.24, w / 2, .24, 0, .8)
def tree(g, h=7, kind='foliage_orange', seed=0, bare=False, r=.22):
    R = __import__('numpy').random.default_rng(seed + 5); lean = (R.random(2) - .5) * .5; pts = [(0, -.1, 0), (lean[0] * .3, h * .22, lean[1] * .3), (lean[0], h * .5, lean[1]), (lean[0] * 1.6, h * .78, lean[1] * 1.6)]; g.tube(pts, [r * 1.35, r * .9, r * .62, r * .2], 7, 'bark'); 
    for i in range(4): a = i * 1.57 + R.random(); g.tube([(cos(a) * r * .8, .22, sin(a) * r * .8), (cos(a) * r * 2.1, -.05, sin(a) * r * 2.1)], [r * .55, r * .2], 4, 'bark', caps=False)
    br = []
    for i in range(6): a = i * 1.05 + R.random() * .6; y = h * (.38 + .07 * i); L = h * (.30 - .025 * i) * (.8 + R.random() * .4); p0 = (lean[0] * y / h * 1.8, y, lean[1] * y / h * 1.8); p1 = (p0[0] + cos(a) * L * .6, y + L * .42, p0[2] + sin(a) * L * .6); p2 = (p0[0] + cos(a) * L, y + L * .85, p0[2] + sin(a) * L); g.tube([p0, p1, p2], [r * .34, r * .2, r * .06], 4, 'bark', caps=False); br.append(p2)
    if bare: [g.cards(p[0], p[1] - h * .10, p[2], h * .34, h * .34, 'branches', 2, ry=R.random() * 3) for p in br]; g.cards(lean[0] * 1.6, h * .62, lean[1] * 1.6, h * .5, h * .5, 'branches', 2)
    else:
        for i, p in enumerate(br + [(lean[0] * 1.6, h * .84, lean[1] * 1.6), (lean[0], h * .68, lean[1])]): s = h * (.40 + R.random() * .12); g.cards(p[0], p[1] - s / 2, p[2], s, s * .85, kind, 2, tint=(.82 + R.random() * .3,) * 3, ry=R.random() * 3); _canopy(g, p, s, kind, R)
    g.solid(-r * 1.2, -r * 1.2, r * 1.2, r * 1.2, 0, 3)
def _canopy(g, p, s, kind, R):
    with g.at(p[0], p[1], p[2], R.random() * 3, pi / 2 - .3): g.pic(0, 0, 0, s * .95, s * .95, 0, kind, (.75,) * 3, two=True)
def pinetree(g, h=9, seed=0): 
    g.tube([(0, -.1, 0), (0, h * .5, 0), (0, h * .97, 0)], [.20, .12, .02], 6, 'bark'); n = 3
    for i in range(n): g.pic(0, h * .56, 0, h * .50, h * .92, pi * i / n + seed, 'pine', two=True)
    g.solid(-.22, -.22, .22, .22, 0, 3)
def bush(g, w, h, d, tint=None): g.hull4([(-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, -d / 2)], [(-w / 2 + .05, h * .75, d / 2 - .03), (w / 2 - .05, h * .8, d / 2 - .03), (w / 2 - .05, h * .78, -d / 2 + .03), (-w / 2 + .05, h * .72, -d / 2 + .03)], 'hedge', tint, cap=False); g.hull4([(-w / 2 + .05, h * .75, d / 2 - .03), (w / 2 - .05, h * .8, d / 2 - .03), (w / 2 - .05, h * .78, -d / 2 + .03), (-w / 2 + .05, h * .72, -d / 2 + .03)], [(-w / 2 + .18, h, d / 4), (w / 2 - .18, h * .97, d / 4), (w / 2 - .18, h, -d / 4), (-w / 2 + .18, h * .98, -d / 4)], 'hedge', tint); g.solid(-w / 2, -d / 2, w / 2, d / 2, 0, h)
def picket(g, x0, z0, x1, z1, h=.95, tint='#b8b4a4', gapw=None, solid=True):
    L = math.hypot(x1 - x0, z1 - z0); 
    with g.at(x0, 0, z0, math.atan2(-(z1 - z0), x1 - x0)):
        n = int(L / .16)
        for i in range(n + 1): x = i * L / n; w = .04; g.box(x - w, .06, -.012, x + w, h - .10, .012, WH, tint, skip='ud'); g.poly([(x - w, h - .10, .012), (x + w, h - .10, .012), (x, h, .012)], [(0, 0), (.07, 0), (.03, .1)], WH, tint); g.poly([(x + w, h - .10, -.012), (x - w, h - .10, -.012), (x, h, -.012)], [(0, 0), (.07, 0), (.03, .1)], WH, tint)
        for y in (.24, .62): g.box(0, y, -.04, L, y + .06, -.012, WH, tint)
        for i in range(int(L / 2.2) + 1): x = min(L, i * 2.2); g.box(x - .05, 0, -.10, x + .05, h + .02, -.02, WH, tint)
        if solid: g.solid(0, -.1, L, .05, 0, 1.6)
def chainlink(g, x0, z0, x1, z1, h=1.7, solid=True):
    L = math.hypot(x1 - x0, z1 - z0)
    with g.at(x0, 0, z0, math.atan2(-(z1 - z0), x1 - x0)):
        g.quad((0, 0, 0), (L, 0, 0), (L, h, 0), (0, h, 0), 'chainlink', sub=2); g.quad((L, 0, 0), (0, 0, 0), (0, h, 0), (L, h, 0), 'chainlink', sub=2); g.tube([(0, h, 0), (L, h, 0)], .02, 4, 'metal'); n = max(1, int(L / 2.6))
        for i in range(n + 1): g.cyl(L * i / n, 0, h + .05, 0, .03, n=5, mat='metal')
        if solid: g.solid(0, -.05, L, .05, 0, 2)
def car(g, tint='#5a6a6a', solid=True, wreck=False):
    """an 80s sedan, 4.6 m long, nose toward +z"""
    w = .88; L = 2.30
    prof = [(-L, .46), (-L + .03, .80), (-L + .95, .90), (.62, .90), (L - .10, .78), (L, .52)]
    for s in (-1, 1):
        x = s * w; seg = [(-L, -L + .42), (-L + 1.10, .95), (1.62, L)]; 
        def side(z0, z1, y0, y1a, y1b): q = [(x, y0, z0), (x, y0, z1), (x, y1b, z1), (x, y1a, z0)]; q = q if s < 0 else [q[1], q[0], q[3], q[2]]; g.quad(*q, 'plain', tint)
        top = lambda z: __import__('numpy').interp(z, [p[0] for p in prof], [p[1] for p in prof])
        zs = [-L, -L + .42, -L + 1.10, -.35, .95, 1.62, L]
        for z0, z1 in zip(zs[:-1], zs[1:]): arch = (z0, z1) in ((-L + .42, -L + 1.10), (.95, 1.62)); side(z0, z1, .62 if arch else .24, top(z0), top(z1))
        for zc in (-L + .76, 1.285):
            with g.at(s * (w - .10), .31, zc, 0, 0, pi / 2): g.cyl(0, -.10, .10, 0, .31, n=12, mat=DK, tint='#a0a0a0'); g.cyl(0, .10 * -s - .012, .10 * -s + .012, 0, .17, n=8, mat='metal')
        g.box(min(x, x + s * .015), .50, -L + .1, max(x, x + s * .015), .54, L - .15, 'metal', '#a0a09a')
        g.box(min(x, x + s * .02), .66, -.62, max(x, x + s * .02), .69, -.48, 'metal'); g.box(min(x, x + s * .02), .66, .38, max(x, x + s * .02), .69, .52, 'metal'); g.box(min(x + s * .02, x + s * .16), .92, .62, max(x + s * .02, x + s * .16), 1.02, .72, 'plain', tint)
    g.quad((-w, .90, .62), (w, .90, .62), (w, .90, -L + .95), (-w, .90, -L + .95), 'plain', tint) ; g.quad((-w, .78, L - .10), (w, .78, L - .10), (w, .90, .62), (-w, .90, .62), 'plain', tint); g.quad((-w, .90, -L + .95), (w, .90, -L + .95), (w, .80, -L + .03), (-w, .80, -L + .03), 'plain', tint)
    g.quad((-w, .24, L), (w, .24, L), (w, .52, L), (-w, .52, L), 'plain', tint); g.quad((-w, .52, L), (w, .52, L), (w, .78, L - .10), (-w, .78, L - .10), 'grille', fit=True, sub=.9); g.quad((w, .24, -L), (-w, .24, -L), (-w, .46, -L), (w, .46, -L), 'plain', tint); g.quad((w, .46, -L), (-w, .46, -L), (-w, .80, -L + .03), (w, .80, -L + .03), 'plain', tint)
    for s in (-1, 1): x = s * .66; g.box(x - .13, .56, L - .06, x + .13, .72, L + .005, 'lamp_off'); g.box(x - .16, .54, -L - .012, x + .16, .72, -L + .03, 'plain', '#8a1c14')
    g.box(-w - .02, .30, L - .02, w + .02, .44, L + .09, 'metal', '#b0b0a8'); g.box(-w - .02, .30, -L - .09, w + .02, .44, -L + .02, 'metal', '#b0b0a8'); g.pic(0, .52, -L - .02, .32, .15, pi, 'plain', '#c8c090')
    lo = [(-w + .03, .90, .72), (w - .03, .90, .72), (w - .03, .90, -1.62), (-w + .03, .90, -1.62)]; hi = [(-w + .20, 1.36, .02), (w - .20, 1.36, .02), (w - .20, 1.36, -1.12), (-w + .20, 1.36, -1.12)]; g.hull4(lo, hi, 'carglass', cap=False); g.hull4([(a[0] * 1.02, a[1], a[2]) for a in hi], [(a[0] * .92, a[1] + .06, a[2] * .96) for a in hi], 'plain', tint)
    for i in range(4): a, b = lo[i], hi[i]; g.tube([a, b], .03, 4, 'plain', tint, caps=False)
    for s in (-1, 1): g.tube([(s * (w - .03), .90, -.42), (s * (w - .19), 1.37, -.50)], .028, 4, 'plain', tint, caps=False)
    if solid: g.solid(-w, -L, w, L, 0, 1.4)
def cartedge(g): pass
