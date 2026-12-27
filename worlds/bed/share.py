"""How much of Dennis is still in bed, by weight, at every recorded moment: python share.py <take.json>        adds "share" (percent, 50 a second) to every run."""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../../sim"]
import mujoco, sim
if __name__ == "__main__":
    T = json.load(open(sys.argv[1])); m = sim.Bedroom(1, "feet", threads=1).m; G = [i for i in range(m.ngeom) if m.geom_contype[i] == 1]
    for n, r in T.items():
        out = []
        for k, bed in enumerate(r["bed"]):
            on = tot = 0.
            for i in G:
                b = m.body(m.geom_bodyid[i]).name; w = m.body_mass[m.geom_bodyid[i]] / sum(m.geom_bodyid[j] == m.geom_bodyid[i] for j in G); a = r["turn"][b][k]; x, z = r["at"][b][k]; px, _, pz = m.geom_pos[i]; X, Z = x + px * np.cos(a) + pz * np.sin(a), z - px * np.sin(a) + pz * np.cos(a); tot += w; on += w * (abs(X - bed) < sim.BED + .02 and Z > sim.TOP - .03)
            out.append(round(100 * on / tot))
        r["share"] = out; print(n, len(out), out[::25], "end", out[-1])
    json.dump(T, open(sys.argv[1], "w"))
