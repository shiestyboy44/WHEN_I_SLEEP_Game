"""Paints every world texture. blender --background --python ArtSource/textures.py"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import numpy as np
from px import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'Assets/_Game/Art/Textures')
S = 128; done = {}
def T(name, n=24, alpha=False, w=S, h=None, col='#808080', seed=None, q=True):
    def deco(f):
        p = Pic(w, h or w, col, seed or (abs(hash_(name)) % 9973 + 1)); r = f(p); p = r if isinstance(r, Pic) else p; p.save(OUT, name, n, alpha, q); done[name] = p.a.copy(); return f
    return deco
def hash_(s): h = 7
def hash_(s):
    h = 7
    for c in s: h = (h * 31 + ord(c)) & 0x7fffffff
    return h

# ---------- wood ----------
def planks(p, n, base, var=.12, gap='#1a120c', horiz=False, joint=True, grain=.22):
    w = p.w; b = hexc(base); r = p.r; pw = w / n
    for i in range(n):
        x0, x1 = int(i * pw), int((i + 1) * pw); c = b * (1 + (r.random() - .5) * 2 * var) * (1 + (r.random(3) - .5) * .05)
        nn = noise(x1 - x0, p.h, 3, 2, r.integers(1e6), 3); g = noise(x1 - x0, p.h, (x1 - x0) // 2, 3, r.integers(1e6), 2)
        p.a[:, x0:x1, :3] = c * (1 + (nn[..., None] - .5) * .25 + (g[..., None] - .5) * 2 * grain); p.rect(x0, 0, x0 + 1, p.h, gap, .8)
        if joint: y = int(r.random() * p.h); p.rect(x0, y, x1, y + 1, gap, .7)
    if horiz: p.a = p.a.transpose(1, 0, 2).copy()
    return p
T('floor_wood')(lambda p: planks(p, 10, '#6e4a2c', .18))
T('floor_wood_dark')(lambda p: planks(p, 10, '#3e281a', .2))
T('wood')(lambda p: planks(p, 3, '#8a6038', .06, '#4a3018', joint=False, grain=.28))
T('wood_dark')(lambda p: planks(p, 3, '#47301e', .06, '#20140c', joint=False, grain=.32))
T('wood_red')(lambda p: planks(p, 3, '#5a2c1a', .06, '#2a120a', joint=False, grain=.3))
T('wood_grey')(lambda p: planks(p, 7, '#7a7468', .16, '#2c2822').stain('#4a463c', .5))
T('wood_white')(lambda p: planks(p, 2, '#c9c4b4', .03, '#8c8778', joint=False, grain=.08).stain('#8a8064', .25))
T('panel')(lambda p: planks(p, 8, '#5c3c24', .1, '#22140a', joint=False, grain=.25))
T('barn')(lambda p: planks(p, 8, '#6a3026', .2, '#1c0e0a').stain('#6e665a', .7, 5, .5).streak(.12))

# ---------- walls ----------
def paper(p, base, motif, col, col2=None, step=32, k=.55):
    r = p.r; p.a[..., :3] = hexc(base); n = p.w // step
    for j in range(n):
        for i in range(n):
            motif(p, i * step + step / 2 + (step / 2 if j % 2 else 0) - (0 if j % 2 == 0 else p.w * ((i * step + step) >= p.w)), j * step + step / 2, col, col2, k)
    return p.streak(.07).vstreak(.05).blotch(.08).stain('#5a4a2c', .22, 3, .6).grain(.03)
def flower(p, x, y, c, c2, k):
    for a in range(5): p.ell(x + np.cos(a * 1.257) * 4, y + np.sin(a * 1.257) * 4, 2.6, 2.6, c, k)
    p.ell(x, y, 2, 2, c2 or c, k); p.line(x, y + 5, x + 3, y + 12, '#6a7a4a', 1.4, k); p.ell(x + 5, y + 9, 3, 1.5, '#6a7a4a', k)
def damask(p, x, y, c, c2, k):
    p.ell(x, y, 7, 11, c, k); p.ell(x, y, 4, 8, c2, k); p.ell(x, y, 2, 4, c, k); p.ell(x - 9, y + 3, 3, 5, c, k * .8); p.ell(x + 9, y + 3, 3, 5, c, k * .8)
def star(p, x, y, c, c2, k):
    for a in range(5): p.line(x, y, x + np.cos(a * 1.257 - 1.57) * 6, y + np.sin(a * 1.257 - 1.57) * 6, c, 2.2, k)
    p.ell(x + 12, y + 10, 1.4, 1.4, c2 or c, k)
T('wp_kitchen')(lambda p: paper(p, '#c9b987', flower, '#b0683c', '#d8a848'))
T('wp_hall')(lambda p: paper(p, '#6f7a5c', damask, '#5a6548', '#6a7455', k=.8))
T('wp_sarah')(lambda p: paper(p, '#c08a8a', star, '#dcb8a4', '#e8d0b0'))
T('wp_parents')(lambda p: paper(p, '#a89478', damask, '#96805f', '#a08b6c', k=.7))
@T('wp_living')
def _(p):
    p.a[..., :3] = hexc('#8c7448')
    for x in range(0, 128, 16): p.rect(x, 0, x + 6, 128, '#7a6038', .8); p.rect(x + 9, 0, x + 10, 128, '#a08a58', .7)
    p.streak(.08).blotch(.1).stain('#4a3820', .3).grain(.03)
@T('wp_ray')
def _(p): p.a[..., :3] = hexc('#5c6a6a'); p.vstreak(.08).streak(.09).blotch(.14).stain('#3a4242', .4).stain('#7c7a5a', .2, 3, .6, 4).grain(.04)
@T('plaster')
def _(p): p.a[..., :3] = hexc('#b8b0a0'); p.streak(.06).blotch(.12).stain('#7c7460', .35).grain(.035)
@T('paint')
def _(p): p.a[..., :3] = hexc('#c4c4bc'); p.streak(.05).blotch(.07).grain(.025)
@T('ceiling')
def _(p): p.a[..., :3] = hexc('#a8a294'); p.grain(.09).blotch(.08).stain('#6a5a3c', .4, 2, .62)
@T('ceiling_tile')
def _(p):
    p.a[..., :3] = hexc('#a4a498'); p.grain(.05); d = p.r.random((128, 128)) > .95; p.mask(d, '#6a6a60', .8)
    for k in (0, 64): p.rect(k, 0, k + 2, 128, '#5c5c54'); p.rect(0, k, 128, k + 2, '#5c5c54')
    p.stain('#7a6430', .5, 3, .64)
def tiles(p, n, a, b=None, grout='#4a4a44', check=False, t=1):
    s = p.w // n
    for j in range(n):
        for i in range(n):
            c = hexc(b if check and (i + j) % 2 else a) * (1 + (p.r.random() - .5) * .14); p.rect(i * s, j * s, i * s + s, j * s + s, c)
            p.rect(i * s + t, j * s + t, i * s + s, j * s + t + 1, c * 1.12)
    for k in range(0, p.w, s): p.rect(k, 0, k + t, p.h, grout); p.rect(0, k, p.w, k + t, grout)
    return p.streak(.07).blotch(.12).grain(.03)
T('tile_bath')(lambda p: tiles(p, 8, '#9db0a4').stain('#5a5a3c', .3))
T('lino')(lambda p: tiles(p, 4, '#a89c78', '#6c3c2c', '#3c3024', True).stain('#3a3020', .35))
T('lino_green')(lambda p: tiles(p, 4, '#7c8a78', '#6a7866', '#48503f', True).stain('#30342a', .4))
T('floor_tile_red')(lambda p: tiles(p, 8, '#6a2c24', None, '#2a1410'))
def carpet(p, c, k=.16): p.a[..., :3] = hexc(c); return p.grain(k).blotch(.12, 6).streak(.06).stain('#1c1812', .3, 4, .6)
T('carpet_brown')(lambda p: carpet(p, '#5a4430')); T('carpet_blue')(lambda p: carpet(p, '#3c4654')); T('carpet_pink')(lambda p: carpet(p, '#8a5a5a')); T('carpet_red')(lambda p: carpet(p, '#5a1a18'))
T('carpet_grey')(lambda p: carpet(p, '#54554e'))
@T('concrete')
def _(p): p.a[..., :3] = hexc('#77756c'); p.grain(.09).blotch(.16).stain('#3c3a32', .5); p.line(20, 0, 34, 50, '#3a3830', 1, .6).line(34, 50, 28, 90, '#3a3830', 1, .6)
@T('cinder')
def _(p):
    p.a[..., :3] = hexc('#7c7c74'); p.grain(.09).blotch(.1)
    for j in range(8):
        p.rect(0, j * 16, 128, j * 16 + 1, '#4a4a44'); p.rect(0, j * 16 + 1, 128, j * 16 + 2, '#94948a', .5)
        for i in range(5): x = i * 32 + (16 if j % 2 else 0); p.rect(x, j * 16, x + 1, j * 16 + 16, '#4a4a44')
    p.stain('#3c3c30', .4)
def brick(p, c1, c2, mortar, bw=16, bh=8):
    p.a[..., :3] = hexc(mortar)
    for j in range(p.h // bh):
        for i in range(-1, p.w // bw + 1):
            x = i * bw + (bw // 2 if j % 2 else 0); c = hexc(c1) + (hexc(c2) - hexc(c1)) * p.r.random(); c = c * (1 + (p.r.random() - .5) * .3)
            for q in (0, p.w): p.rect(x + 1 + q - (p.w if x < 0 and q else 0), j * bh + 1, x + bw + q - (p.w if x < 0 and q else 0), (j + 1) * bh, c) if 0 <= x + q < p.w or x < 0 else None
            p.rect(x + 1, j * bh + 1, x + bw, j * bh + 2, c * 1.18)
    return p.grain(.08).streak(.08).blotch(.15).stain('#2a1c16', .35)
T('brick')(lambda p: brick(p, '#6e3424', '#8a4a32', '#4c4238')); T('brick_dark')(lambda p: brick(p, '#3c241c', '#55342a', '#2a2420')); T('brick_tan')(lambda p: brick(p, '#8a7650', '#a08c64', '#5a5040'))
@T('siding')
def _(p):
    p.a[..., :3] = hexc('#c6c2b4')
    for j in range(8): p.rect(0, j * 16, 128, j * 16 + 2, '#66645a').rect(0, j * 16 + 2, 128, j * 16 + 3, '#8c897c').rect(0, j * 16 + 14, 128, j * 16 + 16, '#d8d4c6')
    p.streak(.1, 3, 32).blotch(.1).vstreak(.05).stain('#5c5a48', .35, 4, .56).grain(.03)
@T('shingle')
def _(p):
    p.a[..., :3] = hexc('#3a3634')
    for j in range(16):
        for i in range(-1, 9):
            x = i * 16 + (8 if j % 2 else 0); c = hexc('#4c4844') * (1 + (p.r.random() - .5) * .5); p.rect(x + 1, j * 8 + 1, x + 16, j * 8 + 8, c)
        p.rect(0, j * 8, 128, j * 8 + 1, '#1a1816')
    p.grain(.12).blotch(.15).stain('#2c3422', .4)
@T('foundation')
def _(p):
    p.a[..., :3] = hexc('#4a4740')
    for i in range(70):
        x, y = p.r.random(2) * 128; c = hexc('#6c675c') * (.7 + p.r.random() * .5); rx, ry = 6 + p.r.random() * 6, 4 + p.r.random() * 4
        for dx in (-128, 0, 128):
            for dy in (-128, 0, 128): p.ell(x + dx, y + dy, rx, ry, c)
    p.grain(.1).blotch(.15)

# ---------- ground ----------
@T('asphalt')
def _(p): p.a[..., :3] = hexc('#34342f'); p.grain(.22).blotch(.16).stain('#1c1c18', .5); p.line(0, 30, 50, 44, '#161613', 1.2, .8).line(50, 44, 90, 38, '#161613', 1, .8).line(90, 38, 128, 30, '#161613', 1, .8)
@T('sidewalk')
def _(p): p.a[..., :3] = hexc('#7e7b70'); p.grain(.1).blotch(.14).rect(0, 0, 128, 2, '#45433b').rect(0, 0, 2, 128, '#45433b').rect(0, 64, 128, 66, '#45433b').rect(0, 2, 128, 3, '#96927f', .6).stain('#48453a', .45); p.line(80, 66, 100, 128, '#4a473e', 1, .8)
@T('grass', 28)
def _(p):
    p.a[..., :3] = hexc('#3d4526'); p.blotch(.25, 5).grain(.12); r = p.r
    for i in range(900):
        x, y = r.integers(0, 128, 2); L = r.integers(2, 6); c = [hexc('#59603a'), hexc('#2c331c'), hexc('#6c6a3e'), hexc('#454c2a')][r.integers(4)]
        for k in range(L): p.a[(y - k) % 128, (x + (k // 3) * r.integers(-1, 2)) % 128, :3] = c
    p.stain('#4a3c22', .4, 5, .6)
@T('grass_leaves', 32)
def _(p):
    p.a[...] = done['grass']; r = p.r
    for i in range(130):
        x, y = r.integers(0, 128, 2); c = ['#8a4a1c', '#a4662a', '#6a3014', '#8c7030', '#5a2c18'][r.integers(5)]
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2))[:r.integers(3, 7)]: p.a[(y + dy) % 128, (x + dx) % 128, :3] = hexc(c) * (.8 + r.random() * .4)
@T('forest', 32)
def _(p):
    p.a[..., :3] = hexc('#3a2c1a'); p.blotch(.3, 5).grain(.16); r = p.r
    for i in range(420):
        x, y = r.integers(0, 128, 2); c = ['#6a3c1a', '#7c5426', '#4c2812', '#5e4c24', '#38401e'][r.integers(5)]
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2))[:r.integers(3, 7)]: p.a[(y + dy) % 128, (x + dx) % 128, :3] = hexc(c) * (.7 + r.random() * .5)
@T('dirt')
def _(p): p.a[..., :3] = hexc('#5c4830'); p.grain(.14).blotch(.2, 6).stain('#3a2c1c', .5); [p.ell(*p.r.integers(0, 128, 2), 1.6, 1.2, '#857258') for _ in range(40)]
@T('dirt_path')
def _(p): p.a[..., :3] = hexc('#6e5a3c'); p.grain(.12).blotch(.16, 6); [p.ell(*p.r.integers(0, 128, 2), 1.8, 1.3, '#94825e') for _ in range(50)]; p.stain('#463824', .4)
@T('gravel')
def _(p): p.a[..., :3] = hexc('#5c5850'); [p.ell(*p.r.integers(0, 128, 2), 2 + p.r.random() * 2, 1.6 + p.r.random(), hexc('#85807a') * (.5 + p.r.random() * .6)) for _ in range(420)]; p.grain(.06)
@T('leafpile', 28)
def _(p):
    p.a[..., :3] = hexc('#4a2810'); r = p.r
    for i in range(520):
        x, y = r.integers(0, 128, 2); c = hexc(['#a4581c', '#bc7a2c', '#7c3a14', '#9c7c34', '#6a2c14', '#c08c3c'][r.integers(6)]) * (.65 + r.random() * .5)
        for dx in (-128, 0, 128):
            for dy in (-128, 0, 128):
                if -8 < x + dx < 136 and -8 < y + dy < 136: p.ell(x + dx, y + dy, 2 + r.random() * 3.5, 1.5 + r.random() * 2, c)
@T('water')
def _(p): p.a[..., :3] = hexc('#1c2624'); p.streak(.3, 4, 12).streak(.15)

# ---------- cloth and furniture ----------
def plaid(p, a, b, c, s=32):
    p.a[..., :3] = hexc(a)
    for k in range(0, p.w, s): p.rect(k, 0, k + s * .4, p.h, b, .55); p.rect(0, k, p.w, k + s * .4, b, .55); p.rect(k + s * .7, 0, k + s * .78, p.h, c, .6); p.rect(0, k + s * .7, p.w, k + s * .78, c, .6)
    return p.streak(.1).grain(.07).blotch(.08)
T('cloth')(lambda p: p.grain(.07).streak(.08, 4, 64).vstreak(.05).blotch(.08)) if False else None
@T('cloth')
def _(p): p.a[..., :3] = .74; p.grain(.07).streak(.08, 4, 64).vstreak(.06, 4, 64).blotch(.1)
T('couch')(lambda p: plaid(p, '#6a4a2c', '#4a2f1a', '#a07a40'))
T('blanket')(lambda p: plaid(p, '#4a5a4c', '#2c3a34', '#8a7a4a'))
@T('quilt', 32)
def _(p):
    cs = ['#a0605c', '#c0a070', '#7a8a78', '#8a5a6a', '#b88860', '#5e6e80']
    for j in range(4):
        for i in range(4):
            c = hexc(cs[p.r.integers(6)]); c2 = hexc(cs[p.r.integers(6)]); x, y = i * 32, j * 32; p.rect(x, y, x + 32, y + 32, c); p.mask((abs(p.X - x - 16) + abs(p.Y - y - 16) < 12) & (p.X >= x) & (p.X < x + 32), c2); p.rect(x, y, x + 32, y + 1, '#3a2c28', .6).rect(x, y, x + 1, y + 32, '#3a2c28', .6)
    p.streak(.08).grain(.05)
@T('curtain')
def _(p): p.a[..., :3] = .72; p.mul(.78 + .3 * (np.sin(p.X / 128 * np.pi * 2 * 8) * .5 + .5)).streak(.05).grain(.04)
@T('metal')
def _(p): p.a[..., :3] = hexc('#8a8c88'); p.streak(.1, 2, 64).grain(.04).blotch(.08).stain('#5a4a34', .25, 5, .64)
@T('rust')
def _(p): p.a[..., :3] = hexc('#6a5038'); p.grain(.1).blotch(.25, 5).stain('#7a3a1c', .8, 5, .45).stain('#2c1c14', .6, 7, .6, 3)
@T('plain', w=64)
def _(p): p.a[..., :3] = .86; p.grain(.035).streak(.05).blotch(.05)
@T('dark_plastic', w=64)
def _(p): p.a[..., :3] = hexc('#2a2826'); p.grain(.08).streak(.08)
@T('counter')
def _(p): p.a[..., :3] = hexc('#a89a78'); p.grain(.14).blotch(.06).stain('#6a5c40', .3)
@T('pegboard', w=64)
def _(p):
    p.a[..., :3] = hexc('#7a5a38'); p.streak(.08)
    for y in range(4, 64, 8):
        for x in range(4, 64, 8): p.rect(x, y, x + 2, y + 2, '#22160c')
@T('corrugated')
def _(p): p.a[..., :3] = hexc('#74766f'); p.mul(.72 + .4 * (np.sin(p.X / 128 * np.pi * 2 * 12) * .5 + .5)).stain('#6a3c20', .6, 5, .5).streak(.05).grain(.05)
@T('garage_door')
def _(p):
    p.a[..., :3] = hexc('#b4b0a2')
    for j in range(4):
        p.rect(0, j * 32, 128, j * 32 + 2, '#55534a')
        for i in range(4): p.rect(i * 32 + 4, j * 32 + 7, i * 32 + 28, j * 32 + 27, '#8c897c').rect(i * 32 + 6, j * 32 + 9, i * 32 + 28, j * 32 + 27, '#bcb8aa')
    p.streak(.08).stain('#5c5644', .4).grain(.03)
@T('awning', w=64)
def _(p):
    p.a[..., :3] = hexc('#b8b09a')
    for x in range(0, 64, 16): p.rect(x, 0, x + 8, 64, '#2c5438')
    p.streak(.08).grain(.05).stain('#3c3a28', .35)
@T('books', w=128, h=64, n=32)
def _(p):
    p.a[..., :3] = hexc('#120c08'); x = 0
    while x < 126:
        w = p.r.integers(4, 9); h = p.r.integers(44, 62); c = hexc(['#6a2a24', '#2c3c54', '#3c5038', '#84744a', '#4a3a54', '#744a2a', '#8c8470', '#2a2a2a'][p.r.integers(8)]) * (.8 + p.r.random() * .4); p.rect(x, 64 - h, x + w - 1, 64, c); p.rect(x + 1, 64 - h + 6, x + w - 2, 64 - h + 8, c * 1.6); p.rect(x + w - 2, 64 - h, x + w - 1, 64, c * .6); x += w
@T('filmboxes', w=128, h=64, n=24)
def _(p):
    p.a[..., :3] = hexc('#16120e')
    for j in range(2):
        for i in range(8):
            c = ['#d8a81c', '#c84a20', '#3c7a4a', '#d8d0b8'][p.r.integers(4)]; x, y = i * 16 + 1, j * 32 + 8; p.rect(x, y, x + 14, y + 24, c).rect(x, y + 8, x + 14, y + 13, '#1a1a1a' if c != '#3c7a4a' else '#e8e0c0').rect(x + 2, y + 16, x + 11, y + 20, '#a82418')
    p.streak(.06).grain(.05)
@T('groceries', w=128, h=64, n=32)
def _(p):
    p.a[..., :3] = hexc('#14100c'); x = 1
    while x < 122:
        w = p.r.integers(8, 16); h = p.r.integers(26, 56); c = hexc(['#b83a24', '#d8b440', '#3a6a9a', '#e0d8c0', '#4a8a4a', '#c8702c', '#7a3a6a'][p.r.integers(7)]); c2 = hexc(['#e8e0c8', '#2a2a2a', '#d8b440', '#a82a20'][p.r.integers(4)])
        p.rect(x, 64 - h, x + w, 64, c); p.rect(x + 1, 64 - h * .7, x + w - 1, 64 - h * .42, c2); p.rect(x + w - 1, 64 - h, x + w, 64, c * .5); x += w + 1
    p.streak(.05).grain(.05)

# ---------- plants (cut-out) ----------
def leafcard(p, cols, n, rad=58, lo=2, hi=5, shape=None):
    r = p.r; c = p.w / 2; p.a[..., 3] = 0; p.a[..., :3] = hexc(cols[0]) * .5
    for i in range(n):
        a = r.random() * 6.283; d = np.sqrt(r.random()) * rad; x, y = c + np.cos(a) * d, c + np.sin(a) * d * .92; s = lo + r.random() * (hi - lo); col = hexc(cols[r.integers(len(cols))]) * (.55 + .6 * (1 - y / p.h) + r.random() * .15)
        m = ((p.X + .5 - x) / s) ** 2 + ((p.Y + .5 - y) / (s * .7)) ** 2 <= 1; p.a[m, :3] = col; p.a[m, 3] = 1
T('foliage_orange', alpha=True)(lambda p: leafcard(p, ['#a4561c', '#c07c2c', '#7c3a14', '#8a6a2c'], 260))
T('foliage_brown', alpha=True)(lambda p: leafcard(p, ['#6a4422', '#7c5a2c', '#4a2e16', '#5a4a24'], 200))
T('foliage_green', alpha=True)(lambda p: leafcard(p, ['#38482a', '#4a5a30', '#2a3820', '#565c34'], 300))
@T('pine', alpha=True)
def _(p):
    p.a[..., 3] = 0; p.a[..., :3] = hexc('#1c281a')
    for i in range(520):
        t = p.r.random(); y = 4 + t * 120; hw = 3 + (t % .25) * 60 + t * 34; x = 64 + (p.r.random() - .5) * 2 * hw; c = hexc(['#2a3a24', '#36482c', '#1e2c1a', '#3c4a2c'][p.r.integers(4)]); p.line(x, y, x + (x - 64) * .12 + 1, y + 5, c, 2); 
    d = np.zeros((128, 128), bool)
    p.a[..., 3] = (np.abs(p.a[..., :3] - hexc('#1c281a')).sum(2) > .01).astype(float)
@T('branches', alpha=True, n=12)
def _(p):
    p.a[..., 3] = 0; p.a[..., :3] = hexc('#2a2018'); m = np.zeros((128, 128)); r = p.r
    def br(x, y, a, L, t):
        if L < 5: return
        x2, y2 = x + np.cos(a) * L, y + np.sin(a) * L; dx, dy = x2 - x, y2 - y; u = np.clip(((p.X + .5 - x) * dx + (p.Y + .5 - y) * dy) / (L * L), 0, 1); m[np.hypot(p.X + .5 - x - u * dx, p.Y + .5 - y - u * dy) < t] = 1
        for k in range(3 if L > 14 else 2): br(x + dx * (.5 + r.random() * .5), y + dy * (.5 + r.random() * .5), a + (r.random() - .5) * 1.7, L * (.55 + r.random() * .2), max(.6, t * .62))
    br(64, 127, -np.pi / 2, 42, 2.6); br(64, 100, -np.pi / 2 - .7, 34, 1.7); br(64, 96, -np.pi / 2 + .7, 34, 1.7); p.a[..., 3] = m; p.grain(.2)
@T('tuft', w=64, alpha=True)
def _(p):
    p.a[..., 3] = 0; p.a[..., :3] = hexc('#4a5230')
    for i in range(34):
        x = 8 + p.r.random() * 48; h = 18 + p.r.random() * 42; lean = (p.r.random() - .5) * 22; c = hexc(['#5c6438', '#464e2a', '#78703e', '#3a4224'][p.r.integers(4)])
        for k in np.linspace(0, 1, 50):
            xx = int(x + lean * k * k); yy = int(63 - h * k)
            if 0 <= xx < 64: p.a[yy, xx, :3] = c * (.6 + .6 * k); p.a[yy, xx, 3] = 1
            if k < .5 and 0 <= xx + 1 < 64: p.a[yy, xx + 1, :3] = c * (.5 + .6 * k); p.a[yy, xx + 1, 3] = 1
@T('cornrow', w=64, h=128, alpha=True)
def _(p):
    p.a[..., 3] = 0; p.a[..., :3] = hexc('#7a6a3a')
    for i in range(5):
        x = 6 + i * 13 + p.r.random() * 4
        for m, c in ((np.abs(p.X - x) < 1.4, '#6a5a30'),): m = m & (p.Y > 14); p.a[m, :3] = hexc(c); p.a[m, 3] = 1
        for j in range(7):
            y = 24 + j * 14 + p.r.random() * 8; d = 1 if p.r.random() > .5 else -1; L = 10 + p.r.random() * 9
            for k in np.linspace(0, 1, 26):
                xx, yy = int(x + d * L * k), int(y - 10 * k + 16 * k * k); 
                if 0 <= xx < 64 and 0 <= yy < 126: p.a[yy:yy + 2, xx, :3] = hexc(['#8a7a44', '#75683a', '#9a8a50'][j % 3]); p.a[yy:yy + 2, xx, 3] = 1
@T('bark')
def _(p): p.a[..., :3] = hexc('#3c3024'); p.vstreak(.45, 3, 26, octs=3).grain(.1).stain('#38402a', .35)
@T('hedge')
def _(p):
    p.a[..., :3] = hexc('#1c2616')
    for i in range(700):
        x, y = p.r.random(2) * 128; c = hexc(['#38482a', '#465632', '#2a3820', '#545a34'][p.r.integers(4)]) * (.7 + p.r.random() * .5)
        for dx in (-128, 0, 128):
            for dy in (-128, 0, 128):
                if -5 < x + dx < 133 and -5 < y + dy < 133: p.ell(x + dx, y + dy, 2.6, 1.8, c)
@T('chainlink', w=32, alpha=True, n=4)
def _(p): m = ((p.X + p.Y) % 16 < 1.5) | ((p.X - p.Y) % 16 < 1.5); p.a[..., :3] = hexc('#8a8c86'); p.a[..., 3] = m
@T('razor', w=64, alpha=True, n=6)
def _(p):
    m = np.zeros((64, 64), bool)
    for i in range(5): d = np.hypot((p.X - (i * 16 - 0)), p.Y - 32); m |= np.abs(d - 22) < 1.2
    p.a[..., :3] = hexc('#8a8e90'); p.a[..., 3] = m

# ---------- openings ----------
def window(p, glass, lit=False, curtain=None, seed=0):
    p.a[..., :3] = hexc('#b8b4a4'); W, H = p.w, p.h; p.rect(5, 5, W - 5, H - 5, '#2a2820'); g = hexc(glass); p.rect(7, 7, W - 7, H - 7, g)
    if lit: p.mask(np.exp(-(((p.X - W / 2) / (W * .4)) ** 2 + ((p.Y - H * .5) / (H * .4)) ** 2)) * ((p.X > 6) & (p.X < W - 7) & (p.Y > 6) & (p.Y < H - 7)), '#ffe29a', .6)
    else: p.line(W * .15, H * .7, W * .6, 7, g * 1.6, 5, .35).line(W * .3, H * .75, W * .75, 10, g * 1.6, 3, .35)
    if curtain:
        for x0, x1 in ((7, W * .3), (W * .7, W - 7)):
            m = (p.X >= x0) & (p.X < x1) & (p.Y > 6) & (p.Y < H - 7); p.mask(m, hexc(curtain) * (1.0 if lit else .45)); p.mul(np.where(m, .75 + .35 * np.sin(p.X * 1.4), 1))
        m = (p.Y > 6) & (p.Y < H * .2) & (p.X > 6) & (p.X < W - 7); p.mask(m, hexc(curtain) * (1.1 if lit else .5))
    p.rect(W / 2 - 1.5, 5, W / 2 + 1.5, H - 5, '#a09c8c').rect(5, H / 2 - 1.5, W - 5, H / 2 + 1.5, '#a09c8c').rect(W / 2 + 1, 7, W / 2 + 2, H - 7, '#4a473c').rect(7, H / 2 + 1, W - 7, H / 2 + 2, '#4a473c'); return p.streak(.05).grain(.03)
T('win_dark', w=64, h=96)(lambda p: window(p, '#12181a')); T('win_curtain', w=64, h=96)(lambda p: window(p, '#12181a', False, '#8a7a5c'))
T('win_lit', w=64, h=96)(lambda p: window(p, '#d89a3c', True)); T('win_lit_curtain', w=64, h=96)(lambda p: window(p, '#d08c34', True, '#c8803c'))
T('win_day', w=64, h=96)(lambda p: window(p, '#5c6e78', False, '#a89a78'))
def door(p, c, panels=((.14, .08, .86, .42), (.14, .5, .86, .92)), glass=False):
    p.a[..., :3] = hexc(c); W, H = p.w, p.h; p.vstreak(.12).streak(.05); d = hexc(c)
    for x0, y0, x1, y1 in panels: p.rect(x0 * W, y0 * H, x1 * W, y1 * H, d * .45).rect(x0 * W + 2, y0 * H + 2, x1 * W, y1 * H, d * 1.3).rect(x0 * W + 2, y0 * H + 2, x1 * W - 2, y1 * H - 2, d * .85)
    if glass: p.rect(.2 * W, .1 * H, .8 * W, .4 * H, '#1c2220').line(.25 * W, .38 * H, .6 * W, .12 * H, '#4a5a58', 3, .5)
    p.rect(0, 0, W, 1, d * .4).rect(0, 0, 1, H, d * .4).rect(W - 1, 0, W, H, d * .4); return p.grain(.04).stain('#1c140c', .25, 3, .6)
P4 = ((.12, .07, .46, .42), (.54, .07, .88, .42), (.12, .5, .46, .93), (.54, .5, .88, .93))
T('door_white', w=64, h=128)(lambda p: door(p, '#b4ae9c', P4)); T('door_wood', w=64, h=128)(lambda p: door(p, '#6a4426', P4)); T('door_green', w=64, h=128)(lambda p: door(p, '#2c4434', P4, glass=True)); T('door_red', w=64, h=128)(lambda p: door(p, '#6a201a', P4)); T('door_metal', w=64, h=128)(lambda p: door(p, '#5a645c', ())); T('door_dark', w=64, h=128)(lambda p: door(p, '#2a1c14', P4))
@T('stained', w=64, h=128, n=32)
def _(p):
    p.a[..., :3] = hexc('#0c0a08'); cs = ['#8a2a24', '#2c4a7a', '#c08a2c', '#3c6a3c', '#6a3a6a']
    for j in range(16):
        for i in range(8): p.rect(i * 8 + 1, j * 8 + 1, i * 8 + 8, j * 8 + 8, hexc(cs[(i * 3 + j * 5 + (i * j) % 3) % 5]) * (.7 + p.r.random() * .5))
    p.rect(29, 20, 35, 100, '#d8c080').rect(16, 40, 48, 46, '#d8c080').streak(.05)
@T('shopglass', w=128, h=64)
def _(p): p.a[..., :3] = hexc('#20302e'); p.line(10, 64, 60, 0, '#48605c', 7, .4).line(30, 64, 78, 0, '#48605c', 3, .4).line(90, 64, 128, 10, '#48605c', 5, .3).streak(.06).grain(.04)
@T('screen_static', w=64, h=48, n=16)
def _(p): p.a[..., :3] = p.r.random((48, 64))[..., None] * .8 + .1
@T('screen_off', w=64, h=48)
def _(p): p.a[..., :3] = hexc('#101614'); p.line(8, 40, 34, 4, '#2c3a36', 6, .5)
@T('clock', w=64, n=8)
def _(p):
    p.a[..., :3] = hexc('#d8d2c0'); p.mask(np.hypot(p.X - 31.5, p.Y - 31.5) > 29, '#2a2018')
    for i in range(12): a = i / 12 * 6.283; p.line(31.5 + np.cos(a) * 22, 31.5 + np.sin(a) * 22, 31.5 + np.cos(a) * 26, 31.5 + np.sin(a) * 26, '#1a1612', 2)
@T('redwall', 20)
def _(p): p.a[..., :3] = hexc('#5a1410'); p.vstreak(.35, 2, 30).streak(.12).blotch(.25).stain('#180404', .7, 4, .5).grain(.05)
@T('velvet', 16)
def _(p): p.a[..., :3] = hexc('#6a1014'); p.mul(.35 + .8 * (np.sin(p.X / 128 * 6.283 * 6) * .5 + .5) ** 1.5).streak(.05).grain(.05)
@T('roots', 24)
def _(p):
    p.a[..., :3] = hexc('#1c1210')
    for i in range(26):
        x, y = p.r.random(2) * 128; a = p.r.random() * 6.283
        for k in range(18): x2, y2 = x + np.cos(a) * 6, y + np.sin(a) * 6; p.line(x % 128, y % 128, x % 128 + np.cos(a) * 6, y % 128 + np.sin(a) * 6, hexc('#4a3024') * (.7 + p.r.random() * .4), 2.6); x, y = x2, y2; a += (p.r.random() - .5) * .9
    p.grain(.1)

# ---------- signs and printed things ----------
def sign(name, w, h, bg, fg, rows, border=None, n=12, wear=.5):
    @T(name, w=w, h=h, n=n)
    def _(p):
        p.a[..., :3] = hexc(bg)
        if border: p.rect(0, 0, w, h, border).rect(3, 3, w - 3, h - 3, bg)
        for s, y, sc in rows: text(p, w / 2, y, s, fg, sc, center=True)
        p.streak(.08).stain('#2a241a', wear, 4, .55).grain(.04)
@T('sign_photo', w=256, h=64, n=16)
def _(p):
    p.a[..., :3] = hexc('#b49a86'); p.rect(0, 0, 256, 64, '#5a4438').rect(4, 4, 252, 60, '#a88e7a').rect(6, 6, 250, 58, '#6a5244').rect(8, 8, 248, 56, '#b49a86')
    p.rect(18, 18, 58, 46, '#2a201a').rect(28, 13, 42, 20, '#2a201a').ell(38, 32, 10, 10, '#b49a86').ell(38, 32, 7.5, 7.5, '#2a201a').ell(35, 29, 2.5, 2.5, '#e0d0bc')
    text(p, 154, 13, 'HALBROOK', '#3a2820', 3, center=True); text(p, 154, 41, 'PHOTOGRAPHY', '#3a2820', 2, center=True); p.streak(.1).stain('#4a382c', .4)
sign('sign_qwik', 192, 48, '#a83a24', '#f0e2c0', [('QWIK STOP', 13, 3)], '#e8d8b0'); sign('sign_busstop', 48, 64, '#d8b430', '#1c1a14', [('BUS', 10, 2), ('STOP', 32, 1), ('RT 9', 46, 1)], '#1c1a14')
sign('sign_police', 192, 32, '#24344a', '#e0dcc8', [('HALBROOK POLICE', 9, 2)], '#8a94a0'); sign('sign_gas', 96, 64, '#c8bfa4', '#8a2018', [('GAS', 8, 4), ('1.02 9', 44, 2)], '#8a2018'); sign('sign_church', 128, 64, '#d0c8b0', '#2a2620', [('ST. LUKE', 8, 2), ('HE GIVETH HIS', 32, 1), ('BELOVED SLEEP', 44, 1)], '#4a3a28')
sign('sign_maple', 96, 20, '#2c5a40', '#e8e4d0', [('MAPLE CT', 5, 1)], None, wear=.2); sign('sign_route', 48, 48, '#e0dcc8', '#1a1a1a', [('ROUTE', 8, 1), ('9', 18, 3)], '#1a1a1a'); sign('sign_open', 64, 32, '#1a1210', '#e04a2c', [('OPEN', 9, 2)], None, wear=.1); sign('sign_closed', 96, 50, '#d8d0b8', '#8a2018', [('SORRY, WE ARE', 9, 1), ('CLOSED', 23, 2)], '#8a2018', wear=.2); sign('sign_card', 96, 50, '#d8d0b8', '#245a34', [('COME IN, WE ARE', 9, 1), ('OPEN', 23, 2)], '#245a34', wear=.2)
sign('sign_town', 160, 80, '#2c4a38', '#e4dec4', [('WELCOME TO', 8, 1), ('HALBROOK', 22, 3), ('POP. 2,214', 52, 1), ('SLEEP WELL', 64, 1)], '#e4dec4'); sign('sign_staff', 64, 24, '#d8d0b8', '#2a2620', [('STAFF ONLY', 8, 1)], None); sign('sign_stairc', 64, 24, '#e8e4d8', '#1a1a1a', [('STAIR C', 8, 1)], '#1a1a1a'); sign('sign_exit', 48, 24, '#5a100c', '#ff6a4a', [('EXIT', 5, 2)], None, wear=.1); sign('sign_office', 48, 20, '#c8a850', '#1a140a', [('OFFICE', 6, 1)], '#1a140a', wear=.2)
sign('sign_forsale', 60, 48, '#e0d8c4', '#8a1c14', [('FOR', 8, 2), ('SALE', 26, 2)], '#8a1c14'); sign('poster_missing', 48, 64, '#d8d0b8', '#1a1a1a', [('MISSING', 5, 1)], None)
@T('calendar', w=48, h=64, n=16)
def _(p):
    p.a[..., :3] = hexc('#ddd6c2'); p.rect(0, 0, 48, 26, '#8a5a30').ell(14, 20, 12, 8, '#6a7a3a').ell(34, 22, 13, 9, '#a8641c'); text(p, 24, 28, 'OCT', '#8a2018', 1, center=True)
    for j in range(4):
        for i in range(7): p.rect(3 + i * 6, 38 + j * 6, 7 + i * 6, 42 + j * 6, '#8a8470')
@T('clipboard', w=48, h=64, n=12)
def _(p):
    p.a[..., :3] = hexc('#6a4a2a'); p.rect(4, 8, 44, 60, '#ddd6c4').rect(16, 2, 32, 10, '#8a8a84')
    for y in range(15, 56, 5): p.rect(8, y, 8 + p.r.integers(18, 32), y + 1, '#3a3a38')
    text(p, 9, 48, 'R.M.', '#8a1c14', 1)
@T('newspaper', w=64, h=80, n=10)
def _(p):
    p.a[..., :3] = hexc('#cfc8b2'); text(p, 32, 4, 'COURIER', '#1c1a16', 1, center=True); p.rect(4, 13, 60, 14, '#1c1a16').rect(4, 17, 60, 21, '#1c1a16').rect(4, 23, 48, 27, '#1c1a16').rect(34, 31, 60, 52, '#5a564c').ell(47, 39, 4, 5, '#9a9484')
    for y in range(31, 76, 3): p.rect(4, y, 31, y + 1, '#7a7466'); 
    for y in range(56, 76, 3): p.rect(34, y, 60, y + 1, '#7a7466')
def drawing(name, f):
    @T(name, w=64, h=48, n=14)
    def _(p): p.a[..., :3] = hexc('#d8d2c0'); f(p); p.grain(.04)
def stick(p, x, y, c, s=1.0, hair=None): p.ell(x, y, 3.4 * s, 3.4 * s, c).line(x, y + 3 * s, x, y + 14 * s, c, 1.5).line(x - 5 * s, y + 8 * s, x + 5 * s, y + 8 * s, c, 1.3).line(x, y + 14 * s, x - 4 * s, y + 22 * s, c, 1.3).line(x, y + 14 * s, x + 4 * s, y + 22 * s, c, 1.3)
drawing('drawing0', lambda p: (p.ell(56, 8, 6, 6, '#e0a82c'), p.rect(0, 42, 64, 48, '#5a8a3a'), stick(p, 14, 18, '#3a3a8a'), stick(p, 28, 18, '#b0405a'), stick(p, 42, 22, '#2c6a3a', .9), stick(p, 53, 28, '#b03024', .7)))
drawing('drawing1', lambda p: (p.rect(0, 42, 64, 48, '#5a8a3a'), stick(p, 14, 18, '#3a3a8a'), stick(p, 28, 18, '#b0405a'), stick(p, 42, 22, '#2c6a3a', .9), p.line(56, 6, 56, 42, '#1a1a1a', 4), p.ell(56, 6, 4, 5, '#1a1a1a')))
drawing('drawing2', lambda p: (p.rect(0, 0, 64, 48, '#2a1a1a', .7), stick(p, 32, 20, '#c8c0a8'), [p.line(4 + i * 9, 0, 6 + i * 9, 48, '#8a1c14', 1.6, .7) for i in range(7)]))
drawing('drawing3', lambda p: (p.line(14, 48, 14, 4, '#3a2a1a', 4), p.line(14, 8, 52, 8, '#3a2a1a', 3), p.line(44, 8, 44, 20, '#6a5a3a', 1.2), p.ell(44, 24, 4, 4, '#8a1c14'), p.rect(0, 44, 64, 48, '#2a2a1a')))
@T('racebed', w=128, h=48, n=12)
def _(p): p.a[..., :3] = hexc('#9a2a22'); p.rect(0, 30, 128, 34, '#e0d8c0').ell(26, 40, 11, 11, '#1a1a1a').ell(26, 40, 5, 5, '#a8a89c').ell(100, 40, 11, 11, '#1a1a1a').ell(100, 40, 5, 5, '#a8a89c').ell(64, 18, 10, 10, '#e0d8c0'); text(p, 65, 12, '7', '#1a1a1a', 2, center=True); p.streak(.06)
@T('bus_side', w=256, h=64, n=20)
def _(p):
    p.a[..., :3] = hexc('#c0b492'); p.rect(0, 34, 256, 40, '#6a2a20').rect(0, 41, 256, 43, '#6a2a20')
    for y in (48, 56): p.rect(0, y, 256, y + 1, '#8a806a')
    text(p, 128, 47, 'HALBROOK TRANSIT', '#4a2018', 1, center=True); p.streak(.1).stain('#4a4030', .45).grain(.04)
@T('bus_front', w=64, h=24, n=8)
def _(p): p.a[..., :3] = hexc('#14120e'); text(p, 32, 8, '9 HALBROOK', '#e8b040', 1, center=True)
@T('grille', w=64, h=32, n=10)
def _(p):
    p.a[..., :3] = hexc('#2a2a28')
    for y in range(4, 28, 4): p.rect(3, y, 61, y + 2, '#8c8c86')
    p.rect(0, 0, 64, 2, '#a4a49c').rect(0, 30, 64, 32, '#a4a49c')
@T('keys', w=64, h=32, n=10)
def _(p):
    p.a[..., :3] = hexc('#8a8270')
    for j in range(3):
        for i in range(8): p.rect(4 + i * 7, 4 + j * 9, 9 + i * 7, 11 + j * 9, '#e0d8c4' if i < 6 else '#a83a2a')
@T('dial', w=64, h=32, n=10)
def _(p): p.a[..., :3] = hexc('#1c1812'); p.rect(4, 5, 60, 16, '#c8a860'); [p.rect(6 + i * 5, 7, 7 + i * 5, 12, '#2a2010') for i in range(11)]; p.rect(38, 5, 39, 16, '#b02a1c').ell(12, 24, 5, 5, '#6a6458').ell(52, 24, 5, 5, '#6a6458')
@T('stovetop', w=64, n=10)
def _(p):
    p.a[..., :3] = hexc('#c4beac')
    for x, y in ((17, 17), (47, 17), (17, 47), (47, 47)):
        for r_, c in ((12, '#2a2622'), (10, '#54504a'), (8, '#2a2622'), (6, '#54504a'), (4, '#2a2622')): p.ell(x, y, r_, r_, c)
    p.streak(.05)
@T('oven', w=64, n=12)
def _(p): p.a[..., :3] = hexc('#c4beac'); p.rect(6, 16, 58, 50, '#3a362e').rect(9, 19, 55, 47, '#15120f').rect(8, 10, 56, 13, '#9a968c'); [p.ell(10 + i * 11, 5, 3, 3, '#2a2622') for i in range(5)]; p.line(14, 44, 34, 22, '#3a3a38', 4, .5).streak(.06).stain('#5a4a30', .3)
@T('fridge', w=64, h=128, n=16)
def _(p): p.a[..., :3] = hexc('#b8b69e'); p.rect(0, 38, 64, 40, '#4a483c').rect(4, 14, 7, 32, '#8a8878').rect(4, 48, 7, 80, '#8a8878'); p.rect(24, 50, 46, 66, '#d8d2c0').ell(35, 58, 5, 4, '#b04a3a').rect(33, 48, 37, 51, '#2a5a8a').rect(18, 74, 34, 90, '#d8c890').rect(24, 72, 28, 75, '#b03024'); p.streak(.06).stain('#6a6448', .3)
@T('cabinet', w=64, n=16)
def _(p): d = hexc('#7a5632'); planks(p, 2, '#7a5632', .04, '#3a2412', joint=False, grain=.25); p.rect(0, 0, 64, 2, d * .4).rect(0, 0, 2, 64, d * .4); p.rect(9, 9, 55, 55, d * .5).rect(11, 11, 55, 55, d * 1.25).rect(11, 11, 53, 53, d * .9); p.vstreak(.1).ell(50, 32, 2.5, 2.5, '#c0a050')
@T('drawer', w=64, h=32, n=14)
def _(p): d = hexc('#6a4828'); p.a[..., :3] = d; p.streak(.2, 2, 16).rect(0, 0, 64, 1, d * .4).rect(0, 0, 1, 32, d * .4).rect(4, 5, 60, 27, d * .6).rect(6, 7, 60, 27, d * 1.2).rect(6, 7, 58, 25, d * .95).rect(26, 14, 38, 18, '#c0a050').rect(26, 18, 38, 19, '#3a2c10')
@T('road_line', w=32, h=128, n=8)
def _(p): p.a[..., :3] = hexc('#34342f'); p.rect(12, 8, 20, 84, '#b8a040').grain(.12).stain('#34342f', .7, 6, .45)
@T('crosswalk', w=64, n=8)
def _(p): p.a[..., :3] = hexc('#34342f'); p.rect(8, 0, 34, 64, '#b0ac9c').grain(.12).stain('#34342f', .7, 6, .45)
@T('buslane', w=64, h=128, n=8)
def _(p): p.a[..., :3] = hexc('#34342f'); p.rect(0, 0, 64, 5, '#c8a030').rect(0, 0, 4, 128, '#c8a030').rect(60, 0, 64, 128, '#c8a030').rect(0, 123, 64, 128, '#c8a030'); text(p, 33, 34, 'BUS', '#c8a030', 3, center=True); text(p, 33, 72, 'STOP', '#c8a030', 2, center=True); p.grain(.1).stain('#34342f', .6, 6, .5)
@T('glow', w=64, alpha=True, q=False)
def _(p): d = np.hypot(p.X - 31.5, p.Y - 31.5) / 32; p.a[..., :3] = 1; p.a[..., 3] = np.clip(1 - d, 0, 1) ** 2
@T('blob', w=32, alpha=True, q=False)
def _(p): d = np.hypot(p.X - 15.5, p.Y - 15.5) / 16; p.a[..., :3] = 0; p.a[..., 3] = np.clip(1.25 - d * 1.25, 0, 1) * .75
@T('flame', w=32, h=64, alpha=True, n=8)
def _(p):
    t = p.Y / 64; hw = 12 * np.clip(np.sin(np.clip(t, 0, 1) ** .7 * np.pi), 0, 1); d = np.abs(p.X - 15.5 - np.sin(t * 5) * 2); p.a[..., :3] = hexc('#e8641c'); p.mask(d < hw * .7, '#f8b040').mask(d < hw * .35, '#fff0b0'); p.a[..., 3] = d < hw
def tongues(p, seed):
    # ragged tongues of fire: dark at the rim, white-hot low in the middle
    R = np.random.default_rng(seed); w, h = 48, 64; t = 1 - (p.Y + .5) / h; v = np.full((h, w), -1.); nz = noise(w, h, 9, 7, seed, 2) - .5
    for c, tw, th in ((24, 15, .98), (11, 9, .62 + .2 * R.random()), (37, 9, .55 + .25 * R.random()), (18, 8, .8), (31, 8, .74)):
        k = np.clip(1 - t / th, 0, 1); x = p.X + .5 - c - np.sin(t * 6 + R.random() * 6) * 3.4 * t; v = np.maximum(v, np.where(t < th, 1 - np.abs(x) / (tw * k ** .62 + .01), -1))
    v = v + nz * .75 * (.35 + t); p.a[..., :3] = hexc('#a82a08'); p.mask(v > .16, '#e05a10').mask((v > .40) & (t < .80), '#f89a28').mask((v > .62) & (t < .55), '#ffd868').mask((v > .80) & (t < .34), '#fff4c4'); p.a[..., 3] = (v > 0) * 1.
for q, sd in (('fire_a', 5), ('fire_b', 11), ('fire_c', 23)): T(q, w=48, h=64, alpha=True, q=False)(lambda p, sd=sd: tongues(p, sd))
@T('smoke', w=64, alpha=True, q=False)
def _(p): d = np.hypot(p.X - 31.5, p.Y - 31.5) / 32; p.a[..., :3] = .8; p.a[..., 3] = np.clip(1 - d, 0, 1) * (.4 + .6 * noise(64, 64, 5, 5, 3, 3))
@T('flag', w=48, h=32, n=8)
def _(p): p.a[..., :3] = hexc('#d8d2c4'); [p.rect(0, j * 5, 48, j * 5 + 2.5, '#8a2622') for j in range(7)]; p.rect(0, 0, 20, 17, '#22304c'); [p.rect(3 + i * 4, 3 + j * 4, 4 + i * 4, 4 + j * 4, '#d8d2c4') for i in range(4) for j in range(4)]; p.streak(.1)
@T('seal', w=64, alpha=True, n=10)
def _(p): d = np.hypot(p.X - 31.5, p.Y - 31.5); p.a[..., :3] = hexc('#b8984a'); p.ell(32, 32, 26, 26, '#1a2a48'); star(p, 32, 32, '#d0b050', '#d0b050', 1); [p.line(32, 32, 32 + np.cos(a * 1.257 - 1.57) * 16, 32 + np.sin(a * 1.257 - 1.57) * 16, '#d0b050', 6) for a in range(5)]; p.a[..., 3] = d < 31
@T('corkboard', w=128, h=64, n=24)
def _(p):
    p.a[..., :3] = hexc('#9a744a'); p.grain(.12).blotch(.08); pins = []
    for i in range(9):
        x, y = 14 + i * 12.5, 16 + (i * 37 % 28); w, h = (15, 19) if i % 2 == 0 else (10, 12); p.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, '#dcd4c0'); pins.append((x, y - h / 2 + 2))
        if i % 2 == 0: p.rect(x - 6, y - 7, x + 5, y - 5, '#1c1a16'); [p.rect(x - 6, y - 3 + k * 2, x + 4, y - 2 + k * 2, '#8a8474') for k in range(5)]
        else: p.rect(x - 4, y - 5, x + 4, y + 2, '#3a3a38').ell(x, y - 1, 1.6, 2, '#8a7a68')
    for a, b in ((0, 5), (1, 4), (2, 6), (3, 8), (4, 7), (5, 8)): p.line(*pins[a], *pins[b], '#a01818', 1)
@T('magazine', w=32, h=40, n=14)
def _(p): p.a[..., :3] = hexc('#a83a2c'); text(p, 16, 3, 'LIFE', '#f0e8d0', 1, center=True); p.ell(16, 24, 8, 9, '#c09a72').rect(6, 33, 26, 40, '#3a4a6a').rect(9, 15, 23, 19, '#3a2418')

# ---- special materials: the shader reads these names
@T('glass', w=32, h=32, alpha=True)
def _(p):
    p.a[..., :3] = hexc('#8fa6b0'); p.a[..., 3] = .10
    for i in range(32):
        for j in range(32):
            if 10 < i + j < 16 or 34 < i + j < 37: p.a[j, i, 3] = .24
@T('carglass', w=32, h=32)
def _(p): p.a[..., :3] = hexc('#1c2428'); [p.line(i, 31, i + 18, 0, '#3a474c', 2) for i in (2, 9)]
T('lamp_glow', w=16, h=16, n=16)(lambda p: p.rect(0, 0, 16, 16, '#fff4d8'))
@T('lamp_off', w=16, h=16)
def _(p): p.a[..., :3] = hexc('#a8a898'); [p.rect(i, 0, i + 1, 16, '#7c7c70') for i in range(1, 16, 3)]
@T('keys', w=24, h=32, n=12)
def _(p): p.a[..., :3] = hexc('#26241f'); [p.rect(3 + c * 7, 3 + r * 7, 8 + c * 7, 8 + r * 7, '#c8c0a4') for c in range(3) for r in range(4)]
@T('clockface', w=48, h=16, n=12)
def _(p): p.a[..., :3] = hexc('#120605'); text(p, 24, 5, '6:47', '#ff4a28', 1, center=True)
@T('mirror', w=32, h=32)
def _(p): p.a[..., :3] = hexc('#6a7a7e'); [p.line(i, 31, i + 20, 0, '#9aacb0', 2) for i in (0, 12)]; p.stain('#3a4648', .4)
@T('leaf', w=32, h=32, alpha=True, n=10)
def _(p):
    p.a[..., 3] = 0; import math as _m
    for j in range(32):
        for i in range(32):
            x, y = (i - 15.5) / 15, (j - 14) / 15; a = _m.atan2(x, -y); r = _m.hypot(x, y); e = .52 + .34 * abs(_m.cos(a * 2.5)) ** 1.5 + .06 * _m.cos(a * 15)
            if r < e * (1 if y < .55 else .7): p.a[j, i] = (*(hexc('#a8321a') * (.8 + .35 * (1 - r))), 1)
    for k in range(5): a = k * 1.2566; p.line(15.5, 15, 15.5 + _m.sin(a) * 10, 15 - _m.cos(a) * 10, '#5c140c', 1)
    p.line(15.5, 15, 16.5, 31, '#5c140c', 1); p.a[..., 3] = np.where(p.a[..., :3].sum(-1) > .01, np.maximum(p.a[..., 3], (p.a[..., :3] != p.a[0, 0, :3]).any(-1)), 0)

@T('milk', w=48, h=24, n=14)
def _(p):
    p.a[..., :3] = hexc('#26343a')
    for i in range(6): x = 1 + i * 8; c = ('#e4e4dc', '#dcdcd8', '#c8842c')[i * 5 % 3]; p.rect(x, 7, x + 7, 24, c).rect(x + 1, 3, x + 6, 7, c).rect(x + 2, 1, x + 5, 4, '#3a68a8').rect(x + 1, 13, x + 6, 18, '#3a68a8' if i % 3 else '#a83028')
def winfig(p):
    p.a[..., :3] = done['win_lit'][:p.a.shape[0], :p.a.shape[1], :3]; H_, W_ = p.a.shape[:2]; p.ell(W_ / 2, H_ * .42, W_ * .11, H_ * .11, '#0c0806'); p.rect(W_ * .30, H_ * .56, W_ * .70, H_ * .97, '#0c0806'); p.ell(W_ / 2, H_ * .58, W_ * .2, H_ * .08, '#0c0806'); p.rect(W_ * .48, 0, W_ * .52, H_, '#2a1c10'); p.rect(0, H_ * .485, W_, H_ * .515, '#2a1c10')
T('win_figure', w=done['win_lit'].shape[1], h=done['win_lit'].shape[0], n=10)(winfig)

T('black', w=16, h=16)(lambda p: p.rect(0, 0, 16, 16, '#000000'))
@T('orange_sky', w=64, h=48, n=14)
def _(p):
    for j in range(48): p.rect(0, j, 64, j + 1, tuple((1 - j / 48) * a + (j / 48) * b for a, b in zip(hexc('#5a3a5a'), hexc('#f0a050'))))
    p.ell(44, 33, 6, 6, '#ffe0a0'); [p.rect(i, 40 - (i * 7 % 5), i + 5, 48, '#241420') for i in range(0, 64, 4)]
@T('tally', w=96, h=56, n=8)
def _(p): p.a[..., :3] = hexc('#8e8e86'); p.stain('#6a6a62', .3)
@T('laptop', w=64, h=40, n=8)
def _(p): p.rect(0, 0, 64, 40, '#d8d8dc'); text(p, 32, 3, 'WHEN I', '#2a2a32', 1, center=True); [p.rect(6, y, 6 + 38 + (y * 7 % 14), y + 1, '#6a6a74') for y in range(14, 38, 3)]
@T('manuscript', w=40, h=52, n=10)
def _(p): p.rect(0, 0, 40, 52, '#d8d4c4'); text(p, 20, 12, 'WHEN I', '#1c1a18', 1, center=True); text(p, 20, 22, 'SLEEP', '#1c1a18', 1, center=True); p.rect(12, 38, 28, 39, '#4a4640')

@T('flannel', w=64, h=64, n=10)
def _(p):
    p.a[..., :3] = hexc('#2c4a34')
    for i in range(0, 64, 16): p.rect(i, 0, i + 6, 64, '#1a2c20', .75).rect(0, i, 64, i + 6, '#1a2c20', .75).rect(i + 10, 0, i + 11, 64, '#8a8a58', .5).rect(0, i + 10, 64, i + 11, '#8a8a58', .5)
@T('skin', w=32, h=32, n=8)
def _(p): p.a[..., :3] = hexc('#b98c68'); p.stain('#8a5a40', .35)
@T('fur', w=64, h=64, n=16)
def _(p): p.a[..., :3] = hexc('#a86a34'); p.stain('#6a3a18', .5); [p.line(i * 7 % 64, i * 13 % 64, i * 7 % 64 + 2, i * 13 % 64 + 5, '#c88a4c', 1) for i in range(60)]
T('sign_busroute', w=96, h=16, n=6)(lambda p: text(p.rect(0, 0, 96, 16, '#14140f'), 48, 4, '9 HALBROOK', '#f0c040', 1, center=True) or p)

# ---------- finer pine needles than the first try: the low branches are seen from very close ----------
@T('pine', alpha=True, w=256, n=20)
def _(p):
    p.a[..., 3] = 0; p.a[..., :3] = hexc('#1c281a'); r = p.r
    for i in range(1500):
        t = r.random(); y = 6 + t * 240; hw = 5 + (t % .25) * 120 + t * 66; x = 128 + (r.random() - .5) * 2 * hw; c = hexc(['#2a3a24', '#36482c', '#1e2c1a', '#3f4f2e', '#4a5834'][r.integers(5)]) * (.8 + .35 * r.random()); L = 7 + r.random() * 8
        x1, y1 = x + (x - 128) * .16 + (r.random() - .5) * 3, y + L; xa, xb, ya, yb = int(max(0, min(x, x1) - 3)), int(min(256, max(x, x1) + 4)), int(max(0, y - 3)), int(min(256, y1 + 4))
        if xb <= xa or yb <= ya: continue
        X, Y = p.X[ya:yb, xa:xb] + .5, p.Y[ya:yb, xa:xb] + .5; dx, dy = x1 - x, y1 - y; u = np.clip(((X - x) * dx + (Y - y) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); q = np.hypot(X - x - u * dx, Y - y - u * dy) <= 1.25 - .5 * u
        p.a[ya:yb, xa:xb, :3][q] = c; p.a[ya:yb, xa:xb, 3][q] = 1
@T('dirt_path')
def _(p): p.a[..., :3] = hexc('#8a7450'); p.grain(.14).blotch(.2, 6); [p.ell(*p.r.integers(0, 128, 2), 1.8, 1.3, '#b09c74') for _ in range(60)]; [p.ell(*p.r.integers(0, 128, 2), 2.2, 1.0, '#5c4a30') for _ in range(40)]; p.stain('#5c4a30', .4)

# ---------- small sprites, all added to the picture ----------
def spot(n, w, f, col='#ffffff', q=False): T(n, w=w, q=q)(lambda p: (p.a.__setitem__((Ellipsis, slice(0, 3)), hexc(col) * np.clip(f((p.X + .5) / w * 2 - 1, (p.Y + .5) / w * 2 - 1), 0, 1)[..., None])) and None)
spot('mote', 8, lambda x, y: 1.15 - np.hypot(x, y) * 1.25, '#ffd9a0'); spot('spark', 8, lambda x, y: 1.2 - np.hypot(x, y) * 1.4, '#ffb050')
spot('pull_mark', 16, lambda x, y: (np.abs(x) + np.abs(y) < .82) * (np.abs(x) + np.abs(y) > .46) * 1. + (np.abs(x) + np.abs(y) < .2) * .9, '#ffb860')
spot('rain', 8, lambda x, y: (np.abs(x) < .3) * (.55 + .45 * y), '#8a98a4'); spot('light_cone', 64, lambda x, y: (.5 + .5 * np.cos(np.pi * np.clip(x, -1, 1))) ** 1.3 * (.5 - .5 * y) ** 1.3 * .5, '#c8d4e8')
@T('ring', alpha=True, w=16, q=False)
def _(p): d = np.hypot(p.X - 7.5, p.Y - 7.5) / 8; p.a[..., :3] = hexc('#c0ccd4'); p.a[..., 3] = ((d < .92) & (d > .62)) * .5

# ---------- wet footprints ----------
@T('print_boot', alpha=True, w=32, h=64, q=False)
def _(p):
    m = (((p.X - 15.5) / 10) ** 2 + ((p.Y - 20) / 18) ** 2 < 1) | (((p.X - 15.5) / 8) ** 2 + ((p.Y - 51) / 10) ** 2 < 1); m &= ~((p.Y % 7 < 2) & (p.Y < 38)); m &= noise(32, 64, 5, 9, 4, 2) > .3; p.a[..., :3] = hexc('#2a2018'); p.a[..., 3] = m * .85
@T('print_sock', alpha=True, w=32, h=64, q=False)
def _(p):
    m = (((p.X - 15.5) / 9) ** 2 + ((p.Y - 19) / 12) ** 2 < 1) | (((p.X - 17.5) / 5) ** 2 + ((p.Y - 36) / 12) ** 2 < 1) | (((p.X - 15.5) / 7) ** 2 + ((p.Y - 53) / 8) ** 2 < 1)
    for i in range(5): m |= ((p.X - 7 - i * 4.4) / 2.2) ** 2 + ((p.Y - 5 - abs(i - 1) * .9) / 2.6) ** 2 < 1
    p.a[..., :3] = hexc('#3a3026'); p.a[..., 3] = m * .7

# ---------- tunnels, drain and prison ----------
def blockwork(p, bw, bh, base, var, joint, light, bevel=1):
    """courses of blocks with a dark joint below and a lit edge above"""
    p.a[..., :3] = hexc(joint)
    for j in range(p.h // bh):
        for i in range(-1, p.w // bw + 1):
            x = i * bw + (bw // 2 if j % 2 else 0); c = hexc(base) * (1 + (p.r.random() - .5) * 2 * var) * (1 + (p.r.random(3) - .5) * .05); p.rect(x + 1, j * bh + 1, x + bw, (j + 1) * bh, c).rect(x + 1, j * bh + 1, x + bw, j * bh + 1 + bevel, hexc(light), .35).rect(x + 1, (j + 1) * bh - bevel, x + bw, (j + 1) * bh, c * .7)
    return p
@T('stone_block', w=192, h=192, n=28)
def _(p):
    p.a[..., :3] = hexc('#2c2a24'); y = 0; r = p.r
    for k, bh in enumerate((40, 32, 44, 34, 42)):
        x = [0, -26, -10, -34, -18][k]
        while x < 192:
            bw = int(r.integers(44, 74)); bw = 192 - x if 192 - x < bw + 24 else bw; c = hexc('#6e695c') * (1 + (r.random() - .5) * .42) * (1 + (r.random(3) - .5) * .07); m = (p.X >= x + 2) & (p.X < x + bw) & (p.Y >= y + 2) & (p.Y < y + bh); p.mask(m, c)
            p.rect(x + 2, y + 2, x + bw, y + 4, c * 1.32).rect(x + 2, y + 2, x + 4, y + bh, c * 1.16).rect(x + 2, y + bh - 3, x + bw, y + bh, c * .62).rect(x + bw - 2, y + 2, x + bw, y + bh, c * .72); [p.ell(x + 6 + r.random() * (bw - 10), y + 6 + r.random() * (bh - 10), 1 + r.random() * 3, .8 + r.random() * 1.6, c * (.72 + .5 * r.random()), .7) for _ in range(9)]; x += bw
        y += bh
    p.grain(.12).blotch(.16).vstreak(.10, 2, 40).stain('#3c4226', .55, 5, .56).stain('#1c1b17', .5, 3, .58, 4)
@T('tunnel_wall', w=128, h=128, n=22)
def _(p):
    p.a[..., :3] = hexc('#5a574e'); p.grain(.09).blotch(.2, 5).streak(.06); [p.rect(0, y, 128, y + 1, '#2c2a25').rect(0, y + 1, 128, y + 2, '#7a766a', .5) for y in (0, 64)]; [p.rect(x, 0, x + 1, 128, '#33312b', .8) for x in (0, 64)]
    [p.ell(x, y, 2, 2, '#26241f') for x in (12, 52, 76, 116) for y in (16, 48, 80, 112)]
    for i in range(16): x = p.r.integers(0, 128); L = 30 + p.r.random() * 90; c = ('#1c1b18', '#23211c', '#8c8878', '#3a2c1c')[i % 4]; p.mask((np.abs(p.X - x - 1.5 * np.sin(p.Y * .12)) < 1 + 2.2 * p.r.random()) & (p.Y < L), c, .5)
    p.stain('#171613', .75, 4, .5).stain('#2a2c1e', .4, 5, .6, 6)
@T('culvert', w=192, h=128, n=30)
def _(p):
    v = 1 - (p.Y + .5) / 128; p.a[..., :3] = hexc('#7c786a'); p.grain(.09).blotch(.18, 5).vstreak(.12, 2, 44); wl = .30 + .05 * (noise(192, 128, 6, 1, 4, 2) - .5)
    [p.mask((np.abs(p.X - x - 3 * np.sin(p.Y * .07 + x)) < w) & (v > .22), c, k) for x, w, c, k in ((22, 3, '#a8a492', .5), (58, 5, '#3c3a30', .6), (84, 2, '#b8b29a', .55), (120, 6, '#4a3422', .6), (127, 2, '#7a4a24', .6), (160, 4, '#35342c', .55), (178, 2, '#aaa690', .5))]
    p.mask(np.clip((wl + .10 - v) / .10, 0, 1), '#3a3a28', .75).mask(np.clip((wl - v) / .05, 0, 1), '#25281a', .8).mask(np.abs(v - wl - .11) < .008, '#9a947e', .55).mask(np.abs(v - wl - .19) < .006, '#8c8672', .4); n = noise(192, 128, 26, 18, 7, 2); p.mask((n > .60) & (v < wl + .03), '#3c4228', .7).mask((n > .74) & (v < wl), '#4c5434', .6)
    p.line(96, 0, 88, 40, '#2a2822', 1.4, .9).line(88, 40, 101, 74, '#2a2822', 1.2, .9).line(88, 40, 74, 58, '#2a2822', 1, .8); p.stain('#1e1d18', .5, 4, .6)
@T('print_graffiti', alpha=True, w=128, h=128, n=8)
def _(p):
    r = p.r; c = hexc('#b8ae98'); p.a[..., :3] = c; m = np.zeros((128, 128), bool)
    def ln(x0, y0, x1, y1, t): dx, dy = x1 - x0, y1 - y0; u = np.clip(((p.X - x0) * dx + (p.Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); return np.hypot(p.X - x0 - u * dx, p.Y - y0 - u * dy) < t
    ex, ey = 64, 52; up = ey - 26 * np.cos(np.clip((p.X - ex) / 46, -1, 1) * np.pi / 2); lo = ey + 20 * np.cos(np.clip((p.X - ex) / 46, -1, 1) * np.pi / 2); inx = np.abs(p.X - ex) < 47
    m |= inx & ((np.abs(p.Y - up) < 2.6) | (np.abs(p.Y - lo) < 2.4)); d = np.hypot(p.X - ex, p.Y - ey); m |= (np.abs(d - 16) < 2.2) | ((d < 8) & (np.hypot(p.X - ex + 3, p.Y - ey + 3) > 2.6)); [m.__ior__(ln(ex + a, ey - 27 * np.cos(a / 46 * np.pi / 2) - 2, ex + a * 1.25, ey - 27 * np.cos(a / 46 * np.pi / 2) - 13, 1.6)) for a in (-36, -18, 0, 18, 36)]
    for x, L in ((40, 26), (58, 44), (66, 20), (84, 36)): y = ey + 20 * np.cos((x - ex) / 46 * np.pi / 2); m |= (np.abs(p.X - x) < 1.3) & (p.Y > y) & (p.Y < y + L)
    q = Pic(128, 128, '#000000', 3); text(q, 64, 108, 'CLASS OF 82', '#ffffff', 1, center=True); m |= q.a[..., 0] > .5; m &= noise(128, 128, 40, 40, 5, 2) > .33; p.mask(np.roll(m, 1, 0) & (r.random((128, 128)) > .5), '#8c8470'); p.a[..., 3] = m
def two_tone(p, S_, lo, hi, line, step, bw, bh):
    """painted block wall: a dark band to shoulder height, a painted line, pale above; the paint has let go in places"""
    h = p.h; yl = h - int(step * h); blockwork(p, bw, bh, '#ffffff', .03, '#8c8c86', '#ffffff'); g = p.a[..., :1].copy(); base = np.where((p.Y >= yl)[..., None], hexc(lo), hexc(hi)); p.a[..., :3] = base * g; p.rect(0, yl - 3, p.w, yl + 2, hexc(line)); p.grain(.05).blotch(.10, 5).vstreak(.05)
    for i in range(20): x = p.r.integers(0, p.w); L = 18 + p.r.random() * 90; y0 = p.r.integers(0, h); p.mask((np.abs(p.X - x - np.sin(p.Y * .1)) < .8 + 2 * p.r.random()) & (p.Y > y0) & (p.Y < y0 + L), ('#4a4030', '#6a5636', '#3c3c30')[i % 3], .28)
    n = noise(p.w, h, 14, 14, S_, 3); c = np.clip((n - .725) / .03, 0, 1); p.mask(np.clip((n - .71) / .02, 0, 1), '#d0ccb8', .35).mask(c, '#8a8678', .85); p.mask(np.clip((14 - (h - p.Y)) / 14, 0, 1), '#2c2a22', .65).stain('#3a3222', .32, 3, .56)
T('cell_wall', w=256, h=256, n=34)(lambda p: two_tone(p, 5, '#5e7260', '#c2bea2', '#33423a', .46, 32, 16))
T('cell_wall_up', w=256, h=256, n=30)(lambda p: two_tone(p, 9, '#c2bea2', '#bcb89c', '#b0ac90', .0, 32, 16))
@T('cell_floor', w=192, h=192, n=26)
def _(p):
    p.a[..., :3] = hexc('#6c6e66'); p.grain(.07).blotch(.14, 5).streak(.05).vstreak(.05); n = noise(192, 192, 7, 7, 3, 3); p.mask(np.clip((n - .56) / .12, 0, 1), '#7c7a70', .6).mask(np.clip((n - .72) / .05, 0, 1), '#55534a', .6); [p.rect(0, y, 192, y + 1, '#33342f', .9).rect(0, y + 1, 192, y + 2, '#8c8e84', .4) for y in (0, 96)]; [p.rect(x, 0, x + 1, 192, '#33342f', .9) for x in (0, 96)]
    for i in range(26): x, y = p.r.integers(0, 192, 2); a = p.r.random() * 3.1; L = 6 + p.r.random() * 22; p.line(x, y, x + np.cos(a) * L, y + np.sin(a) * L, ('#4a4a42', '#9a988a')[i % 2], .8, .5)
    p.line(20, 100, 58, 130, '#2c2c27', 1, .9).line(58, 130, 74, 190, '#2c2c27', 1, .9).line(58, 130, 92, 122, '#2c2c27', 1, .8); p.stain('#2a2a22', .5, 4, .56)
@T('roof_tar', w=192, h=192, n=24)
def _(p):
    p.a[..., :3] = hexc('#3c3e3e'); p.grain(.16).blotch(.16, 6)
    for i in range(4): x = i * 48; p.mul(np.where((p.X >= x) & (p.X < x + 48), 1 + (p.r.random() - .5) * .22, 1)); p.rect(x, 0, x + 2, 192, '#161717', .9).rect(x + 2, 0, x + 5, 192, '#5c5f5e', .5); wob = 1.5 * np.sin(p.Y * .2 + i); p.mask(np.abs(p.X - x - 1 - wob) < 1.6, '#121313', .7)
    for x0, y0, x1, y1 in ((8, 20, 44, 58), (104, 96, 140, 150), (150, 10, 186, 34)): p.rect(x0, y0, x1, y1, '#2a2c2c', .8).rect(x0, y0, x1, y0 + 2, '#151616', .8).rect(x0, y1 - 2, x1, y1, '#151616', .8).rect(x0, y0, x0 + 2, y1, '#151616', .8).rect(x1 - 2, y0, x1, y1, '#151616', .8)
    n = noise(192, 192, 5, 5, 8, 3); p.mask(np.clip((n - .6) / .1, 0, 1), '#6a6c66', .35).stain('#1c1d1c', .5, 4, .56); [p.ell(*p.r.integers(0, 192, 2), 1.2, 1, '#74776f', .7) for _ in range(90)]
@T('prison_wall', w=192, h=192, n=24)
def _(p):
    p.a[..., :3] = hexc('#77756a'); p.grain(.09).blotch(.14, 4); [p.rect(0, y, 192, y + 2, '#33322c').rect(0, y + 2, 192, y + 3, '#98968a', .5) for y in (0, 64, 128)]; [p.rect(x, 0, x + 2, 192, '#3a3932', .9) for x in (0, 96)]; [p.ell(x, y, 2, 2, '#3a3932') for x in (18, 78, 114, 174) for y in (16, 50, 80, 114, 144, 178)]
    for i in range(24): x = p.r.integers(0, 192); y0 = (2, 66, 130)[i % 3]; p.mask((np.abs(p.X - x) < 1 + 3 * p.r.random()) & (p.Y > y0) & (p.Y < y0 + 14 + 50 * p.r.random()), ('#2c2b25', '#3a3022', '#25251f')[i % 3], .4)
    p.stain('#26261f', .55, 4, .54).stain('#3a4028', .3, 5, .62, 5)
@T('cellnum', w=352, h=16, n=8)
def _(p): p.a[..., :3] = hexc('#d0ccb4'); [text(p, i * 16 + 8, 5, str(i + 1), '#1c1c18', 1, center=True) for i in range(22)]; p.grain(.05)
@T('win_prison', w=64, h=96, n=14)
def _(p):
    p.a[..., :3] = hexc('#2c3a46'); r = p.r
    for j in range(8):
        for i in range(4): c = hexc(('#3c4e5c', '#34444f', '#46586a', '#2a3640', '#50626e')[r.integers(5)]) * (.8 + .4 * r.random()); p.rect(i * 16, j * 12, i * 16 + 16, j * 12 + 12, c); p.line(i * 16 + 2, j * 12 + 11, i * 16 + 13, j * 12 + 1, c * 1.35, 2, .5)
    p.rect(17, 25, 31, 35, '#0a0c0e'); [p.rect(i * 16 - 1, 0, i * 16 + 1, 96, '#14181a') for i in range(5)]; [p.rect(0, j * 12 - 1, 64, j * 12 + 1, '#14181a') for j in range(9)]; p.stain('#1c2020', .6, 4, .5).grain(.06)
@T('wet_patch', w=64, alpha=True, n=6)
def _(p):
    d = np.hypot(p.X - 31.5, p.Y - 31.5) / 32 + (noise(64, 64, 5, 5, 4, 3) - .5) * .9; p.a[..., :3] = hexc('#16191a'); n = noise(64, 64, 3, 9, 6, 2); p.mask((n > .60) & (d < .7), '#5a6a72', .8); p.a[..., 3] = np.clip((.86 - d) / .14, 0, 1) * .62
@T('print_blockd', w=128, h=64, alpha=True, n=6)
def _(p):
    c = '#26332c'; q = Pic(128, 64, '#000000', 3); text(q, 64, 6, 'BLOCK', '#ffffff', 3, center=True); text(q, 64, 34, 'D', '#ffffff', 4, center=True); m = (q.a[..., 0] > .5) & ((noise(128, 64, 16, 8, 5, 2) > .24) | (p.r.random((64, 128)) > .4)); m &= ~((np.abs(p.X - 64) < 1.2) & (p.Y > 32) & (p.Y < 0)); p.a[..., :3] = hexc(c); p.a[..., 3] = m
@T('print_stairs', w=128, h=32, alpha=True, n=6)
def _(p):
    q = Pic(128, 32, '#000000', 3); text(q, 34, 9, 'STAIR C', '#ffffff', 2); q.line(6, 16, 28, 16, '#ffffff', 4).line(6, 16, 15, 7, '#ffffff', 4).line(6, 16, 15, 25, '#ffffff', 4); m = (q.a[..., 0] > .5) & ((noise(128, 32, 16, 5, 5, 2) > .24) | (p.r.random((32, 128)) > .4)); p.a[..., :3] = hexc('#8a2a1c'); p.a[..., 3] = m
@T('grate', w=64, h=64, alpha=True, n=8)
def _(p): p.a[..., :3] = hexc('#6a6e68'); m = (p.X % 8 < 2) | (p.Y % 16 < 2); p.a[..., 3] = m; p.mul(np.where(p.Y % 16 < 1, 1.3, 1)).grain(.08).stain('#5a3a22', .5)

# ---------- television programmes ----------
def folk(p, x, y, k, skin='#d0a888', suit='#2a2a3a', hair='#2a1c12', tie=None, look=0):
    p.ell(x, y + 25 * k, 13 * k, 12 * k, suit).rect(x - 13 * k, y + 25 * k, x + 13 * k, y + 50 * k, suit); p.rect(x - 3 * k, y + 10 * k, x + 3 * k, y + 17 * k, hexc(skin) * .75)
    if tie: p.rect(x - 4 * k, y + 14 * k, x + 4 * k, y + 20 * k, '#e4e0d4').rect(x - 1.4 * k, y + 15 * k, x + 1.4 * k, y + 32 * k, tie)
    p.ell(x, y + 5 * k, 6.6 * k, 8.4 * k, skin).ell(x, y - 1.5 * k, 7.2 * k, 5 * k, hair).ell(x + look, y + 6.5 * k, 5.6 * k, 6.2 * k, skin)
    for s_ in (-1, 1): p.rect(x + look + s_ * 2.6 * k - 1 * k, y + 4.6 * k, x + look + s_ * 2.6 * k + 1 * k, y + 6 * k, '#14100e')
    p.rect(x + look - 2 * k, y + 10 * k, x + look + 2 * k, y + 10.9 * k, '#7a3c34')
def tube(p): p.mul(1 - .16 * (p.Y % 2)); p.mul(1 - .5 * (((p.X - p.w / 2) / p.w * 2) ** 4 + ((p.Y - p.h / 2) / p.h * 2) ** 4) * .5); p.grain(.07)
def tv(n, f): T(n, w=128, h=96, n=28)(lambda p: (f(p), tube(p)) and None)
def newsroom(p, anchor):
    p.a[..., :3] = hexc('#1c3a7a'); [p.line(0, 10 + i * 9, 128, 4 + i * 9, '#28509c', 1) for i in range(7)]; p.rect(78, 8, 120, 40, '#c8c8c8').rect(80, 10, 118, 38, '#7a3a14'); [p.line(84 + i * 6, 36, 88 + i * 5, 20 - (i % 3) * 4, ['#e88a2a', '#d05a1a'][i % 2], 3) for i in range(6)]
    if anchor: folk(p, 46, 18, 1.15, suit='#3a3a4a', tie='#8a2a2a')
    p.rect(0, 62, 128, 96, '#5a3a20').rect(0, 62, 128, 65, '#8a6438')
def lower(p, a, b, c='#1a2a5a'): p.rect(0, 74, 128, 90, '#c8c8c0').rect(0, 74, 128, 75, '#f0f0e8').rect(2, 76, 5 + len(a) * 6, 86, c); text(p, 4, 78, a, '#e8e8e0'); text(p, 9 + len(a) * 6, 78, b, '#14183a')
def kitchen(p):
    [p.rect(i * 10, 0, i * 10 + 10, 64, ('#d8c68a', '#c8b47a')[i % 2]) for i in range(13)]; p.rect(0, 64, 128, 96, '#7a9a76').rect(46, 6, 84, 32, '#8a6a48').rect(49, 9, 81, 29, '#a8d0e8').rect(64, 9, 66, 29, '#8a6a48'); p.rect(0, 46, 34, 64, '#b88a54').rect(0, 44, 36, 47, '#e0d8c0').rect(100, 14, 126, 64, '#e0ddd0').rect(100, 34, 126, 35, '#a0a098'); p.rect(14, 66, 114, 72, '#a87848').rect(20, 72, 25, 94, '#8a5c34').rect(104, 72, 109, 94, '#8a5c34')
def stage(p):
    p.a[..., :3] = hexc('#4a1a6a'); [p.rect(3 + i * 9, 3, 9 + i * 9, 9, ('#f0d040', '#a07020')[i % 2]) for i in range(14)]; p.rect(34, 14, 94, 34, '#1a0c2a').rect(36, 16, 92, 32, '#2a48a8'); text(p, 64, 20, 'YES OR NO', '#f4e870', 1, center=True)
    for x in (30, 98): p.rect(x - 16, 60, x + 16, 96, '#c83a3a').rect(x - 16, 60, x + 16, 63, '#f0d040').rect(x - 10, 68, x + 10, 80, '#1a0a0a')
tv('tv_news', lambda p: (newsroom(p, 1), lower(p, 'NEWS', 'NO LEAF BURNING'))); tv('tv_newsEmpty', lambda p: (newsroom(p, 0), lower(p, 'NEWS', 'NO LEAF BURNING')))
tv('tv_night', lambda p: (newsroom(p, 1), p.mul(.7), lower(p, 'NEWS', 'GOOD NIGHT RAY')))
tv('tv_game', lambda p: (stage(p), folk(p, 30, 32, .8, suit='#3a6a3a'), p.rect(14, 60, 46, 96, '#c83a3a').rect(14, 60, 46, 63, '#f0d040').rect(20, 68, 40, 80, '#1a0a0a'), folk(p, 98, 32, .8, '#c89a7a', '#7a3a2a'), p.rect(82, 60, 114, 96, '#c83a3a').rect(82, 60, 114, 63, '#f0d040').rect(88, 68, 108, 80, '#1a0a0a'), text(p, 24, 71, '40', '#f0d040'), text(p, 92, 71, '15', '#f0d040')))
tv('tv_gameEmpty', lambda p: (stage(p), text(p, 24, 71, '40', '#f0d040')))
tv('tv_sitcom', lambda p: (kitchen(p), folk(p, 40, 28, 1.0, suit='#7a3a3a', look=2), folk(p, 88, 28, 1.0, '#c89a7a', '#3a4a7a', '#7a4a20', look=-2), p.rect(14, 66, 114, 72, '#a87848'))); tv('tv_sitcomEmpty', kitchen)
tv('tv_stare', lambda p: (p.rect(0, 0, 128, 96, '#1c3a7a'), folk(p, 64, 20, 4.4, suit='#3a3a4a', tie='#8a2a2a'), p.rect(48, 40, 58, 46, '#e8e0d0').rect(70, 40, 80, 46, '#e8e0d0').rect(51, 40, 55, 46, '#0a0808').rect(73, 40, 77, 46, '#0a0808'), p.rect(46, 37, 60, 40, '#2a1c12').rect(68, 37, 82, 40, '#2a1c12')))
tv('tv_wanted', lambda p: (newsroom(p, 1), p.rect(74, 4, 124, 58, '#d8d4c4').rect(78, 8, 120, 50, '#5a6a7a'), folk(p, 99, 17, .95, '#d9b59a', '#2c5a30', '#241810'), text(p, 99, 50, 'MERCER', '#8a1a14', 1, center=True), lower(p, 'LIVE', 'HALBROOK SEARCH', '#8a1a14')))

# ---------- front pages ----------
def wrap(s_, n):
    out, l = [], ''
    for w in s_.split():
        if len(l) + len(w) + (l != '') > n: out.append(l); l = w
        else: l = (l + ' ' + w).strip()
    return out + [l]
def shot(p, k, x0, y0, x1, y1):
    q = Pic(x1 - x0, y1 - y0, '#a8a49a', 9); w, h = q.w, q.h
    if k == 0:
        q.rect(0, h * .6, w, h, '#5a5852'); q.line(w * .5, h * .55, w * .2, h, '#8a877e', 3).line(w * .5, h * .55, w * .85, h, '#8a877e', 3)
        for i, (x, s_) in enumerate(((.06, 1), (.26, .7), (.40, .5), (.62, .5), (.72, .7), (.86, 1))): a = h * .62; q.rect(x * w - 14 * s_, a - 22 * s_, x * w + 14 * s_, a + 4, '#4a4842'); [q.line(x * w - 17 * s_ + j, a - 22 * s_, x * w, a - 36 * s_, '#2a2824', 2) for j in range(0, int(34 * s_), 2)]; q.rect(x * w - 6 * s_, a - 14 * s_, x * w, a - 6 * s_, '#14120f')
        q.line(0, h * .8, w, h * .74, '#e8e4d8', 3); [q.rect(i * 12, h * .8 - i * .55 - 1, i * 12 + 5, h * .8 - i * .55 + 2, '#1a1814') for i in range(w // 12 + 1)]
    if k == 1: q.a[..., :3] = hexc('#8c897f'); folk(q, w / 2, h * .22, h / 52, '#c8c2b4', '#3a3833', '#1c1a16'); q.rect(w / 2 - 6, h * .47, w / 2 + 6, h * .49, '#2a2824')
    if k == 2: q.rect(0, h * .74, w, h, '#4a4842').rect(w * .08, h * .3, w * .92, h * .76, '#6a665c').rect(w * .08, h * .3, w * .92, h * .44, '#d0ccbe').rect(w * .16, h * .5, w * .5, h * .72, '#1c1a16').rect(w * .62, h * .48, w * .78, h * .76, '#24221d'); text(q, w / 2, h * .33, 'PHOTO', '#24221d', 1, center=True)
    if k == 3: q.a[..., :3] = hexc('#b4b0a4'); q.rect(0, h * .8, w, h, '#3a3833'); [q.line(x, h, x + q.r.integers(-6, 7), 0, '#2a2824', 2 + q.r.random() * 4) for x in q.r.integers(0, w, 16)]; q.line(w * .56, h, w * .5, h * .1, '#14120f', 9).line(w * .5, h * .3, w * .85, h * .16, '#14120f', 4)
    q.a[..., :3] *= (.82 + .36 * (((q.X + q.Y) % 3) == 0))[..., None]; q.grain(.1); p.a[y0:y1, x0:x1, :3] = np.clip(q.a[..., :3], 0, 1)
def front(n, mast, date, head, sub, cap, k):
    @T(n, w=192, h=248, n=14)
    def _(p):
        ink = '#1c1a16'; p.a[..., :3] = hexc('#c4bca4'); p.blotch(.05, 3); text(p, 96, 6, mast, ink, 1, center=True) if len(mast) > 15 else text(p, 96, 4, mast, ink, 2, center=True); p.line(6, 20, 186, 20, ink, 1); p.rect(6, 21, 186, 28, '#aca48c'); p.line(6, 29, 186, 29, ink, 1); y = 34
        [p.rect(12 + i * 2.2, 23, 13 + i * 2.2, 26, ink, .7) for i in range(int(len(date) * 1.5)) if i % 7]; L = wrap(head, 15)
        for l in L: text(p, 96, y, l, ink, 2, center=True); y += 17
        for l in wrap(sub, 29): text(p, 96, y + 1, l, '#3a362c', 1, center=True); y += 9
        y += 4
        if k is not None: h_ = min(84, 214 - y); shot(p, k, 14, y, 124, y + h_); p.rect(14, y + h_ + 2, 124, y + h_ + 3, '#8a8470'); [p.rect(14 + i * 2, y + h_ + 4, 15 + i * 2, y + h_ + 7, ink, .55) for i in range(min(52, int(len(cap) * 1.4))) if i % 6]; cols, y2 = [(130, 180, y), (14, 66, y + h_ + 11), (72, 124, y + h_ + 11)], 0
        else: cols = [(12, 64, y), (70, 122, y), (128, 180, y)]
        for a, b, t in cols:
            for yy in range(t, 242, 4): w = b - (p.r.random() * 22 if p.r.random() < .16 else 0); p.rect(a, yy, w, yy + 1.6, '#5c5646', .8); [p.rect(x, yy, x + 1, yy + 2, '#c4bca4') for x in p.r.integers(a, b, 6)]
        p.rect(0, 122, 192, 125, '#8a8268', .35); p.stain('#8a7448', .25)
front('paper_0', 'THE HALBROOK HERALD', 'MONDAY, OCTOBER 30, 1989 - 25 CENTS', 'TWELVE DEAD ON MAPLE COURT', 'MERCER, 22, FOUND IN THE WOODS OFF ROUTE 9', 'Maple Court, Sunday morning.', 0)
front('paper_1', 'THE EVENING LEDGER', 'TUESDAY, OCTOBER 31, 1989', 'THE QUIET BOY', "NEIGHBORS, CO-WORKERS: 'HE RAKED OUR LEAVES'", 'Ray Mercer, Halbrook High, 1985.', 1)
front('paper_2', 'THE HALBROOK HERALD', 'FRIDAY, NOVEMBER 3, 1989', 'MISSING SHOP OWNER: COUNTY SEARCHES LANDFILL', 'FAMILY OF DAVE KESSLER ASKS FOR PRIVACY', 'Ridgeway Photo, Route 9.', 2)
front('paper_3', 'NATIONAL WEEKLY', 'NOVEMBER 13, 1989', 'THE SLEEPWALKER OF HALBROOK', 'DID A WHOLE TOWN KEEP A SECRET FOR THIRTEEN YEARS?', 'Where he was found.', 3)
front('paper_4', 'THE HALBROOK HERALD', 'SATURDAY, OCTOBER 27, 1990', 'ONE YEAR LATER, A STREET WITH NO ONE ON IT', "MAPLE COURT'S LAST HOUSE SOLD THIS WEEK. NOBODY RAKES THE LEAVES.", '', None)

# ---------- the name of the game, after the owner's own drawing of it: heavy letters, worn away in streaks ----------
@T('title_logo', alpha=True, w=152, h=74, n=20)
def _(p):
    p.a[..., :3] = 0; q = Pic(152, 74, '#000000', 3); text(q, 4, 3, 'WHEN I', '#ffffff', 4); text(q, 4, 37, 'SLEEP', '#ffffff', 5); m = q.a[..., 0].copy(); m = np.maximum(m, np.roll(m, 1, 1)); m = np.maximum(m, np.roll(m, 1, 0)); n_ = noise(152, 74, 9, 34, 6, 2)
    m *= n_ > .24; sh = np.zeros_like(m); [np.maximum(sh, np.roll(np.roll(m, d, 0), d, 1), out=sh) for d in (1, 2)]; g_ = (.62 + .5 * noise(152, 74, 6, 37, 8, 2))[..., None]
    p.a[..., :3] = np.where(m[..., None] > .5, hexc('#cfcac0') * g_, hexc('#16130f')); p.a[..., 3] = np.maximum(m, sh) > .5

if __name__ == '__main__':
    print('TEXTURES', len(done)); names = sorted(done); W = 14; cell = 132; R_ = (len(names) + W - 1) // W; sheet = np.zeros((R_ * cell, W * cell, 3)) + .15
    for i, n in enumerate(names):
        a = done[n]; h, w = a.shape[:2]; k = max(1, int(min(128 / w, 128 / h))); b = np.repeat(np.repeat(a, k, 0), k, 1)[:128, :128]; y, x = i // W * cell, i % W * cell; al = b[..., 3:]; sheet[y:y + b.shape[0], x:x + b.shape[1]] = b[..., :3] * al + (1 - al) * np.array([.3, .1, .3])
    save_png(os.path.join(ROOT, 'ArtSource/_preview/textures.png'), sheet); print(names)
