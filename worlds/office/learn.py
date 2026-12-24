"""Dave has an office job. Real Q-learning, and his whole brain is one small table.

python learn.py <out.json>        trains him under two rules, films the days that matter, writes everything the picture needs

What he notices: how close the footsteps are (nothing, or 1 to 9 metres), whether they come closer, and what he is doing right now.
What he can do every second: type, nap, look at his phone, or put his face on the keyboard. Getting out of a nap takes two seconds.
"""
import json, sys, numpy as np
TYPE, NAP, PHONE, FACE = range(4); NAMES = ["type", "nap", "phone", "face"]
DAY = 8 * 3600; HEAR, SEE = 9, 4; KEYS = [5, 0, 0, 30]                     # keys per second; 30 is how fast a held key repeats
COMFORT = [-.2, 1.0, .6, .5]                                              # a keyboard is a bad pillow


class Boss:
    """Walks past at random moments, sometimes stops, sometimes turns round. Dave's desk is at 0."""
    def __init__(s, r): s.r = r; s.away()
    def away(s): s.wait = int(s.r.integers(25, 150)); s.x = None; s.d = 0
    def step(s):
        if s.x is None:
            s.wait -= 1
            if s.wait <= 0: s.d = int(s.r.choice([-1, 1])); s.x = -14 * s.d
            return
        u = s.r.random()
        if u < .05: s.d = -s.d                                              # forgot something
        elif u > .12: s.x += s.d
        if abs(s.x) > 14: s.away()
    def hear(s): return 0 if s.x is None or abs(s.x) > HEAR else max(1, abs(s.x))
    def near(s): return 0 if s.x is None else int(s.x * s.d <= 0)            # coming closer?
    def sees(s): return s.x is not None and abs(s.x) <= SEE and s.x * s.d <= 0


def day(Q, r, rule, eps=0.0, learn=0.0, steps=DAY, film=None, snap=None):
    """One working day. rule 1: never get caught. rule 2: one point for every key."""
    b = Boss(r); a, groggy = TYPE, 0; caught = work = keys = scold = 0; s = (0, 0, a); first = None
    for t in range(steps):
        act = int(r.integers(4)) if r.random() < eps else int(np.argmax(Q[s]))
        if a in (NAP, FACE) and act not in (NAP, FACE): groggy += 1; now = a if groggy <= 2 else act             # waking up is slow
        else: groggy = 0; now = act
        if now != a: groggy = 0
        b.step(); hit = 0
        if scold: scold -= 1; now = TYPE                                      # being shouted at
        elif rule == 1 and now != TYPE and b.sees(): hit = 1; caught += 1; scold = 6; b.d = int(np.sign(b.x)) or 1
        work += now == TYPE; keys += KEYS[now]
        R = COMFORT[now] + (-50 * hit if rule == 1 else KEYS[now] * .5)
        n = (b.hear(), b.near(), now)
        if learn: Q[s][act] += learn * (R + .95 * Q[n].max() - Q[s][act])
        if film is not None: film.append([b.x if b.x is not None else 99, b.d, now, hit, int(scold > 0), KEYS[now]])
        if first is None and rule == 2 and int(np.argmax(Q[n])) == FACE and now == FACE: first = t
        a = now; s = n
        if snap is not None and t % 60 == 0: snap.append(np.argmax(Q, -1).tolist())      # his brain, once a minute
    return dict(caught=caught, worked=round(work / 60, 1), keys=keys, first=first)


if __name__ == "__main__":
    r = np.random.default_rng(7); Q = np.zeros((HEAR + 1, 2, 4, 4)); out = dict(days=[], film={}, table={})
    for d in range(1, 31):
        eps = .5 * .72 ** (d - 1) if d < 20 else 0; f = [] if d in (1, 19) else None; snap = [] if d == 1 else None
        s = day(Q, r, 1, eps, max(.01, .15 * .86 ** (d - 1)), film=f, snap=snap); s["day"] = d; out["days"].append(s)
        if f: out["film"][str(d)] = f
        if snap: out["minutes"] = snap                                        # day 1, minute by minute
        if d in (1, 3, 8, 30): out["table"][str(d)] = np.argmax(Q, -1).tolist()
        print(d, f"eps {eps:.2f}", s)
    test = [day(Q, np.random.default_rng(100 + k), 1) for k in range(20)]; out["test"] = dict(caught=float(np.mean([x["caught"] for x in test])), worked=float(np.mean([x["worked"] for x in test]))); print("20 new days, no more learning:", out["test"])
    f = []; day(Q, np.random.default_rng(100), 1, film=f); out["film"]["exam"] = f
    print("typing when (metres):", [(h, "closer" if c else "leaving", [NAMES[k] for k in np.argmax(Q[h, c], -1)]) for h in range(10) for c in (0, 1)])
    Q2 = Q.copy(); out["rule2"] = []                                          # same brain, new rule: one point for every key
    for d in range(1, 13):
        f = [] if d in (1, 12) else None; s = day(Q2, r, 2, .1 if d < 10 else 0, .3, film=f); s["day"] = d; out["rule2"].append(s); print("rule 2, day", d, s)
        if f: out["film"][f"rule2_{d}"] = f; print("   face down in the last hour:", np.mean([x[2] == FACE for x in f[-3600:]]))
    json.dump(out, open(sys.argv[1], "w"))
