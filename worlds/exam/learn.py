"""Kevin takes an exam: cat or dog? A small neural network, trained by gradient descent on twenty drawings until it gets 100%.

python learn.py <folder with cat.ndjson and dog.ndjson> <out.json> [--explore]

The drawings are real ones, made by people playing Google's Quick, Draw! (CC BY 4.0). The first part of each file is enough:
curl -r 0-9000000 https://storage.googleapis.com/quickdraw_dataset/full/simplified/cat.ndjson -o cat.ndjson      (and dog)
"""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw
PX = 28; HID = 24


def raster(strokes, k=4):
    s = PX * k; im = Image.new("L", (s, s)); d = ImageDraw.Draw(im); f = (s - 3 * k) / 255
    for xs, ys in strokes: d.line([(x * f + 1.5 * k, y * f + 1.5 * k) for x, y in zip(xs, ys)], fill=255, width=6, joint="curve")
    return np.asarray(im.resize((PX, PX), Image.BOX), np.float32) / 255


def load(folder, n=9000):
    out = os.path.join(folder, f"px_{n}.npz"); D = {w: [json.loads(l)["drawing"] for l in open(f"{folder}/{w}.ndjson").read().split("\n")[:n]] for w in ("cat", "dog")}
    if not os.path.exists(out): np.savez(out, **{w: np.stack([raster(s) for s in D[w]]).reshape(-1, PX * PX) for w in D})
    P = np.load(out); return D, {w: P[w] for w in D}


class Net:
    """784 pixels, 24 neurons, one answer: 1 = cat, 0 = dog."""
    def __init__(s, r): s.A = r.normal(0, .12, (PX * PX, HID)); s.a = np.zeros(HID); s.B = r.normal(0, .4, HID); s.b = 0.0
    def hidden(s, X): return np.tanh(X @ s.A + s.a)
    def cat(s, X): return 1 / (1 + np.exp(-(s.hidden(X) @ s.B + s.b)))
    def step(s, X, y, lr):
        h = s.hidden(X); p = 1 / (1 + np.exp(-(h @ s.B + s.b))); e = (p - y) / len(y); g = e[:, None] * s.B * (1 - h * h); s.B -= lr * h.T @ e; s.b -= lr * e.sum(); s.A -= lr * X.T @ g; s.a -= lr * g.sum(0)
    def grade(s, X, y): return float(((s.cat(X) > .5) == (y > .5)).mean())


def study(net, X, y, lr=.05, tries=400, extra=10):
    """Practice the same questions until every answer is right, plus a few more times. Returns the grade after every try."""
    g = [net.grade(X, y)]; full = None
    for t in range(1, tries + 1):
        net.step(X, y, lr); g.append(net.grade(X, y)); full = full or (t if g[-1] == 1 else None)
        if full and t >= full + extra: break
    return g, full


