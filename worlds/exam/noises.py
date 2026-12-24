"""Sound for the exam: python noises.py <cues.json> <voice folder> <silent.mp4> <out.mp4>. Pencils, a school bell and a recorder played by a beginner."""
import os, sys, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/.."); from mixer import build, put, T, SR, butter, sosfilt; from sound import thud, ding, pop, slap, crowd, tek, pluck, env, lp, bp
rng = np.random.default_rng(8); hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def recorder(m, d, off=0.0, squeak=False):
    """One note on a plastic school recorder, a little out of tune."""
    t = T(d); f = hz(m + off) * (1 + .006 * np.sin(6.283 * 5.2 * t) * np.minimum(1, t / .2)) * (1 - .03 * np.exp(-t * 40)); f = np.where(t > d * .55, f * 2.02, f) if squeak else f; p = 6.283 * np.cumsum(f) / SR
    return (np.sin(p) + .22 * np.sin(2 * p) + .12 * np.sin(3 * p) + lp(rng.normal(0, 1, len(t)), 5000) * .06) * np.minimum(1, t / .025) * np.minimum(1, (d - t) / .04)


def slide(a, b, d): t = T(d); return np.sin(6.283 * np.cumsum(a + (b - a) * t / d) / SR) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .08)
def scribble(d, n):                                                            # a pencil: short strokes of filtered noise
    return put(d, *[(k * d / n + rng.uniform(0, .02), bp(rng.normal(0, 1, int(.085 * SR)), 1800, 6500) * np.sin(np.linspace(0, 3.14, int(.085 * SR))), rng.uniform(.25, .5)) for k in range(n - 1)])
def bell(d=1.0): t = T(d); return sum(np.sin(6.283 * f * t) * g for f, g in ((1450, .4), (2210, .3), (3320, .2))) * (.6 + .4 * np.sign(np.sin(6.283 * 21 * t))) * np.minimum(1, (d - t) / .25) * .5
def bark(): t = T(.19); f = 620 * np.exp(-t * 7) + 190; x = 2 * ((np.cumsum(f) / SR) % 1) - 1 + rng.normal(0, .35, len(t)); y = bp(x, 350, 2300) * np.sin(np.pi * np.minimum(1, t / .19)) ** .7; return put(.6, (0, y, .9), (.27, y, .7))
def meow(d=.6):
    t = T(d); u = t / d; f = np.where(u < .35, 420 + 400 * u / .35, 820 - 400 * (u - .35) / .65) * (1 + .015 * np.sin(6.283 * 7 * t)); x = 2 * ((np.cumsum(f) / SR) % 1) - 1; y = sum(sosfilt(butter(2, [c * .8, c * 1.25], "band", fs=SR, output="sos"), x) * g for c, g in ((900, 1), (1700, .8), (2900, .35))); return y / np.abs(y).max() * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .16) * .5
FAN = [(67, .13), (67, .13), (67, .13), (72, .5)]
def fanfare(sq): b, t = [], 0.0; [(b.append((t, recorder(m, d, .18 * (k % 2), sq and k == 3), .55)), t := t + d) for k, (m, d) in enumerate(FAN)]; return put(1.2, *b, *[(.39, recorder(m, .5, .1), .3) for m in (64, 60)])
FX = dict(bell=bell, bell2=lambda: put(.8, (0, ding(), .9), (.16, ding(), .6)), ding=ding, thud=thud, crowd=crowd, pop=lambda: pop() * 2, pencil=lambda: scribble(.6, 9), tick=lambda: scribble(.16, 3) * 1.5, flip=lambda: bp(rng.normal(0, 1, int(.1 * SR)), 900, 5000) * env(int(.1 * SR), .01, .03) * .9, squeak=lambda: slide(rng.uniform(900, 1500), rng.uniform(1100, 1900), .07) * .5,
          huh=lambda: slide(300, 520, .28) * .6, sad=lambda: put(1.3, (0, recorder(67, .28, -.1), .6), (.3, recorder(64, .28, -.25), .6), (.6, recorder(60, .6, -.45), .6)), no=lambda: put(.5, (0, slide(210, 200, .16), .8), (.2, slide(170, 150, .28), .8)), spin=lambda: put(.9, *[(k * .07, np.sin(6.283 * 2600 * T(.05)) * np.exp(-T(.05) * 60), .35) for k in range(12)]), creak=lambda: bp(np.sign(slide(70, 150, .45)), 500, 2500) * .5, tada=lambda: fanfare(False), tada2=lambda: fanfare(True), slap=slap, bark=bark, meow=meow, stamp=lambda: put(.5, (0, slap(), 1), (0, thud(), 1.1)))
ODE = [(64, 1), (64, 1), (65, 1), (67, 1), (67, 1), (65, 1), (64, 1), (62, 1), (60, 1), (60, 1), (62, 1), (64, 1), (64, 1.5), (62, .5), (62, 2)]                    # Beethoven; public domain, not always in tune


def tune(kind, dur):
    b = np.zeros(int((dur + 3) * SR)); q = 60 / dict(tune=138, think=104, climb=150)[kind]
    def add(t, x, g): i = int(t * SR); b[i:i + len(x)] += x[:max(0, len(b) - i)] * g
    if kind == "tune":
        t, k = 0.0, 0
        while t < dur: m, n = ODE[k % len(ODE)]; add(t, recorder(m + 12, n * q * .92, rng.uniform(-.16, .16), k % 15 == 6), .13); t += n * q; k += 1
        for i in range(int(dur / q) + 1): c = [(48, 60, 64, 67), (43, 59, 62, 67)][(i // 4) % 2]; add(i * q, np.sin(6.283 * hz(c[0]) * T(.3)) * np.exp(-T(.3) * 8), .3) if i % 2 == 0 else [add(i * q + .01 * j, pluck(hz(m), .35), .09) for j, m in enumerate(c[1:])]
    elif kind == "think":
        for i in range(int(dur / q * 2) + 1): m = [57, 0, 64, 60, 0, 64, 69, 0, 53, 0, 60, 57, 0, 60, 65, 0][i % 16]; m and add(i * q / 2, pluck(hz(m), .4), .2); i % 4 == 2 and add(i * q / 2, tek(.6), .16)
    else:
        for i in range(int(dur / q * 2) + 1): m = 55 + [0, 4, 7, 4][i % 4] + min(12, i // 4); add(i * q / 2, pluck(hz(m), .3), .17); i % 2 == 0 and add(i * q / 2, tek(.7), .2)
    return b[:int(dur * SR)]


if __name__ == "__main__": build(sys.argv[1:], FX, tune)
