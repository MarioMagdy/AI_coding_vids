"""Puts the scene together: python finish.py <work folder> <out.mp4> [--full] [--sheet picture.png <second> ...]        --full: the whole story (full.py) instead of the bow scene

Enlarges the frames, adds captions, the coin counter, a shake on the slam and slow push-ins, then makes the sound.
"""
import json, math, os, subprocess, sys, numpy as np
from multiprocessing import Pool; from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/..", HERE + "/../../render"]
from mixer import SR, T, put, mix, butter, sosfilt; from sound import bonk, thud, tek, bp, lp
W, H, FPS = 1080, 1920, 24; work, out = sys.argv[1:3]; FULL = "--full" in sys.argv; FULL and sys.argv.remove("--full"); J = json.load(open(work + ("/story_f/story_full.json" if FULL else "/story/story.json"))); END = J["end"]; rng = np.random.default_rng(8); clamp = lambda x, a=0., b=1.: max(a, min(b, x))


# ---- picture
def font(z, cache={}):
    if z not in cache:
        p = work + "/Fredoka.ttf"
        if not os.path.exists(p): from fontTools.ttLib import TTFont; f = TTFont(HERE + "/../fonts/Fredoka-Bold.woff2"); f.flavor = None; f.save(p)
        cache[z] = ImageFont.truetype(p, z)
    return cache[z]
WHO = dict(me="#ffffff", gerald="#ffd257", margaret="#dcb8ff")
def words(d, text, x, y, z, fill, pop=1.0, anchor="mm", edge=None):
    z = max(8, round(z * pop)); L = text.split("|")
    for i, l in enumerate(L): d.text((x, y + (i - (len(L) - 1) / 2) * z * 1.08), l, font=font(z), fill=fill, anchor=anchor, stroke_width=max(2, round(z * .11)) if edge is None else edge, stroke_fill="#1a120d")
if not FULL: J["shots"] = [dict(name=n, a=a, b=b, view=n, dir=f"{k:02d}_{n}", first=round(a * FPS), count=round(b * FPS) - round(a * FPS)) for k, (n, a, b) in enumerate(J["shots"])]
J.setdefault("hits", [(J["slam"], 1), (5.76, .6)]); J.setdefault("music", [(0, J["slam"], "lounge", .30)]); J.setdefault("night", 28.2); DARK = next(s["a"] for s in J["shots"] if s["name"] == "black")
def shake(t): L = [(t - a, g, i) for i, (a, g) in enumerate(J["hits"]) if 0 < t - a < 1.5]; return sum(26 * g * math.exp(-9 * u) * math.sin(u * 70 + i) for u, g, i in L), sum(34 * g * math.exp(-9 * u) * math.cos(u * 58 + i) for u, g, i in L)
PUSH = dict(over=(1, 1.03), side=(1.0, 1.04), close=(1.0, 1.06), face=(1.0, 1.13), lady=(1.05, 1.10), night=(1.0, 1.06), eye=(1.0, 1.10), roll=(1.0, 1.32), plank=(1.0, 1.07), wait=(1.02, 1.08), tips=(1.0, 1.06), hall=(1.0, 1.16), pay=(1.22, 1.32), push=(1.16, 1.22), arrive=(1.0, 1.04), close_=(1.0, 1.08), longer=(1.06, 1.20), ride=(1.36, 1.02), stand=(1.0, 1.03), fork=(1.0, 1.06), bowtalk=(1.0, 1.03), think=(1.0, 1.04), coins=(1.05, 1.10), think2=(1.10, 1.26)); NO_COUNT = ("first", "floor", "enter", "roll", "plank", "hall", "push", "try400", "try1600", "try2500")
CENTRE = dict(arrive=(0, .5), ride=(.22, .30), fork=(1.0, .5), push=(.55, .42), roll=(.52, .68), plank=(.42, .42), pay=(.42, .42), hall=(.5, .55), close_=(.45, .55), longer=(.55, .56), think=(.42, .42), think2=(.42, .42), coins=(.42, .58), wait=(.55, .4), face=(.36, .60), close=(.35, .55), lady=(.5, .25), eye=(.42, .55), night=(.80, .55))
def repair(d, im, cache={}):
    """A corrected piece of the picture (film.py lap), laid over shots that were filmed before it."""
    if d not in cache:
        cache[d] = None
        if os.path.exists(d + "/lap.json"): b = json.load(open(d + "/lap.json")); w, h = im.size; q = (int(b[0] * w) + 9, int((1 - b[3]) * h) + 9, w if b[1] == 1 else int(b[1] * w) - 9, int((1 - b[2]) * h) - 9); m = Image.new("L", im.size, 0); m.paste(255, q); cache[d] = Image.open(d + "/lap.png").convert("RGB"), m.filter(ImageFilter.BoxBlur(5))
    return im if cache[d] is None else Image.composite(cache[d][0], im, cache[d][1])
