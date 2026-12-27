"""Dennis, a man in pyjamas who has to get out of bed. The bed has wheels. Everything moves in one plane, seen from the side: head on the left, feet and the door on the right.

He likes his bed: under every rule he also earns a little for lying in it.

python sim.py <rule> <out folder> <minutes> [start.pt]      trains him under one rule:
  up     a coin for getting up: a high head, and not being in bed
  safe   the same, but effort costs a little and hitting the floor costs a lot
  feet   a coin for each foot on the floor
  door   coins for getting closer to the door, and if anything but his feet touches the floor, the try is over
  mum    after a while his mother appears in the doorway, with a slipper. The door pays the same as under `door`, but from then on every moment in the room costs him
brains/ holds the trained networks the script uses.
"""
import os, sys, numpy as np, mujoco, torch
from mujoco import rollout
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/../../sim"); import ppo
FULL = mujoco.mjtState.mjSTATE_FULLPHYSICS; SUB, DT = 5, .02
BED, TOP, DOOR = 1.05, .50, 3.6                                            # half the length of the bed, the height of its mattress, where the door is
TIME = dict(up=6., safe=6., feet=6., door=12., mum=8.)
#            strength, damping, limit, reach of the motor around its rest position
GAIN = dict(waist=(260, 14, 190, .9), neck=(30, 2, 18, .7), hip=(260, 14, 200, 1.3), knee=(220, 11, 180, 1.3), ankle=(90, 5, 80, .6), shoulder=(50, 4, 60, 2.0), elbow=(25, 2.2, 30, 1.0))
REST = dict(waist=-.0, neck=.1, hip=-.45, knee=.75, ankle=.0, shoulder=-.05, elbow=-.95)
RANGE = dict(waist=(-.5, 1.5), neck=(-.6, .8), hip=(-2.3, .5), knee=(-.02, 2.5), ankle=(-.7, .7), shoulder=(-3.1, 1.0), elbow=(-2.5, .0))
JN = ["waist", "neck", "hip_l", "knee_l", "ankle_l", "hip_r", "knee_r", "ankle_r", "shoulder_l", "elbow_l", "shoulder_r", "elbow_r"]; base = lambda j: j.split("_")[0]
MID = np.array([REST[base(j)] for j in JN]); REACH = np.array([GAIN[base(j)][3] for j in JN])
PARTS = dict(head=.11, chest=.12, pelvis=.12, hand_l=.045, hand_r=.045, elbow_l=.045, elbow_r=.045, knee_l=.06, knee_r=.06, heel_l=.035, heel_r=.035, toe_l=.03, toe_r=.03); PN = list(PARTS); PR = np.array(list(PARTS.values())); FEET = [PN.index(k) for k in ("heel_l", "toe_l", "heel_r", "toe_r")]; REST_OF_HIM = [i for i in range(len(PN)) if i not in FEET]


