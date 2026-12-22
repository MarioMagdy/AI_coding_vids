"""Turn recordings into .bin files the renderer can play: every attempt becomes one short film of nine moving body parts.

python film.py tape.npz out.bin            (from live.py; add --seconds 5 to keep it short)
"""
import sys, json, argparse, numpy as np, mujoco
import hamada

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


class Reel:
    def __init__(self): self.buf, self.n, self.eps = [], 0, []
    def put(self, a): a = np.asarray(a, np.float32).ravel(); self.buf.append(a); off = self.n; self.n += len(a); return off
    def save(self, path, **head):
        h = json.dumps(dict(head, eps=self.eps)).encode(); h += b" " * (-len(h) % 4)
        with open(path, "wb") as f: f.write(np.uint32(len(h)).tobytes()); f.write(h); f.write(np.concatenate(self.buf).tobytes())


def throw(rm, m, d, ids, rids, q, v, side, carv, lift, rng, frames):
    """Car meets Hamada: motors off, car's speed plus an exaggerated lift, flip-flops loose."""
    rd = mujoco.MjData(rm); nq, nv = m.nq, m.nv; rd.qpos[:nq] = q; rd.qvel[:nv] = v; s = abs(carv) + 1.5; d.qpos[:] = q; mujoco.mj_kinematics(m, d)
    if side: rd.qvel[0:3] = [side * rng.uniform(.4, 1.8), carv * rng.uniform(.9, 1.25), lift * rng.uniform(.75, 1.2) * (.45 + s / 10)]; rd.qvel[3:6] = rng.uniform(-9, 9, 3); rd.qvel[6:nv] += rng.uniform(-6, 6, nv - 6)
    for k in range(2):
        a, w = nq + 7 * k, nv + 6 * k; rd.qpos[a:a + 3] = d.xpos[ids[2 + 2 * k]] + [0, 0, .02]; rd.qpos[a + 3:a + 7] = d.xquat[ids[2 + 2 * k]]
        rd.qvel[w:w + 3] = [rng.uniform(-2, 2), carv * rng.uniform(.3, .9), lift * rng.uniform(.9, 1.5)] if side else [0, 0, 0]; rd.qvel[w + 3:w + 6] = rng.uniform(-14, 14, 3) if side else 0
    B, F = [], []
    for _ in range(frames):
        for _ in range(4): mujoco.mj_step(rm, rd)
        mujoco.mj_kinematics(rm, rd); P = np.concatenate([rd.xpos[rids], rd.xquat[rids]], 1); B.append(P[:9]); F.append(P[9:])
    return B, F


def tape(path, out, seconds=None, lift=4.2, lie=110, street=None):
    z = np.load(path); meta = json.loads(str(z["meta"])); Q, V = z["q"], z["v"]; T = len(Q) if not seconds else min(len(Q), int(seconds * 50)); K = Q.shape[1]; cars = "cars" in z
    m = hamada.model(); d = mujoco.MjData(m); rm = ragdoll_model(); ids = [m.body(b).id for b in BODIES]; rids = [rm.body(b).id for b in BODIES] + [rm.body(f"flop{i}").id for i in range(2)]; rng = np.random.default_rng(1); R = Reel()
    at, end = z["at"], z["end"]; keep = at <= T; at, end = at[keep], end[keep]; g = z["group"] if cars else np.zeros(K, int)
    for i in range(K):
        if street is not None and g[i] != street: continue
        a, last = 0, False; cuts = [(int(at[j]), int(end[j, i])) for j in range(len(at)) if end[j, i]] + [(T, 0)]
        for b, code in cuts:
            if b - a < 3: a = b; continue
            stop, hit, fl = b, None, None
            if code == 1 and cars:
                h = np.flatnonzero(z["hits"][max(a, b - 12):b, i] >= 0)
                if len(h): stop = max(a, b - 12) + int(h[0]) + 1; hit = stop - a
            soft = code == 1 and not cars and Q[b - 1, i, 2] < .47 and b < T                  # fell over while learning to walk: go limp, lie there, start again
            if soft: hit = stop - a
            P = np.empty((stop - a, 9, 7), np.float32)
            for t in range(a, stop): d.qpos[:] = Q[t, i]; mujoco.mj_kinematics(m, d); P[t - a, :, :3] = d.xpos[ids]; P[t - a, :, 3:] = d.xquat[ids]
            e = dict(s=int(g[i]) if street is None else 0, who=i, a=a, end=code)
            if a and not cars: e["late"] = 34 if last else 0
            last = soft
            if soft:
                B, F = throw(rm, m, d, ids, rids, Q[b - 1, i], V[b - 1, i], 0, 0, 0, rng, 44); P = np.concatenate([P, np.asarray(B, np.float32)]); e.update(hit=hit, soft=1, foff=R.put(F), nf=len(F))
            elif hit:
                t = stop - 1; c = int(z["hits"][t, i]); C = z["cars"]; cx, cy = C[t, g[i], c]; cv = (cy - C[max(0, t - 2), g[i], c, 1]) * 25; cv = 0 if abs(cv) > 20 else cv; side = np.sign(Q[t, i, 0] - cx) or 1
                B, F = throw(rm, m, d, ids, rids, Q[t, i], V[t, i], side, cv, lift, rng, lie); P = np.concatenate([P, np.asarray(B, np.float32)]); e.update(hit=hit, by=int(z["kind"][g[i], c]), car=c, foff=R.put(F), nf=len(F))
            if code == 4 and Q[b - 1, i, 0] < -3.8 and len(P) > 60:       # he walked into the cafe. The lesson is over for him, but let him find a chair: his last two steps, repeated
                L = P[-52:]; D = L[-1, 0, :3] - L[0, 0, :3]; D[2] = 0
                for j in range(1, 5): N = L.copy(); N[:, :, :3] += D * j; P = np.concatenate([P, N])
                e["tea"] = 1
            e.update(n=len(P), off=R.put(P)); R.eps.append(e); a = b
    head = dict(fps=50, T=T, meta=meta)
    if cars:
        S = []; C = z["cars"][:T]
        for s in range(C.shape[1]):
            if street is not None and s != street: continue
            on = np.flatnonzero(z["active"][s]); S.append(dict(W=float(z["W"][s]), lanes=int(round(z["W"][s] / 2.6)), kind=z["kind"][s, on].tolist(), dir=z["dir"][s, on].tolist(), id=on.tolist(), off=R.put(C[:, s][:, on])))
        head["streets"] = S
    R.save(out, **head); n = lambda c: sum(e["end"] == c for e in R.eps); print(out, "attempts", len(R.eps), "hit", n(1), "crossed", n(2), "fell", n(3), "wandered", n(4), meta)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("tape"); ap.add_argument("out"); ap.add_argument("--seconds", type=float); ap.add_argument("--lift", type=float, default=4.2); ap.add_argument("--street", type=int); z = ap.parse_args(); tape(z.tape, z.out, z.seconds, z.lift, street=z.street)
