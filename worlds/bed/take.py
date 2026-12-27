"""Records runs for the film: python take.py <out.json> name=checkpoint:rule:seed:noise:seconds:which[:mum] ...

For 50 moments a second it saves where the joints are (x and height, in metres) and how far each part is turned (0 is upright, facing the door).
"""
import json, sys, numpy as np, mujoco
import raw, sim
BODIES = ["pelvis", "torso", "head"] + [b + s for s in ("_l", "_r") for b in ("thigh", "shin", "foot", "upper", "fore")]


def record(ck, rule, seed=1, noise=0., seconds=6., which=0, mum=None):
    e, Q, X, M = raw.play(ck, rule, int(seed), float(noise), time=float(seconds), mum=float(mum) if mum else None); m, d = e.m, e.datas[0]; w = int(which); ids = [m.body(b).id for b in BODIES]; hands = [m.site(f"hand_{s}").id for s in "lr"]; R = dict(rule=rule, mum=float(M[w]) if M[w] < 1e8 else None, bed=[], at={b: [] for b in BODIES + ["hand_l", "hand_r"]}, turn={b: [] for b in BODIES})
    for q in Q[:, w]:
        d.qpos[:] = q; mujoco.mj_kinematics(m, d); R["bed"].append(round(float(q[e.ibed]), 4))
        for b, i in zip(BODIES, ids): z = d.xmat[i].reshape(3, 3)[:, 2]; R["at"][b].append(np.round(d.xpos[i][[0, 2]], 4).tolist()); R["turn"][b].append(round(float(np.arctan2(z[0], z[2])), 4))
        for h, i in zip(("hand_l", "hand_r"), hands): R["at"][h].append(np.round(d.site_xpos[i][[0, 2]], 4).tolist())
    return R


if __name__ == "__main__":
    T = {}
    for a in sys.argv[2:]: n, r = a.split("=", 1); T[n] = record(*r.split(":"))
    json.dump(T, open(sys.argv[1], "w")); print({n: (len(t["bed"]), t["bed"][-1]) for n, t in T.items()})
