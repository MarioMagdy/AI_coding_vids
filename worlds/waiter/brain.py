"""Three short looks inside Gerald, drawn over the film with what his real networks were doing at that moment.

python brain.py <work folder> data                       runs the trained networks again and saves every number: brain.json
python brain.py <work folder> <out.mp4> [--sheet picture.png <second> ...]     a test clip with the three glimpses
loop   what PPO does: tries that earned more than the average get a bit more likely, the others a bit less
net    the network that moves him: what he feels, 256 neurons, what he does
hope   the other half of PPO: a second network that guesses how much he is still going to earn
"""
import json, math, os, subprocess, sys, numpy as np
from multiprocessing import Pool; from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); work = sys.argv[1]; W, H, FPS = 1080, 1920, 24; TX = 3.0; DISH = (3.24, .77); VID = 960                      # the film fills the top, the brain the bottom
INK, LINE, CYAN, GOLD, GREEN, RED = "#0b1624", "#1f3a55", "#5fe0ff", "#ffd257", "#4fe08a", "#ff6b5e"; clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ease = lambda x: (lambda u: u * u * (3 - 2 * u))(clamp(x)); lerp = lambda a, b, u: a + (b - a) * u
ASK = [("Am I tipping over?", [2, 6]), ("How fast am I going?", [4, 7]), ("Is my plate flat?", [18, 19]), ("Where is the food?", list(range(20, 30))), ("How far is Margaret?", [0, 16])]; DO = [("wheel", [0]), ("back", [1]), ("arm", [2, 3, 4])]


def data():
    sys.path.insert(0, HERE); import torch, sim, ppo, raw; torch.set_num_threads(2); O = {}
    for name, ck, rule, seed, n, i in (("floor", "near", "near", 7, 1, 0), ("bow", "bow", "bow", 5, 256, 216), ("nice", "ride", "bow", 3, 1, 0)):
        e = sim.Waiter(n, rule, seed=seed, threads=1 if n < 8 else 4); net = ppo.Net(e.nobs, e.nact); net.load_state_dict(torch.load(f"{HERE}/brains/{ck}.pt")); torch.manual_seed(seed); o = e.obs(); X, A1, A2, U, V, R = [], [], [], [], [], []
        for k in range(299):
            with torch.no_grad(): x = net.norm(torch.as_tensor(o, dtype=torch.float32)); h1 = net.pi[1](net.pi[0](x)); h2 = net.pi[3](net.pi[2](h1)); V.append(float(net.v(x)[i, 0])); X.append(x[i].numpy()); A1.append(h1[i].numpy()); A2.append(h2[i].numpy())
            a = net.act(o, 0.); U.append(a[i]); o, r, *_ = e.step(a); R.append(float(r[i]))
        X, A1, A2, U = map(np.array, (X, A1, A2, U)); s1, s2 = np.argsort(-A1.std(0))[:9], np.argsort(-A2.std(0))[:9]; w0, w1, w2 = (net.pi[j].weight.detach().numpy() for j in (0, 2, 4))                       # the nine busiest neurons of each layer
        f = lambda a: np.round(a, 3).tolist(); O[name] = dict(V=f(V), R=f(R), ask=f(np.stack([np.sqrt((X[:, g] ** 2).mean(1)) for _, g in ASK], 1)), do=f(np.stack([U[:, g].mean(1) for _, g in DO], 1)), h1=f(A1[:, s1]), h2=f(A2[:, s2]), w0=f(np.stack([np.abs(w0[s1][:, g]).mean(1) for _, g in ASK], 1)), w1=f(np.abs(w1[np.ix_(s2, s1)])), w2=f(np.stack([np.abs(w2[g][:, s2]).mean(0) for _, g in DO])))
    e, Q, B, P = raw.play(HERE + "/brains/first_day.pt", "near", 40, 1., n=20, time=3.); far = np.hypot(B[..., 0] - sim.PLATE[0], B[..., 1] - sim.PLATE[1]).sum(2); gain = far[0] - far[86]; O["hall"] = np.round(gain - gain.mean(), 2).tolist()
    json.dump(O, open(work + "/brain.json", "w")); s = lambda k, a, b: sum(O[k]["R"][a:b]); print("a second of standing nicely pays %.2f, a second of face on the table %.2f" % (s("nice", 225, 275), s("bow", 150, 200)))


