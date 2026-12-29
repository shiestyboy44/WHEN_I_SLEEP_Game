"""Faces (from the owner's concept sheet) and clothes for the character atlases, 256x256 each."""
import numpy as np, os
from px import *
HERE = os.path.dirname(os.path.abspath(__file__)); SHEET = None
# crop box on the sheet, then eye left, eye right, mouth inside the enlarged crop (scale k)
MARK = dict(ray=((235, 60), 1.68, (85, 190), (240, 180), (170, 305)), mom=((615, 60), 1.647, (130, 200), (277, 187), (210, 305)), dad=((1090, 60), 1.68, (83, 182), (222, 180), (147, 293)),
            sarah=((200, 480), 1.714, (132, 222), (283, 215), (218, 323)), kessler=((655, 485), 1.953, (90, 226), (250, 210), (187, 338)), tina=((1080, 480), 1.826, (147, 200), (273, 205), (195, 288)),
            jenkins=((395, 870), 1.5, (85, 188), (250, 180), (180, 317)), muldoon=((1080, 900), 1.826, (115, 213), (265, 195), (210, 340)))
EX, MZ = .57, -.93          # where the eyes and the mouth sit on the head, in half-widths
ZLO, ZHI, AMAX = -1.62, 1.12, 112.0
def sheet():
    global SHEET
    if SHEET is None:
        import bpy; im = bpy.data.images.load(os.path.join(HERE, '..', 'concept_characters.webp')); w, h = im.size; SHEET = np.array(im.pixels[:]).reshape(h, w, 4)[::-1, :, :3]
    return SHEET
def bilinear(a, x, y):
    h, w = a.shape[:2]; x = np.clip(x, 0, w - 1.01); y = np.clip(y, 0, h - 1.01); x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy

def face(base, headx, size=128, mirror=False, sat=1.0, tone=None, wx=1.0, my=1.0, gain=1.0):
    """headx(angle_deg, z) gives the sideways position on the head mesh, so the portrait lands on the right polygons"""
    (cx, cy), k, el, er, mo = MARK[base]; P = lambda p: np.array([cx + p[0] / k, cy + p[1] / k]); el, er, mo = P(el), P(er), P(mo); mid = (el + er) / 2
    ax = (er - el) / (2 * EX); az = (mo - mid) / MZ
    j, i = np.mgrid[0:size, 0:size]; ang = ((i + .5) / size * 2 - 1) * AMAX; z = ZHI + (j + .5) / size * (ZLO - ZHI)
    x = headx(ang, z) * .91 * wx; 
    if mirror: x = -x
    zz = np.where(z < 0, z * my, z); px_ = mid[0] + ax[0] * x + az[0] * zz; py_ = mid[1] + ax[1] * x + az[1] * zz
    s = sheet(); f = bilinear(s, px_, py_); ref = {'jenkins': .36}.get(base, .62); f = np.clip(f / ref, 0, 1.15) ** .82
    # plain skin takes over toward the ears
    cheek = np.median(f[int(size * .5):int(size * .62), int(size * .30):int(size * .36)].reshape(-1, 3), 0)
    if base == 'muldoon': d = (f.mean(2) < .34) & (z > .5) | ((f.mean(2) < .3) & (np.abs(ang) > 40)); f[d] = cheek * .92
    fade = np.clip((np.abs(ang) - 58) / 16, 0, 1)[..., None]
    n = noise(size, size, 3, 40, 5, 2)[..., None]; sk = cheek * (.86 + .22 * n) * (1 - np.clip((np.abs(ang) - 70) / 60, 0, 1)[..., None] * .25); f = f * (1 - fade) + sk * fade
    under = np.clip((-1.32 - z) / .2, 0, 1)[..., None]; f = f * (1 - under) + cheek * .62 * under
    if sat != 1: g = f.mean(2, keepdims=True); f = g + (f - g) * sat
    if tone is not None: f = f * np.asarray(tone)
    f = f * gain; p = Pic(size, size); p.a[..., :3] = np.clip(f, 0, 1); ck = cheek.mean() + (cheek - cheek.mean()) * sat; p.cheek = np.clip(ck * (1 if tone is None else np.asarray(tone)) * gain, 0, 1); p.ang = ang; p.z = z; p.xh = headx(ang, z); return p
def at(p, x, z): return ((p.xh - x) ** 2, (p.z - z) ** 2)
def blot(p, x, z, rx, rz, col, k=1.0):
    m = ((p.xh - x) / rx) ** 2 + ((p.z - z) / rz) ** 2 <= 1; m &= np.abs(p.ang) < 75; return p.mask(m, col, k)