NIGHT = [round(255 * (1 - (1 - v / 255) ** 1.45)) for v in range(256)] * 3             # phones are watched in daylight
def count(t): n = sum(c <= t for c in J["coins"]); return n + (21600 - 23 if t >= J["night"] else 0), max([c for c in J["coins"] if c <= t], default=-9)

def picture(t):
    N = round(t * FPS); q = next((s for s in reversed(J["shots"]) if round(s["a"] * FPS) <= N), J["shots"][0]); name, a, b = q["name"], q["a"], q["b"]
    if name == "black": return Image.new("RGB", (W, H), "#000000")
    k = min(N - round(a * FPS), q["count"] - 1); k += q["first"]; f = f"{work}/frames/{q['dir']}/f{k:05d}.png"; f = f if os.path.exists(f) else f"{work}/frames/{q['dir']}/{k:05d}.png"; im = Image.open(f).convert("RGB") if os.path.exists(f) else Image.new("RGB", (648, 1152), "#444444"); im = repair(os.path.dirname(f), im); w, h = im.size; u = (t - a) / (b - a); z0, z1 = PUSH.get(name, (1, 1)); z = (z0 + (z1 - z0) * u) * (1.02 if name in ("over", "first", "enter", "push", "try400", "try1600", "try2500") else 1); cx, cy = CENTRE.get(name, (.5, .5)); cx = clamp((t - 29.6) / 1.9) ** 1.5 if name == "push" else cx; sx, sy = shake(t); q = w / W / z
    im = im.transform((W, H), Image.AFFINE, (q, 0, cx * w - cx * W * q + sx * q, 0, q, cy * h - cy * H * q + sy * q), Image.BICUBIC).filter(ImageFilter.UnsharpMask(1.6, 55, 2)); im = im.point(NIGHT) if name in ("night", "eye") else im; d = ImageDraw.Draw(im)
    for s in J["say"]:
        if s["words"] and s["t"] - .02 <= t < (s["end"] + .08 if s["words"].endswith("-") else max(s["end"] + .25, s["t"] + .8)) and not any(o["t"] - .02 <= t and o["t"] > s["t"] for o in J["say"] if o["words"]) and t < b and (t < s["end"] or s["t"] >= a - .3): p = clamp((t - s["t"] + .06) / .12); words(d, s["words"], W / 2, 1560 if name in ("enter", "push") else 470, 88, WHO[s["who"]], .82 + .18 * p + .05 * math.sin(math.pi * p))
    for x, y, l in J["labels"]:
        if x <= t < y: big = not l.startswith("reinf"); words(d, l, W / 2, (470 if "later" in l else 300) if big else 1500, 92 if big else 46, "#ffd257" if big else "#ffffff", 1)
    n, last = count(t)
    if n and name not in NO_COUNT:
        p = 1 + .22 * math.exp(-10 * (t - last)); y = 215; x = 930; tx = f"{n:,}"; r = 27 * p; wd = font(66).getlength(tx); d.ellipse([x - wd - 62 - r, y - r, x - wd - 62 + r, y + r], fill="#ffc72e", outline="#1a120d", width=6); d.ellipse([x - wd - 62 - r * .55, y - r * .55, x - wd - 62 + r * .55, y + r * .55], outline="#c98a10", width=4); words(d, tx, x, y, 66, "#ffffff", 1, "rm")
    return im

def raw(k): return picture(k / FPS).tobytes()


