"""The rest of Gerald's story. python film_full.py <work folder> shot <name> | still <name> <second> ... | jar | hallstill      Uses everything from film.py; the timeline is full.py."""
import json, math, os, shutil, sys, time
import bpy
from mathutils import Quaternion, Vector as V
import film as F, full as T, restaurant as R
from film import CAM, FPS, HIM, W, Y, at, blink, clamp, ease, lerp, lips, project, steps, up
from people import mat
from puppet import Puppet

F.TAKES = json.load(open(W + "/take_full.json")); F.STORY = json.load(open(W + "/story_f/story_full.json")); F.W = W
F.VIEWS.update(hello=dict(pos=(1.74, .50, .98), to=(-.05, .03, .92), lens=25, focus=(.1, 0, 1.0), f=3.5), floor2=dict(F.VIEWS["floor"], to=(1.08, 0, 0.5), lens=25), face2=dict(pos=(2.60, -.98, .97), to=(2.57, 0, .90), lens=43, focus=(2.52, -.05, .87), f=2.4), roll=dict(pos=(3.74, -.30, .15), to=(1.60, .13, .42), lens=27, focus=(2.70, .02, .06), f=4), plank=dict(pos=(.34, -1.02, .98), to=(-.44, 0, .80), lens=33, focus=(-.36, 0, .86), f=2.6), jar=dict(pos=(3.03, -.98, .95), to=(3.01, -.22, .85), lens=46, focus=(2.97, -.30, .80), f=2.2), stand=dict(pos=(3.00, -2.02, 1.18), to=(3.05, 0, 1.05), lens=28, focus=(2.9, 0, 1.1)),
               fork=dict(pos=(3.02, -.86, 1.24), to=(3.46, 0, 1.04), lens=38, focus=(3.37, -.02, 1.02), f=3), think=dict(pos=(3.42, -.78, 1.26), to=(2.66, 0, 1.24), lens=36, focus=(2.70, 0, 1.28), f=2.4), fall2=dict(pos=(3.35, -1.65, .80), to=(2.0, .1, .85), lens=27, focus=(2.1, 0, .8), f=3))
PROUD = dict(browOuterUp=.75, eyeBlink=.22, mouthPress=.35, mouthSmile=.25); HELP = dict(eyeWide=.7, browInnerUp=.8, jawOpen=.25, mouthStretch=.4); SMUG = dict(mouthSmile=.42, browOuterUp=.6, browInnerUp=.2, eyeWide=.2); JAR, PLATE, FOOD = V((2.97, -.30, .80)), V((2.75, 0, .75)), V((3.385, -.01, 1.02))
def toward(p, eye, tilt=0): d = (p - eye).normalized(); return d, up + V((tilt, 0, 0))


