"""Vertical reels (1080x1920) cut from episode 1. Not a crop: the same filmed training, shot again with a vertical camera.

python reels.py <folder with data/ and voice/>  ->  reel_loophole.json, reel_pavement.json, reel_walk.json, reel_story.json (and .srt)
Everything important stays out of the top and bottom of the frame, where the apps put their buttons.
"""
import math, re, sys, os
from cutter import Edit, out_of_the_way
from cairo_lines import LINES
D = sys.argv[1]
RED, YEL, GRN = "#ff5a45", "#ffd12b", "#5ee06a"
# text that starts before zero is already there in the first frame, which apps like to use as the cover
T = lambda t, s, **k: dict(t=round(t, 2), s=s, **{"y": 300, "size": 62, **k})
tall = lambda fov, k=1.5: round(math.degrees(2 * math.atan(k * math.tan(math.radians(fov / 2)))), 1)      # a tall frame needs a wider lens


class Reel(Edit):
    def __init__(self): super().__init__(D + "/voice", LINES)
    def shot(self, name, dur=None, say=(), wide=1.5, **k):
        k["fov"] = tall(k.get("fov", 38), wide); s = super().shot(name, dur, say, **k); subs = []; s["size"] = [1080, 1920]
        for id, n, _ in say:
            p, at = self.phrases(id)[n], self.at[id, n]; W = [(m.group(), p["chars"][m.start()] - p["a"] + at) for m in re.finditer(r"\S+", p["text"])]; end = at + p["b0"] - p["a"]
            words = [dict(s=w.upper().rstrip(",") if not w.endswith("...") else w.upper(), t=round(t, 3), e=round(W[i + 1][1] if i + 1 < len(W) else end, 3)) for i, (w, t) in enumerate(W)]; group = []
            for i, (w, q) in enumerate(zip(W, words)):
                group.append(q); last = i + 1 == len(W)
                if last or len(group) >= 4 or sum(len(x["s"]) for x in group) > 17 or (w[0][-1] in ".,!?" and len(group) >= 2):
                    subs.append(dict(t=group[0]["t"] - .03, end=round((words[i + 1]["t"] - .03) if not last else end + .25, 3), words=group)); group = []
        for a, b in zip(subs, subs[1:]): a["end"] = min(a["end"], b["t"])
        s["subs"] = subs; return s


ROOF = dict(roof=1, grid=[10, 1.9, 2, -9, -6], recenter=1, shadow=14, music="lazy", city=.4)
B1, X = dict(data="fear_1.bin", street=1), dict(data="exam.bin", street=0, pop=0)
CARE, NOPA = dict(data="care_18.bin", street=0), dict(data="nopave_24.bin", street=0)
B = lambda n, **k: dict(count=[n, n], label="BATCH", **k)
JUDGE = dict(**B1, only=[-1], t0=6, fov=29, wide=1.25, clear=9, cam=dict(pos=[3.6, 6.2, 1.75], at=[-2.4, 5.6, 1.25]))
cards = lambda id, third: dict(cards=lambda e: [e.t(id, 0, plus=-.12), e.t(id, 1, plus=-.12), e.t(id, 2, third, -.12)], sfx=lambda e: [["pop", e.t(id, k, w, -.1), .5] for k, w in ((0, None), (1, None), (2, third))])


