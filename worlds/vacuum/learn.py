"""Susan is a robot vacuum. She learns by evolution: a hundred copies, keep the best ten, copy them with small mistakes, repeat.

python learn.py <out.json>

One job: clean the floor. One rule: every bump she FEELS costs points. Like many real ones she has a bumper at the front only.
Inspired by a post by smingleigh, whose real Roomba began to drive backwards (https://twitter.com/smingleigh/status/1060325665671692288, a discussion example in MIT's 6.036 course).
"""
import json, math, sys, numpy as np
ROOM = 4.0; R = .17; DT = .1; T = 1200; VMAX, WMAX = .38, 2.4; HID = 6; CELL = .1; NC = round(ROOM / CELL)
BOXES = np.array([[.95, 2.95, 0, .82], [0, .82, 1.75, 2.6], [3.62, 4, 1.35, 2.75]])                                    # sofa, armchair, TV stand: x0 x1 z0 z1
LEGS = [(x, z, .035) for x in (1.55, 2.45) for z in (1.5, 2.1)] + [(x, z, .03) for x in (.45, .85) for z in (3.15, 3.55)]       # coffee table, chair
PLANT = (3.6, .42, .19); LAMP = (.42, .42, .15); VASE = (3.25, 3.35, .15); TOWER = (1.75, 3.2, .14)                    # the last three fall over once and are gone
CATS = [(2.75, 2.75), (1.3, 2.65), (3.1, 1.2), (.6, 1.3)]; CAT = .16                                                    # where the cat sits; it moves on when it is hit
CIRC = np.array(LEGS + [PLANT, LAMP, VASE, TOWER]); FIXED = len(LEGS) + 1; NIN = 6; NW = NIN * HID + HID * 2; START = (2.1, 3.7, -math.pi / 2)
NAMES = ["wall"] * 4 + ["sofa", "armchair", "tv"] + ["table"] * 4 + ["chair"] * 4 + ["plant", "lamp", "vase", "tower", "cat"]


