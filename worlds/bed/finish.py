"""Puts the film together: python finish.py <work folder> <story.json> <out.mp4> [--wide] [--sheet picture.png <second> ...] [--sound]

Enlarges the pictures, moves the camera a little, adds captions, the clock and "still in bed", then makes every sound."""
import json, math, os, subprocess, sys, numpy as np
from multiprocessing import Pool; from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/..", HERE + "/../../render"]
from mixer import SR, T, put, mix, butter, sosfilt; from sound import bonk, thud, tek, bp, lp, pluck, coin
work, story, out = sys.argv[1:4]; ARGS = sys.argv[4:]; WIDE = "--wide" in ARGS; W, H, FPS = (1920, 1080, 24) if WIDE else (1080, 1920, 24); J = json.load(open(story)); END = J["end"]; rng = np.random.default_rng(8); clamp = lambda x, a=0., b=1.: max(a, min(b, x)); lerp = lambda a, b, u: a + (b - a) * u; ease = lambda u: (lambda x: x * x * (3 - 2 * x))(clamp(u)); LOOP = 66


# ---- picture
def font(z, cache={}):
    if z not in cache: cache[z] = ImageFont.truetype(work + "/Fredoka.ttf", z)
    return cache[z]
WHO = dict(me="#ffffff", brain="#ffd257", mum="#ff9ecb", dennis="#9fd4ff")
def words(d, text, x, y, z, fill, pop=1.0, anchor="mm"):
    z = max(8, round(z * pop)); L = text.split("|")
    for i, l in enumerate(L): d.text((x, y + (i - (len(L) - 1) / 2) * z * 1.08), l, font=font(z), fill=fill, anchor=anchor, stroke_width=max(2, round(z * .11)), stroke_fill="#1a120d")
def fit(d, text, z, room=.87): w = max(d.textlength(l, font=font(z)) for l in text.split("|")); return z if w <= room * W else int(z * room * W / w)          # a long line gets smaller letters instead of touching the edge
def shake(t): L = [(t - a, g, i) for i, (a, g) in enumerate(J["hits"]) if 0 < t - a < 1.5]; return sum(24 * g * math.exp(-9 * u) * math.sin(u * 70 + i) for u, g, i in L), sum(32 * g * math.exp(-9 * u) * math.cos(u * 58 + i) for u, g, i in L)
# from this second of the shot: zoom from, zoom to, centre. A new entry is a sudden step closer.
Z = dict(five=[(0, 1.02, 1.10, .5, .55)], feet_land=[(0, 1.03, 1.03, .4, .6)], feet_reveal=[(0, 1.55, 1.55, .62, .82), (.18, 1.55, 1.02, .5, .5)], face=[(0, 1.02, 1.09, .45, .42)], job=[(0, 1.02, 1.10, .5, .45)], training=[(0, 1.18, 1.02, .5, .6)], toe=[(0, 1.02, 1.05, .6, .5), (1.75, 1.45, 1.52, .72, .47)],
         small=[(0, 1.02, 1.06, .5, .55)], mm_face=[(0, 1.30, 1.36, .40, .40)], soup=[(0, 1.02, 1.05, .5, .5)], on_floor=[(0, 1.02, 1.08, .4, .45)], mm_floor=[(0, 1.75, 1.85, .22, .36)], door=[(0, 1.10, 1.22, .5, .42)], walk=[(0, 1.12, 1.16, .5, .30)], rise=[(0, 1.10, 1.02, .5, .5)], hall=[(0, 1.02, 1.05, .5, .5)], fine=[(0, 1.18, 1.26, .4, .3)], hall4=[(0, 1.02, 1.05, .5, .5)],
         flipflop=[(0, 1.02, 1.05, .5, .6)], mum_door=[(0, 1.0, 1.16, .48, .30)], one_eye=[(0, 1.12, 1.30, .36, .36)], escape=[(0, 1.02, 1.03, .5, .5)], what_pay=[(0, 1.0, 1.08, .55, .40)], and_you=[(0, 1.0, 1.16, .5, .36)], working=[(0, 1.0, 1.06, .5, .45)], up_again=[(0, 1.03, 1.03, .4, .6)],
         b_feet=[(0, 1.02, 1.09, .5, .45)], b_flat=[(0, 1.05, 1.13, .5, .45)], b_wheels=[(0, 1.02, 1.08, .5, .45)], b_four=[(0, 1.0, 1.06, .5, .55)], b_none=[(0, 1.0, 1.08, .5, .42)], b_kept=[(0, 1.0, 1.05, .5, .55)], h_brain=[(0, 1.0, 1.05, .5, .45)], b_seven=[(0, 1.10, 1.18, .5, .42)], h_pull=[(0, 1.02, 1.05, .5, .5)], h_bonk=[(0, 1.02, 1.04, .5, .5)], h_built=[(0, 1.02, 1.08, .45, .42)])