def soft(p, x, z, rx, rz, col, k=1.0):
    d = ((p.xh - x) / rx) ** 2 + ((p.z - z) / rz) ** 2; return p.mask(np.clip(1.4 - d, 0, 1) * (np.abs(p.ang) < 75), col, k)
def blink(p):
    q = clone(p); c = p.cheek
    for s in (-1, 1): soft(q, s * EX, .02, .30, .17, c * .84, 1); blot(q, s * EX, -.09, .24, .028, c * .28, 1); soft(q, s * EX, .1, .24, .05, c * .66, .6)
    return q
def talk(p, col='#1c0e0a'):
    q = clone(p); c = p.cheek; blot(q, .02, MZ - .04, .235, .115, c * .55); blot(q, .02, MZ - .035, .195, .088, col); blot(q, .02, MZ + .02, .15, .022, '#b8ab90', .8); return q
def clone(p): q = Pic(p.w, p.h); q.a = p.a.copy(); q.ang, q.z, q.xh, q.cheek = p.ang, p.z, p.xh, p.cheek; q.seed = p.seed; return q
def erase(p, brow=True, mouth=True, nose=False):
    c = p.cheek; n = noise(p.w, p.h, 3, 30, 8, 2)[..., None]
    def e(x, z, rx, rz): d = ((p.xh - x) / rx) ** 2 + ((p.z - z) / rz) ** 2; m = np.clip(1.5 - d, 0, 1)[..., None] * (np.abs(p.ang) < 80)[..., None]; p.a[..., :3] = p.a[..., :3] * (1 - m) + c * (.9 + .16 * n) * m
    for s in (-1, 1): e(s * EX, .02, .4, .26); (e(s * EX, .3, .46, .16) if brow else None)
    if mouth: e(0, MZ + .02, .52, .24)
    e(0, -1.25, .3, .24); return p
def shave(p):
    c = p.cheek; n = noise(p.w, p.h, 3, 30, 8, 2)[..., None]
    for x, z, rx, rz in ((0, -.76, .45, .1), (0, -1.22, .24, .2)): d = ((p.xh - x) / rx) ** 2 + ((p.z - z) / rz) ** 2; m = np.clip(1.5 - d, 0, 1)[..., None]; p.a[..., :3] = p.a[..., :3] * (1 - m) + c * (.88 + .16 * n) * m
    return p
def wrinkle(p, k=.5):
    c = p.cheek * .55
    for s in (-1, 1): p.line(64 + s * 17, 68, 64 + s * 25, 86, c, 1.2, k); p.line(64 + s * 24, 60, 64 + s * 34, 63, c, 1, k); p.line(64 + s * 34, 48, 64 + s * 42, 44, c, 1, k); p.line(64 + s * 34, 51, 64 + s * 42, 53, c, 1, k)
    for y in (20, 26, 31): p.line(44, y, 84, y + 1, c, 1, k * .8)
    return p
def dial(cracked=False, size=128, headx=None):
    p = Pic(size, size, '#cfc8b4', 4); j, i = np.mgrid[0:size, 0:size]; ang = ((i + .5) / size * 2 - 1) * AMAX; z = ZHI + (j + .5) / size * (ZLO - ZHI); x = headx(ang, z); d = np.hypot(x, z + .2); f = np.abs(ang) < 80
    p.streak(.06).blotch(.08); p.mask((d < .86) & f, '#8a7a4a').mask((d < .78) & f, '#e4dec8')
    for a in range(12): t = a / 12 * 6.283; p.mask((np.hypot(x - np.sin(t) * .64, z + .2 - np.cos(t) * .64) < (.07 if a % 3 == 0 else .04)) & f, '#1a1612')
    def hand(t, L, w): u = np.clip(x * np.sin(t) + (z + .2) * np.cos(t), 0, L); p.mask((np.hypot(x - u * np.sin(t), z + .2 - u * np.cos(t)) < w) & f, '#1a1612')
    hand(1.58, .4, .04); hand(.42, .58, .03); p.mask((d < .06) & f, '#a01818')
    if cracked:
        for a, b in (((-.5, .5), (.1, -.1)), ((.1, -.1), (.6, -.5)), ((.1, -.1), (-.3, -.8)), ((.1, -.1), (.5, .5))): dx, dz = b[0] - a[0], b[1] - a[1]; u = np.clip(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1); p.mask((np.hypot(x - a[0] - u * dx, z - a[1] - u * dz) < .022) & f, '#2a2420')
    p.cheek = hexc('#cfc8b4'); return p

