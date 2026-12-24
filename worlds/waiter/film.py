"""The bow scene. python film.py <work folder> set | still <shot> <second> [percent] | shot <shot> [percent]

The work folder holds gerald.blend and margaret.blend (people.py), take.json (take.py), ph/ (furniture.py and blender/textures.py) and later story.json (story.py).
"""
import json, math, os, random, sys, time
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector as V
import restaurant as R
from people import mat, smooth
from puppet import Puppet, clamp, ease, lerp, up

W = os.path.abspath(sys.argv[1]); FPS = 24; HERE = os.path.dirname(os.path.abspath(__file__)); Y = V((0, 1, 0)); X = V((1, 0, 0))
TAKES = json.load(open(W + "/take.json")); TAKE = TAKES["bow"]; SLAM = 1.62
def use(name): global TAKE, SLAM; TAKE = TAKES[name]; SLAM = 1.62 if name == "bow" else 99.
def at(k, t):
    """The recorded take at any moment; after its end he simply stays there, as he did in all of the simulation."""
    A = TAKE[k]; i = clamp(t / TAKE["dt"], 0, len(A) - 1.001); j = int(i); f = i - j; g = lambda a, b: [g(x, y) for x, y in zip(a, b)] if isinstance(a, list) else a + (b - a) * f; return g(A[j], A[j + 1])
def spring(t, f=3.2, d=5): return math.exp(-d * t) * math.sin(2 * math.pi * f * t) if t > 0 else 0


def bring(name):
    with bpy.data.libraries.load(f"{W}/{name}.blend") as (a, b): b.objects = a.objects
    for o in b.objects:
        if o: bpy.context.scene.collection.objects.link(o)


