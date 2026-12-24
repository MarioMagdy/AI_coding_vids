"""The new shots of version 2 (the timeline is two.py). python film_two.py <work folder> shot <name> | still <name> <second of the shot> ... | hall"""
import json, os, sys
import full as T
W = sys.argv[1]; me = sys.argv[2:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0], W]
import bpy, film as F, film_full as X
from film import V, blink, ease, lerp, lips, steps, up
K = F.STORY = json.load(open(W + "/story_two/story_two.json")); SHOT = {s["name"]: s for s in K["shots"]}; T.NEW[:] = [(s["name"], s["a"], s["b"], s["view"], s["take"][0], tuple(s["take"][1:])) for s in K["shots"] if s["kind"] == "film"] + [("dish", 0, 5, "dish", "serve422", (2.24, .85)), ("soup", 0, 4.4, "lady", "serve422", (5.9, 0))]
F.VIEWS["ask"] = dict(pos=(3.20, -.82, 1.27), to=(2.50, 0, 1.24), lens=37, focus=(2.52, 0, 1.28), f=2.4); F.VIEWS["dish"] = dict(pos=(2.88, -.74, 1.03), to=(3.235, .02, .835), lens=42, focus=(3.24, 0, .79), f=2.6); DISH = V((3.24, 0, .80)); HERCAM = V((2.86, -.60, 1.16)); FLOORCAM = V(F.VIEWS["plank"]["pos"]); CLOSE = V((3.42, -.78, 1.26)); ASK = V((3.20, -.82, 1.27)); OUT = V((3.0, -2.0, 1.35)); HIS = V((2.66, 0, 1.30)); HER = V((3.66, 0, 1.18)); KITCHEN = V((1.2, .2, 1.0)); JAR, FOOD = X.JAR, X.FOOD
toward = lambda p, eye, tilt=0: ((p - eye).normalized(), up + V((tilt, 0, 0)))


def gerald(n, t):
    """u: seconds since the shot began."""
    u = t - SHOT[n]["a"]; say = lips(t, "gerald"); m, f = dict(butler=True), dict(X.PROUD)
    if n == "pay":
        eye = V((-.36, 0, .87)); d, z = toward(FLOORCAM, eye, .35); know = steps(u, [(0, 0), (4.05, 1)], .35); hurt = steps(u, [(0, 0), (1.75, 1), (3.1, 0)], .25); away = V((.45, -.75, .35)); m = dict(head=(d, z + V((0, .12 * (1 - know), 0)), 1), eyes=steps(u, [(0, FLOORCAM), (2.35, V((.3, -.6, .1))), (3.05, FLOORCAM), (4.55, away), (5.10, FLOORCAM)], .18))
        f = dict(browInnerUp=.75 * (1 - know), browOuterUp=.35 + .45 * know, mouthFrown=.40 * hurt, mouthSmile=.22 * (1 - hurt) * (1 - know) + .55 * know, eyeWide=.12, eyeBlink=blink(u, (.9, 2.3, 3.0, 4.5, 5.05)))
    elif n in ("keep", "lean"):
        ask = n == "lean"; look = steps(u, [(0, CLOSE), (2.45, JAR), (3.00, CLOSE)], .12) if ask else steps(u, [(0, FOOD), (.18, CLOSE)], .12); d, z = toward(CLOSE.lerp(FOOD, steps(u, [(0, .35), (.18, 0)], .2)) if not ask else CLOSE, V((2.66, 0, 1.30))); m = dict(butler=True, head=(d, z, 1), eyes=look)
        if ask: g = steps(u, [(0, 0), (3.35, 1)], .3); one = steps(u, [(0, 1), (1.5, .5), (2.9, 0)], .3); f = dict(browOuterUpLeft=.9 * one + .35 * g, browOuterUpRight=.35 * g, browDownRight=.5 * one, browInnerUp=.25 * g, eyeSquint=.25 * one, mouthPress=.3, eyeBlink=blink(u, (.1, 1.45, 3.05)))
        else: f = dict(browOuterUp=.65, eyeBlink=.18 + blink(u, (.15, 2.75)), mouthPress=.35, mouthFrown=.15)
    elif n in ("give1", "give2"):
        d, z = toward(OUT if n == "give2" else steps(u, [(0, HER), (.40, OUT)], .3), V((2.64, 0, 1.33))); m = dict(butler=True, head=(d, z, 1), eyes=OUT if n == "give2" else steps(u, [(0, HER), (.35, OUT)], .2)); f = dict(browOuterUp=.6, mouthSmile=.18, eyeBlink=blink(u, (.35, 1.6, 3.2, 4.8)))
    elif n == "last": m = dict(butler=True, eyes=DISH); f = dict(browDown=.35, browInnerUp=.4, eyeWide=.45, mouthPress=.8, mouthRollLower=.5)
    elif n == "ask":
        look = steps(u, [(0, DISH), (.38, HER), (.95, ASK)], .12); turn = steps(u, [(0, DISH), (.40, HER), (.98, ASK)], .30); d, z = toward(turn, V((2.52, 0, 1.30))); g = steps(u, [(0, 0), (2.05, 1)], .3); m = dict(butler=True, head=(d, z, 1), eyes=look); f = dict(browOuterUpLeft=steps(u, [(0, .2), (1.0, .95)], .2), browDownRight=steps(u, [(0, 0), (1.0, .4)], .2), browInnerUp=.4 * (1 - steps(u, [(0, 0), (.9, 1)])), mouthSmile=.30 * g, eyeBlink=blink(u, (.35, .92, 2.2)))
    elif n in ("dish", "soup"): m = dict(butler=True, head=(DISH - V((2.45, 0, 1.3)), V((0, 0, 1)), .55), eyes=DISH); f = dict(browInnerUp=.7, eyeWide=.6, mouthPress=.5)
    f = dict(f); f.update(say); return m, f


