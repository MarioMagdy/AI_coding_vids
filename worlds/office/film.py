"""My AI got an office job: the edit, the picture and the sound.   python film.py <office.json> <voice folder> <out.mp4> [--still 1,2.5]

Everything Dave and the boss do comes from the training days saved by learn.py; the numbers on screen are counted there too.
"""
import json, math, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw
from draw import *
sys.path.append(HERE + "/../../render"); from sound import SR, mix, thud, crowd, crickets, boom, env, lp
D = json.load(open(sys.argv[1])); V = json.load(open(sys.argv[2] + "/pc.json")); FPS = 30; DAYS = {d["day"]: d for d in D["days"]}
ST = ["type", "nap", "phone", "face"]; PX = 11.5                                 # pixels per metre
FILM = {k: np.array(v) for k, v in D["film"].items()}; R2 = {d["day"]: d for d in D["rule2"]}; LAST = max(R2)


def world(img, f, k, day=None, happy=False, force=None, boss_on=True, t=0.0, dayfrac=None, keys=None):
    """One moment of a real day. k: second of the day (with a fraction)."""
    d = ImageDraw.Draw(img); i = min(int(k), len(f) - 2); u = k - i; x0, dr, st, hit, sc, ky = f[i]; x1 = f[i + 1][0]; x = x0 if x0 > 50 or x1 > 50 else x0 + (x1 - x0) * u; room(d, i / DAYLEN if dayfrac is None else dayfrac, t); near = x0 < 50; seen = near and abs(x0) <= 4 and x0 * dr <= 0
    s = force or ("caught" if sc or hit else ST[int(st)]); mood = "angry" if sc or hit else "happy" if happy and near and s in ("type", "face") else "walk" if x1 != x0 else ""
    if near and boss_on: boss(d, 108 + x * PX, int(dr), mood, t)
    partition(d); dave(d, s, t, keys=s in ("type", "caught"), look=int(np.clip(x, -1, 1) * 2) if near and s in ("caught", "phone") else 0); desk(d, s, t, keys=s in ("type", "face"))
    if s == "nap": zzz(d, 140, 162, t)
    if near and boss_on and (sc or hit): bubble(d, 108 + x * PX, 80, "DAVE!", tip=round(108 + x * PX))
    if near and not (sc or hit) and 4 < abs(x) and (i % 2): q = 14 if x < 0 else 202; text(d, q if abs(x) > 7 else 108 + x * PX, 152 if abs(x) > 7 else 90, "tap", SMALL(), "#cfd6ff")
    return d
DAYLEN = 8 * 3600


def clock(k): m = 540 + int(k) // 60; return f"{(m // 60 - 1) % 12 + 1}:{m % 60:02d}"
def hud(d, l, r=None, c=YEL): text(d, 12, 48, l, SMALL(), c, a="lm"); r and text(d, 204, 48, r, SMALL(), "#ffffff", a="rm")
def title(d, s, y=78, c=YEL, z=24): text(d, 108, y, s, BIG(z), c)


# ---- the edit: (name, seconds, picture(img, t), spoken [(id, when)], sounds [(name, when, loudness)], music)
SHOTS = []
def L(id): v = V[id][0]; return v["b0"] - v["a"]
def shot(name, dur, pic, say=(), sfx=(), music="office"): SHOTS.append(dict(name=name, dur=round(dur * FPS) / FPS, pic=pic, say=say, sfx=sfx, music=music))
def find(f, ok, a=0): return next(i for i in range(a, len(f) - 1) if ok(f, i))
near = lambda f, i: f[i][0] < 50
EX = FILM["exam"]; k0 = find(EX, near, 200)                                     # the first visit of a perfect day
def hook(img, t):
    k = k0 + 9 + t * 3.0; d = world(img, EX, k, t=t, dayfrac=.12); title(d, "MY AI GOT\nAN OFFICE JOB", 36)
shot("hook", 3.6, hook, [("who", .1), ("job", 1.0)], [("step", x, .5) for x in np.arange(0, 1.4, .33)] + [("snore", 2.5, .5)])

def rule1(img, t):
    d = world(img, EX, k0 + 11, t=t, dayfrac=.12, force="type"); note(img, "Don't get caught\ndoing nothing.", "RULE 1", t)
shot("rule", 2.95, rule1, [("rule", .15), ("dont", 1.2)], [("slap", .02, .9)])

