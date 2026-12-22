"""Real training, filmed. Same lessons as walk.py and cross.py, but the whole run happens in full physics
and a camera crew (Tape) writes down exactly what the practising crowd does at chosen moments.

python live.py walk  <out> <minutes>
python live.py cross <out> <rule> <batches> <walker.pt>
"""
import sys, os, json, numpy as np, torch
import ppo
from walk import WalkEnv, DT
from cross import CrossEnv, Traffic, SPAN, LANE

CROWD = 32          # Hamadas per street; they all face the same traffic


class Tape:
    """Records every physics frame for some Hamadas until it has enough, then saves."""
    def __init__(self, out): self.out, self.on = out, False; os.makedirs(out + "/tape", exist_ok=True)
    def start(self, name, env, who, seconds, **meta):
        self.name, self.env, self.who, self.left, self.meta = name, env, who, int(seconds / DT), meta; self.q, self.v, self.c, self.h, self.d = [], [], [], [], []; self.on = True
    def frame(self):
        if not self.on: return
        e = self.env; b = e.b; w = self.who; self.q.append(b.q[w].astype(np.float32)); self.v.append(b.v[w].astype(np.float32))
        if hasattr(e, "tr"):
            gs = np.unique(e.g[w]); self.c.append(np.stack([e.tr.x[gs], e.tr.y[gs]], -1).astype(np.float32)); p = b.q[w, :2]; m = e.tr.hit(p[:, 0], p[:, 1], e.g[w]); self.h.append(np.where(m.any(1), m.argmax(1), -1).astype(np.int8))
        self.left -= 1
    def ends(self, code):                                  # after every decision: who finished, and how
        if self.on: self.d.append((len(self.q), code[self.who].astype(np.int8)))
        if self.on and self.left <= 0: self.save()
    def save(self):
        e = self.env; x = dict(q=np.array(self.q), v=np.array(self.v), at=np.array([a for a, _ in self.d]), end=np.array([c for _, c in self.d])); self.on = False
        if self.c: gs = np.unique(e.g[self.who]); x.update(cars=np.array(self.c), hits=np.array(self.h), kind=e.tr.kind[gs], active=e.tr.on[gs], dir=np.sign(e.tr.v[gs]), W=e.tr.W[gs], group=e.g[self.who] - gs[0])
        self.meta['tries_end'] = getattr(e, 'tries', 0)
        np.savez_compressed(f"{self.out}/tape/{self.name}.npz", meta=json.dumps(self.meta), **x); print("TAPE", self.name, x["q"].shape, self.meta, flush=True)


class LiveWalk(WalkEnv):
    def step(self, a):
        o, r, done, tr = super().step(a); self.tries = getattr(self, "tries", 0) + int(done.sum()); self.tape.ends(done.astype(int)); return o, r, done, tr


class LiveCross(CrossEnv):
    """Many streets, one brain. When a Hamada finishes he goes back to the pavement; the traffic never stops for him."""
    def __init__(self, streets, rule, walker, seed=0):
        n = streets * CROWD; super().__init__(n, rule, walker, seed=seed); self.streets = streets; self.g = np.repeat(np.arange(streets), CROWD); self.tr = Traffic(streets, self.rng); self.tries = 0; self.recent = []
        self.open_streets(np.arange(streets)); self.age = self.rng.uniform(0, 50, streets); self.code = np.zeros(n, int)
    def open_streets(self, s):
        lanes = np.where(s < 2, 5, self.rng.integers(1, 6, len(s))); self.tr.reset(s, lanes)        # streets 0 and 1 are on camera: always five lanes
    def _reset(self, idx):
        k = len(idx)
        if not k: return
        self.p[idx] = np.column_stack([self.rng.uniform(-1.7, -.5, k), self.rng.uniform(-4.5, 4.5, k)]); self.yaw[idx] = self.rng.uniform(-.4, .4, k); self.vel[idx] = 0; self.t[idx] = 0; self.cmd[idx] = 0
        if hasattr(self, "b"): self.b.reset(idx, self.yaw[idx]); self.b.S[idx, 1:3] = self.p[idx]
    def step(self, a):
        W = self.tr.W[self.g]; self.stats_n = len(self.stats); o, r, done, tr = super().step(a); new = self.stats[self.stats_n:]
        code = np.zeros(self.n, int); d = np.flatnonzero(done)
        for i, s in zip(d, new): code[i] = 1 if s[0] else 2 if s[1] else 3 if s[3] else 4 if s[4] else 5       # hit, crossed, fell, wandered off, ran out of time
        self.tries += len(d); cam = d[self.g[d] < 2]; self.recent += [code[i] for i in cam]; self.tape.ends(code)
        self.age += .2; old = np.flatnonzero(self.age > 70)
        if len(old) and not self.tape.on:                     # change the traffic now and then, so he learns traffic and not one street
            self.age[old] = 0; self.open_streets(old); idx = np.flatnonzero(np.isin(self.g, old)); tid = np.setdiff1d(idx, d); self._reset(idx); done = done.copy(); done[idx] = True; o = self.obs()
        return o, r, done, tr


if __name__ == "__main__":
    mode, out = sys.argv[1:3]; torch.set_num_threads(4); torch.manual_seed(1); tape = Tape(out)
    if mode == "walk":
        env = LiveWalk(1024); env.tape = tape; env.b.tap = tape.frame; plan = {1: 6, 42: 6, 130: 6, 230: 7, 330: 8, 600: 9}
        def hook(it, net):
            if it in plan and not tape.on: tape.start(f"it{it:04d}", env, np.arange(60), plan[it], it=it, tries=getattr(env, "tries", 0), practice_hours=round((it - 1) * 24 * 1024 * DT / 3600, 1))
        ppo.train(env, out, 100000, max_minutes=float(sys.argv[3]), hook=hook)
    else:
        rule, batches, walker = sys.argv[3], int(sys.argv[4]), sys.argv[5]; env = LiveCross(24, rule, walker, seed=int(sys.argv[6]) if len(sys.argv) > 6 else 0); env.tape = tape; env.frames = lambda e: tape.frame()
        cam = np.arange(2 * CROWD); everyone = np.arange(env.n); short = batches < 100; plan = [1, 6, 12, 18, 24, 30, 36, 42, 48, 54] if short else [1, 6, 12, 20, 30, 45, 65, 90, 120, 160, 200, 240, 280, 320]; lens = 16
        def hook(it, net):
            if tape.on: return
            if it in plan:
                r = env.recent[-300:]; env.recent = env.recent[-300:]; tape.start(f"it{it:04d}", env, cam, lens, it=it, tries=env.tries, last300={k: r.count(c) for k, c in (("hit", 1), ("crossed", 2), ("fell", 3), ("wandered", 4), ("timeout", 5))})
            elif it - 5 in plan and (it - 5) in (1, 30, 120, 240) and not short: tape.start(f"yard{it - 5:04d}", env, everyone, 5, it=it, tries=env.tries)
        ppo.train(env, out, batches, horizon=24, gamma=.985, ent=.004, init_std=.9, log_every=5, hook=hook)
