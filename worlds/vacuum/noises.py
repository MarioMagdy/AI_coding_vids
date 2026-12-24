"""Sound for the vacuum film: python noises.py <cues.json> <voice folder> <silent.mp4> <out.mp4>"""
import os, sys, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/.."); from mixer import build, put, T, SR, butter, sosfilt; from sound import thud, bonk, ding, pop, scratch, tek, slap, pluck, env, lp, bp
rng = np.random.default_rng(5)
def bell(f, d=.5, k=9): t = T(d); return (np.sin(6.283 * f * t) + .4 * np.sin(6.283 * f * 2.76 * t)) * np.exp(-t * k)
def smash(): x = bp(rng.normal(0, 1, int(.5 * SR)), 2500, 9000) * np.exp(-T(.5) * 9) * 1.2; return put(1.3, (0, thud(), 1), (.01, x, 1), *[(.03 + .8 * rng.random() ** 1.6, bell(rng.uniform(2200, 5200), .3, 16), .28) for _ in range(18)])
def blocks(): return put(1.1, (0, bonk(), .4), *[(.05 + .13 * i + .05 * rng.random(), lp(tek(1.0), 2600) if i % 2 else thud(), .8) for i in range(6)])
def lamp(): return put(1.4, (0, thud(), .8), (.5, thud(), 1), (.52, bp(rng.normal(0, 1, int(.4 * SR)), 500, 3000) * np.exp(-T(.4) * 12), .7), *[(.55 + .06 * i, bell(900 + 130 * i, .3, 12), .16) for i in range(5)])
def meow(d=.55, a=520, b=880, e=430):
    t = T(d); u = t / d; f = np.where(u < .35, a + (b - a) * u / .35, b + (e - b) * (u - .35) / .65) * (1 + .015 * np.sin(6.283 * 7 * t)); x = 2 * ((np.cumsum(f) / SR) % 1) - 1; o = 700 + 1500 * np.sin(np.pi * np.clip(u * 1.1, 0, 1)); y = sum(sosfilt(butter(2, [c * .8, c * 1.25], "band", fs=SR, output="sos"), x) * g for c, g in ((900, 1), (1700, .8), (2900, .35))); y *= .55 + .45 * o / 2200; y /= np.abs(y).max(); return y * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .16) * .5
def slide(a, b, d): t = T(d); f = a + (b - a) * t / d; return np.sin(6.283 * np.cumsum(f) / SR) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .08)
FX = dict(bump=lambda: put(.5, (0, bonk(), .55), (0, thud(), .5)), soft=lambda: lp(thud(), 500) * 1.6, smash=smash, blocks=blocks, lamp=lamp, meow=meow, meow2=lambda: meow(.7, 420, 560, 480) * .8, ding=ding, pop=lambda: pop() * 2, scratch=scratch, poof=lambda: lp(rng.normal(0, 1, int(.4 * SR)), 900) * env(int(.4 * SR), .02, .1) * 1.6, wobble=lambda: np.sin(6.283 * np.cumsum(500 + 180 * np.sin(6.283 * 7 * T(.7))) / SR) * np.exp(-T(.7) * 4) * .5, sad=lambda: put(.8, (0, slide(330, 311, .28), .5), (.3, slide(294, 262, .45), .5)), clack=lambda: put(.3, (0, slap(), 1), (0, tek(1.0), .7)), stamp=lambda: put(.5, (0, slap(), 1), (0, thud(), 1.1)))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def tune(kind, dur):                                                           # a small ukulele and a marimba
    b = np.zeros(int(dur * SR) + 2 * SR); bpm, ch, mel = dict(home=(108, [(60, 64, 67, 72), (57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67)], [76, 0, 79, 76, 72, 0, 74, 0, 76, 72, 69, 0, 71, 0, 74, 0]), think=(100, [(57, 60, 64, 69), (53, 57, 60, 65)], [81, 0, 0, 76, 0, 0, 77, 0]), chase=(168, [(60, 64, 67, 72), (60, 64, 67, 72), (65, 69, 72, 77), (67, 71, 74, 79)], [84, 79, 76, 79, 84, 79, 88, 84, 81, 77, 81, 84, 83, 79, 83, 86]))[kind]; q = 60 / bpm / 2; i = 0
    while i * q < dur:
        c = ch[(i // 8) % len(ch)]; j = int(i * q * SR)
        def add(x, g, o=0): k = j + int(o * SR); b[k:k + len(x)] += x[:len(b) - k] * g
        if i % 2 == 0: add(np.sin(6.283 * hz(c[0] - 12) * T(q * 1.6)) * np.exp(-T(q * 1.6) * 5), .34) if i % 4 == 0 else [add(pluck(hz(n), .5), .13, .012 * k) for k, n in enumerate(c)]
        elif kind != "think": [add(pluck(hz(n), .3), .07, .008 * k) for k, n in enumerate(c[1:])]
        m = mel[i % len(mel)]
        if m: t = T(.45); add((np.sin(6.283 * hz(m) * t) + .25 * np.sin(6.283 * hz(m) * 4 * t) * np.exp(-t * 20)) * np.exp(-t * 9), .15)
        i += 1
    b = b[:int(dur * SR)]; n = int(.06 * SR); b[-n:] *= np.linspace(1, 0, n); return b
def hum(d): t = T(d); x = lp(rng.normal(0, 1, len(t)), 900) * .35 + .5 * np.sin(6.283 * 118 * t + 2 * np.sin(6.283 * 3 * t)) + .2 * np.sin(6.283 * 236 * t); return x * np.minimum(1, np.minimum(t, d - t) / .05) * .10


if __name__ == "__main__": build(sys.argv[1:], FX, tune, bed=lambda s: hum(s["dur"]) * 1.2 if s["name"] in ("hook", "rule", "hundred", "chaos", "law", "circle", "stamp", "proud", "denial", "report", "truth") else None)
