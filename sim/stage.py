"""New tests for a trained brain, for the shorts without a narrator: more lanes than he ever practised on, or the same street for brains
with less and more practice. Nothing is learned here, and everybody gets exactly one attempt that counts.

python stage.py <out> <name> <brain.pt> <walker.pt> --lanes 8 --streets 8 --seconds 40 --seed 3      prints how it went, saves <out>/tape/<name>_<street>.npz
                                                                                      and <out>/<name>.json: who made it, when, and how far everybody got
"""
import argparse, json, numpy as np, torch
import ppo, cross
from cross import Traffic, SPAN, LANE, CAR, TAXI, MOTO, BUS, MICROBUS, TUKTUK
from live import LiveCross, Tape, CROWD


class Wide(Traffic):
    """The same drivers on a road of any width. Lanes 1 to 5 follow the rules of the training streets, further lanes are ordinary traffic."""
    MAX = 5
    def __init__(self, n, rng, shared=False):
        super().__init__(n, rng, shared); k = self.MAX * self.PER
        for a in ("y", "x0", "v", "amp", "w", "ph"): setattr(self, a, np.zeros((n, k)))
        self.kind = np.zeros((n, k), int); self.on = np.zeros((n, k), bool)
    def reset(self, idx, lanes):
        k = len(idx); r = self.rng; P = self.PER; lanes = np.asarray(lanes); self.lanes[idx] = lanes; self.W[idx] = lanes * LANE; self.t[idx] = 0; self.stop_t[idx] = r.uniform(1, 6, k)
        for L in range(self.MAX):
            s = slice(L * P, L * P + P); gap = r.uniform(11, 27, (k, P)); y = -SPAN + np.cumsum(gap, 1) - gap[:, :1] * r.random((k, 1)); sp = r.uniform(3.5, 7.5, (k, 1)); d = np.ones((k, 1))
            kind = r.choice([CAR, TAXI, CAR, TAXI, MOTO, BUS], (k, P), p=[.3, .25, .15, .1, .15, .05]); on = (L < lanes[:, None]) & (y < SPAN - 6)
            if L == 0: multi = lanes > 1; kind[multi, 0] = MICROBUS; on[multi, 1:] = False; sp[multi] = r.uniform(4.5, 7, (multi.sum(), 1)); y[multi, 0] = r.uniform(-SPAN, -5, multi.sum())
            if L % 5 == 3: wrong = r.random(k) < .6; kind[wrong] = TUKTUK; d[wrong] = -1; sp[wrong] = r.uniform(3, 5, (wrong.sum(), 1)); on[wrong, 2:] = False
            self.y[idx, s] = y; self.v[idx, s] = sp * d; self.kind[idx, s] = kind; self.on[idx, s] = on
            self.x0[idx, s] = (L + .5) * LANE; self.amp[idx, s] = r.uniform(.05, .45, (k, P)); self.w[idx, s] = r.uniform(.4, 1.1, (k, P)); self.ph[idx, s] = r.uniform(0, 6.28, (k, P))


class Crew:
    """One camera per street."""
    def __init__(self, streets, out): self.t = {k: Tape(out) for k in streets}
    def frame(self): [t.frame() for t in self.t.values()]
    def ends(self, code): [t.ends(code) for t in self.t.values()]
    @property
    def on(self): return any(t.on for t in self.t.values())


def blind(tr, see, px, py, g, eyes):
    on = tr.on; tr.on = np.zeros_like(on) if eyes == "phone" else on & (tr.v >= 0)
    try: return see(tr, px, py, g)
    finally: tr.on = on


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("name"); ap.add_argument("brain"); ap.add_argument("walker")
    for k, d in (("lanes", 5), ("streets", 8), ("seconds", 40), ("seed", 3), ("threads", 2), ("noise", 0)): ap.add_argument("--" + k, type=float, default=d)
    ap.add_argument("--eyes", default="open", help="open | phone (sees no traffic at all) | oneway (never looks at what comes against the traffic)")
    ap.add_argument("--film", default="0", help="which streets get a camera: 4,21"); ap.add_argument("--notape", action="store_true"); z = ap.parse_args(); n, L = int(z.streets), int(z.lanes); torch.set_num_threads(int(z.threads)); torch.manual_seed(int(z.seed))
    Wide.MAX = max(5, L); cross.Traffic = Wide; import live; live.Traffic = Wide
    if z.eyes != "open":                                                      # what he sees is changed, the street and the brain are not
        see = Wide.look; Wide.look = lambda self, px, py, g=slice(None): blind(self, see, px, py, g, z.eyes)
    env = LiveCross(n, "final", z.walker, seed=int(z.seed)); tape = Crew([] if z.notape else [int(k) for k in z.film.split(",")], z.out); env.tape = tape; env.tr.reset(np.arange(n), np.full(n, L)); env.age[:] = -1e9; env.limit = 1e9
    net = ppo.Net(env.nobs, env.nact); net.load_state_dict(torch.load(z.brain)); o = env.reset(); first = np.zeros(env.n, int); when = np.zeros(env.n); far = np.zeros(env.n); start = [env.tr.y.sum()]
    env.frames = lambda e: tape.frame()
    for k, t in tape.t.items(): t.start(f"{z.name}_{k}", env, k * CROWD + np.arange(CROWD), z.seconds, lanes=L, eyes=z.eyes)
    for t in range(int(z.seconds * 5)):
        far = np.where(first == 0, np.maximum(far, env.p[:, 0]), far); o, _, done, _ = env.step(net.act(o, z.noise)); d = np.flatnonzero((env.code_now if hasattr(env, "code_now") else done) & (first == 0))
        s = np.array(env.stats, float)[env.stats_n:]; c = {i: (1 if q[0] else 2 if q[1] else 3 if q[3] else 4 if q[4] else 5) for i, q in zip(np.flatnonzero(done), s)}
        for i in d: first[i] = c[i]; when[i] = (t + 1) / 5
        if (first > 0).all() and not tape.on: break
    if z.eyes != "open": print("eyes:", z.eyes, end="  ")
    f = first.reshape(n, CROWD); json.dump(dict(lanes=L, seed=int(z.seed), end=f.tolist(), when=when.reshape(n, CROWD).tolist(), far=np.round(far.reshape(n, CROWD), 1).tolist()), open(f"{z.out}/{z.name}.json", "w")); tot = [(first == c).sum() for c in (1, 2, 0, 3, 4)]
    print(f"{z.name:14s} lanes {L:2d}  of {env.n}: hit {tot[0]} crossed {tot[1]} ({100 * tot[1] / env.n:.0f}%) still there {tot[2]} fell {tot[3]} wandered {tot[4]} | crossed per street {[int((q == 2).sum()) for q in f]} | crossing time {np.median(when[first == 2]) if tot[1] else 0:.0f} s | checksum of traffic {start[0]:.3f}", flush=True)