# ---- sound
bell = lambda f, d=.5, k=9, h=2.76: (lambda t: (np.sin(6.283 * f * t) + .4 * np.sin(6.283 * f * h * t) + .2 * np.sin(6.283 * f * 5.4 * t)) * np.exp(-t * k))(T(d)); noise = lambda d: rng.normal(0, 1, int(d * SR))
def ding(k): f = 2350 * (1 + .012 * ((k * 7) % 5 - 2)); return put(1.0, (0, bell(f, .8, 7), .34), (.012, bell(f * 1.5, .5, 11), .16), (.05, bell(3900, .25, 22, 1.7), .16), (.085, bell(3600, .2, 26, 1.7), .10), (0, bp(noise(.02), 3000, 9000), .25))
def slam(): t = T(.6); return put(1.6, (0, np.sin(6.283 * (52 * t + 60 * (1 - np.exp(-t * 24)) / 24)) * np.exp(-t * 9), 1.5), (0, lp(noise(.12), 1800) * np.exp(-T(.12) * 34), 2.2), (0, bonk(), .9), (.004, thud(), 1.4), (.05, thud(), .5), *[(.03 + .55 * rng.random() ** 1.5, bell(rng.uniform(1900, 4600), .22, 24), .13) for _ in range(16)])
def glass(): return put(1.4, *[(.075 * i * (1 - .035 * i), bell(3050 + 40 * (i % 3), .16, 30, 1.6), .30 * .82 ** i) for i in range(13)])
def balls(): return put(1.3, *[(x, lp(thud(), 700), g) for x, g in ((0, .9), (.13, .7), (.22, .8), (.33, .45), (.41, .5), (.55, .3), (.62, .35), (.8, .2))])
def chirp(a, b, d): t = T(d); f = a + (b - a) * t / d; x = 2 * ((np.cumsum(f) / SR) % 1) - 1; return bp(x, 900, 5200) * np.sin(np.pi * t / d) ** .7
def squeak(): return put(1.62, *[(x, chirp(1150 + 90 * i, 1500 + 90 * i, .10), .20 + .02 * i) for i, x in enumerate((.04, .27, .48, .67, .84, .99, 1.13, 1.26, 1.38, 1.49))])
def shovel(): n = noise(1.4); t = T(1.4); return put(1.45, (0, bp(n, 1400, 5200) * (.55 + .45 * np.sin(6.283 * 3.4 * t)) * np.minimum(1, (1.4 - t) / .1), .20), *[(x, chirp(1250, 1650, .13), .22) for x in (.1, .42, .74, 1.06)], *[(x, lp(thud(), 600), .35) for x in (.25, .6, .95)])
def clock(): return put(5.4, *[(.5 * i, (bell(1500, .05, 90, 1.9) if i % 2 else bell(1150, .06, 80, 1.9)) + 0, .20) for i in range(11)])
def wake(): return put(.4, (0, chirp(500, 1500, .09), .35), (.09, bell(2600, .25, 18), .15))
def crash():
    L = [(0, slam(), .9)] + [(.03 + 1.0 * rng.random() ** 1.5, bell(rng.uniform(1700, 5600), .4, 14), .20) for _ in range(34)] + [(.02, bp(noise(.7), 2200, 9000) * np.exp(-T(.7) * 7), .8)]; t0, g = .42, .11                                                 # and one lid that takes its time
    for i in range(24): L.append((t0, bell(980, .10, 40, 2.2), .30 * .97 ** i)); t0 += g; g *= .885
    return put(1.9, *L)
def lounge(d):
    """Restaurant piano, played until the table is hit."""
    b = np.zeros(int(d * SR) + SR); hz = lambda m: 440 * 2 ** ((m - 69) / 12); key = lambda m, x=.9: (lambda t: (np.sin(6.283 * hz(m) * t) + .45 * np.sin(6.283 * 2 * hz(m) * t) * np.exp(-t * 3) + .18 * np.sin(6.283 * 3 * hz(m) * t) * np.exp(-t * 6)) * np.exp(-t * 3.4) * np.minimum(1, t / .004))(T(x))
    for x, m, g in ((0, 45, .5), (0, 72, .35), (.2, 57, .22), (.2, 61, .22), (.2, 64, .22), (.4, 76, .3), (.4, 57, .2), (.4, 61, .2), (.6, 50, .5), (.6, 78, .34), (.8, 57, .22), (.8, 62, .22), (.8, 66, .22), (1.0, 81, .32), (1.0, 57, .2), (1.0, 62, .2), (1.2, 52, .5), (1.2, 80, .34), (1.4, 56, .22), (1.4, 62, .22), (1.4, 68, .22)): y = key(m); i = int(x * SR); b[i:i + len(y)] += y[:len(b) - i] * g
    if d > 1.8: n = int(1.6 * SR); one = b[:n + SR].copy(); b = np.zeros(int(d * SR) + 3 * SR); [np.add.at(b, slice(i, i + len(one)), one) for i in range(0, int(d * SR), n)]          # round and round
    b = b[:int(d * SR)]; b[-300:] *= np.linspace(1, 0, 300); return b
