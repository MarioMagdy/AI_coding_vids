"""Music, horns, impacts, flip-flops, sheep: all synthesised here, so none of it needs a licence.
Only the narrator (and the microbus conductor) come from outside, as audio files named in the edit.

python sound.py edit.json out.wav     edit.json is what episode.py writes
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, sosfilt

SR = 44100
rng = np.random.default_rng(4)
t_ = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
lp = lambda x, a: sosfilt(butter(2, a, "low", fs=SR, output="sos"), x)


def env(n, a, r):
    s = np.arange(n) / SR
    return np.minimum(1, s / a) * np.exp(-np.maximum(0, s - a) / r)


def horn(f=420, d=.35, single=False):
    t = t_(d)
    x = np.sign(np.sin(2 * np.pi * f * t)) * .8 if single else sum(np.sign(np.sin(2 * np.pi * f * m * t)) * .5 for m in (1, 1.26))
    return lp(x, 2600) * np.minimum(1, np.minimum(t, d - t) / .012) * .5


def microbus_horn():
    return np.concatenate([horn(f, d, True) for f, d in ((523, .11), (659, .11), (784, .11), (1046, .2), (784, .11), (1046, .32))])


def bonk():
    t = t_(.5)
    f = 90 + 520 * np.exp(-t * 26)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    x[:900] += rng.normal(0, .9, 900) * np.linspace(1, 0, 900)
    return (x + np.sin(2 * np.pi * 880 * t) * np.exp(-t * 38) * .5) * .95


def whistle(d=1.1):
    u = t_(d) / d
    f = 700 + 1100 * np.sin(np.pi * u)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 7 * u * d))) / SR) * np.sin(np.pi * u) ** .5 * .22


def slap():
    n = int(.07 * SR)
    return bp(rng.normal(0, 1, n), 700, 3800) * env(n, .001, .012) * 1.1


def thud():
    t = t_(.25)
    return np.sin(2 * np.pi * (60 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 18) * .8 + bp(rng.normal(0, 1, len(t)), 200, 1200) * np.exp(-t * 40) * .4


def pop():
    t = t_(.09)
    return np.sin(2 * np.pi * (500 + 5000 * t) * t) * np.exp(-t * 45) * .35


def passby(d=1.4):
    n = int(d * SR)
    return lp(rng.normal(0, 1, n), 700) * np.exp(-(np.linspace(-1, 1, n) * 2.4) ** 2) * .9


def ding():
    t = t_(1.2)
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 4) * g for f, g in ((1318, .3), (2637, .14), (3951, .06)))


def pluck(f, d, g=.996):
    n, N = int(d * SR), int(SR / f)
    ex = np.zeros(n)
    ex[:N] = lp(rng.uniform(-1, 1, N), 5200)
    a = np.zeros(N + 2)
    a[0], a[N], a[N + 1] = 1, -.5 * g, -.5 * g
    y = lfilter([1], a, ex) * np.minimum(1, (n - np.arange(n)) / 900)
    return y / (np.abs(y).max() + 1e-6) * .5


def tada():
    return np.concatenate([pluck(f, .13) for f in (587, 740, 880)] + [sum(pluck(f, 1.2) for f in (587, 740, 880, 1175)) * .6])


def dum():
    t = t_(.32)
    return np.sin(2 * np.pi * (72 * t + 2.2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11) * .9


def tek(g=1.0):
    n = int(.09 * SR)
    return (bp(rng.normal(0, 1, n), 1800, 7000) * env(n, .0005, .018) * .8 + np.sin(2 * np.pi * 640 * np.arange(n) / SR) * env(n, .0005, .015) * .4) * g


def oof():
    """Our own surprised grunt, made from scratch: a falling voice through two mouth resonances."""
    n = int(.24 * SR)
    t = np.arange(n) / SR
    f = 235 * float(rng.uniform(.85, 1.2)) * (1 - .45 * t / t[-1])
    x = 2 * ((np.cumsum(f) / SR) % 1) - 1 + .05 * rng.normal(0, 1, n)
    y = sum(sosfilt(butter(2, [c * .82, c * 1.2], "band", fs=SR, output="sos"), x) * g for c, g in ((480, 1), (870, .7), (2300, .12)))
    return y / (np.abs(y).max() + 1e-6) * np.minimum(1, t / .012) * np.minimum(1, (t[-1] - t) / .1)


NAMED = dict(oof=oof, ding=ding, tada=tada, pop=pop, whistle=whistle, thud=thud, microbus=microbus_horn, horn=horn, bonk=bonk)


def mix(b, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if 0 <= i < len(b):
        x = x[:len(b) - i]
        b[i:i + len(x), 0] += x * g * (1 - max(0, pan))
        b[i:i + len(x), 1] += x * g * (1 + min(0, pan))


NOTE = {c: 146.83 * 2 ** (k / 12) for c, k in dict(D=0, e=1, F=4, G=5, A=7, b=8, C=10, d=12).items()}
TUNE = ["D-eF-GF-", "e-DeF-e-", "A-bA-GF-", "GFe-D---", "d-CbA-b-", "A-GF-GA-", "bAGFGFe-", "e-F-D-D-"]


def music(b, a, z, bpm=112, g=.5):
    """Maqsum rhythm under a Hijaz tune on something oud-like."""
    s, T, bar = 60 / bpm / 2, a, 0
    while T < z - .05:
        for k, h in enumerate("DT-TD-T-"):
            u = T + k * s
            if u >= z:
                break
            if h != "-":
                mix(b, dum() if h == "D" else tek(), u, g * (.9 if h == "D" else .55), .1)
            elif rng.random() < .6:
                mix(b, tek(.35), u, g * .6, -.2)
            c = TUNE[bar % 8][k]
            if c != "-":
                mix(b, pluck(NOTE[c], s * 1.9), u, g * .62, -.12)
        T += 8 * s
        bar += 1


def baa(d=.75):
    t = t_(d)
    f = 330 * (1 - .12 * t / d) * (1 + .035 * np.sin(2 * np.pi * 9 * t))
    p = np.cumsum(f) / SR
    x = 2 * (p % 1) - 1
    y = bp(x, 600, 1100) * 1.2 + bp(x, 1700, 2500) * .7 + lp(x, 500) * .4
    return y * (.72 + .28 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, np.minimum(t / .04, (d - t) / .12)) * .9


def crickets(d=2.6):
    t = t_(d)
    return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > .1) * ((t % .82) < .34) * np.minimum(1, np.minimum(t, d - t) / .1) * .14


def scratch():
    d = .42
    t = t_(d)
    f = 300 + 2600 * np.abs(np.sin(np.pi * 2.5 * t / d))
    return (bp(rng.normal(0, 1, len(t)), 500, 5000) * .7 + np.sin(2 * np.pi * np.cumsum(f) / SR) * .35) * np.abs(np.sin(np.pi * 2.5 * t / d)) ** .5 * (1 - t / d) ** .3


def buzz():
    t = t_(.42)
    return lp(np.sign(np.sin(2 * np.pi * 118 * t)) + np.sign(np.sin(2 * np.pi * 147 * t)), 1500) * np.minimum(1, np.minimum(t, .42 - t) / .01) * .3


def coin():
    t = t_(.3)
    return np.where(t < .07, np.sin(2 * np.pi * 1175 * t), np.sin(2 * np.pi * 1760 * t)) * np.exp(-t * 9) * .3


def crowd(d=1.8):
    t, x = t_(d), 0
    for _ in range(26):
        f = float(rng.uniform(180, 420)) * (1 + .25 * np.minimum(1, t / .3)) * (1 + .02 * np.sin(2 * np.pi * rng.uniform(4, 7) * t + rng.uniform(0, 6)))
        x = x + (2 * ((np.cumsum(f) / SR + rng.random()) % 1) - 1) * np.minimum(1, np.maximum(0, t - rng.uniform(0, .25)) / .1)
    return (bp(x, 500, 1300) * .16 + bp(x, 2200, 3200) * .06) * np.minimum(1, (d - t) / .8) * .9


def ulu(d=1.3):
    """zaghrouta: the sound of an auntie with good news"""
    t = t_(d)
    f = (1050 + 160 * np.sign(np.sin(2 * np.pi * 11 * t))) * (1 + .12 * np.sin(np.pi * t / d))
    p = np.cumsum(f) / SR
    return (np.sin(2 * np.pi * p) + .4 * np.sin(4 * np.pi * p) + .15 * np.sin(6 * np.pi * p)) * np.minimum(1, np.minimum(t / .08, (d - t) / .25)) * .16


def boom():
    t = t_(1.6)
    return np.sin(2 * np.pi * (44 * t + 5 * (1 - np.exp(-t * 9)))) * np.exp(-t * 2.6) * .95 + lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 9) * .35


NAMED.update(baa=baa, crickets=crickets, scratch=scratch, buzz=buzz, coin=coin, crowd=crowd, ulu=ulu, boom=boom, slap=slap, passby=passby, dum=dum, tick=tek)
LAZY = ["D---F---", "A---G---", "F---e---", "D-------", "G---F---", "e---C---", "D---e---", "D-------"]


def tense(b, a, z, g):
    """Low drone, one heavy drum, a clock."""
    n = int((z - a) * SR)
    t = np.arange(n) / SR
    fade = np.minimum(1, np.minimum(t / .6, (z - a - t) / .25))
    x = lp(sum(2 * ((f * t) % 1) - 1 for f in (73.4, 73.9, 110.2)), 330) * .16 * fade * (.8 + .2 * np.sin(2 * np.pi * .4 * t))
    mix(b, x, a, g)
    u, k = a, 0
    while u < z - .2:
        mix(b, dum() if k % 4 in (0, 1) else tek(.25), u, g * (.8 if k % 4 == 0 else .4))
        u += .5
        k += 1


def lazy(b, a, z, g):
    s, T, bar = .27, a, 0
    while T < z - .05:
        for k in range(8):
            u = T + k * s
            if u >= z:
                break
            if k in (0, 4):
                mix(b, dum(), u, g * .5)
            if k in (2, 3, 6):
                mix(b, tek(.5), u, g * .5, .2)
            c = LAZY[bar % 8][k]
            if c != "-":
                mix(b, pluck(NOTE[c], s * 3.6), u, g * .7, -.1)
        T += 8 * s
        bar += 1


STYLE = dict(main=lambda b, a, z, g: music(b, a, z, 116, g), fast=lambda b, a, z, g: music(b, a, z, 138, g), lazy=lazy, tense=tense)


def wav(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float)


class Film:
    """The same .bin the renderer plays."""
    def __init__(self, path):
        raw = open(path, "rb").read()
        n = int(np.frombuffer(raw[:4], np.uint32)[0])
        self.h, self.f = json.loads(raw[4:4 + n]), np.frombuffer(raw[4 + n:], np.float32)

    def path(self, e): return self.f[e["off"]:e["off"] + e["n"] * 63].reshape(e["n"], 9, 7)

    def cars(self, s):
        k = len(s["kind"])
        return self.f[s["off"]:s["off"] + self.h["T"] * k * 2].reshape(self.h["T"], k, 2)


def sim_times(shot, T):
    out = []
    for v in T:
        t, left = shot.get("t0", 0), v
        for d, q in shot.get("speed") or [[1e9, 1]]:
            k = min(left, d)
            t += k * q
            left -= k
            if left <= 0:
                break
        out.append(t)
    return np.array(out)


def score(edit, base, stems=False):
    total = sum(s["dur"] for s in edit)
    N = int((total + .1) * SR)
    fx, mu, vo = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros(N)
    at, films, marks = 0.0, {}, []
    for s in edit:
        q, dur = s.get("quiet", 1.0), s["dur"]
        a, z = int(at * SR), min(N, int((at + dur) * SR))
        if s.get("city", 1):
            fx[a:z] += (lp(rng.normal(0, 1, z - a), 260) * .09 * s.get("city", 1) * q)[:, None]
        T = np.linspace(0, dur, int(dur * 100) + 1)
        st = sim_times(s, T)
        when = lambda x: at + float(np.interp(x, st, T))
        inside = lambda x: st[0] <= x < st[-1]
        if s.get("data") and s.get("crash", 1):
            F = films.setdefault(s["data"], Film(os.path.join(base, "data", s["data"]))) if s["data"] not in films else films[s["data"]]
            yard, last, foc = s.get("yard"), -9, s["cam"].get("follow")
            eps = [e for e in F.h["eps"] if (yard or e["s"] == s.get("street", 0)) and (not s.get("only") or e["who"] in s["only"])]
            hits = sorted((e["a"] + e["hit"], i) for i, e in enumerate(eps) if e.get("hit") and not e.get("soft") and inside((e["a"] + e["hit"]) / 50))
            for t, i in hits:                                          # crashes: loud when rare, a drum roll when not
                x = when(t / 50)
                if x - last < (.09 if yard else .07):
                    continue
                g = (.3 if yard else .62 if len(hits) > 4 else .9) * s.get("crash", 1)
                last = x
                mix(fx, bonk(), x, g, float(rng.uniform(-.4, .4)))
                if len(hits) <= 4 or rng.random() < .3:
                    mix(fx, horn(float(rng.choice([392, 440, 494])), .35), x - .3, .2 * g, float(rng.uniform(-.5, .5)))
                    mix(fx, whistle(), x + .06, .55 * g)
                e = eps[i]
                h = F.path(e)[e["hit"]:, 0, 2]
                land = next((k for k in range(12, len(h)) if h[k] < .32), None)
                if land and len(hits) <= 6 and inside((t + land) / 50):
                    mix(fx, thud(), when((t + land) / 50), .8 * g)
            for e in eps:                                              # falling over quietly on a roof
                if e.get("soft") and inside((e["a"] + e["hit"] + 6) / 50):
                    mix(fx, thud(), when((e["a"] + e["hit"] + 6) / 50), (.75 if len(s.get("only") or range(99)) < 3 else .16) * s.get("thuds", 1), float(rng.uniform(-.4, .4)))
            if not yard and F.h.get("streets"):
                S = F.h["streets"][s.get("street", 0)]
                xy = F.cars(S)
                for j, kind in enumerate(S["kind"]):
                    y = xy[:, j, 1] - s["cam"].get("ear", 0.0)
                    for k in np.flatnonzero((y[1:] * y[:-1] < 0) & (np.abs(y[1:] - y[:-1]) < 5)):
                        if inside(k / 50):
                            mix(fx, passby(), when(k / 50) - .7, .3 * q, float(rng.uniform(-.4, .4)))
                            if rng.random() < .3 * q:
                                x = microbus_horn() if kind == 2 else horn(float(rng.choice([349, 392, 440, 523])), float(rng.choice([.12, .3, .5])))
                                mix(fx, x, when(k / 50) - .5, .15 * q, float(rng.uniform(-.6, .6)))
            if foc is not None:                                        # one slap for every flip-flop that lands
                for e in eps:
                    if e["who"] != foc:
                        continue
                    P = F.path(e)[:e.get("hit") or e["n"]]
                    for c in (2, 4):
                        h = P[:, c, 2]
                        for k in np.flatnonzero((h[1:] < .083) & (h[:-1] >= .083)):
                            if inside((e["a"] + k + 1) / 50):
                                mix(fx, slap(), when((e["a"] + k + 1) / 50), s.get("steps", .5), .15 if c == 2 else -.15)
        for w in s.get("text", []):
            if w.get("pop", 1):
                mix(fx, pop(), at + w["t"], .4)
        for name, t, *g in s.get("sfx", []):
            x = wav(name) if "." in name else NAMED[name]()
            if len(g) > 1:                                             # only the first g[1] seconds
                x = x[:int(g[1] * SR)] * np.minimum(1, np.linspace(g[1] / .15, 0, int(g[1] * SR))[:len(x)])
            mix(fx, x / (np.abs(x).max() + 1e-6) if "." in name else x, at + t, g[0] if g else .5)
        for v in s.get("voice", []):
            x = wav(v["file"])[int(v["a"] * SR):int(v["b"] * SR)]
            lv = np.sqrt((x[np.abs(x) > .02] ** 2).mean()) if (np.abs(x) > .02).any() else .1
            x = x * (.11 / lv) ** .75                                  # every line at nearly the same level; whispers stay a little softer
            k = min(len(x), int(.012 * SR))
            x[:k] *= np.linspace(0, 1, k)
            x[-k:] *= np.linspace(1, 0, k)
            i = int((at + v["t"]) * SR)
            x = x[:N - i]
            vo[i:i + len(x)] += x * v.get("g", 1)
        m = s.get("music")
        if m and marks and marks[-1][0] == m and abs(marks[-1][2] - at) < .01 and not s.get("fresh"):
            marks[-1][2] = at + dur
        elif m:
            marks.append([m, at, at + dur])
        for x in s.get("hush", []):                                    # [from, to] in the shot: music stops dead
            marks[-1][2] = at + x[0]
            if x[1] < dur:
                marks.append([m, at + x[1], at + dur])
        at += dur
    for m, a, z in marks:
        STYLE[m](mu, a, z, .55)
        k, e = int(.03 * SR), int(z * SR)
        mu[max(0, e):] = 0 if e >= N else mu[max(0, e):]
        mu[max(0, e - k):e] *= np.linspace(1, 0, len(mu[max(0, e - k):e]))[:, None]
    # narrator: rumble out, gentle compression, and the music steps back whenever he talks
    vo = sosfilt(butter(2, 85, "high", fs=SR, output="sos"), vo)
    lvl = np.sqrt(np.maximum(1e-9, sosfilt(butter(1, 9, "low", fs=SR, output="sos"), vo ** 2)))
    vo = vo * np.minimum(1.6, (.16 / np.maximum(lvl, .035)) ** .45)
    vo = vo / (np.abs(vo).max() + 1e-6) * .92
    talk = np.clip(sosfilt(butter(1, 2.2, "low", fs=SR, output="sos"), (lvl > .012).astype(float)) * 1.25, 0, 1)
    fx, mu = fx * (1 - .66 * talk)[:, None] * .8, mu * (1 - .5 * talk)[:, None] * .8
    if stems:
        return fx.mean(1), mu.mean(1), vo
    out = fx + mu + vo[:, None]
    out = np.tanh(out * 1.05)
    return out / np.abs(out).max() * .89, total


if __name__ == "__main__":
    edit = json.load(open(sys.argv[1]))
    b, total = score(edit, os.path.dirname(os.path.abspath(sys.argv[1])))
    wavfile.write(sys.argv[2], SR, (b * 32767).astype(np.int16))
    print("sound", round(total, 2), "s")
