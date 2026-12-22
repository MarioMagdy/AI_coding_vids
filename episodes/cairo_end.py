# ---- the final lesson. Run from cairo.py, written after watching the tapes.
import json as _j
LOG = [_j.loads(l) for l in open(D + "/final.log") if l.startswith("{")]
PTS = [[1, round(100 * LOG[0]["crossed"], 1)]] + [[d["it"], round(100 * d["crossed"], 1)] for d in LOG]      # share of all attempts on all 24 streets that made it across
CH = lambda a, b: dict(chart=dict(pts=PTS, **{"from": a, "to": b}, max=80, title="CROSSED (ALL 24 STREETS)"))
S("plan", say=[("brain", 1, 4.9)], tail=.35, data="fear_42.bin", street=1, t0=1, fov=30, clear=8, cam=dict(pos=[4.6, -3.2, 1.3], at=[-1.2, .2, .62]), music="main", quiet=.3,
  text=[T(.2, "OKAY. ALL THE RULES TOGETHER.", y=74, size=54, c=YEL), T(1.3, "KOSHARY: +10", x=330, y=190, size=50, c=GRN), T(2.3, "GETTING HIT: -5", x=330, y=262, size=50, c=RED), T(3.3, "TAKING FOREVER: A TINY FINE", x=330, y=330, size=38)], sfx=[["coin", 1.3, .6], ["buzz", 2.3, .4], ["pop", 3.3, .4]])
B = lambda n, **k: dict(count=[n, n], label="BATCH", live=1, **k)
FAR = dict(pos=[14.6, -9.5, 3.4], at=[8.6, 2.5, .4])
S("b20", 3.3, data="final_20.bin", street=0, t0=.6, fov=40, clear=5.5, cam=dict(pos=[10.6, -5.5, 3.2], at=[1.6, .6, .7], shake=.3), music="fast", **B(20, **CH(1, 20)))
S("b30", 3.4, data="final_30.bin", street=0, t0=6.9, fov=40, clear=5.5, cam=dict(pos=[10.6, 5.6, 2.9], at=[1.0, .2, .7], shake=.3), music="fast", **B(30, **CH(20, 30)))
S("yard30", 7.6, data="yard_30.bin", yard=1, cols=6, t0=0, speed=[[99, .6]], fov=36, shadow=60, fog=120, cam=dict(keys=[[k[0] * .8, *k[1:]] for k in YARD], shake=0), music="fast", points=dict(hit=-5, goal=10), pointsize=26, bonk=.26, bonkgap=1, crash=.8, **B(30, **CH(30, 30)))
S("heart", 8.9, crash=.8, say=[("prize", 1, 2.4)], data="final_45.bin", street=0, t0=8.3, speed=[[6.35, 1], [9, .5]], fov=36, clear=4, cam=dict(keys=[[0, [14.6, -9.5, 3.4], [7.2, 2.0, .4]], [6.2, [14.4, -7.4, 2.5], [10.6, 1.5, .5]]], shake=.35), music="tense", hush=[[6.4, 99]], **B(45, **CH(30, 45)))
S("b120", 4.7, data="final_120.bin", street=0, t0=11.0, fov=40, clear=4.5, cam=dict(pos=[13.7, -7.6, 2.7], at=[10.8, 1.6, .5], shake=.3), music="fast", points=dict(hit=-5, goal=10), pointsize=46, bonk=.6, **B(120, **CH(45, 120)))
S("yard120", 6.0, data="yard_120.bin", yard=1, cols=6, t0=0, speed=[[99, .75]], fov=36, shadow=60, fog=120, cam=dict(keys=[[0, [70, -46, 16], [58, -30, 0]], [6.0, [100, -100, 56], [62, -38, 0]]], shake=0), music="fast", points=dict(hit=-5, goal=10), pointsize=26, bonk=.26, bonkgap=1, crash=.8, **B(120, **CH(120, 120)))
# ---- the exam: batch 250 on a five-lane street it never practised on. 28 of these 32 make it at the first try.
X = dict(data="exam.bin", street=0, pop=0)
S("exam", 3.7, **X, t0=0, fov=38, clear=4, cam=dict(keys=[[0, [15.6, -8.4, 3.9], [4, 1.2, .3]], [3.7, [14.6, -8.0, 3.4], [4.4, 1.0, .3]]]), music="tense", fresh=1, quiet=.8, count=[250, 250], label="BATCH", text=[T(.5, "FINAL EXAM: A STREET HE HAS NEVER SEEN", y=650, size=44, c=YEL)])
S("waits", 2.9, **X, t0=3.6, fov=30, clear=3.4, cam=dict(follow=4, lock=[1, 1, .2], pos=[4.4, -1.5, .95], at=[0, .2, .52], shake=0), music="tense", quiet=1, steps=.8, count=[250, 250], label="BATCH", text=[T(.5, "HE WAITS.", y=650, size=50)])
S("goes", 4.8, **X, t0=6.4, fov=34, clear=3.6, cam=dict(follow=4, lock=[1, 1, .2], pos=[2.6, -7.4, 1.7], at=[.4, .6, .45], shake=.2), music="tense", quiet=1, steps=.9, count=[250, 250], label="BATCH", text=[T(.35, "HE GOES.", y=650, size=50, end=2.2)])
S("nearly", 4.5, **X, t0=11.1, fov=36, clear=3.6, cam=dict(keys=[[0, [14.9, -5.4, 1.9], [10.4, .4, .5]], [4.5, [15.2, -4.4, 1.6], [12.2, .8, .5]]], shake=.3), music="tense", quiet=1, points=dict(hit=-5, goal=10), pointsize=48, bonk=.7, count=[250, 250], label="BATCH", text=[T(1.0, "ONE. MORE. LANE.", y=650, size=50, end=2.9)], sfx=[["coin", t, .3] for t in (3.3, 3.42, 3.55, 3.7, 3.9, 4.1)])
S("shop", 4.6, data="fear_42.bin", street=0, only=[1, 26, 19], shift=[15.5, .1], won=0, bowl=1, t0=3, fov=34, clear=9, cam=dict(keys=[[0, [15.2, -4.6, 1.3], [14.8, .3, .85]], [4.6, [15.15, -3.9, 1.15], [14.75, .3, .8]]]), music="fast", fresh=1, pop=0,
  text=[T(.15, "KOSHARY!", y=630, size=96, c=YEL)], sfx=[["ulu", .1, .7], ["coin", .1, .6], ["crowd", .3, .5]])
