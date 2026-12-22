"""Small PPO trainer (the same family of algorithm Code Bullet used for Thomas)."""
import time, json, os
import numpy as np, torch, torch.nn as nn


class Net(nn.Module):
    def __init__(self, nobs, nact, hidden=(128, 128), init_std=0.8):
        super().__init__()
        def mlp(out, gain):
            layers, n = [], nobs
            for h in hidden:
                l = nn.Linear(n, h); nn.init.orthogonal_(l.weight, 2 ** 0.5); nn.init.zeros_(l.bias)
                layers += [l, nn.ELU()]; n = h
            l = nn.Linear(n, out); nn.init.orthogonal_(l.weight, gain); nn.init.zeros_(l.bias)
            return nn.Sequential(*layers, l)
        self.pi, self.v = mlp(nact, 0.01), mlp(1, 1.0)
        self.logstd = nn.Parameter(torch.full((nact,), float(np.log(init_std))))
        self.register_buffer("mean", torch.zeros(nobs)); self.register_buffer("var", torch.ones(nobs))
        self.register_buffer("count", torch.tensor(1e-4))

    def update_stats(self, x):
        m, v, n = x.mean(0), x.var(0, unbiased=False), x.shape[0]
        d, tot = m - self.mean, self.count + n
        self.var = (self.var * self.count + v * n + d ** 2 * self.count * n / tot) / tot
        self.mean = self.mean + d * n / tot; self.count = tot

    def norm(self, x): return ((x - self.mean) / (self.var.sqrt() + 1e-2)).clamp(-8, 8)

    @torch.no_grad()
    def act(self, obs, noise=1.0):
        x = self.norm(torch.as_tensor(obs, dtype=torch.float32))
        mu = self.pi(x); return (mu + noise * self.logstd.exp() * torch.randn_like(mu)).numpy()


def logp(mu, logstd, a):
    return (-0.5 * ((a - mu) / logstd.exp()) ** 2 - logstd - 0.9189385).sum(-1)


def train(env, out, iters, horizon=24, gamma=0.99, lam=0.95, lr=1e-3, epochs=4, minis=4, ent=0.003,
          target_kl=0.012, save_at=(), init=None, init_std=0.8, log_every=20, max_minutes=1e9, hook=None, keep=5):
    os.makedirs(out, exist_ok=True)
    N = env.n; net = Net(env.nobs, env.nact, init_std=init_std)
    if init: net.load_state_dict(torch.load(init))
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    obs = env.reset(); t0 = time.time(); log = open(f"{out}/log.jsonl", "a")
    torch.save(net.state_dict(), f"{out}/ckpt_00000.pt")
    for it in range(1, iters + 1):
        if hook: hook(it, net)
        O, A, L, R, D, V = [], [], [], [], [], []
        for _ in range(horizon):
            o = torch.as_tensor(obs, dtype=torch.float32)
            with torch.no_grad():
                x = net.norm(o); mu = net.pi(x); a = mu + net.logstd.exp() * torch.randn_like(mu)
                O.append(o); A.append(a); L.append(logp(mu, net.logstd, a)); V.append(net.v(x)[:, 0])
            obs, r, done, trunc_obs = env.step(a.numpy())
            r = torch.as_tensor(r, dtype=torch.float32)
            if trunc_obs is not None:  # time limit is not a failure: bootstrap the value
                idx, to = trunc_obs
                with torch.no_grad():
                    r[idx] += gamma * net.v(net.norm(torch.as_tensor(to, dtype=torch.float32)))[:, 0]
            R.append(r); D.append(torch.as_tensor(done, dtype=torch.float32))
        with torch.no_grad(): last = net.v(net.norm(torch.as_tensor(obs, dtype=torch.float32)))[:, 0]
        adv, g = [None] * horizon, 0
        for t in reversed(range(horizon)):
            nv = last if t == horizon - 1 else V[t + 1]
            delta = R[t] + gamma * nv * (1 - D[t]) - V[t]
            g = delta + gamma * lam * (1 - D[t]) * g; adv[t] = g
        O, A, L, V, adv = map(torch.cat, (O, A, L, V, adv)); ret = adv + V
        adv = (adv - adv.mean()) / (adv.std() + 1e-8); x = net.norm(O)
        B = O.shape[0]; kls = []
        for _ in range(epochs):
            for idx in torch.randperm(B).chunk(minis):
                mu = net.pi(x[idx]); lp = logp(mu, net.logstd, A[idx]); ratio = (lp - L[idx]).exp()
                pg = -torch.min(ratio * adv[idx], ratio.clamp(0.8, 1.2) * adv[idx]).mean()
                vl = (net.v(x[idx])[:, 0] - ret[idx]).pow(2).mean()
                loss = pg + 0.5 * vl - ent * net.logstd.sum()
                opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
                with torch.no_grad(): kls.append(((ratio - 1) - (lp - L[idx])).mean().item())
                net.logstd.data.clamp_(-2.5, 0.3)
        kl = float(np.mean(kls))
        for gr in opt.param_groups:
            gr["lr"] = float(np.clip(gr["lr"] * (0.7 if kl > target_kl * 1.5 else 1.3 if kl < target_kl / 1.5 else 1), 5e-5, 2e-3))
        net.update_stats(O)
        if it in save_at or it == iters or it % 25 == 0: torch.save(net.state_dict(), f"{out}/ckpt_{it:05d}.pt")
        if it % log_every == 0 or it == iters:
            row = dict(it=it, steps=it * B, min=round((time.time() - t0) / 60, 2), kl=round(kl, 4),
                       std=round(net.logstd.exp().mean().item(), 3), **env.report())
            log.write(json.dumps(row) + "\n"); log.flush(); print(json.dumps(row), flush=True)
        if (time.time() - t0) / 60 > max_minutes:
            torch.save(net.state_dict(), f"{out}/ckpt_{it:05d}.pt"); print("time limit", it, flush=True); break
    torch.save(net.state_dict(), f"{out}/last.pt"); print("DONE", flush=True)
    return net
