"""Play a trained brain in full physics and save what happened, for the renderer.

Nothing here is animated by hand. When a car hits him his motors switch off and he flies
with the car's speed plus an exaggerated lift, and his flip-flops come loose.
"""
import sys, json, argparse, numpy as np, mujoco, torch
import hamada, ppo
from cross import CrossEnv, SPAN
from walk import NOBS

BODIES = ["torso", "thigh_l", "foot_l", "thigh_r", "foot_r", "arm_l", "fore_l", "arm_r", "fore_r"]
FLOPS = "".join(f'<body name="flop{i}" pos="0 0 {-5-i}"><freejoint/><geom type="box" size="0.135 0.07 0.018" mass="0.12" contype="1" conaffinity="1" friction="0.8 0.02 0.01" solref="0.02 0.5"/></body>' for i in range(2))


def ragdoll_model():
    x = hamada.xml(FLOPS).replace('kp="45"', 'kp="0.5"').replace('kp="25"', 'kp="0.3"')
    m = mujoco.MjModel.from_xml_string(x)
    for g in range(m.ngeom):
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_CAPSULE: m.geom_contype[g] = 0; m.geom_conaffinity[g] = 2
    m.geom_contype[0] |= 2                                     # limbs touch the ground but not each other
    m.geom_solref[:] = [0.02, 0.45]                            # bouncier than real life
    return m


def play(rule_dir, ckpt, walker, n, lanes, seed, seconds, noise, lift, free=None, wnoise=0.0):
    env = CrossEnv(n, "final", walker, lanes=(lanes, lanes), shared=True, seed=seed, limit=1e9)
    net = ppo.Net(env.nobs, env.nact); net.load_state_dict(torch.load(f"{rule_dir}/{ckpt}.pt")); obs = env.reset()
    if free is not None: env.tr.on[:] = False; env.p[:, 0] = -1.2; env.b.S[:, 1] = -1.2
    m = env.b.m; d = mujoco.MjData(m); rm = ragdoll_model(); ids = [m.body(b).id for b in BODIES]; rids = [rm.body(b).id for b in BODIES] + [rm.body(f"flop{i}").id for i in range(2)]
    rng = np.random.default_rng(seed + 5); H = [dict(f=[], fl=[], hit=None, goal=None, by=None) for _ in range(n)]; cars = []; dead = {}; tick = [0]

    def frame(e):
        t = tick[0]; cars.append(np.stack([e.tr.x[0], e.tr.y[0]], 1)); hits = e.tr.hit(*e.p.T) if t else None; v = e.tr.speed()[0]
        for i in range(n):
            h = H[i]
            if h["hit"] is None:
                d.qpos[:] = e.b.q[i]; mujoco.mj_kinematics(m, d); h["f"].append(np.concatenate([d.xpos[ids], d.xquat[ids]], 1))
                if hits is not None and h["goal"] is None and hits[i].any():
                    c = int(np.flatnonzero(hits[i])[0]); h["hit"], h["by"] = t, c; rd = mujoco.MjData(rm); nq, nv = m.nq, m.nv; rd.qpos[:nq] = e.b.q[i]; rd.qvel[:nv] = e.b.v[i]
                    side = np.sign(e.p[i, 0] - e.tr.x[0, c]) or 1; s = abs(v[c]) + 1.5
                    rd.qvel[0:3] = [side * rng.uniform(.4, 1.8), v[c] * rng.uniform(.9, 1.25), lift * rng.uniform(.75, 1.2) * (.45 + s / 10)]; rd.qvel[3:6] = rng.uniform(-9, 9, 3); rd.qvel[6:nv] += rng.uniform(-6, 6, nv - 6)
                    for k in range(2):
                        q0 = nq + 7 * k; rd.qpos[q0:q0 + 3] = d.xpos[ids[2 + 2 * k]] + [0, 0, .02]; rd.qpos[q0 + 3:q0 + 7] = d.xquat[ids[2 + 2 * k]]; w0 = nv + 6 * k
                        rd.qvel[w0:w0 + 3] = [rng.uniform(-2, 2), v[c] * rng.uniform(.3, .9), lift * rng.uniform(.9, 1.5)]; rd.qvel[w0 + 3:w0 + 6] = rng.uniform(-14, 14, 3)
                    dead[i] = rd
            else:
                rd = dead[i]
                for _ in range(4): mujoco.mj_step(rm, rd)
                mujoco.mj_kinematics(rm, rd); P = np.concatenate([rd.xpos[rids], rd.xquat[rids]], 1); h["f"].append(P[:9]); h["fl"].append(P[9:])
            if h["goal"] is None and h["hit"] is None and e.p[i, 0] > e.tr.W[i] + .35: h["goal"] = t
        tick[0] += 1
    env.frames = frame; act = env.w.act; env.w.act = lambda o, _: act(o, wnoise)
    for _ in range(int(seconds * 5)):
        with torch.no_grad(): a = net.act(obs, noise)
        done = np.array([h["hit"] is not None or h["goal"] is not None for h in H]); a[done] = [-.625, 0]
        if free is not None: a[:] = [(free - .5) / .8, 0]
        env.move(a); obs = env.obs()
        if done.all() and tick[0] > 50 * 6 and all((h["hit"] or h["goal"]) + 200 < tick[0] for h in H): break
    return env, H, np.array(cars)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); A = ap.add_argument
    A("dir"); A("ckpt"); A("walker"); A("--n", type=int, default=1); A("--lanes", type=int, default=5); A("--seed", type=int, default=0); A("--seeds", type=int, default=1)
    A("--seconds", type=float, default=30); A("--noise", type=float, default=.35); A("--lift", type=float, default=4.2); A("--save"); A("--free", type=float); A("--wnoise", type=float, default=0.0); z = ap.parse_args(); torch.set_num_threads(2)
    for seed in range(z.seed, z.seed + z.seeds):
        env, H, cars = play(z.dir, z.ckpt, z.walker, z.n, z.lanes, seed, z.seconds, z.noise, z.lift, z.free, z.wnoise)
        for i, h in enumerate(H[:6]):
            x = np.array([f[0, 0] for f in h["f"]]); print(f"seed {seed} #{i} hit={h['hit'] and h['hit']/50} by={h['by'] is not None and int(env.tr.kind[0,h['by']])} goal={h['goal'] and h['goal']/50} xmax={x.max():.1f} xend={x[-1]:.1f}")
        if z.n > 6: print(f"seed {seed}: {sum(h['hit'] is not None for h in H)} hit, {sum(h['goal'] is not None for h in H)} crossed of {z.n}")
    if z.save:
        r = lambda a: np.round(np.asarray(a, float).reshape(len(a), -1), 3).tolist(); on = np.flatnonzero(env.tr.on[0])
        json.dump(dict(fps=50, W=float(env.tr.W[0]), lanes=z.lanes, bodies=BODIES, cars=dict(kind=env.tr.kind[0, on].tolist(), dir=np.sign(env.tr.v[0, on]).tolist(), id=on.tolist(), xy=r(cars[:, on])),
                       ham=[dict(hit=h["hit"], goal=h["goal"], by=None if h["by"] is None else int(np.flatnonzero(on == h["by"])[0]), f=r(h["f"]), fl=r(h["fl"]) if h["fl"] else []) for h in H]), open(z.save, "w"), separators=(",", ":"))
        print("saved", z.save)