def margaret(n, t):
    u = t - SHOT[n]["a"]; m, f = dict(look=V((1.5, 0, .7))), dict(browInnerUp=.4, mouthSmile=.3); say = lips(t, "margaret")
    if n == "problem": m = dict(look=steps(u, [(0, KITCHEN), (.80, HERCAM), (4.75, KITCHEN), (5.95, DISH), (6.62, HERCAM)], .32), tilt=steps(u, [(0, 0), (1.3, .07), (4.8, 0), (6.6, .10)], .4)); f = dict(mouthSmile=steps(u, [(0, .15), (1.0, .72), (4.9, .30), (6.0, .10), (6.75, .62)], .3), cheekSquint=steps(u, [(0, 0), (1.0, .3), (4.9, 0), (6.75, .25)], .3), browInnerUp=steps(u, [(0, .3), (6.0, .6)]), eyeBlink=blink(u, (.75, 2.1, 3.6, 4.7, 5.9, 6.58, 7.3)))
    elif n in ("goal", "goal2", "last"): m, f = dict(look=DISH, tilt=.04), dict(browInnerUp=.5, mouthSmile=.25)
    elif n in ("give1", "give2"):
        look = [(0, FOOD), (.85, HIS)] if n == "give1" else [(0, HIS), (1.10, OUT), (2.75, HIS), (4.2, DISH), (5.05, OUT)]; m = dict(look=steps(u, look, .3), stab=FOOD, fork=.93); f = dict(mouthSmile=.15 if n == "give1" else steps(u, [(0, .1), (5.0, .5)]), browInnerUp=.55, cheekSquint=.2, eyeBlink=blink(u, (.8, 1.05, 2.7, 4.15, 5.0)))
    f.update(say); return m, f
X.gerald, X.margaret = gerald, margaret


class Shot(X.Scene):
    def __init__(s, name, pct=60, spp=6):
        q = SHOT[name]; K["coins"] = [-1] * min(8, q.get("coins", 0 if name in ("problem", "goal") else 1 if name == "pay" else 8)); super().__init__(name, pct, spp); s.ride = name == "last"; [setattr(o, "location", F.pile(i)[0]) or setattr(o, "rotation_quaternion", F.pile(i)[1]) for i in range(8, q.get("coins", 8)) for o in [F.put_coin(s.F.M)]]
        for o in bpy.data.objects if q.get("hide") else ():
            if o.parent in (s.F.G.rig, s.F.wheel, s.F.post) or o in [s.F.plate, *s.F.balls]: o.hide_render = True


if me[0] == "hall":                                                            # one big picture of the training room, to look at closely
    K["shots"].append(dict(name="hall", a=0, b=6.95)); s = X.Hall(150, 10); s.set(s.a + float(me[1])); s.render(W + "/hall_big.png", 10); print("DONE hall picture", flush=True)
elif me[0] == "shot":
    if me[1] in ("dish", "soup"):                                              # filmed before the timeline existed, so on their own clock
        q = SHOT[me[1]]; off = q["a"] - q["first"] / 24; q.update(a=0, b=dict(dish=5, soup=4.4)[me[1]], coins=34); K["say"] = [dict(l, t=l["t"] - off, end=l["end"] - off, lips=[(a - off, b - off, v) for a, b, v in l["lips"]]) for l in K["say"]]
    s = Shot(me[1]); n0 = round(s.a * 24); s.film(); [os.replace(f"{s.dir}/{n:05d}.png", f"{s.dir}/f{n - n0:05d}.png") for n in range(n0, round(s.b * 24)) if os.path.exists(f"{s.dir}/{n:05d}.png")]
elif me[0] == "still":
    s = Shot(me[1], 40, 10)
    for u in me[2:]: s.set(s.a + float(u)); bpy.context.view_layer.update(); s.render(f"{W}/st_{me[1]}_{u}.png", 10); print("still", me[1], u, flush=True)