def gerald(n, t):
    """What Gerald does with his head, eyes and face, on top of the recording."""
    say = lips(t, "gerald")
    if n == "enter": u = ease((t - .55) / .3); m, f = dict(eyes=V((4, 0, 1)), swing=V((.16, .30, -.10))), {k: lerp(PROUD.get(k, 0), HELP.get(k, 0), u) for k in {*PROUD, *HELP}}
    elif n == "roll": m, f = dict(eyes=V((3, 0, .1))), dict(browInnerUp=.7, mouthFrown=.4, eyeWide=.3)
    elif n in ("plank", "pay"):
        cam = V(F.VIEWS["plank"]["pos"]); eye = V((-.36, 0, .87)); d, z = toward(cam, eye, .35); ask = n == "pay"; look = cam if not ask else steps(t, [(0, cam), (24.95, V((.3, -.6, .1)))], .25); m = dict(head=(d, z + V((0, 0 if not ask else .12, 0)), 1), eyes=look); f = dict(SMUG) if not ask else dict(browInnerUp=.75, browOuterUp=.4, mouthSmile=steps(t, [(0, .25), (24.2, 0)]), mouthFrown=steps(t, [(0, 0), (24.2, .35)]), eyeWide=.15); f["eyeBlink"] = blink(t, (5.95, 7.35, 8.2, 22.95, 24.05, 25.1))
    elif n == "push": go = ease((t - 28.5) / .35); listen = V((2.55, -1.1, .9)); m = dict(eyes=listen.lerp(V((2.6, 0, .05)), go)); m.update({} if go else dict(butler=True)); f = {k: lerp(PROUD.get(k, 0), dict(browDown=.55, mouthSmile=.5, mouthPress=.3).get(k, 0), go) for k in ("browOuterUp", "mouthPress", "mouthSmile", "browDown", "eyeBlink")}; f["eyeBlink"] = max(f["eyeBlink"], blink(t, (26.4, 27.9)))
    elif n in ("arrive", "close_"): u = 1 if n == "close_" else ease((t - 35.25) / .45); cam = V((2.75, -1.3, .80)); m = dict(down=u, eyes=V((3.2, 0, .3)).lerp(steps(t, [(0, JAR), (36.95, cam), (40.45, V((2.8, -.9, 1.0)))], .12), u)); f = dict(mouthSmile=lerp(.5, .55, u), browDown=.5 * (1 - u), browOuterUp=.65 * u, eyeWide=.2 * u, eyeBlink=blink(t, (36.2, 37.3, 39.1, 40.4, 41.6)))
    elif n.startswith("try"): m, f = dict(eyes=V((4, 0, 1.2))), dict(HELP, eyeWide=1)
    elif n == "ride": m, f = dict(butler=True, eyes=V((3.6, 0, 1.0))), dict(browInnerUp=.6, eyeWide=.6, mouthPress=.8, mouthRollLower=.5, eyeBlink=blink(t, (52.2,)))
    elif n in ("stand", "fork", "bowtalk"):
        eye = V((2.64, 0, 1.33)); her = V((3.66, 0, 1.18)); talk = steps(t, [(0, 0), (62.42, 1)], .3); d, z = toward(her.lerp(V((3.0, -2.0, 1.45)), talk), eye); m = dict(butler=True, head=(d, z, 1), eyes=her.lerp(V((3.0, -2.0, 1.35)), talk)); f = dict(browOuterUp=.7, mouthSmile=.35, eyeWide=.1, eyeBlink=blink(t, (55.7, 56.7, 58.4, 62.5, 64.7, 66.2, 67.3)))
        if 62.6 < t: f.update(browOuterUp=0, browOuterUpLeft=steps(t, [(0, .3), (63.4, 1)]), browDownRight=steps(t, [(0, 0), (63.4, .5)]), mouthSmile=.15)
    elif n == "coins": m, f = dict(butler=True), {}
    elif n == "think": cam = V((3.42, -.78, 1.26)); eye = V((2.66, 0, 1.30)); look = steps(t, [(0, cam), (67.95, JAR), (68.85, PLATE), (69.45, JAR), (69.95, cam)], .11); head = steps(t, [(0, cam), (67.95, cam.lerp(JAR, .30)), (68.85, cam.lerp(PLATE, .35)), (69.45, cam.lerp(JAR, .30)), (69.95, cam)], .2); d, z = toward(head, eye); m = dict(butler=True, head=(d, z, 1), eyes=look); g = steps(t, [(0, 0), (70.05, 1)], .3); f = dict(browOuterUp=.35 + .4 * g, browInnerUp=.25 * (1 - g), eyeSquint=.35 * (1 - g), mouthSmile=.65 * g, mouthPress=.4 * (1 - g), eyeBlink=blink(t, (67.9, 69.4)))
    else: m, f = {}, dict(PROUD)
    f = dict(f); f.update(say); return m, f


