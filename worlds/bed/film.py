"""Films Dennis. python film.py <work folder> still <shot> <second> [out.png] [--size 40] [--spp 10] [--wide]     one picture
                python film.py <work folder> shot <shot> [--size 60] [--spp 8] [--wide]              every frame of a shot, into frames/<tall|wide>/<shot>/

Needs story.json (story.py) for how long every shot is and who says what when. Each shot has one still camera. The room is drawn once; after that only what moved is drawn again."""
import json, math, os, random, sys, time
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../waiter"]
import bedroom as B, restaurant as R
from people import mat, smooth
from puppet import Puppet, clamp, ease, lerp
from office import DESK as DESK_, Office, camera, studio
from bedroom import BED, TOP, DOOR, WIDE, GAP, TALL
FPS = 24; UP = V((0, 0, 1)); X, Y = V((1, 0, 0)), V((0, 1, 0)); REST = DOOR - BED - .03
W = os.path.abspath(sys.argv[1]); opt = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d; WIDEF = "--wide" in sys.argv
TAKES = json.load(open(W + "/take.json")); J = json.load(open(opt("--story", W + "/story.json"))) if os.path.exists(opt("--story", W + "/story.json")) else dict(shots=[], say=[])
def bump(t, a, up=.12, stay=0., down=.25): return ease((t - a) / up) * (1 - ease((t - a - up - stay) / down))


# ---- people
def bring(name):
    with bpy.data.libraries.load(f"{W}/{name}.blend") as (a, b): b.objects = a.objects
    for o in b.objects:
        if o and o.name not in bpy.context.scene.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()


BREATH = 2.75                                                                 # one breath is 66 pictures, and then they can start over
def snore(t, T=BREATH):
    """One breath: in through an open mouth, out through loose lips."""
    u = (t / T) % 1; i = clamp(u / .42); o = clamp((u - .5) / .45); breath = ease(i) * (1 - ease(o)); return breath, dict(eyeBlink=1.0, jawOpen=.26 + .22 * breath, browInnerUp=.15 + .15 * breath, mouthPucker=.35 * math.sin(math.pi * o) if 0 < o < 1 else 0, noseSneer=.25 * math.sin(math.pi * i) if 0 < i < 1 else 0, mouthLowerDown=.15)


class Dennis(B.Dennis):
    def __init__(s): super().__init__("dennis", 1.0); L = lambda a, b: (s.rest[a].translation - s.rest[b].translation).length; s.leg = (L("upperleg01.L", "lowerleg01.L") + L("lowerleg01.L", "foot.L")) / .84; s.arm = (L("upperarm01.L", "lowerarm01.L") + L("lowerarm01.L", "wrist.L")) / .59
    def moment(s, run, sec):
        """The recorded body at any moment of a run, between two recorded pictures if need be."""
        r = TAKES[run]; n = len(r["bed"]); i = clamp(sec * 50, 0, n - 1.001); j = int(i); f = i - j; mix = lambda a, b: a + (b - a) * f
        return dict(at={b: [mix(x, y) for x, y in zip(v[j], v[j + 1])] for b, v in r["at"].items()}, turn={b: turned(v[j], v[j + 1], f) for b, v in r["turn"].items()}, bed=mix(r["bed"][j], r["bed"][j + 1]))
    def at(s, run, sec, face=None, look=None, t=0., still=0., to=None):
        """still: 1 holds his breath. to: (another second of the run, how far on the way there)."""
        m = s.moment(run, sec); br, F = snore(t); br = (br - .5) * (1 - still)
        if to: o, u = s.moment(run, to[0]), to[1]; m = dict(at={b: [x + (y - x) * u for x, y in zip(m["at"][b], o["at"][b])] for b in m["at"]}, turn={b: turned(m["turn"][b], o["turn"][b], u) for b in m["turn"]}, bed=m["bed"] + (o["bed"] - m["bed"]) * u)
        m["turn"]["torso"] += .018 * br; m["at"]["head"][1] += .006 * br; s.pose_from(dict(at={b: [v] for b, v in m["at"].items()}, turn={b: [v] for b, v in m["turn"].items()}), 0, look=look, face={**F, **(face or {})}); return min(m["bed"], REST)
def turned(a, b, f): return a + ((b - a + math.pi) % (2 * math.pi) - math.pi) * f


def slipper(name="slipper"):
    """A pink house slipper: a sole, a band, and a pompom that has seen things."""
    old = set(bpy.data.objects); pink, sole, fluff = mat("slip", (.95, .28, .46), .7, sheen=.6), mat("sole", (.92, .84, .70), .7), mat("fluff", (1, .74, .82), .95, sheen=1); L, n = .250, 40; P = []
    for k in range(n): a = 2 * math.pi * k / n; x = math.cos(a); w = .044 + .008 * x - .008 * math.exp(-((x + .15) / .35) ** 2); P.append((x * L / 2, math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) * w))
    for z0, z1, m, k in ((0, .010, sole, 1.0), (.010, .024, pink, .985)):
        vs = [(x * k, y * k, z) for z in (z0, z1) for x, y in P]; me = bpy.data.meshes.new("sole"); me.from_pydata(vs, [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); o = bpy.data.objects.new("sole", me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m); q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = .004, 3
    vs = []; NA, NB = 24, 12
    for i in range(NB):
        for j in range(NA): u, a = i / (NB - 1), math.pi * j / (NA - 1); x = .015 + .085 * u; h = .066 - .024 * u; w = .050 - .004 * u; vs.append((x, w * math.cos(a), .020 + h * math.sin(a) ** .8))
    me = bpy.data.meshes.new("band"); me.from_pydata(vs, [], [(i * NA + j, i * NA + j + 1, (i + 1) * NA + j + 1, (i + 1) * NA + j) for i in range(NB - 1) for j in range(NA - 1)]); o = bpy.data.objects.new("band", me); bpy.context.scene.collection.objects.link(o); smooth(o, pink); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .006; rnd = random.Random(1)
    for k in range(46): a, b = rnd.uniform(0, 6.28), rnd.uniform(-.3, 1); d = V((math.cos(a) * math.sqrt(1 - b * b), math.sin(a) * math.sqrt(1 - b * b), b)); R.ball(.0085, V((.060, 0, .084)) + d * .016, fluff)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); [setattr(o, "parent", root) for o in set(bpy.data.objects) - old - {root} if o.parent is None]; root.rotation_mode = "QUATERNION"; return root


