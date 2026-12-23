"""Four extra shorts (1080x1920) that need no narrator: the simulator herself does the talking, and the numbers are the joke.

python extra.py <folder with data/, voice/ and ex/>  ->  lanes.json, pick.json, days.json, phone.json (and .srt)

Each one asks a single question of the brain trained in the long video, and answers it with a new, real test (sim/stage.py). The skeleton
is the one from parts.py: the story first (Hamada, koshary, the road), one idea, one payoff, and a glimpse of how the learning works.
Percentages: 1,536 Hamadas per number, on 48 streets the brain had never seen (32 share a street).
"""
import json, sys
from reels import Reel, T, D, RED, YEL, GRN, B1

PC = json.load(open(D + "/ex/pc.json"))
DONE = {1: 83, 3: 53, 5: 25, 8: 3, 10: 2, "phone": 7, "day0": 0, "day1": 3, "day2": 12, "day3": 21, "day10": 25}      # % that made it across
CAST = [9, 13, 22, 2, 8, 5]                                                 # the six runners, from left to right as the camera sees them
INK = ["#ff4d43", "#f2a516", "#35a852", "#3b7dd8", "#9b51d6", "#f268b0"]
AT = {19: [14.75, -.3]}                                                     # at the koshary counter
LINEUP = [0, 1, 6, 4, 12, 13]                                               # six who stand still nicely


class Extra(Reel):
    """A reel in which the simulator speaks. Her phrases come with the time of every word."""
    def phrases(self, id):
        if id not in self.p:
            self.p[id] = []
            for v in PC[id]:
                ch = [v["words"][0][1]] * len(v["text"]); W = v["words"]; off, at = W[0][0], 0
                for w in v["text"].split():
                    i = v["text"].index(w, at); at = i + len(w); t = W[len([x for x in v["text"][:i].split()])][1]
                    for k in range(i, len(v["text"])): ch[k] = max(v["a"], t)
                self.p[id].append(dict(v, a0=v["a"], chars=ch))
        return self.p[id]
    def shot(self, name, dur=None, say=(), stamp=None, sfx=(), **k):
        def noise(e):
            x = list(sfx(e) if callable(sfx) else sfx); m = stamp(e) if callable(stamp) else stamp
            return x + ([["thud", m["t"], .8], ["coin" if m["c"] == GRN else "buzz", m["t"] + .05, .4 if m["c"] == GRN else .3]] if m else [])
        k.setdefault("fade", .3)                                          # cars that get too close to the camera go quickly, or they look like toys
        s = super().shot(name, dur, say, sfx=noise, **k); m = stamp(self) if callable(stamp) else stamp
        if m: s["stamp"] = m
        s["dur"] = int(s["dur"] * 30 + .5) / 30                            # whole pictures only, so the sound cannot drift
        return s


def st(t, key, c, y=392, **k): return dict(t=round(t, 2), s=f"{DONE[key]}%", c=c, y=y, **k)
def clock(t0, speed):
    """Turns a moment of the recording into a moment of the shot."""
    def f(x):
        at, left = 0.0, x - t0
        for d, q in speed:
            if left <= d * q: return round(at + left / q, 3)
            at += d; left -= d * q
        return round(at, 3)
    return f


# ---- the same beginning in all of them, from different angles
def story(E, id, title, who, sub=None, dur=None, **k):
    """This is Hamada. A close-up, while the traffic goes past in his eyes."""
    E.shot("who", dur, say=[(id, 0, .08), (id, 1, "+0.05")], tail=.12, music="lazy", quiet=.25, data="x_d1_0.bin", street=0, only=[who], once=1, fov=25, wide=1.3, clear=7, pop=0, **{**dict(t0=6, cam=dict(pos=[2.7, .2, 1.0], at=[-1.0, .08, .66])), **k},
           text=[T(-.3, title, y=285, size=70, c=YEL)] + ([T(1.2, sub, y=1040, size=46)] if sub else []))