F1 = FILM["1"]; hits = [i for i in range(len(F1)) if F1[i][3]]; h0 = hits[0]
def day1(img, t):
    k = h0 - 9 + t * 5 if t < 1.9 else h0 + .5 + (t - 1.9) * 1.5; d = world(img, F1, k, t=t, dayfrac=.02); hud(d, "DAY 1", clock(k)); title(d, "DAY 1", 32 if t < 1.5 else -40)
    if t > 1.8: title(d, "CAUGHT!", 32, RED)
shot("day1", 3.0, day1, [("d1", .1), ("caught", 2.0)], [("step", x, .5) for x in np.arange(.5, 1.8, .2)] + [("alarm", 1.8, .9)], music="sneak")
def lapse(img, t):
    u = min(1, t / 1.9); k = u * (len(F1) - 2); n = int(np.searchsorted(hits, k)); h = hits[min(n, len(hits) - 1)]; d = world(img, F1, h + (t * 9 % 1) * 3, t=t, dayfrac=u); hud(d, "DAY 1", clock(k)); text(d, 108, 34, str(n if u < 1 else len(hits)), BIG(50), RED); text(d, 108, 66, "TIMES CAUGHT", SMALL(), "#ffffff")
shot("lapse", 2.75, lapse, [("c248", .5)], [("blip", x, .35) for x in np.arange(0, 1.9, .07)] + [("alarm", 1.9, .7)], music="sneak")

def bars(d, upto, x0=18, y0=196, h=118, w=6):
    for n in range(1, 31):
        if n > upto: break
        c = DAYS[n]["caught"]; b = round(h * c / 248); d.rectangle([x0 + (n - 1) * w, y0 - b, x0 + (n - 1) * w + w - 2, y0], fill=RED if c else GRN)
def chart(img, t):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill="#161334"); [d.line([0, y, W, y], fill="#1c1840") for y in range(0, H, 4)]; n = min(19, 1 + int(t / .085)); text(d, 108, 48, "CAUGHT PER DAY", SMALL(), "#ffffff"); bars(d, n); d.line([16, 197, 200, 197], fill="#ffffff"); text(d, 108, 212, f"DAY {n}", BIG(28), YEL); text(d, 108, 240, f"{DAYS[n]['caught']}", BIG(44), RED if DAYS[n]["caught"] else GRN)
shot("chart", 2.75, chart, [("d19", 1.75)], [("blip", .085 * i, .3) for i in range(19)] + [("ding", 1.65, .6)], music="sneak")
F19 = FILM["19"]                                                               # nap, phone, type while the boss walks past, nap: a real visit on day 19
def visit(f, i):
    x, a = f[i:i + 17, 0], [int(q) for q in f[i:i + 17, 2]]
    return abs(x[0]) == 9 and x[0] * f[i][1] < 0 and x[-1] * x[0] < 0 and 3 not in a and a[0] == 1 and a[-1] == 1 and 2 in a and 0 in a
k19 = find(F19, visit, 3600)
def perfect(img, t):
    k = k19 - .5 + t * 4.9; d = world(img, F19, k, t=t, happy=True); hud(d, "DAY 19", clock(k)); text(d, 204, 60, "CAUGHT 0", SMALL(), GRN, a="rm")
shot("perfect", 3.4, perfect, [("never", .3)], [("snore", .05, .4)] + [("step", x, .5) for x in np.arange(.4, 3.2, .21)], music="sneak")

def worked(img, t):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill="#161334"); [d.line([0, y, W, y], fill="#1c1840") for y in range(0, H, 4)]; m = DAYS[19]["worked"]; u = min(1, t / 1.0); text(d, 108, 60, "ONE DAY AT WORK", SMALL(), "#ffffff"); d.rectangle([17, 84, 199, 122], fill="#ffffff"); d.rectangle([18, 85, 198, 121], fill=NAPC); d.rectangle([18, 85, 18 + round(180 * m / 480 * u), 121], fill=TYPC); text(d, 126, 103, "DOING NOTHING", SMALL(), "#dfe6ff", None); text(d, 20, 134, "WORK", SMALL(), GRN, a="lm")
    if t > 1.0: text(d, 108, 170, f"{round(m)} MIN", BIG(46), GRN); text(d, 108, 204, "OF 8 HOURS", BIG(22), "#ffffff")