LOW = ("b_feet", "b_flat", "b_wheels", "b_four", "b_none", "b_seven", "h_brain"); PLACE = dict(walk=1400, on_floor=1500, mm_floor=1500, mum_door=1560, and_you=1500, what_pay=1500, working=1560, one_eye=1500, b_kept=300, small=1500, soup=430, five=420); NOHUD = ("five", "feet_land", "feet_reveal", "face", "training", "toe", "mm_face", "up_again", "black", "h_pull", "h_bonk", "h_brain", "h_built", "b_kept") + LOW


def clock_box(d, x, y, s, k=1.):
    """The alarm clock, always in the corner."""
    w, h = 236 * k, 104 * k; d.rounded_rectangle([x, y - h / 2, x + w, y + h / 2], 24 * k, fill="#15110f", outline="#000000", width=4); d.text((x + w / 2, y + 2), s, font=font(round(78 * k)), fill="#ff4a30", anchor="mm")
def hud(d, t):
    C = [c for c in J["clock"] if c[0] <= t]; B = [b for b in J["bed"] if b[0] <= t]; y = 100 if WIDE else 205; x0, x1 = (60, W - 60) if WIDE else (56, W - 56)
    if C: u = t - C[-1][0]; k = 1 + .22 * math.exp(-8 * u); clock_box(d, x0, y, C[-1][1], k)
    if B and B[-1][1] is not None:
        a, n = B[-1]; m = B[-2][1] if len(B) > 1 and B[-2][1] is not None else n; v = round(lerp(m, n, ease((t - a) / .14))); p = 1 + .20 * math.exp(-7 * (t - a)) * (abs(m - n) > 8); words(d, f"{v}%", x1, y - 10, 92, "#7dff9a" if v == 0 else "#ffffff", p, "rm"); words(d, "still in bed", x1, y + 62, 38, "#ffffff", 1, "rm")


def frame(q, u):
    """The filmed picture for this moment of a shot."""
    d = f"{work}/frames/{'wide' if WIDE else 'tall'}/{q.get('src') or q.get('film') if q.get('src') else q['name']}"; n = N_[d] if d in N_ else N_.setdefault(d, len([f for f in os.listdir(d) if f[:4].isdigit()]) if os.path.isdir(d) else 0)
    if not n: return Image.new("RGB", (1152, 648) if WIDE else (648, 1152), "#445")
    f = q.get("first", 0); f = n - LOOP if f == -1 else f; k = f + max(0, int((u - q.get("wait", 0)) * FPS * q.get("speed", 1) + 1e-6)); L = q.get("loop")
    if k >= n: L = f if L else 0 if L is not None else None; k = (n - LOOP + (k - n) % LOOP) if (L is not None and n >= LOOP) else (k % n if L is not None else n - 1)
    return between(d, k, n)