def loophole():
    E = Reel(); S = E.shot
    S("rule1", say=[("fear", 0, .1)], tail=.2, data="fear_8.bin", street=0, t0=.75, fov=40, clear=6.5, cam=dict(pos=[9.6, -6.5, 3.0], at=[.3, .9, .9], shake=.3), music="main", points=dict(hit=-12), pointsize=60, nobonk=1, crash=.45,
      text=[T(-.3, "I TOLD AN AI:", y=250, size=66), T(-.3, "DON'T GET HIT\nBY A CAR", y=360, size=84, c=YEL)])
    S("kerb", say=[("fear", 1, .15), ("fear", 2, "+0.6"), ("fear", 3, "+0.6")], tail=.6, data="fear_42.bin", street=0, t0=1.2, fov=38, clear=5, cam=dict(keys=[[0, [1.7, -8.6, 1.9], [-.8, 1.5, .8]], [4, [1.7, -8.6, 1.9], [-.8, 1.5, .8]], [9.5, [1.5, -6.0, 1.3], [-.9, 1.5, .75]]]), music="lazy", hush=[[3.5, 99]], **B(42),
      text=lambda e: [T(e.t("fear", 1, "nobody"), "HIT: 0", y=300, size=74, c=GRN), T(e.t("fear", 2), "CROSSED: 0", y=390, size=74, c=RED)], sfx=lambda e: [["crickets", e.end("fear", 2), .45]])
    S("cat", 8.7, say=[("cat", 0, .3), ("cat", 1, "+0.5"), ("cat", 2, "+2.0")], data="fear_42.bin", street=0, t0=4.1, fov=27, wide=1.25, clear=6.5, stare="cat", cat=[-.8, 9.2, 13.7, 9.2, 5.0, 9.6], cam=dict(keys=[[0, [-2.7, -.6, 1.75], [.2, 9.2, .5]], [1.2, [-2.7, -.6, 1.75], [.6, 9.2, .5]], [5.6, [1.6, 2.6, 1.75], [12.8, 9.2, .5]]], sway=0), music="lazy", quiet=.6)
    return E


def pavement():
    E = Reel(); S = E.shot
    S("prize", say=[("prize", 0, .1)], tail=.2, data="care_18.bin", street=0, only=[-1], t0=2, fov=32, wide=1.35, clear=9, cam=dict(keys=[[0, [11.2, -.6, 1.9], [16.2, .1, 1.95]], [4.2, [12.0, -.4, 1.8], [16.2, .1, 1.95]]]), music="main", quiet=.4,
      text=[T(-.3, "I GAVE AN AI", y=250, size=66), T(-.3, "ONE GOAL: KOSHARY", y=335, size=70, c=YEL), T(1.3, "+12 POINTS", y=420, size=66, c=GRN)], sfx=[["coin", 1.3, .6], ["coin", 1.5, .5]])
    S("tea", say=[("prize", 2, 1.6)], tail=.5, **CARE, t0=.6, speed=[[99, 2.3]], fov=42, clear=7, cam=dict(pos=[3.4, -3.4, 1.6], at=[-3.6, .5, .9]), music="main", hush=[[1.5, 99]], sfx=[["scratch", 1.45, .5]], **B(18))
    S("rule3", say=[("rule3", 0, .1), ("rule3", 1, "+0.25")], tail=.2, **NOPA, t0=.0, speed=[[99, .22]], pop=0, fov=36, clear=8, cam=dict(pos=[5.0, -4.0, 1.8], at=[-1.0, .6, .8]), music="main", quiet=.4,
      text=[T(1.6, "PAVEMENT: LOSE POINTS\nEVERY SECOND", y=320, size=52, c=RED)])
    S("onebus", 6.7, say=[("rule3", 2, .05), ("rule3", 3, "+1.7")], **NOPA, t0=0.05, speed=[[2.45, .86], [1.6, .6], [9, 1]], pop=0, fov=42, clear=5, cam=dict(pos=[9.2, -4.6, 3.0], at=[.4, .5, .9], shake=.3), music="main", hush=[[2.42, 99]], bonk=1.0, **B(24))
    S("middle", 9.4, **NOPA, t0=5.4, fov=42, clear=3.6, cam=dict(keys=[[0, [-2.0, -9.0, 3.6], [3.2, 1.5, .8]], [4, [-1.6, -8.0, 2.9], [3.0, 1.5, .8]], [9.4, [-.4, -6.0, 2.0], [2.9, 1.2, .8]]]), music=None, **B(24),
      text=[T(.5, "WAIT.", y=930, size=84, end=2.0), T(2.2, "TECHNICALLY...", y=890, size=74, c=YEL, end=5.6), T(3.4, "NOT THE PAVEMENT.", y=975, size=66, c=YEL, end=5.6), T(6.2, "(ALSO EXACTLY HOW YOU\nCROSS A STREET IN CAIRO)", y=930, size=50)], sfx=[["crickets", .4, .5], ["horn", 4.2, .2], ["horn", 7.6, .2]])
    return E


