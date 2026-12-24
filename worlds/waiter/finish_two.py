"""Cuts version 2: python finish_two.py <work folder> <out.mp4> [--sheet picture.png <second> ...]      Sound, captions and frames come from finish.py, the looks inside from brain.py."""
import json, math, os, subprocess, sys, numpy as np
from multiprocessing import Pool
work, out = sys.argv[1:3]; ARGS = sys.argv[3:]; sys.argv = [sys.argv[0], work, out]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finish as F, brain as B
from finish import Image, ImageDraw, ImageFilter, W, H, FPS, clamp, font, words, WHO, SR, T, put, bell, bp, lp, noise, thud
J = F.J = json.load(open(work + "/story_two/story_two.json")); END = F.END = J["end"]; F.DARK = next(s["a"] for s in J["shots"] if s["name"] == "black"); lerp, ease = B.lerp, B.ease
# how the picture moves: from this second of the shot: zoom from, zoom to, centre. A new line is a sudden step closer.
Z = dict(enter=[(0, 1.02, 1.05, .5, .5)], roll=[(0, 1, 1.32, .52, .68)], plank=[(0, 1, 1.07, .42, .42)], problem=[(0, 1.0, 1.08, .55, .45), (5.96, 1.28, 1.40, .52, .47)], goal=[(0, 1.0, 1.22, .72, .52)], jar=[(0, 1, 1.08, .42, .58)], pay=[(0, 1.10, 1.22, .42, .42), (3.0, 1.52, 1.62, .46, .40)], push=[(0, 1.16, 1.22, None, .42)], arrive=[(0, 1, 1.04, 0, .5)], coins5=[(0, 1.04, 1.06, 0, .5)], close_=[(0, 1, 1.05, .45, .55), (3.15, 1.28, 1.36, .30, .60)], longer=[(0, 1.06, 1.12, .55, .56), (2.0, 1.22, 1.30, .55, .52)],
         try400=[(0, 1.02, 1.02, .5, .5)], try1600=[(0, 1.02, 1.02, .5, .5)], try2500=[(0, 1.02, 1.02, .5, .5)], ride=[(0, 1.30, 1.02, .22, .30)], stand=[(0, 1, 1.03, .5, .5)], fork=[(0, 1, 1.05, 1, .5)], give1=[(0, 1.02, 1.03, .52, .5)], keep=[(0, 1.05, 1.16, .42, .42)], give2=[(0, 1.0, 1.04, .52, .5)], lean=[(0, 1.12, 1.2, .42, .42)], think=[(0, 1.12, 1.15, .42, .42)], coins=[(0, 1.05, 1.10, .42, .58)], think2=[(0, 1.18, 1.36, .42, .42)],
         over=[(0, 1.02, 1.05, .5, .5)], face=[(0, 1, 1.13, .36, .60)], lady=[(0, 1.05, 1.10, .5, .25)], side=[(0, 1, 1.04, .5, .5)], night=[(0, 1, 1.05, .80, .55)], eye=[(0, 1, 1.12, .42, .55)], goal2=[(0, 1.0, 1.08, .72, .52), (2.45, 1.22, 1.34, .72, .52)], last=[(0, 1.24, 1.02, .22, .30)], dish=[(0, 1, 1.22, .60, .52)], soup=[(0, 1.06, 1.12, .55, .56), (2.95, 1.25, 1.34, .55, .50)], ask=[(0, 1.0, 1.05, .5, .42), (1.05, 1.22, 1.28, .46, .42)])
LOW = dict(enter=1560, push=1560, night=1520, look1=330, look2=860, look3=860); QUIET = ("enter", "roll", "plank", "problem", "look1", "look2", "look3", "black")


def hud(d, t, q):
    """Two numbers tell the whole story: what he earned, and what is on her plate."""
    L = [c for c in J["count"] if c[0] <= t]; P = [p for p in J["plate"] if p[0] <= t]; small = lambda s, x, y, a: words(d, s, x, y, 36, "#ffffff", 1, a)
    if L and q["name"] != "goal":
        t0, n = L[-1]; p = 1 + .22 * math.exp(-10 * (t - t0)); x, y = W - 60, 190; s = f"{n:,}"; r = 29 * p; wd = font(70).getlength(s); X = x - wd - 60; d.ellipse([X - r, y - r, X + r, y + r], fill="#ffc72e", outline="#1a120d", width=6); d.ellipse([X - r * .55, y - r * .55, X + r * .55, y + r * .55], outline="#c98a10", width=4); words(d, s, x, y, 70, "#ffffff", 1, "rm"); small("his tips", x, y + 62, "rm")
    if P:
        t0, n = P[-1]; first = J["plate"][0][0]; u = ease((t - first - .30) / .40); x, y, k = lerp(W * .60, 128, u), lerp(H * .52, 190, u), lerp(2.6, 1, u) * (1 + (.6 if n else .25) * math.exp(-7 * (t - t0))); w = max([math.exp(-4 * (t - a)) * (t < a + .8) for a, in J["wobble"] if a <= t] + [0]); x += 22 * w * math.sin(46 * t); red = w > .08 and not n
        d.ellipse([x - 62 * k, y - 30 * k, x + 62 * k, y + 30 * k], fill="#f7f3ec", outline="#1a120d", width=6); d.ellipse([x - 40 * k, y - 17 * k, x + 40 * k, y + 17 * k], outline="#cfc6b8", width=4); words(d, str(n), x + 100 * k, y, round(70 * k), "#ff6b5e" if red else "#7dff9a" if n else "#ffffff", 1); u > .95 and small("on her plate", x - 62, y + 62, "lm")


