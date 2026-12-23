"""The episode as five numbered shorts (1080x1920). Each one stands on its own.

python parts.py <folder with data/ and voice/>  ->  part_1.json ... part_5.json (and .srt)

Every part has the same skeleton, because someone will meet part 4 first:
  1. "Part 4. This is Hamada. Hamada wants koshary. And there is one small problem."   the same words every time
  2. a few seconds on what has happened so far
  3. ONE problem, ONE payoff
  4. a look at the next part
The set-up lines are spoken faster than in the long video (SETUP). Punchlines are sped up less (SLOW), and the silence around
them is written into the shots, so it does not shrink with the voice.
"""
import json, os, re, subprocess, sys
from cutter import out_of_the_way, voice
from cairo_lines import LINES
from reels import Reel, T, D, RED, YEL, GRN, ROOF, X, B1, CARE, NOPA, B, JUDGE, cards

SETUP = 1.25                                                            # 150 words a minute becomes about 190
SLOW = {("open", 2): 1.15, ("open", 3): 1.08, ("problem", 1): 1.14, ("city", 1): 1.14, ("city", 3): 1.1, ("brain", 4): 1.15, ("judges", 2): 1.1, ("judges", 3): 1.15, ("legs", 3): 1.12, ("roof", 2): 1.0,
        ("still", 1): 1.1, ("day", 0): 1.1, ("walks", 0): 1.1, ("walks", 1): 1.05, ("yard", 4): 1.15, ("fear", 2): 1.06, ("fear", 3): 1.14, ("cat", 0): 1.05, ("cat", 1): 1.0, ("prize", 1): 1.12, ("prize", 2): 1.15,
        ("rule3", 2): 1.15, ("rule3", 3): 1.05, ("judges2", 0): 1.1, ("judges2", 1): 1.1, ("judges2", 2): 1.06, ("judges2", 3): 1.12, ("home", 0): 1.12, ("home", 1): 1.05, ("sheep", 1): 1.05}
# a few words lifted out of a longer line, to remind people of an earlier part: name -> (line, phrase, words)
BITS = dict(hit=("fear", 0, "Getting hit costs points."), stay=("fear", 2, "Nobody went anywhere,"), one=("problem", 1, "And there is one..."), small=("problem", 1, "small..."), prob=("problem", 1, "problem."),
            many=("yard", 1, "Seven hundred and sixty-eight Hamadas,"),
            look=("fear", 1, "And look!"), zero=("fear", 1, "nobody got hit!"), worth=("prize", 0, "Koshary is now worth a fortune."), yes=("rule3", 2, "Yes!"))
BENCH = {**JUDGE, "wide": 1.5, "cam": dict(pos=[3.9, 6.1, 1.75], at=[-2.4, 5.95, 1.3])}                     # all three judges in a narrow frame
FAST = D + "/fast"; os.makedirs(FAST, exist_ok=True)


def faster(src, rate):
    """The same recording, spoken faster at the same pitch."""
    out = f"{FAST}/{os.path.basename(src).split('.')[0]}_{round(rate * 100)}.wav"
    if not os.path.exists(out): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"rubberband=tempo={rate}:pitchq=quality", "-ar", "48000", "-ac", "1", out], check=True)
    return out


def part_number(n):
    """'Part' and the number, from one recording of 'Part... 1. 2. 3. 4. 5.', closed up."""
    cuts = [None, (1.13, 1.50), (2.14, 2.70), (2.97, 3.48), (3.815, 4.235), (4.235, 4.80)][n]; out = f"{FAST}/part_{n}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/voice/part.mp3", "-filter_complex",
                    f"[0]atrim=0:0.245,asetpts=PTS-STARTPTS,afade=t=out:st=0.215:d=0.03,apad=pad_dur=0.05[a];[0]atrim={cuts[0]}:{cuts[1]},asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1,rubberband=tempo=1.08[o]", "-map", "[o]", "-ar", "48000", "-ac", "1", out], check=True)
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    text = f"Part {n}."; return [dict(file=out, a=0, b=end, a0=0, b0=end - .05, text=text, chars=[end * i / len(text) for i in range(len(text))])]