def lanes():
    E = Extra(); S = E.shot
    story(E, "a_who", "HOW MANY LANES\nCAN THIS AI CROSS?", 12, place={12: [-.95, .1]})
    S("there", say=[("a_there", 0, .1), ("a_there", 1, "+0.12")], tail=.5, **B1, only=[-1], t0=2.0, speed=[[99, 1.7]], fov=26, wide=1.5, clear=5, cam=dict(keys=[[0, [-2.6, -1.6, 1.5], [16, .3, 2.0]], [2.4, [-2.2, -1.3, 1.5], [16, .3, 2.0]]]), music="lazy", quiet=1)
    p = E.phrases("a_day")[0]; HIT = round(.1 + p["b0"] - p["a"] + .1, 2)
    S("day", HIT + 1.3, say=[("a_day", 0, .1)], **B1, t0=round(4.02 - 1.8 * HIT, 3), speed=[[HIT, 1.8], [.45, .7], [9, 1.6]], fov=42, wide=1.3, clear=6.5, cam=dict(pos=[9.4, .9, 2.8], at=[0, .3, 1.1], shake=.3), music="fast", fresh=1, bonk=.8, bonkgap=5, crash=.9, stamp=st(HIT + .35, "day0", RED, y=300))
    S("practice", say=[("a_prac", 0, .1), ("a_prac2", 0, "+0.15")], tail=.45, data="yard_1.bin", yard=1, cols=6, t0=1.2, speed=[[9, 1.4]], fov=40, shadow=60, fog=120, cam=dict(keys=[[0, [15, -24, 13], [29, -5, 0]], [2.6, [20, -78, 44], [48, -24, 0]]], shake=0), music="fast", crash=.6,
      text=lambda e: [T(.1, "768 OF HIM\nAT ONCE", y=300, size=72), T(e.t("a_prac2", 0), "(THE ALGORITHM: PPO)", y=1010, size=44, c=YEL)])
    lv = lambda n: T(-.3, f"{n} LANE{'S' if n > 1 else ''}", y=215, size=78, c=YEL)
    c = clock(1.9, [[9, 1.05]])
    S("one", 2.75, say=[("a_1", 0, .1)], data="x_l1_19.bin", street=0, once=1, t0=1.9, speed=[[9, 1.05]], fov=44, wide=1.3, clear=3.5, cam=dict(pos=[5.0, -7.4, 3.4], at=[1.0, .4, .7], shake=.2), music="main", fresh=1, text=[lv(1)], stamp=st(c(3.7), 1, GRN), sfx=[["crowd", c(3.7), .4]])
    V = [[.9, 1.5], [1.0, 3.6], [9, 1.2]]; c = clock(20.3, V)
    S("three", 3.55, say=[("a_3", 0, .1)], data="x_l3_3.bin", street=0, once=1, t0=20.3, speed=V, fov=42, wide=1.35, clear=3.5, cam=dict(pos=[10.2, -7.8, 3.7], at=[4.0, .8, .5], shake=.2), music="main", text=[lv(3)], stamp=st(2.75, 3, YEL))
    V = [[.9, 1.6], [.9, 2.6], [9, 1.3]]
    S("five", 3.95, say=[("a_5", 0, .1), ("a_5", 1, "+0.35")], data="x_l5_4.bin", street=0, once=1, t0=11.4, speed=V, fov=40, wide=1.4, clear=4, cam=dict(pos=[15.6, -8.4, 4.2], at=[6.2, .4, .4], shake=.25), music="main", text=[lv(5)], stamp=st(3.05, 5, YEL))
    V = [[1.55, .9], [.35, 1.5], [9, 2.35]]; c = clock(9.9, V)
    S("eight", 4.9, say=[("a_so", 0, .35), ("a_8", 0, "+0.5")], data="x_l8_2.bin", street=0, once=1, t0=9.9, speed=V, fov=42, wide=1.4, clear=4.5, cam=dict(keys=[[0, [-2.2, -7.6, 3.6], [9.5, 2.0, .6]], [1.4, [-2.2, -7.6, 3.6], [9.5, 2.0, .6]], [4.9, [2.4, -8.6, 4.4], [9.0, 1.0, .3]]], shake=.3), music="tense", fresh=1, bonk=.75, bonkgap=6,
      text=[T(1.5, "8 LANES", y=215, size=78, c=YEL), T(2.0, "HE HAS NEVER SEEN 8", y=1020, size=50)], stamp=st(4.0, 8, RED))
    # ten: a single microbus takes thirty-one of them, and one is left
    V = [[1.3, .75], [1.5, .95], [9, .6]]
    S("ten", 3.35, say=[("a_10", 0, .15)], data="x_l10_2.bin", street=0, once=1, t0=18.85, speed=V, fov=44, wide=1.35, clear=4.5, cam=dict(pos=[13.4, -5.4, 4.4], at=[3.6, 1.4, .7], shake=.35), music=None, quiet=1.2, bonk=.85, bonkgap=5, text=[T(-.3, "10 LANES", y=215, size=78, c=YEL)])
    X10 = dict(data="x_l10_2.bin", street=0, once=1, only=[5])
    S("left", 2.6, say=[("a_left", 0, .55)], **X10, t0=21.3, speed=[[9, .75]], fov=30, wide=1.4, clear=3, cam=dict(follow=5, lock=[1, 1, .2], pos=[3.4, -2.0, 1.0], at=[0, .1, .72]), music=None, quiet=.7, text=[T(1.25, "1 LEFT", y=300, size=130, c=YEL)], sfx=[["dum", 1.25, .8]])
    n = lambda t0, dur, q, L: [T((x - t0) / q if (x - t0) > 0 else -.3, f"LANE {k}", y=215, size=78, c=YEL, end=min(dur, max(0, (y - t0) / q))) for k, x, y in L if y > t0 and x < t0 + dur * q]
    walk = [(3, 21.0, 26.5), (4, 26.5, 28.7), (5, 28.7, 30.9), (6, 30.9, 33.1), (7, 33.1, 35.9), (8, 35.9, 37.9), (9, 37.9, 39.8), (10, 39.8, 42.0)]
    S("walk1", 2.5, **X10, t0=26.4, speed=[[9, 1.9]], fov=36, wide=1.4, clear=3, cam=dict(follow=5, lock=[1, 1, .2], pos=[-4.4, -2.6, 2.4], at=[2.2, .4, .5]), music="tense", fresh=1, quiet=1, steps=.7, text=n(26.4, 2.5, 1.9, walk))
    S("walk2", 2.5, **X10, t0=33.4, speed=[[9, 1.7]], fov=34, wide=1.4, clear=3, cam=dict(follow=5, lock=[1, 1, .2], pos=[4.4, -2.4, 1.5], at=[-.3, .2, .6]), music="tense", quiet=1.2, steps=.7, text=n(33.4, 2.5, 1.7, walk))
    S("walk3", 2.45, **X10, t0=39.0, speed=[[9, 1.22]], fov=36, wide=1.4, clear=3, cam=dict(follow=5, lock=[1, 1, .2], pos=[-3.0, -4.2, 2.2], at=[1.0, .4, .55]), music="tense", quiet=1, steps=.7, text=n(39.0, 2.45, 1.22, walk) + [T(-.3, "2% MAKE IT", y=305, size=50)])
    S("made", 1.35, data="fear_42.bin", street=0, only=[19], place=AT, won=0, t0=3, fov=30, wide=1.3, clear=9, cam=dict(pos=[12.0, -2.4, 1.3], at=[15.6, .3, 1.0]), music="fast", fresh=1, pop=0, text=[T(.05, "HE DID IT!", y=300, size=110, c=GRN)], sfx=[["ulu", .05, .8], ["crowd", .1, .6]])
    S("closed", say=[("a_closed", 0, 1.35)], tail=2.3, data="fear_42.bin", street=0, only=[19], place={19: [14.75, .45]}, closed=.35, dread=2.6, t0=5, fov=40, wide=1.35, clear=9, cam=dict(pos=[11.2, -2.5, 1.5], at=[15.7, .2, 1.65]), music=None, quiet=.3, sfx=[["slap", .42, .9], ["crickets", 2.0, .5]],
      text=lambda e: [T(e.end("a_closed", 0, .75), "HOW MANY LANES\nIS YOUR STREET?", x=478, y=940, size=48, c=YEL)])
    return E


