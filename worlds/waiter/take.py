"""Real recordings of Gerald, step by step: python take.py <out.json>

bow    of 256 bows, run 216 is the quickest slam that still has three meatballs on the plate
first  his very first try, before any training
floor  after about 13,000 tries for "get the meatballs close to Margaret"
ride   after about 33,000 tries for "stay up and keep the food on the plate"; try400, try1600 and try2500 are the same lesson, earlier
serve422  after eight more minutes: a meatball on Margaret's own plate
hall   twenty first tries side by side
"""
import json, os, sys, numpy as np
import raw, sim
HERE = os.path.dirname(os.path.abspath(__file__)); R = lambda v: np.round(np.asarray(v, float), 4).tolist()

def take(brain, rule, seed, noise, n, i, time=sim.TIME):
    e, Q, B, P = raw.play(f"{HERE}/brains/{brain}.pt", rule, seed, noise, n=n, time=time); return one(e, Q, B, i)
def one(e, Q, B, i):
    q, b = Q[:, i], B[:, i]; tx, tz, ta = [], [], []
    for k in range(len(q)): e.S[i, 1:1 + e.m.nq] = q[k]; x, z, a = e.tray(); tx.append(x[i]); tz.append(z[i]); ta.append(a[i])
    a1 = q[:, 2]; hip = np.column_stack([q[:, 0] + .45 * np.sin(a1), .2 + q[:, 1] + .45 * np.cos(a1)]); a2 = a1 + q[:, e.ij[0]]; hd = hip + .68 * np.column_stack([np.sin(a2), np.cos(a2)]); low = np.flatnonzero(hd[:, 1] < .90)
    return dict(dt=sim.DT, slam=int(low[0]) if len(low) else len(q), wheel=R(np.column_stack([q[:, 0], .2 + q[:, 1], a1 + q[:, e.iw]])), lean=R(a1), body=R(a2), hip=R(hip), tray=R(np.column_stack([tx, tz, ta])), balls=R(b))

T = dict(bow=take("bow", "bow", 5, 0., 256, 216), first=take("first_day", "near", 3, 1., 1, 0), floor=take("near", "near", 7, 0., 1, 0),
         ride=take("ride", "ride", 3, 0., 1, 0),                                                     # the good one: upright at the table with two meatballs
         try400=take("ride_try_410", "near", 21, .6, 64, 19, 3.), try1600=take("ride_try_1640", "near", 21, .6, 64, 55, 3.), try2500=take("ride_try_2460", "near", 21, .6, 64, 60, 3.))
T["serve422"] = take("serve", "serve", 11, 0., 512, 422)                                         # tip 4: one meatball misses her plate, the next one stays on it
e, Q, B, _ = raw.play(HERE + "/brains/first_day.pt", "near", 40, 1., n=20, time=3.); T.update({f"hall{i}": one(e, Q, B, i) for i in range(20)})      # twenty first days at once
json.dump(T, open(sys.argv[1], "w"))
for k, t in T.items(): print(k, "head down at %.2f s," % (t["slam"] * t["dt"]), "wheel ends at", t["wheel"][-1][:2], "lean", round(np.degrees(t["body"][-1])))