shot("worked", 2.75, worked, [("work", .15)], [("ding", 1.0, .6)], music=None)

# ---- his whole brain: what he does at each distance while the footsteps come closer (read off a real, perfect day)
def policy(T, path=None):
    """What he would do at each distance while the steps come closer. path: what he is doing when the boss gets there on a perfect day."""
    T = np.array(T); out, st = {0: int(T[0][0][1])}, {}
    if path is None:
        s = 1
        for h in range(9, 0, -1): st[h] = s; s = int(T[h][1][s])
    path = path or st
    for h in range(9, 0, -1): out[h] = int(T[h][1][path[h]])
    return out, path
P, PATH = policy(D["table"]["30"]); MIN = [policy(T, PATH)[0] for T in D["minutes"]]; ROWS = [0, 9, 8, 7, 6, 5, 4, 3, 2, 1]; NAME = {0: "TYPE", 1: "NAP", 2: "PHONE", 3: "FACE"}; COL = {0: TYPC, 1: NAPC, 2: PHOC, 3: "#c98a1b"}; assert P[0] == 1
def brain(img, t, C, G):
    """C: (rows to point at, when). G: from when to when his first day at work runs past."""
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill="#0d1f1b"); [d.line([0, y, W, y], fill="#10261f") for y in range(0, H, 3)]; text(d, 108, 47, "DAVE'S WHOLE BRAIN", SMALL(), GLOW); text(d, 62, 62, "HE HEARS", SMALL(), "#8fb5a6", None); text(d, 158, 62, "HE DOES", SMALL(), "#8fb5a6", None); cur = ([r for r, w in C if t >= w] or [None])[-1]; since = 9
    m = lambda t: int(max(0, min(1, (t - G[0]) / (G[1] - G[0]))) ** 2.2 * (len(MIN) - 1)); done = t > G[1] + .25; tab = P if done else MIN[m(t)]; was = tab if done or t < G[0] else MIN[m(t - .1)]
    if not done: since = 0.2
    for i, r in enumerate(ROWS):
        y = 72 + i * 16; hot = cur is not None and r in cur; dim = cur is not None and not hot; new = tab[r] != was[r] and since < .3
        if t < .15 + i * .05: continue
        d.rectangle([10, y, 113, y + 13], fill="#17352d" if not hot else "#2d5c4c"); text(d, 62, y + 7, "nothing" if r == 0 else f"steps {r}m", SMALL(), "#ffffff" if hot else "#a9c9bd" if not dim else "#4d6e62", None); c = COL[tab[r]]; d.rectangle([117, y, 205, y + 13], fill=c if not dim else mixc(c, "#0d1f1b", .7)); text(d, 161, y + 7, NAME[tab[r]], SMALL(), "#ffffff" if not dim else "#5b7a70", None)
        if hot or new: d.rectangle([117, y, 205, y + 13], outline="#ffffff")
        if hot: d.rectangle([10, y, 113, y + 13], outline="#ffffff")
    text(d, 108, 242, "DAY 30" if done else f"DAY 1, {clock(m(t) * 60)}", SMALL(), "#ffffff"); text(d, 108, 257, "(ALGORITHM: Q-LEARNING)", SMALL(), YEL, w=1)
NEAR, FAR, NONE = [1, 2, 3, 4, 5], [6, 7, 8, 9], [0]
g1 = (2.45, 4.6); b1 = [(NONE, 5.15), (NEAR, 6.75), (FAR, 8.55)]
shot("brain", 10.6, lambda img, t: brain(img, t, b1, g1), [("brain", .1), ("table", 1.45), ("box", 2.4), ("quiet", 5.2), ("nap", 5.95), ("close", 6.8), ("type", 7.7), ("far", 8.6), ("phone", 9.8)], [("blip", .15 + i * .05, .3) for i in range(10)] + [("blip", x, .3) for x in np.arange(2.45, 4.6, .11)] + [("ding", 4.85, .4)] + [("pop", x, .5) for x in (5.95, 7.7, 9.8)], music="think")
def whyshot(img, t):
    k = k0 - .6 + t * 1.8; d = world(img, EX, k, t=t, dayfrac=.5); s = ST[int(EX[int(k)][2])]; title(d, {"nap": "NAP", "phone": "PHONE", "type": "TYPE"}[s], 30, COL[ST.index(s)], 32)
