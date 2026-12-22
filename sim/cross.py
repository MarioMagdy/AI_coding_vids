"""Lesson 2: crossing a street in Cairo.

x runs across the road, y runs along it. Near pavement: x < 0. Far pavement: x > W.
A frozen "walking brain" moves the legs; the "crossing brain" trained here only decides
how fast to go and which way to face, five times a second.
"""
import sys, json, numpy as np, torch
import ppo
from walk import Body, NOBS, wrap, yaw_of, DT

LANE = 2.6
CAR, TAXI, MICROBUS, TUKTUK, BUS, MOTO = range(6)
HALF = np.array([[.85, 2.05], [.85, 2.1], [.95, 2.4], [.62, 1.3], [1.2, 4.6], [.35, 1.0]])  # half width, half length
R_BODY = 0.24
STRIPS = np.array([-1.6, -.5, .6, 1.7, 2.8, 4.2, 6.0])
SEC = 10                      # control steps per decision
SPAN = 34.0                   # traffic lives in y = -SPAN..SPAN


class Traffic:
    """Every lane has its own speed. Drivers drift. One microbus stops wherever it likes. One tuk-tuk goes the wrong way."""
    PER = 5
    def __init__(self, n, rng, shared=False):
        self.n, self.rng, self.shared = n, rng, shared; k = 5 * self.PER
        self.y = np.zeros((n, k)); self.x0 = np.zeros((n, k)); self.v = np.zeros((n, k)); self.kind = np.zeros((n, k), int)
        self.amp = np.zeros((n, k)); self.w = np.zeros((n, k)); self.ph = np.zeros((n, k)); self.on = np.zeros((n, k), bool)
        self.W = np.zeros(n); self.lanes = np.zeros(n, int); self.t = np.zeros(n); self.stop_t = np.zeros(n); self.busy = np.zeros(n)

    def reset(self, idx, lanes):
        k = len(idx); r = self.rng; P = self.PER
        if self.shared: k_, idx_, idx, k = k, idx, idx[:1], 1; lanes = lanes[:1]
        self.lanes[idx] = lanes; self.W[idx] = lanes * LANE; self.t[idx] = 0; self.stop_t[idx] = r.uniform(1, 6, k)
        for L in range(5):
            s = slice(L * P, L * P + P); gap = r.uniform(11, 27, (k, P)); y = -SPAN + np.cumsum(gap, 1) - gap[:, :1] * r.random((k, 1))
            sp = r.uniform(3.5, 7.5, (k, 1)); d = np.ones((k, 1))
            kind = r.choice([CAR, TAXI, CAR, TAXI, MOTO, BUS], (k, P), p=[.3, .25, .15, .1, .15, .05])
            on = (L < np.asarray(lanes)[:, None]) & (y < SPAN - 6)      # leave room so nobody overlaps when the lane wraps round
            if L == 0:   # the microbus owns the first lane
                multi = np.asarray(lanes) > 1; kind[multi, 0] = MICROBUS; on[multi, 1:] = False; sp[multi] = r.uniform(4.5, 7, (multi.sum(), 1))
                y[multi, 0] = r.uniform(-SPAN, -5, multi.sum())
            if L == 3:   # the tuk-tuk goes against everyone
                wrong = r.random(k) < .6; kind[wrong] = TUKTUK; d[wrong] = -1; sp[wrong] = r.uniform(3, 5, (wrong.sum(), 1)); on[wrong, 2:] = False
            self.y[idx, s] = y; self.v[idx, s] = sp * d; self.kind[idx, s] = kind; self.on[idx, s] = on
            self.x0[idx, s] = (L + .5) * LANE; self.amp[idx, s] = r.uniform(.05, .45, (k, P)); self.w[idx, s] = r.uniform(.4, 1.1, (k, P)); self.ph[idx, s] = r.uniform(0, 6.28, (k, P))
        if self.shared:
            for a in (self.y, self.v, self.kind, self.on, self.x0, self.amp, self.w, self.ph, self.lanes, self.W, self.t, self.stop_t): a[idx_] = a[idx]

    def step(self, dt):
        self.t += dt; v = self.speed(); self.y += v * dt
        span = 2 * SPAN + 6; self.y = np.where(self.y > SPAN + 3, self.y - span, np.where(self.y < -SPAN - 3, self.y + span, self.y))

    def speed(self):
        v = self.v.copy(); mb = self.kind[:, 0] == MICROBUS      # the microbus: 2.2 s of standing still, every 7 s, no warning
        v[mb, 0] *= np.where(((self.t[mb] - self.stop_t[mb]) % 7) < 2.2, 0, 1); return v

    @property
    def x(self): return self.x0 + self.amp * np.sin(self.w * self.t[:, None] + self.ph)

    def hit(self, px, py, g=slice(None)):
        h = HALF[self.kind][g]; return self.on[g] & (np.abs(self.x[g] - px[:, None]) < h[..., 0] + R_BODY * .8) & (np.abs(self.y[g] - py[:, None]) < h[..., 1] + R_BODY * .8)

    def look(self, px, py, g=slice(None)):
        """For seven strips around him: how soon does something arrive, how fast, and is it there now?"""
        h = HALF[self.kind][g]; dy = self.y[g] - py[:, None]; v = self.speed()[g]; x = self.x[g]; on = self.on[g]; out = []
        toward = np.sign(-dy) * v; dist = np.maximum(np.abs(dy) - h[..., 1] - R_BODY, 0)
        for s in STRIPS:
            inn = on & (np.abs(x - (px[:, None] + s)) < h[..., 0] + .55)
            block = inn & (dist <= .15); coming = inn & (toward > 0)
            tta = np.where(coming, dist / np.maximum(toward, .3), 6.); near = np.where(inn & (np.abs(v) < .1), dist, 6.)
            out += [np.minimum(tta.min(1), 6) / 3, block.any(1) * 1., np.minimum(near.min(1), 6) / 3]
        return np.column_stack(out)