class Mum(Puppet):
    """My mother. She stands, she looks, and she has a slipper."""
    def __init__(s): super().__init__("mum", 1.0); s.on, s.held = slipper("on"), slipper("held"); s.floor = min(s.rest[f"foot.{q}"].translation.z for q in "LR")
    def stand(s, at, face=math.pi, t=0., look=None, arm=0., lift=0., walk=None, say=None, throw=0., sway=1., frown=.5, eyes=None, head=None, stoop=0.):
        """face: the way her body faces (0 is +x). arm: 0 slipper hangs, 1 slipper raised. walk: seconds into a walk."""
        br = .004 * math.sin(t * 1.6) * sway; hipz = (s.rest["upperleg01.L"].translation + s.rest["upperleg01.R"].translation) / 2; w = 0 if walk is None else 1; ph = 0 if walk is None else walk * 2 * math.pi / 1.10; f = V((math.cos(face), math.sin(face), 0)); side = V((-f.y, f.x, 0)); base = V((at[0], at[1], 0)); lean = .03 + stoop
        s.start(base + V((0, 0, hipz.z - .015 - .012 * w * abs(math.sin(ph)))), Quaternion(side, lean) @ Quaternion(UP, face + math.pi / 2), hipz); s.turn("spine03", Quaternion(f, .05 * w * math.sin(ph) + br))
        eye = s.head_of("head") + V((0, 0, .07)); d = f if look is None else (V(look) - eye).normalized()
        if head is not None: d = f.lerp(d, head).normalized()
        s.face_to("head", d, UP, (("neck01", .25), ("neck02", .25), ("neck03", .3))); s.gaze(V(eyes) if eyes is not None else V(look) if look is not None else eye + f)
        for q, sd in (("L", 1), ("R", -1)):
            p = ph + (0 if sd > 0 else math.pi); st = .17 * w * math.sin(p); up = .055 * w * max(0, math.cos(p)); foot = base + side * sd * .085 + f * st + V((0, 0, .075 + up)); h = s.head_of(f"upperleg01.{q}"); s.reach(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", foot, h + f + V((0, 0, .3))); s.aim(f"foot.{q}", f * 1.0 + side * sd * .15 + V((0, 0, -.42 + .5 * up)))
            sh = s.head_of(f"upperarm01.{q}"); down = sh + side * sd * .13 + f * (.06 - .12 * w * math.sin(p)) + V((0, 0, -.44))
            if q == "R": high = sh + side * sd * .20 + f * .06 + V((0, 0, .30)); fw = sh + f * .46 + side * sd * .02 + V((0, 0, .08)); u, v = ease(arm), ease(throw); wr = down.lerp(high, u).lerp(fw, v) + (V((0, 0, .02 * math.sin(t * 9))) * u * (1 - v) * lift); s.reach("upperarm01.R", "lowerarm01.R", "wrist.R", wr, sh + (side * sd * .7 - f * .5 - UP * .4).lerp(side * sd * 1.0 + f * .3 - UP * .1, u)); s.hold("R", (-UP + f * .15).lerp(UP + f * .2, u).lerp(f - UP * .2, v), (-side * sd).lerp(f - side * sd * .3, u).lerp(-UP, v)); s.curl("R", 62, 40)
            else:
                hip = s.head_of("spine05") + side * sd * .19 + V((0, 0, .06)); s.reach("upperarm01.L", "lowerarm01.L", "wrist.L", hip.lerp(down, w), sh + side * sd * 1.2 - f * .45 - UP * .3); s.hold("L", (f * .8 - side * sd * .5 - UP * .3).lerp(-UP, w), (-side * sd).lerp(-side * sd, w)); s.curl("L", 26, 18)
        s.face(**{**dict(browDown=frown, mouthPress=.25, eyeSquint=.15), **(say or {})}); s.show(); H = s.hand["R"]; palm = H["palm"]; T = (s.root @ s.pose("wrist.R")) @ s.rest["wrist.R"].inverted(); fd, n = (T.to_3x3() @ H["f"]).normalized(), (T.to_3x3() @ H["n"]).normalized(); c = T @ (palm + H["f"] * .02 + H["n"] * .022); ax = fd.cross(n).normalized() * (1 if H["f"].cross(H["n"]).dot(H["a"]) > 0 else -1); m = Matrix((ax, n.cross(ax), n)).transposed()
        if throw < .6: s.held.location = c + ax * .055 - n * .012; s.held.rotation_quaternion = m.to_quaternion()
        a = s.head_of("foot.L"); s.on.location = V((a.x, a.y, max(0, a.z - .078))) + f * .055; s.on.rotation_quaternion = Quaternion(UP, face)


# ---- how the mouth moves
def lips(who, t):
    """Face for a talking person at film time t, from the words and when they were said."""
    out = {}
    for l in J["say"]:
        if l["who"] == who and l["t"] - .2 < t < l["end"] + .2:
            for a, b, v in l["lips"]: c, h = (a + b) / 2 - .03, max(.055, (b - a) * .75); w = max(0, 1 - abs(t - c) / h); out["viseme_" + v] = max(out.get("viseme_" + v, 0), w * .8)
            k = np.interp(t, [e[0] for e in l["loud"]], [e[1] for e in l["loud"]], 0, 0); out["jawOpen"] = max(out.get("jawOpen", 0), .30 * float(k))
    return out
def blink(t, seed=0): p = 2.9 + .8 * math.sin(seed); u = (t + seed) % p; return max(0, 1 - abs(u - .08) / .08)
def word(who, w, a=0):
    """When somebody says a word, in film time."""
    for l in J["say"]:
        if l["who"] == who and l["t"] >= a - .01:
            for x, y, q in l["words_at"]:
                if q.lower().strip(".,?!") == w.lower(): return x
    return 1e9


# ---- the shots. Each is a class: __init__ builds the place, put(t) poses it t seconds after the shot began
SHOTS = {}
def shot(f): SHOTS[f.__name__] = f; return f
def cam(tall, wide, focus=None, f=3.2): at, to, lens = wide if WIDEF else tall; return camera(at, to, lens, SIZE, focus, f)


class Room:
    """Dennis's bedroom with Dennis in it."""
    run, light = None, 1
    def __init__(s, q):
        s.q, s.a, s.b = q, q["a"], q["b"]; s.M, s.bed = B.build(W + "/ph", W + "/furn", 0); B.lamps(); bring("dennis"); s.D = Dennis(); s.make()
    def make(s): pass
    def dennis(s, run, sec, t, **k): s.bed.location.x = s.D.at(run, sec, t=t, **k)


@shot
class feet_land(Room):                                                       # the floor: two bare feet land, side by side
    def make(s): cam(((1.86, -1.02, .13), (.98, .03, .235), 38), ((2.25, -1.75, .20), (.95, .05, .36), 34), (1.02, -.05, .1))
    def put(s, t): s.dennis("feet", min(.30 + 1.15 * max(0, t - .10), 1.60) if t < 1.5 else 1.60 + .8 * (t - 1.5) if t < 3 else 2.8, t, still=1 - ease((t - 1.2) / .5))


@shot
class feet_reveal(Room):                                                     # and the rest of him
    def make(s): cam(((2.95, -1.62, 1.42), (.40, .06, .60), 36), ((2.35, -1.70, 1.45), (.12, .08, .62), 26), None)
    def put(s, t): s.dennis("feet", 4.6, t)


@shot
class face(Room):                                                            # Dennis asleep, close
    def make(s): s.dennis("mum", .3, 0); h = s.D.head_of("head"); s.h = h; cam(((h.x + .55, -.80, 1.12), (h.x + .07, .02, .66), 50), ((h.x + .75, -.95, 1.05), (h.x + .16, .02, .66), 42), h + V((0, 0, .08)), 2.4)
    def put(s, t): s.dennis("mum", .3, t)


@shot
class job(Room):                                                             # from behind his bed to the door
    def make(s): cam(((-1.62, -1.12, 1.92), (2.35, .06, .72), 26), ((-1.55, -1.30, 1.75), (2.2, .12, .70), 24), None)
    def put(s, t): s.dennis("mum", .3, t)


@shot
class small(Room):                                                           # rule one: the feet find the floor
    def make(s): cam(((2.60, -1.62, 1.05), (.55, .02, .50), 36), ((2.45, -1.72, 1.05), (.35, .05, .48), 26), None)
    def put(s, t): u = t - s.q.get("go", 2.4); s.dennis("feet", .10 + max(0, u) if u < 1.9 else 2.0 + min(2.8, u - 1.9), t, still=0 < u < 2)


@shot
class soup(Room):                                                            # rule two: over the end of the mattress, like soup off a spoon
    def make(s): cam(((3.10, -1.60, 1.15), (1.05, .02, .46), 33), ((3.0, -1.72, 1.2), (.75, .05, .45), 26), None)
    def put(s, t): u = t - s.q.get("go", 1.6); s.dennis("up", clamp(u * s.q.get("rate", 1.0), 0, 3.6) if u > 0 else 0, t, still=0 < u < 3)


@shot
class on_floor(Room):                                                        # and there he is
    def make(s): cam(((2.35, -1.22, 1.35), (1.42, .02, .06), 34), ((2.5, -1.45, 1.05), (1.45, .02, .12), 32), None)
    def put(s, t): s.dennis("up", 5.6, t)


@shot
class walk(Room):                                                            # the floor again: two feet walk by, and then a wheel
    def make(s): cam(((2.64, -1.62, .20), (2.64, .05, -.06), 58), ((2.60, -1.66, .20), (2.60, .05, .13), 45), None)          # only his feet: that he brings the bed is for later
    def put(s, t): s.dennis("door_slow", s.q.get("from", 1.5) + t * s.q.get("rate", .55), t, still=True)


@shot
class rise(Room):                                                            # what is that
    def make(s): cam(((1.35, -1.66, 1.62), (2.55, .06, .52), 26), ((1.70, -1.72, 1.50), (2.35, .10, .55), 24), None)
    def put(s, t): s.dennis("door_slow", min(s.q.get("from", 3.0) + t * s.q.get("rate", .55), 4.6), t, still=True)


@shot
class hall(Room):                                                            # the doorway, from the hall
    def make(s): cam(((5.85, -.72, 1.62), (3.72, .03, .70), 31), ((6.05, -.95, 1.45), (3.85, .06, .72), 30), None)
    def put(s, t):
        run, a, z, back = s.q.get("run", "door_slow"), s.q.get("from", 3.5), s.q.get("till", 7.8), s.q.get("again"); sec = min(a + t, z)
        if back is None or t < back: s.dennis(run, sec, t, still=1 - ease((t - (z - a)) / .6))
        else: u = t - back; h = s.q.get("hit", 5.06); s.dennis(run, *(min(z, a + back), t) if u < .55 else (min(h - .32 + (u - .55), h + .9), t), still=1 - ease((u - 1.8) / .6), to=(h - .32, ease(u / .5)) if u < .55 else None)


class WithMum(Room):
    def make(s): bring("mum"); s.U = Mum(); s.view()


@shot
class flipflop(WithMum):                                                     # the hall floor: one slipper, one bare foot
    def view(s): cam(((4.55, -1.10, .13), (4.95, .06, .30), 32), ((4.45, -1.25, .15), (4.95, .06, .30), 28), None)
    def put(s, t): s.dennis("mum", .3, t); s.U.stand((5.75 - .62 * t, .05), math.pi, t, walk=t)


@shot
class mum_door(WithMum):                                                     # my mother
    def view(s): cam(((1.35, -.42, 1.02), (3.66, .02, 1.00), 34), ((.55, -.62, 1.00), (3.66, .10, .95), 32), (3.6, 0, 1.3), 4)
    def put(s, t): s.dennis("mum", .3, t); s.U.stand((3.66, .02), math.pi, t, look=(-.55, .02, .75), say={**lips("mum", t + s.a), "eyeBlink": blink(t, 1)}, arm=.0)


@shot
class one_eye(Room):                                                         # one of his eyes opens
    make = face.make
    def put(s, t): u = ease((t - .55) / .16); l = ease((t - .95) / .10); s.dennis("mum", .3, t, face=dict(eyeBlinkLeft=1 - u, eyeBlinkRight=1.0, eyeBlink=0, eyeWideLeft=.5 * l, browOuterUpLeft=.8 * u, jawOpen=lerp(.42, .05, u))); s.D.gaze(V((3.6, .3, 1.35))); s.D.show()


@shot
class escape(WithMum):                                                       # two seconds, without standing up
    def view(s): cam(((.95, -1.62, 1.55), (2.95, .22, .62), 25), ((.70, -1.70, 1.55), (2.55, .20, .62), 24), None)
    def put(s, t):
        k = 2.2 + .55 + t * s.q.get("rate", 1.0); s.dennis("mum", min(k, 5.9), t, face=dict(eyeBlink=0, eyeWide=1, jawOpen=.8, browInnerUp=1, mouthPucker=0, noseSneer=0), still=True); th = s.q.get("throw", 1.25); u = t - th; s.U.stand((3.02, .98), math.radians(205), t, look=(lerp(-.4, 3.9, ease((t - .3) / .9)), 0, .6), arm=1 if u < -.02 else 1, throw=ease((u + .12) / .14), lift=1)
        if u > 0: v = clamp(u / .42); a, b = V((2.55, .75, 1.35)), V((s.bed.location.x - .78, .06, .66)); s.U.held.location = a.lerp(b, v) + V((0, 0, .42 * 4 * v * (1 - v) * .5)); s.U.held.rotation_quaternion = Quaternion(Y, 9.4 * v) @ Quaternion(UP, .5)


@shot
class what_pay(WithMum):                                                     # she honestly doesn't know
    def view(s): cam(((1.55, -.72, 1.32), (3.02, .78, 1.17), 46), ((1.35, -.95, 1.30), (2.85, .62, 1.12), 38), (3.02, .98, 1.35), 2.8)
    def put(s, t): p = s.q.get("pay", 3.2); u = ease((t - p + .55) / .45); s.U.stand((3.02, .98), math.radians(215 - 0 * u), t, look=V((4.2, -.4, 1.1)).lerp(V((1.55, -.72, 1.32)), u), say={**lips("mum", t + s.a), "eyeBlink": max(blink(t, 2), bump(t, p + .85, .1, .05, .12)), "browOuterUp": .7 * ease((t - p) / .3), "browDown": .5 * (1 - u)}, frown=.5 * (1 - u)); s.U.held.location = (0, 0, -3); s.bed.location.x = -.38; s.D.start(V((0, 0, -4)), Quaternion(), (0, 0, 0)); s.D.show()


@shot
class and_you(what_pay):                                                     # she turns, slowly
    def view(s): cam(((1.75, -.40, 1.36), (3.02, .92, 1.26), 62), ((1.55, -.62, 1.34), (2.95, .80, 1.22), 50), (3.02, .98, 1.35), 2.4)
    def put(s, t): u = ease((t - .5) / 1.3); s.U.stand((3.02, .98), math.radians(340 - 120 * u), t, look=V((4.6, .5, 1.1)).lerp(V((1.75, -.40, 1.30)), ease((t - .3) / 1.2)), say={**lips("mum", t + s.a), "eyeBlink": bump(t, .35, .1, .05, .12)}, frown=.25 + .5 * u, stoop=.05 * u); s.U.held.location = (0, 0, -3); s.bed.location.x = -.38; s.D.start(V((0, 0, -4)), Quaternion(), (0, 0, 0)); s.D.show()


# ---- inside his head
class Head:
    def __init__(s, q): s.q, s.a, s.b = q, q["a"], q["b"]; s.o = Office(W); s.o.open(0); s.view(); s.o.stack("bed", 0); s.o.stack("door", 0)
    def view(s): h = (0, .05, 1.32); cam(((.10, -2.35, 1.46), (0, 0, 1.21), 45), ((.10, -2.35, 1.42), (0, .02, 1.22), 46), h, 5.6)
    def talk(s, t, **k): T = t + s.a; return s.o.pose(T, say=lips("brain", T), blink=k.pop("shut", blink(T, 3)), **k)


@shot
class b_feet(Head):
    def put(s, t): T = t + s.a; k, m, l = word("brain", "keep", s.a) - s.a, word("brain", "most", s.a) - s.a, word("brain", "lovely", s.a) - s.a; th = ease((t - k - .1) / .3) * (1 - ease((t - m + .15) / .2)); s.o.stack("bed", clamp((t - m - .1) * 7, 0, 5) if t > m else 0); s.o.stack("door", 0); s.talk(t, brow=.7 * th, look=(-.9 * th, -2.2, 1.33 + .75 * th), hand=.8 * th, tilt=.10 * ease((t - l) / .3), smile=.2 + .75 * ease((t - l + .1) / .4), shut=max(blink(T, 3), .55 * ease((t - l) / .4)))


@shot
class b_flat(Head):
    def put(s, t): k, n, f = [word("brain", w, s.a) - s.a for w in ("keep", "none", "else")]; th = ease((t - k - .1) / .25) * (1 - ease((t - n + .15) / .2)); g = ease((t - f + .9) / .4); s.o.stack("bed", 5 - 5 * ease((t - n - .1) / .5) if t < n + .7 else 0); s.talk(t, brow=.7 * th + .8 * g, look=(-.9 * th + .5 * g, -2.2, 1.33 + .75 * th - .75 * g), hand=.8 * th + .3 * g, smile=.3 - .25 * bump(t, n, .1, .7, .3) + .3 * g, tilt=.12 * g)


@shot
class b_wheels(Head):
    def put(s, t): k, o, w = [word("brain", x, s.a) - s.a for x in ("keep", "oh", "wheels")]; th = ease((t - k - .1) / .25) * (1 - ease((t - o + .1) / .15)); g = ease((t - o) / .18); l = ease((t - w) / .5); s.o.desk.data.energy = 8 + 22 * g; s.o.stack("bed", clamp((t - w) * 9, 0, 14)); s.o.stack("door", 3); s.talk(t, brow=.7 * th + 1.0 * g, look=(-.9 * th * (1 - g), -2.2, 1.33 + .75 * th * (1 - g)), hand=.8 * th + 1.0 * g, smile=.25 + .75 * l, lean=.10 * g)


@shot
class b_four(Head):
    def view(s): cam(((.12, -2.30, 1.42), (0, -.12, 1.17), 45), ((.12, -2.30, 1.42), (0, -.05, 1.20), 44), (0, -.2, 1.2), 4)
    def put(s, t): f, k, m, l = [word("brain", w, s.a) - s.a for w in ("four", "keep", "same", "lovely")]; th = ease((t - k - .1) / .25) * (1 - ease((t - m + .1) / .15)); s.o.stack("bed", 14); s.o.stack("door", 3 + clamp((t - f - .1) * 11, 0, 9)); s.talk(t, brow=.7 * bump(t, f, .2, .9, .3) + .6 * th, look=V((0, -2.2, 1.33)).lerp(V((.7, -1.0, .80)), bump(t, f - .1, .2, 1.0, .3)).lerp(V((-.7, -1.0, .80)), ease((t - k) / .3) * (1 - ease((t - l + .15) / .2))), smile=.25 + .3 * bump(t, f, .2, 1., .4) + .75 * ease((t - l + .1) / .35), tilt=.10 * ease((t - l) / .3), shut=max(blink(t + s.a, 3), .55 * ease((t - l) / .4)))


@shot
class b_seven(Head):                                                         # hook 3: he is up before you are
    def view(s): s.o.open(.35); cam(((.12, -2.30, 1.42), (0, -.12, 1.17), 45), ((.12, -2.30, 1.42), (0, -.05, 1.20), 44), (0, -.2, 1.2), 4)
    def put(s, t):
        n, o = word("brain", "seven", s.a) - s.a, word("brain", "objection", s.a) - s.a; s.o.stack("bed", 14); s.o.stack("door", 1); down = V((-.35, -.9, .78)); up = V((0, -2.2, 1.33))          # he counts, he notices you, he objects
        u = ease((t - s.q.get("up", 0)) / .35); g = ease((t - o + .12) / .16); s.talk(t, look=down.lerp(up, u), brow=.55 * u * (1 - g) + .9 * g, hand=.95 * g, smile=.15 + .45 * ease((t - o - .55) / .3), tilt=.05 * u, lean=.12 * g)


@shot
class b_none(Head):                                                          # the blind goes up, and there she is
    def __init__(s, q):
        super().__init__(q); s.o.day.location.z = -5; f = W + "/window.png"
        if os.path.exists(f):
            from office import EYES, WALL, picture; [picture(f, (ex * 1.02, WALL + .06, ez), (.98, .98), None, .72) for ex, ez in EYES]
    def put(s, t): n = word("brain", "none", s.a) - s.a; c = s.q.get("snap", 1.55); u = ease((t - c) / .12); s.o.open(u, (0,)); s.o.stack("bed", 14); s.o.stack("door", 3); tr = .02 * math.sin(t * 47) * ease((t - c - .2) / .3); s.talk(t, fear=ease((t - c - .10) / .22), look=V((0, -2.2, 1.33)).lerp(V((-1.3, -.28, 1.95)), bump(t, c + .02, .12, .45, .2)), tilt=tr, brow=.3, smile=.4)


@shot
class b_kept(Head):                                                          # what she did to the two piles
    def view(s): s.o.open(1); s.o.sun.data.energy = 30; cam(((.0, -1.95, 1.60), (0, -.42, .90), 39), ((.0, -2.05, 1.52), (0, -.40, .95), 42), (0, -.5, .9), 4)
    def put(s, t): d = s.q.get("drop", 2.3); u = max(0, t - d); s.o.stack("door", 3); s.o.stack("bed", 14, 0 if t < d else min(1.2, .10 * u + 1.9 * u * u)); [c.__setattr__("hide_render", c.hide_render or (t > d and c.location.z < DESK_)) for c in s.o.coins["bed"]]; T = t + s.a; s.o.pose(T, fear=.5, brow=.8, look=(-.285 + .57 * (1 - ease((t - d + .6) / .3)), -.6, .72), smile=0, blink=blink(T, 3)); s.o.pen.hide_render = True


# ---- the training room: forty beds, forty doors, forty Dennises
def bake(name, where):
    """What the people look like right now, as things that don't move (copies of them cost nothing)."""
    dg = bpy.context.evaluated_depsgraph_get(); C = bpy.data.collections.new(name)
    for o in where:
        if o.type not in ("MESH", "FONT") or o.hide_render: continue
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); n = bpy.data.objects.new(o.name + "_" + name, me); n.matrix_world = o.matrix_world.copy(); C.objects.link(n); [setattr(p, "use_smooth", p.use_smooth) for p in ()]
    return C