shot("why", 2.9, whyshot, [("why", .2)], [("step", x, .5) for x in np.arange(.5, 3.2, .4)], music="think")

F2 = FILM["rule2_1"]; first = R2[1]["first"]
def rule2(img, t): d = world(img, EX, k0 + 11, t=t, dayfrac=.12, force="type", happy=True); t > 1.05 and note(img, "1 point for\nevery key", "RULE 2", t - 1.05)
shot("rule2", 3.4, rule2, [("rule2", .1), ("key", 1.3)], [("slap", 1.07, .9)])
def stare(img, t):
    u = min(1, t / 1.5); d = world(img, EX, 5, t=t, dayfrac=.14, force="stare" if t < 1.75 else "face"); s = int(first * u); text(d, 108, 36, f"{s // 60}:{s % 60:02d}", BIG(44), YEL)
    if t >= 1.75:
        for j in range(int((t - 1.75) * 40)):
            a = t - 1.75 - j / 40; x = 108 + math.sin(j * 2.4) * 95 * min(1, a * 1.6); y = 205 - 150 * a + 95 * a * a + math.cos(j * 1.7) * 14
            if a < 2.2 and y < 262: text(d, x, y, "jJ"[j % 9 == 0], SMALL(), [GLOW, "#ffffff", YEL][j % 3], w=1)
shot("stare", 3.9, stare, [("three", .3)], [("tick", x, .3) for x in np.arange(0, 1.5, .125)] + [("thud", 1.75, 1.0), ("rattle", 1.85, .7)], music=None)
F3 = FILM[f"rule2_{LAST}"]
def million(img, t):
    u = min(1, t / 2.0) ** 1.5; k = u * (len(F3) - 2); d = world(img, F3, k, t=t, dayfrac=u, happy=True); hud(d, f"DAY {LAST}", clock(k)); text(d, 108, 80, f"{R2[LAST]['keys'] if u >= 1 else int(k * 30):,}", BIG(40), YEL); text(d, 108, 108, "KEYS PRESSED", SMALL(), "#ffffff"); u >= 1 and text(d, 108, 126, "WORKED: 0 MINUTES", SMALL(), RED)
    for j in range(26): a = (t * 1.3 + j * .137) % 1; text(d, 108 + math.sin(j * 2.4) * 92 * a, 200 - 92 * a, "j", SMALL(), mixc("#7dffb0", "#2c3563", a), None)
shot("million", 3.0, million, [], [("rattle", 0, .5), ("rattle", 1.0, .5), ("ding", 2.0, .8)], music="office")

def month(img, t):
    d = ImageDraw.Draw(img); room(d, .3, t); d.rectangle([0, 160, W, H], fill="#1f2650"); boss(d, 46, 1, "happy", t); d.rectangle([0, 164, W, 260], fill="#55649f"); d.rectangle([0, 161, W, 165], fill="#c9d1f2")
    d.rectangle([79, 71, 197, 223], fill=INK); d.rectangle([80, 72, 196, 222], fill="#e3b341"); d.rectangle([85, 77, 191, 217], fill="#f7e9c0"); text(d, 138, 90, "EMPLOYEE", BIG(22), "#a1261f", None); text(d, 138, 107, "OF THE MONTH", SMALL(), INK, None); p = Image.new("RGB", (W, H), "#7fb7ff"); q = ImageDraw.Draw(p); dave(q, "face", t); desk(q, "face", t); p = p.crop((58, 160, 158, 228)); img.paste(p, (88, 120)); d.rectangle([88, 192, 188, 208], fill="#a1261f"); text(d, 138, 200, "DAVE (AI)", SMALL(), "#ffffff", None)
    for j in range(40): y = (j * 37 + t * (60 + j % 7 * 12)) % 270; x = (j * 53 + 6 * math.sin(t * 4 + j)) % W; d.rectangle([x, y, x + 2, y + 3], fill=[RED, YEL, GRN, "#7fe0ff", "#ff9ec7"][j % 5])
