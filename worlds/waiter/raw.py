"""The silent test clip: python raw.py <out.mp4> <label=checkpoint:rule:seed[:noise[:seconds]]> ...     simple shapes, no edit, only what the physics did"""
import subprocess, sys, numpy as np, torch
from PIL import Image, ImageDraw, ImageFont
import sim, ppo
Z = 2; W, H, K, G = 1080 * Z, 800 * Z, 205 * Z, 700 * Z; FONT = lambda z: ImageFont.truetype(sim.os.path.dirname(sim.os.path.abspath(__file__)) + "/../fonts/Jersey25.ttf", z)


def play(ck, rule, seed, noise=0.0, n=1, time=sim.TIME):
    e = sim.Waiter(n, rule, seed=seed, threads=1 if n < 8 else 4); net = ppo.Net(e.nobs, e.nact); net.load_state_dict(torch.load(ck)); torch.manual_seed(seed); o = e.obs(); Q, B, P = [], [], []
    for k in range(int(time / sim.DT) - 1): o, *_ = e.step(net.act(o, noise)); Q.append(e.q.copy()); B.append(e.balls().copy()); P.append(e.on_plate().copy())
    return e, np.array(Q), np.array(B), np.array(P)


def draw(e, q, b, label, t):
    im = Image.new("RGB", (W, H), "#f4ead9"); d = ImageDraw.Draw(im); X = lambda x, z: (150 * Z + x * K, G - z * K); L = lambda p, r, c, w: (d.line([X(*p), X(*r)], fill=c, width=int(w * K * 2)), d.ellipse([X(*p)[0] - w * K, X(*p)[1] - w * K, X(*p)[0] + w * K, X(*p)[1] + w * K], fill=c), d.ellipse([X(*r)[0] - w * K, X(*r)[1] - w * K, X(*r)[0] + w * K, X(*r)[1] + w * K], fill=c)); C = lambda p, r, c: d.ellipse([X(*p)[0] - r * K, X(*p)[1] - r * K, X(*p)[0] + r * K, X(*p)[1] + r * K], fill=c)
    T = sim.TX; d.rectangle([0, G, W, H], fill="#c98f5c"); L((T, .02), (T, .7), "#7d5a3c", .04); d.rectangle([*X(T - .38, .74), *X(T + .38, .7)], fill="#a0643a"); d.ellipse([*X(PL := sim.PLATE[0] - .2, .79), *X(PL + .4, .75)], outline="#ffffff", width=6 * Z)
    L((T + .72, .42), (T + .72, .92), "#8d6fc0", .16); C((T + .7, 1.2), .14, "#ffd9bd"); C((T + .78, 1.3), .12, "#d8d8e0"); C((T + .62, 1.22), .022, "#2b2036"); L((T + .72, 0), (T + .72, .4), "#7d5a3c", .03)
    a = q[2]; p = np.array([q[0], .2 + q[1]]); up = lambda a: np.array([np.sin(a), np.cos(a)]); fw = lambda a: np.array([np.cos(a), -np.sin(a)]); hip = p + .45 * up(a); w = q[e.iw]; j = q[e.ij]; C(p, .2, "#3b3f63"); C(p, .13, "#c8cdf0"); [L(p, p + .17 * up(a + w + k * 2.094), "#3b3f63", .012) for k in range(3)]; L(p, hip, "#8b86a8", .035)
    a2 = a + j[0]; sh = hip + .4 * up(a2); L(hip + .06 * up(a2), hip + .4 * up(a2), "#1d2433", .11); hd = hip + .68 * up(a2); C(hd, .13, "#f2f2f7"); [C(hd + .06 * fw(a2) + k * .05 * up(a2) + .03 * up(a2), .035, "#ffffff") or C(hd + .08 * fw(a2) + .03 * up(a2), .026, "#111111") for k in (0,)]; L(hd - .045 * up(a2) + .06 * fw(a2), hd - .045 * up(a2) + .13 * fw(a2), "#111111", .016); C(hip + .45 * up(a2) + .1 * fw(a2), .03, "#e0322f")
    a3 = a2 + j[1]; el = sh + .33 * fw(a3); a4 = a3 + j[2]; ha = el + .33 * fw(a4); L(sh, el, "#1d2433", .035); L(el, ha, "#1d2433", .03); a5 = a4 + j[3]; c = ha + .02 * up(a4); L(c - .18 * fw(a5), c + .18 * fw(a5), "#ffffff", .012); L(c - .18 * fw(a5), c - .18 * fw(a5) + .03 * up(a5), "#d0d0da", .008); L(c + .18 * fw(a5), c + .18 * fw(a5) + .03 * up(a5), "#d0d0da", .008)
    for k in b: C(k, .037, "#8a3b22"); C(k + [-.01, .012], .012, "#b4583a")
    d.rectangle([0, 0, W, 104 * Z], fill="#2b2036"); d.text((36 * Z, 53 * Z), label, font=FONT(62 * Z), fill="#ffd24a", anchor="lm"); return im.resize((W // Z, H // Z), Image.LANCZOS)


if __name__ == "__main__":
    out = sys.argv[1]; sheet = "--sheet" in sys.argv; jobs = [a for a in sys.argv[2:] if "=" in a]; F = []; ff = None if sheet else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W // Z}x{H // Z}", "-r", "25", "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for a in jobs:
        label, r = a.split("=", 1); ck, rule, seed, *nz = r.split(":"); e, Q, B, P = play(ck, rule, int(seed), float(nz[0]) if nz else 0.0); end = int(float(nz[1]) / sim.DT) if len(nz) > 1 else len(Q)
        for k in range(0, len(Q) if sheet else min(end, len(Q)), 24 if sheet else 2):
            im = draw(e, Q[k, 0], B[k, 0], label.replace("_", " "), k * sim.DT)
            if sheet: F.append(im.resize((216, 160)))
            else: ff.stdin.write(im.tobytes())
    if sheet: n = len(range(0, len(Q), 24)); s = Image.new("RGB", (216 * n, 160 * len(jobs))); [s.paste(f, (i % n * 216, i // n * 160)) for i, f in enumerate(F)]; s.save(out)
    else: ff.stdin.close(); ff.wait()