class Hall40:
    """A floor without end. Every bed has its own door, and no walls to go with it."""
    def __init__(s, q):
        s.q, s.a, s.b = q, q["a"], q["b"]; F = W + "/ph"; bring("dennis"); s.D = Dennis(); before = set(bpy.data.objects); M = dict(sheet=B.cloth_mat("sheet", F, (.86, .85, .83)), pillow=B.cloth_mat("pillow", F, (.90, .89, .86)), duvet=B.cloth_mat("duvet", F, (.62, .15, .05), .9), bedwood=R.surface("bedwood", F, "wood_table_001", .9, gain=1.0, rough=.42), steel=mat("steel", (.6, .6, .62), .3, 1), rubber=mat("rubber", (.03, .03, .035), .55), white=mat("white", (.80, .78, .73), .42), brass=mat("brass", (.83, .55, .22), .25, 1), dark=mat("dark", (.025, .025, .03), .35), led=mat("led", (1, .06, .03), 1, emit=7)); s.M = M; B.bed(F, M, 0); D = 2.05
        for y in (-GAP - .04, GAP + .04): R.box((.12, .09, TALL + .08), (D, y, TALL / 2 + .04), M["white"], .008)
        R.box((.12, 2 * GAP + .17, .09), (D, 0, TALL + .045), M["white"], .008); d = R.box((.80, .04, TALL - .02), (D + .42, GAP + .02, TALL / 2), M["white"], .006); R.ball(.03, (D + .75, GAP - .03, 1.0), M["brass"]); R.box((.17, .10, .08), (-.98, -.80, .62), M["dark"], .01); R.box((.34, .30, .58), (-.98, -.80, .29), M["bedwood"], .012); t = R.sign("7:00", (-.892, -.80, .622), 90, .062, M["led"], W + "/Fredoka.ttf")
        things = [o for o in bpy.data.objects if o not in before and o.type in ("MESH", "FONT")]; people = [o for o in bpy.data.objects if o in before and o.type == "MESH" and o.parent == s.D.rig]; s.PH = 22 if q.get("live", 1) else 1; bpy.context.view_layer.update(); SET = bake("set", things); s.C = []
        for k in range(s.PH): s.D.at("mum", .3, t=BREATH * k / s.PH); bpy.context.view_layer.update(); s.C.append(bake(f"man{k}", people))
        [setattr(o, "hide_render", True) for o in things + (people if not q.get("star") else [])]; s.I = []; NX, NY = 9, 9
        for i in range(NX):
            for j in range(NY):
                at = V(((i - 1) * 3.55, (j - (NY - 1) / 2) * 2.05, 0)); a = bpy.data.objects.new("i", None); a.instance_type = "COLLECTION"; a.instance_collection = SET; a.location = at; bpy.context.scene.collection.objects.link(a)
                if q.get("star") and i == 1 and j == (NY - 1) // 2: continue
                b = bpy.data.objects.new("m", None); b.instance_type = "COLLECTION"; b.instance_collection = s.C[0]; b.location = at; bpy.context.scene.collection.objects.link(b); s.I.append((b, (i * 7 + j * 3) % s.PH if q.get("mixed") else 0))
        R.box((60, 60, .1), (8, 0, -.05), R.surface("floor", F, "wood_floor", 1.7, gain=.8, bump=.6), 0); sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.62, .74, 1, 1); b.inputs[1].default_value = .75; l = bpy.data.lights.new("sun", "SUN"); l.energy, l.color, l.angle = 3.2, (1, .82, .60), .12; o = bpy.data.objects.new("sun", l); sc.collection.objects.link(o); o.rotation_euler = V((.55, .8, -.62)).to_track_quat("-Z", "Y").to_euler(); s.view()
    def view(s): cam(((2.1, -13.2, 7.4), (4.3, 1.2, .2), 46), ((1.2, -13.2, 5.6), (5.2, .6, .2), 40), None)
    def put(s, t): k = int((t / BREATH % 1) * s.PH); [setattr(b, "instance_collection", s.C[(k + p) % s.PH]) for b, p in s.I]


