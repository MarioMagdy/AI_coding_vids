"""New shots for version 2 (SCRIPT_2.md). python film_two.py <work folder> story | shot <name> | still <name> <second> ...
So far only the last seconds: the meatball that makes it, and what Margaret says about that."""
import json, os, sys
import full as T, story as B
W = sys.argv[1]; me = sys.argv[2:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#        name, from, to, view, recording, when in the recording it starts and how fast it runs
NEW = [("dish", 0, 5.00, "dish", "serve422", (2.24, .85)), ("soup", 5.00, 9.40, "lady", "serve422", (5.9, 0))]
SAY = [("me", 3.62, "m_made", .22, 1.36, 1.05, "The meatball|made it."), ("margaret", 6.75, "l_ordered", .18, 1.36, .86, "I ordered|the soup.")]
SHOTS = [dict(name=n, a=a, b=b, view=v, dir="full/two_" + n, first=0, count=round(b * 24) - round(a * 24)) for n, a, b, v, *_ in NEW]

if me[0] == "story":
    B.SAY[:] = SAY; B.SHOTS[:] = [(s["name"], s["a"], s["b"]) for s in SHOTS]; B.COINS[:] = []; B.FX[:] = []; B.LABELS[:] = []; B.main(W + "/vo", W + "/story_2"); J = json.load(open(W + "/story_2/story.json")); J["shots"] = SHOTS; json.dump(J, open(W + "/story_2/story.json", "w")); sys.exit()

sys.argv = [sys.argv[0], W]
import bpy, film as F, film_full as X
from film import V, blink, ease, lips, steps
F.TAKES.update(json.load(open(W + "/take_two.json"))); F.STORY = json.load(open(W + "/story_2/story.json")); F.STORY["coins"] = [-1] * 8; T.NEW[:] = NEW; F.VIEWS["dish"] = dict(pos=(2.88, -.74, 1.03), to=(3.235, .02, .835), lens=42, focus=(3.24, 0, .79), f=2.6); DISH = V((3.24, 0, .80)); CAMERA = V((2.86, -.60, 1.16))


def gerald(n, t): return dict(butler=True, head=(DISH - V((2.45, 0, 1.3)), V((0, 0, 1)), .55), eyes=DISH), dict(browInnerUp=.7, eyeWide=.6, mouthPress=.5)
def margaret(n, t):
    if n == "dish": return dict(look=DISH, tilt=.04), dict(browInnerUp=.6, eyeWide=.3, mouthSmile=.25)
    f = dict(browInnerUp=.45 + .3 * steps(t, [(0, 0), (6.6, 1)]), mouthSmile=steps(t, [(0, .35), (6.0, .10), (8.3, .38)]), eyeBlink=blink(t, (5.5, 6.18, 8.05, 9.0))); f.update(lips(t, "margaret")); return dict(look=steps(t, [(0, DISH), (6.15, CAMERA)], .3), tilt=.09 * steps(t, [(0, 0), (6.3, 1)])), f
X.gerald, X.margaret = gerald, margaret

if me[0] == "shot":
    s = X.Scene(me[1]); [setattr(o, "location", F.pile(i)[0]) or setattr(o, "rotation_quaternion", F.pile(i)[1]) for i in range(8, 34) for o in [F.put_coin(s.F.M)]]; n0 = round(s.a * 24); s.film(); [os.replace(f"{s.dir}/{n:05d}.png", f"{s.dir}/f{n - n0:05d}.png") for n in range(n0, round(s.b * 24)) if os.path.exists(f"{s.dir}/{n:05d}.png")]
if me[0] == "still":
    s = X.Scene(me[1], 40, 10)
    for t in me[2:]: s.set(float(t)); bpy.context.view_layer.update(); s.render(f"{W}/st_{me[1]}_{t}.png", 10); print("still", me[1], t, flush=True)
