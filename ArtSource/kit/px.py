"""Small painting kit: numpy pictures, noise, palettes, PNG files. Everything is drawn here; nothing is downloaded."""
import numpy as np, zlib, struct, os

def rng(seed): return np.random.default_rng(seed)
def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float) / 255.0

def save_png(path, a):
    a = np.clip(np.asarray(a, float), 0, 1)
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    h, w, c = a.shape; b = (a * 255 + .5).astype(np.uint8)
    raw = b''.join(b'\0' + b[y].tobytes() for y in range(h))
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))

def noise(w, h, cx, cy, seed, octs=1, fall=.5):
    """tileable value noise in 0..1; cx, cy = cells across"""
    out = np.zeros((h, w)); amp = 1; tot = 0; r = rng(seed)
    for o in range(octs):
        gx, gy = max(1, int(cx * 2**o)), max(1, int(cy * 2**o)); g = r.random((gy, gx))
        x = np.arange(w) / w * gx; y = np.arange(h) / h * gy
        x0 = x.astype(int); y0 = y.astype(int); fx = x - x0; fy = y - y0
        fx = fx * fx * (3 - 2 * fx); fy = (fy * fy * (3 - 2 * fy))[:, None]
        a = g[y0 % gy][:, x0 % gx]; b = g[y0 % gy][:, (x0 + 1) % gx]; c = g[(y0 + 1) % gy][:, x0 % gx]; d = g[(y0 + 1) % gy][:, (x0 + 1) % gx]
        out += amp * ((a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy); tot += amp; amp *= fall
    return out / tot

class Pic:
    def __init__(s, w, h, col='#808080', seed=1):
        s.w, s.h = w, h; s.a = np.ones((h, w, 4)); s.a[..., :3] = hexc(col) if isinstance(col, str) else col; s.r = rng(seed); s.seed = seed
        s.Y, s.X = np.mgrid[0:h, 0:w]
    def rect(s, x0, y0, x1, y1, col, k=1.0):
        x0, x1 = max(0, int(round(x0))), min(s.w, int(round(x1))); y0, y1 = max(0, int(round(y0))), min(s.h, int(round(y1)))
        if x1 > x0 and y1 > y0: c = hexc(col) if isinstance(col, str) else np.asarray(col); s.a[y0:y1, x0:x1, :3] += (c - s.a[y0:y1, x0:x1, :3]) * k
        return s
    def mask(s, m, col, k=1.0):
        c = hexc(col) if isinstance(col, str) else np.asarray(col); m = np.asarray(m, float)[..., None] * k; s.a[..., :3] += (c - s.a[..., :3]) * m; return s
    def ell(s, cx, cy, rx, ry, col, k=1.0): return s.mask(((s.X + .5 - cx) / rx) ** 2 + ((s.Y + .5 - cy) / ry) ** 2 <= 1, col, k)
    def line(s, x0, y0, x1, y1, col, t=1.0, k=1.0):
        dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy + 1e-9; u = np.clip(((s.X + .5 - x0) * dx + (s.Y + .5 - y0) * dy) / L, 0, 1)
        return s.mask(np.hypot(s.X + .5 - x0 - u * dx, s.Y + .5 - y0 - u * dy) <= t / 2 + .15, col, k)
    def mul(s, f): f = np.asarray(f, float); s.a[..., :3] *= f[..., None] if f.ndim == 2 else f; return s
    def add(s, f): f = np.asarray(f, float); s.a[..., :3] += f[..., None] if f.ndim == 2 else f; return s
    def grain(s, k=.06, seed=0): return s.mul(1 + (rng(s.seed * 7 + seed).random((s.h, s.w)) - .5) * 2 * k)
    def streak(s, k=.12, cx=3, cy=None, seed=3, octs=2):
        """horizontal brush streaks, the look of the concept art"""
        return s.mul(1 + (noise(s.w, s.h, cx, cy or s.h // 3, s.seed * 13 + seed, octs) - .5) * 2 * k)
    def vstreak(s, k=.12, cy=2, cx=None, seed=5, octs=2): return s.mul(1 + (noise(s.w, s.h, cx or s.w // 3, cy, s.seed * 17 + seed, octs) - .5) * 2 * k)
    def blotch(s, k=.15, c=4, seed=9, octs=3): return s.mul(1 + (noise(s.w, s.h, c, c, s.seed * 19 + seed, octs) - .5) * 2 * k)
    def stain(s, col, k=.5, c=4, lo=.55, seed=11): n = noise(s.w, s.h, c, c, s.seed * 23 + seed, 3); return s.mask(np.clip((n - lo) / (1 - lo) * 2.2, 0, 1), col, k)
    def alpha(s, m): s.a[..., 3] = np.asarray(m, float); return s
    def quant(s, n=24, bits=5):
        """squeeze into a small palette, like a 4/8-bit console texture"""
        p = s.a[..., :3].reshape(-1, 3); r = rng(5); u = np.unique((p * 31).round() / 31, axis=0)
        if len(u) > n:
            c = u[r.choice(len(u), n, replace=False)]; sub = p[r.choice(len(p), min(len(p), 5000), replace=False)]
            for _ in range(10):
                k = ((sub[:, None] - c[None]) ** 2).sum(2).argmin(1)
                for i in range(n):
                    q = sub[k == i]
                    if len(q): c[i] = q.mean(0)
            idx = np.concatenate([((p[i:i + 8192, None] - c[None]) ** 2).sum(2).argmin(1) for i in range(0, len(p), 8192)])
            s.a[..., :3] = c[idx].reshape(s.h, s.w, 3)
        m = 2 ** bits - 1; s.a[..., :3] = (np.clip(s.a[..., :3], 0, 1) * m).round() / m; return s
    def save(s, d, name, n=24, alpha=False, q=True):
        if q: s.quant(n)
        save_png(os.path.join(d, name + '.png'), s.a if alpha else s.a[..., :3])

# 5x7 capitals and digits for signs; the HUD font lives in font.py
F57 = {}
def _f(s):
    for part in s.strip().split('\n'):
        k, v = part.split(' ', 1); F57[k] = [int(x, 16) for x in v.split()]
_f("""A 0E 11 11 1F 11 11 11
B 1E 11 11 1E 11 11 1E
C 0E 11 10 10 10 11 0E
D 1E 11 11 11 11 11 1E
E 1F 10 10 1E 10 10 1F
F 1F 10 10 1E 10 10 10
G 0E 11 10 17 11 11 0F
H 11 11 11 1F 11 11 11
I 0E 04 04 04 04 04 0E
J 07 02 02 02 02 12 0C
K 11 12 14 18 14 12 11
L 10 10 10 10 10 10 1F
M 11 1B 15 15 11 11 11
N 11 19 15 13 11 11 11
O 0E 11 11 11 11 11 0E
P 1E 11 11 1E 10 10 10
Q 0E 11 11 11 15 12 0D
R 1E 11 11 1E 14 12 11
S 0F 10 10 0E 01 01 1E
T 1F 04 04 04 04 04 04
U 11 11 11 11 11 11 0E
V 11 11 11 11 11 0A 04
W 11 11 11 15 15 1B 11
X 11 11 0A 04 0A 11 11
Y 11 11 0A 04 04 04 04
Z 1F 01 02 04 08 10 1F
0 0E 11 13 15 19 11 0E
1 04 0C 04 04 04 04 0E
2 0E 11 01 06 08 10 1F
3 0E 11 01 06 01 11 0E
4 02 06 0A 12 1F 02 02
5 1F 10 1E 01 01 11 0E
6 06 08 10 1E 11 11 0E
7 1F 01 02 04 08 08 08
8 0E 11 11 0E 11 11 0E
9 0E 11 11 0F 01 02 0C
. 00 00 00 00 00 0C 0C
, 00 00 00 00 0C 04 08
: 00 0C 0C 00 0C 0C 00
- 00 00 00 1F 00 00 00
' 0C 04 08 00 00 00 00
! 04 04 04 04 04 00 04
? 0E 11 01 06 04 00 04
/ 01 01 02 04 08 10 10
& 0C 12 14 08 15 12 0D
$ 04 0F 14 0E 05 1E 04
% 18 19 02 04 08 13 03
# 0A 0A 1F 0A 1F 0A 0A
+ 00 04 04 1F 04 04 00
( 02 04 08 08 08 04 02
) 08 04 02 02 02 04 08""")
def text(p, x, y, s, col, sc=1, gap=1, k=1.0, center=False):
    if center: x = x - (len(s) * (5 + gap) - gap) * sc / 2
    x = int(round(x)); y = int(round(y)); c = hexc(col) if isinstance(col, str) else col
    for ch in s.upper():
        for j, row in enumerate(F57.get(ch, [0] * 7)):
            for i in range(5):
                if row >> (4 - i) & 1: p.rect(x + i * sc, y + j * sc, x + (i + 1) * sc, y + (j + 1) * sc, c, k)
        x += (5 + gap) * sc
    return p