@shot
class training(Hall40): pass


@shot
class toe(Hall40):                                                           # in one of the beds, a foot
    def __init__(s, q): super().__init__(dict(q, live=0, star=1))
    def view(s): cam(((1.95, -1.05, 1.02), (.55, .10, .56), 34), ((2.15, -1.35, 1.0), (.45, .12, .58), 32), (.75, .05, .62), 3)
    def put(s, t):
        s.D.at("mum", .3, t=t); u = bump(t, s.q.get("move", 1.1), .10, .05, .16) + .7 * bump(t, s.q.get("move", 1.1) + .42, .10, .04, .3); s.D.turn("foot.R", Quaternion(Y, .55 * u)); s.D.turn("foot.R", Quaternion(UP, -.22 * u)); s.D.show()


# ---- my own bed
def blanket(x0, x1, m, half=.62, seed=4, feet=1.62, up=.0):
    """My blanket, with my feet at the far end."""
    NU, NV = 170, 120; vs = []
    for i in range(NU):
        for j in range(NV):
            u, v = i / (NU - 1), j / (NV - 1) * 2 - 1; y = v * (half + .30); x = x0 + (x1 - x0) * u; body = math.exp(-(y / .23) ** 4) * (.12 + .02 * math.cos(3 * x)) * (1 - ease((x - feet + .12) / .3)) ; legs = 0
            for sd in (-1, 1): legs += .15 * math.exp(-((x - feet) / .075) ** 2 - ((y - sd * .115) / .062) ** 2) + .035 * math.exp(-((y - sd * .115) / .07) ** 2) * (1 - ease((x - feet) / .15))
            d = max(0, abs(y) - half); z = TOP + .05 + body * .75 + legs + .022 * B.rumple(u * 2.6, v * 1.5, seed) + .008 * B.rumple(v * 4, u * 5, 1) + up; yy = y
            if d > 0: yy, z = math.copysign(half + .03 + .012 * math.sin(20 * x), y), z - d
            vs.append((x, yy, z))
    me = bpy.data.meshes.new("blanket"); me.from_pydata(vs, [], [(i * NV + j, i * NV + j + 1, (i + 1) * NV + j + 1, (i + 1) * NV + j) for i in range(NU - 1) for j in range(NV - 1)]); o = bpy.data.objects.new("blanket", me); bpy.context.scene.collection.objects.link(o); smooth(o, m); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .03; q.offset = 1; s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; return o


