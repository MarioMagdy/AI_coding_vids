"""Lesson 1: walking. Follow a speed and a heading without falling over."""
import sys, numpy as np, mujoco, torch
from mujoco import rollout
import hamada, ppo

FULL = mujoco.mjtState.mjSTATE_FULLPHYSICS
SUB, DT = 4, 0.02
GAIT_HZ = 1.9


def yaw_of(q): return np.arctan2(2 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]), 1 - 2 * (q[:, 2] ** 2 + q[:, 3] ** 2))


def world_to_body(q, v):
    w, u = q[:, :1], -q[:, 1:]
    t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)


def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi


class Body:
    """N Hamadas in parallel. Turns motor targets into physics, and physics into what he feels."""
    def __init__(self, n, threads=4, seed=0):
        self.m = hamada.model(); self.n = n; self.rng = np.random.default_rng(seed)
        self.datas = [mujoco.MjData(self.m) for _ in range(threads)]; self.ro = rollout.Rollout(nthread=threads)
        ns = mujoco.mj_stateSize(self.m, FULL); assert ns == 1 + self.m.nq + self.m.nv
        d = self.datas[0]; mujoco.mj_resetData(self.m, d); d.qpos[2] = hamada.STAND_Z - 0.01
        s = np.zeros(ns); mujoco.mj_getState(self.m, d, s, FULL); self.s0 = s
        self.S = np.tile(s, (n, 1)); self.phase = self.rng.uniform(0, 1, n); self.last = np.zeros((n, 6))
        self.nq = self.m.nq; self.tap = None
    q = property(lambda s: s.S[:, 1:1 + s.nq]); v = property(lambda s: s.S[:, 1 + s.nq:])

    def reset(self, idx, yaw):
        k = len(idx); self.S[idx] = self.s0
        self.S[idx, 1 + 3] = np.cos(yaw / 2); self.S[idx, 1 + 6] = np.sin(yaw / 2)
        self.S[idx, 1 + 7:1 + 13] += self.rng.uniform(-.1, .1, (k, 6))
        self.last[idx] = 0; self.phase[idx] = self.rng.uniform(0, 1, k)

    def feel(self, speed, dhead):
        q, v = self.q, self.v; quat = q[:, 3:7]
        up = world_to_body(quat, np.tile([0, 0, 1.], (self.n, 1)))
        yaw = yaw_of(quat); c, s = np.cos(yaw), np.sin(yaw)
        vf, vl = c * v[:, 0] + s * v[:, 1], -s * v[:, 0] + c * v[:, 1]
        mov = (np.abs(speed) > 0.05) | (np.abs(dhead) > 0.35)
        ph = 2 * np.pi * self.phase
        o = np.column_stack([up, v[:, 3:6] * 0.3, vf, vl, v[:, 2], q[:, 2] - hamada.STAND_Z, q[:, 7:13], v[:, 6:12] * 0.1, self.last,
                             speed, np.sin(dhead), np.cos(dhead), mov * np.sin(ph), mov * np.cos(ph), mov])
        return o, dict(up=up[:, 2], yaw=yaw, vf=vf, vl=vl, mov=mov)

    def step(self, a):
        a = np.clip(a, -3, 3); u = a * np.array([.2, .45, .35] * 2)
        st, _ = self.ro.rollout(self.m, self.datas, self.S, np.repeat(u[:, None], SUB, 1))
        self.S = st[:, -1].copy(); self.phase = (self.phase + DT * GAIT_HZ) % 1; self.prev, self.last = self.last, a
        if self.tap: self.tap()


NOBS = 34


class WalkEnv:
    nobs, nact = NOBS, 6
    def __init__(self, n=1024, threads=4, seed=0):
        self.b = Body(n, threads, seed); self.n = n; self.rng = self.b.rng
        self.t = np.zeros(n); self.speed = np.zeros(n); self.head = np.zeros(n); self.next = np.zeros(n); self.stats = []

    def command(self, idx):
        k = len(idx); r = self.rng
        self.speed[idx] = np.where(r.random(k) < .15, 0, np.where(r.random(k) < .15, r.uniform(-.5, 0, k), r.uniform(.2, 1.5, k)))
        self.head[idx] = wrap(self.head[idx] + np.where(r.random(k) < .5, r.uniform(-.4, .4, k), r.uniform(-np.pi, np.pi, k)))
        self.next[idx] = self.t[idx] + r.uniform(2, 5, k)

    def _reset(self, idx):
        if len(idx):
            yaw = self.rng.uniform(-np.pi, np.pi, len(idx)); self.b.reset(idx, yaw); self.head[idx] = yaw; self.t[idx] = 0; self.command(idx)

    def obs(self):
        dh = wrap(self.head - yaw_of(self.b.q[:, 3:7])); o, self.f = self.b.feel(self.speed, dh); self.dh = dh; return o

    def reset(self): self._reset(np.arange(self.n)); self.t = self.rng.uniform(0, 10, self.n); self.next = self.t + 3; return self.obs()

    def step(self, a):
        b = self.b
        kick = self.rng.random(self.n) < 0.004
        b.v[kick, :2] += self.rng.uniform(-.5, .5, (kick.sum(), 2))
        b.step(a); self.t += DT; o = self.obs(); f = self.f; q, v = b.q, b.v
        # feet: lift the one whose turn it is (from joint angles; hip pitch and roll shorten the leg)
        s = np.sin(2 * np.pi * b.phase); lift_l, lift_r = np.clip(s, 0, 1), np.clip(-s, 0, 1)
        rl, rr = q[:, 7], q[:, 10]; pl, pr = q[:, 8], q[:, 11]
        swing = np.where(f["mov"], (pr - pl) * np.cos(2 * np.pi * b.phase) * np.sign(self.speed + 1e-6) , 0)
        r = (1.6 * np.exp(-(f["vf"] - self.speed) ** 2 / .12) + .4 * np.exp(-f["vl"] ** 2 / .1) + .7 * np.exp(-self.dh ** 2 / .25)
             + .5 * f["up"] + .25 * np.clip(swing, -.6, .6) - .02 * ((a - b.prev) ** 2).sum(1) - .003 * (a ** 2).sum(1)
             - .02 * (v[:, 3:5] ** 2).sum(1) - .3 * v[:, 2] ** 2 - .15 * (rl ** 2 + rr ** 2))
        r = r * DT * 3
        fell = (f["up"] < .5) | (q[:, 2] < .33) | ~np.isfinite(q).all(1); r = np.where(fell, -1.0, r)
        late = self.t > 20; done = fell | late
        self.stats.append((np.abs(f["vf"] - self.speed).mean(), np.abs(self.dh).mean(), fell.mean() / DT, f["up"].mean()))
        tr = np.flatnonzero(late & ~fell); trunc = (tr, o[tr].copy()) if len(tr) else None
        need = np.flatnonzero((self.t > self.next) & ~done); self.command(need) if len(need) else None
        self._reset(np.flatnonzero(done)); return self.obs(), r, done, trunc

    def report(self):
        a = np.mean(self.stats, 0); self.stats = []
        return dict(speed_err=round(a[0], 3), head_err=round(a[1], 3), falls_per_s=round(a[2], 3), up=round(a[3], 3))


if __name__ == "__main__":
    torch.set_num_threads(4); torch.manual_seed(1)
    out, minutes = sys.argv[1], float(sys.argv[2])
    ppo.train(WalkEnv(1024), out, 100000, save_at={5, 20, 40, 60, 80, 100, 150, 200, 300, 400, 600, 800, 1000, 1500, 2000, 3000}, max_minutes=minutes)