def margaret(n, t):
    say = lips(t, "margaret"); cam = V((2.86, -.60, 1.16)); him = V((2.62, 0, .86)); m, f = dict(look=V((1.5, 0, .7))), dict(browInnerUp=.4, mouthSmile=.3)
    if n == "wait": m = dict(look=steps(t, [(0, V((1.2, .2, 1.0))), (8.95, cam), (10.9, V((1.2, .2, 1.0)))], .3), tilt=.05); f = dict(mouthSmile=.55, browInnerUp=.35, eyeBlink=blink(t, (8.9, 10.2, 10.85)))
    if n == "arrive": m = dict(look=steps(t, [(0, V((1.6, 0, .6))), (33.0, V((2.3, 0, .6))), (34.0, him), (36.2, V((3.05, -.1, .1))), (36.95, him)], .35)); f = dict(browInnerUp=.6, eyeWide=.3, mouthSmile=.05, eyeBlink=blink(t, (32.9, 34.0, 36.15, 37.0)))
    if n == "longer": peek = steps(t, [(0, 0), (42.35, 1), (43.40, 0)], .5); m = dict(lean=.34 * peek, look=steps(t, [(0, him), (42.3, V((2.95, -.15, .10))), (43.45, V((3.40, -.22, .95))), (44.45, cam)], .32), tilt=.10 * steps(t, [(0, 0), (44.5, 1)])); f = dict(browInnerUp=.55, mouthSmile=steps(t, [(0, .05), (44.4, .30)]), eyeWide=.15, eyeBlink=blink(t, (42.3, 43.4, 44.4, 46.5)))
    if n in ("stand", "fork", "bowtalk"):
        his = V((2.66, 0, 1.28)); out = V((3.0, -2.0, 1.25)); m = dict(look=steps(t, [(0, his), (56.75, out), (58.9, his), (59.2, FOOD), (61.28, V((2.9, -1.2, 1.35)) if n == "fork" else FOOD), (62.6, out), (63.5, his), (64.9, out), (66.3, FOOD)], .3), stab=FOOD, fork=steps(t, [(0, 0), (59.55, .55), (60.55, .93)], .75)); m["fork"] = m["fork"] if t > 59.5 else 0; f = dict(mouthSmile=steps(t, [(0, .75), (61.3, .15)]), browInnerUp=.5, cheekSquint=.3, eyeBlink=blink(t, (55.4, 56.7, 58.8, 59.5, 61.25, 62.55, 63.5, 64.85, 66.25)))
    if say: f.update(say)
    return m, f


