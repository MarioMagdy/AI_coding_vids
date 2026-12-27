"""Gerald, a robot waiter on one wheel, and five meatballs for Margaret at table four. Everything moves in one plane, seen from the side.

python sim.py <rule> <out folder> <minutes> [start.pt]      trains him under one rule: near, ride (5.5 + 5 minutes), bow (4, starting from ride), serve (8, starting from ride: a meatball on Margaret's own plate)
brains/ holds the trained networks the script uses.
"""
import os, sys, numpy as np, mujoco, torch
from mujoco import rollout
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/../../sim"); import ppo
FULL = mujoco.mjtState.mjSTATE_FULLPHYSICS; SUB, DT, NB, TX, BR = 5, .02, 5, 3.0, .037; TIME = 6.0; STOP = TX - .95                                            # where he should stop: the plate then reaches the table
# Careful: MuJoCo reads the joint ranges below as degrees, so Gerald's joints are stiff springs around REST. The brains were trained like that, so leave it; a new body should start with <compiler angle="radian"/>
PLATE = np.array([TX + .12, .78])                                          # where the food belongs: in front of Margaret
DISH = TX + .24                                                            # her plate, where it stands in the film (rule 4)
GAIN = dict(waist=(160, 8, 90, .9), shoulder=(90, 3.5, 60, 2.2), elbow=(70, 2.2, 40, 1.8), wrist=(14, .45, 9, 1.4)); JN = list(GAIN); REST = np.array([.0, -.1, -.55, .65])


def xml(dish=False):
    rim = "".join(f'<geom name="rim{i}" type="box" pos="{DISH + (2 * i - 1) * .125:.3f} 0 .750" size=".006 .13 .014" euler="0 {(2 * i - 1) * 35} 0" contype="1" conaffinity="6"/>' for i in range(2)) if dish else ""             # the edge of her plate, for the last lesson
    balls = "".join(f'<body name="ball{i}" pos="{.62 + (i - 2) * .062:.3f} 0 1.06"><joint name="b{i}x" type="slide" axis="1 0 0"/><joint name="b{i}z" type="slide" axis="0 0 1"/><joint name="b{i}r" type="hinge" axis="0 1 0" damping=".00005"/><geom name="ball{i}" type="sphere" size="{BR}" mass=".06" friction=".9 .01 .002" contype="2" conaffinity="7" solref=".008 .6"/></body>' for i in range(NB))
    act = "".join(f'<position name="{j}" joint="{j}" kp="{k}" kv="{v}" forcerange="-{f} {f}"/>' for j, (k, v, f, _) in GAIN.items())
    return f'''<mujoco><option timestep="{DT / SUB}" integrator="implicitfast" cone="pyramidal" iterations="8" ls_iterations="8"><flag warmstart="enable"/></option><default><geom condim="3"/></default><worldbody>
<geom name="floor" type="plane" size="40 5 .1" friction="1.1 .01 .002" contype="1" conaffinity="6"/>
<geom name="table" type="box" pos="{TX} 0 .72" size=".38 .4 .02" contype="1" conaffinity="6" friction=".8 .01 .002"/>{rim}<geom name="leg" type="cylinder" pos="{TX} 0 .35" size=".04 .35" contype="1" conaffinity="6"/>
<geom name="margaret" type="capsule" fromto="{TX + .72} 0 .42 {TX + .72} 0 .92" size=".16" contype="1" conaffinity="6"/><geom name="face" type="sphere" pos="{TX + .7} 0 1.2" size=".14" contype="1" conaffinity="6"/>
<geom name="wall" type="box" pos="-1.6 0 1.5" size=".1 1 1.5" contype="1" conaffinity="6"/><geom name="wall2" type="box" pos="{TX + 2.6} 0 1.5" size=".1 1 1.5" contype="1" conaffinity="6"/>
<body name="base" pos="0 0 .2"><joint name="x" type="slide" axis="1 0 0"/><joint name="z" type="slide" axis="0 0 1"/><joint name="pitch" type="hinge" axis="0 1 0"/><geom name="pole" type="capsule" fromto="0 0 .02 0 0 .42" size=".04" mass="1.6" contype="4" conaffinity="3"/>
 <body name="wheel"><joint name="wheel" type="hinge" axis="0 1 0" damping=".02"/><geom name="wheel" type="cylinder" quat=".7071 .7071 0 0" size=".2 .05" mass="2.2" contype="4" conaffinity="3" friction="1.3 .01 .002"/></body>
 <body name="torso" pos="0 0 .45"><joint name="waist" type="hinge" axis="0 1 0" range="-1.3 1.3" limited="true"/><geom name="torso" type="capsule" fromto="0 0 .06 0 0 .4" size=".11" mass="2.4" contype="4" conaffinity="3"/><geom name="head" type="sphere" pos="0 0 .68" size=".13" mass=".5" contype="4" conaffinity="3"/>
  <body name="upper" pos="0 0 .4"><joint name="shoulder" type="hinge" axis="0 1 0" range="-3.6 1.4" limited="true" armature=".01"/><geom name="upper" type="capsule" fromto="0 0 0 .33 0 0" size=".035" mass=".4" contype="4" conaffinity="1"/>
   <body name="fore" pos=".33 0 0"><joint name="elbow" type="hinge" axis="0 1 0" range="-2.4 .3" limited="true" armature=".006"/><geom name="fore" type="capsule" fromto="0 0 0 .3 0 0" size=".03" mass=".3" contype="4" conaffinity="1"/>
    <body name="tray" pos=".33 0 .02"><joint name="wrist" type="hinge" axis="0 1 0" range="-1.6 1.8" limited="true" armature=".003"/><geom name="tray" type="box" size=".18 .14 .008" mass=".2" contype="4" conaffinity="3" friction=".9 .01 .002"/><geom type="box" pos=".18 0 .016" size=".006 .14 .016" mass=".01" contype="4" conaffinity="3"/><geom type="box" pos="-.18 0 .016" size=".006 .14 .016" mass=".01" contype="4" conaffinity="3"/></body></body></body></body></body>
{balls}</worldbody><actuator><motor name="drive" joint="wheel" ctrlrange="-14 14"/>{act}</actuator></mujoco>'''