class Part(Reel):
    def __init__(self, n): super().__init__(); self.n = n
    def phrases(self, id):
        if id not in self.p:
            if id == "part": self.p[id] = part_number(self.n)
            elif id in BITS:
                line, k, words = BITS[id]; p = dict(voice.line(self.dir, line, self.lines[line])[k]); i = p["text"].index(words); j = i + len(words)
                a, z = p["chars"][i], p["chars"][j] if j < len(p["chars"]) else p["b0"]; quiet = voice.silences(p["file"])[0]
                a = next((y for x, y in quiet if x <= a + .1 and a - .05 <= y < a + .8), a)            # start after the breath before the words, end at the one after
                z = next((x for x, y in quiet if a + .25 < x < z + .2), z)
                p.update(text=words.rstrip(","), a=a - .03, a0=a, b0=z, b=z + .06, chars=[max(a, min(z, c)) for c in p["chars"][i:j]]); self.p[id] = [self.rate(p, SLOW.get(id, 1.18))]
            else: self.p[id] = [self.rate(p, SLOW.get((id, k), SETUP)) for k, p in enumerate(super().phrases(id))]
        return self.p[id]
    def rate(self, p, r):
        return dict(p, file=faster(p["file"], r), chars=[c / r for c in p["chars"]], **{k: p[k] / r for k in ("a", "b", "a0", "b0")})
    def shot(self, name, dur=None, say=(), pill=1, next=None, **k):
        text = k.pop("text", [])
        def words(e):
            t = list(text(e) if callable(text) else text)
            if pill: t.append(T(-.3, f"PART {self.n}/5", x=618, y=176, size=32, pill=1, pop=0))
            return t
        s = super().shot(name, dur, say, text=words, **k)
        if say and say[0][0] == "part": s["subs"] = [q for q in s["subs"] if not q["words"][0]["s"].startswith("PART")]       # the title already says it
        return s

    # ---- the pieces every part shares
    def hook(self, title, **k):
        """Part N. This is Hamada. Hamada wants koshary."""
        k = {**dict(data="fear_12.bin", street=1, only=[39], t0=1.6, fov=25, wide=1.3, cam=dict(pos=[2.7, .2, 1.0], at=[-1.0, .08, .66]), clear=7, pop=0), **k}
        self.shot("hook", say=[("part", 0, .05), ("open", 0, "+0.12"), ("open", 1, "+0.02")], tail=.12, music="lazy", quiet=.25, pill=0, **k,
                  text=lambda e: [T(-.3, f"PART {self.n}", y=255, size=128, c=YEL), T(-.3, title, y=372, size=60), T(e.t("open", 1, "koshary", -.25), "(IT'S FOOD)", y=1040, size=48)])
    def problem(self, metres=False):
        """And there is one... small... problem. Then the road, and nobody says anything."""
        say = [("one", 0, .05), ("small", 0, "+0.2"), ("prob", 0, "+0.22")]; t0 = 0
        if metres: say, t0 = [("problem", 0, .08), ("one", 0, "+0.1"), ("small", 0, "+0.42"), ("prob", 0, "+0.5")], 1.5
        self.shot("problem", say=say, tail=1.35 if metres else 1.0, **B1, only=[-1], t0=2.0, fov=42, clear=4, cam=dict(keys=[[0, [-3.0, -7, 3.6], [11, 1, .9]], [t0 + .5, [-3.0, -8, 4.0], [10, 1.5, .8]], [t0 + 3.6, [-3.0, -15, 8.5], [8.0, 3, .4]]]), music="lazy", quiet=1,
                  hush=lambda e: [[e.t("small", 0), 99]], text=lambda e: [T(e.t("prob", 0), "CAN AN AI CROSS\nA STREET IN CAIRO?", y=300, size=62, c=YEL)],
                  sfx=lambda e: [["microbus", e.end("prob", 0, -.1), .55], [D + "/voice/a_ramses.mp3", e.end("prob", 0, .12), .5, 1.0]])
    def after(self, line, **k):
        """What the next part is about, over a glimpse of it."""
        self.shot("next", 2.6, **{**dict(music="fast", fresh=1), **k}, text=[T(.1, f"PART {self.n + 1}", y=270, size=96, c=YEL), T(.45, line, y=372, size=54)], sfx=[["boom", 0, .5]], pill=0)