class Mine:
    """My room, seen from my pillow. The bed runs along +x, my head is at 0, the nightstand is on my right."""
    def __init__(s, q):
        s.q, s.a, s.b = q, q["a"], q["b"]; F, furn = W + "/ph", W + "/furn"; M = s.M = dict(wall=R.surface("wall", F, "painted_plaster_wall", 2.0, (.40, .47, .60), 1.35, .8, .35), floor=R.surface("floor", F, "wood_floor", 1.7, gain=.7, bump=.6), sheet=B.cloth_mat("sheet", F, (.80, .82, .86)), duvet=B.cloth_mat("duvet", F, (.13, .24, .42), 1.0), wood=R.surface("wood", F, "wood_table_001", .9, gain=.9, rough=.42), white=mat("white", (.80, .78, .73), .42), hall=R.surface("hall", F, "painted_plaster_wall", 2.0, (.80, .58, .36), 1.3, .8, .35), dark=mat("dark", (.022, .022, .026), .32, coat=.4), led=mat("led", (1, .05, .025), 1, emit=9), paper=mat("paper", (.95, .85, .35), .8), ink=mat("ink", (.05, .05, .08), .6), screen=mat("glow", (.7, .8, 1), 1, emit=2), brass=mat("brass", (.83, .55, .22), .25, 1))
        g = mat("water", (1, 1, 1), .02); g.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1; g.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33; M["glass"] = g; box = R.box
        box((7, 5, .1), (1.6, 0, -.05), M["floor"], 0); box((7, 5, .1), (1.6, 0, 2.75), M["white"], 0); box((7, .1, 2.8), (1.6, -1.55, 1.35), M["wall"], 0); box((7, .1, 2.8), (1.6, 1.9, 1.35), M["wall"], 0)
        for a, b in ((-1.6, -GAP), (GAP, 1.9)): box((.1, b - a, 2.8), (3.35, (a + b) / 2, 1.35), M["wall"], 0)
        box((.1, 2 * GAP, .75), (3.35, 0, TALL + .37), M["wall"], 0); [box((.14, .09, TALL + .08), (3.33, y, TALL / 2 + .04), M["white"], .008) for y in (-GAP - .04, GAP + .04)]; box((.156, 2 * GAP + .20, .12), (3.33, 0, TALL + .055), M["white"], .008); box((.1, 4, 2.8), (4.9, 0, 1.35), M["hall"], 0)
        q_ = box((2.2, 1.24, .22), (.92, 0, TOP - .11), M["sheet"], .055); s.blanket = blanket(.02, 2.02, M["duvet"]); box((.06, 1.36, .62), (2.06, 0, .31), M["wood"], .015); N = R.model(furn, "painted_wooden_nightstand", (.62, -.93, 0), 180, .56); s.make(); s.light()
    def clock(s, at, turn, texts):
        root = bpy.data.objects.new("clock", None); bpy.context.scene.collection.objects.link(root); body = R.box((.20, .085, .092), (0, 0, .048), s.M["dark"], .014); T = {}
        for k in texts: t = R.sign(k, (0, -.0445, .047), 0, .078, s.M["led"], W + "/Fredoka.ttf"); T[k] = t
        k = R.box((.10, .03, .012), (0, 0, .098), s.M["brass"], .005); [setattr(o, "parent", root) for o in (body, k, *T.values())]; root.location = at; root.rotation_euler.z = math.radians(turn); s.C, s.T, s.home, s.turned = root, T, V(at), math.radians(turn)
    def light(s):
        sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.6, .72, 1, 1); b.inputs[1].default_value = .16
        def lamp(at, to, watt, col, size): l = bpy.data.lights.new("a", "AREA"); l.energy, l.color, l.size = watt, col, size; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler()
        lamp((1.0, 1.75, 2.0), (.8, -.8, .5), 44, (1, .80, .56), .5); lamp((.2, .8, 2.6), (1.2, 0, .5), 16, (.72, .82, 1), 1.4); lamp((4.3, .1, 2.6), (3.4, 0, .9), 42, (1, .78, .50), .7)