# ---- Gerald
def gerald(P, t, mood):
    """t: seconds since he left the kitchen. mood: what the story adds on top (where he looks, whether his face is down or turned to us)."""
    hx, hz = at("hip", t); a1, a2 = at("lean", t), at("body", t); wx, wz, wa = at("wheel", t); after = t - SLAM; u = ease(after / .16); P.start(V((hx, 0, hz)), Quaternion(Y, a2) @ Quaternion(up, math.radians(90)), (0, .004, .954)); body = V((math.sin(a2), 0, math.cos(a2)))
    P.turn("spine03", Quaternion(Y, math.radians(-7 * (1 - u)))); P.turn("spine01", Quaternion(Y, math.radians(-5 * (1 - u) + 4 * u)))     # chest out while he rides
    # head: proud, then face first into the table, then a cheek so that we can see him
    ride = (V((1, 0, .10)), V((-.10, 0, 1))); plant = (V((.30, 0, -.95)), V((.95, 0, .30))); cheek = (V((.16, -.955, -.12)), V((.97, .16, .05))); c = ease((after - mood.get("cheek", .75)) / .45); f0 = [lerp(a, b, u) for a, b in zip(ride, plant)]; f1 = [lerp(a, b, c) for a, b in zip(f0, cheek)]
    if SLAM > 50:                                                             # no slam: he rides, falls forward with his chin up, or falls flat on his back
        f = 0 if mood.get("butler") else clamp((a2 - .25) / .7); g = clamp((-a2 - .15) / .6); f1 = [V((1, 0, .10)).lerp(V((.75, -.25, -.55)), f).lerp(V((math.cos(a2 + .35), -.1, -math.sin(a2 + .35))), g), V((-.10, 0, 1)).lerp(V((.60, 0, .75)), f).lerp(V((math.sin(a2 + .35), 0, math.cos(a2 + .35))), g)]
    if "down" in mood: f1 = [a.lerp(b, mood["down"]) for a, b in zip(f1, cheek)]
    if "head" in mood: a, b, u = mood["head"]; f1 = [f1[0].normalized().lerp(a.normalized(), u), f1[1].lerp(b, u)]
    P.face_to("head", f1[0], f1[1] + V((0, 0, .06 * spring(after))), (("neck01", .25), ("neck02", .25), ("neck03", .3)))
    if "eyes" in mood: P.gaze(mood["eyes"])
    # legs: his shoes are on the pedals
    for q, sd in (("L", 1), ("R", -1)):
        a = wa + (0 if sd > 0 else math.pi); pedal = V((wx + .085 * math.sin(a), sd * .105, wz + .085 * math.cos(a))); ankle = pedal + V((-.045, 0, .085)); hip = P.head_of(f"upperleg01.{q}"); P.reach(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", ankle, hip + V((1.0, sd * .55, .25))); P.aim(f"foot.{q}", V((1, sd * .22, -.42)))
    # right arm: the plate
    tx, tz, ta = at("tray", t); along = V((math.cos(ta), 0, -math.sin(ta))); n = V((math.sin(ta), 0, math.cos(ta))); palm = V((tx, -.03, tz)) - n * .050 - along * .035; sh = P.head_of("upperarm01.R"); P.reach("upperarm01.R", "lowerarm01.R", "wrist.R", palm - along * .085, sh + V((.1, -.6, -1))); P.hold("R", along + V((0, .12, 0)), n); P.curl("R", -4, -10)
    # left arm: behind his back like a good butler, until the table arrives
    sh = P.head_of("upperarm01.L"); back = V((hx, 0, hz)) + body * .16 + V((-.17 * math.cos(a2), .03, .17 * math.sin(a2))); k = ease((after + .04) / .22); land = V((2.80, .235, .80))
    if SLAM > 50: k = 0 if mood.get("butler") else clamp((abs(a2) - .15) / .5); land = (sh + (V((.38, .16, -.30 + .5 * (1 - k))) if a2 > 0 else V((.16, .30, .42)))).lerp(V((2.80, .235, .80)), mood.get("down", 0))
    mid = V((0, .10, .22 * math.sin(math.pi * k))) + mood.get("swing", V()) * math.sin(math.pi * k); P.reach("upperarm01.L", "lowerarm01.L", "wrist.L", back.lerp(land, k) + mid, sh + V((-1, 1.0, -.2)).lerp(V((-.1, .8, .25)), k)); P.hold("L", V((0, -1, .1)).lerp(V((.93, -.25, -.18)), k), V((-.8, 0, .2)).lerp(V((0, 0, -1)), k)); P.curl("L", lerp(25, 14 + 20 * mood.get("grip", 0), k), 8)


# ---- Margaret
def margaret(P, t, m):
    """She sits with a knife and a fork and waits. m: look (a point), nod, lean, startle."""
    s = m.get("startle", 0); lean = m.get("lean", 0) + .012 * math.sin(t * 1.7); P.start(V((3.82, 0, .535)), Quaternion(Y, -.05 - lean + .10 * s) @ Quaternion(up, math.radians(-90)), (0, -.02, .733))
    P.turn("spine03", Quaternion(Y, -.05)); P.turn("spine01", Quaternion(Y, -.06 - lean * .4))
    eye = P.head_of("head") + V((0, 0, .06)); look = (m.get("look", V((2.0, 0, 1.1))) - eye).normalized(); P.face_to("head", look, up + V((0, m.get("tilt", 0), 0)), (("neck01", .2), ("neck02", .2), ("neck03", .3))); P.gaze(m.get("eyes", m.get("look", V((2.0, 0, 1.1)))))
    for q, sd in (("L", -1), ("R", 1)):
        hip = P.head_of(f"upperleg01.{q}"); P.reach(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", V((3.50, sd * .11, .09)), hip + V((-1, sd * .1, .8))); P.aim(f"foot.{q}", V((-1, sd * .1, -.4)))
        sh = P.head_of(f"upperarm01.{q}"); w = V((3.505, sd * .185, .802 + .07 * s)); u = m.get("fork", 0) if q == "L" else 0
        if u:                                                                 # the fist turns over and the fork comes down on something
            H = P.hand[q]; turn = 1 if H["f"].cross(H["n"]).dot(H["a"]) > 0 else -1; a = V((0, 0, 1)).lerp(V((-.50, .16, -.80)), ease(u * 1.6)).normalized(); f = V((-1, .25, .05)).lerp(V((-.62, .30, .60)), ease(u * 1.6)); f = (f - a * f.dot(a)).normalized(); n = (a * turn).cross(f); w = w.lerp(m["stab"] - a * .150 - f * .050, ease(u))
            P.reach(f"upperarm01.{q}", f"lowerarm01.{q}", f"wrist.{q}", w, sh + V((.5, sd * 1.0, -.4))); P.hold(q, f, n); P.curl(q, 74, 40); continue
        P.reach(f"upperarm01.{q}", f"lowerarm01.{q}", f"wrist.{q}", w, sh + V((.5, sd * 1.0, -.7))); P.hold(q, V((-1, -sd * .25, .05)), V((0, -sd, -.05))); P.curl(q, 74, 40)


def cutlery(P, M):
    """A fork in her left hand, a knife in her right, both held like flags."""
    out = []
    for q, fork in (("L", 1), ("R", 0)):
        H = P.hand[q]; g = H["palm"] + H["n"] * .012; a = H["a"]; rot = a.to_track_quat("Z", "Y") if a.z >= -1 else None; parts = [R.box((.010, .003, .13), (0, 0, -.005), M["steel"], .001)]
        if fork: parts += [R.box((.021, .003, .018), (0, 0, .068), M["steel"], .001)] + [R.box((.0026, .0026, .036), (x, 0, .092), M["steel"], .0006) for x in (-.009, -.003, .003, .009)]
        else: parts += [R.box((.017, .0018, .085), (.002, 0, .10), M["steel"], .0008)]
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]
        for o in parts: bpy.context.view_layer.objects.active = o; [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(o.modifiers)]
        bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; b = P.rig.data.bones[f"wrist.{q}"]; rest = b.matrix_local @ Matrix.Translation((0, b.length, 0)); o.parent, o.parent_type, o.parent_bone = P.rig, "BONE", b.name; o.matrix_parent_inverse = Matrix(); o.matrix_basis = rest.inverted() @ Matrix.Translation(g) @ rot.to_matrix().to_4x4() @ Matrix.Scale(1 / P.k, 4); out.append(o)
    return out


# ---- everything that is not a person
def meatball(M, seed):
    o = R.ball(.037, (0, 0, 0), M["meat"]); rnd = random.Random(seed); t = bpy.data.textures.get("lumps") or bpy.data.textures.new("lumps", "CLOUDS"); t.noise_scale = .022; d = o.modifiers.new("l", "DISPLACE"); d.texture = t; d.strength = .010; d.mid_level = .5; d.texture_coords = "LOCAL"; o.modifiers.new("s", "SUBSURF").render_levels = 1; o.rotation_euler = [rnd.uniform(0, 6) for _ in range(3)]; o.rotation_mode = "XYZ"; return o


def unicycle(M):
    rim = []; bpy.ops.mesh.primitive_torus_add(major_radius=.182, minor_radius=.018, major_segments=64, rotation=(math.pi / 2, 0, 0)); rim.append(smooth(bpy.context.object, M["black"])); bpy.ops.mesh.primitive_torus_add(major_radius=.166, minor_radius=.006, major_segments=64, rotation=(math.pi / 2, 0, 0)); rim.append(smooth(bpy.context.object, M["steel"]))
    for k in range(14): a = math.pi * 2 * k / 14; o = R.tube(.0014, .166, (.083 * math.sin(a), 0, .083 * math.cos(a)), M["steel"], n=6); o.rotation_euler = (0, a, 0); rim.append(o)
    hub = R.tube(.018, .15, (0, 0, 0), M["steel"]); hub.rotation_euler = (math.pi / 2, 0, 0); rim.append(hub)
    for sd, z in ((1, 1), (-1, -1)): rim.append(R.box((.014, .010, .10), (0, sd * .07, z * .043), M["steel"], .002)); rim.append(R.box((.075, .060, .016), (0, sd * .105, z * .085), M["black"], .003))
    root = bpy.data.objects.new("wheel", None); bpy.context.scene.collection.objects.link(root); [setattr(o, "parent", root) for o in rim]
    post = bpy.data.objects.new("post", None); bpy.context.scene.collection.objects.link(post); red = M["red"]; L = [R.tube(.013, .22, (0, 0, .29), M["steel"]), R.tube(.018, .09, (0, 0, .215), red)] + [R.box((.016, .010, .235), (0, sd * .045, .09), red, .003) for sd in (1, -1)] + [R.box((.022, .11, .022), (0, 0, .205), red, .005)]; s = R.ball(.06, (0, 0, .385), M["black"], (1.9, 1.0, .42)); L.append(s); [setattr(o, "parent", post) for o in L]; return root, post


class Film:
    def __init__(s, night=False):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.night = night; s.M, s.S = R.build(W + "/ph", night); M = s.M; R.lamps(night); R.pendant(M, night); M.update(red=mat("red", (.55, .02, .03), .3, coat=.8), meat=mat("meat", (.115, .032, .012), .38, coat=.5)); [bring(n) for n in ("gerald", "margaret")]; s.G, s.L = Puppet("gerald", .85), Puppet("margaret", 1.0); cutlery(s.L, M); s.wheel, s.post = unicycle(M); s.balls = [meatball(M, i) for i in range(5)]; s.plate = R.lathe([(0, .004), (.13, .004), (.165, .010), (.182, .018), (.186, .015), (.165, .002), (.13, -.004), (0, -.004)], (0, 0, 0), M["steel"]); s.plate.scale = (1, .8, 1); s.moved = [s.wheel, s.post, s.plate, *s.balls]; [setattr(o, "rotation_mode", "QUATERNION") for o in s.moved]; s.shaky = [s.S[k] for k in ("plate", "glass", "wine", "jar")]; s.home = {o: o.location.copy() for o in s.shaky}; s.roll = [0.] * 5; s.last = None
        o = bpy.data.objects["margaret"]; g = o.vertex_groups.new(name="under_the_skirt"); g.add([v.index for v in o.data.vertices if .57 < v.co.z < .90 and abs(v.co.x) < .22], 1, "REPLACE"); q = o.modifiers.new("skirt", "MASK"); q.vertex_group = g.name; q.invert_vertex_group = True      # no legs where the skirt is, or they show through it when she sits
        for who, eye in (("gerald", "blue"), ("margaret", "blue")):         # plain painted eyes: the glassy ones turn black at these settings
            m = bpy.data.materials.new(who + "_eyes"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{W}/eye_{eye}.png", check_existing=True); t.links.new(n.outputs["Color"], b.inputs["Base Color"]); t.links.new(n.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .12; b.inputs["Coat Weight"].default_value = .8; bpy.data.objects[who + ".high-poly"].material_slots[0].material = m
        for sl in next(o for o in bpy.data.objects if "glasses" in o.name).material_slots:       # and her lenses should not hide her eyes
            for n in sl.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.outputs["Alpha"].is_linked: a = np.empty(len(n.image.pixels), np.float32); n.image.pixels.foreach_get(a); q = a.reshape(-1, 4); lens = q[:, 3] < .97; q[lens, 3] *= .22; n.image.pixels.foreach_set(a); n.image.update(); n.image.pack(); print("lens pixels", int(lens.sum()), "of", len(q))
        for o in bpy.data.objects:                                          # faces and clothes stay smooth close up
            for q in o.modifiers:
                if q.type == "SUBSURF" and o.parent and o.parent.type == "ARMATURE": q.render_levels = 1
    def things(s, t):
        wx, wz, wa = at("wheel", t); a1 = at("lean", t); s.wheel.location = (wx, 0, wz); s.wheel.rotation_quaternion = Quaternion(Y, wa); s.post.location = (wx, 0, wz); s.post.rotation_quaternion = Quaternion(Y, a1); tx, tz, ta = at("tray", t); s.plate.location = (tx, 0, tz); s.plate.rotation_quaternion = Quaternion(Y, ta); B = at("balls", t)
        for i, o in enumerate(s.balls): x, z = B[i]; o.location = (x, (.03, -.035, .02, -.02, .04)[i] * (1 + 2.2 * clamp((t - SLAM) * 1.2)), z); o.rotation_quaternion = Quaternion(Y, x / .037)
        j = max(0, t - SLAM)
        for i, o in enumerate(s.shaky): h = s.home[o]; o.location = h + V((.004 * spring(j, 7 + i, 5), 0, .030 * abs(spring(j, 3.5 + .4 * i, 6)))); o.rotation_euler = (.10 * spring(j, 5 + i, 4), .13 * spring(j, 4.4 + i, 4), 0)
    def camera(s, pos, to, lens, focus=None, f=2.8):
        c = s.cam = getattr(s, "cam", None) or bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); c.name not in bpy.context.scene.collection.objects and bpy.context.scene.collection.objects.link(c); c.data.sensor_fit = "HORIZONTAL"; c.data.sensor_width = 24; c.data.lens = lens; c.data.clip_start = .02; c.location = pos; c.rotation_euler = (V(to) - V(pos)).to_track_quat("-Z", "Y").to_euler(); c.data.dof.use_dof = True; c.data.dof.focus_distance = (V(focus or to) - V(pos)).length; c.data.dof.aperture_fstop = f; bpy.context.scene.camera = c
    def quality(s, pct=100, spp=32):
        sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = False; c.use_light_tree = False; c.denoising_prefilter = "FAST"; c.denoising_quality = "BALANCED"; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, pct, FPS; r.use_persistent_data = True; r.film_transparent = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35 if not s.night else 1.25; r.image_settings.file_format = "PNG"


VIEWS = dict(over=dict(pos=(3.78, -.64, 1.30), to=(2.53, -.16, .97), lens=27, focus=(2.4, 0, .95)), side=dict(pos=(3.12, -2.05, 1.08), to=(3.14, 0, .93), lens=31, focus=(2.85, 0, .85)), close=dict(pos=(2.95, -1.42, 1.22), to=(2.93, 0, .90), lens=33, focus=(2.75, 0, .85), f=2.4),
             face=dict(pos=(2.80, -.86, .95), to=(2.79, 0, .885), lens=39, focus=(2.7, -.05, .85), f=2.2), lady=dict(pos=(2.86, -.72, 1.16), to=(3.70, 0, 1.155), lens=36, focus=(3.66, 0, 1.15), f=2.2), night=dict(pos=(3.12, -2.12, 1.12), to=(3.10, 0, .93), lens=33, focus=(2.95, 0, .85), f=3), eye=dict(pos=(2.80, -.52, .93), to=(2.715, 0, .845), lens=40, focus=(2.7, -.08, .85), f=2.4),
             first=dict(pos=(2.05, -1.55, .70), to=(.45, 0, .80), lens=30, focus=(.4, 0, .7), f=3), floor=dict(pos=(2.55, -1.15, .36), to=(1.30, 0, .50), lens=26, focus=(1.3, 0, .4), f=3))
RIDE = {"over", "first", "floor"}                                           # shots where Gerald travels: he is drawn over a picture of the empty room
HIM, CAM = V((2.72, -.03, .86)), V((2.9, -2.2, 1.35))                        # where Gerald's face lies; where the narrator stands
STORY = json.load(open(W + "/story/story.json")) if os.path.exists(W + "/story/story.json") else None


def steps(t, keys, d=.28):
    """keys: (when, value). Holds each value and moves to the next one smoothly."""
    v = keys[0][1]
    for a, b in keys[1:]:
        if t >= a: u = ease((t - a) / d); v = v.lerp(b, u) if isinstance(v, V) else lerp(v, b, u)
    return v
def blink(t, at, d=.17): return max([0] + [math.sin(math.pi * clamp((t - a) / d)) for a in at])
def lips(t, who, gain=.52):
    """Which sounds the mouth is making right now, a little ahead of the voice."""
    out = {}
    for l in STORY["say"]:
        if l["who"] == who and l["t"] - .1 < t < l["end"] + .1:
            for a, b, v in l["lips"]: c, h = (a + b) / 2 - .03, max(.055, (b - a) * .75); w = max(0, 1 - abs(t - c) / h); out["viseme_" + v] = max(out.get("viseme_" + v, 0), w * gain * .85)
            top = sum(out.values()); out = {k: x * min(1, .6 / max(top, .01)) for k, x in out.items()}          # neighbouring sounds share one mouth
    return out


def mind_gerald(t):
    if t >= 28.2: o = ease((t - 32.78) / .10); return dict(eyes=V((2.95, -.8, .98)).lerp(V((2.79, -.6, .93)), 0)), dict(eyeBlink=1 - o, eyeWide=.75 * o, browInnerUp=.8 * o, browOuterUp=.5 * o, mouthSmile=.22 * (1 - o), mouthStretch=.3 * o)
    a = t - SLAM; jar = V((2.97, -.30, .80)); away = V((2.75, -1.3, .80)); eyes = steps(t, [(0, V((3.6, 0, 1.15))), (2.4, away), (16.85, jar), (17.65, away), (18.75, CAM)], .12)
    f = dict(browOuterUp=.75, eyeBlink=.22, mouthPress=.35, mouthSmile=.25)
    if a > -.02: k = ease((a - .75) / .5); f = dict(eyeWide=.25 * k, eyeBlink=max(lerp(1, 0, k), blink(t, (4.6, 9.4, 12.2, 14.05, 17.62, 18.72, 20.1, 23.9, 25.0, 27.3))), eyeSquint=1 - k, noseSneer=.7 * (1 - k), mouthPress=.5 * (1 - k), mouthSmile=.38 * k, browOuterUp=.6 * k, browInnerUp=.2 * k)
    if 16.9 < t < 17.7: f["mouthSmile"] = .62
    m = lips(t, "gerald"); f.update(m); return dict(eyes=eyes), f


def mind_margaret(t):
    if t >= 28.2: look = steps(t, [(0, HIM), (29.75, CAM)], .35); return dict(look=look), {**dict(browInnerUp=.45, mouthSmile=steps(t, [(0, .15), (29.9, .55)]), eyeBlink=blink(t, (28.9, 29.8, 31.9))), **lips(t, "margaret")}
    a = t - SLAM; g = at("hip", t); he = V((g[0] + .3, 0, 1.2)); look = he if a < 0 else steps(t, [(0, he), (SLAM + .05, HIM), (8.75, CAM), (9.75, HIM), (20.15, V((2.86, -.60, 1.16))), (22.75, CAM), (25.55, HIM), (27.3, V((3.24, 0, .76)))], .30); s = math.exp(-2.2 * a) * clamp(a / .05) if a > 0 else 0
    f = dict(mouthSmile=.55 if a < 0 else steps(t, [(0, .55), (SLAM, 0), (3.2, .05), (20.1, .12)]), browInnerUp=.35 if a < 0 else .55 + .4 * s, eyeWide=.85 * s + .12, jawOpen=.30 * s, eyeBlink=blink(t, (2.35, 2.62, 4.0, 4.9, 8.7, 9.7, 12.0, 20.1, 21.95, 22.3, 23.6, 25.5, 27.25))); m = lips(t, "margaret"); f.update(m)
    return dict(look=look, startle=s, tilt=steps(t, [(0, 0), (20.15, .12)]), lean=steps(t, [(0, 0), (20.15, .05), (22.7, 0)])), f


# ---- money
def coin_mesh(M):
    if "coin" in bpy.data.meshes: return bpy.data.meshes["coin"]
    o = R.tube(.0175, .0032, (0, 0, -5), M["gold"], n=28, bevel=.0006); bpy.ops.object.modifier_apply(modifier="b"); me = o.data; me.name = "coin"; bpy.data.objects.remove(o); return me
def put_coin(M): o = bpy.data.objects.new("coin", coin_mesh(M)); bpy.context.scene.collection.objects.link(o); o.rotation_mode = "QUATERNION"; return o
def pile(k): r = random.Random(k * 7 + 1); a, d = r.uniform(0, 6.28), .030 * math.sqrt(r.random()); return V((2.97 + d * math.cos(a), -.30 + d * math.sin(a), .7505 + .0017 * k + .001 * r.random())), Quaternion(V((math.cos(a), math.sin(a), 0)), r.uniform(-.22, .22))
def fortune(M, meshes, n=850):
    """Six hours later: 21,600 coins. The ones you can see, on the table, around the jar and on the waiter."""
    r = random.Random(3); h = lambda x, y: .125 * math.exp(-((x - 2.97) ** 2 + (y + .30) ** 2) / .017) + .035 * math.exp(-((x - 2.92) ** 2 + (y + .08) ** 2) / .03); dg = bpy.context.evaluated_depsgraph_get(); i = 0
    while i < n:
        x, y = r.gauss(2.96, .12), r.gauss(-.20, .13)
        if (x - 3.0) ** 2 + y * y > .455 ** 2 or math.hypot(x - 3.24, y) < .15 or math.hypot(x - 2.70, y + .02) < .15: continue
        top = h(x, y); o = put_coin(M); o.location = (x, y, .7445 + top * r.random() ** .35); o.rotation_quaternion = Quaternion(V((r.gauss(0, 1), r.gauss(0, 1), 0)).normalized(), r.gauss(0, .35)); i += 1
    ev = [(m, m.evaluated_get(dg)) for m in meshes]
    for _ in range(170):                                                     # and on his back
        a = V((r.uniform(2.12, 2.80), r.gauss(0, .10), 1.6)); best = None
        for m, e in ev:
            inv = m.matrix_world.inverted(); ok, p, nn, _k = e.ray_cast(inv @ a, (inv.to_3x3() @ V((0, 0, -1))).normalized())
            if ok: p = m.matrix_world @ p; nn = (m.matrix_world.to_3x3() @ nn).normalized(); best = (p, nn) if best is None or p.z > best[0].z else best
        if best and best[1].z > .72 and best[0].z > .62: o = put_coin(M); o.location = best[0] + best[1] * .002; o.rotation_quaternion = best[1].to_track_quat("Z", "Y") @ Quaternion(V((1, 0, 0)), r.gauss(0, .12))


# ---- filming
def project(cam, sc, p):
    from bpy_extras.object_utils import world_to_camera_view as w; q = w(sc, cam, p); return q.x, q.y, q.z


def windows(G):
    """Boxes that touch, or that are cheaper together, become one."""
    G = [list(g) for g in G]; area = lambda g: (g[1] - g[0]) * (g[3] - g[2]) + .012
    while True:
        for i in range(len(G)):
            for j in range(i):
                u = [min(G[i][0], G[j][0]), max(G[i][1], G[j][1]), min(G[i][2], G[j][2]), max(G[i][3], G[j][3])]
                if area(u) <= area(G[i]) + area(G[j]): G[j] = u; del G[i]; break
            else: continue
            break
        else: return G


class Shot:
    def __init__(s, k, pct, spp, plate_spp):
        s.k = k; s.name, s.a, s.b = STORY["shots"][k]; s.dir = f"{W}/frames/{k:02d}_{s.name}"; os.makedirs(s.dir, exist_ok=True); s.F = Film(night=s.name in ("night", "eye")); s.pct, s.spp, s.pspp = pct, spp, plate_spp; F = s.F; F.camera(**VIEWS[s.name]); F.quality(pct, spp); s.sc = bpy.context.scene; use(s.name if s.name in TAKES else "bow"); s.coins = [(t, put_coin(F.M), *pile(i)) for i, t in enumerate(STORY["coins"])] if s.name not in ("first", "floor", "night", "eye") else []; card = R.box((.085, .004, .046), (3.085, -.315, .7655), F.M["white"], .001); card.rotation_euler = (-.12, 0, .05); R.sign("TIPS", (3.085, -.3185, .7655), 3, .027, F.M["black"], HERE + "/../fonts/Jersey25.ttf")
        if s.name in ("night", "eye"): s.set(s.a); bpy.context.view_layer.update(); fortune(F.M, [o for o in bpy.data.objects if o.type == "MESH" and o.parent == F.G.rig and any(q in o.name for q in ("suit", "short04"))]); s.coins = [(t, put_coin(F.M), V((2.97 + .012 * math.sin(i * 2.4), -.30 + .012 * math.cos(i * 2.4), .882 + .0032 * (i % 3))), Quaternion(V((1, 0, 0)), .1 * math.sin(i))) for i, t in enumerate(STORY["coins"]) if t > 28.2]
    def clock(s, t): return dict(first=lambda: .15 + t - s.a, floor=lambda: 1.75 + t - s.a).get(s.name, lambda: t)()
    def set(s, t, key=None):
        """Everybody and everything at this moment. Returns what each group looks like, to know what has to be drawn again."""
        F = s.F; c = s.clock(t); late = s.name in ("first", "floor"); mg, fg = (dict(eyes=V((4, 0, 1))), dict(eyeWide=.7, browInnerUp=.8, jawOpen=.25, mouthStretch=.4) if s.name == "first" else dict(browDown=.5, mouthSmile=.55, mouthPress=.3)) if late else mind_gerald(t); mm, fm = (dict(look=V((1.5, 0, .7))), dict(browInnerUp=.5)) if late else mind_margaret(t); gerald(F.G, c, mg); margaret(F.L, 0 if s.name != "lady" else t, mm); F.things(c); F.G.face(key, **fg); F.L.face(key, **fm); falling = []
        if key is not None: F.G.key(key); F.L.key(key)
        else: F.G.show(); F.L.show()
        for tc, o, p, q in s.coins:
            d = tc - t; z = .5 * 9.0 * max(0, d) ** 2; o.location = p + V((0, 0, z)) if d < .36 else V((0, 0, -3)); o.rotation_quaternion = q @ Quaternion(V((1, .3, 0)).normalized(), 14 * max(0, d)) if d > 0 else q; (-.05 < -d or d < .40) and d < .40 and falling.append(o.location.copy())
        for o in F.moved + [x[1] for x in s.coins] + F.shaky:
            if key is not None: [o.keyframe_insert(k, frame=key) for k in ("location", "rotation_euler" if o.rotation_mode == "XYZ" else "rotation_quaternion")]
        pts = lambda P, B: [P.head_of(b) for b in B]; arm = lambda q: [f"upperarm01.{q}", f"lowerarm01.{q}", f"wrist.{q}", f"finger3-3.{q}"]; body = ["spine05", "spine03", "spine01", "neck01"]; leg = [f"{b}.{q}" for b in ("upperleg01", "lowerleg01", "foot") for q in "LR"]; rnd = lambda L: tuple(round(x, 4) for p in L for x in p); fr = lambda d: tuple(sorted((k, round(v, 2)) for k, v in d.items() if v > .004)); H = lambda P: [P.head_of("neck03"), P.head_of("head"), P.tail_of("head")]
        eye = lambda P: rnd([P.tail_of("eye.L")])
        return dict(gb=(rnd(pts(F.G, body + leg + arm("L") + arm("R"))), pts(F.G, body + leg + arm("L") + arm("R")), .15), gh=(rnd(H(F.G)) + fr(fg) + eye(F.G), H(F.G), .15), lb=(rnd(pts(F.L, body + leg + arm("L") + arm("R"))), pts(F.L, body + leg + arm("L") + arm("R")), .15), lh=(rnd(H(F.L)) + fr(fm) + eye(F.L), H(F.L), .17), props=(rnd([o.location for o in F.shaky]), [o.location for o in F.shaky], .20), balls=(rnd([o.location for o in F.balls + [F.plate, F.wheel]]), [o.location for o in F.balls + [F.plate, F.wheel]], .22), coins=(rnd([o.location for _, o, _, _ in s.coins]), falling, .035))
    def render(s, path, spp, border=None):
        r = s.sc.render; r.use_border = border is not None; r.use_crop_to_border = False
        if border: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
        s.sc.cycles.samples = spp; r.filepath = path; bpy.ops.render.render(write_still=True)
    def film(s, only=None):
        from PIL import Image, ImageFilter
        n0, n1 = round(s.a * FPS), round(s.b * FPS); t0 = time.time(); N = 0; ride = getattr(s, "ride", s.name in RIDE); F = s.F; movers = [o for o in bpy.data.objects if o.parent == F.G.rig or o.parent in (F.wheel, F.post) or o in [F.plate, *F.balls]]; plate = None; seen = {}
        for n in only or range(n0, n1):
            f = f"{s.dir}/{n:05d}.png"
            if os.path.exists(f) and not only: continue
            if plate is None:
                pf = f"{s.dir}/plate.png"; now0 = s.set(s.a + .02); [setattr(o, "hide_render", ride) for o in movers]; bpy.context.view_layer.update(); os.path.exists(pf) or s.render(pf, s.pspp); plate = Image.open(pf).convert("RGB"); w, h = plate.size; [setattr(o, "hide_render", False) for o in movers]
            now = s.set(n / FPS); sig = tuple(x[0] for x in now.values())
            if sig in seen: seen[sig].save(f); continue
            bpy.context.view_layer.update(); G = []
            for g in now:
                here = ride and g in ("gb", "gh", "balls"); B = []
                if here or now[g][0] != now0[g][0]:
                    P = now[g][1] + ([V((p.x, p.y, -.7 * p.z)) for p in now[g][1]] if here else now0[g][1])          # he also shows in the shiny floor
                    for p in P:
                        x, y, z = project(s.F.cam, s.sc, p); pad = now[g][2]; k = s.F.cam.data.lens / 24 / max(.2, z); B.append((x - pad * k, x + pad * k, y - pad * k * 9 / 16, y + pad * k * 9 / 16)) if z > .1 else None
                if B: G.append([max(0, min(b[0] for b in B)), min(1, max(b[1] for b in B)), max(0, min(b[2] for b in B)), min(1, max(b[3] for b in B))])
            im = plate; tmp = f"{s.dir}/drawing.png"; W_ = windows([g for g in G if g[1] - g[0] > .004 and g[3] - g[2] > .004])
            for x0, x1, y0, y1 in W_:
                s.render(tmp, s.spp, (x0, x1, y0, y1)); new = Image.open(tmp).convert("RGB"); e = max(3, min(w // 90, int((x1 - x0) * w / 9), int((y1 - y0) * h / 9))); m = Image.new("L", (w, h), 0); inner = (0 if x0 == 0 else int(x0 * w) + 2 * e, 0 if y1 == 1 else int((1 - y1) * h) + 2 * e, w if x1 == 1 else int(x1 * w) - 2 * e, h if y0 == 0 else int((1 - y0) * h) - 2 * e); inner[2] > inner[0] and inner[3] > inner[1] and m.paste(255, inner); m = m.filter(ImageFilter.BoxBlur(e)); im = Image.composite(new, im, m)
            N += bool(W_)
            seen[sig] = im; im.save(tmp); os.replace(tmp, f)
        print(f"DONE {s.k} {s.name}: {n1 - n0} frames, {N} drawn, {(time.time() - t0) / max(1, N):.1f} s each", flush=True)


if __name__ == "__main__":
    what = sys.argv[2]; opt = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    if what == "shot": Shot(int(sys.argv[3]), opt("--size", 60), opt("--spp", 10), opt("--plate", 48)).film()
    if what == "lap":                                                        # one small piece of the picture, for shots filmed before a repair on her lap
        s = Shot(int(sys.argv[3]), opt("--size", 60), 8, 40); s.set(s.a + .02); bpy.context.view_layer.update(); P = [project(s.F.cam, s.sc, V((x, y, z))) for x in (3.50, 3.90) for y in (-.24, .24) for z in (.50, .74)]; b = (max(0, min(p[0] for p in P)), min(1, max(p[0] for p in P)), max(0, min(p[1] for p in P)), min(1, max(p[1] for p in P))); s.render(f"{s.dir}/lap.png", opt("--plate", 32), b); json.dump(b, open(f"{s.dir}/lap.json", "w")); print("lap", s.name, [round(x, 3) for x in b])
    if what == "still":                                                      # python film.py work still <shot number> <second> ...
        s = Shot(int(sys.argv[3]), opt("--size", 35), 12, 24); s.sc.render.use_motion_blur = False
        for t in sys.argv[4:]:
            if t.startswith("--"): break
            s.set(float(t)); bpy.context.view_layer.update(); s.render(f"{W}/still_{s.k}_{t}.png", 14); print("still", s.name, t, flush=True)