RULES = {
    # each rule set is one honest attempt at "please cross the road"
    "fear":     dict(progress=.25, both_ways=True, hit=-12, goal=5),
    "oneway":   dict(progress=.6, both_ways=False, hit=-4, goal=5),
    "nopave":   dict(progress=.0, both_ways=True, hit=-4, goal=5, pavement=-.15),
    "rush":     dict(progress=.3, both_ways=True, hit=-.5, goal=5, time=-.25),
    "careful":  dict(progress=.35, both_ways=True, hit=-10, goal=12, time=-.01),
    "final":    dict(progress=.35, both_ways=True, hit=-5, goal=10, time=-.02),
}


class CrossEnv:
    nact = 2; nobs = 3 * len(STRIPS) + 10
    def __init__(self, n, rule, walker=None, lanes=(1, 5), threads=4, seed=0, shared=False, limit=30.0):
        self.n = n; self.rng = np.random.default_rng(seed); self.rule = RULES[rule]; self.lanes = lanes; self.limit = limit
        self.tr = Traffic(n, self.rng, shared); self.fast = walker is None; self.shared = shared
        if not self.fast:
            self.b = Body(n, threads, seed); self.w = ppo.Net(NOBS, 6); self.w.load_state_dict(torch.load(walker))
        self.p = np.zeros((n, 2)); self.yaw = np.zeros(n); self.vel = np.zeros(n); self.t = np.zeros(n); self.cmd = np.zeros((n, 2)); self.stats = []; self.frames = None; self.g = np.arange(n)

    def _reset(self, idx):
        k = len(idx)
        if not k: return
        self.tr.reset(idx, self.rng.integers(self.lanes[0], self.lanes[1] + 1, k))
        self.p[idx, 0] = self.rng.uniform(-1.6, -.5, k); self.p[idx, 1] = self.rng.uniform(-3, 3, k) if not self.shared else np.linspace(-4, 4, k)
        self.yaw[idx] = self.rng.uniform(-.3, .3, k); self.vel[idx] = 0; self.t[idx] = 0; self.cmd[idx] = 0
        if not self.fast:
            self.b.reset(idx, self.yaw[idx]); self.b.S[idx, 1] = self.p[idx, 0]; self.b.S[idx, 2] = self.p[idx, 1]

    def reset(self): self._reset(np.arange(self.n)); return self.obs()

    def obs(self):
        px, py = self.p.T; W = self.tr.W[self.g]
        return np.column_stack([self.tr.look(px, py, self.g), px / 5, (W - px) / 5, px < 0, px > W, py / 5, np.sin(self.yaw), np.cos(self.yaw), self.vel, self.cmd])

    def move(self, a):
        """One decision (0.2 s). Returns who got hit and who fell over."""
        sp = np.clip(.5 + .8 * a[:, 0], -.5, 1.4); hd = np.clip(a[:, 1], -1.6, 1.6)
        self.cmd = self.cmd + .4 * (np.column_stack([sp, hd]) - self.cmd)   # legs cannot follow a brain that changes its mind five times a second
        sp, hd = self.cmd.T; sp = np.where(np.abs(sp) < .1, 0, sp); hit = np.zeros(self.n, bool); fell = np.zeros(self.n, bool)
        if self.fast:
            for _ in range(4):
                self.yaw += np.clip(wrap(hd - self.yaw), -.09, .09); self.vel += (sp - self.vel) * .12
                self.p += .05 * self.vel[:, None] * np.column_stack([np.cos(self.yaw), np.sin(self.yaw)])
                self.tr.step(.05); hit |= self.tr.hit(*self.p.T, self.g).any(1)
        else:
            for _ in range(SEC):
                dh = wrap(hd - yaw_of(self.b.q[:, 3:7])); o, f = self.b.feel(sp, dh); self.b.step(self.w.act(o, 0)); self.tr.step(DT)
                self.p = self.b.q[:, :2].copy(); hit |= self.tr.hit(*self.p.T, self.g).any(1); fell |= (self.b.q[:, 2] < .33)
                if self.frames is not None: self.frames(self)
            self.yaw = yaw_of(self.b.q[:, 3:7]); self.vel = f["vf"]
        return hit, fell

    def step(self, a):
        x0 = np.clip(self.p[:, 0], -3, self.tr.W[self.g] + .4); hit, fell = self.move(a); self.t += .2
        px = np.clip(self.p[:, 0], -3, self.tr.W[self.g] + .4); dx = px - x0; R = self.rule; goal = self.p[:, 0] > self.tr.W[self.g] + .35
        r = R["progress"] * (dx if R["both_ways"] else np.maximum(dx, 0)) + R.get("time", 0) + R.get("pavement", 0) * (self.p[:, 0] < 0)
        r = r + R["hit"] * hit + R["goal"] * goal - 1.0 * (fell & ~hit); lost = (np.abs(self.p[:, 1]) > 14) | (self.p[:, 0] < -4); r = r - 1.0 * lost
        late = self.t >= self.limit; done = hit | goal | fell | lost | late; tr_ = np.flatnonzero(late & ~(hit | goal | fell | lost)); o = self.obs()
        for i in np.flatnonzero(done): self.stats.append((hit[i], goal[i], late[i], fell[i], lost[i], self.p[i, 0] < 0))
        trunc = (tr_, o[tr_].copy()) if len(tr_) else None; self._reset(np.flatnonzero(done)); return self.obs(), r, done, trunc

    def report(self):
        if not self.stats: return {}
        a = np.mean(np.array(self.stats, float), 0); n = len(self.stats); self.stats = []
        return dict(n=n, **{k: round(float(v), 3) for k, v in zip(("hit", "crossed", "timeout", "fell", "wandered", "end_on_pavement"), a)})


if __name__ == "__main__":
    # python cross.py <out> <rule> <minutes> [walker.pt] [init.pt]
    out, rule, minutes = sys.argv[1], sys.argv[2], float(sys.argv[3]); walker = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
    init = sys.argv[5] if len(sys.argv) > 5 else None; torch.set_num_threads(1 if walker is None else 4); torch.manual_seed(3)
    ppo.train(CrossEnv(1024, rule, walker), out, 100000, horizon=32 if walker is None else 16, gamma=.985, ent=.004, init=init, init_std=.9, log_every=10,
              save_at={5, 10, 20, 40, 70, 100, 150, 200, 300, 400, 600, 800, 1000}, max_minutes=minutes, lr=1e-3 if init is None else 5e-4)