def walk():
    E = Reel(); S = E.shot; LEGS = {**ROOF, "data": "walk_0001.bin", "speed": [[99, .85]], "fov": 32}; W6 = {**ROOF, "data": "walk_0600.bin"}
    S("legs", say=[("legs", 1, .1), ("legs", 2, "+0.1"), ("legs", 3, "+0.1")], tail=.3, **LEGS, only=[45], cam=dict(pos=[3.4, .9, .85], at=[.75, 1.85, .5], shake=0), text=[T(-.3, "AI LEARNS TO WALK", y=290, size=72, c=YEL)])
    S("roof", say=[("roof", 0, .1), ("roof", 1, "+0.15"), ("roof", 2, "+0.9")], tail=.6, **ROOF, data="walk_0001.bin", t0=.0, speed=[[99, .6]], fov=42, cam=dict(keys=[[0, [-9.5, -12.5, 6.4], [.5, .5, .2]], [8, [-7.4, -10.8, 4.2], [.5, .5, .3]]]), live=1, **B(1))
    S("sheep", say=[("sheep", 0, .25), ("sheep", 1, "+0.4")], tail=.6, **ROOF, data="walk_0001.bin", t0=1, speed=[[99, .8]], fov=27, wide=1.4, cam=dict(pos=[5.9, 1.4, 1.4], at=[9.4, 4.2, .8]), sfx=lambda e: [["baa", e.end("sheep", 1, .1), .5]])
    S("still", say=[("still", 0, .2), ("still", 1, "+0.4")], tail=.5, **ROOF, data="walk_0042.bin", t0=0, speed=[[99, .5]], fov=42, cam=dict(keys=[[0, [-9, -11.5, 4.8], [.5, .5, .5]], [11, [-7.4, -9, 2.4], [.5, .5, .6]]]), live=1, hush=[[6.2, 99]], sfx=lambda e: [["crickets", e.t("still", 1, plus=.2), .5]], **B(42))
    S("day", say=[("day", 0, .5)], tail=.9, **{**ROOF, "music": None}, data="walk_0230.bin", t0=0, speed=[[99, .8]], fov=30, cam=dict(keys=[[0, [7.3, -10.0, 1.0], [8.0, -4, .75]], [5, [7.7, -8.2, .8], [8.05, -5, .68]]]), sfx=[["crickets", 0, .5]], live=1, **B(230))
    S("feet", say=[("walks", 0, .3)], tail=.3, **{**W6, "music": None}, t0=.7, fov=30, wide=1.2, cam=dict(follow=54, lock=[1, 1, 0], pos=[-1.5, -.9, .4], at=[0, -.05, .3], sway=0), only=[54], steps=.9)
    S("walks", say=[("walks", 1, .1)], tail=1.7, **{**W6, "music": "fast"}, t0=3.2, only=out_of_the_way(D + "/data/walk_0600.bin", ROOF["grid"], 54, 3.2, 3, [.7, -3.1]), fov=32, wide=1.35, cam=dict(follow=54, lock=[1, 1, .3], pos=[.7, -3.1, .8], at=[.05, 0, .5]), steps=.8)
    S("nine", say=[("walks", 2, .1)], tail=.3, **{**W6, "music": "fast"}, t0=0, speed=[[99, 1.2]], fov=42, cam=dict(keys=[[0, [-9, -12, 4.4], [.5, .8, .5]], [6, [-7.2, -11.5, 3.2], [.7, .8, .6]]]), live=1, **B(600))
    return E