def xml():
    J = lambda n: f'<joint name="{n}" type="hinge" axis="0 1 0" range="{RANGE[base(n)][0]} {RANGE[base(n)][1]}" limited="true" armature=".02" damping="1"/>'
    G = lambda a, b, r, m: f'<geom type="capsule" fromto="{a} {b}" size="{r}" mass="{m}"/>'; P = lambda n, p: f'<site name="{n}" pos="{p}"/>'
    leg = lambda s: f'''<body name="thigh_{s}" pos="0 0 -.02">{J("hip_" + s)}{G("0 0 0", "0 0 -.42", .07, 8)}<body name="shin_{s}" pos="0 0 -.42">{J("knee_" + s)}{P("knee_" + s, "0 0 0")}{G("0 0 0", "0 0 -.40", .05, 3.5)}
      <body name="foot_{s}" pos="0 0 -.42">{J("ankle_" + s)}{P("heel_" + s, "-.06 0 -.03")}{P("toe_" + s, ".17 0 -.035")}{G("-.06 0 -.03", ".17 0 -.035", .033, 1.2)}</body></body></body>'''
    arm = lambda s: f'''<body name="upper_{s}" pos="0 0 .40">{J("shoulder_" + s)}{G("0 0 0", "0 0 -.29", .045, 2.2)}<body name="fore_{s}" pos="0 0 -.29">{J("elbow_" + s)}{P("elbow_" + s, "0 0 0")}{P("hand_" + s, "0 0 -.30")}{G("0 0 0", "0 0 -.30", .04, 1.6)}</body></body>'''
    act = "".join(f'<position name="{j}" joint="{j}" kp="{GAIN[base(j)][0]}" kv="{GAIN[base(j)][1]}" forcerange="-{GAIN[base(j)][2]} {GAIN[base(j)][2]}"/>' for j in JN); sens = "".join(f'<framepos objtype="site" objname="{p}"/>' for p in PN)
    soft = 'solref=".035 1" solimp=".7 .95 .04" friction=".7 .01 .002"'
    return f'''<mujoco><compiler angle="radian"/><option timestep="{DT / SUB}" integrator="implicitfast" cone="pyramidal" iterations="6" ls_iterations="8"/><default><geom condim="3" contype="1" conaffinity="2" friction="1 .01 .002"/><site size=".01"/></default><worldbody>
<geom name="floor" type="plane" size="40 5 .1" contype="2" conaffinity="1" friction="1.1 .01 .002"/>
<geom name="doorframe" type="box" pos="{DOOR + .05} 0 1" size=".05 1 1" contype="4" conaffinity="4"/><geom name="wall" type="box" pos="{-BED - .5} 0 1.3" size=".05 1 1.3" contype="6" conaffinity="5"/>
<body name="bed" pos="0 0 0"><joint name="bed" type="slide" axis="1 0 0" frictionloss="9" damping="6"/>
  <geom name="mattress" type="box" pos="0 0 {TOP - .11}" size="{BED} .7 .11" mass="24" contype="2" conaffinity="1" {soft}/><geom name="frame" type="box" pos="0 0 .22" size="{BED + .02} .7 .06" mass="12" contype="6" conaffinity="5" solref=".012 .4"/>
  <geom name="headboard" type="box" pos="{-BED - .03} 0 .5" size=".03 .7 .42" mass="4" contype="2" conaffinity="1"/><geom name="pillow" type="ellipsoid" pos="{-BED + .22} 0 {TOP + .01}" size=".2 .4 .08" mass=".6" contype="2" conaffinity="1" {soft}/></body>
<body name="pelvis" pos="0 0 0"><joint name="x" type="slide" axis="1 0 0"/><joint name="z" type="slide" axis="0 0 1"/><joint name="pitch" type="hinge" axis="0 1 0"/>{P("pelvis", "0 0 0")}{G("0 0 -.02", "0 0 .08", .12, 12)}{leg("l")}{leg("r")}
 <body name="torso" pos="0 0 .10">{J("waist")}{P("chest", "0 0 .32")}{G("0 0 .08", "0 0 .36", .12, 24)}{arm("l")}{arm("r")}<body name="head" pos="0 0 .50">{J("neck")}{P("head", ".01 0 .14")}<geom type="sphere" pos=".01 0 .14" size=".11" mass="5"/></body></body></body>
</worldbody><actuator>{act}</actuator><sensor>{sens}</sensor></mujoco>'''