class Scene(F.Shot):
    def __init__(s, name, pct=60, spp=6, pspp=36):
        d = next(x for x in F.STORY["shots"] if x["name"] == name and x["dir"].startswith("full/")); n = next(x for x in [*T.NEW, T.INSERT] if x[0] == name); d = dict(d, a=n[1], b=n[2]); s.d, s.name, s.a, s.b, (s.c0, s.speed) = d, name, d["a"], d["b"], n[5]; s.dir = f"{W}/frames/{d['dir']}"; s.k = name; os.makedirs(s.dir, exist_ok=True); s.F = F.Film(); s.pct, s.spp, s.pspp = pct, spp, pspp; s.F.camera(**F.VIEWS[n[3]]); s.F.quality(pct, spp); s.sc = bpy.context.scene; F.use(n[4]); s.ride = name in ("enter", "roll", "push", "ride", "try400", "try1600", "try2500"); M = s.F.M
        s.coins = [(c, F.put_coin(M), *F.pile(i)) for i, c in enumerate(F.STORY["coins"][:8])]; card = R.box((.085, .004, .046), (3.085, -.315, .7655), M["white"], .001); card.rotation_euler = (-.12, 0, .05); t = R.sign("TIPS", (3.085, -.3178, .7655), 3, .031, M["black"], W + "/Fredoka.ttf"); t.data.extrude = .0003; t.rotation_euler = (math.pi / 2 - .12, 0, .05)
        if name in ("wait", "tips"):                                           # he is on the floor somewhere else
            for o in bpy.data.objects:
                if o.parent in (s.F.G.rig, s.F.wheel, s.F.post) or o in [s.F.plate, *s.F.balls]: o.hide_render = True
    def clock(s, t): return max(0, s.c0 + (t - s.a) * s.speed)
    def set(s, t, key=None):
        X = s.F; c = s.clock(t); mg, fg = gerald(s.name, t); mm, fm = margaret(s.name, t); F.gerald(X.G, c, mg); F.margaret(X.L, 0, mm); X.things(c); X.G.face(None, **fg); X.L.face(None, **fm); X.G.show(); X.L.show(); fall = []
        for tc, o, p, q in s.coins:
            d = tc - t; o.location = p + V((0, 0, 4.5 * max(0, d) ** 2)) if d < .36 else V((0, 0, -3)); o.rotation_quaternion = q @ Quaternion(V((1, .3, 0)).normalized(), 14 * max(0, d)) if d > 0 else q; d < .40 and fall.append(o.location.copy())
        pts = lambda P, B: [P.head_of(b) for b in B]; arm = lambda q: [f"upperarm01.{q}", f"lowerarm01.{q}", f"wrist.{q}", f"finger3-3.{q}"]; body = ["spine05", "spine03", "spine01", "neck01"]; leg = [f"{b}.{q}" for b in ("upperleg01", "lowerleg01", "foot") for q in "LR"]; rnd = lambda L: tuple(round(x, 4) for p in L for x in p); fr = lambda d: tuple(sorted((k, round(v, 2)) for k, v in d.items() if v > .004)); H = lambda P: [P.head_of("neck03"), P.head_of("head"), P.tail_of("head")]; eye = lambda P: rnd([P.tail_of("eye.L")]); g = body + leg + arm("L") + arm("R")
        lb = body + leg + arm("R") + ["upperarm01.L"]; la = arm("L"); near = [o.location for o in X.balls + [X.plate, X.wheel]]
        return dict(gb=(rnd(pts(X.G, g)), pts(X.G, g), .15), gh=(rnd(H(X.G)) + fr(fg) + eye(X.G), H(X.G), .15), lb=(rnd(pts(X.L, lb)), pts(X.L, lb), .15), la=(rnd(pts(X.L, la)), pts(X.L, la), .16), lh=(rnd(H(X.L)) + fr(fm) + eye(X.L), H(X.L), .17), props=(rnd([o.location for o in X.shaky]), [o.location for o in X.shaky], .20), balls=(rnd(near), near, .22), coins=(rnd([o.location for _, o, _, _ in s.coins]), fall, .035))