# ---------- clothes ----------
def folds(p, k=.2, waist=None):
    r = p.r; W, H = p.w, p.h
    for i in range(9): x = r.random() * W; y = r.random() * H; L = H * (.12 + r.random() * .2); dx = (r.random() - .5) * W * .3; p.line(x, y, x + dx, y + L, p.a[int(y) % H, int(x) % W, :3] * (.6 if i % 3 else 1.25), 1.5 + r.random() * 1.5, k * 1.6)
    return p.streak(k * .5).vstreak(k * .3)
def cloth(w, h, col, seed=1, k=.2): p = Pic(w, h, col, seed); p.grain(.05); return folds(p, k)
def plaid(w, h, seed=1, a='#2f5a34', dark='#142414', lite='#5a8a4a'):
    p = Pic(w, h, a, seed); s = 16
    for i in range(0, w, s): p.rect(i, 0, i + 8, h, dark, .5); p.rect(i + 11, 0, i + 12, h, lite, .5)
    for j in range(0, h, s): p.rect(0, j, w, j + 8, dark, .5); p.rect(0, j + 11, w, j + 12, lite, .5)
    return folds(p, .16)
def knit(w, h, col, seed=1): p = Pic(w, h, col, seed); p.mul(np.where(p.X % 4 < 1, .72, 1.0)).mul(np.where(p.Y % 3 < 1, .9, 1.0)); return folds(p, .14)
def denim(w, h, col='#2c3648', seed=1): p = Pic(w, h, col, seed); p.mul(np.where((p.X + p.Y) % 3 < 1, 1.12, .97)); folds(p, .22); p.mul(1 + .25 * np.exp(-((p.X / w - .5) ** 2) * 30)); return p
def hair(w, h, col, seed=1): p = Pic(w, h, col, seed); p.mul(.62 + .76 * noise(w, h, w // 3, 3, seed + 3, 3)); p.streak(.06); return p
def skin(w, h, c, seed=1): p = Pic(w, h, c * .95, seed); return p.streak(.12).blotch(.1).grain(.03)

def torso(kind, w=128, h=128, o={}):
    """u: 0 = back, .5 = front centre; v: 0 = collar, 1 = hem"""
    col = o.get('col', '#8a8a8a'); sd = o.get('seed', 1); c = w // 2
    if kind == 'flannel':
        p = plaid(w, h, sd); p.rect(c - 9, 0, c + 9, h, '#8e897c'); m = np.abs(p.X - c) < 9; p.mul(np.where(m, .82 + .25 * noise(w, h, 20, 6, 3, 2), 1)); p.rect(c - 11, 0, c - 8, h, '#142414').rect(c + 8, 0, c + 11, h, '#142414').rect(c - 13, 0, c - 11, h, '#35582f').rect(c + 11, 0, c + 13, h, '#4a7a44')
        for y in range(18, h, 22): p.ell(c + 14, y, 1.4, 1.4, '#c8c0a0')
        p.rect(c + 24, 34, c + 42, 36, '#142414').rect(c + 24, 36, c + 25, 56, '#142414', .7).rect(c + 41, 36, c + 42, 56, '#142414', .7)
    elif kind == 'shirt':
        p = cloth(w, h, col, sd, .16); d = hexc(col); p.rect(c - 3, 0, c - 2, h, d * .6).rect(c + 3, 0, c + 4, h, d * .7)
        for y in range(12, h, 16): p.ell(c, y, 1.4, 1.4, o.get('btn', '#d8d2c0'))
        if o.get('pocket', 1): p.rect(c + 20, 34, c + 38, 36, d * .6).rect(c + 20, 36, c + 21, 54, d * .7).rect(c + 37, 36, c + 38, 54, d * .7).rect(c + 20, 54, c + 38, 55, d * .6)
        if o.get('tie'): p.rect(c - 4, 0, c + 4, h, o['tie']).rect(c - 3, 0, c - 2, h, hexc(o['tie']) * 1.8, .5)
        if o.get('badge'): p.rect(c + 20, 40, c + 34, 48, o['badge']).rect(c + 22, 42, c + 32, 46, hexc(o['badge']) * .5 + .3)
        if o.get('yoke'): p.rect(0, 14, w, 16, d * .6)
    elif kind == 'cardigan':
        p = knit(w, h, col, sd); u = np.clip(p.Y / (h * .55), 0, 1); m = np.abs(p.X - c) < 16 * (1 - u) + 1; p.mask(m, '#b8ac88'); p.mask((np.abs(np.abs(p.X - c) - 16 * (1 - u) - 2) < 2), hexc(col) * .6); p.rect(c - 1, int(h * .55), c + 1, h, hexc(col) * .45)
        for y in range(int(h * .6), h, 14): p.ell(c + 3, y, 1.8, 1.8, '#2a1c10')
    elif kind == 'dress':
        p = cloth(w, h, col, sd, .2); d = hexc(col); p.rect(0, h - 10, w, h - 7, d * .55); p.vstreak(.08)
        for y in range(12, h - 14, 14): p.ell(c, y, 1.5, 1.5, o.get('btn', '#e8e0d0'))
        for s in (-1, 1): p.line(c + s * 20, h - 10, c + s * 14, h * .45, d * .65, 1.2, .8)
        if o.get('collar'): u = np.clip(p.Y / 22, 0, 1); p.mask((p.Y < 20 + 3 * np.sin(p.X * .8)) , o['collar']); p.mask(np.abs(p.Y - 20 - 3 * np.sin(p.X * .8)) < 1, hexc(o['collar']) * .6)
    elif kind == 'blouse':
        p = cloth(w, h, col, sd, .22); d = hexc(col); p.mask(np.abs(p.X - c) < np.clip(14 - p.Y * .5, 0, 20), o.get('skin', hexc('#c0906a'))); p.mask((np.abs(np.abs(p.X - c) - np.clip(14 - p.Y * .5, 0, 20)) < 1.6) & (p.Y < 30), d * 1.35)
        for y in range(32, h, 14): p.ell(c, y, 1.4, 1.4, '#e0d8e0')
    elif kind == 'suit':
        p = cloth(w, h, col, sd, .1); d = hexc(col); u = np.clip(p.Y / (h * .5), 0, 1); m = np.abs(p.X - c) < 15 * (1 - u); p.mask(m, o.get('shirt', '#b8b4a8')); p.mask((np.abs(p.X - c) < 3.2) & m, o.get('tie', '#141414')); p.mask((np.abs(np.abs(p.X - c) - 15 * (1 - u) - 3) < 3) & (p.Y < h * .52), d * 1.5); p.rect(c, int(h * .5), c + 1, h, d * .4); [p.ell(c + 3, y, 1.6, 1.6, d * .3) for y in (int(h * .56), int(h * .7))]
    elif kind == 'robe':
        p = cloth(w, h, col, sd, .14); p.vstreak(.25); p.rect(c - 1, 0, c + 1, h, hexc(col) * .5); p.mask(np.abs(p.X - c) < np.clip(10 - p.Y * .5, 0, 20), '#c8c4b8')
    elif kind == 'pajama':
        p = cloth(w, h, col, sd, .16); p.mul(np.where(p.X % 10 < 1.5, .78, 1)); p.rect(c - 2, 0, c + 2, h, hexc(col) * 1.15); [p.ell(c, y, 1.7, 1.7, '#e8e8f0') for y in range(14, h, 18)]
    elif kind == 'uniform':
        p = cloth(w, h, col, sd, .14); d = hexc(col); p.rect(c - 1, 0, c + 1, h, d * .5); [p.ell(c, y, 1.5, 1.5, '#c8b050') for y in range(12, h, 16)]
        for s in (-1, 1): p.rect(c + s * 28 - 9, 34, c + s * 28 + 9, 37, d * .55).rect(c + s * 28 - 9, 37, c + s * 28 + 9, 54, d * 1.12)
        p.ell(c + 28, 28, 5, 5, o.get('badge', '#d0b850')).rect(c - 36, 28, c - 20, 31, '#d8d0b0')
        if o.get('tie'): p.rect(c - 3, 0, c + 3, 70, o['tie'])
    elif kind == 'jumpsuit':
        p = cloth(w, h, col, sd, .16); text(p, c - 40, 32, o.get('num', '4471'), '#1a1a1a', 1); p.rect(c - 1, 0, c + 1, h, hexc(col) * .55)
    elif kind == 'tee':
        p = cloth(w, h, col, sd, .16); p.rect(0, 0, w, 5, hexc(col) * .7)
        if o.get('print'): text(p, c, 40, o['print'], '#e8e0c8', 2, center=True)
    v = p.Y / h; p.mul(1.04 - .22 * v); p.mul(1 - .22 * np.exp(-(((p.X / w - .25) / .06) ** 2)) - .22 * np.exp(-(((p.X / w - .75) / .06) ** 2))); 
    if o.get('belt'): p.rect(0, h - 7, w, h, o['belt']).rect(c - 5, h - 7, c + 5, h, '#a89048').rect(c - 3, h - 5, c + 3, h - 2, o['belt'])
    return p
