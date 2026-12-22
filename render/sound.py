"""All sound is synthesised here: music, horns, impacts, flip-flops. Nothing is sampled, so nothing needs a licence.

python sound.py edit.json out.wav     edit.json is the ordered list of shots (see render.mjs)
"""
import json
import os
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


NAMED = dict(ding=ding, tada=tada, pop=pop, whistle=whistle, thud=thud, microbus=microbus_horn, horn=horn, bonk=bonk)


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


def sim_times(shot, T):
    out = []
    for v in T:
        t, left = shot["t0"], v
        for d, q in shot.get("speed") or [[1e9, 1]]:
            k = min(left, d)
            t += k * q
            left -= k
            if left <= 0:
                break
        out.append(t)
    return np.array(out)


def score(edit, base):
    total = sum(s["dur"] for s in edit)
    b = np.zeros((int((total + .1) * SR), 2))
    b += (lp(rng.normal(0, 1, len(b)), 260) * .10)[:, None]          # the hum of the city
    at, cache = 0.0, {}
    for s in edit:
        if s["data"] not in cache:
            cache[s["data"]] = json.load(open(os.path.join(base, s["data"])))
        D, T = cache[s["data"]], np.linspace(0, s["dur"], int(s["dur"] * 100) + 1)
        st = sim_times(s, T)
        when = lambda x: at + float(np.interp(x, st, T))
        inside = lambda x: st[0] <= x <= st[-1]
        quiet, many = s.get("quiet", 1.0), len(s.get("only") or D["ham"]) > 3
        foc = s["cam"].get("follow", (s.get("only") or [0])[0])
        for i, h in enumerate(D["ham"]):
            if s.get("only") and i not in s["only"]:
                continue
            F, hit = np.array(h["f"]), h["hit"]
            if hit is not None and inside(hit / 50):
                x = when(hit / 50)
                mix(b, bonk(), x, .5 if many else .85)
                mix(b, horn(float(rng.choice([392, 440, 494])), .4), x - .32, .11 if many else .22, float(rng.uniform(-.5, .5)))
                if not many or rng.random() < .3:
                    mix(b, whistle(), x + .06, .27 if many else .55)
                z = F[hit:, 2]
                land = next((k for k in range(12, len(z)) if z[k] < .32), None)
                if land and not many and inside((hit + land) / 50):
                    mix(b, thud(), when((hit + land) / 50), .8)
            if not many or i == foc:                                 # one slap for every foot that lands
                end = hit if hit is not None else len(F)
                for c in (2, 4):
                    z = F[:end, 7 * c + 2]
                    for k in np.flatnonzero((z[1:] < .083) & (z[:-1] >= .083)):
                        if inside((k + 1) / 50):
                            mix(b, slap(), when((k + 1) / 50), s.get("steps", .5), .15 if c == 2 else -.15)
            if h["goal"] is not None and inside(h["goal"] / 50) and (not many or rng.random() < .25):
                mix(b, ding() if many else tada(), when(h["goal"] / 50), .55)
        xy = np.array(D["cars"]["xy"]).reshape(len(D["cars"]["xy"]), -1, 2)
        for j, kind in enumerate(D["cars"]["kind"]):
            y = xy[:, j, 1] - s["cam"].get("ear", 0.0)
            for k in np.flatnonzero((y[1:] * y[:-1] < 0) & (np.abs(y[1:] - y[:-1]) < 5)):
                if inside(k / 50):
                    mix(b, passby(), when(k / 50) - .7, .28 * quiet, float(rng.uniform(-.4, .4)))
                    if rng.random() < .22 * quiet:
                        x = microbus_horn() if kind == 2 else horn(float(rng.choice([349, 392, 440, 523])), float(rng.choice([.12, .3, .5])))
                        mix(b, x, when(k / 50) - .5, .16 * quiet, float(rng.uniform(-.6, .6)))
        for w in s.get("text", []):
            mix(b, pop(), at + w["t"], .5)
        for name, t, *g in s.get("sfx", []):
            mix(b, NAMED[name](), at + t, g[0] if g else .5)
        if s.get("music", 1):
            music(b, at, at + s["dur"], g=.42 * s.get("music", 1))
        at += s["dur"]
    b = np.tanh(b * 1.1)
    return b / np.abs(b).max() * .89, total


if __name__ == "__main__":
    b, total = score(json.load(open(sys.argv[1])), os.path.dirname(os.path.abspath(sys.argv[1])))
    wavfile.write(sys.argv[2], SR, (b * 32767).astype(np.int16))
    print("sound", round(total, 1), "s")