if len(sys.argv) > 2 and sys.argv[2] == "data": data(); sys.exit()
D, TAKE = json.load(open(work + "/brain.json")), json.load(open(work + "/take_full.json"))
def font(z, cache={}):
    if z not in cache: cache[z] = ImageFont.truetype(work + "/Fredoka.ttf", z)
    return cache[z]
def words(d, text, x, y, z, fill="#ffffff", anchor="mm", edge=None):
    L = text.split("|"); [d.text((x, y + (i - (len(L) - 1) / 2) * z * 1.08), l, font=font(round(z)), fill=fill, anchor=anchor, stroke_width=round(z * .11) if edge is None else edge, stroke_fill="#0b1018") for i, l in enumerate(L)]
class Cam:                                                                     # the same camera as in Blender: where on the picture is a point of the room?
    def __init__(s, pos, to, lens): s.p = np.array(pos, float); f = np.array(to, float) - s.p; s.f = f / np.linalg.norm(f); r = np.cross(s.f, (0, 0, 1)); s.r = r / np.linalg.norm(r); s.u = np.cross(s.r, s.f); s.k = lens / 24
    def __call__(s, x, y, z): d = np.array((x, y, z)) - s.p; n = d @ s.f; return .5 + s.k * (d @ s.r) / n, .5 - s.k * (d @ s.u) / n * 9 / 16
FLOOR, OVER, HALL = Cam((2.55, -1.15, .36), (1.08, 0, .50), 25), Cam((3.78, -.64, 1.30), (2.53, -.16, .97), 27), Cam((17.2, 1.1, 4.3), (7.2, 2.35, .55), 30)
def at(T, k, t): A = T[k]; i = clamp(t / .02, 0, len(A) - 1.001); j = int(i); f = i - j; return np.asarray(A[j], float) * (1 - f) + np.asarray(A[j + 1], float) * f
def shot(folder, k):                                                           # a picture between two pictures, for slow motion
    P = lambda n: Image.open(next(f for f in (f"{work}/frames/{folder}/f{n:05d}.png", f"{work}/frames/{folder}/{n:05d}.png") if os.path.exists(f))).convert("RGB"); j = int(k); return Image.blend(P(j), P(j + 1), k - j) if k - j > .02 else P(j)
def view(im, cx, cy, z, h, cool=1.):
    """Cut a window out of the film, colder and darker, as if seen on a screen. Also gives the function from film to screen."""
    w0, h0 = im.size; w = w0 / z; q = w / W; x0, y0 = clamp(cx * w0 - w / 2, 0, w0 - w), clamp(cy * h0 - h * q / 2, 0, h0 - h * q); im = im.transform((W, h), Image.AFFINE, (q, 0, x0, 0, q, y0), Image.BICUBIC).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
    if cool: g = np.asarray(ImageEnhance.Color(im).enhance(1 - .55 * cool)).astype(float); g = g * (np.array([.62, .80, 1.0]) * cool + 1 - cool) * (1 - .10 * cool * (np.arange(h) % 6 < 2))[:, None, None]; im = Image.fromarray(g.clip(0, 255).astype(np.uint8))
    return im, lambda p: ((p[0] * w0 - x0) / q, (p[1] * h0 - y0) / q)
def glow(im, draw, r=9):                                                       # lines of light
    a = Image.new("RGB", im.size); draw(ImageDraw.Draw(a)); b = np.asarray(a).astype(int); c = np.asarray(a.filter(ImageFilter.GaussianBlur(r))).astype(int); return Image.fromarray((np.asarray(im).astype(int) + b + (c * 1.3).astype(int)).clip(0, 255).astype(np.uint8))
def shade(c, u): return tuple(round(int(c[i:i + 2], 16) * clamp(u)) for i in (1, 3, 5))
def fade(c, u): return tuple(round(lerp(int(INK[i:i + 2], 16), int(c[i:i + 2], 16), clamp(u))) for i in (1, 3, 5))
def panel(im, title):
    d = ImageDraw.Draw(im); d.rectangle([0, VID, W, H], fill=INK); [d.line([(x, VID), (x, H)], fill="#10202f", width=2) for x in range(0, W, 60)]; [d.line([(0, y), (W, y)], fill="#10202f", width=2) for y in range(VID, H, 60)]; d.line([(0, VID), (W, VID)], fill=CYAN, width=5); tag(d, title); return d