def part1():
    E = Part(1); S = E.shot
    E.hook("THE FIRST TRY")
    E.problem(metres=True)
    S("lanes", say=[("city", 0, .08), ("city", 1, "+0.25")], tail=.5, **B1, only=[-1], t0=5, fov=30, wide=1.6, clear=4.5, cam=dict(pos=[6.4, 26, 3.4], at=[6.4, 0, 1.6], ear=20), music="main", quiet=1.2)
    S("light", say=[("city", 2, .1), ("city", 3, "+0.55")], tail=.75, **B1, only=[-1], t0=7, fov=26, wide=1.3, clear=6, cam=dict(keys=[[0, [8.0, 10.6, 2.0], [13.4, 7.0, 4.1]], [1.2, [8.0, 10.6, 2.0], [13.4, 7.0, 4.1]], [1.75, [8.0, 10.6, 2.0], [13.5, 6.9, 3.0]]]), music="main", quiet=.6)
    S("brain", say=[("brain", 0, .08), ("brain", 1, "+0.12"), ("brain", 2, "+0.3")], tail=.4, **B1, only=[44], t0=0, speed=[[99, .28]], pop=0, fov=30, wide=1.3, cam=dict(pos=[4.2, .6, 1.3], at=[-.6, .2, .8]), music="main", quiet=.3, clear=9)
    P = E.phrases("brain"); HIT = round(.06 + P[4]["b0"] - P[4]["a"] - .03, 2)
    S("bus", HIT + 2.4, say=[("brain", 4, .06)], **B1, t0=round(4.04 - .85 * HIT, 3), speed=[[HIT, .85], [1.9, .5], [9, 1]], fov=42, wide=1.3, clear=6.5, cam=dict(pos=[9.4, .9, 2.8], at=[0, .3, 1.1], shake=.3), music="main", hush=[[HIT, 99]], bonk=1.0, **B(1))
    S("judges", say=[("judges", 0, .45), ("judges", 1, "+0.3"), ("judges", 2, "+0.45"), ("judges", 3, "+0.55")], tail=.5, **BENCH, scores=[9, 8, 2], quiet=.2, **cards("judges", "two"))
    E.after("FIRST, HE NEEDS LEGS\nTHAT WORK", **{**ROOF, "music": "lazy"}, data="walk_0001.bin", t0=0, speed=[[99, .8]], fov=40, cam=dict(keys=[[0, [-8.4, -11, 5.0], [.5, .5, .2]], [3, [-7.4, -10, 4.2], [.5, .5, .2]]]))
    return E


