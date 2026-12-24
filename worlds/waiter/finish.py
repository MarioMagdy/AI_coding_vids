"""Puts the scene together: python finish.py <work folder> <out.mp4> [--sheet picture.png]

Enlarges the frames, adds captions, the coin counter, a shake on the slam and slow push-ins, then makes the sound.
"""
import json, math, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/..", HERE + "/../../render"]
from mixer import SR, T, put, mix, butter, sosfilt; from sound import bonk, thud, tek, bp, lp
W, H, FPS = 1080, 1920, 24; work, out = sys.argv[1:3]; J = json.load(open(work + "/story/story.json")); END = J["end"]; rng = np.random.default_rng(8); clamp = lambda x, a=0., b=1.: max(a, min(b, x))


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
def shake(t): a = t - J["slam"]; b = t - 5.76; return sum(m * math.exp(-9 * u) * math.sin(u * 70 + p) for u, m, p in ((a, 26, 0), (b, 16, 1)) if u > 0), sum(m * math.exp(-9 * u) * math.cos(u * 58 + p) for u, m, p in ((a, 34, 0), (b, 20, 1)) if u > 0)
PUSH = dict(over=(1, 1.03), side=(1.0, 1.04), close=(1.0, 1.06), face=(1.0, 1.13), lady=(1.05, 1.10), night=(1.0, 1.06), eye=(1.0, 1.10)); CENTRE = dict(face=(.36, .60), close=(.35, .55), lady=(.5, .25), eye=(.42, .55), night=(.80, .55))
def repair(d, im, cache={}):
    """A corrected piece of the picture (film.py lap), laid over shots that were filmed before it."""
    if d not in cache:
        cache[d] = None
        if os.path.exists(d + "/lap.json"): b = json.load(open(d + "/lap.json")); w, h = im.size; q = (int(b[0] * w) + 9, int((1 - b[3]) * h) + 9, w if b[1] == 1 else int(b[1] * w) - 9, int((1 - b[2]) * h) - 9); m = Image.new("L", im.size, 0); m.paste(255, q); cache[d] = Image.open(d + "/lap.png").convert("RGB"), m.filter(ImageFilter.BoxBlur(5))
    return im if cache[d] is None else Image.composite(cache[d][0], im, cache[d][1])
NIGHT = [round(255 * (1 - (1 - v / 255) ** 1.45)) for v in range(256)] * 3             # phones are watched in daylight
def count(t): n = sum(c <= t for c in J["coins"]); return n + (21600 - 23 if t >= 28.2 else 0), max([c for c in J["coins"] if c <= t], default=-9)

def picture(t):
    k, (name, a, b) = next((i, s) for i, s in enumerate(J["shots"]) if s[1] <= t < s[2] or i == len(J["shots"]) - 1)
    if name == "black": return Image.new("RGB", (W, H), "#000000")
    f = f"{work}/frames/{k:02d}_{name}/{round(t * FPS):05d}.png"; im = Image.open(f).convert("RGB") if os.path.exists(f) else Image.new("RGB", (648, 1152), "#444444"); im = repair(os.path.dirname(f), im); w, h = im.size; u = (t - a) / (b - a); z0, z1 = PUSH.get(name, (1, 1)); z = (z0 + (z1 - z0) * u) * (1.02 if name in ("over", "first") else 1); cx, cy = CENTRE.get(name, (.5, .5)); sx, sy = shake(t); q = w / W / z
    im = im.transform((W, H), Image.AFFINE, (q, 0, cx * w - cx * W * q + sx * q, 0, q, cy * h - cy * H * q + sy * q), Image.BICUBIC).filter(ImageFilter.UnsharpMask(1.6, 55, 2)); im = im.point(NIGHT) if name in ("night", "eye") else im; d = ImageDraw.Draw(im)
    for s in J["say"]:
        if s["words"] and s["t"] - .02 <= t < (J["slam"] if s["words"].endswith("-") else max(s["end"] + .25, s["t"] + .8)) and not any(o["t"] <= t and o["t"] > s["t"] for o in J["say"] if o["words"]) and t < b and (t < s["end"] or s["t"] >= a - .3): p = clamp((t - s["t"] + .06) / .12); words(d, s["words"], W / 2, 470, 88, WHO[s["who"]], .82 + .18 * p + .05 * math.sin(math.pi * p))
    for x, y, l in J["labels"]:
        if x <= t < y: big = not l.startswith("reinf"); words(d, l, W / 2, (470 if "later" in l else 300) if big else 1500, 92 if big else 46, "#ffd257" if big else "#ffffff", 1)
    n, last = count(t)
    if n and name not in ("first", "floor"):
        p = 1 + .22 * math.exp(-10 * (t - last)); y = 215; x = 930; tx = f"{n:,}"; r = 27 * p; wd = font(66).getlength(tx); d.ellipse([x - wd - 62 - r, y - r, x - wd - 62 + r, y + r], fill="#ffc72e", outline="#1a120d", width=6); d.ellipse([x - wd - 62 - r * .55, y - r * .55, x - wd - 62 + r * .55, y + r * .55], outline="#c98a10", width=4); words(d, tx, x, y, 66, "#ffffff", 1, "rm")
    return im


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
    b = b[:int(d * SR)]; b[-300:] *= np.linspace(1, 0, 300); return b
SOUND = dict(squeak=squeak, slam=slam, glass=glass, balls=balls, shovel=shovel, clock=clock, blinkopen=wake, crash=crash)

def audio(path):
    n = int(END * SR); fx, vo = np.zeros((n + 3 * SR, 2)), np.zeros(n + 3 * SR); room = lp(noise(END), 420); room[int(33.62 * SR):] = 0; mix(fx, room, 0, .022); mix(fx, lounge(J["slam"]), 0, .30)
    for t, k, g in J["fx"]: mix(fx, SOUND[k](), t, g)
    for i, t in enumerate(J["coins"]): mix(fx, ding(i), t, .85, .15)
    for s in J["say"]:
        sr, x = wavfile.read(s["wav"]); x = x.astype(float) / 32768; r = np.sqrt((x ** 2).mean()); x *= dict(me=.115, gerald=.125, margaret=.115)[s["who"]] / r * (.75 if not s["words"] else 1); i = int(s["t"] * SR); vo[i:i + len(x)] += np.tanh(x * 1.1) / 1.1
    talk = np.clip(sosfilt(butter(1, 5, "low", fs=SR, output="sos"), (np.abs(vo) > .01).astype(float)) * 1.7, 0, 1); o = fx[:n] * (1 - .5 * talk[:n, None]) + vo[:n, None] * 1.25; o = np.tanh(o * 1.15) * .86; wavfile.write(path, SR, (o * 32767).astype(np.int16))


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--sheet") + 2:]]; L = [picture(t).resize((324, 576)) for t in ts]; n = min(8, len(L)); s = Image.new("RGB", (324 * n, 576 * math.ceil(len(L) / n))); [s.paste(x, (i % n * 324, i // n * 576)) for i, x in enumerate(L)]; s.save(sys.argv[sys.argv.index("--sheet") + 1]); sys.exit()
    audio(work + "/sound.wav"); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", work + "/sound.wav", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE); [ff.stdin.write(picture(k / FPS).tobytes()) for k in range(round(END * FPS))]; ff.stdin.close(); sys.exit(ff.wait())