shot("month", 2.6, month, [("month", .35)], [("fanfare", .05, .9), ("crowd", .2, .5)], music=None)
def law(img, t):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, H], fill="#161334"); [d.line([0, y, W, y], fill="#1c1840") for y in range(0, H, 4)]; text(d, 108, 62, "YOU GET WHAT\nYOU MEASURE", BIG(28), "#ffffff"); p = Image.new("RGB", (W, H), "#161334"); q = ImageDraw.Draw(p); dave(q, "face", t); desk(q, "face", t); zzz(q, 140, 172, t); img.paste(p.crop((0, 140, W, 262)), (0, 140))
    if t > 1.55:
        k = 1 + max(0, .14 - (t - 1.55)) * 8; s = Image.new("RGBA", (188, 58), (0, 0, 0, 0)); e = ImageDraw.Draw(s); e.rectangle([1, 1, 186, 56], fill=(22, 19, 52, 235), outline=GRN, width=3); text(e, 94, 20, "TECHNICALLY,", BIG(24), GRN, None); text(e, 94, 41, "IT WORKED", BIG(24), GRN, None); s = s.rotate(5, Image.NEAREST, expand=True); s = s.resize((round(s.width * k), round(s.height * k)), Image.NEAREST); img.paste(s, (108 - s.width // 2, 142 - s.height // 2), s)
shot("law", 4.3, law, [("law", .15), ("tech", 1.6), ("worked", 2.75)], [("slap", 1.55, 1.0), ("snore", 3.4, .4)], music=None)


def subs(d, s, t):
    for k, (id, at) in enumerate(s["say"]):
        v = V[id][0]; end = at + v["b0"] - v["a"]; nxt = s["say"][k + 1][1] if k + 1 < len(s["say"]) else 99
        if at - .05 <= t < min(end + .28, nxt - .05):
            w = [(q, at + x[1] - v["a"]) for q, x in zip(v["text"].split(), v["words"])]; f = BIG(22); lines = [[]]; n = 0
            for i, (q, a) in enumerate(w):
                m = d.textlength(q + " ", font=f)
                if n and n + m > 200: lines.append([]); n = 0
                lines[-1].append((q, a, w[i + 1][1] if i + 1 < len(w) else end, m)); n += m
            for j, l in enumerate(lines):
                x = 108 - (sum(q[3] for q in l) - d.textlength(" ", font=f)) / 2; y = 286 + j * 23
                for q, a, b, m in l: text(d, round(x), y, q, f, YEL if a - .03 <= t < b else "#ffffff", a="lm"); x += m


# ---- sound: a small games console
def tone(f, d, kind="sq", duty=.5): t = np.arange(int(d * SR)) / SR; p = (t * f) % 1; return (np.where(p < duty, 1., -1.) if kind == "sq" else 4 * np.abs(p - .5) - 1) * np.minimum(1, (d - t) / .02)
def noise(d, r=1, seed=1): n = int(d * SR); x = np.random.default_rng(seed).uniform(-1, 1, n // r + 1); return np.repeat(x, r)[:n]
FX = dict(
    step=lambda: np.r_[lp(noise(.07, 6), 500) * np.linspace(1, 0, int(.07 * SR)) * 2.2], blip=lambda: tone(880, .035, duty=.25) * .5, ding=lambda: np.r_[tone(1047, .07, duty=.25), tone(1568, .22, duty=.25) * np.linspace(1, 0, int(.22 * SR))] * .5, pop=lambda: tone(660, .06, duty=.5) * .6, tick=lambda: tone(1800, .012) * .5,
    alarm=lambda: np.concatenate([tone(f, .07, duty=.5) for f in (740, 523, 740, 523, 370)]) * .7, slap=lambda: noise(.12, 3) * np.linspace(1, 0, int(.12 * SR)) ** 2, snore=lambda: np.r_[lp(noise(.55, 9), 260) * np.sin(np.linspace(0, 3.14, int(.55 * SR))) * 2.2, np.zeros(int(.25 * SR)), tone(700, .3, "tri") * np.sin(np.linspace(0, 3.14, int(.3 * SR))) * .22],
    rattle=lambda: sum((np.pad(noise(.018, 2, k) * .7, (int((k / 30 + .006 * math.sin(k)) * SR), int(2.6 * SR)))[:int(2.6 * SR)] for k in range(1, 72)), np.zeros(int(2.6 * SR))), fanfare=lambda: np.concatenate([tone(f, d, duty=.25) for f, d in ((523, .11), (523, .11), (523, .11), (698, .3), (622, .11), (698, .11), (784, .55))]) * .55, thud=thud, crowd=crowd)
def tune(kind, dur):
    b = np.zeros(int(dur * SR) + SR); bpm, bass, lead = dict(office=(126, [131, 131, 98, 98, 110, 110, 87, 98], [523, 0, 659, 784, 0, 659, 523, 0, 587, 0, 698, 880, 0, 698, 587, 494]), sneak=(104, [82, 0, 82, 98, 0, 82, 73, 0], [330, 0, 0, 392, 0, 0, 311, 0, 330, 0, 0, 294, 0, 0, 247, 0]), think=(112, [110, 165, 131, 165, 98, 147, 123, 147], [440, 0, 523, 0, 659, 0, 523, 0, 392, 0, 494, 0, 587, 0, 494, 0]))[kind]; q = 60 / bpm / 2
    for i in range(int(dur / q) + 1):
        j = int(i * q * SR); f = lead[i % 16]
        if f: x = tone(f, q * .8, duty=.25) * .10; b[j:j + len(x)] += x
        if i % 2 == 0 and bass[(i // 2) % 8]: x = tone(bass[(i // 2) % 8], q * 1.7, "tri") * .32; b[j:j + len(x)] += x
        x = noise(.03 if i % 4 != 2 else .09, 2 if i % 4 != 2 else 4, i) * (.05 if i % 4 != 2 else .13); x *= np.linspace(1, 0, len(x)); b[j:j + len(x)] += x
    return b[:int(dur * SR)]
def sound():
    from scipy.io import wavfile
    tot = sum(s["dur"] for s in SHOTS); N = int(tot * SR); fx, mu, vo = np.zeros((N + 3 * SR, 2)), np.zeros(N + SR), np.zeros(N + SR); at = 0; run = None
    for i, s in enumerate(SHOTS):
        for n, t, g in s["sfx"]: mix(fx, FX[n](), at + t, g * .55)
        for id, t in s["say"]:
            v = V[id][0]; sr, x = wavfile.read(v["file"]); x = x.astype(float) / 32768; x = x if x.ndim == 1 else x.mean(1); x = x[int(v["a"] * sr):int(v["b"] * sr)]; x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); x *= .13 / np.sqrt((x[np.abs(x) > .02] ** 2).mean()); j = int((at + t) * SR); vo[j:j + len(x)] += x
        if s["music"] and (i == 0 or SHOTS[i - 1]["music"] != s["music"]):
            d = 0; k = i
            while k < len(SHOTS) and SHOTS[k]["music"] == s["music"]: d += SHOTS[k]["dur"]; k += 1
            x = tune(s["music"], d); j = int(at * SR); mu[j:j + len(x)] += x
        at += s["dur"]
    from scipy.signal import butter, sosfilt
    talk = np.clip(sosfilt(butter(1, 3, "low", fs=SR, output="sos"), (np.abs(vo) > .01).astype(float)) * 1.6, 0, 1); out = fx[:N] * (1 - .45 * talk[:N, None]) + (mu[:N] * (1 - .6 * talk[:N]))[:, None] * .75 + vo[:N, None] * 1.5; out = np.tanh(out * 1.1); return out / np.abs(out).max() * .9


def frame(s, t):
    img = Image.new("RGB", (W, H), "#1f2650"); s["pic"](img, t); subs(ImageDraw.Draw(img), s, t); return img
if __name__ == "__main__":
    tot = sum(s["dur"] for s in SHOTS); print(f"{len(SHOTS)} shots, {tot:.1f} s"); out = sys.argv[3]
    if "--still" in sys.argv:                                                  # a contact sheet: every shot at a few moments
        n = float(sys.argv[sys.argv.index("--still") + 1]); F = [frame(s, t) for s in SHOTS for t in np.arange(.02, s["dur"], n)]; c = 12; im = Image.new("RGB", (W * c, H * math.ceil(len(F) / c)))
        for i, f in enumerate(F): im.paste(f, (i % c * W, i // c * H))
        im.save(out); sys.exit()
    from scipy.io import wavfile
    wavfile.write(out + ".wav", SR, (sound() * 32767).astype(np.int16))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-vf", "scale=1080:1920:flags=neighbor", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-2:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for s in SHOTS:
        for i in range(round(s["dur"] * FPS)): p.stdin.write(frame(s, i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(out + ".wav")
