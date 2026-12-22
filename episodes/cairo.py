"""Episode 1: AI learns to cross the street in Cairo.   python cairo.py <folder with data/ and voice/>  ->  cairo.json, cairo.srt

Numbers in here (who, t0, street) point at moments that really happened in the filmed training run; sim/scout.py finds them.
"""
import sys
from cutter import Edit, out_of_the_way
from cairo_lines import LINES
D = sys.argv[1]; E = Edit(D + "/voice", LINES); S = E.shot
B1, FEAR = dict(data="fear_1.bin", street=1), dict(data="fear_12.bin", street=1)
ROOF = dict(roof=1, grid=[10, 1.9, 2, -9, -6], recenter=1, shadow=14, music="lazy", city=.4)
RED, YEL, GRN = "#ff5a45", "#ffd12b", "#5ee06a"
T = lambda t, s, **k: dict(t=round(t, 2), s=s, **k)

# ---- who, what, and the problem
S("hamada", say=[("open", 0, .7), ("open", 1, "+0.35")], tail=.25, **FEAR, only=[39], t0=1, fov=25, cam=dict(pos=[2.7, .2, 1.0], at=[-1.0, .08, .62]), fadein=.5, music="lazy", quiet=.25, clear=7, pop=0,
  text=lambda e: [T(e.t("open", 0, "Hamada"), "HAMADA", y=640, size=76, c=YEL)])
S("koshary", say=[("open", 2, .15), ("open", 3, "+0.35")], tail=.6, **FEAR, only=[-1], t0=4, fov=30, cam=dict(keys=[[0, [11.2, -1.2, 1.9], [16.2, .1, 1.5]], [6, [12.6, -.8, 1.75], [16.2, .1, 1.35]]]), music="lazy", quiet=.25, clear=9,
  text=lambda e: [T(e.t("open", 2, "Rice"), "CARBS", x=880, y=330, size=44, rot=-.06), T(e.t("open", 2, "lentils"), "CARBS", x=640, y=300, size=44, rot=.04), T(e.t("open", 2, "pasta"), "CARBS", x=400, y=330, size=44, rot=-.04), T(e.t("open", 3), "ALSO CARBS", x=640, y=610, size=66, c=YEL)])
S("problem", say=[("problem", 0, .3), ("problem", 1, "+0.3")], tail=1.7, **B1, only=[-1], t0=1, fov=42, clear=4, cam=dict(keys=[[0, [-3.2, -3, 1.6], [16, 0, 1.2]], [2.4, [-3.2, -3, 1.6], [16, 0, 1.2]], [7.0, [-3.0, -14, 7.5], [8.5, 3, .4]]]), music="lazy", hush=[[2.1, 99]], quiet=1,
  text=lambda e: [T(e.t("problem", 0, "thirteen"), "13 METRES", x=640, y=610, size=66, end=2.3)], sfx=lambda e: [[D + "/voice/a_ramses.mp3", e.end("problem", 1, .1), .55, 1.7], ["microbus", e.end("problem", 1, -.2), .5]])
S("lanes", say=[("city", 0, .25), ("city", 1, "+0.35")], tail=.5, **B1, only=[-1], t0=5, fov=30, clear=4.5, cam=dict(pos=[6.4, 26, 2.6], at=[6.4, 0, 1.4], ear=20), music="main", quiet=1.2)
S("light", say=[("city", 2, .2), ("city", 3, "+0.45")], tail=.7, **B1, only=[-1], t0=7, fov=24, clear=6, cam=dict(keys=[[0, [8.0, 10.6, 2.0], [13.4, 7.0, 4.1]], [1.7, [8.0, 10.6, 2.0], [13.4, 7.0, 4.1]], [2.3, [8.0, 10.6, 2.0], [13.5, 6.9, 3.05]]]), music="main", quiet=.6)
S("zebra", say=[("city", 4, .2), ("city", 5, "+0.5")], tail=.8, **B1, only=[-1], t0=9.4, fov=40, clear=3.4, cam=dict(pos=[-2.4, 13.4, 2.3], at=[4.5, 8.6, .7], ear=9), music="main", quiet=1.2)

# ---- first try
S("brain", say=[("brain", 0, .3), ("brain", 1, "+0.25"), ("brain", 2, "+0.3")], tail=.35, **B1, only=[44], t0=0, speed=[[99, .28]], pop=0, fov=30, cam=dict(pos=[4.2, .6, 1.3], at=[-.6, .2, .7]), music="main", quiet=.3, clear=9)
P = E.phrases("brain"); HIT = round(.1 + P[3]["b"] - P[3]["a"] + .2 + P[4]["b0"] - P[4]["a"] - .03, 2)      # the bus arrives in the middle of his word (4.04 s into the tape)
S("bus", HIT + 2.9, say=[("brain", 3, .1), ("brain", 4, "+0.2")], **B1, t0=round(4.04 - .85 * HIT, 3), speed=[[HIT, .85], [1.9, .5], [9, 1]], fov=40, clear=6.5, cam=dict(pos=[11, 1.5, 3.2], at=[0, .8, .9], shake=.3), music="main", hush=[[HIT, 99]], count=[0, 32], label="ATTEMPT")
S("judges", say=[("judges", 0, .9), ("judges", 1, "+0.35"), ("judges", 2, "+0.5"), ("judges", 3, "+0.5")], tail=.7, **B1, only=[-1], t0=6, fov=29, clear=9, cam=dict(pos=[3.6, 6.2, 1.75], at=[-2.4, 5.6, 1.1]), scores=[9, 8, 2], quiet=.2,
  cards=lambda e: [e.t("judges", 0, plus=-.12), e.t("judges", 1, plus=-.12), e.t("judges", 2, "two", -.12)], sfx=lambda e: [["pop", e.t("judges", 0, plus=-.1), .5], ["pop", e.t("judges", 1, plus=-.1), .5], ["pop", e.t("judges", 2, "two", -.1), .5]])