@shot
class five(Mine):                                                            # five more minutes
    def make(s):
        s.clock((.60, -.86, .565), 180 + 28, ("7:00", "7:05", "7:10")); s.glass = R.lathe([(0, .004), (.026, .004), (.031, .10), (.029, .10), (.025, .010), (0, .010)], (.42, -.84, .565), s.M["glass"]); s.water = R.lathe([(0, .012), (.0245, .012), (.027, .062), (0, .062)], (.42, -.84, .565), s.M["glass"]); n = R.box((.075, .075, .002), (.80, -.80, .567), s.M["paper"], 0); bring("me"); s.P = Puppet("me", 1.0); cam(((-.02, .30, 1.00), (.555, -.86, .665), 46), ((-.10, .52, 1.02), (.62, -.80, .64), 42), (.6, -.86, .62), 4); s.morning()
    def morning(s):
        """Sun through a blind, on the wall behind the clock."""
        l = bpy.data.lights.new("sun", "AREA"); l.energy, l.color, l.size = 120, (1, .70, .36), .008; o = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(o); at, to = V((-.75, 1.7, 2.35)), V((.62, -1.5, .95)); o.location = at; o.rotation_euler = (to - at).to_track_quat("-Z", "Y").to_euler(); d = (to - at).normalized(); m = at + d * 1.1
        for i in range(-3, 9): k = R.box((.9, .003, .022), (0, 0, 0), s.M["white"], 0); k.location = m + V((0, 0, 1)) * (.046 * i - .10); k.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2); k.visible_camera = False
        for z, h in ((m.z - .52, .56), (m.z + .55, .56)): k = R.box((1.5, .003, h), (m.x, m.y, z), s.M["white"], 0); k.rotation_euler.z = math.atan2(d.y, d.x) + math.pi / 2; k.visible_camera = False
        for q in (-1, 1): k = R.box((.5, .003, 1.5), tuple(m + V((-d.y, d.x, 0)).normalized() * .50 * q), s.M["white"], 0); k.rotation_euler.z = math.atan2(d.y, d.x) + math.pi / 2; k.visible_camera = False
    def put(s, t):
        h1, h2, h3 = s.q.get("hits", (.62, 1.95, 2.75)); al = [(0, h1), (h2 - .30, h2), (h3 - .32, 99)]; on = any(a <= t < b for a, b in al); txt = "7:00" if t < h2 - .30 else "7:05" if t < h3 - .32 else "7:10"
        for k, o in s.T.items(): o.hide_render = k != txt or (on and int(t * 8) % 2 == 1)
        c = s.home.copy(); grab = ease((t - h3 - .28) / .55); jig = (.006 * math.sin(t * 95), .004 * math.cos(t * 83)) if on and t < h3 + .1 else (0, 0); c.x += jig[0]; c.y += jig[1]; pull = V((.10, -.12, .60)); c = c.lerp(pull, grab); c.z += .16 * math.sin(math.pi * clamp(grab)) * (grab < 1); s.C.location = c; s.C.rotation_euler = (.5 * grab, 0, s.turned + 6 * jig[0] + .4 * grab); s.C.hide_render = grab >= 1
        # the hand: first the table, then the water, then the clock
        top = .60; K = [(-.30, (.22, -.38, .50)), (.12, (.36, -.66, .92)), (.24, (.50, -.70, top)), (.38, (.44, -.74, .84)), (h1 - .06, (.60, -.86, .86)), (h1, (.60, -.85, .690)), (h1 + .10, (.60, -.85, .695)), (h1 + .9, (.61, -.83, .700)), (h2 - .10, (.61, -.83, .705)), (h2 - .05, (.60, -.85, .90)), (h2, (.60, -.85, .688)), (h2 + .5, (.60, -.84, .695)), (h3 - .06, (.60, -.84, .70)), (h3 + .02, (.60, -.84, .80)), (h3 + .22, (.60, -.85, .690)), (h3 + .28, (.60, -.85, .690)), (h3 + .83, tuple(pull + V((0, .01, .125)))), (99, tuple(pull + V((0, .01, .10))))]
        K = [(a, V(p) + (V((-.003, -.112, .055)) if .45 < a < h3 + .3 else V((0, 0, 0)))) for a, p in K]          # beside the numbers, not in front of them
        j = max(i for i, k in enumerate(K) if k[0] <= t) if t >= K[0][0] else 0; a, b = K[j], K[min(j + 1, len(K) - 1)]; u = clamp((t - a[0]) / max(.01, b[0] - a[0])); at = V(a[1]).lerp(V(b[1]), ease(u) if b[0] - a[0] > .12 else u); at = V(c) + V((0, .01, .125)) if grab > 0 else at
        P = s.P; hip = (P.rest["upperleg01.L"].translation + P.rest["upperleg01.R"].translation) / 2; P.start(V((.58, -.07, .47)), Quaternion(UP, math.radians(90)) @ Quaternion(X, math.radians(-90)) @ Quaternion(), hip); sh = P.head_of("upperarm01.R"); d = (at - sh); f = V((d.x * .5 + .15, d.y, -.18)); wr = at - f.normalized() * .085; P.reach("upperarm01.R", "lowerarm01.R", "wrist.R", wr, sh + V((.55, -.2, .55))); P.hold("R", f, V((0, 0, -1))); P.curl("R", 22 + 34 * ease((t - h3 - .1) / .15), 14); P.show()
        g = ease((t - .24) / .10) if t < .34 else 1; fall = clamp((t - .26) / .34); k = Quaternion(V((.8, .6, 0)), 1.62 * fall ** 1.6)
        for o in (s.glass, s.water): o.rotation_mode = "QUATERNION"; o.rotation_quaternion = k; o.location = V((.42, -.84, .565)) + V((-.10 * fall, .05 * fall, .028 * math.sin(math.pi * min(1, fall)) + (.024 if fall >= 1 else .024 * fall)))
        s.water.hide_render = fall > .6