S("judges2", say=[("judges2", 0, .6), ("judges2", 1, "+0.6"), ("judges2", 2, "+0.9"), ("judges2", 3, "+0.6")], tail=.7, **B1, only=[-1], t0=6, fov=29, clear=9, cam=dict(pos=[3.6, 6.2, 1.75], at=[-2.4, 5.6, 1.1]), scores=[10, 10, 3], quiet=.2, music=None,
  cards=lambda e: [e.t("judges2", 0, plus=-.12), e.t("judges2", 1, plus=-.12), e.t("judges2", 2, "three", -.12)], sfx=lambda e: [["pop", e.t("judges2", 0, plus=-.1), .5], ["pop", e.t("judges2", 1, plus=-.1), .5], ["pop", e.t("judges2", 2, "three", -.1), .5]])
HOME = dict(data="fear_42.bin", street=0, only=[19], turn=1, shift=[13.2, 2.4], won=0, bowl=1, pop=0)
S("problem2", say=[("home", 0, 1.5)], tail=.5, **HOME, dread=1.3, t0=3, fov=24, clear=9, cam=dict(keys=[[0, [10.6, -.5, 1.0], [14.3, .15, .62]], [4, [11.6, -.35, .95], [14.3, .15, .64]]]), music="lazy", fresh=1, hush=[[1.25, 99]], quiet=.5)
S("home", 5.6, say=[("home", 1, .7)], **HOME, dread=0, t0=6.4, fov=46, clear=2.6, cam=dict(pos=[16.4, .5, 1.62], at=[4, .3, .25]), noshop=1, music=None, quiet=1.4, black=3.5, sfx=[["microbus", 2.2, .5], [D + "/voice/a_ramses.mp3", 2.5, .45, 1.5], ["bonk", 4.0, .95], ["whistle", 4.06, .5], ["thud", 5.0, .6]])