S("title", 3.0, **B1, only=[-1], t0=11, fov=44, clear=4, cam=dict(keys=[[0, [-2.2, -16, 8.4], [8, 6, .6]], [3, [-2.2, -14.5, 7.6], [8, 6, .6]]]), music="fast", quiet=1.2, sfx=[["boom", 0, .6]],
  text=[T(.1, "AI LEARNS TO", y=235, size=64), T(.45, "CROSS THE STREET", y=325, size=100, c=YEL), T(.8, "IN CAIRO", y=430, size=84)])

# ---- lesson one: legs
LEGS = {**ROOF, "data": "walk_0001.bin", "speed": [[99, .85]], "fov": 32}
S("backup", say=[("legs", 0, .3)], tail=.15, **LEGS, only=[39], cam=dict(pos=[9.5, -3.6, 1.15], at=[8.35, .3, .55], shake=0))
S("legs", say=[("legs", 1, .1), ("legs", 2, "+0.15"), ("legs", 3, "+0.2")], tail=.5, **LEGS, only=[45], cam=dict(pos=[3.3, 1.0, .8], at=[.75, 2.05, .5], shake=0),
  text=lambda e: [T(e.t("legs", 1), "2 LEGS", x=300, y=180, size=54, rot=-.05), T(e.t("legs", 2), "6 MOTORS", x=300, y=260, size=54, rot=-.05), T(e.t("legs", 3, "no idea"), "0 IDEAS", x=300, y=340, size=54, rot=-.05, c=YEL)])
S("roof", say=[("roof", 0, .3), ("roof", 1, "+0.25"), ("roof", 2, "+1.2")], tail=1.0, **ROOF, data="walk_0001.bin", t0=.0, speed=[[99, .6]], fov=40, cam=dict(keys=[[0, [-13, -11.5, 5.4], [0, 1, .3]], [9, [-10.4, -10.4, 3.4], [0, 1, .3]]]), count=[1, 1], label="BATCH", live=1)
S("sheep", say=[("sheep", 0, .5), ("sheep", 1, "+0.6")], tail=.9, **ROOF, data="walk_0001.bin", t0=1, speed=[[99, .8]], fov=27, cam=dict(pos=[5.6, 1.6, 1.4], at=[9.4, 4.3, .75]), sfx=lambda e: [["baa", e.end("sheep", 1, .15), .5]])
S("still", say=[("still", 0, .3), ("still", 1, "+0.5")], tail=.7, **ROOF, data="walk_0042.bin", t0=0, speed=[[99, .5]], fov=40, cam=dict(keys=[[0, [-12, -11, 4.6], [0, 1, .5]], [11, [-9.5, -9, 2.2], [0, 1, .6]]]), count=[42, 42], label="BATCH", live=1, hush=[[6.4, 99]], sfx=lambda e: [["crickets", e.t("still", 1, plus=.2), .5]])
S("day", say=[("day", 0, .9)], tail=1.3, **{**ROOF, "music": None}, data="walk_0230.bin", t0=0, speed=[[99, .8]], fov=30, cam=dict(keys=[[0, [7.3, -10.4, 1.0], [8.0, -4, .66]], [6, [7.7, -8.6, .8], [8.05, -5, .62]]]), count=[230, 230], label="BATCH", live=1, sfx=[["crickets", 0, .5], ["baa", 4.1, .35]])
W6 = {**ROOF, "data": "walk_0600.bin"}
S("feet", say=[("walks", 0, .4)], tail=.45, **{**W6, "music": None}, t0=.7, fov=30, cam=dict(follow=54, lock=[1, 1, 0], pos=[-1.5, -.9, .32], at=[0, -.05, .16], sway=0), only=[54], steps=.9)
S("walks", say=[("walks", 1, .1)], tail=1.9, **{**W6, "music": "fast"}, t0=3.2, only=out_of_the_way(D + "/data/walk_0600.bin", ROOF["grid"], 54, 3.2, 3, [.7, -3.1]), fov=32, cam=dict(follow=54, lock=[1, 1, .3], pos=[.7, -3.1, .8], at=[.05, 0, .45]), steps=.8, text=[T(.15, "HE WALKS!", y=640, size=80, c=YEL)])
S("nine", say=[("walks", 2, .2)], tail=.5, **{**W6, "music": "fast"}, t0=0, speed=[[99, 1.2]], fov=40, cam=dict(keys=[[0, [-12, -11, 4.0], [0, 1, .5]], [6, [-9.5, -11.5, 3.0], [0.5, 1, .6]]]), count=[600, 600], label="BATCH", live=1)
if __name__ == "__main__": E.save(D + "/cairo.json")