def pick():
    E = Extra(); S = E.shot; nums = lambda who: dict(colors={w: c for w, c in zip(who, INK)}, tags=[[w, str(i + 1), c] for i, (w, c) in enumerate(zip(who, INK))])
    rows = {w: [-1.5 if i < 3 else -.3, [-.5, .45, 1.32][i] if i < 3 else [-.95, .0, .93][i - 3]] for i, w in enumerate(LINEUP)}; LINE = dict(data="x_d1_0.bin", street=0, once=1, only=LINEUP, place=rows, pop=0, clear=7, fov=33, wide=1.4)
    S("cast", say=[("b_who", 0, .08), ("b_who", 1, "+0.1"), ("b_who", 2, "+0.25")], tail=1.65, **LINE, **nums(LINEUP), t0=6, cam=dict(keys=[[0, [5.6, .1, 2.7], [-.9, .1, .72]], [5, [5.1, .1, 2.5], [-.9, .1, .72]]]), music="lazy", quiet=.3,
      text=lambda e: [T(-.3, "PICK A HAMADA", y=255, size=88, c=YEL)] + [T(e.end("b_who", 2, .25 + .45 * i), str(3 - i), y=1010, size=130, end=e.end("b_who", 2, .68 + .45 * i)) for i in range(3)], sfx=lambda e: [["ding", e.end("b_who", 2, .25 + .45 * i), .5] for i in range(3)])
    R = dict(data="x_l5_21.bin", street=0, once=1, only=CAST, **nums(CAST), pop=0, board=[[w, str(i + 1), c] for i, (w, c) in enumerate(zip(CAST, INK))], bonk=1, noshop=1, music="tense", quiet=1)
    V = [[1.75, 2.1], [1.45, 1.0], [1.0, 1.6]]; c = clock(.3, V)
    S("go", 4.1, say=[("b_go", 0, .05), ("b_x6", 0, c(4.88) + .4)], **R, fresh=1, t0=.3, speed=V, fov=44, wide=1.35, clear=4, cam=dict(keys=[[0, [12.6, 0, 6.0], [.6, .1, 0]], [1.3, [12.6, 0, 6.0], [.6, .1, 0]], [2.4, [9.0, 2.6, 3.4], [.2, 3.0, .5]], [4.1, [8.8, 2.6, 3.3], [.2, 3.0, .5]]], shake=.35))
    V = [[1.05, 1.3], [1.75, .8], [9, 1.25]]; c = clock(11.7, V)
    S("mid", 3.4, say=[("b_x5", 0, c(13.72) + .4)], **R, t0=11.7, speed=V, fov=50, wide=1.35, clear=4, cam=dict(keys=[[0, [15.9, 0, 7.0], [6.6, 0, 0]], [.4, [15.9, 0, 7.0], [6.6, 0, 0]], [1.6, [16.2, 1.9, 4.8], [9.2, 2.6, .3]], [3.4, [16.2, 1.7, 4.8], [9.0, 2.2, .3]]], shake=.35))
    V = [[.75, 1.5], [1.3, .85], [.7, 1.4], [9, .9]]; c = clock(15.2, V)
    S("two", 4.4, say=[("b_x4", 0, c(16.24) + .35), ("b_x1", 0, c(18.44) + .4)], **R, t0=15.2, speed=V, fov=44, wide=1.35, clear=4, cam=dict(keys=[[0, [16.2, .3, 6.0], [7.4, .2, 0]], [1.0, [16.2, .3, 6.0], [7.4, .2, 0]], [2.1, [16.2, -1.9, 5.8], [8.4, -2.2, 0]], [4.4, [16.2, -1.9, 5.8], [8.4, -2.1, 0]]], shake=.4))
    V = [[1.3, 1.6], [1.75, .75], [9, 1.0]]; c = clock(21.5, V)
    S("last", 4.55, say=[("b_x3", 0, c(24.88) + .42)], **R, t0=21.5, speed=V, fov=40, wide=1.35, clear=4, cam=dict(keys=[[0, [16.4, -2.0, 4.4], [9.2, -2.0, 0]], [3.05, [16.4, -2.1, 3.4], [10.6, -2.1, .3]], [4.5, [16.6, -3.2, 2.6], [12.6, -3.4, .5]]], shake=.4), text=[T(.2, "TWO LEFT", y=330, size=72, c=YEL, end=c(24.8))], hush=[[c(24.88), 99]])
    S("wins", 2.1, data="fear_42.bin", street=0, only=[19], place=AT, colors={19: INK[1]}, tags=[[19, "2", INK[1]]], won=0, bowl=1, t0=3, fov=30, wide=1.3, clear=9, cam=dict(keys=[[0, [11.8, -2.8, 1.5], [15.6, .25, 1.0]], [2.2, [12.2, -2.4, 1.35], [15.6, .25, .95]]]), music="fast", fresh=1, pop=0, text=[T(.05, "NUMBER 2!", y=290, size=116, c=YEL)], sfx=[["ulu", .1, .7], ["coin", .1, .6], ["crowd", .3, .5]])
    S("same", say=[("b_same", 0, .15), ("b_same", 1, "+0.25")], tail=.5, **LINE, **nums(LINEUP), plain=1.75, t0=10, cam=dict(pos=[5.4, .1, 2.6], at=[-.9, .1, .72]), music="lazy", fresh=1, quiet=.3, sfx=[["pop", 1.75, .9]],
      text=[T(1.75, "1 BRAIN, 6 BODIES", y=270, size=70, c=YEL), T(2.1, "(TRAINED WITH PPO)", y=1040, size=44)])
    S("diff", say=[("b_diff", 0, .1)], tail=1.35, **{**R, "board": None, "music": "lazy", "quiet": .3, "only": [9, 13]}, t0=0, speed=[[99, .12]], fov=26, wide=1.3, cam=dict(pos=[2.6, -3.7, 3.3], at=[-1.3, -3.7, .72]), apart=dict(a=9, b=13, t=.75, s="86 CM"), sfx=[["pop", 1.1, .6]],
      text=[T(1.75, "BUS", x=205, y=185, size=74, c=RED), T(2.0, "KOSHARY", x=505, y=300, size=74, c=GRN), T(2.5, "(AND WHICH WAY THEY FACED)", y=1040, size=40)])
    S("did", say=[("b_did", 0, .08)], tail=.55, **LINE, **nums(LINEUP), t0=8, cam=dict(pos=[5.6, .1, 2.7], at=[-.9, .1, .72]), music="lazy", quiet=.3, text=[T(-.3, "WHO DID YOU PICK?", y=255, size=74, c=YEL)])
    return E