# ---- twenty first days at once
class Hall:
    def __init__(s, pct=60, spp=6):
        s.a, s.b = next((x["a"], x["b"]) for x in F.STORY["shots"] if x["name"] == "hall"); s.dir = f"{W}/frames/full/hall"; os.makedirs(s.dir, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = s.sc = bpy.context.scene; M = s.M = dict(steel=mat("steel", (.72, .72, .74), .22, 1), black=mat("black", (.02, .02, .022), .45), red=mat("red", (.55, .02, .03), .3, coat=.8), meat=mat("meat", (.115, .032, .012), .38, coat=.5)); F.bring("gerald"); G = Puppet("gerald", .85); s.eyes(); s.units = []; skip = ("teeth", "tongue", "eyelashes")
        for o in [o for o in bpy.data.objects if o.parent == G.rig and any(k in o.name for k in skip)]: bpy.data.objects.remove(o)
        G.meshes = [o for o in G.meshes if o.name in bpy.data.objects] if False else [o for o in bpy.data.objects if o.type == "MESH" and o.parent == G.rig and o.data.shape_keys]
        for o in bpy.data.objects:
            for q in o.modifiers:
                if q.type == "SUBSURF": q.render_levels = 0
        G.face(None, **HELP); wheel, post = F.unicycle(M); plate = R.lathe([(0, .004), (.13, .004), (.165, .010), (.182, .018), (.186, .015), (.165, .002), (.13, -.004), (0, -.004)], (0, 0, 0), M["steel"]); plate.scale = (1, .8, 1); balls = [F.meatball(M, i) for i in range(5)]
        for i in range(20):
            home = bpy.data.objects.new(f"lane{i}", None); sc.collection.objects.link(home); home.location = ((i // 4) * 2.5, (i % 4) * 1.55, 0); copy = {}
            def twin(o, par=None):
                n = o if i == 19 else o.copy(); i == 19 or sc.collection.objects.link(n); copy[o] = n; n.parent = par if par is not None else copy.get(o.parent, o.parent); return n
            kids = [o for o in bpy.data.objects if o.parent == G.rig]; rig = twin(G.rig, home); wk, pk = [[o for o in bpy.data.objects if o.parent == x] for x in (wheel, post)]; w, p = twin(wheel, home), twin(post, home); [twin(o, w) for o in wk]; [twin(o, p) for o in pk]
            for o in kids:
                n = twin(o, rig)
                for q in n.modifiers:
                    if q.type == "ARMATURE": q.object = rig
            P = object.__new__(Puppet); P.__dict__.update(G.__dict__); P.rig = rig; P.basis, P.sx, P.used, P.moves = {}, {}, set(), set(); pl = twin(plate, home); bs = [twin(b, home) for b in balls]; [setattr(o, "rotation_mode", "QUATERNION") for o in (w, p, pl, *bs)]; s.units.append((f"hall{i}", P, w, p, pl, bs))
        g = bpy.data.materials.new("grid"); g.use_nodes = True; t = g.node_tree; b = t.nodes["Principled BSDF"]; co = t.nodes.new("ShaderNodeTexCoord"); br = t.nodes.new("ShaderNodeTexBrick"); br.offset = 0; br.inputs["Scale"].default_value = 1; br.inputs["Brick Width"].default_value = br.inputs["Row Height"].default_value = .5; br.inputs["Mortar Size"].default_value = .008; br.inputs["Color1"].default_value = br.inputs["Color2"].default_value = (.30, .35, .42, 1); br.inputs["Mortar"].default_value = (.75, .85, .95, 1); t.links.new(co.outputs["Object"], br.inputs["Vector"]); t.links.new(br.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .45; R.box((60, 60, .1), (5, 2, -.05), g, 0)
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .58, .75, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
        for p, e, z, c in (((14, -4, 9), 1500, 5, (1, .93, .82)), ((2, 9, 8), 900, 5, (.75, .86, 1))): l = bpy.data.lights.new("l", "AREA"); l.energy, l.size, l.color = e, z, c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V((5, 2.3, .5)) - V(p)).to_track_quat("-Z", "Y").to_euler()
        X = object.__new__(F.Film); X.night = False; X.camera(pos=(17.2, 1.1, 4.3), to=(7.2, 2.35, .55), lens=30, focus=(10, 2.3, .8), f=11); X.quality(pct, spp); s.spp = spp
    def eyes(s):
        m = bpy.data.materials.new("eyes"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{W}/eye_blue.png"); t.links.new(n.outputs["Color"], b.inputs["Base Color"]); t.links.new(n.outputs["Alpha"], b.inputs["Alpha"]); bpy.data.objects["gerald.high-poly"].material_slots[0].material = m
    def set(s, t):
        for i, (k, P, w, p, pl, bs) in enumerate(s.units):
            u = (t - s.a) + .37 * i; c = u % 1.75; F.use(s.units[(i + 7 * (int(u / 1.75) % 2)) % 20][0]); F.gerald(P, c, dict(eyes=V((6, 0, 1)))); P.show(); wx, wz, wa = at("wheel", c); w.location = p.location = (wx, 0, wz); w.rotation_quaternion = Quaternion(Y, wa); p.rotation_quaternion = Quaternion(Y, at("lean", c)); tx, tz, ta = at("tray", c); pl.location = (tx, 0, tz); pl.rotation_quaternion = Quaternion(Y, ta)
            for j, (o, (x, z)) in enumerate(zip(bs, at("balls", c))): o.location = (x, (.03, -.035, .02, -.02, .04)[j], z)
        bpy.context.view_layer.update()
    def film(s):
        t0, N = time.time(), 0
        for n in range(round(s.a * FPS), round(s.b * FPS)):
            f = f"{s.dir}/{n - round(s.a * FPS):05d}.png"
            if os.path.exists(f): continue
            k = n - round(s.a * FPS); same = f"{s.dir}/{k % 84:05d}.png"                                # everyone starts again after 1.75 s, with someone else's first day; that repeats after two rounds
            if k >= 84 and os.path.exists(same): shutil.copy(same, f); continue
            s.set(n / FPS); s.render(s.dir + "/drawing.png", s.spp); os.replace(s.dir + "/drawing.png", f); N += 1
        print(f"DONE hall: {N} drawn, {(time.time() - t0) / max(1, N):.1f} s each", flush=True)
    render = F.Shot.render


def jar_before_the_bow(pct=60):
    """The slam was filmed with an empty tip jar. In the full story he has already earned eight coins, so the jar is drawn again, frame by frame."""
    from PIL import Image, ImageFilter
    F.STORY = json.load(open(W + "/story/story.json")); s = F.Shot(0, pct, 10, 24); M = s.F.M; [bpy.data.objects.remove(x[1]) for x in s.coins]; s.coins = [(-1, F.put_coin(M), *F.pile(i)) for i in range(8)] + [(3.0, F.put_coin(M), *F.pile(8))]; out = f"{W}/frames/over2"; os.makedirs(out, exist_ok=True); s.dir = out; n = 0
    for k in range(80):
        if os.path.exists(f"{out}/{k:05d}.png"): continue
        t = k / FPS; s.set(t); bpy.context.view_layer.update(); old = Image.open(f"{W}/frames/00_over/{k:05d}.png").convert("RGB"); w, h = old.size; top = max([.90] + [o.location.z + .04 for _, o, _, _ in s.coins]); P = [project(s.F.cam, s.sc, V((x, y, z))) for x in (2.905, 3.035) for y in (-.365, -.235) for z in (.735, top)]; b = [max(0, min(p[0] for p in P)), min(1, max(p[0] for p in P)), max(0, min(p[1] for p in P)), min(1, max(p[1] for p in P))]; s.render(out + "/drawing.png", 12, b); new = Image.open(out + "/drawing.png").convert("RGB"); m = Image.new("L", (w, h), 0); m.paste(255, (int(b[0] * w) + 6, int((1 - b[3]) * h) + 6, int(b[1] * w) - 6, int((1 - b[2]) * h) - 6)); Image.composite(new, old, m.filter(ImageFilter.BoxBlur(3))).save(out + "/drawing.png"); os.replace(out + "/drawing.png", f"{out}/{k:05d}.png"); n += 1
    print("DONE jar:", n, "frames", flush=True)


if __name__ == "__main__":
    what = sys.argv[2]
    if what == "shot" and sys.argv[3] == "hall": Hall().film()
    elif what == "shot":
        s = Scene(sys.argv[3]); n0 = round(s.a * FPS); s.film(); [os.replace(f"{s.dir}/{n:05d}.png", f"{s.dir}/f{n - n0:05d}.png") for n in range(n0, round(s.b * FPS)) if os.path.exists(f"{s.dir}/{n:05d}.png")]
    elif what == "jar": jar_before_the_bow()
    elif what == "still":
        s = Hall(35, 6) if sys.argv[3] == "hall" else Scene(sys.argv[3], 35, 10)
        for t in sys.argv[4:]: s.set(float(t)); bpy.context.view_layer.update(); s.render(f"{W}/st_{sys.argv[3]}_{t}.png", 8); print("still", sys.argv[3], t, flush=True)