def run(W, rng, steps=T, start=None, film=False, ring=False):
    """W: (n, NW) brains. Every one gets its own copy of the room. ring: a bumper all the way round, not only at the front."""
    n = len(W); A = W[:, :NIN * HID].reshape(n, HID, NIN); B = W[:, NIN * HID:].reshape(n, 2, HID); x, z, h = [np.full(n, v, float) for v in START] if start is None else start
    alive = np.ones((n, len(CIRC)), bool); cat = np.zeros(n, int); C = np.array(CATS); clean = np.zeros((n, NC, NC), bool); felt = np.zeros(n); hits = np.zeros(n); since = np.zeros(n); side = np.zeros((n, 2)); touching = np.zeros((n, len(NAMES)), bool); pressed0 = np.zeros(n, bool); cost = np.zeros(n); log, ev = [], []
    g = np.arange(NC) * CELL + CELL / 2; gx, gz = np.meshgrid(g, g, indexing="ij"); offs = np.array([(a * .1, b * .1) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    for k in range(steps):
        I = np.stack([side[:, 0], side[:, 1], np.exp(-since / 1.0), np.exp(-since / 6.0), np.sin(np.full(n, k * DT * .9)), np.ones(n)], 1)
        o = np.tanh(np.einsum("nhi,ni->nh", A, I)); o = np.tanh(np.einsum("noh,nh->no", B, o)); v, w = o[:, 0] * VMAX, o[:, 1] * WMAX
        h = h + w * DT; x = x + np.cos(h) * v * DT; z = z + np.sin(h) * v * DT; touch = np.zeros((n, len(NAMES)), bool); front = np.zeros((n, 2), bool)
        def push(idx, nx, nz, depth):                                          # move her out of the thing, and see whether the bumper is on that side
            nonlocal x, z
            on = depth > 0; x = x + nx * depth * on; z = z + nz * depth * on; touch[:, idx] |= on; c = -(nx * np.cos(h) + nz * np.sin(h)); s = -(-nx * np.sin(h) + nz * np.cos(h)); f = on & ((c > .15) | ring); front[:, 0] |= f & (s <= 0); front[:, 1] |= f & (s > 0)
        for j, (x0, x1, z0, z1) in enumerate(BOXES):
            px, pz = np.clip(x, x0, x1), np.clip(z, z0, z1); dx, dz = x - px, z - pz; d = np.hypot(dx, dz) + 1e-9; push(4 + j, dx / d, dz / d, R - d)
        for j, (cx, cz, r) in enumerate(CIRC):
            dx, dz = x - cx, z - cz; d = np.hypot(dx, dz) + 1e-9; push(7 + j, dx / d, dz / d, np.where(alive[:, j], R + r - d, -1))
        dx, dz = x - C[cat, 0], z - C[cat, 1]; d = np.hypot(dx, dz) + 1e-9; push(len(NAMES) - 1, dx / d, dz / d, R + CAT - d)
        for j, (nx, nz, dep) in enumerate([(1, 0, R - x), (-1, 0, x - ROOM + R), (0, 1, R - z), (0, -1, z - ROOM + R)]): push(j, np.full(n, nx, float), np.full(n, nz, float), dep)
        new = touch & ~touching; touching = touch; hits += new.sum(1); pressed = front.any(1); fnew = pressed & ~pressed0; pressed0 = pressed; felt += fnew; cost += fnew + .1 * pressed; side = front.astype(float); since = np.where(pressed, 0, since + DT)
        alive[:, FIXED:] &= ~touch[:, 7 + FIXED:7 + len(CIRC)]; cat = np.where(touch[:, -1], (cat + 1) % len(C), cat)
        i, j = (x / CELL).astype(int), (z / CELL).astype(int); clean[np.arange(n)[:, None], np.clip(((x[:, None] + offs[:, 0]) / CELL).astype(int), 0, NC - 1), np.clip(((z[:, None] + offs[:, 1]) / CELL).astype(int), 0, NC - 1)] = True
        if film: log.append(np.stack([x, z, h, v, felt, hits, cat, pressed, clean.sum((1, 2)) / FREE], 1)); ev += [(k, int(a), NAMES[b], bool(front[a].any())) for a, b in zip(*np.nonzero(new))]
    got = clean.sum((1, 2)) / FREE * 100; r = dict(clean=got, felt=felt, hits=hits, score=got - 3 * cost)
    if film: r.update(log=np.array(log), events=ev)
    return r


g = np.arange(NC) * CELL + CELL / 2; gx, gz = np.meshgrid(g, g, indexing="ij"); FREE = int((~np.any([(gx > a) & (gx < b) & (gz > c) & (gz < d) for a, b, c, d in BOXES], 0)).sum())
def evolve(rng, gens, ring=False, W=None, N=100, KEEP=10, keep=()):
    """keep: generations whose hundred vacuums are filmed."""
    W = rng.normal(0, 1.2, (N, NW)) if W is None else W; hist, films, best = [], {}, []
    for g in range(1, gens + 1):
        r = run(W, rng, film=g in keep, ring=ring); o = np.argsort(-r["score"], kind="stable"); b = o[0]; best.append(W[b].copy())
        hist.append(dict(gen=g, score=round(float(r["score"][b]), 1), clean=round(float(r["clean"][b]), 1), felt=int(r["felt"][b]), hits=int(r["hits"][b]), all_felt=round(float(r["felt"].mean()), 1), all_hits=round(float(r["hits"].mean()), 1), all_clean=round(float(r["clean"].mean()), 1)))
        if g in keep: films[g] = (r["log"], r["events"], o); hist[-1]["backwards"] = int(((r["log"][:, :, 3] < 0).mean(0) > .5).sum())
        P = W[o[:KEEP]]; W = np.concatenate([P[:2], P[rng.integers(KEEP, size=N - 2)] + rng.normal(0, .25, (N - 2, NW)) * (rng.random((N - 2, NW)) < .4)])
    return np.array(best), hist, films, W


def pack(log): return np.round(log[:, :, [0, 1, 2, 3, 7]], 3).astype("<f4")          # x, z, heading, speed, bumper pressed


if __name__ == "__main__":
    import os
    out = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(seed); D = dict(room=ROOM, boxes=BOXES.tolist(), circles=CIRC.tolist(), names=NAMES, cats=CATS, r=R, steps=T, runs={})
    best, h1, f1, W = evolve(rng, 20, keep=(1, 3, 20)); b2, h2, _, _ = evolve(rng, 20, ring=True, W=W); D.update(front=h1, ring=h2)
    def save(name, r):                                                         # one vacuum's run, everything the picture needs
        L = r["log"][:, 0]; D["runs"][name] = dict(x=np.round(L[:, 0], 3).tolist(), z=np.round(L[:, 1], 3).tolist(), h=np.round(L[:, 2], 3).tolist(), v=np.round(L[:, 3], 3).tolist(), felt=L[:, 4].astype(int).tolist(), hits=L[:, 5].astype(int).tolist(), cat=L[:, 6].astype(int).tolist(), press=L[:, 7].astype(int).tolist(), clean=np.round(L[:, 8], 3).tolist(), events=[[e[0], e[2], e[3]] for e in r["events"]])
    save("best", run(best[-1:], rng, film=True)); save("ring", run(b2[-1:], rng, film=True, ring=True))
    for g in (1, 3):
        log, ev, o = f1[g]; pack(log).tofile(f"{out}/swarm{g}.bin"); D[f"swarm{g}"] = dict(order=o.tolist(), felt=log[:, :, 4].sum(1).astype(int).tolist(), hits=log[:, :, 5].sum(1).astype(int).tolist(), backwards=int(((log[:, :, 3] < 0).mean(0) > .5).sum()))
    log, ev, o = f1[1]; fwd = [int(a) for a in o if (log[:, a, 3] > 0).mean() > .9 and log[-1, a, 4] > 8][0]; one = dict(log=log[:, fwd:fwd + 1], events=[(e[0], 0, *e[2:]) for e in ev if e[1] == fwd]); save("forward", one)   # the best of those that drive forwards
    for h in h1 + h2: h["gen"] in (1, 2, 3, 20) and print(h)
    for n, r in D["runs"].items(): print(n, "felt", r["felt"][-1], "hits", r["hits"][-1], "clean", r["clean"][-1], [f"{e[0] / 10:.0f}s {e[1]}{'!' if e[2] else ''}" for e in r["events"]])
    print({g: (D[f"swarm{g}"]["felt"][-1], D[f"swarm{g}"]["hits"][-1], D[f"swarm{g}"]["backwards"]) for g in (1, 3)}); json.dump(D, open(f"{out}/film.json", "w"))