def days():
    E = Extra(); S = E.shot
    story(E, "c_who", "10 DAYS TO LEARN\nTHIS ROAD", 0, "(HE JUST WANTS LUNCH)", place={0: [-.95, .1]}, t0=9)
    day = lambda n: T(-.3, f"DAY {n}", y=215, size=92, c=YEL); ST = dict(street=0, once=1)
    V = [[.95, 1.5], [1.3, .9], [9, 1.7]]; c = clock(6.3, V)
    S("day0", 3.2, say=[("c_0", 0, .12)], data="x_d0_0.bin", **ST, t0=6.3, speed=V, fov=42, wide=1.35, clear=5.5, cam=dict(pos=[10.0, -4.4, 3.2], at=[.8, .4, .8], shake=.35), music="fast", fresh=1, bonk=.8, bonkgap=6, crash=.9, text=[day(0)], stamp=st(2.35, "day0", RED))
    S("day1", say=[("c_1", 0, .12), ("c_1", 1, "+0.75")], tail=1.55, data="x_d1_0.bin", **ST, t0=8.5, fov=36, clear=5, cam=dict(keys=[[0, [2.4, -7.8, 1.9], [-.9, 1.2, .8]], [5, [2.0, -6.2, 1.5], [-.9, 1.2, .75]]]), music="lazy", fresh=1, hush=[[.75, 99]], sfx=[["crickets", .8, .4], ["horn", 2.6, .15]], text=lambda e: [day(1), T(e.end("c_1", 1, .75), "39% ARE STILL WAITING", y=1020, size=50)], stamp=lambda e: st(e.end("c_1", 1, .4), "day1", RED))
    S("day2", say=[("c_2", 0, .12), ("c_2", 1, "+0.95")], tail=1.5, data="x_d2_0.bin", **ST, t0=11.2, speed=[[99, 1.6]], fov=42, clear=7, cam=dict(pos=[3.4, -3.4, 1.9], at=[-3.8, .3, .8]), music="lazy", quiet=.6, text=lambda e: [day(2), T(e.end("c_2", 1, .75), "31% WENT TO THE CAFE", y=1020, size=50)], stamp=lambda e: st(e.end("c_2", 1, .4), "day2", RED), sfx=lambda e: [["scratch", e.at["c_2", 1] - .3, .4]])
    V = [[1.0, 1.0], [.8, 1.0], [9, 1.0]]; c = clock(12.9, V)
    S("day3", 4.3, say=[("c_3", 0, .12), ("c_3", 1, 2.15)], data="x_d3_0.bin", **ST, t0=12.9, speed=V, fov=38, wide=1.4, clear=4, cam=dict(keys=[[0, [15.0, -3.8, 3.5], [8.8, 4.2, .4]], [4.3, [15.2, -3.0, 2.8], [12.4, 4.2, .6]]], shake=.25), music="tense", fresh=1, quiet=.8, text=[day(3)], stamp=st(3.35, "day3", GRN), sfx=[["ulu", 3.1, .5]])
    count = [T(.1 + .36 * i, f"DAY {4 + i}", y=215, size=92, c=YEL, end=.1 + .36 * (i + 1) if i < 5 else 9) for i in range(6)]
    S("more", say=[("c_more", 0, .15)], tail=.75, data="yard_120.bin", yard=1, cols=6, t0=0, speed=[[99, 1.7]], fov=40, shadow=60, fog=120, cam=dict(keys=[[0, [12, -16, 9], [26, 1, 0]], [2.6, [22, -92, 52], [56, -30, 0]]], shake=0), music="fast", fresh=1, crash=.5, text=count + [T(.3, "TRAINING MONTAGE!", y=320, size=54), T(1.0, "(THE ALGORITHM: PPO)", y=1010, size=44)], sfx=[["ding", .1 + .36 * i, .3] for i in range(6)])
    V = [[1.1, 1.4], [1.0, 2.6], [9, 1.35]]
    S("day10", 4.25, say=[("c_10", 0, .12)], data="x_l5_0.bin", **ST, t0=6.0, speed=V, fov=38, wide=1.4, clear=4, cam=dict(keys=[[0, [15.0, -3.8, 3.9], [5.6, 2.2, .4]], [1.1, [15.0, -3.8, 3.9], [5.6, 2.2, .4]], [3.4, [15.2, -3.0, 2.8], [12.0, 4.2, .6]]], shake=.25), music="tense", fresh=1, quiet=.8, text=[day(10)], hush=[[3.35, 99]], stamp=st(3.35, "day10", YEL))
    S("plateau", say=[("c_same", 0, .5), ("c_plateau", 0, "+0.75"), ("c_plateau", 1, "+0.1"), ("c_gym", 0, "+0.7"), ("c_gym", 1, "+0.3")], tail=.75, data="x_d1_0.bin", street=0, once=1, only=[0], place={0: [-.95, .1]}, pop=0, t0=12, fov=25, wide=1.3, clear=7, cam=dict(pos=[2.7, .2, 1.0], at=[-1.0, .08, 1.12]), music=None, quiet=.3, suby=1050, subsize=52,
      plot=lambda e: dict(pts=[[0, 0], [1, 3], [2, 12], [3, 21, "21%"], [10, 25, "25%"]], t0=.1, t1=1.15, notes=[dict(t=e.t("c_plateau", 1), s="A PLATEAU", y=130), dict(t=e.t("c_gym", 1), s="THE GYM", y=205, c=GRN, size=72)]), sfx=lambda e: [["pop", e.t("c_plateau", 1), .5], ["dum", e.t("c_gym", 1), .7]])
    HIT = .5
    S("again", 3.0, **B1, t0=round(4.02 - 1.5 * HIT, 3), speed=[[HIT, 1.5], [9, .75]], fov=42, wide=1.3, clear=6.5, cam=dict(pos=[9.4, .9, 2.8], at=[0, .3, 1.1], shake=.3), music=None, bonk=.9, bonkgap=6, black=2.7, text=[T(.1, "10 DAYS OF PRACTICE =\n21 MINUTES ON ONE COMPUTER", y=285, size=44)])
    return E