class Waiter:
    """n restaurants side by side. rule: what earns points."""
    nact = 5
    def __init__(s, n, rule, seed=0, threads=4, time=TIME):
        s.m = m = mujoco.MjModel.from_xml_string(xml(rule == "serve")); s.n, s.rule, s.time = n, rule, time; s.rng = np.random.default_rng(seed); s.datas = [mujoco.MjData(m) for _ in range(threads)]; s.ro = rollout.Rollout(nthread=threads); ns = mujoco.mj_stateSize(m, FULL); d = s.datas[0]; J = lambda k: m.joint(k).qposadr[0]
        s.ij = [J(k) for k in JN]; s.ib = np.array([[J(f"b{i}x"), J(f"b{i}z")] for i in range(NB)]); s.b0 = np.array([m.body(f"ball{i}").pos[[0, 2]] for i in range(NB)]); s.iw = J("wheel")
        d.qpos[s.ij] = REST; mujoco.mj_forward(m, d); t = d.body("tray").xpos
        for i in range(NB): d.qpos[s.ib[i]] = [t[0] + (i - 2) * .066 - s.b0[i, 0], t[2] + .008 + BR + .002 - s.b0[i, 1]]
        g = np.zeros(ns); mujoco.mj_getState(m, d, g, FULL); s.s0 = g; s.S = np.tile(g, (n, 1)); s.t = np.zeros(n); s.last = np.zeros((n, 5)); s.nobs = s.reset().shape[1]; s.rep = []
    q = property(lambda s: s.S[:, 1:1 + s.m.nq]); v = property(lambda s: s.S[:, 1 + s.m.nq:1 + s.m.nq + s.m.nv])

    def tray(s):                                                               # place and tilt of the plate, from the joint angles
        q = s.q; a = q[:, 2]; x, z = q[:, 0] + .45 * np.sin(a), .2 + q[:, 1] + .45 * np.cos(a); a = a + q[:, s.ij[0]]; x, z = x + .4 * np.sin(a), z + .4 * np.cos(a); a = a + q[:, s.ij[1]]; x, z = x + .33 * np.cos(a), z - .33 * np.sin(a); a = a + q[:, s.ij[2]]; x, z = x + .33 * np.cos(a) + .02 * np.sin(a), z - .33 * np.sin(a) + .02 * np.cos(a); return x, z, a + q[:, s.ij[3]]
    def balls(s): return s.q[:, s.ib] + s.b0                                    # (n, 5, 2)
    def reset(s, idx=None):
        idx = np.arange(s.n) if idx is None else idx; k = len(idx); s.S[idx] = s.s0; s.S[idx, 1 + 2] += s.rng.uniform(-.02, .02, k); s.last[idx] = 0; s.t[idx] = 0; s.pot = s.potential() if not hasattr(s, "pot") or k == s.n else s.pot; s.pot[idx] = s.potential()[idx]; return s.obs()
    def on_plate(s): x, z, a = s.tray(); b = s.balls(); dx, dz = b[..., 0] - x[:, None], b[..., 1] - z[:, None]; c, n = np.cos(a)[:, None], np.sin(a)[:, None]; u, w = dx * c - dz * n, dx * n + dz * c; return (np.abs(u) < .19) & (w > 0) & (w < .16)
    def served(s): b, v = s.balls(), s.v[:, s.ib]; return (np.abs(b[..., 0] - DISH) < .13) & (b[..., 1] > .76) & (b[..., 1] < .81) & (np.hypot(v[..., 0], v[..., 1]) < .6)          # lying on Margaret's plate
    def potential(s):
        b = s.balls(); far = np.hypot(b[..., 0] - PLATE[0], b[..., 1] - PLATE[1])
        if s.rule == "near": return -far.sum(1)                                 # rule 1: get the meatballs close to Margaret
        on = s.on_plate(); x, z, a = s.tray()
        if s.rule == "serve": got = s.served(); return -1.2 * np.abs(s.q[:, 0] - STOP) - 1.0 * (~on & ~got).sum(1) + 4.0 * got.sum(1) - .6 * (on * np.abs(b[..., 0] - DISH)).sum(1)          # rule 4: a meatball on her plate
        return -1.2 * np.abs(s.q[:, 0] - STOP) - 1.0 * (~on).sum(1)             # riding lessons, and the bow
    def obs(s):
        q, v = s.q, s.v; x, z, a = s.tray(); b = s.balls(); bv = v[:, s.ib]; return np.column_stack([q[:, 0] - TX, q[:, 1], np.sin(q[:, 2]), np.cos(q[:, 2]), v[:, :3] * [.4, .4, .2], v[:, s.iw] * .05, q[:, s.ij], v[:, s.ij] * .1, x - TX, z, np.sin(a), np.cos(a), np.clip(b[..., 0] - x[:, None], -3, 3), np.clip(b[..., 1] - z[:, None], -2, 2), np.clip(bv[..., 0], -8, 8) * .25, np.clip(bv[..., 1], -8, 8) * .25, s.on_plate(), s.last, s.t / s.time])
    def step(s, a):
        a = np.clip(a, -3, 3); u = np.column_stack([a[:, 0] * 6, REST + a[:, 1:] * [GAIN[j][3] / 2 for j in JN]]); st, _ = s.ro.rollout(s.m, s.datas, s.S, np.repeat(u[:, None], SUB, 1)); s.S = st[:, -1].copy(); bad = ~np.isfinite(s.S).all(1) | (np.abs(s.S[:, 1:]) > 1e4).any(1); s.S[bad] = s.s0; s.t += DT
        p = s.potential(); r = np.clip(p - s.pot, -20, 20) - .0006 * (a ** 2).sum(1) - .0004 * ((a - s.last) ** 2).sum(1); r[bad] = 0; s.pot = p; s.last = a; up = np.cos(s.q[:, 2]); r += .002 * (up > .8); done = s.t >= s.time - 1e-6; fell = np.zeros(s.n, bool)
        if s.rule in ("ride", "bow", "serve"):                                         # riding lessons: falling over ends the lesson
            x, z, tilt = s.tray(); lean = s.q[:, 2] + s.q[:, s.ij[0]]; there = np.abs(s.q[:, 0] - STOP) < .35; fell = (up < .55) | (s.q[:, 1] > .5); r += .03 * up + .02 * (s.on_plate() | s.served() if s.rule == "serve" else s.on_plate()).mean(1) - .012 * np.abs(np.sin(tilt)) - .004 * np.abs(s.v[:, 0]) * there - .01 * np.abs(lean) * (s.rule == "ride") - .003 * np.abs(lean) * (s.rule == "serve")
            if s.rule == "bow": r += .12 * there * np.clip(np.sin(np.clip(lean, 0, 1.57)), 0, 1)          # points for politeness
            r[fell] -= 2.0; done = done | fell
        if done.any(): b = s.balls()[done]; far = np.hypot(b[..., 0] - PLATE[0], b[..., 1] - PLATE[1]); s.rep.append([far.mean(), (far < .35).mean(), s.on_plate()[done].mean(), (up[done] > .7).mean(), s.q[done, 0].mean(), s.t[done].mean(), s.served()[done].sum(1).mean(), s.served()[done].any(1).mean()])
        if done.any(): s.reset(np.flatnonzero(done))
        return s.obs(), r * .5, done, None
    def report(s): a = np.mean(s.rep, 0) if s.rep else np.zeros(8); s.rep = []; return dict(zip(("distance", "on_table", "on_plate", "standing", "gerald_x", "seconds", "served", "served_any"), np.round(a, 2).tolist()))


if __name__ == "__main__":
    rule, out, mins = sys.argv[1], sys.argv[2], float(sys.argv[3]); torch.set_num_threads(2); torch.manual_seed(1); env = Waiter(int(os.environ.get("N", 768)), rule, threads=int(os.environ.get("THREADS", 4))); env.t = env.rng.integers(0, 300, env.n) * DT
    ppo.train(env, out, 100000, horizon=32, gamma=.99, save_at={1, 3, 5, 10, 15, 20, 30, 40, 60, 80, 100, 120, 150, 200}, max_minutes=mins, init=sys.argv[4] if len(sys.argv) > 4 else None, init_std=.7, log_every=10)