def squeak2(): return put(.7, *[(x, chirp(1300 + 120 * i, 1750 + 120 * i, .09), .22) for i, x in enumerate((.02, .17, .30))])
def roll():
    """A meatball crossing a wooden floor, slower and slower."""
    d = 2.4; t = T(d); ph = np.cumsum(7.5 * np.exp(-t * .75)) / SR; return lp(noise(d), 520) * (.35 + .65 * np.abs(np.sin(6.283 * ph / 2)) ** 3) * np.minimum(1, t / .08) * np.exp(-t * .55) * 1.1
def tap(): return put(.5, (0, lp(thud(), 900), .9), (.004, bell(420, .12, 40, 1.8), .25), (.21, lp(thud(), 700), .3))
def hall():
    """Twenty waiters, falling."""
    d = 6.9; r = np.random.default_rng(3); L = []
    for i in range(20):
        for n in range(-1, 5):
            x = (n * 1.75 - .37 * i) % 7 + r.uniform(.6, .95)
            if x < d - .3: L += [(x, lp(thud(), r.uniform(600, 1300)), r.uniform(.25, .6)), (x + .03, bell(r.uniform(900, 2300), .25, 16), r.uniform(.05, .14))]
    return put(d, *L)
def stop(): return put(.4, (0, chirp(1900, 300, .16), .5), (.0, bp(noise(.16), 700, 3500) * np.hanning(int(.16 * SR)), .4))
def whoosh(): d = .3; return bp(noise(d), 500, 2600) * np.hanning(int(d * SR)) * .8
def clock3(): return clock()[:int(2.75 * SR)]
def angels(d):
    """A choir, for the one time it goes well."""
    t = T(d); b = np.zeros(len(t)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    for c, (x, C) in enumerate(((0, (50, 57, 62, 66, 69)), (d * .5, (52, 59, 64, 68, 71)))):
        on = np.clip((t - x) / .6, 0, 1) * (np.clip((d * .5 + .5 - t) / .6, 0, 1) if c == 0 else 1)
        for m in C:
            for k in (-.12, .0, .11): f = hz(m + k * .6); w = 6.283 * f * t + .35 * np.sin(6.283 * (5.1 + k) * t + m); b += (np.sin(w) + .5 * np.sin(2 * w) + .3 * np.sin(3 * w) + .12 * np.sin(5 * w)) * on * .055
    b = lp(b, 2600); b[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); return b * np.minimum(1, t / .5)
SOUND = dict(squeak2=squeak2, roll=roll, tap=tap, hall=hall, stop=stop, whoosh=whoosh, clock3=clock3, squeak=squeak, slam=slam, glass=glass, balls=balls, shovel=shovel, clock=clock, blinkopen=wake, crash=crash)

def audio(path):
    n = int(END * SR); fx, vo = np.zeros((n + 3 * SR, 2)), np.zeros(n + 3 * SR); room = lp(noise(END), 420); room[int(DARK * SR):] = 0; mix(fx, room, 0, .022); [mix(fx, dict(lounge=lounge, angels=angels).get(k)(b - a), a, g) for a, b, k, g in J["music"]]
    for t, k, g in J["fx"]: mix(fx, SOUND[k](), t, g)
    for i, t in enumerate(J["coins"]): mix(fx, ding(i), t, .85, .15)
    for s in J["say"]:
        sr, x = wavfile.read(s["wav"]); x = x.astype(float) / 32768; r = np.sqrt((x ** 2).mean()); x *= dict(me=.115, gerald=.125, margaret=.115)[s["who"]] / r * (.75 if not s["words"] else 1); i = int(s["t"] * SR); vo[i:i + len(x)] += np.tanh(x * 1.1) / 1.1
    talk = np.clip(sosfilt(butter(1, 5, "low", fs=SR, output="sos"), (np.abs(vo) > .01).astype(float)) * 1.7, 0, 1); o = fx[:n] * (1 - .5 * talk[:n, None]) + vo[:n, None] * 1.25; o = np.tanh(o * 1.15) * .86; wavfile.write(path, SR, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--sheet") + 2:]]; L = [picture(t).resize((324, 576)) for t in ts]; n = min(8, len(L)); s = Image.new("RGB", (324 * n, 576 * math.ceil(len(L) / n))); [s.paste(x, (i % n * 324, i // n * 576)) for i, x in enumerate(L)]; s.save(sys.argv[sys.argv.index("--sheet") + 1]); sys.exit()
    audio(work + "/sound.wav"); X = Pool(os.cpu_count()); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", work + "/sound.wav", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=.80:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE); [ff.stdin.write(b) for b in X.imap(raw, range(round(END * FPS)), 8)]; ff.stdin.close(); sys.exit(ff.wait())