def phone():
    E = Extra(); S = E.shot; OPEN = dict(data="x_l5_4.bin", street=0, once=1); PH = dict(data="x_phone_1.bin", street=0, once=1, phone=1); GUY = 5
    S("who", say=[("d_who", 0, .08), ("d_who", 1, "+0.05")], tail=.3, **OPEN, only=[1], t0=6.4, speed=[[9, 1.3]], fov=30, wide=1.4, clear=3, cam=dict(follow=1, lock=[1, 1, .2], pos=[3.6, -1.6, 1.0], at=[-.1, .1, .68]), music="main", quiet=.8, steps=.7, text=[T(-.3, "THIS AI CAN CROSS\nA STREET IN CAIRO", y=285, size=66, c=YEL)])
    V = [[.75, 1.5], [9, .85]]; c = clock(14.6, V)
    S("some", 3.2, say=[("d_some", 0, c(16.8) + .1)], **OPEN, t0=14.6, speed=V, fov=40, wide=1.35, clear=4.5, cam=dict(pos=[13.4, -6.4, 3.8], at=[3.2, .8, .7], shake=.35), music="main", hush=[[c(15.6), 99]], bonk=.85, bonkgap=6, stamp=dict(t=1.95, s="1 IN 4", sub="MAKES IT", c=YEL, y=330))
    S("gets", say=[("d_phone", 0, .1)], tail=1.0, data="x_d1_0.bin", street=0, once=1, only=[12], place={12: [-.95, .1]}, phone=1, pop=0, t0=6, fov=25, wide=1.3, clear=7, cam=dict(keys=[[0, [2.5, -1.2, 1.0], [-1.0, .08, .7]], [3, [2.1, -1.0, .95], [-1.0, .08, .7]]]), music="lazy", fresh=1, quiet=.3, chat=[dict(t=1.25, **{"from": "MUM"}, s="did you eat?", y=230)], sfx=[["ding", 1.25, .7]])
    S("sees", say=[("d_sees", 0, .1), ("d_sees", 1, "+0.1")], tail=.9, **OPEN, only=[1], sight=1, t0=5.2, speed=[[9, .8]], fov=40, wide=1.45, clear=5, cam=dict(follow=1, lock=[1, 1, .2], pos=[-5.0, -2.4, 5.4], at=[2.0, .5, 0]), music="lazy", quiet=.5, text=[T(.1, "SECONDS UNTIL IMPACT", y=250, size=54, c=YEL), T(.6, "31 NUMBERS IN, 2 OUT\n(THE ALGORITHM: PPO)", y=1040, size=40)])
    S("blind", say=[("d_blind", 0, .1), ("d_blind2", 0, "+0.05"), ("d_lovely", 0, "+1.0")], tail=.7, **PH, only=[GUY], sight=GUY, blind=0, t0=3.2, speed=[[9, .42]], fov=40, wide=1.45, clear=5, cam=dict(follow=GUY, lock=[1, 1, .2], pos=[-4.4, -2.4, 5.6], at=[2.0, .5, 0]), music="lazy", hush=lambda e: [[e.end("d_blind2", 0, .1), 99]], text=lambda e: [T(.1, "CARS: NONE", y=250, size=72, c=GRN)], sfx=lambda e: [["crickets", e.end("d_blind2", 0, .15), .35]])
    V = [[.95, 1.35], [1.0, .5], [9, .9]]; c = clock(.15, V)
    S("mass", say=[("d_fourteen", 0, c(2.3) + .15)], tail=.75, **PH, t0=.15, speed=V, fov=42, wide=1.35, clear=5.5, cam=dict(pos=[9.6, -4.2, 3.0], at=[.4, .2, .8], shake=.35), music="fast", fresh=1, hush=[[c(1.55), 99]], bonk=.85, bonkgap=5, stamp=lambda e: dict(t=e.t("d_fourteen", 0, "one"), s="1 IN 14", sub="MAKES IT", c=RED, y=330))
    G = dict(only=[GUY], music="tense", quiet=1.1, steps=.7)
    S("guy1", 2.7, say=[("d_one", 0, .15)], **PH, **G, fresh=1, t0=6.0, speed=[[9, .9]], fov=32, wide=1.4, clear=3.3, cam=dict(follow=GUY, lock=[1, 1, .2], pos=[4.0, 2.2, 1.3], at=[-.2, 0, .68]), chat=[dict(t=.9, **{"from": "MUM"}, s="hello??", y=230)], sfx=[["ding", .9, .6], ["horn", 1.0, .35]])
    S("guy2", 3.0, **PH, **G, t0=8.4, speed=[[.75, 1.0], [.9, .4], [9, 1.0]], fov=36, wide=1.4, clear=1.6, cam=dict(follow=GUY, lock=[1, 1, .2], pos=[3.6, -2.8, 1.6], at=[.1, 0, .6]), chat=[dict(t=.15, **{"from": "MUM"}, s="look up when you walk", y=230, size=38)], sfx=[["ding", .15, .6], ["microbus", .9, .5]], text=[T(1.55, "0 CM", y=1010, size=90, c=RED)])
    S("made", say=[("d_never", 0, .55)], tail=1.2, data="fear_42.bin", street=0, only=[19], place=AT, phone=1, t0=3, fov=30, wide=1.3, clear=9, cam=dict(keys=[[0, [13.5, -3.3, 1.2], [14.95, -.3, .72]], [3, [13.7, -2.9, 1.1], [14.95, -.3, .72]]]), music="lazy", fresh=1, pop=0, quiet=.3, sfx=[["coin", .05, .5]])
    HOME = dict(data="fear_42.bin", street=0, only=[19], turn=1, shift=[13.2, 2.4], pop=0)
    S("mum", 2.7, **HOME, phone=1, t0=3, fov=24, wide=1.35, clear=9, cam=dict(pos=[11.0, -.4, 1.0], at=[14.3, .15, .8]), music="lazy", quiet=.4, hush=[[.7, 99]], chat=[dict(t=.7, **{"from": "MUM"}, s="I'm across the street", y=230, size=42)], sfx=[["ding", .7, .8], ["crickets", 1.5, .4]])
    S("home", 3.1, **HOME, dread=0, won=0, t0=6.4, fov=46, wide=1.35, clear=2.6, cam=dict(pos=[16.4, .5, 1.62], at=[4, .3, .4]), noshop=1, music=None, quiet=1.4, black=1.7, sfx=[["microbus", .7, .5], ["bonk", 2.0, .95], ["whistle", 2.06, .5]], after=[dict(t=2.35, s="LOOK UP WHEN\nYOU CROSS.", size=72, c=YEL)])
    return E


if __name__ == "__main__":
    for f in [globals()[n] for n in sys.argv[2:]] or (lanes, pick, days, phone): print(f.__name__, end=": "); f().save(f"{D}/{f.__name__}.json")