def between(d, k, n, bad=False):
    """Quiet shots are drawn six to twelve times a second. The pictures in between: both neighbours moved towards each other, by optical flow."""
    raw = lambda i: open(f"{d}/{i:04d}.png", "rb").read(); step = lambda i: i + 1 if i + 1 < n else n - LOOP if n == LOOP else i; me = raw(k); s = k; e = step(k); m = 1
    while s and k - s < 4 and raw(s - 1) == me: s -= 1
    while m < 4 and step(e) != e and raw(e) == me: e = step(e); m += 1
    b = np.array(Image.open(f"{d}/{k:04d}.png").convert("RGB")); f = (k - s) / (k - s + m)
    if k == s or raw(e) == me: return 0. if bad else Image.fromarray(b)
    import cv2; cv2.setNumThreads(1); c = np.array(Image.open(f"{d}/{e:04d}.png").convert("RGB")); G = [cv2.cvtColor(x, cv2.COLOR_RGB2GRAY) for x in (b, c)]; F = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = G[0].shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); go = lambda x, v, u: cv2.remap(x, X - v[..., 0] * u, Y - v[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    p, q = go(b, F.calc(G[0], G[1], None), f), go(c, F.calc(G[1], G[0], None), 1 - f)
    off = cv2.GaussianBlur(cv2.dilate((np.abs(p - q).max(2) > 26).astype(np.float32), np.ones((15, 15))), (0, 0), 4)[..., None]          # where the two disagree, something moved too fast to follow: keep the nearer one, or it would be seen twice
    if bad: return float((off > .5).mean())
    u = f * (1 - off) + (f >= .5) * off; return Image.fromarray(np.clip(p * (1 - u) + q * u + .5, 0, 255).astype(np.uint8))
def guess(d, k, n): return between(d, k, n, True)
N_ = {}


def picture(t):
    N = round(t * FPS); t = N / FPS; q = next(s for s in reversed(J["shots"]) if round(s["a"] * FPS) <= N); name, a, b = q["name"], q["a"], q["b"]; u = max(0, t - a)
    if name == "black": return Image.new("RGB", (W, H))
    im = frame(q, u); w, h = im.size; S = Z.get(name, [(0, 1, 1.04, .5, .5)]); i = max(j for j, s in enumerate(S) if s[0] <= u + 1e-6); e = S[i + 1][0] if i + 1 < len(S) else b - a
    if name == "feet_reveal": e = min(e, 1.35)
    t0, z0, z1, cx, cy = S[i]; v = clamp((u - t0) / max(.01, e - t0)); v = ease(v) if name in ("feet_reveal", "mum_door", "training") else v; z = z0 + (z1 - z0) * v; sx, sy = shake(t); m = w / W / z; cx, cy = (lerp(.62, .5, v), lerp(.82, .5, v)) if name == "feet_reveal" and i else (cx, cy)
    im = im.transform((W, H), Image.AFFINE, (m, 0, cx * w - cx * W * m + sx * m, 0, m, cy * h - cy * H * m + sy * m), Image.BICUBIC).filter(ImageFilter.UnsharpMask(1.6, 55, 2)); d = ImageDraw.Draw(im); top = 420 if name not in LOW else 330; y = PLACE.get(name, top)
    if WIDE: y = H - 150
    elif y < 600 and any(x <= t < z_ and l != "watch" for x, z_, l in J["labels"]): y = 520          # below the label
    for s in J["say"]:
        nxt = [o["t"] for o in J["say"] if o["t"] > s["t"] and o["words"]]
        if s["words"] and s["t"] - .02 <= t < min([s["end"] + (.06 if s["words"].endswith("-") else .35)] + [x - .02 for x in nxt]) and s["t"] >= a - .3: p = clamp((t - s["t"] + .06) / .12); words(d, s["words"], W / 2, y, fit(d, s["words"], 74 if WIDE else 88), WHO[s["who"]], .82 + .18 * p + .05 * math.sin(math.pi * p))
    for x, z_, l in J["labels"]:
        if x <= t < z_:
            if l == "watch": v = min(2.33, max(0, (u - 0) * 2.33 / 1.08)); words(d, f"{v:.2f} s", W / 2, H * .80, 120, "#ffffff"); u > 1.7 and words(d, "last time: 2.36 s", W / 2, H * .80 + 100, 54, "#ffd257")
            else: words(d, l, W / 2 if not WIDE else 60, 342 if not WIDE else 90, 66, "#ffd257", 1 + .3 * math.exp(-12 * (t - x)), "mm" if not WIDE else "lm")
    if name not in NOHUD: hud(d, t)
    return im


# ---- sound
bell = lambda f, d=.5, k=9, h=2.76: (lambda t: (np.sin(6.283 * f * t) + .4 * np.sin(6.283 * f * h * t) + .2 * np.sin(6.283 * f * 5.4 * t)) * np.exp(-t * k))(T(d)); noise = lambda d: rng.normal(0, 1, int(d * SR)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def fade(x, a=.01, b=.02): n, k = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-k:] *= np.linspace(1, 0, k); return x
def chirp(a, b, d): t = T(d); f = a + (b - a) * t / d; x = 2 * ((np.cumsum(f) / SR) % 1) - 1; return bp(x, 900, 5200) * np.sin(np.pi * t / d) ** .7
def alarm(d=1.):
    """Four beeps and a breath, like every cheap alarm clock."""
    t = T(d); u = t % .62; on = (u < .40) & ((u % .10) < .055); x = np.sign(np.sin(6.283 * 2050 * t)) * .5 + .4 * np.sin(6.283 * 4100 * t); return fade(lp(x * on, 5200), .002, .004) * .55
def buried(d=2.): return lp(alarm(d), 700) * 1.5
def snore(d, near=1., seed=0):
    """In through a loose nose, out through loose lips. One breath takes as long as Dennis's chest does on the picture."""
    B = LOOP / FPS; n = int(d * SR); r = np.random.default_rng(seed); y = np.zeros(n + SR * 4); k = 0
    while k * B < d:
        t = T(B * .42); L = len(t); f = 30 + 6 * np.sin(np.pi * t / t[-1]) + np.cumsum(r.normal(0, .02, L)) * .02; ph = np.cumsum(f) / SR; buzz = np.exp(-((ph % 1) * 5.5)) + .25 * r.normal(0, 1, L) * np.exp(-((ph % 1) * 3)); e = np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** .8 * (.35 + .65 * t / t[-1]); x = (bp(buzz, 180, 520) * 1.5 + bp(buzz, 700, 1500) * .7) * e; i = int(k * B * SR); y[i:i + L] += x * 1.15
        t = T(B * .40); L = len(t); u = t / t[-1]; lips = 1 + .7 * np.sin(6.283 * np.cumsum(17 - 6 * u) / SR); x = (bp(r.normal(0, 1, L), 500, 2300) * .10 + bp(r.normal(0, 1, L), 250, 700) * .16) * lips * np.sin(np.pi * u) ** .6; j = i + int(B * .50 * SR); y[j:j + L] += x; k += 1
    y = y[:n]; return fade(y if near > .3 else lp(y, 420) * 1.6, .05, .05)
def choir(d):
    """Eighty-one people asleep, not together."""
    y = np.zeros(int(d * SR))
    for k in range(16): s = snore(d + 3, 1, k); o = int(rng.uniform(0, 2.7) * SR); v = rng.uniform(.8, 1.25); x = np.interp(np.arange(len(y)) * v, np.arange(len(s) - o), s[o:]); y += x * rng.uniform(.10, .34)
    return fade(y, .15, .1)
def pat(): return put(.25, (0, lp(thud(), 900), .9), (0, bp(noise(.03), 700, 3500) * np.exp(-T(.03) * 90), .5))
def tap(): return put(.2, (0, lp(thud(), 1400), .7), (0, bp(noise(.02), 900, 4500) * np.exp(-T(.02) * 130), .5))
def slap(): return put(.4, (0, bp(noise(.05), 500, 4200) * np.exp(-T(.05) * 80), 1.3), (0, lp(thud(), 900), .9), (.012, bell(240, .10, 40, 1.7), .3))
def smack(): return put(.5, (0, bp(noise(.07), 700, 6000) * np.exp(-T(.07) * 60), 2.0), (0, lp(thud(), 700), .9), (.03, lp(noise(.2), 500) * np.exp(-T(.2) * 18), .5))
def glass(): return put(1.0, (0, bell(2900, .3, 14, 1.6), .5), (.22, bell(2500, .3, 14, 1.6), .5), (.30, bp(noise(.35), 900, 4500) * np.exp(-T(.35) * 9), .5), (.45, bell(2700, .15, 26, 1.6), .3), (.60, bell(2650, .12, 30, 1.6), .2))
def rustle(): d = .8; t = T(d); return bp(noise(d), 700, 4200) * np.abs(np.sin(6.283 * 2.3 * t)) * np.sin(np.pi * t / d) * .45
def stop(): return put(.4, (0, chirp(1900, 300, .16), .5), (.0, bp(noise(.16), 700, 3500) * np.hanning(int(.16 * SR)), .4))
def tick(): return put(.3, (0, bell(1500, .05, 90, 1.9), .8), (.09, bell(1150, .06, 80, 1.9), .8))
def tock(): return put(.4, (0, bell(760, .10, 55, 1.9), .9), (0, lp(thud(), 500), .25))
def toe(): return put(.3, (0, chirp(700, 1100, .07), .35), (.0, bell(1900, .08, 50), .12))
def point(): return put(.8, (0, bell(1318, .5, 8), .35), (.09, bell(1976, .6, 7), .4))
def point2(): return put(.8, (0, bell(1568, .5, 8), .35), (.09, bell(2349, .6, 7), .4))
def slide(): d = 1.3; t = T(d); return bp(noise(d), 400, 2600) * (t / d) ** 1.3 * np.minimum(1, (d - t) / .06) * .5 + .25 * np.sin(6.283 * np.cumsum(900 - 560 * (t / d) ** 1.4) / SR) * np.sin(np.pi * t / d) ** .5
def thump(): t = T(.5); return put(.7, (0, np.sin(6.283 * (58 * t + 40 * (1 - np.exp(-t * 26)) / 26)) * np.exp(-t * 11), 1.3), (0, lp(noise(.1), 900) * np.exp(-T(.1) * 40), 1.4), (.012, thud(), .8))
def squeaks(d=1.):
    """Bed wheels that nobody ever oiled."""
    L = []; t = .06; k = 0
    while t < d - .16: a = rng.uniform(1050, 1250) * (1.28 if k % 2 else 1); L += [(t, chirp(a, a * 1.22, .13), .34)]; t += rng.uniform(.27, .33); k += 1
    t = T(d); return put(d, *L, (0, lp(noise(d), 260) * (.6 + .4 * np.sin(6.283 * 3.1 * t)) * .9, .6))
def flip(): return put(.3, (0, bp(noise(.05), 900, 5200) * np.exp(-T(.05) * 75), 1.3), (.0, lp(thud(), 600), .5))
def flop(): return put(.3, (0, bp(noise(.06), 500, 2800) * np.exp(-T(.06) * 65), 1.2), (.0, lp(thud(), 500), .6))
def door(): d = .9; t = T(d); f = 210 + 90 * np.sin(6.283 * .9 * t) + 40 * t; x = 2 * ((np.cumsum(f) / SR) % 1) - 1; return bp(x * (np.sin(6.283 * 21 * t) > -.2), 500, 2600) * np.sin(np.pi * t / d) * .28
def eye(): return put(.4, (0, chirp(500, 1500, .09), .35), (.09, bell(2600, .25, 18), .15))
def blind(): t = T(.16); return put(1.0, (0, bp(noise(.16), 900, 6000) * (.4 + t / .16) * (np.sin(6.283 * 60 * t) > 0), 1.0), (.15, slap(), 1.0), *[(.24 + .075 * i, bp(noise(.03), 700, 3500) * np.exp(-T(.03) * 90), .9 * .72 ** i) for i in range(7)])
def heart(): t = T(.22); b = np.sin(6.283 * (62 * t + 30 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 17); return put(.6, (0, b, 1.3), (.20, b, .9))
def skid(): return put(1.2, *[(x, chirp(900 + 130 * i, 1500 + 130 * i, .09), .30) for i, x in enumerate((.0, .10, .19, .55, .63))], (0, bp(noise(.5), 600, 3000) * np.exp(-T(.5) * 5), .5))
def whoosh(): d = .42; return bp(noise(d), 500, 2600) * np.hanning(int(d * SR)) * .8 * (1 + .6 * np.sin(6.283 * 11 * T(d)))
def faraway():
    L = [(0, thump(), .7)] + [(.05 + .6 * rng.random(), bell(rng.uniform(1200, 3800), .3, 16), .22) for _ in range(16)]; g, t0 = .10, .75
    for i in range(12): L.append((t0, bell(880, .10, 40, 2.2), .30 * .9 ** i)); t0 += g; g *= .84
    y = put(2.2, *L); return lp(y, 1300) + .35 * np.concatenate([np.zeros(int(.09 * SR)), lp(y, 900)])[:len(y)]
def fall():
    """A whole pile of coins goes through a desk, a floor, and whatever is below that."""
    d = .55; t = T(d); w = np.sin(6.283 * np.cumsum(1500 - 1150 * (t / d) ** 1.2) / SR) * np.sin(np.pi * t / d) ** .6 * .30; return put(2.2, (0, thump(), .5), *[(.02 + .4 * rng.random(), bell(rng.uniform(2600, 5200), .16, 26), .16) for _ in range(20)], (.10, w, 1), (.75, lp(put(1.2, *[(.5 * rng.random() ** 1.6, bell(rng.uniform(1500, 4200), .25, 16), .3) for _ in range(30)], (0, thump(), 1.2)), 1500), .7))
def angels(d):
    """A choir, for the two seconds in which it goes well."""
    t = T(d); b = np.zeros(len(t))
    for m in (50, 57, 62, 66, 69):
        for k in (-.12, .0, .11): w = 6.283 * hz(m + k * .6) * t + .35 * np.sin(6.283 * (5.1 + k) * t + m); b += (np.sin(w) + .5 * np.sin(2 * w) + .3 * np.sin(3 * w) + .12 * np.sin(5 * w)) * .055
    return fade(lp(b, 2600) * np.minimum(1, t / .25), .01, .01)
def bass(d):
    """A lawyer thinks to this."""
    y = np.zeros(int(d * SR) + SR); t = .0; k = 0; N = (38, 41, 43, 44, 43, 41, 36, 37)
    while t < d: x = pluck(hz(N[k % 8]), .55); i = int(t * SR); y[i:i + len(x)] += x[:len(y) - i] * .9; h = bp(noise(.03), 5000, 11000) * np.exp(-T(.03) * 120); j = int((t + .27) * SR); y[j:j + len(h)] += h[:max(0, len(y) - j)] * .10 if j + len(h) <= len(y) else 0; t += .41; k += 1
    return fade(lp(y[:int(d * SR)], 1500), .01, .12)
SOUND = {k: v for k, v in globals().items() if callable(v)}


def steps_of(q):
    """When a foot comes down in the shot with the walking feet, from the recording."""
    r = json.load(open(work + "/take.json"))["door_slow"]["at"]; L = []; rate, a = .55, 1.5
    for f in ("foot_l", "foot_r"):
        z = np.array([p[1] for p in r[f]]); up = z > np.percentile(z[75:260], 20) + .02; L += [(i / 50 - a) / rate for i in range(75, 262) if up[i - 1] and not up[i]]
    return sorted(q["a"] + u for u in L if 0 < u < q["b"] - q["a"])


def audio(path):
    n = int(END * SR); fx, vo = np.zeros((n + 6 * SR, 2)), np.zeros(n + 6 * SR); room = lp(noise(END), 420); black = next(s["a"] for s in J["shots"] if s["name"] == "black"); room[int(black * SR):] = 0
    for a, b in J["quiet"]: room[int(a * SR):int(b * SR)] *= .35
    mix(fx, room, 0, .020); [mix(fx, SOUND[k](b - a), a, g) for a, b, k, g in J["music"]]
    for t, k, g, *d in J["fx"]: mix(fx, SOUND[k](*d), t, g)
    for k, (a, b, g) in enumerate(J["snore"]): mix(fx, snore(b - a, g, k), a, g * .75 * (.5 if g < .3 else 1))
    for q in J["shots"]:
        if q.get("steps"): [mix(fx, pat(), t, .55) for t in steps_of(q)]; mix(fx, squeaks(q["b"] - q["a"] - 3.4), q["a"] + 3.4, .42)
    for s in J["say"]:
        sr, x = wavfile.read(s["wav"] if os.path.isabs(s["wav"]) else HERE + "/saved/voices/" + s["wav"]); x = x.astype(float) / 32768; x = x if x.ndim == 1 else x.mean(1); m = int(len(x) / sr / s["sp"] * SR); x = np.interp(np.linspace(0, len(x) - 1, m), np.arange(len(x)), x); r = np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean()); x *= dict(me=.125, brain=.13, mum=.12, dennis=.07)[s["who"]] * s.get("g", 1) / r; i = int(s["t"] * SR); vo[i:i + len(x)] += np.tanh(x * 1.1) / 1.1
    talk = np.clip(sosfilt(butter(1, 5, "low", fs=SR, output="sos"), (np.abs(vo) > .01).astype(float)) * 1.7, 0, 1); o = fx[:n] * (1 - .55 * talk[:n, None]) + vo[:n, None] * 1.25; o = np.tanh(o * 1.15) * .86; wavfile.write(path, SR, (o * 32767).astype(np.int16))
def raw(k): return picture(k / FPS).tobytes()


if __name__ == "__main__":
    if "--guess" in ARGS:          # which of the pictures in between are bad guesses? notes them in must.json and deletes them, so that film.py draws them
        L = [(q["name"], f"{work}/frames/{'wide' if WIDE else 'tall'}/{q['name']}") for q in J["shots"] if not q.get("src") and q["name"] != "black" and q["name"] in os.environ.get("ONLY", q["name"]).split()]; L = [(a, d, len([x for x in os.listdir(d) if x[0] == "0" and x.endswith(".png")])) for a, d in L if os.path.isdir(d)]; V = Pool(int(os.environ.get("N", 4))).starmap(guess, [(d, k, n) for _, d, n in L for k in range(n)]); P = work + "/must.json"; M = json.load(open(P)) if os.path.exists(P) else {}; j = 0
        for a, d, n in L:
            v = V[j:j + n]; j += n; B = [k for k in range(n) if v[k] > .045]; M[a] = sorted(set(M.get(a, [])) | set(B)); print(a, n, "worst %.3f" % max(v), "bad guesses", len(B)); [os.remove(f"{d}/{k:04d}.png") for k in B]
        json.dump(M, open(P, "w")); sys.exit()
    if "--sheet" in ARGS:
        i = ARGS.index("--sheet"); ts = [float(x) for x in ARGS[i + 2:] if x.replace(".", "").isdigit()]; s0 = (512, 288) if WIDE else (324, 576); L = Pool(3).map(picture, ts); L = [x.resize(s0) for x in L]; n = min(4 if WIDE else 8, len(L)); s = Image.new("RGB", (s0[0] * n, s0[1] * math.ceil(len(L) / n))); [s.paste(x, (j % n * s0[0], j // n * s0[1])) for j, x in enumerate(L)]; s.save(ARGS[i + 1]); sys.exit()
    wav = out + ".wav"; audio(wav)
    if "--sound" in ARGS: sys.exit()
    X = Pool(os.cpu_count()); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=.62:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE); [ff.stdin.write(b) for b in X.imap(raw, range(round(END * FPS)), 8)]; ff.stdin.close(); ff.wait(); os.remove(wav); sys.exit(ff.returncode)
