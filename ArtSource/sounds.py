"""Every sound in the game, made from sums of waves and filtered noise. Nothing is recorded or downloaded.
blender --background --python sounds.py -- [group ...]     groups: body house world voices dream ui loops amb music1 music2 music3
One lullaby runs through all the music: a music box on the title, a reed organ in the red town, a warm major key at the good end."""
import numpy as np, os, sys, wave, zlib
SR = 22050; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'Assets/_Game/Audio'); PI2 = 2 * np.pi
R = np.random.default_rng(1); rnd = lambda a, b: a + (b - a) * R.random()

# ---------- the kit ----------
def T(d): return np.arange(int(d * SR)) / SR
def white(d): return R.standard_normal(int(d * SR)) * .35
def pink(d):
    n = int(d * SR); X = np.fft.rfft(R.standard_normal(n)); f = np.arange(len(X)); f[0] = 1; x = np.fft.irfft(X / np.sqrt(f), n); return x / (np.abs(x).max() + 1e-9) * .8
def biquad(kind, f, q, w):
    w0 = PI2 * min(f, SR * .49) / SR; c, a = np.cos(w0), np.sin(w0) / (2 * q); z = np.exp(-1j * w)
    b = {'lp': ((1 - c) / 2, 1 - c, (1 - c) / 2), 'hp': ((1 + c) / 2, -(1 + c), (1 + c) / 2), 'bp': (a, 0, -a)}[kind]; return (b[0] + b[1] * z + b[2] * z * z) / ((1 + a) - 2 * c * z + (1 - a) * z * z)
def flt(x, kind, f, q=.7, loop=False):
    """a steady filter; with loop the end runs into the beginning"""
    n = len(x); m = n if loop else n + SR // 4; X = np.fft.rfft(x, m); return np.fft.irfft(X * biquad(kind, f, q, np.linspace(0, np.pi, len(X))), m)[:n]
def sweep(x, kind, fs, q=.7, k=9, loop=False):
    """a filter that moves: fs is a curve in Hz over the length of x"""
    fs = np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, len(fs)), fs); L = np.log(np.clip(fs, 20, SR * .48)); g = np.linspace(L.min(), L.max() + 1e-6, k); p = (L - g[0]) / (g[1] - g[0]); out = np.zeros(len(x))
    for i in range(k): out += flt(x, kind, np.exp(g[i]), q, loop) * np.clip(1 - np.abs(p - i), 0, 1)
    return out
def env(n, a=.005, d=None):
    """fast rise, exponential fall"""
    t = np.arange(n) / SR; d = d or n / SR - a; e = np.where(t < a, t / max(a, 1e-4), np.exp(-(t - a) / d * 5.5)); f = min(n, 110); e[-f:] *= np.linspace(1, 0, f); return e
def swell(n, a, r):
    t = np.arange(n) / n; e = np.clip(t / a, 0, 1) * np.clip((1 - t) / r, 0, 1); return e * e * (3 - 2 * e)
_tab = {}
def osc(kind, f, d=None, det=0, ph=None):
    """f: Hz, or a curve of Hz over d seconds. Harmonics stop below the limit, so nothing folds back."""
    n = int(d * SR) if d else len(f); f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), f) if hasattr(f, '__len__') else np.full(n, float(f)); f = f * 2 ** (det / 1200); p = np.cumsum(f) / SR + (R.random() if ph is None else ph)
    if kind == 'sin': return np.sin(PI2 * p)
    H = max(1, int(SR * .45 / f.max())); H = min(H, 160); key = (kind, H)
    if key not in _tab:
        x = np.arange(2049) / 2048 * PI2; h = np.arange(1, H + 1); a = {'saw': 2 / np.pi / h, 'sq': np.where(h % 2, 4 / np.pi / h, 0), 'tri': np.where(h % 2, 8 / np.pi ** 2 / h ** 2 * np.where(h % 4 == 1, 1, -1), 0)}[kind] * np.cos(h / (H + 1) * np.pi / 2) ** 2; _tab[key] = (np.sin(np.outer(x, h)) * a).sum(1)
    q = (p % 1) * 2048; i = q.astype(int); return _tab[key][i] + (_tab[key][i + 1] - _tab[key][i]) * (q - i)
def tone(f, d, v=1, kind='sin', a=.005, to=None): x = osc(kind, [f, to] if to else f, d + a, ph=0); return x * env(len(x), a, d) * v
def burst(d, kind, f, q=.7, v=1, a=.004): x = flt(white(a + d + .02), kind, f, q); return x * env(len(x), a, d) * v * 2.2
def mix(d, *parts):
    """parts: (seconds, sound[, gain])"""
    o = np.zeros(int(d * SR))
    for p in parts:
        i = max(0, int(p[0] * SR)); x = p[1] * (p[2] if len(p) > 2 else 1); m = min(len(x), len(o) - i)
        if m > 0: o[i:i + m] += x[:m]
    return o
FORM = dict(ah=[(800, 1, 6), (1150, .6, 7), (2900, .25, 8)], ee=[(300, 1, 6), (2300, .5, 8), (3000, .3, 8)], oo=[(350, 1, 6), (700, .4, 7), (2400, .1, 8)], eh=[(530, 1, 6), (1840, .5, 8), (2500, .25, 8)], uh=[(640, 1, 6), (1190, .5, 7), (2390, .2, 8)])
def voiced(fs, d, vowel, vib=6, breath=.05):
    n = int(d * SR); f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(fs)), fs); f = f * (1 + .018 * np.sin(PI2 * vib * T(d)[:n]) + .01 * np.cumsum(R.standard_normal(n)) / np.sqrt(n)); x = osc('saw', f) + white(d)[:n] * breath * 4; return sum(flt(x, 'bp', ff, q) * a for ff, a, q in FORM[vowel]) * 2.4 * swell(n, .12, .22)
def modes(d, ms, v=1):
    """a struck thing: a few partials, each with its own ring: (Hz, level, seconds)"""
    t = T(d); return sum(np.sin(PI2 * f * t + R.random() * 6) * a * np.exp(-t / r) for f, a, r in ms) * np.clip(t / .0012, 0, 1) * v
def hall(x, sec=1.6, wet=.3, cut=3500, loop=False, stereo=False, pre=.012):
    """the room: noise that dies away, laid over the sound"""
    n = len(x); m = n if loop else n + int(sec * SR); k = int(min(sec * SR, m)); t = np.arange(k) / SR; X = np.fft.rfft(x, m); outs = []
    for _ in range(2 if stereo else 1):
        h = R.standard_normal(k) * np.exp(-t / sec * 6.2) * np.clip(t / .004, 0, 1); h = np.concatenate([np.zeros(int(pre * SR)), h])[:m]; h /= np.sqrt((h * h).sum()) + 1e-9; H = np.fft.rfft(h, m); w = np.linspace(0, np.pi, len(H)); outs.append(np.fft.irfft(X * H * biquad('lp', cut, .6, w) * biquad('hp', 120, .7, w), m)[:n if loop else m])
    d = x if loop else np.pad(x, (0, m - n)); return np.stack([d + o * wet for o in outs], 1) if stereo else d + outs[0] * wet
