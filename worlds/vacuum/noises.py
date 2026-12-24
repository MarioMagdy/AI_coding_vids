"""Sound for the vacuum film: python noises.py <cues.json> <voice folder> <silent.mp4> <out.mp4>"""
import json, os, subprocess, sys, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/../../render"); from sound import SR, mix, thud, bonk, ding, pop, scratch, tek, slap, pluck, env, lp, bp; from scipy.io import wavfile; from scipy.signal import butter, sosfilt
Q = json.load(open(sys.argv[1])); V = json.load(open(sys.argv[2] + "/pc.json")); rng = np.random.default_rng(5); T = lambda d: np.arange(int(d * SR)) / SR
def put(n, *k):
    b = np.zeros(int(n * SR))
    for t, x, g in k: i = int(t * SR); x = x[:len(b) - i]; b[i:i + len(x)] += x * g
    return b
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
tot = sum(s["dur"] for s in Q); N = int(tot * SR); fx, mu, vo = np.zeros((N + 3 * SR, 2)), np.zeros(N + SR), np.zeros(N + SR)
for i, s in enumerate(Q):
    a = s["at"]
    for n, t, g in s["sfx"]: mix(fx, FX[n](), a + t, g * .8)
    if s["name"] in ("hook", "rule", "hundred", "chaos", "law", "circle", "stamp"): mix(fx, hum(s["dur"]), a, 1.2)
    for id, t in s["say"]:
        v = V[id][0]; sr, x = wavfile.read(v["file"]); x = x.astype(float) / 32768; x = x if x.ndim == 1 else x.mean(1); x = x[int(v["a"] * sr):int(v["b"] * sr)]; x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); x *= .13 / np.sqrt((x[np.abs(x) > .02] ** 2).mean()); j = int((a + t) * SR); vo[j:j + len(x)] += x
    if s["music"] and (i == 0 or Q[i - 1]["music"] != s["music"]):
        d, k = 0, i
        while k < len(Q) and Q[k]["music"] == s["music"]: d += Q[k]["dur"]; k += 1
        cut = 3.0 if s["name"] == "wait" else None; x = tune(s["music"], d); j = int(a * SR); mu[j:j + len(x)] += x
w = next(s for s in Q if s["name"] == "wait"); j = int((w["at"] + 3.0) * SR); mu[j:j + int(1.1 * SR)] = 0                                      # "Wait." needs silence
talk = np.clip(sosfilt(butter(1, 3, "low", fs=SR, output="sos"), (np.abs(vo) > .01).astype(float)) * 1.6, 0, 1); o = fx[:N] * (1 - .45 * talk[:N, None]) + (mu[:N] * (1 - .55 * talk[:N]))[:, None] * .8 + vo[:N, None] * 1.5; o = np.tanh(o * 1.1); o = o / np.abs(o).max() * .9
wavfile.write(sys.argv[4] + ".wav", SR, (o * 32767).astype(np.int16)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sys.argv[3], "-i", sys.argv[4] + ".wav", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-2:LRA=11,aresample=48000,alimiter=limit=.78:level=false", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", sys.argv[4]], check=True); os.remove(sys.argv[4] + ".wav"); print(f"{tot:.1f} s")