def story():
    E = Reel(); S = E.shot; FEAR = dict(data="fear_12.bin", street=1)
    S("hamada", say=[("open", 0, .1), ("open", 1, "+0.15")], tail=.15, **FEAR, only=[39], t0=1.6, fov=25, wide=1.3, cam=dict(pos=[2.7, .2, 1.0], at=[-1.0, .08, .66]), music="lazy", quiet=.25, clear=7, pop=0, text=[T(-.3, "AI LEARNS TO", y=235, size=58), T(-.3, "CROSS THE STREET\nIN CAIRO", y=335, size=72, c=YEL)])
    S("problem", say=[("problem", 1, .1)], tail=.5, **B1, only=[-1], t0=2.6, fov=42, clear=4, cam=dict(keys=[[0, [-3.0, -9, 4.5], [10, 2, .8]], [4.6, [-3.0, -15, 8.5], [8.0, 3, .4]]]), music="lazy", hush=[[2.4, 99]], quiet=1)
    E.phrases("brain"); P = E.phrases("brain"); HIT = round(.1 + P[4]["b0"] - P[4]["a"] - .03, 2)
    S("bus", HIT + 1.9, say=[("brain", 4, .1)], **B1, t0=round(4.04 - .85 * HIT, 3), speed=[[HIT, .85], [1.9, .5], [9, 1]], fov=42, wide=1.3, clear=6.5, cam=dict(pos=[9.4, .9, 2.8], at=[0, .3, 1.1], shake=.3), music="main", hush=[[HIT, 99]], bonk=1.0, **B(1))
    S("judges", say=[("judges", 0, .3), ("judges", 1, "+0.2"), ("judges", 2, "+0.3")], tail=.4, **JUDGE, scores=[9, 8, 2], quiet=.2, **cards("judges", "two"))
    S("heart", 7.7, crash=.8, say=[("prize", 1, 1.6)], data="final_45.bin", street=0, t0=9.3, speed=[[5.35, 1], [9, .5]], fov=38, clear=4, cam=dict(keys=[[0, [14.6, -9.0, 3.6], [7.6, 2.0, .6]], [5.2, [14.4, -7.0, 2.6], [10.9, 1.5, .7]]], shake=.35), music="tense", hush=[[5.4, 99]], bonk=1.0, live=1, **B(45))
    S("goes", 4.4, **X, t0=6.8, fov=36, clear=3.6, cam=dict(follow=4, lock=[1, 1, .2], pos=[2.2, -7.0, 1.9], at=[.5, .7, .7], shake=.2), music="tense", quiet=1, steps=.9, text=[T(.2, "FINAL EXAM", y=300, size=74, c=YEL), T(.6, "(A STREET HE HAS NEVER SEEN)", y=370, size=40)], **B(250))
    S("nearly", 4.5, **X, t0=11.1, fov=38, clear=3.6, cam=dict(keys=[[0, [14.9, -5.4, 2.1], [10.8, .6, .7]], [4.5, [15.2, -4.4, 1.8], [12.4, .9, .7]]], shake=.3), music="tense", quiet=1, points=dict(hit=-5, goal=10), pointsize=48, bonk=.7, text=[T(.6, "ONE. MORE. LANE.", y=930, size=72, end=2.9)], sfx=[["coin", t, .3] for t in (3.3, 3.42, 3.55, 3.7, 3.9, 4.1)], **B(250))
    S("shop", 3.2, data="fear_42.bin", street=0, only=[1, 26, 19], shift=[15.5, .1], won=0, bowl=1, t0=3, fov=34, wide=1.35, clear=9, cam=dict(keys=[[0, [14.7, -4.7, 1.45], [15.5, .3, .95]], [3.2, [14.7, -4.1, 1.3], [15.45, .3, .9]]]), music="fast", fresh=1, pop=0, text=[T(.1, "KOSHARY!", y=930, size=120, c=YEL)], sfx=[["ulu", .1, .7], ["coin", .1, .6], ["crowd", .3, .5]])
    HOME = dict(data="fear_42.bin", street=0, only=[19], turn=1, shift=[13.2, 2.4], won=0, bowl=1, pop=0)
    S("problem2", say=[("home", 0, .8)], tail=.3, **HOME, dread=.7, t0=3, fov=24, wide=1.35, clear=9, cam=dict(keys=[[0, [10.8, -.5, 1.0], [14.3, .15, .72]], [3.2, [11.6, -.35, .95], [14.3, .15, .72]]]), music="lazy", fresh=1, hush=[[.7, 99]], quiet=.5)
    S("home", 4.6, say=[("home", 1, .4)], **HOME, dread=0, t0=6.4, fov=46, wide=1.35, clear=2.6, cam=dict(pos=[16.4, .5, 1.62], at=[4, .3, .4]), noshop=1, music=None, quiet=1.4, black=3.2, sfx=[["microbus", 1.9, .5], [D + "/voice/a_ramses.mp3", 2.2, .45, 1.5], ["bonk", 3.7, .95], ["whistle", 3.76, .5]])
    return E


if __name__ == "__main__":
    for f in (loophole, pavement, walk, story): print(f.__name__, end=": "); f().save(f"{D}/reel_{f.__name__}.json")