@shot
class working(Mine):                                                         # where I have been the whole time
    def make(s):
        s.clock((.72, -.86, .565), 180 + 62, ("8:59",)); x, z = .55, .672; R.model(W + "/furn", "classic_laptop", (x, .02, z), 270, .27); bring("mum"); s.U = Mum(); f = W + "/laptop.png"
        if os.path.exists(f): from office import picture; picture(f, (x + .1015, .02, z + .164), (.216, .176), None, 1.1).rotation_euler = (math.pi / 2, 0, -math.pi / 2)          # what I have been looking at all morning
        cam(((-.36, .0, 1.36), (1.72, .0, .86), 27), ((-.34, .0, 1.30), (1.7, 0, .88), 24), None)
    def put(s, t): r = s.q.get("raise", 1.55); s.U.stand((2.62, .0), math.pi, t, look=(-.34, 0, 1.24), arm=ease((t - r) / .45), lift=1, say={"eyeBlink": blink(t, 4)}, frown=.75)


@shot
class up_again(Room):                                                        # the first picture of the film again, only the trousers are mine
    def __init__(s, q): s.q, s.a, s.b = q, q["a"], q["b"]; s.M, s.bed = B.build(W + "/ph", W + "/furn", 0); B.lamps(); bring("me"); s.D = B.Dennis("me", 1.0); L = lambda a, b: (s.D.rest[a].translation - s.D.rest[b].translation).length; s.D.leg = (L("upperleg01.L", "lowerleg01.L") + L("lowerleg01.L", "foot.L")) / .84; s.D.arm = (L("upperarm01.L", "lowerarm01.L") + L("lowerarm01.L", "wrist.L")) / .59; s.D.moment = lambda *a, **k: Dennis.moment(s.D, *a, **k); s.D.at = lambda *a, **k: Dennis.at(s.D, *a, **k); feet_land.make(s)
    put = feet_land.put