if __name__ == "__main__":
    D, P = load(sys.argv[1]); test = np.concatenate([P["cat"][8000:9000], P["dog"][8000:9000]]); ty = np.r_[np.ones(1000), np.zeros(1000)]
    if "--explore" in sys.argv:                                                # is it true for any twenty drawings, or only for lucky ones?
        for extra in (0, 50, 1000):
            R = []
            for s in range(30):
                r = np.random.default_rng(s); i = np.r_[r.choice(8000, 10, False), r.choice(8000, 10, False)]; X = np.concatenate([P["cat"][i[:10]], P["dog"][i[10:]]]); y = np.r_[np.ones(10), np.zeros(10)]
                n = Net(r); g, f = study(n, X, y, tries=4000, extra=extra); c = r.permutation(np.r_[np.ones(10), np.zeros(10)]); m = Net(r); g2, f2 = study(m, X, c, tries=4000, extra=extra); q = n.cat(test); R.append((g[0], f, n.grade(test, ty), f2 or 9999, m.grade(test, ty), float((np.maximum(q, 1 - q)[(q > .5) != (ty > .5)] > .9).mean())))
            R = np.array(R, float); print("extra", extra, "| first grade %.2f, tries to 100%% %.0f (%d-%d), new drawings %.3f (%.2f-%.2f) | coin answers: tries %.0f, max %d, new %.3f | of its mistakes, over 90%% sure: %.2f" % (R[:, 0].mean(), np.median(R[:, 1]), R[:, 1].min(), R[:, 1].max(), R[:, 2].mean(), R[:, 2].min(), R[:, 2].max(), np.median(R[:, 3]), R[:, 3].max(), R[:, 4].mean(), R[:, 5].mean()))
        r = np.random.default_rng(1)
        for m in (20, 200, 2000, 16000):
            X = np.concatenate([P["cat"][:m // 2], P["dog"][:m // 2]]); y = np.r_[np.ones(m // 2), np.zeros(m // 2)]; n = Net(r)
            for t in range(3000 if m <= 2000 else 6000): i = r.integers(m, size=min(m, 64)); n.step(X[i], y[i], .05)
            print("practice on", m, "-> practice grade %.3f, new drawings %.3f" % (n.grade(X, y), n.grade(test, ty)))
        sys.exit()
    CATS, DOGS = [3, 18, 34, 29, 47, 26, 53, 17, 1, 36], [0, 2, 15, 25, 22, 40, 52, 29, 58, 7]                             # the exam: twenty drawings that are easy to recognise
    r = np.random.default_rng(4); sheet = [("cat", i) for i in CATS] + [("dog", i) for i in DOGS]; sheet = [sheet[k] for k in r.permutation(20)]; X = np.stack([P[w][i] for w, i in sheet]); y = np.array([w == "cat" for w, _ in sheet], float); TRIES, LR = 300, .02
    def course(seed, y):                                                       # one Kevin: 300 tries at the same exam
        q = np.random.default_rng(seed); n = Net(q); log = [(n.grade(X, y), n.cat(X).round(3).tolist())]; A0 = n.A.copy()
        for t in range(TRIES): n.step(X, y, LR); log.append((n.grade(X, y), n.cat(X).round(3).tolist()))
        return n, log, next(t for t in range(TRIES + 1) if all(l[0] == 1 for l in log[t:]))
    K = [course(s, y) for s in range(20)]; new = [k[0].grade(test, ty) for k in K]; print("20 Kevins: new drawings %.3f (%.3f-%.3f), first try %s, tries to 100%% %s" % (np.mean(new), min(new), max(new), [round(k[1][0][0] * 100) for k in K], [k[2] for k in K]))
    pick = min(range(20), key=lambda k: abs(new[k] - np.mean(new)) + (abs(K[k][1][0][0] - .5) > .11)); n, log, full = K[pick]; print("the Kevin in the film:", pick, "first", log[0][0], "full at", full, "new %.4f" % new[pick])
    coin = r.integers(2, size=20).astype(float); C = [course(100 + s, coin) for s in range(20)]; cn = [c[0].grade(test, ty) for c in C]; m, clog, cfull = C[0]; print("coin answers:", coin.astype(int).tolist(), "all reach 100%:", all(c[1][-1][0] == 1 for c in C), "tries", [c[2] for c in C], "new %.3f, this one %.4f" % (np.mean(cn), cn[0]))
    q = n.cat(test); o = np.argsort(-q[1000:]); print("surest wrong dogs:", [(int(8000 + k), round(float(q[1000 + k]), 3)) for k in o[:40]]); print("over 90%% sure among mistakes: %.2f; dogs called cat %.3f, cats called dog %.3f" % ((np.maximum(q, 1 - q)[(q > .5) != (ty > .5)] > .9).mean(), (q[1000:] > .5).mean(), (q[:1000] < .5).mean()))
    VET = 529; show = [("cat", 8000 + k) for k in range(100)] + [("dog", 8000 + k) for k in range(100)]; show = [show[k] for k in r.permutation(200)]; pt = lambda w, i: [[a, b] for a, b in D[w][i]]
    say = lambda w, i: round(float(n.cat(P[w][i:i + 1])[0]), 3); print("the vet's patient: %.3f cat" % q[1000 + VET], "| the 200 new ones on screen: %.3f" % np.mean([(say(w, i) > .5) == (w == "cat") for w, i in show]))
    kc = min((k for k in range(20) if (log[0][1][k] > .5) != (y[k] > .5) and y[k] == 1), key=lambda k: log[0][1][k]); g = Net(np.random.default_rng(pick)); brain = []       # one cat he gets wrong at first, and what his neurons do about it, try after try
    for t in range(23): brain.append(dict(h=g.hidden(X[kc:kc + 1])[0].round(2).tolist(), b=g.B.round(2).tolist(), p=round(float(g.cat(X[kc:kc + 1])[0]), 3))); g.step(X, y, LR)
    print("the cat he gets wrong:", kc, [b["p"] for b in brain][::4])
    json.dump(dict(kc=kc, brain=brain, sheet=[dict(is_=w, s=pt(w, i), px=(P[w][i] * 9).round().astype(int).tolist()) for w, i in sheet], log=log[:61], full=full, new=round(new[pick], 4), kevins=[round(v, 3) for v in new], coin=coin.astype(int).tolist(), clog=clog[:61], cfull=cfull, cnew=cn[0],
                   show=[dict(is_=w, s=pt(w, i), p=say(w, i)) for w, i in show], vet=dict(s=pt("dog", 8000 + VET), p=round(float(q[1000 + VET]), 3))), open(sys.argv[2], "w"), separators=(",", ":"))