def picture(t):
    N = round(t * FPS); t = N / FPS; q = next(s for s in reversed(J["shots"]) if round(s["a"] * FPS) <= N); name, a, b = q["name"], q["a"], q["b"]; u = t - a
    if q["kind"] == "black": return Image.new("RGB", (W, H))
    if q["kind"] == "look": im = getattr(B, name)(u, b - a); f = 1 - u / .16; im = Image.blend(im, Image.new("RGB", im.size, "#bff3ff"), .75 * f) if f > 0 else im
    else:
        k = max(0, int((u - q.get("hold", 0)) * FPS * q.get("speed", 1) + 1e-6)); L = q.get("loop"); k = L + (k - L) % L if L and k >= L else k; k = q["first"] + min(k, q["count"] - 1); p = f"{work}/frames/{q['dir']}"; f = next((f for f in (f"{p}/f{k:05d}.png", f"{p}/{k:05d}.png") if os.path.exists(f)), None); im = Image.open(f).convert("RGB") if f else Image.new("RGB", (648, 1152), "#444444"); im = F.repair(p, im); w, h = im.size
        S = Z[name]; i = max(j for j, s in enumerate(S) if s[0] <= u + 1e-6); e = S[i + 1][0] if i + 1 < len(S) else b - a; t0, z0, z1, cx, cy = S[i]; v = clamp((u - t0) / max(.01, e - t0)); z = z0 + (z1 - z0) * v; cx = clamp((u - 3.5) / 1.9) ** 1.5 if cx is None else cx; sx, sy = F.shake(t); m = w / W / z
        im = im.transform((W, H), Image.AFFINE, (m, 0, cx * w - cx * W * m + sx * m, 0, m, cy * h - cy * H * m + sy * m), Image.BICUBIC).filter(ImageFilter.UnsharpMask(1.6, 55, 2)); im = im.point(F.NIGHT) if name in ("night", "eye") else im
    d = ImageDraw.Draw(im)
    for s in J["say"]:
        if s["words"] and s["t"] - .02 <= t < (s["end"] + .08 if s["words"].endswith("-") else max(s["end"] + .25, s["t"] + .7)) and not any(o["t"] - .02 <= t and o["t"] > s["t"] for o in J["say"] if o["words"]) and (t < s["end"] or s["t"] >= a - .3): p = clamp((t - s["t"] + .06) / .12); words(d, s["words"], W / 2, LOW.get(name, 470), 78 if q["kind"] == "look" else 88, WHO[s["who"]], .82 + .18 * p + .05 * math.sin(math.pi * p))
    for x, y, l in J["labels"]:
        if x <= t < y: tip = l.startswith("tip"); words(d, l, W / 2, 320 if not tip else 300, 150 if tip else 84, "#ffd257", 1 + .35 * math.exp(-12 * (t - x)) if tip else 1)
    if name not in QUIET: hud(d, t, q)
    return im


def rumble(): t = T(1.15); return lp(noise(1.15), 210) * (.4 + .6 * np.abs(np.sin(6.283 * (3.1 * t + 1.6 * np.sin(2.2 * t))))) * np.sin(np.pi * t / 1.15) ** .6 * 5 + np.sin(6.283 * (70 * t + 9 * np.sin(9 * t))) * np.sin(np.pi * t / 1.15) * .35                      # an empty stomach
F.SOUND.update(rumble=rumble, pop=lambda: put(.3, (0, np.sin(6.283 * np.cumsum(420 + 900 * T(.09) / .09) / SR) * np.hanning(int(.09 * SR)), .8)), hall2=lambda: F.hall()[:int(1.62 * SR)], freeze=lambda: put(.4, (0, bp(noise(.03), 1500, 8000), 1.2), (.09, bp(noise(.05), 900, 5000), .9)), good=lambda: put(.8, (0, bell(1318, .5, 8), .35), (.10, bell(1976, .6, 7), .4)), bad=lambda: put(.6, (0, np.sign(np.sin(6.283 * 130 * T(.42))) * np.minimum(1, (.42 - T(.42)) / .05), .28)), tick=lambda: put(.2, (0, bell(1900, .08, 60), .5)), bump=lambda: put(.4, (0, lp(thud(), 1300), .9)), china=lambda: put(.5, (0, bell(2750, .3, 18, 1.9), .5), (0, bell(4100, .2, 26), .25)))
def raw(k): return picture(k / FPS).tobytes()


if __name__ == "__main__":
    if "--sheet" in ARGS:
        i = ARGS.index("--sheet"); L = [picture(float(x)).resize((324, 576)) for x in ARGS[i + 2:]]; n = min(9, len(L)); s = Image.new("RGB", (324 * n, 576 * math.ceil(len(L) / n))); [s.paste(x, (j % n * 324, j // n * 576)) for j, x in enumerate(L)]; s.save(ARGS[i + 1]); sys.exit()
    F.audio(work + "/sound_two.wav")
    if "--sound" in ARGS: sys.exit()
    X = Pool(os.cpu_count()); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", work + "/sound_two.wav", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=.62:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE); [ff.stdin.write(b) for b in X.imap(raw, range(round(END * FPS)), 8)]; ff.stdin.close(); sys.exit(ff.wait())