def part2():
    E = Part(2); S = E.shot; W1, W6 = {**ROOF, "data": "walk_0001.bin"}, {**ROOF, "data": "walk_0600.bin"}
    E.hook("HE CAN'T WALK")
    E.problem()
    S("backup", say=[("legs", 0, .1)], tail=.3, **W1, speed=[[99, .85]], fov=32, wide=1.45, only=[39], cam=dict(pos=[9.3, -3.9, 1.3], at=[8.0, .3, .75], shake=0))
    S("legs", say=[("legs", 1, .05), ("legs", 2, "+0.08"), ("legs", 3, "+0.2")], tail=.5, **W1, speed=[[99, .85]], fov=32, only=[45], cam=dict(pos=[3.4, .9, .85], at=[.75, 1.85, .5], shake=0),
      text=lambda e: [T(e.t("legs", 1), "2 LEGS", y=275, size=70), T(e.t("legs", 2), "6 MOTORS", y=355, size=70), T(e.t("legs", 3, "no idea"), "0 IDEAS", y=435, size=70, c=YEL)])
    S("roof", say=[("roof", 0, .08), ("roof", 1, "+0.1"), ("roof", 2, "+1.3")], tail=.8, **W1, t0=.0, speed=[[99, .6]], fov=42, cam=dict(keys=[[0, [-9.5, -12.5, 6.4], [.5, .5, .2]], [8, [-7.4, -10.8, 4.2], [.5, .5, .3]]]), live=1, **B(1),
      hush=lambda e: [[e.end("roof", 1, .1), 99]])
    S("still", say=[("still", 0, .1), ("still", 1, "+0.6")], tail=.7, **ROOF, data="walk_0042.bin", t0=0, speed=[[99, .5]], fov=42, cam=dict(keys=[[0, [-9, -11.5, 4.8], [.5, .5, .5]], [9, [-7.4, -9, 2.4], [.5, .5, .6]]]), live=1, hush=lambda e: [[e.end("still", 0), 99]], sfx=lambda e: [["crickets", e.end("still", 0, .1), .5]], **B(42),
      text=lambda e: [T(e.t("still", 0), "FALLING OVER: LOSE POINTS", y=290, size=52, c=RED, end=e.end("still", 0))])
    S("day", say=[("day", 0, .8)], tail=1.0, **{**ROOF, "music": None}, data="walk_0230.bin", t0=0, speed=[[99, .8]], fov=30, cam=dict(keys=[[0, [7.3, -10.0, 1.0], [8.0, -4, .75]], [5, [7.7, -8.2, .8], [8.05, -5, .68]]]), sfx=[["crickets", 0, .5]], live=1, **B(230))
    S("feet", say=[("walks", 0, .25)], tail=.45, **{**W6, "music": None}, t0=.7, fov=30, wide=1.2, cam=dict(follow=54, lock=[1, 1, 0], pos=[-1.5, -.9, .4], at=[0, -.05, .3], sway=0), only=[54], steps=.9)
    S("walks", say=[("walks", 1, .08)], tail=2.4, **{**W6, "music": "fast"}, t0=3.2, only=out_of_the_way(D + "/data/walk_0600.bin", ROOF["grid"], 54, 3.2, 3.4, [.7, -3.1]), fov=32, wide=1.35, cam=dict(follow=54, lock=[1, 1, .3], pos=[.7, -3.1, .8], at=[.05, 0, .5]), steps=.8, **B(600))
    E.after("NOW HE MEETS\nTHE TRAFFIC", **B1, t0=2.6, fov=40, clear=5.5, cam=dict(pos=[9.4, .9, 2.8], at=[0, .3, 1.1], shake=.3), nobonk=1)
    return E


def part3():
    E = Part(3); S = E.shot; YARD = [[0, [12, -13, 6.5], [24, 1, 0]], [.6, [14, -20, 10], [27, -3, 0]], [4.3, [22, -112, 60], [62, -36, 0]]]
    E.hook("DON'T GET HIT")
    E.problem()
    S("back", say=[("yard", 0, .08)], tail=.3, **B1, t0=8, fov=42, clear=4, cam=dict(pos=[-2.6, -11, 5.2], at=[5.5, 3, .6]), music="main", fresh=1, text=[T(.1, "SO FAR:", y=275, size=56), T(.35, "HE CAN WALK", y=350, size=72, c=GRN)])
    S("yard", say=[("many", 0, .05), ("yard", 2, "+0.1")], tail=.3, data="yard_1.bin", yard=1, cols=6, t0=0, speed=[[99, .6]], fov=40, shadow=60, fog=120, cam=dict(keys=YARD, shake=0), music="main", bonk=.34, bonkgap=1, crash=.5, **B(1))
    S("learn", crash=.6, say=[("yard", 3, .05), ("yard", 4, "+0.6")], tail=.4, data="nopave_18.bin", street=1, t0=3.55, speed=[[2.3, .85], [1.0, .5], [9, .8]], fov=38, wide=1.4, clear=6, cam=dict(pos=[10.5, 6.5, 2.8], at=[1.2, .8, 1.0], shake=.3), music="main")
    S("rule1", say=[("fear", 0, .1)], tail=.25, data="fear_8.bin", street=0, t0=.75, fov=40, clear=6.5, cam=dict(pos=[9.6, -6.5, 3.0], at=[.3, .9, .9], shake=.3), music="main", points=dict(hit=-12), pointsize=60, nobonk=1, crash=.45,
      text=[T(.1, "RULE 1", y=265, size=84, c=YEL), T(.6, "GETTING HIT: -12 POINTS", y=355, size=54)])
    S("kerb", say=[("fear", 1, .1), ("fear", 2, "+0.9"), ("fear", 3, "+0.9")], tail=.8, data="fear_42.bin", street=0, t0=1.2, fov=38, clear=5, cam=dict(keys=[[0, [1.7, -8.6, 1.9], [-.8, 1.5, .8]], [3.2, [1.7, -8.6, 1.9], [-.8, 1.5, .8]], [9.5, [1.5, -6.0, 1.3], [-.9, 1.5, .75]]]), music="lazy", hush=lambda e: [[e.end("fear", 1, .1), 99]], **B(42),
      text=lambda e: [T(e.t("fear", 1, "nobody"), "HIT: 0", y=290, size=78, c=GRN), T(e.t("fear", 2), "CROSSED: 0", y=385, size=78, c=RED)], sfx=lambda e: [["crickets", e.end("fear", 1, .25), .45]])
    S("cat", 7.9, say=[("cat", 0, .3), ("cat", 1, "+0.5")], data="fear_42.bin", street=0, t0=4.1, fov=27, wide=1.25, clear=6.5, stare="cat", cat=[-.8, 9.2, 13.7, 9.2, 4.6, 9.2], cam=dict(keys=[[0, [-2.7, -.6, 1.75], [.4, 9.2, .5]], [.5, [-2.7, -.6, 1.75], [1.2, 9.2, .5]], [4.7, [1.6, 2.6, 1.75], [12.9, 9.2, .5]]], sway=0), music="lazy", quiet=.6,
      text=[T(4.3, "HOURS OF TRAINING: 0", y=300, size=60, c=YEL)])
    E.after("I MAKE HIM\nWANT IT MORE", data="care_18.bin", street=0, only=[-1], t0=2, fov=32, wide=1.35, clear=9, cam=dict(keys=[[0, [11.2, -.6, 1.9], [16.2, .1, 1.95]], [3, [12.0, -.4, 1.8], [16.2, .1, 1.95]]]))
    return E