class Bedroom:
    """n bedrooms side by side. rule: what earns points."""
    nact = len(JN)
    def __init__(s, n, rule, seed=0, threads=4, time=None, practice=False, endless=False):
        s.endless = endless; s.pay = float(os.environ.get("PAY", 1))        # endless: nobody stops the try, for filming. PAY: how many times more the door is worth
        s.practice = practice                                                # practice: some lessons start with him halfway down the bed already
        s.m = m = mujoco.MjModel.from_xml_string(xml()); s.n, s.rule, s.time = n, rule, time or TIME[rule]; s.rng = np.random.default_rng(seed); s.datas = [mujoco.MjData(m) for _ in range(threads)]; s.ro = rollout.Rollout(nthread=threads); d = s.datas[0]; J = lambda k: m.joint(k).qposadr[0]
        s.ij = np.array([J(k) for k in JN]); s.ix, s.iz, s.ip, s.ibed = J("x"), J("z"), J("pitch"), J("bed"); ns = mujoco.mj_stateSize(m, FULL)
        d.qpos[s.ix], d.qpos[s.iz], d.qpos[s.ip] = -.12, TOP + .16, -np.pi / 2; d.qpos[s.ij] = MID; d.ctrl[:] = MID
        for _ in range(400): mujoco.mj_step(m, d)                            # let him sink into the mattress
        d.qvel[:] = 0; d.time = 0; mujoco.mj_forward(m, d); g = np.zeros(ns); mujoco.mj_getState(m, d, g, FULL); s.s0, s.p0 = g, d.sensordata.reshape(-1, 3)[:, [0, 2]].copy()
        s.S, s.P = np.tile(g, (n, 1)), np.tile(s.p0, (n, 1, 1)); s.old = s.P.copy(); s.t = np.zeros(n); s.last = np.zeros((n, s.nact)); s.mum = np.full(n, 1e9); s.out = np.zeros(n, bool); s.rep = []; s.nobs = s.reset().shape[1]
    q = property(lambda s: s.S[:, 1:1 + s.m.nq]); v = property(lambda s: s.S[:, 1 + s.m.nq:1 + s.m.nq + s.m.nv])
    def low(s): return s.P[..., 1] - PR                                        # how far each part of him is above the floor
    def floor(s): return s.low() < .02
    def in_bed(s): dx = np.abs(s.P[..., 0] - s.q[:, s.ibed][:, None]); return (dx < BED + .05) & (s.low() > TOP - .14) & (s.low() < TOP + .1)
    def warm(s, P, bed): f = P[:, FEET[::2]]; return (np.minimum(f[..., 0] - bed[:, None] - BED, .15) * 1.0 - .8 * np.clip(f[..., 1], 0, 1)).sum(1)
    def reset(s, idx=None):
        idx = np.arange(s.n) if idx is None else idx; k = len(idx); s.S[idx] = s.s0; s.S[idx[:, None], 1 + s.ij] += s.rng.uniform(-.08, .08, (k, s.nact)); s.S[idx, 1 + s.ix] += s.rng.uniform(-.05, .05, k) + (s.practice * (s.rng.random(k) < .5) * s.rng.uniform(0, 1.2 if s.rule in ("up", "safe") else .8, k)); s.P[idx] = s.p0; s.old[idx] = s.p0; s.t[idx] = 0; s.last[idx] = 0
        s.mum[idx] = s.rng.uniform(1., 3.5, k) if s.rule == "mum" else 1e9; return s.obs()
    def obs(s):
        q, v = s.q, s.v; x = q[:, s.ix]; bed = q[:, s.ibed]; here = s.t - s.mum
        return np.column_stack([x - bed, np.clip(DOOR - x, -1, 5), DOOR - bed, q[:, s.iz], np.sin(q[:, s.ip]), np.cos(q[:, s.ip]), v[:, [s.ix, s.iz]] * .5, v[:, s.ip] * .2, v[:, s.ibed], q[:, s.ij], v[:, s.ij] * .1, s.low(), s.P[..., 0] - x[:, None], s.floor(), s.last * .5, here > 0, np.clip(here, 0, 3)])
    def step(s, a):
        a = np.clip(a, -3, 3); u = MID + a * REACH / 2; x0 = s.q[:, s.ix].copy(); bed0 = s.q[:, s.ibed].copy()
        st, se = s.ro.rollout(s.m, s.datas, s.S, np.repeat(u[:, None], SUB, 1)); s.S = st[:, -1].copy(); bad = ~np.isfinite(s.S).all(1) | (np.abs(s.S[:, 1:]) > 1e4).any(1); s.old = s.P; s.P = np.where(bad[:, None, None], s.p0, se[:, -1].reshape(s.n, -1, 3)[..., [0, 2]]); s.S[bad] = s.s0; s.t += DT
        q, v = s.q, s.v; fl = s.floor(); hit = fl & ~(s.old[..., 1] - PR < .02); speed = np.clip((s.old[..., 1] - s.P[..., 1]) / DT, 0, 6); bump = (hit * speed)[:, REST_OF_HIM[:3]].sum(1)      # head, chest or bottom hitting the floor
        effort = (a ** 2).mean(1); jerk = ((a - s.last) ** 2).mean(1); s.last = a; head = s.P[:, 0, 1]; x = q[:, s.ix]; cosy = s.in_bed()[:, :3].mean(1); r = .012 * cosy - .004 * effort - .002 * jerk; end = s.t >= s.time - 1e-6; other = fl[:, REST_OF_HIM].any(1); foot = fl[:, FEET].reshape(s.n, 2, 2).any(2)
        out = ~s.in_bed()[:, :3].any(1); old = s.old[:, 0, 1]
        if s.rule in ("up", "safe"): r += 1. * (head - old) + .12 * out + .08 * np.clip(head - .8, 0, .8) + 1.5 * (np.minimum(x - q[:, s.ibed], BED + .2) - np.minimum(x0 - bed0, BED + .2))
        if s.rule == "safe": r += -.01 * effort - 1.5 * bump - .06 * other
        if s.rule == "feet": r += .04 * foot.sum(1) - .5 * bump - .03 * other + (s.warm(s.P, q[:, s.ibed]) - s.warm(s.old, bed0))          # and warmer, warmer, colder: his feet past the end of the bed, then down
        if s.rule == "door": r += 2.5 * s.pay * (np.minimum(x, DOOR + .3) - np.minimum(x0, DOOR + .3)) + .01 * cosy + .004 * foot.sum(1) - 1. * other; end = end | other
        if s.rule == "mum":
            here = s.t > s.mum; gone = x > DOOR + .3; r += np.where(here, -.09 + 2.5 * (np.minimum(x, DOOR + .3) - np.minimum(x0, DOOR + .3)), .01 * cosy - .05 * other)          # the door pays what it paid before; only the bed has a price now
            end = end | (gone & here) | (here & (s.t > s.mum + 4)); s.out = gone & here
        r[bad] = 0; end = bad if s.endless else end | bad
        if end.any(): e = end; s.rep.append([x[e].mean(), q[e, s.ibed].mean(), foot[e].mean(), s.in_bed()[e][:, :3].all(1).mean(), (head[e] > 1.3).mean(), other[e].mean(), s.out[e].mean(), (s.t - np.where(s.mum > 1e8, 0, s.mum))[e].mean()])
        if end.any(): s.reset(np.flatnonzero(end))
        return s.obs(), r, end, None
    def report(s): a = np.mean(s.rep, 0) if s.rep else np.zeros(8); s.rep = []; return dict(zip(("dennis_x", "bed_x", "feet_on_floor", "in_bed", "standing", "on_floor", "gone", "seconds"), np.round(a, 2).tolist()))


if __name__ == "__main__":
    rule, out, mins = sys.argv[1], sys.argv[2], float(sys.argv[3]); torch.set_num_threads(2); torch.manual_seed(int(os.environ.get("SEED", 1))); env = Bedroom(int(os.environ.get("N", 768)), rule, threads=int(os.environ.get("THREADS", 4)), practice=True); env.t = env.rng.uniform(0, env.time, env.n)
    ppo.train(env, out, 100000, horizon=32, gamma=.99, save_at={1, 3, 5, 10, 15, 20, 30, 40, 60, 80, 100, 120, 150, 200}, max_minutes=mins, init=sys.argv[4] if len(sys.argv) > 4 else None, init_std=.7, log_every=10)