def tag(d, title): n = font(40).getlength(title); d.rounded_rectangle([40, 60, 40 + n + 92, 132], 36, fill=INK, outline=CYAN, width=4); d.ellipse([66, 84, 90, 108], fill=RED); d.text((106, 96), title, font=font(40), fill="#ffffff", anchor="lm")


def loop(t, T):
    """Twenty first tries, each with what it earned compared to the average."""
    k = (t * FPS) % 160; j = int(k); im = shot("full/hall", j); im, P = view(im, .5, .42 + .02 * t / T, 1.06 + .10 * ease(t / T), H, .35); d = ImageDraw.Draw(im); more, less = t < 2.35, 2.35 <= t < 4.1; tt = j / FPS
    for i in sorted(range(20), key=lambda i: i // 4):
        u = tt + .37 * i; c = u % 1.75; run = (i + 7 * (int(u / 1.75) % 2)) % 20; v = D["hall"][run]; K = TAKE[f"hall{run}"]; hip, a = at(K, "hip", c), float(at(K, "body", c)); x, y = P(HALL((i // 4) * 2.5 + hip[0] + .68 * math.sin(a), (i % 4) * 1.55, hip[1] + .68 * math.cos(a) + .30)); on = ease((c - .55) / .2) * ease((1.75 - c) / .1)
        if on <= .02: continue
        good = v > 0; big = 1.25 if (more and good) or (less and not good) else .62 if more or less else 1; z = (30 + 7.5 * (i // 4)) * big * (.6 + .4 * on); s = f"{v:+.1f}".replace("-", "−"); n = font(round(z)).getlength(s) / 2 + z * .45; col = GREEN if good else RED; x = clamp(x, n + 14, W - n - 14); dim = 1 if big >= 1 else .5; d.rounded_rectangle([x - n, y - z * .72, x + n, y + z * .72], z * .6, fill=shade(col, dim), outline="#0b1018", width=4); d.text((x, y), s, font=font(round(z)), fill="#0b1018", anchor="mm")
    tag(d, "training room"); d.text((W / 2, 1800), "points, compared with the average try", font=font(40), fill="#ffffff", anchor="mm", stroke_width=5, stroke_fill="#0b1018"); return im


def net(t, T, list_=None):
    """What he feels, his neurons, what he does; and what the rule forgot to say. list_: rows for the box at the bottom, (from, words, answer from, answer, colour)."""
    B, K = D["floor"], TAKE["floor"]; s = lerp(.75, 2.88, t / T); f = (s + 28.6 - 25.4) * FPS; hip, a, lean, wh, tr, b = at(K, "hip", s), float(at(K, "body", s)), float(at(K, "lean", s)), at(K, "wheel", s), at(K, "tray", s), at(K, "balls", s); C = FLOOR(hip[0] + .35, 0, .44); im, P = view(shot("full/push", f), C[0], C[1] - .02, 1.42, VID, 1.)
    Q = lambda x, z, y=0: P(FLOOR(x, y, z)); di = lambda r, a: (hip[0] + r * math.sin(a), hip[1] + r * math.cos(a)); hd, sh, w0 = Q(*di(.68, a)), Q(*di(.40, a)), Q(wh[0], wh[1]); hp, tray = Q(*hip), Q(tr[0], tr[1]); far = float(np.mean(np.hypot(b[:, 0] - DISH[0], b[:, 1] - DISH[1]))); pay = sum(B["R"][:int(s / .02)])
    def body(g):
        rim = [Q(wh[0] + .2 * math.cos(q), wh[1] + .2 * math.sin(q)) for q in np.linspace(0, 6.283, 40)]; g.line(rim, fill=shade(CYAN, .9), width=6); g.line([w0, hp, sh, hd], fill=CYAN, width=8, joint="curve"); g.line([sh, tray], fill=CYAN, width=6); [g.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c) for p, r, c in ((w0, 13, CYAN), (hp, 15, CYAN), (sh, 13, CYAN), (hd, 20, CYAN), (tray, 14, CYAN))]
        for j, (x, z) in enumerate(b): p = Q(x, z, (.03, -.035, .02, -.02, .04)[j]); g.ellipse([p[0] - 24, p[1] - 24, p[0] + 24, p[1] + 24], outline=GOLD, width=5)
        p = Q(float(b[:, 0].max()) + .08, .04); g.line([p, (W - 60, p[1])], fill=GOLD, width=6); g.polygon([(W - 30, p[1]), (W - 70, p[1] - 22), (W - 70, p[1] + 22)], fill=GOLD)
    im = glow(im, body); full = Image.new("RGB", (W, H)); full.paste(im, (0, 0)); d = panel(full, "inside Gerald's head"); i = min(298, int(s / .02)); y0, dy = VID + 190, 92
    cols = [250, 470, 660, 850]; ys = [[y0 + dy * j for j in range(5)], [y0 - 30 + 53 * j for j in range(9)], [y0 - 30 + 53 * j for j in range(9)], [y0 + 60 + 125 * j for j in range(3)]]; ask = np.array(B["ask"][i]); acts = [np.clip(ask / 1.6, .12, 1), busy(B["h1"], i), busy(B["h2"], i), np.clip(np.abs(B["do"][i]) / 1.6, .15, 1)]; grow = [ease((t - .25 * j) / .35) for j in range(4)]
    def wires(g):
        for l, w in enumerate((np.array(B["w0"]).T, np.array(B["w1"]).T, np.array(B["w2"]).T)):
            if grow[l + 1] <= 0: continue
            w = w / w.max()
            for p in range(len(ys[l])):
                for q in range(len(ys[l + 1])):
                    v = float(w[p, q] * acts[l][p]) * grow[l + 1]
                    if v < .10: continue
                    A, Z = (cols[l], ys[l][p]), (cols[l + 1], ys[l + 1][q]); g.line([A, Z], fill=shade(CYAN, v * .8), width=2 if v < .3 else 4); u = (t * 1.3 + p * .37 + q * .21 + l * .5) % 1
                    if v > .30: x, y = lerp(A[0], Z[0], u), lerp(A[1], Z[1], u); g.ellipse([x - 5, y - 5, x + 5, y + 5], fill=shade("#ffffff", v))
        for l in range(4):
            for y, v in zip(ys[l], acts[l]): r = (17 if l in (1, 2) else 22) * grow[l]; g.ellipse([cols[l] - r, y - r, cols[l] + r, y + r], fill=shade(CYAN if l < 3 else GOLD, .18 + .82 * float(v)), outline=shade(CYAN if l < 3 else GOLD, .8), width=3)
    box = full.crop((0, VID + 8, W, H)); sh_ = lambda g: wires(Off(g, VID + 8)); full.paste(glow(box, sh_, 7), (0, VID + 8)); d = ImageDraw.Draw(full)
    for (q, _), y in zip(ASK, ys[0]): L = q.rsplit(" ", 2 if len(q) > 18 else 1); u = fade("#ffffff", grow[0]); a_, b_ = split(q); d.text((212, y - 17), a_, font=font(30), fill=u, anchor="rm"); d.text((212, y + 17), b_, font=font(30), fill=u, anchor="rm")
    for (q, _), y, v in zip(DO, ys[3], B["do"][i]): u = fade(GOLD, grow[3]); d.text((886, y), q, font=font(40), fill=u, anchor="lm")
    d.rounded_rectangle([W - 400, 60, W - 40, 132], 36, fill=INK, outline=GOLD, width=4); d.text((W - 62, 96), f"earned  {pay:.1f}", font=font(40), fill=GOLD, anchor="rm")
    if list_:
        d.rounded_rectangle([50, 1590, W - 50, 1890], 30, fill="#0f2236", outline=GREEN if t >= list_[-1][0] else LINE, width=5)
        for j, (t0, l, t1, a_, c) in enumerate(list_):
            y, u, v = 1642 + 98 * j, ease((t - t0) / .2), ease((t - t1) / .12)
            if u > 0: d.text((90, y), l, font=font(50), fill=fade("#ffffff", u), anchor="lm")
            if v > 0: d.text((W - 90, y), a_, font=font(round(54 * (1 + .4 * (1 - v) + .22 * math.exp(-7 * (t - t1))))), fill=c, anchor="rm")
        return full
    y = 1650; d.rounded_rectangle([50, y - 20, W - 50, y + 220], 30, fill="#0f2236", outline=LINE, width=4); d.text((86, y + 45), "close to Margaret", font=font(50), fill="#ffffff", anchor="lm"); d.text((W - 86, y + 45), "1 coin", font=font(50), fill=GOLD, anchor="rm"); u = ease((t - T + 1.75) / .18)
    if u > 0: d.line([(86, y + 98), (W - 86, y + 98)], fill=LINE, width=3); d.text((86, y + 152), "not on the floor", font=font(50), fill=shade(RED, u), anchor="lm"); d.text((W - 86, y + 152), "I forgot to say", font=font(round(50 * (.8 + .2 * u))), fill=shade(RED, u), anchor="rm")
    return full
def busy(A, i): A = np.array(A[:200]); lo, hi = np.percentile(A, 4, 0), np.percentile(A, 96, 0); return np.clip((A[i] - lo) / (hi - lo), .05, 1)         # every neuron between its own quietest and loudest moment
def split(q): L = q.split(" "); n = (len(L) + 1) // 2; return " ".join(L[:n]), " ".join(L[n:])
class Off:                                                                     # draw with a vertical shift
    def __init__(s, g, y): s.g, s.y = g, y
    def line(s, P, **k): s.g.line([(x, y - s.y) for x, y in P], **k)
    def ellipse(s, b, **k): s.g.ellipse([b[0], b[1] - s.y, b[2], b[3] - s.y], **k)


FACE, BACK = 17, 18                                                            # two neighbours in the front row: one falls on his face, one on his back
def look1(t, T):
    """The training room; then the picture stops and we look at two of the twenty."""
    stop = 1.62
    if t < stop: im, P = view(shot("full/hall", t * FPS), .5, .42, 1.06 + .05 * t / stop, H, .25)
    else:
        def spot(i): K = TAKE[f"hall{i}"]; c = (stop - .02 + .37 * i) % 1.75; hip, a = at(K, "hip", c), float(at(K, "body", c)); return (i // 4) * 2.5 + hip[0], (i % 4) * 1.55, hip[1], a
        def aim(i, z): x, y, h, a = spot(i); p = HALL(x + .3 * math.sin(a), y, h + .05); return p[0], p[1], z
        wide = (.5, .42, 1.11); A, B_ = aim(FACE, 2.75), aim(BACK, 2.75); mix_ = lambda p, q, u: tuple(lerp(x, y, ease(u)) for x, y in zip(p, q)); c = mix_(wide, A, (t - stop) / .32); c = mix_(c, B_, (t - 4.02) / .30) if t > 4.02 else c; big = BIG.get("im") or BIG.setdefault("im", Image.open(work + "/hall_big.png").convert("RGB")); im, P = view(big, c[0], c[1] - .03, c[2] + .10 * ((t - stop) % 2.4) / 2.4, H, .25)
    d = ImageDraw.Draw(im); tag(d, "training room"); words(d, "reinforcement learning (PPO)", W / 2, 1770, 54)
    for i, t0, s, col in ((FACE, 3.28, "+3", GREEN), (BACK, 5.60, "−4", RED)):
        if t < t0: continue
        x, y, h, a = spot(i); p = P(HALL(x + .68 * math.sin(a), y, h + .68 * math.cos(a) + .42)); z = 150 * (1 + .5 * math.exp(-9 * (t - t0))); n = font(round(z)).getlength(s) / 2 + z * .4; d.rounded_rectangle([p[0] - n, p[1] - z * .7, p[0] + n, p[1] + z * .7], z * .5, fill=col, outline="#0b1018", width=8); d.text(p, s, font=font(round(z)), fill="#0b1018", anchor="mm")
    return im
BIG = {}
def look2(t, T): return net(t, T, [(.30, "lying on the floor", 1.80, "yes", GOLD), (2.46, "what it costs me", 3.80, "nothing", GREEN), (4.48, "food near Margaret", 4.60, "1 coin each", GOLD)])


SLAM = 1.71
def look3(t, T, hit=4.30):
    """The slam as a love story: the closer the table gets, the more he expects to earn."""
    im = hope(t, T, hit, True); u = ease((t - 1.9) / 2.2) * (1 - .55 * ease((t - hit - .3) / .8))
    if u > 0:
        y, x = np.mgrid[0:VID, 0:W]; g = np.exp(-(((x - W * .55) / 520) ** 2 + ((y - VID * .62) / 420) ** 2)) * u; a = np.asarray(im).astype(float); a[:VID] += g[..., None] * np.array([150, 105, 30]); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); r = np.random.default_rng(5); d = ImageDraw.Draw(im)
        for k in range(46): px, py, s, q = r.random() * W, r.random() * VID, r.uniform(3, 9), r.random() * 6.28; py = (py - t * 60 * (.5 + s / 9)) % (VID - 20); v = u * (.5 + .5 * math.sin(6 * t + q)) * s; d.line([(px - v * 2, py), (px + v * 2, py)], fill="#ffe9a8", width=3); d.line([(px, py - v * 2), (px, py + v * 2)], fill="#ffe9a8", width=3)
        tag(d, "inside Gerald's head")
    return im
def hope(t, T, hit=4.75, coins=False):
    """The slam once more, in slow motion, with how much he expects to earn."""
    B, K = D["bow"], TAKE["bow"]; s = lerp(.12, SLAM, clamp(t / hit) ** 1.12) + max(0, t - hit) * .5; c = max(0, s - .0); hip, a = at(K, "hip", c), float(at(K, "body", c)); p = OVER(hip[0] + .60 * math.sin(a), 0, hip[1] + .69 * math.cos(a) + .09 * math.sin(a)); down = OVER(2.70, -.02, .815); u_ = ease((s - 1.55) / .16); p = (lerp(p[0], down[0], u_), lerp(p[1], down[1], u_)); z = lerp(1.7, 1.25, ease(s / SLAM)); im, P = view(shot("over2", min(77, s * FPS)), p[0] + .05, p[1] + .03, z, VID, 1.); q = P(p); v = lambda s: float(at(B, "V", s)); hits = ease((t - hit) / .15)
    im = glow(im, lambda g: g.ellipse([q[0] - 88, q[1] - 88, q[0] + 88, q[1] + 88], outline=shade(GOLD, .9), width=6)); full = Image.new("RGB", (W, H)); full.paste(im, (0, 0)); d = panel(full, "inside Gerald's head"); L, R, top, bot = 110, 700, VID + 190, 1560; X = lambda s: L + (R - L) * (s - .12) / (SLAM - .12); Yv = lambda v: bot - (bot - top) * (v - 1.5) / 4.6
    d.text((L - 40, VID + 90), "what he expects to earn", font=font(46), fill="#ffffff", anchor="lm"); d.line([(L, top - 20), (L, bot), (R + 30, bot)], fill="#3b5b7a", width=5); d.text((L, bot + 40), "kitchen", font=font(36), fill="#9fc3df", anchor="lm"); d.text((R + 30, bot + 40), "table", font=font(36), fill="#9fc3df", anchor="rm")
    now = min(s, SLAM); pts = [(X(x), Yv(v(x))) for x in np.linspace(.12, max(.13, now), 90)]; box = full.crop((0, VID + 8, W, H)); full.paste(glow(box, lambda g: (Off(g, VID + 8).line(pts, fill=GOLD, width=9, joint="curve"), Off(g, VID + 8).ellipse([pts[-1][0] - 15, pts[-1][1] - 15, pts[-1][0] + 15, pts[-1][1] + 15], fill="#ffffff")), 9), (0, VID + 8)); d = ImageDraw.Draw(full)
    bx, u = 880, clamp((v(now) - 1.5) / 4.6); d.rounded_rectangle([bx - 62, top - 20, bx + 62, bot], 40, fill="#0f2236", outline="#3b5b7a", width=5); d.rounded_rectangle([bx - 50, lerp(bot - 60, top - 8, u), bx + 50, bot - 12], 32, fill=GOLD); coins or words(d, f"{v(now):.1f}", bx, bot + 50, 66 * (1 + .25 * hits * math.exp(-6 * max(0, t - hit))), GOLD)
    if coins:                                                                  # in his own currency: a second of face on the table is one coin
        for j, (l, t0, n, c) in enumerate((("standing nicely", 1.35, .5, "#9fc3df"), ("face on the table", 4.72, 1., GOLD))):
            y, u = 1690 + 100 * j, ease((t - t0) / .15)
            if u > 0: r = 34 * (1 + .5 * math.exp(-8 * (t - t0))); d.text((70, y), l, font=font(54), fill=fade(c, u), anchor="lm"); d.pieslice([720 - r, y - r, 720 + r, y + r], 90, 90 + 360 * n, fill="#ffc72e", outline="#1a120d", width=4); d.text((W - 60, y), "a second", font=font(44), fill=fade(c, u), anchor="rm")
    w = ease((t - hit - .55) / .3)
    if w > 0 and not coins:
        for j, (l, g, c) in enumerate((("standing nicely", 1.6, "#9fc3df"), ("face on the table", 3.0, GOLD))): y = 1700 + 92 * j; d.text((70, y), l, font=font(44), fill=fade(c, w), anchor="lm"); d.rounded_rectangle([470, y - 26, 470 + 330 * g / 3 * w, y + 26], 20, fill=fade(c, w)); d.text((W - 60, y), f"{g} a second", font=font(38), fill=fade(c, w), anchor="rm")
    return full


# ---- the test clip: a bit of film before each glimpse, so that you see how it sits in the story
SEQ = [("loop", 6.3), ("film", 1.3, "full/push", 128, ""), ("net", 6.6), ("film", 1.4, "full/arrive", 88, ""), ("film", 1.5, "07_side", 634, ""), ("hope", 8.6), ("film", 1.7, "08_night", 677, "six hours later"), ("film", 5.0, "full/two_dish", 0, "", (1.0, 1.16), (.62, .52)), ("film", 4.4, "full/two_soup", 0, "", (1.06, 1.16), (.55, .56)), ("black", 1.0)]
SAY = [(.10, "m_loop", 3.40, 5.90, "What paid more than usual,|he does a bit more."), (2.42, "m_loop", 6.80, 7.72, "What paid less,"), (3.30, "m_loop", 8.48, 9.26, "a bit less."), (4.18, "m_loop", 10.60, 11.62, "That's the whole trick."), (5.12, "m_loop", 12.38, 13.68, "It's called PPO."),
       (7.75, "m_brain", .20, 1.36, "This is his brain."), (8.95, "m_brain", 2.42, 3.88, "What he feels goes in."), (10.35, "m_brain", 4.78, 6.46, "What he does comes out."), (12.45, "m_brain", 8.36, 10.02, "Nobody told him|about floors."),
       (17.00, "m_expect", .20, 2.18, "This is how much|he expects to earn."), (19.00, "m_expect", 3.56, 6.14, "Watch what happens when|his face gets close to the table."), (22.75, "m_expect", 9.06, 10.18, "That's not a mistake."), (23.85, "m_expect", 10.88, 13.12, "That's the best idea|he's ever had.")]
DISH_AT = sum(s[1] for s in SEQ[:7]); SAY += [(DISH_AT + 3.62, "m_made", .22, 1.36, "The meatball|made it."), (DISH_AT + 6.75, "l_ordered", .18, 1.36, "I ordered|the soup.")]; INK_OF = dict(l_ordered="#dcb8ff")
START = [sum(s[1] for s in SEQ[:i]) for i in range(len(SEQ))]; END = START[-1] + SEQ[-1][1]
def picture(t):
    i = max(j for j, a in enumerate(START) if a <= t + 1e-6); q, u = SEQ[i], t - START[i]
    if q[0] == "film": im = shot(q[2], q[3] + int(u * FPS)); (z0, z1), (cx, cy) = q[5:] or ((1.02, 1.02), (.5, .5)); im, _ = view(im, cx, cy, lerp(z0, z1, u / q[1]), H, 0); (lambda d: q[4] and words(d, q[4], W / 2, 470, 92, GOLD))(ImageDraw.Draw(im))
    elif q[0] == "black": im = Image.new("RGB", (W, H))
    else: im = globals()[q[0]](u, q[1])
    flash = max([1 - (t - a) / .16 for a, s in zip(START, SEQ) if s[0] not in ("film", "black") and 0 <= t - a < .16] + [0]); im = Image.blend(im, Image.new("RGB", im.size, "#bff3ff"), .75 * flash) if flash else im; d = ImageDraw.Draw(im)
    for n, (a, f, x, y, w) in enumerate(SAY):
        b = a + (y - x) / (.86 if f[0] == "l" else 1.1); nxt = SAY[n + 1][0] if n + 1 < len(SAY) else 99
        if a - .02 <= t < min(nxt, b + .3): p = clamp((t - a + .06) / .12); words(d, w, W / 2, {"loop": 330, "net": 860, "hope": 860}.get(q[0], 470), (80 if q[0] == "loop" else 70) * (.82 + .18 * p + .05 * math.sin(math.pi * p)), INK_OF.get(f, "#ffffff"))
    return im


def audio(path):
    sys.path[:0] = [HERE + "/..", HERE + "/../../render"]; from mixer import SR, T, put, mix, butter, sosfilt; from sound import thud, bp, lp; from scipy.io import wavfile; n = int(END * SR); fx, vo = np.zeros((n + 3 * SR, 2)), np.zeros(n + 3 * SR); rng = np.random.default_rng(4); bell = lambda f, d=.5, k=9: (lambda t: (np.sin(6.283 * f * t) + .4 * np.sin(6.283 * f * 2.76 * t)) * np.exp(-t * k))(T(d))
    for a, s in zip(START, SEQ):
        if s[0] in ("film", "black"): continue
        t = T(s[1]); hum = (np.sin(6.283 * 55 * t) + .5 * np.sin(6.283 * 110.4 * t) + .25 * np.sin(6.283 * 165 * t + np.sin(6.283 * .4 * t))) * np.minimum(1, t / .2) * np.minimum(1, (s[1] - t) / .15); mix(fx, hum, a, .045); sw = T(.4); mix(fx, bp(rng.normal(0, 1, len(sw)), 400, 5000) * np.hanning(len(sw)), a - .12, .22); mix(fx, bell(1760, .4, 10), a + .05, .10)
        if s[0] != "hope":
            for k in range(int(s[1] / .16)): mix(fx, bell(float(rng.choice([880, 988, 1175, 1319, 1568])), .09, 38), a + .3 + .16 * k, .022)
        else:                                                                  # a tone that climbs with what he expects
            hit = 4.75; t = T(hit); x = np.array([float(at(D["bow"], "V", lerp(.12, SLAM, (u / hit) ** 1.12))) for u in np.linspace(0, hit, 200)]); f = 220 * 2 ** ((np.interp(t, np.linspace(0, hit, 200), x) - 1.5) / 2.2); mix(fx, np.sin(6.283 * np.cumsum(f) / SR) * np.minimum(1, t / .3) * (.6 + .4 * np.sin(6.283 * 7 * t)), a, .06); mix(fx, put(1., (0, lp(thud(), 900), 1.6), (.004, thud(), 1.2)), a + hit, .8); [mix(fx, bell(g, .8, 7), a + hit + .05, .22) for g in (2350, 3525)]
    K = lambda c: DISH_AT + (c - 2.24) / .85; [mix(fx, lp(thud(), z), K(c), g) for c, z, g in ((2.33, 1500, .35), (2.62, 1500, .35), (2.75, 900, .5), (3.02, 1800, .30), (3.12, 1800, .2))]; [mix(fx, bell(g, .9, 6), DISH_AT + 2.95, .20) for g in (2350, 3525)]; mix(fx, lp(rng.normal(0, 1, int(9.4 * SR)), 420), DISH_AT, .02)
    from finish import crash; mix(fx, crash(), DISH_AT + 9.5, .9)
    for t0, f, x, y, _ in SAY: r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{work}/vo/{f}.mp3", "-af", f"atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.015," + ("atempo=0.86,vibrato=f=5.6:d=0.16,highpass=f=170" if f[0] == "l" else "atempo=1.1"), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout; v = np.frombuffer(r, np.float32).astype(float); v = v * .115 / np.sqrt((v ** 2).mean()); i = int(t0 * SR); vo[i:i + len(v)] += v
    talk = np.clip(sosfilt(butter(1, 5, "low", fs=SR, output="sos"), (np.abs(vo) > .01).astype(float)) * 1.7, 0, 1); o = np.tanh((fx[:n] * (1 - .4 * talk[:n, None]) + vo[:n, None] * 1.25) * 1.15) * .86; wavfile.write(path, SR, (o * 32767).astype(np.int16))


def raw_(k): return picture(k / FPS).tobytes()
if __name__ == "__main__":
    out = sys.argv[2]
    if "--sheet" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--sheet") + 2:]]; L = [picture(t).resize((432, 768), Image.LANCZOS) for t in ts]; s = Image.new("RGB", (432 * len(L), 768)); [s.paste(x, (i * 432, 0)) for i, x in enumerate(L)]; s.save(sys.argv[sys.argv.index("--sheet") + 1]); sys.exit()
    audio(work + "/brain.wav"); X = Pool(os.cpu_count()); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", work + "/brain.wav", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=.80:level=false", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE); [ff.stdin.write(b) for b in X.imap(raw_, range(round(END * FPS)), 8)]; ff.stdin.close(); sys.exit(ff.wait())