def part4():
    E = Part(4); S = E.shot
    E.hook("I BRIBED HIM")
    E.problem()
    S("sofar", say=[("hit", 0, .1), ("stay", 0, "+0.75")], tail=.8, data="fear_42.bin", street=0, t0=1.2, fov=38, clear=5, cam=dict(keys=[[0, [1.7, -8.6, 1.9], [-.8, 1.5, .8]], [5, [1.5, -7.2, 1.6], [-.9, 1.5, .75]]]), music="main", fresh=1, hush=lambda e: [[e.end("hit", 0, .1), 99]],
      text=lambda e: [T(.05, "SO FAR:", y=275, size=56), T(e.t("hit", 0), "HIT: -12 POINTS", y=350, size=64, c=RED), T(e.t("stay", 0), "SO NOBODY MOVES", y=435, size=64, c=YEL)], sfx=lambda e: [["crickets", e.end("hit", 0, .2), .4]])
    S("prize", say=[("prize", 0, .1)], tail=.3, data="care_18.bin", street=0, only=[-1], t0=2, fov=32, wide=1.35, clear=9, cam=dict(keys=[[0, [11.2, -.6, 1.9], [16.2, .1, 1.95]], [4.2, [12.0, -.4, 1.8], [16.2, .1, 1.95]]]), music="main", fresh=1, quiet=.4,
      text=lambda e: [T(.1, "RULE 2", y=265, size=84, c=YEL), T(e.t("prize", 0, "Koshary"), "KOSHARY: +12 POINTS", y=355, size=58, c=GRN)], sfx=lambda e: [["coin", e.t("prize", 0, "worth"), .6], ["coin", e.t("prize", 0, "worth", .2), .5]])
    S("koshary", say=[("open", 2, .05), ("open", 3, "+0.45")], tail=.55, data="care_18.bin", street=0, only=[-1], t0=5, fov=30, wide=1.3, cam=dict(keys=[[0, [11.2, -1.2, 1.9], [16.2, .1, 1.7]], [6, [12.6, -.8, 1.75], [16.2, .1, 1.6]]]), music="lazy", quiet=.25, clear=9,
      text=lambda e: [T(e.t("open", 2, "Rice"), "CARBS", x=540, y=300, size=60, rot=-.06), T(e.t("open", 2, "lentils"), "CARBS", x=200, y=350, size=60, rot=.05), T(e.t("open", 2, "pasta"), "CARBS", x=420, y=430, size=60, rot=-.04), T(e.t("open", 3), "ALSO CARBS", y=780, size=88, c=YEL)])
    S("tea", say=[("prize", 1, .3), ("prize", 2, "+0.55")], tail=.9, **CARE, t0=.0, speed=[[99, 1.55]], fov=42, clear=7, cam=dict(pos=[3.4, -3.4, 1.6], at=[-3.6, .5, .9]), music="main", hush=lambda e: [[e.end("prize", 1, .2), 99]], sfx=lambda e: [["scratch", e.end("prize", 1, .15), .5]], **B(18))
    S("rule3", say=[("rule3", 0, .08), ("rule3", 1, "+0.15")], tail=.2, **NOPA, t0=.0, speed=[[99, .22]], pop=0, fov=36, clear=8, cam=dict(pos=[5.0, -4.0, 1.8], at=[-1.0, .6, .8]), music="main", fresh=1, quiet=.4,
      text=lambda e: [T(.1, "RULE 3", y=265, size=84, c=YEL), T(e.t("rule3", 1), "PAVEMENT: LOSE POINTS\nEVERY SECOND", y=375, size=52, c=RED)])
    P = E.phrases("rule3"); HIT = round(.05 + P[2]["b0"] - P[2]["a"] - .02, 2)                                      # the microbus ends his sentence
    S("onebus", HIT + 4.1, say=[("rule3", 2, .05), ("rule3", 3, "+1.8")], **NOPA, t0=round(.05 + 2.42 * .86 - HIT * .86, 3), speed=[[HIT + .03, .86], [1.6, .6], [9, 1]], pop=0, fov=42, clear=5, cam=dict(pos=[9.2, -4.6, 3.0], at=[.4, .5, .9], shake=.3), music="main", hush=[[HIT, 99]], bonk=1.0, **B(24))
    S("middle", 7.8, **NOPA, t0=5.4, fov=42, clear=3.6, cam=dict(keys=[[0, [-2.0, -9.0, 3.6], [3.2, 1.5, .8]], [3.6, [-1.6, -8.0, 2.9], [3.0, 1.5, .8]], [7.8, [-.4, -6.0, 2.0], [2.9, 1.2, .8]]]), music=None, **B(24),
      text=[T(.6, "WAIT.", y=930, size=96, end=1.9), T(2.4, "TECHNICALLY...", y=890, size=78, c=YEL, end=5.2), T(3.5, "NOT THE PAVEMENT.", y=980, size=70, c=YEL, end=5.2), T(5.7, "(THIS IS ALSO HOW YOU\nCROSS A STREET IN CAIRO)", y=930, size=52)], sfx=[["crickets", .4, .5], ["horn", 4.4, .2], ["horn", 6.6, .2]])
    E.after("THE FINAL EXAM", **X, t0=0, fov=38, clear=4, cam=dict(keys=[[0, [15.6, -8.4, 3.9], [4, 1.2, .3]], [3.7, [14.6, -8.0, 3.4], [4.4, 1.0, .3]]]))
    return E