def save(name, x, peak=.9, rms=None):
    x = np.asarray(x, float); x = x - x.mean(0)
    k = rms / (np.sqrt((x * x).mean()) + 1e-9) if rms else peak / (np.abs(x).max() + 1e-9); x = x * k; x = np.where(np.abs(x) > .8, np.sign(x) * (.8 + .19 * np.tanh((np.abs(x) - .8) / .19)), x)
    os.makedirs(OUT, exist_ok=True); w = wave.open(os.path.join(OUT, name + '.wav'), 'wb'); w.setnchannels(x.shape[1] if x.ndim > 1 else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
def many(name, n, f, peak=.9):
    global R
    for i in range(n): R = np.random.default_rng(zlib.crc32(name.encode()) % 99991 + i * 17); save('%s_%d' % (name, i + 1) if n > 1 else name, f(), peak)
fade = lambda x, a=.004, r=.01: x * np.minimum(1, np.minimum(np.arange(len(x)) / (a * SR), np.arange(len(x))[::-1] / (r * SR)))

# ---------- steps, hands, breath ----------
def body():
    wood = lambda: mix(.34, (0, burst(.05, 'lp', rnd(260, 380), 1, .8)), (0, modes(.3, [(rnd(95, 120), .5, .05), (rnd(210, 260), .25, .035), (rnd(480, 560), .10, .02)])), (rnd(.055, .08), burst(.035, 'lp', rnd(500, 800), 1, .28)), (.01, burst(.02, 'bp', rnd(1500, 2200), 2, .07)))
    many('step_wood', 6, wood, .8)
    many('step_hard', 6, lambda: mix(.26, (0, burst(.018, 'hp', 1800, .8, .30, .001)), (0, burst(.05, 'lp', rnd(340, 460), 1, .7)), (rnd(.06, .085), burst(.03, 'bp', rnd(900, 1500), .8, .22)), (rnd(.02, .12), burst(.016, 'bp', rnd(3000, 4200), 2, .10, .001))), .75)
    many('step_grass', 6, lambda: mix(.36, (0, burst(.10, 'bp', rnd(1700, 2700), .8, .5, .02)), (0, burst(.05, 'lp', 250, 1, .6)), *[(rnd(.01, .2), burst(.012, 'hp', rnd(3600, 6200), 1, rnd(.1, .3), .001)) for _ in range(9)]), .7)
    many('step_leaves', 6, lambda: mix(.48, (0, burst(.14, 'bp', rnd(2000, 3200), .7, .55, .02)), (0, burst(.05, 'lp', 230, 1, .6)), *[(rnd(.0, .32), burst(rnd(.006, .02), 'bp', rnd(2600, 6800), 1.4, rnd(.15, .6), .001)) for _ in range(20)]), .8)
    many('heart', 1, lambda: mix(.7, (0, tone(62, .17, 1, to=38)), (0, burst(.03, 'lp', 300, 1, .3)), (.24, tone(56, .15, .7, to=35)), (.24, burst(.03, 'lp', 250, 1, .2))), .95)
    many('chew', 4, lambda: mix(.42, (0, burst(.07, 'lp', rnd(500, 800), 1.4, .8, .012)), (.02, burst(.03, 'bp', rnd(1500, 2400), 2, .25)), (rnd(.18, .24), burst(.08, 'lp', rnd(360, 560), 1.4, .6, .015)), *[(rnd(.02, .3), burst(.008, 'bp', rnd(1800, 3800), 3, .3, .001)) for _ in range(6)]), .6)
    many('gag', 2, lambda: mix(.7, (0, voiced([150, 125, 88], .38, 'oo', 8, .4)), (.04, burst(.22, 'lp', 340, 1, .5, .03)), (.4, burst(.14, 'bp', 700, 1.2, .25, .03))), .7)
    many('scream', 1, lambda: hall(flt(mix(3.0, (0, voiced([500, 720, 770, 740, 640], 1.6, 'ah', 6.5, .25)), (1.45, voiced([650, 700, 600, 470, 360], 1.3, 'ah', 7, .3), .8)), 'lp', 1500), 1.4, .5, 1400), .8)
    many('shout', 2, lambda: hall(flt(mix(1.4, (0, voiced([rnd(170, 200), 215, 165], .42, 'ah', 5, .3)), (rnd(.46, .56), voiced([200, 225, 150], .5, 'eh', 5, .3))), 'lp', 1900), .8, .35, 1600), .8)
    many('laugh', 2, laugh, .7); many('whisper', 5, whisper, .7)
def laugh():
    o = np.zeros(int(3.2 * SR))
    for v in range(16):
        f0, rate, t0, n = rnd(130, 310), rnd(.13, .19), rnd(0, .5), R.integers(3, 8); vw = ['ah', 'eh', 'uh'][R.integers(3)]
        for i in range(n): x = voiced([f0 * 1.05, f0 * .86], rnd(.07, .11), vw, 5, .5) * (1 - i / (n + 2)); j = int((t0 + i * rate) * SR); o[j:j + len(x)] += x[:max(0, len(o) - j)] * rnd(.5, 1)
    c = sweep(pink(3.2), 'bp', [1500, 2000, 1300], .7) * swell(len(o), .1, .6); return flt(flt(o + c * .8, 'lp', 3000), 'hp', 320)
VOW = [(730, 1090), (270, 2290), (300, 870), (530, 1840), (660, 1720), (400, 2000)]
def whisper():
    parts, at = [], .02
    for i in range(int(R.integers(7, 12))):
        d = rnd(.09, .2); a, b = VOW[R.integers(6)]; x = white(d); x = flt(x, 'bp', a * rnd(.9, 1.1), 7) * 1.6 + flt(x, 'bp', b * rnd(.9, 1.1), 8) * 1.3 + flt(x, 'hp', 4200) * .05; parts.append((at, x * swell(len(x), .25, .5)))
        if R.random() < .45: parts.append((at + d * .7, burst(.07, 'hp', 5200, 1, .16, .02)))
        at += d + rnd(.02, .09)
    return mix(at + .3, *parts)

# ---------- the house, the shop, the chores ----------
def creak():
    d = rnd(.8, 1.5); n = int(d * SR); f = rnd(48, 85) * (1 + .5 * np.sin(np.linspace(0, rnd(4, 9), 18) + R.random() * 6) * np.linspace(.1, 1, 18) + R.random(18) * .25); x = osc('saw', f, d) * (.6 + .4 * R.random(n)); x = flt(x, 'bp', 1050, 2.5) + flt(x, 'bp', 520, 3) * .9 + flt(x, 'bp', 2300, 4) * .35; return x * swell(n, .15, .35)
def house():
    many('creak', 5, creak, .6)
    many('thud', 3, lambda: mix(.9, (0, burst(.35, 'lp', 130, 1, 1)), (0, tone(58, .55, .8, to=30)), (0, burst(.05, 'lp', 900, 1, .3, .001)), (0, modes(.4, [(143, .2, .08), (211, .1, .05)]))), .95)
    many('click', 3, lambda: mix(.12, (0, burst(.010, 'hp', 1900, 1, .8, .001)), (0, modes(.05, [(rnd(1700, 2000), .25, .008), (3400, .1, .004)])), (rnd(.035, .05), burst(.008, 'bp', 2600, 1.5, .35, .001))), .7)
    many('clink', 5, lambda: mix(.5, (0, modes(.5, [(f := rnd(2100, 2800), .6, .09), (f * 1.48, .3, .06), (f * 2.7, .18, .03), (f * .52, .12, .05)])), (0, burst(.006, 'hp', 4000, 1, .2, .001))), .5)
    many('tick', 1, lambda: mix(.09, (0, burst(.010, 'bp', 2700, 3, .9, .001)), (0, modes(.05, [(1900, .25, .008), (4200, .15, .004)])), (.012, burst(.02, 'lp', 700, 1, .15, .001))), .8)
    many('pour', 2, lambda: (lambda x: x * swell(len(x), .12, .2))(sweep(white(.9), 'bp', [1800, 2600, 3600], 3) + sweep(white(.9), 'bp', [500, 800, 1300], 4) * .7), .55)
    many('hiss', 1, lambda: (lambda x: x * env(len(x), .02, 1.0))(sweep(white(1.2), 'hp', [3800, 1700], .7) + sweep(white(1.2), 'bp', [5200, 1800], 1) * .6), .6)
    many('beep', 1, lambda: fade(flt(osc('sq', 1000, .35), 'lp', 3500), .003, .02), .35)
    many('buzz', 1, lambda: fade(flt(osc('saw', 110, .22) + osc('sq', 111, .22) * .5, 'lp', 1400), .004, .04), .5)
    many('ding', 1, lambda: hall(mix(1.5, (0, modes(1.2, [(1320, .8, .30), (3643, .12, .07), (2640, .1, .12)])), (.18, modes(1.3, [(990, .8, .38), (2732, .12, .08)]))), .5, .15), .5)
    many('shutter', 1, lambda: mix(1.1, (0, burst(.014, 'hp', 2600, 1, 1, .001)), (.028, burst(.02, 'bp', 1500, 1.4, .7, .001)), (.07, burst(.04, 'bp', 1900, 2, .8, .001)), (.07, modes(.1, [(420, .3, .02), (880, .2, .012)])), (.14, tone(2900, .85, .06, a=.1, to=5600)), (.16, burst(.35, 'bp', 2500, 2, .06, .05))), .85)
    many('rub', 4, lambda: (lambda x: x * swell(len(x), .3, .5))(sweep(white(rnd(.22, .30)), 'bp', [rnd(1300, 1700), rnd(2100, 2700), 1500], .8)), .5)
    rake = lambda: mix(.6, (0, (lambda x: x * swell(len(x), .25, .55))(sweep(white(.38), 'bp', [1700, rnd(2700, 3500), 2100], .7)), 1.2), *[(rnd(.02, .42), burst(.010, 'hp', rnd(3200, 6000), 1, rnd(.3, .8), .001)) for _ in range(16)], *[(.02 + i * .012, modes(.12, [(rnd(1500, 2600), .06, .03)])) for i in range(5)])
    many('rake', 5, rake, .65); many('rakeLate', 2, lambda: np.concatenate([np.zeros(SR // 2), rake()]), .65)
    many('leaf_pile', 2, lambda: mix(1.2, (0, (lambda x: x * env(len(x), .07, .8))(sweep(white(.95), 'bp', [3200, 1300], .7)), 1.2), (0, burst(.2, 'lp', 300, 1, .4, .02)), *[(rnd(0, .8), burst(.013, 'hp', rnd(2800, 6400), 1, rnd(.3, .9), .001)) for _ in range(34)]), .7)
    many('water', 4, lambda: mix(.6, (0, (lambda x: x * swell(len(x), .3, .5))(sweep(white(.5), 'bp', [rnd(800, 1100), rnd(1300, 1900), 1000], 1.8)), 1), *[(rnd(.02, .45), tone(f, rnd(.03, .06), .22, to=f * rnd(1.4, 1.9))) for f in (rnd(700, 1500) for _ in range(5))]), .5)
    many('mop', 4, lambda: mix(.7, (0, (lambda x: x * swell(len(x), .3, .5))(sweep(pink(.6), 'bp', [500, rnd(900, 1300), 600], 1.2)), 2), (.05, (lambda x: x * swell(len(x), .4, .5))(sweep(white(.45), 'bp', [1800, 2600, 1700], 1)), .3)), .5)
    many('brush', 4, lambda: (lambda x: x * swell(len(x), .25, .45) * (.75 + .25 * np.sign(np.sin(PI2 * rnd(38, 52) * np.arange(len(x)) / SR))))(sweep(white(rnd(.17, .24)), 'bp', [2300, rnd(3200, 4200), 2600], 1)), .45)
    many('drag', 4, lambda: mix(.75, (0, (lambda x: x * swell(len(x), .2, .4))(flt(white(.6), 'lp', 420, 1) * 2 + flt(white(.6), 'bp', 1500, 1) * .4), 1), *[(rnd(0, .5), burst(.02, 'lp', rnd(300, 900), 2, .5)) for _ in range(7)], (rnd(.1, .3), tone(rnd(1400, 1900), .16, .035, a=.03, to=rnd(1200, 1500)))), .7)
    many('drag_heavy', 3, lambda: mix(1.1, (0, (lambda x: x * swell(len(x), .25, .4) * (1 + .5 * np.sin(PI2 * 9 * np.arange(len(x)) / SR + R.random() * 6)))(flt(white(.95), 'lp', 230, 1) * 3 + flt(white(.95), 'bp', 800, .8) * .35), 1), (rnd(.6, .75), burst(.10, 'lp', 160, 1, .8))), .8)
    many('dumpster', 1, lambda: hall(mix(2.4, (0, burst(.30, 'lp', 260, 1, 1)), (0, modes(2.2, [(71, .8, .30), (118, .5, .35), (187, .4, .5), (263, .3, .6), (402, .22, .5), (611, .16, .4), (933, .1, .25)])), (.17, burst(.08, 'lp', 700, 1, .5)), (.17, modes(1.2, [(155, .3, .2), (330, .2, .25)]))), 1.0, .2), .95)
    many('box', 3, lambda: mix(.4, (0, burst(.09, 'lp', rnd(340, 460), 1, .9)), (0, tone(98, .13, .5, to=68)), (.02, burst(.05, 'bp', 1400, 1, .2)), (rnd(.1, .15), burst(.05, 'lp', 600, 1, .3))), .75)
    many('knock', 2, lambda: mix(1.0, *[(s + rnd(-.012, .012), mix(.2, (0, burst(.03, 'lp', 700, 1, .8, .001)), (0, modes(.18, [(rnd(108, 118), .7, .05), (242, .35, .03), (410, .15, .02)])))) for s in (0, .23, .46)]), .9)
    many('match', 1, lambda: mix(1.5, (0, (lambda x: x * swell(len(x), .1, .4))(sweep(white(.16), 'bp', [1800, 3000], 1.2)), 1.2), (.12, burst(.06, 'hp', 3200, 1, .7, .002)), (.12, (lambda x: x * env(len(x), .06, 1.1))(sweep(pink(1.2), 'lp', [500, 2200, 700], .8)), 1.1), *[(rnd(.2, 1.1), burst(.008, 'hp', 4800, 1, .35, .001)) for _ in range(8)]), .65)
    many('phone_ring', 1, lambda: hall(flt((lambda t: sum(np.sin(PI2 * f * t) * a for f, a in ((1180, 1), (1420, .8), (2950, .25), (3560, .15), (590, .2))) * (.5 + .5 * np.clip(np.sin(PI2 * 20 * t) * 3, -1, 1)) * swell(len(t), .02, .06))(T(1.7)), 'lp', 3400), .7, .25), .6)
    many('door_open', 3, lambda: mix(1.1, (0, burst(.015, 'bp', 1900, 2, .6, .001)), (.01, modes(.1, [(rnd(300, 380), .4, .02), (760, .2, .012)])), (.08, creak()[:int(.75 * SR)], .5), (.06, (lambda x: x * swell(len(x), .3, .5))(flt(pink(.6), 'lp', 420)), .5)), .6)
    many('door_close', 3, lambda: mix(.7, (0, (lambda x: x * swell(len(x), .7, .1))(flt(pink(.16), 'lp', 500)), .5), (.14, burst(.10, 'lp', 260, 1, 1, .001)), (.14, modes(.3, [(88, .8, .07), (176, .4, .04), (420, .15, .02)])), (.175, burst(.012, 'bp', 2100, 2, .5, .001))), .8)
    many('bus_door', 1, lambda: mix(1.7, (0, (lambda x: x * env(len(x), .02, .8))(sweep(white(.9), 'bp', [5200, 1700], .8)), 1), (.25, (lambda x: x * swell(len(x), .2, .3))(flt(pink(.9), 'lp', 420)), .8), (1.12, burst(.08, 'lp', 300, 1, 1)), (1.12, modes(.3, [(210, .3, .05), (540, .2, .04), (1310, .1, .03)])), (1.25, burst(.2, 'hp', 3000, .7, .25, .005))), .7)

# ---------- outside ----------
def crow():
    o = []; n = int(R.integers(1, 4)); s = rnd(.3, .42)
    for i in range(n): d = rnd(.2, .28); f = rnd(470, 540); x = voiced([f, f * .9, f * .7], d, 'ah', 24, 1.2); x = np.tanh(x * 2.5) * swell(len(x), .1, .4); o.append((i * s, x))
    return hall(mix(n * s + .2, *o), 1.2, .25)
def world():
    bark = lambda k=1: mix(.22, (0, voiced([330 * k, 390 * k, 240 * k], .15, 'ah', 20, 1.4), 1), (0, burst(.10, 'bp', 700 * k, 2, .5)))
    many('dog', 3, lambda: hall(mix(1.0, (0, bark()), (rnd(.24, .3), bark(.94)), *([(rnd(.6, .7), bark(.9), .8)] if R.random() < .6 else [])), .8, .2, 2500), .7)
    many('crow', 4, crow, .55); many('whine', 2, lambda: mix(1.6, (0, tone(820, .7, .8, 'tri', .12, 1280)), (.7, tone(1220, .7, .7, 'tri', .1, 760))), .35)
    many('bird', 6, lambda: hall(mix(1.0, *[(i * g, tone(f0 * (1 - i * .04) * rnd(.97, 1.03), rnd(.04, .09), .8, a=.008, to=f0 * rnd(1.05, 1.3))) for f0, g in [(rnd(2600, 4400), rnd(.07, .14))] for i in range(int(R.integers(2, 7)))]), .8, .2, 5000), .35)
    many('owl', 2, lambda: hall(mix(2.0, *[(s, tone(f * rnd(.98, 1.02), l, 1, a=.05, to=f * .94) + tone(f * 2, l, .1, a=.05, to=f * 1.88)) for s, f, l in ((0, 360, .4), (.55, 330, .2), (.9, 355, .55))]), 1.8, .4, 1500), .5)
    many('cricket', 4, lambda: (lambda f: mix(.42, *[(i * .085, tone(f, .032, .8, a=.004)) for i in range(int(R.integers(2, 5)))]))(rnd(4000, 4700)), .22)
    many('twig', 4, lambda: mix(.3, (0, burst(.010, 'hp', 2300, 1, .9, .001)), (0, modes(.1, [(rnd(600, 900), .4, .015), (1500, .2, .008)])), (rnd(.02, .06), burst(.03, 'bp', 2600, 1, .3)), (0, burst(.04, 'lp', 500, 1, .4))), .6)
    many('train', 1, lambda: hall(flt(sum(mix(3.4, (0, (lambda x: x * swell(len(x), .2, .3))(osc('saw', [f, f, f * .985], 1.1))), (1.35, (lambda x: x * swell(len(x), .1, .35))(osc('saw', [f, f, f * .97], 1.9)))) for f in (185, 233, 277, 311)), 'lp', 900), 3.0, .8, 900), .5)
    many('bell', 1, lambda: mix(1.6, (0, modes(1.6, [(1750, .7, .28), (4060, .15, .1), (875, .2, .35), (2630, .15, .15)])), (0, burst(.012, 'hp', 3800, 1, .4, .001))), .6)
    many('car_pass', 3, carpass, .5)
def carpass():
    d = rnd(3.6, 5.0); n = int(d * SR); c = np.exp(-((np.linspace(-1, 1, n)) / .33) ** 2); x = sweep(pink(d), 'lp', [350, 700, 1700, 700, 320], .7) * c + osc('saw', [58, 58, 54, 47, 47], d) * c * .06; p = np.linspace(-1, 1, n) * (1 if R.random() < .5 else -1); p = np.tanh(p * 2.2); return np.stack([x * np.sqrt(.5 - .42 * p), x * np.sqrt(.5 + .42 * p)], 1)

# ---------- speech: one short note for every other letter ----------
def voices():
    save('voice_high', fade(flt(osc('tri', 560, .07, ph=0) + flt(osc('saw', 560, .07, ph=0), 'bp', 1500, 3) * .6, 'lp', 3000) * env(int(.07 * SR), .004, .07)), .5); save('voice_low', fade(flt(osc('tri', 240, .08, ph=0) + flt(osc('saw', 240, .08, ph=0), 'bp', 850, 3) * .8, 'lp', 2200) * env(int(.08 * SR), .004, .08)), .55)
    save('voice_radio', fade(flt(flt(osc('sq', 400, .05, ph=0) + white(.05) * .5, 'bp', 1700, 1.2), 'hp', 700) * env(int(.05 * SR), .003, .05)), .45)
    many('voice_visitor', 4, lambda: hall(mix(.5, (0, sum(voiced([f * rnd(.96, 1.04), f * .8], .16, 'uh', 4, .9) * a for f, a in ((92, 1), (97.5, .7), (184, .25))))), .8, .5, 1200), .55)
    many('murmur', 6, lambda: flt(voiced([330, 330 * rnd(.92, 1.1), 330 * rnd(.82, 1)], rnd(.13, .24), ['ah', 'ee', 'oo', 'eh', 'uh'][R.integers(5)], 5, .2), 'lp', 620, .9), .6)
    save('blip', fade(flt(osc('sq', 440, .06, ph=0), 'lp', 3200) * env(int(.06 * SR), .002, .06)), .45); save('blip_soft', tone(440, .5, 1, 'tri', .008), .5)
    many('radio_static', 3, lambda: (lambda x: fade(x * (.6 + .4 * np.clip(np.repeat(R.random(40), len(x) // 40 + 1)[:len(x)] * 1.6, 0, 1)), .01, .06))(flt(white(1.0), 'bp', 2500, .5) * 2 + flt(white(1.0), 'bp', 5200, 3)), .5)
    many('chatter', 3, lambda: flt(flt(mix(1.4, (0, burst(.22, 'bp', 2500, .5, .5, .01)), *[(.24 + i * rnd(.066, .085), np.tanh(voiced([rnd(130, 170)] * 2, .07, ['ah', 'eh', 'ee', 'uh', 'oo'][R.integers(5)], 5, .4) * 4) * .5) for i in range(10)], (1.12, burst(.2, 'bp', 2600, .5, .6, .005))), 'hp', 550), 'lp', 2900) + 0, .5)

# ---------- dreams ----------
def dream():
    many('swell', 3, lambda: (lambda d: (lambda x, t: np.concatenate([x * t ** 2.6, np.zeros(200)]))(sweep(white(d), 'bp', [260, 900, 5000], .6) + sum(osc('sin', f, d) * a for f, a in ((311, .05), (469.9, .04), (739.9, .03))), np.linspace(0, 1, int(d * SR))))(rnd(2.0, 2.8)), .7)
    many('clash', 1, lambda: hall(mix(4.2, (0, tone(74, 2.0, 1.1, to=25)), (0, burst(1.2, 'bp', 650, .6, .55, .002)), (0, burst(2.6, 'hp', 2800, .7, .10, .002)), (0, modes(4.0, [(311.1, .10, 1.3), (469.9, .09, 1.1), (739.9, .08, .9), (1030.8, .05, .7), (1681.1, .03, .5), (155, .1, 1.2)]))), 2.2, .4), .97)
    many('whoosh', 1, lambda: mix(2.4, (0, (lambda x: x * swell(len(x), .5, .45))(sweep(pink(1.9), 'lp', [160, 2400, 1500, 400], .8)), 1.4), (0, tone(50, 1.4, .7, a=.08, to=29)), *[(rnd(.3, 1.9), burst(.02, 'hp', rnd(2400, 4400), 1, .25, .001)) for _ in range(22)]), .95)
    many('crackle', 8, lambda: mix(.2, (0, burst(rnd(.006, .03), 'hp', rnd(1800, 4400), 1, 1, .001)), (rnd(.02, .1), burst(.008, 'hp', rnd(2500, 5000), 1, .5, .001))), .55)
    many('spark', 3, lambda: mix(.35, *[(rnd(0, .26), burst(rnd(.004, .012), 'hp', 3000, 1, rnd(.4, 1), .001)) for _ in range(5)], (0, fade(flt(osc('sq', 120, .2), 'lp', 1200)) * .15)), .4)
    many('vent', 2, lambda: mix(.6, (0, burst(.12, 'lp', 420, 1, .8, .01)), (.02, modes(.4, [(rnd(150, 190), .3, .08), (390, .15, .06)])), (.17, burst(.08, 'lp', 640, 1, .4, .005))), .6)

# ---------- the interface: paper, pencil, one soft note ----------
def ui():
    scr = lambda n, v=1: [(i * rnd(.045, .07), burst(rnd(.03, .06), 'bp', rnd(2600, 4400), 1.4, v, .006)) for i in range(n)]
    save('ui_tick', burst(.012, 'hp', 3300, 1, 1, .001), .4); save('ui_pick', mix(.2, (0, burst(.010, 'hp', 3300, 1, .3, .001)), (0, tone(520, .14, .8, 'tri', .003))), .4)
    save('ui_wrong', mix(.45, (0, tone(98, .2, 1, a=.003, to=70)), (.12, tone(92, .24, .9, a=.003, to=64))), .7); save('ui_choice', mix(.25, (0, burst(.010, 'hp', 3300, 1, .3, .001)), (0, tone(440, .18, .8, 'tri', .003))), .4)
    save('ui_card', hall(mix(3.6, (0, tone(55, 3.2, 1, a=.02)), (0, tone(110, 2.6, .35, 'tri', .02)), (0, tone(164.8, 2.2, .15, a=.03)), (0, burst(.03, 'hp', 2400, 1, .3, .002)), (.05, burst(2.6, 'bp', 4200, .6, .02, .2))), 1.6, .3), .8)
    save('ui_progress', tone(730, .09, 1, a=.003), .3); save('ui_task', mix(.6, *scr(4, .6), (.02, tone(392, .4, .22, a=.004))), .45); save('ui_task_wrong', mix(1.7, *scr(3, .4), (0, tone(110, 1.4, .5, a=.3, to=104)), (0, tone(116.5, 1.4, .42, a=.3, to=111))), .55)
    save('ui_done', mix(.9, (0, (lambda x: x * swell(len(x), .1, .3))(sweep(white(.2), 'bp', [2200, 3800], 1.1)), .8), (.02, tone(587, .32, .3, a=.004)), (.11, tone(784, .6, .27, a=.004))), .5); save('ui_done_wrong', mix(2.6, (0, tone(73.4, 2.2, 1, a=.01, to=69)), (0, tone(77.8, 2.2, .7, a=.01, to=73)), (0, burst(.5, 'lp', 300, 1, .6, .05))), .75)
    save('ui_done_fade', mix(2.0, (0, tone(440, 1.7, .8, a=.05, to=400)), (0, tone(466, 1.7, .5, a=.05, to=420))), .35); save('ui_done_hard', mix(.6, (0, burst(.17, 'bp', 3000, 1.1, .5, .01)), (0, tone(98, .45, 1, a=.003, to=68))), .65)
    save('ui_give', mix(.4, (0, burst(.14, 'lp', 1600, 1, .5, .02)), (.01, tone(660, .28, .25, 'tri', .005))), .45); save('ui_hit', mix(.4, (0, tone(440, .3, .8, a=.002)), (0, tone(1760, .05, .15, a=.001))), .45); save('ui_hit_dread', mix(.6, (0, tone(440, .45, .8, a=.002)), (0, tone(466, .45, .5, a=.002)), (0, tone(110, .2, .3, a=.002))), .5)

# ---------- things that go on; every loop closes on itself ----------
def lfo(n, cycles, ph=None): return np.sin(PI2 * (np.arange(n) / n * cycles + (R.random() if ph is None else ph)))
def bed(d, kind, f, v, q=.7, gust=0, src=pink):
    """steady noise that breathes like wind when gust > 0, in stereo"""
    o = []
    g = 1 + gust * (.5 * lfo(int(d * SR), 2) + .3 * lfo(int(d * SR), 5) + .15 * lfo(int(d * SR), 11))
    for _ in range(2): x = src(d); x = flt(x, kind, f, q, True); x2 = flt(src(d), kind, f * 1.6, q, True) if gust else 0; o.append((x + x2 * np.clip(g - 1, 0, 1) * .7) * np.clip(g, .1, 3) * v / (np.sqrt((x * x).mean()) + 1e-9))
    return np.stack(o, 1)
def hum(d, f, v, kind='saw', lp=None): n = round(f * d) / d; x = osc(kind, n, d, ph=0); x = flt(x, 'lp', lp, .7, True) if lp else x; x = x / (np.sqrt((x * x).mean()) + 1e-9) * v; return np.stack([x, x], 1)
def scatter(d, n, f, v=1, wide=.8):
    """little sounds here and there; what falls off the end starts at the beginning"""
    o = np.zeros((int(d * SR), 2))
    for _ in range(n): x = f() * v * rnd(.5, 1); i = R.integers(len(o)); p = rnd(-wide, wide); j = (i + np.arange(len(x))) % len(o); o[j, 0] += x * np.sqrt(.5 - p / 2); o[j, 1] += x * np.sqrt(.5 + p / 2)
    return o
def loops():
    global R
    R = np.random.default_rng(40); D = 12
    n = D * SR; br = np.clip(lfo(n, 3, 0), 0, 1)[:, None]; save('drone', hum(D, 41.2, .20, 'sin') + hum(D, 41.9, .18, 'sin') + hum(D, 55, .07, 'saw', 260) + hum(D, 58.27, .06, 'saw', 240) + hum(D, 3150, .004, 'sin') * (1 + .6 * lfo(n, 4)[:, None]) + bed(D, 'bp', 650, .035, .8) * br, rms=.16)
    save('static', bed(6, 'bp', 3000, .14, .4, src=white) + hum(6, 60, .05, 'saw', 300), rms=.13); save('rain', bed(16, 'hp', 1300, .06, .7, src=white) + bed(16, 'lp', 380, .06, .7, .4) + scatter(16, 420, lambda: burst(.010, 'bp', rnd(2300, 5200), 3, .3, .001)) + scatter(16, 60, lambda: tone(rnd(700, 1500), .04, .08, to=rnd(1500, 2500))), rms=.09)
    d = 8; n = d * SR; f = 820 + 250 * lfo(n, 4, 0); f *= round(f.mean() * d) / (f.mean() * d); s = flt(osc('tri', f, ph=0) + osc('saw', f, ph=0) * .3, 'lp', 1800, .7, True); save('siren', hall(s, 2.5, .8, 1200, True, True), rms=.10)
    d = 2; n = d * SR; q = np.floor(np.arange(n) / SR * 5) % 2 == 0; save('offhook', flt(osc('sq', 1400, d, ph=0) + osc('sq', 2060, d, ph=0) * .7, 'bp', 1800, 1.2, True) * q, rms=.08)
    d = 6; f = lambda k: round(40 * k * d) / d; n = d * SR; x = flt(osc('saw', f(1), d, ph=0) + osc('saw', f(1.5), d, ph=0) * .5 + osc('sq', f(.5), d, ph=0) * .6, 'lp', 280, .8, True) + flt(pink(d), 'lp', 190, .8, True) * .9 + flt(white(d), 'bp', 900, .7, True) * .05; x *= 1 + .10 * np.sin(PI2 * f(.5) * np.arange(n) / SR) + .06 * lfo(n, 7); save('engine', np.stack([x, np.roll(x, 90)], 1), rms=.17)
def amb():
    global R
    A = dict(
        house=(24, .030, lambda d: bed(d, 'lp', 220, .10) + hum(d, 58, .030, 'saw', 130) + hum(d, 116, .008, 'sin') + bed(d, 'bp', 1500, .006, .7, .5) + scatter(d, 5, lambda: burst(.03, 'lp', 500, 2, .05))),
        work=(20, .032, lambda d: bed(d, 'lp', 250, .09) + hum(d, 120, .030, 'sq', 500) + hum(d, 240, .008, 'sq', 700) + bed(d, 'bp', 900, .012, .8)),
        outside=(32, .040, lambda d: bed(d, 'lp', 520, .10, .7, 1) + bed(d, 'bp', 2600, .018, .6, 1.4) + bed(d, 'lp', 90, .05)),
        night=(32, .034, lambda d: bed(d, 'lp', 300, .10, .7, .8) + scatter(d, 40, lambda: mix(.4, *[(i * .085, tone(4350, .03, .035, a=.004)) for i in range(3)]), 1, .9) + hum(d, 4180, .0022, 'sin') * (1 + .8 * lfo(int(d * SR), 60)[:, None])),
        room=(18, .024, lambda d: bed(d, 'lp', 200, .09) + hum(d, 60, .022, 'saw', 140)), woods=(32, .040, lambda d: bed(d, 'bp', 900, .06, .6, 1.2) + bed(d, 'lp', 260, .08, .7, .8) + scatter(d, 40, lambda: burst(.012, 'hp', rnd(3000, 6000), 1, .05, .002))),
        dream=(26, .045, lambda d: bed(d, 'lp', 110, .14) + bed(d, 'bp', 900, .012, 3, 1) + hum(d, 36.7, .05, 'sin')), hall=(26, .05, lambda d: hum(d, 36.7, .09, 'saw', 120) + bed(d, 'bp', 900, .02, 3) + bed(d, 'bp', 600, .04, .8) * np.clip(lfo(int(d * SR), 6, 0), 0, 1)[:, None] + bed(d, 'lp', 90, .05)),
        fluor=(16, .034, lambda d: hum(d, 120, .06, 'sq', 600) + hum(d, 121.5, .035, 'sq', 500) + hum(d, 2400, .003, 'sin') + bed(d, 'lp', 180, .03)), quiet=(20, .022, lambda d: bed(d, 'lp', 90, .10) + hum(d, 6100, .0022, 'sin')),
        fire=(18, .085, lambda d: bed(d, 'lp', 420, .20, .7, .5) + bed(d, 'bp', 2200, .035, 2) + bed(d, 'hp', 5000, .012, .7, src=white) + scatter(d, 200, lambda: burst(rnd(.006, .03), 'hp', rnd(2000, 4400), 1, .5, .001)) + scatter(d, 16, lambda: burst(.12, 'lp', 300, 1, .5))),
        heli=(12, .10, lambda d: bed(d, 'lp', 160, .09) + (lambda n: np.stack([flt(white(d), 'lp', 170, 1, True) * 4 * np.exp(-((np.arange(n) / SR * 9.5) % 1) * 4)] * 2, 1))(int(d * SR))), title=(24, .022, lambda d: bed(d, 'lp', 110, .08) + bed(d, 'bp', 2600, .003, .7, 1.2)),
        redtown=(28, .042, lambda d: bed(d, 'lp', 120, .10) + bed(d, 'bp', 700, .03, 3, 1) + hum(d, 49, .02, 'saw', 160)), grove=(30, .040, lambda d: bed(d, 'bp', 700, .06, .6, 1.4) + bed(d, 'lp', 140, .06, .7, .7) + scatter(d, 30, lambda: burst(.012, 'hp', rnd(3000, 6000), 1, .06, .002))))
    for i, (k, (d, r, f)) in enumerate(A.items()): R = np.random.default_rng(100 + i); save('amb_' + k, f(d), rms=r)

# ---------- music ----------
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
LULL = [(76, 1), (72, 1), (69, 1), (71, 2), (68, 1), (69, 1), (72, 1), (76, 1), (74, 3), (77, 1), (76, 1), (72, 1), (74, 2), (71, 1), (72, 1), (71, 1), (68, 1), (69, 3)]
BASS = [45, 40, 45, 50, 41, 50, 40, 45]
class Song:
    def __init__(s, d, loop=True): s.n = int(d * SR); s.x = np.zeros((s.n, 2)); s.d = d; s.loop = loop
    def add(s, t, x, v=1, pan=0):
        x = x if x.ndim == 1 else x.mean(1); i = int(t * SR); l, r = np.sqrt(.5 - pan / 2) * v, np.sqrt(.5 + pan / 2) * v
        if s.loop: j = (i + np.arange(len(x))) % s.n; np.add.at(s.x[:, 0], j, x * l); np.add.at(s.x[:, 1], j, x * r)
        elif i < s.n: m = min(len(x), s.n - i); s.x[i:i + m, 0] += x[:m] * l; s.x[i:i + m, 1] += x[:m] * r
        return s
    def tape(s, k):
        """a worn cassette: the speed wanders"""
        n = s.n; w = k * .0024 * SR * lfo(n, max(1, round(s.d * .31))) + k * .00022 * SR * lfo(n, round(s.d * 5.7)) + k * .001 * SR * lfo(n, max(1, round(s.d * .11))); p = np.arange(n) + w
        for c in (0, 1): y = np.concatenate([s.x[-400:, c], s.x[:, c], s.x[:400, c]]) if s.loop else np.pad(s.x[:, c], 400); s.x[:, c] = flt(np.interp(p + 400, np.arange(n + 800), y), 'lp', 5400, .7, s.loop)
        return s
    def room(s, sec=2.4, wet=.35, cut=3000):
        for c in (0, 1): y = hall(s.x[:, c], sec, wet, cut, True); s.x[:, c] = y[:s.n]
        return s
    def hold(s, kind, f, v, lp=None): s.x += hum(s.d, f, v, kind, lp); return s
    def out(s, name, rms, a=0, r=0):
        x = s.x
        if not s.loop: e = np.ones(s.n); e[:int(.02 * SR)] = np.linspace(0, 1, int(.02 * SR)); k = int((r or 2) * SR); e[-k:] = np.linspace(1, 0, k) ** 1.5; x = x * e[:, None]
        save('music_' + name, x, rms=rms)
def mbox(f): t = T(2.6); return sum(np.sin(PI2 * f * r * t + R.random()) * a * np.exp(-t / d * 3.4) for r, a, d in ((1, 1, 1.9), (2.0, .10, .9), (2.76, .30, .6), (5.4, .10, .28), (8.93, .035, .13)) if f * r < SR * .47) * np.clip(t / .003, 0, 1) + np.pad(burst(.006, 'hp', 3800, 1, .12, .001), (0, len(t)))[:len(t)]
def piano(f, d=5):
    t = T(d); o = np.zeros(len(t))
    for det in (-.6, .7):
        for h in range(1, 11):
            g = f * h * np.sqrt(1 + .00035 * h * h) * 2 ** (det / 1200)
            if g < SR * .45: o += np.sin(PI2 * g * t + R.random() * 6) * .5 / h ** 1.35 * (.35 + .65 * np.exp(-t * (1.6 + h * .9))) * np.exp(-t * (.55 + h * .28) * (f / 220) ** .35)
    return (o * np.clip(t / .004, 0, 1) + np.pad(burst(.03, 'lp', 700, 1, .10, .002), (0, len(t)))[:len(t)]) * np.clip((d - t) / .4, 0, 1)
def pad(f, d, cut=600, kind='saw'): x = osc(kind, f, d, -7) + osc(kind, f, d, 6) + osc(kind, f, d, 1); x = flt(x, 'lp', cut, .6); return x * swell(len(x), .4, .4) * .4
def choir(f, d, vowel='oo', cut=2600):
    n = int(d * SR); o = np.zeros(n)
    for det in (-11, -3, 5, 12): v = rnd(4.2, 5.4); o += osc('saw', f * (1 + .006 * np.sin(PI2 * v * np.arange(n) / SR + R.random() * 6) * np.clip(np.arange(n) / SR, 0, 1)), None, det)
    o += white(d)[:n] * .15; return flt(sum(flt(o, 'bp', ff, 6) * a for ff, a, q in FORM[vowel]), 'lp', cut) * swell(n, .38, .38) * .8
def organ(f, d): x = osc('saw', f, d, rnd(-7, 7)) + osc('sq', f * 2, d, rnd(-7, 7)) * .2 + osc('tri', f / 2, d) * .5 + osc('saw', f, d, rnd(9, 15)) * .5; x = flt(x, 'lp', 1300) * (1 + .08 * np.sin(PI2 * 5.2 * np.arange(len(x)) / SR)); return x * np.clip(np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / SR / .09, 0, 1) * .4
def lull(s, t, beat, inst=mbox, v=1, tr=0, sour=0, bass=0, lo=0, hi=None, major=False, slow=1, sag=0, pan=0, harm=0):
    pos = sum(b for _, b in LULL[:lo]); c = 0; b = beat
    for m, d in LULL[lo:hi]:
        q = m + tr + (1 if major and m in (72, 77) else 0); f = mtof(q) * 2 ** ((c + (R.choice((-45, 40)) if R.random() < sour else 0)) / 1200); s.add(t, inst(f) if inst is not organ else organ(f, d * b * .95), v, pan)
        if harm and d > 1: s.add(t + b * .5, mbox(mtof(q - (3 if major else 4)) * 2 ** (c / 1200)), v * harm, -pan)
        if bass and pos % 3 == 0: k = BASS[(pos // 3) % 8]; k += tr + (1 if major and k % 12 == 5 else 0); s.add(t, piano(mtof(k) * 2 ** (c / 1200), max(3, b * 3.4)), bass, .1); s.add(t + b, piano(mtof(k + 12) * 2 ** (c / 1200), 2.4), bass * .45, -.15); s.add(t + 2 * b, piano(mtof(k + 16 if major else k + 15) * 2 ** (c / 1200), 2.4), bass * .4, .2)
        pos += d; t += d * b; b *= slow; c -= sag
    return t
def music1():
    global R
    # title: the lullaby on a music box over a low drone; the second time round a piano finds it
    R = np.random.default_rng(7); b = .92; d = b * (24 * 2 + 12); s = Song(d); e = lull(s, 1.0, b, v=.8, sour=.05, bass=.20, pan=.12); lull(s, e + 6 * b, b, v=.75, sour=.08, bass=.34, pan=.12, harm=.35); s.tape(1.4).room(3.0, .45); [s.hold('saw', mtof(m), .030, 240) for m in (33, 40, 45)]; s.x += bed(d, 'bp', 4200, .003); s.out('title', .075)
    MORN = [[45, 52, 55, 59, 60], [41, 48, 52, 57, 60], [43, 48, 52, 55, 62], [40, 47, 50, 57, 56], [45, 52, 55, 59, 60], [41, 48, 52, 57, 60], [38, 45, 48, 53, 64], [40, 47, 50, 56, 59]]
    for day in range(1, 6):
        R = np.random.default_rng(60 + day); s = Song(50, False); so = (0, 0, .06, .13, .22, .32)[day]; t = 1.0
        for k, ch in enumerate(MORN):
            if day == 5 and k == 7: break  # Friday never resolves
            s.add(t, piano(mtof(ch[0]), 7), .55, -.1); up = list(R.permutation(ch[1:]))
            for i, m in enumerate(up):
                if day >= 4 and R.random() < .25: continue
                s.add(t + .6 + i * rnd(.52, .74), piano(mtof(m) * 2 ** ((R.choice((-40, 35)) if R.random() < so else 0) / 1200), 5), rnd(.28, .42), rnd(-.3, .3))
            if k % 2: s.add(t + 3.6, piano(mtof(ch[-1] + 12), 4), .2, .3)
            t += 5.2 + (.25 * (day >= 4) * k * .3)
        s.tape(.5 + day * .35).room(2.0, .35, 2600); s.out('morning%d' % day, .05, r=4)
def music2():
    global R
    # dreams: a cluster that never settles, and pieces of the lullaby from somewhere off to the side
    R = np.random.default_rng(21); s = Song(66); sets = [[38, 45, 51], [38, 44, 50], [37, 44, 49], [38, 45, 50], [38, 44, 51], [36, 43, 50]]
    for k, c in enumerate(sets): [s.add(k * 11, pad(mtof(m), 16, 380), .5, rnd(-.4, .4)) for m in c]
    for t in (6, 19, 31, 43, 57): i = int(R.integers(0, len(LULL) - 4)); lull(s, t, 1.4, v=.55, tr=-2, sour=.2, lo=i, hi=i + 3 + int(R.integers(2)), slow=1.08, pan=rnd(-.8, .8))
    s.tape(2.4).room(4.5, .8, 2200); s.hold('sin', 36.7, .055).hold('sin', 3520, .0022); s.out('dread', .085)
    R = np.random.default_rng(22); b = 1.15; s = Song(b * 24 + 9); lull(s, 2, b, v=.8, sour=.08, pan=-.3); s.tape(.8).room(1.2, .25); s.out('nursery', .055)
    # the fire: a slow choir, and the lullaby an octave down. It sounds like a memory
    R = np.random.default_rng(23); s = Song(76, False); C = [[45, 52, 57, 60], [41, 48, 53, 57], [48, 52, 55, 60], [40, 47, 52, 56]]
    for k in range(10): [s.add(k * 7, choir(mtof(m), 9.5, 'oo' if i % 2 else 'ah'), .5, rnd(-.5, .5)) for i, m in enumerate(C[k % 4])]
    lull(s, 3, 1.45, v=.8, tr=-12, bass=.22); lull(s, 42, 1.3, v=.5, bass=.2, slow=1.01, sag=2); s.tape(1.1).room(4.0, .6, 2600); s.out('fire', .085, r=6)
    # the red town: a worn-out reed organ, too slow and in the wrong key
    R = np.random.default_rng(24); b = 1.25; s = Song(b * 24 + 8); lull(s, 2, b, organ, .75, -3, .25); s.tape(4).room(2.6, .5, 1800); s.hold('saw', mtof(33), .045, 200).hold('saw', mtof(34) * 1.003, .028, 200); s.out('redtown', .085)
def music3():
    global R
    # the grove: a choir that builds, and a heartbeat
    R = np.random.default_rng(31); s = Song(72); C = [[45, 48, 52, 53], [44, 48, 51, 53], [45, 48, 52, 56]]
    for k in range(9): [s.add(k * 8, choir(mtof(m), 11.5, 'ah' if i % 2 else 'oo'), .32 + .035 * k, rnd(-.6, .6)) for i, m in enumerate(C[k % 3])]
    for i in range(72): s.add(i, tone(54, .25, .5, to=40)); s.add(i + .24, tone(49, .22, .34, to=37))
    s.room(4.0, .5, 2400); s.hold('sin', 3300, .0016); s.out('grove', .10)
    # hiding: a low pulse and a clock
    R = np.random.default_rng(32); q = .41; s = Song(q * 64)
    for n in range(64):
        t = n * q
        if n % 2 == 0: s.add(t, tone(46.2 if n % 8 == 0 else 36.7, .4, .8, a=.01)); 
        s.add(t, burst(.02, 'hp', 5000, 1, .16, .001), 1, .3 if n % 2 else -.3)
        if n % 16 == 12: s.add(t, pad(587.3, 4.2, 1500), .05, -.4); s.add(t, pad(622.3, 4.2, 1500), .045, .4)
    s.room(1.6, .25, 2000); s.out('stealth', .075)
    # the bad ending: the music box winding down, slower and flatter; it never reaches the last note
    R = np.random.default_rng(33); s = Song(54, False); lull(s, 1, .95, v=.85, slow=1.05, sag=7, hi=len(LULL) - 2, bass=.24); s.tape(1.8).room(3.0, .5, 2600); s.x += hum(54, mtof(33), .016, 'saw', 200); s.out('endBad', .06, r=9)
    # the good ending: once, in a major key, over something warm. It ends on the home note
    R = np.random.default_rng(34); s = Song(46, False); [s.add(.2, pad(mtof(m), 40, 900, 'tri'), .42, rnd(-.4, .4)) for m in (45, 52, 57, 61, 64)]; [s.add(4, choir(mtof(m), 34), .22, rnd(-.6, .6)) for m in (57, 61, 64)]
    e = lull(s, 3, 1.0, v=.8, major=True, bass=.32, harm=.3); s.add(e + .5, mbox(mtof(81)), .5); s.add(e + .5, piano(mtof(45), 8), .4); s.tape(.6).room(3.0, .5, 3600); s.out('endGood', .07, r=6)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; import time
    for g in a or 'body house world voices dream ui loops amb music1 music2 music3'.split(): t = time.time(); globals()[g](); print('SOUND', g, round(time.time() - t, 1), 's')