# ---- filming: the place is drawn once; after that only the parts of the picture where something moved
class Watch:
    """Knows where everything is in the picture, and so what has changed."""
    def __init__(s, sc):
        s.sc = sc; s.w, s.h = SIZE; s.look()
    def look(s):
        s.count = len(bpy.data.objects); s.L = [o for o in bpy.data.objects if o.type in ("MESH", "FONT")]; s.soft = {o.name for o in s.L if any(m.type == "ARMATURE" for m in o.modifiers)}; s.box = {o.name: np.array([list(c) for c in o.bound_box]) for o in s.L if o.name not in s.soft}; s.sun = next((o.matrix_world.to_3x3() @ V((0, 0, -1)) for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None); s.lamps = [o for o in bpy.data.objects if o.type == "LIGHT"]; s.copies = [o for o in bpy.data.objects if o.instance_type == "COLLECTION" and o.instance_collection]
    def now(s):
        if len(bpy.data.objects) != s.count: s.look()          # a coin that wasn't there before
        dg = bpy.context.evaluated_depsgraph_get(); out = {}
        for o in s.L:
            if o.hide_render: out[o.name] = None; continue
            if o.name in s.soft: m = o.evaluated_get(dg).data; c = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
            else: c = s.box[o.name]
            M = np.array(o.matrix_world); out[o.name] = (c @ M[:3, :3].T + M[:3, 3]).astype(np.float32)
        light = tuple(round(o.data.energy, 2) for o in s.lamps) + tuple(round(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value, 2) for m in bpy.data.materials if m.name.startswith("sky")) + tuple(sorted({o.instance_collection.name for o in s.copies}))          # the 81 sleepers are copies: they breathe by swapping the original
        return out, light
    def sign(s, st): import hashlib; h = hashlib.md5(repr(st[1]).encode()); [h.update(k.encode() + (b"-" if v is None else np.round(v[::7], 3).tobytes())) for k, v in st[0].items()]; return h.hexdigest()
    def pix(s, P):
        cam = s.sc.camera; M = np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=s.w, y=s.h)) @ np.array(cam.matrix_world.inverted()); q = np.c_[P, np.ones(len(P))] @ M.T; return q[:, :2] / np.maximum(1e-4, q[:, 3:]) * .5 + .5, q[:, 3]
    def changed(s, a, b):
        """The part of the picture that differs between two moments, as boxes (0..1). None: draw everything."""
        if a[1] != b[1]: return None
        GX, GY = 36, 36; grid = np.zeros((GY, GX), bool)
        for k in {**a[0], **b[0]}:
            p, q = a[0].get(k), b[0].get(k)
            if p is None and q is None: continue
            if p is None or q is None: mv = [x for x in (p, q) if x is not None]
            else:
                far = np.abs(p - q).max(1) > .0006
                if not far.any(): continue
                mv = [p[far], q[far]] if k in s.soft else [p, q]
            for x in mv:
                P = [x]
                if s.sun is not None and s.sun.z < -.1: d = np.array(s.sun); P.append(x + d * (np.maximum(0, x[:, 2:]) / -d[2]))
                for i, y in enumerate(P):
                    uv, z = s.pix(y); ok = z > .08
                    if not i and (~ok).any() and k in s.soft: return None
                    uv = uv[ok]
                    if not len(uv): continue
                    if k not in s.soft or i: x0, y0, x1, y1 = *uv.min(0), *uv.max(0); grid[max(0, int(y0 * GY)):max(0, int(y1 * GY) + 1), max(0, int(x0 * GX)):max(0, int(x1 * GX) + 1)] = True
                    else: c = (uv * (GX, GY)).astype(int); c = c[(c >= 0).all(1) & (c[:, 0] < GX) & (c[:, 1] < GY)]; grid[c[:, 1], c[:, 0]] = True
        from scipy import ndimage; grid = ndimage.binary_dilation(grid, np.ones((5, 5)), iterations=1); lab, n = ndimage.label(grid, np.ones((3, 3))); B = [[sl[1].start / GX, sl[1].stop / GX, sl[0].start / GY, sl[0].stop / GY] for sl in ndimage.find_objects(lab)]
        area = lambda g: (g[1] - g[0]) * (g[3] - g[2]) + .03
        while True:
            for i in range(len(B)):
                j = next((j for j in range(i) if area(u := [min(B[i][0], B[j][0]), max(B[i][1], B[j][1]), min(B[i][2], B[j][2]), max(B[i][3], B[j][3])]) <= area(B[i]) + area(B[j])), None)
                if j is not None: B[j] = u; del B[i]; break
            else: break
        return None if sum(map(area, B)) > .80 else B


LOOPED = 66          # a shot of a sleeping man: one breath, over and over
def film(S, sc, q, spp, plate_spp):
    from PIL import Image, ImageFilter
    d = f"{W}/frames/{'wide' if WIDEF else 'tall'}/{q['name']}"; os.makedirs(d, exist_ok=True); n = LOOPED if q.get("loop") == 0 else round(q["b"] * FPS) - round(q["a"] * FPS); on = q.get("on", 1); w, h = SIZE; r = sc.render; T0 = time.time(); eye = None; plates = {}; seen = {}; N = A = 0; last = None; tmp = f"{d}/drawing.png"; must = set(json.load(open(W + "/must.json")).get(q["name"], ())) if os.path.exists(W + "/must.json") else (); sc.cycles.use_adaptive_sampling = False; sc.cycles.denoising_prefilter = "FAST"; sc.cycles.denoising_quality = "BALANCED"
    def draw(k, box=None):
        r.use_border = r.use_crop_to_border = box is not None; r.use_persistent_data = k == spp              # keeping the scene in memory is faster, but then Blender ignores a new number of samples
        if box: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box
        sc.cycles.samples = k; r.filepath = tmp; bpy.ops.render.render(write_still=True); return Image.open(tmp).convert("RGB")
    if os.path.exists(f"{d}/0000.png"): S.put(0); bpy.context.view_layer.update(); eye = Watch(sc); now = eye.now(); plates[now[1]] = now, Image.open(f"{d}/0000.png").convert("RGB")          # going on with a shot: the same background as before
    for i in range(n):
        f = f"{d}/{i:04d}.png"
        if os.path.exists(f): continue
        k = i if i in must or any(a <= i / FPS < b for a, b in q.get("fast", ())) else i - i % on; S.put(k / FPS); bpy.context.view_layer.update(); eye = eye or Watch(sc); now = eye.now(); g = eye.sign(now)
        if g not in seen:
            L = now[1]; whole = [None] if L not in plates else eye.changed(plates[L][0], now)
            if L not in plates or whole is None:
                steady = L not in plates and (i == 0 or L == last)                                    # a lamp that is still changing gets no plate of its own
                im = draw(plate_spp if steady else spp); A += 1
                if steady: plates[L] = now, im
            else:
                im = plates[L][1]
                for x0, x1, y0, y1 in whole: X0, X1, Y0, Y1 = round(x0 * w), round(x1 * w), round(y0 * h), round(y1 * h); new = im.copy(); new.paste(draw(spp, (X0 / w, X1 / w, Y0 / h, Y1 / h)), (X0, h - Y1)); e = w // 90; m = Image.new("L", (w, h), 0); inner = (0 if x0 <= 0 else int(x0 * w) + 2 * e, 0 if y1 >= 1 else int((1 - y1) * h) + 2 * e, w if x1 >= 1 else int(x1 * w) - 2 * e, h if y0 <= 0 else int((1 - y0) * h) - 2 * e); m.paste(255, inner); im = Image.composite(new, im, m.filter(ImageFilter.BoxBlur(e))); A += (x1 - x0) * (y1 - y0)
            seen[g] = im; N += 1; last = L
        seen[g].save(f + ".tmp", "PNG"); os.replace(f + ".tmp", f)
    print(f"DONE {q['name']}: {n} frames, {N} drawn, {A / max(1, N):.0%} of the picture on average, {time.time() - T0:.0f} s", flush=True)


if __name__ == "__main__" and len(sys.argv) > 2:
    what, name = sys.argv[2:4]; z = opt("--size", 60 if what == "shot" else 40); SIZE = (round(1920 * z / 100) // 2 * 2, round(1080 * z / 100) // 2 * 2) if WIDEF else (round(1080 * z / 100) // 2 * 2, round(1920 * z / 100) // 2 * 2)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    q = next((x for x in J["shots"] if x["name"] == name), dict(name=name, a=0, b=4)); sc = studio(SIZE, opt("--spp", 8 if what == "shot" else 10)); S = SHOTS[q.get("film", name)](q)
    if what == "still":
        T = [a for a in sys.argv[4:] if a.replace(".", "").isdigit()][:1]; out = next((a for a in sys.argv[4:] if a.endswith(".png")), f"{W}/still_{name}.png"); S.put(float(T[0]) if T else 1.0); sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print("still", name)
    if what == "shot": film(S, sc, q, opt("--spp", 5), opt("--plate", 32))