def part5():
    E = Part(5); S = E.shot; G = dict(steps=.9, quiet=1)
    E.hook("THE FINAL EXAM")
    E.problem()
    S("plan", say=[("brain", 1, 3.0)], tail=.3, data="fear_42.bin", street=1, t0=2.6, fov=30, clear=8, cam=dict(pos=[4.6, -3.2, 1.3], at=[-1.2, .2, .8]), music="main", fresh=1, quiet=.3,
      text=[T(.1, "ALL THE RULES:", y=275, size=64, c=YEL), T(.6, "KOSHARY: +10", y=365, size=62, c=GRN), T(1.3, "GETTING HIT: -5", y=440, size=62, c=RED), T(2.1, "TAKING FOREVER:\nA TINY FINE", y=535, size=50)], sfx=[["coin", .6, .6], ["buzz", 1.3, .4], ["pop", 2.1, .4]])
    S("b30", 2.6, data="final_30.bin", street=0, t0=7.1, fov=42, clear=5.5, cam=dict(pos=[10.6, 5.6, 2.9], at=[1.0, .2, .9], shake=.3), music="fast", **B(30))
    S("heart", 7.0, crash=.8, say=[("prize", 1, 1.6)], data="final_45.bin", street=0, t0=9.3, speed=[[5.35, 1], [9, .5]], fov=38, clear=4, cam=dict(keys=[[0, [14.6, -9.0, 3.6], [7.6, 2.0, .6]], [5.2, [14.4, -7.0, 2.6], [10.9, 1.5, .7]]], shake=.35), music="tense", hush=[[5.4, 99]], bonk=1.0, live=1, **B(45))
    S("exam", 2.7, **X, t0=.4, fov=38, clear=4, cam=dict(keys=[[0, [15.6, -8.4, 3.9], [4, 1.2, .3]], [3.7, [14.6, -8.0, 3.4], [4.4, 1.0, .3]]]), music="tense", fresh=1, quiet=.8, text=[T(.1, "FINAL EXAM", y=280, size=96, c=YEL), T(.6, "A STREET HE HAS\nNEVER SEEN", y=400, size=60)], **B(250))
    S("goes", 4.2, **X, t0=6.9, fov=36, clear=3.6, cam=dict(follow=4, lock=[1, 1, .2], pos=[2.2, -7.0, 1.9], at=[.5, .7, .7], shake=.2), music="tense", **G, text=[T(.2, "HE GOES.", y=930, size=80, end=1.9)], **B(250))
    S("nearly", 4.5, **X, t0=11.1, fov=38, clear=3.6, cam=dict(keys=[[0, [14.9, -5.4, 2.1], [10.8, .6, .7]], [4.5, [15.2, -4.4, 1.8], [12.4, .9, .7]]], shake=.3), music="tense", quiet=1, points=dict(hit=-5, goal=10), pointsize=48, bonk=.7, text=[T(.6, "ONE. MORE. LANE.", y=930, size=72, end=2.9)], sfx=[["coin", t, .3] for t in (3.3, 3.42, 3.55, 3.7, 3.9, 4.1)], **B(250))
    S("shop", 2.8, data="fear_42.bin", street=0, only=[1, 26, 19], shift=[15.5, .1], won=0, bowl=1, t0=3, fov=34, wide=1.35, clear=9, cam=dict(keys=[[0, [11.6, -3.2, 1.7], [15.6, .25, 1.05]], [3.2, [12.1, -2.7, 1.5], [15.6, .25, 1.0]]]), music="fast", fresh=1, pop=0, text=[T(.1, "KOSHARY!", y=300, size=124, c=YEL)], sfx=[["ulu", .1, .7], ["coin", .1, .6], ["crowd", .3, .5]])
    S("judges2", say=[("judges2", 0, .35), ("judges2", 1, "+0.35"), ("judges2", 2, "+0.7"), ("judges2", 3, "+0.5")], tail=.5, **{**BENCH, "music": None}, scores=[10, 10, 3], quiet=.2, **cards("judges2", "three"))
    HOME = dict(data="fear_42.bin", street=0, only=[19], turn=1, shift=[13.2, 2.4], won=0, bowl=1, pop=0)
    S("problem2", say=[("home", 0, 1.0)], tail=.4, **HOME, dread=.9, t0=3, fov=24, wide=1.35, clear=9, cam=dict(keys=[[0, [10.8, -.5, 1.0], [14.3, .15, .72]], [3.2, [11.6, -.35, .95], [14.3, .15, .72]]]), music="lazy", fresh=1, hush=[[.9, 99]], quiet=.5)
    S("home", 4.9, say=[("home", 1, .5)], **HOME, dread=0, t0=6.4, fov=46, wide=1.35, clear=2.6, cam=dict(pos=[16.4, .5, 1.62], at=[4, .3, .4]), noshop=1, music=None, quiet=1.4, black=3.5, sfx=[["microbus", 2.2, .5], [D + "/voice/a_ramses.mp3", 2.5, .45, 1.5], ["bonk", 4.0, .95], ["whistle", 4.06, .5]])
    return E


if __name__ == "__main__":
    for i, f in enumerate((part1, part2, part3, part4, part5), 1): print("part", i, end=": "); f().save(f"{D}/part_{i}.json")
