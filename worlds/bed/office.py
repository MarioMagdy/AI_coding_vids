"""Inside Dennis's head: a small law office. The wallpaper is brain, the two round windows are his eyes, and the blinds are down because he's asleep.

python office.py <work folder> <out.png> [width height samples] [key=value ...]     one test picture; keys: say, bed, door (coins), blind (0 shut, 1 open), fear"""
import json, math, os, random, sys
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../waiter"]
import restaurant as R
from people import mat, smooth
from puppet import Puppet, clamp, ease, lerp
DESK, SEAT = .78, .56; UP = V((0, 0, 1)); EYES = ((-.60, 1.80), (.60, 1.80)); RAD = .37; WALL = 1.45; STACK = dict(bed=(-.285, -.53), door=(.285, -.53)); COIN = .0115


def folds(n=220, steps=5200, seed=2):
    """The pattern of a brain, grown the way nature grows it: two substances that spread and eat each other (Gray-Scott)."""
    r = np.random.default_rng(seed); u, v = np.ones((n, n), np.float32), np.zeros((n, n), np.float32); m = r.random((n // 10, n // 10)) > .55; m = np.kron(m, np.ones((10, 10))).astype(bool)[:n, :n]; v[m], u[m] = .3, .5; lap = lambda a: -a + .2 * (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) + .05 * (np.roll(np.roll(a, 1, 0), 1, 1) + np.roll(np.roll(a, 1, 0), -1, 1) + np.roll(np.roll(a, -1, 0), 1, 1) + np.roll(np.roll(a, -1, 0), -1, 1))
    for _ in range(steps): q = u * v * v; u += lap(u) - q + .037 * (1 - u); v += .5 * lap(v) + q - (.037 + .060) * v
    return (v - v.min()) / (v.max() - v.min())


def wall(m, w, h, W):
    f = W + "/folds.npy"; H = np.load(f) if os.path.exists(f) else folds(); os.path.exists(f) or np.save(f, H); n = len(H); NX, NZ = 420, 330; vs = []; a1 = 1.05
    for i in range(NZ):
        for j in range(NX):
            s, z = (j / (NX - 1) * 2 - 1), i / (NZ - 1) * h; a = s * a1; r = w / math.sin(a1); x, y = r * math.sin(a), WALL - (r - r * math.cos(a)); g = H[int(z / h * 1.35 * n) % n, int((s + 1) / 2 * 1.7 * n) % n]; hole = min(math.hypot(x - ex, z - ez) for ex, ez in EYES); g = g * clamp((hole - RAD - .03) / .10); d = .075 * g ** .7; vs.append((x - d * math.sin(a), y - d * math.cos(a), z))
    fs = [(i * NX + j, i * NX + j + 1, (i + 1) * NX + j + 1, (i + 1) * NX + j) for i in range(NZ - 1) for j in range(NX - 1) if min(math.hypot(vs[i * NX + j][0] - ex, vs[i * NX + j][2] - ez) for ex, ez in EYES) > RAD]; me = bpy.data.meshes.new("brainwall"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("brainwall", me); bpy.context.scene.collection.objects.link(o); smooth(o, m); q = o.modifiers.new("s", "SMOOTH"); q.iterations = 3; return o


def picture(path, at, size, m_frame, emit=0):
    m = bpy.data.materials.new("pic"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.abspath(path)); t.links.new(i.outputs[0], b.inputs["Base Color"])
    if emit: t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    bpy.ops.mesh.primitive_plane_add(size=1, location=at, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (*size, 1); o.data.materials.append(m); return o


class Office:
    def __init__(s, W):
        s.W = W; F, furn = W + "/ph", W + "/furn"; M = s.M = dict(wood=R.surface("wood", F, "dark_wood", .9, gain=1.5, rough=.32, bump=.4), floor=R.surface("floor", F, "herringbone_parquet", 1.4, gain=.55), brain=mat("brain", (.42, .115, .12), .38, coat=.25, sheen=.2), brass=mat("brass", (.83, .55, .22), .25, 1), gold=mat("gold", (1, .66, .16), .28, 1), leather=mat("leather", (.035, .10, .06), .42, coat=.2), seat=mat("seat", (.16, .045, .02), .38, coat=.4), paper=mat("paper", (.90, .87, .78), .8), ink=mat("ink", (.02, .02, .05), .5), green=mat("shade", (.02, .30, .14), .12, coat=1), lid=mat("lid", (.80, .50, .38), .6), lash=mat("lash", (.03, .02, .02), .5), card=mat("card", (.93, .90, .82), .7), sky=mat("sky", (1, .93, .80), 1, emit=2.2), red=mat("red", (.6, .03, .03), .5), tag=mat("tag", (.86, .62, .28), .55))
        g = M["green"].node_tree.nodes["Principled BSDF"]; g.inputs["Emission Color"].default_value = (.02, .45, .18, 1); g.inputs["Emission Strength"].default_value = .5
        box = R.box; box((6, 6, .1), (0, 0, -.05), M["floor"], 0); wall(M["brain"], 1.9, 3.1, W)
        for ex, ez in EYES:                                                  # his eyes from the inside
            bpy.ops.mesh.primitive_torus_add(major_radius=RAD + .035, minor_radius=.045, major_segments=64, minor_segments=16, location=(ex, WALL - .16, ez), rotation=(math.pi / 2, 0, 0)); smooth(bpy.context.object, M["wood"])
        s.day = box((2.4, .02, 1.2), (0, WALL + .5, 1.8), M["sky"], 0); s.blinds = [s.blind(ex, ez) for ex, ez in EYES]
        f = R.model(F, "hanging_picture_frame_01", (0, WALL - .10, 1.62), 0, .30) if 0 else None
        # the desk
        box((1.62, .74, .05), (0, -.42, DESK - .025), M["wood"], .012); box((1.02, .46, .004), (0, -.46, DESK + .001), M["leather"], .001); box((1.5, .04, .62), (0, -.70, .43), M["wood"], .008); [box((.40, .60, .70), (x, -.42, .38), M["wood"], .01) for x in (-.56, .56)]; [box((.44, .02, .50), (x, -.725, .44), M["wood"], .015) for x in (-.5, 0, .5)]
        # his chair
        box((.62, .12, .80), (0, .40, 1.00), M["seat"], .05); box((.62, .55, .12), (0, .10, .46), M["seat"], .04); [box((.09, .46, .09), (sx * .33, .12, .70), M["seat"], .03) for sx in (-1, 1)]; [R.ball(.011, (x, .335, z), M["brass"]) for x in (-.18, 0, .18) for z in (.86, 1.06, 1.26)]
        s.lamp(); s.plate(); s.cards = {k: s.card(k) for k in STACK}; s.coins = {k: [] for k in STACK}
        # papers, a pen, and the contract
        for k, (x, y, a) in enumerate(((-.05, -.42, 4), (.02, -.44, -6), (-.02, -.43, 1))): p = box((.21, .29, .0015), (x, y, DESK + .005 + .002 * k), M["paper"], 0); p.rotation_euler.z = math.radians(a)
        [box((random.Random(k).uniform(.09, .15), .004, .0006), (-.03, -.33 - .021 * k, DESK + .0105), M["ink"], 0) for k in range(9)]
        s.pen = R.tube(.0045, .135, (0, 0, 0), M["ink"]); s.light()
        with bpy.data.libraries.load(f"{W}/brain.blend") as (a, b): b.objects = a.objects
        [bpy.context.scene.collection.objects.link(o) for o in b.objects if o and o.name not in bpy.context.scene.objects]; bpy.context.view_layer.update(); s.P = Puppet("brain", 1.0)
    def blind(s, x, z):
        """An eyelid that rolls up: eleven slats and a row of lashes."""
        root = bpy.data.objects.new("blind", None); bpy.context.scene.collection.objects.link(root); L = []
        for k in range(11): h = 2 * RAD / 11; zz = z + RAD - h * (k + .5); q = R.box((2 * RAD + .06, .012, h * 1.06), (x, WALL - .125, zz), s.M["lid"], .004); q.rotation_euler.x = math.radians(9); L.append((q, zz))
        lash = [R.tube(.0075, .15, (x + (k / 8 * 2 - 1) * RAD * .74, WALL - .23, z - RAD * .60 - .10 * (1 - (k / 4 - 1) ** 2) - .05), s.M["lash"], r2=.0015, n=8) for k in range(9)]
        for k, o in enumerate(lash): o.rotation_euler = (math.radians(158), math.radians((k / 8 * 2 - 1) * 30), 0)
        return dict(slats=L, lash=[(o, o.location.z) for o in lash], z=z)
    def open(s, u, which=(0, 1)):
        for i in which:
            b = s.blinds[i]; top = b["z"] + RAD + .02
            for o, z in b["slats"] + b["lash"]: o.location.z = lerp(z, top + .05 * (z - top), u)
            for o, _ in b["slats"]: o.scale.x = max(.05, math.sqrt(max(0, 1 - ((o.location.z - b["z"]) / (RAD + .03)) ** 2)))
        s.sun.data.energy = 60 * u; s.M["sky"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2 + 3 * u
    def lamp(s):
        M, x, y = s.M, .50, -.14; R.tube(.075, .02, (x, y, DESK + .01), M["brass"], bevel=.005); R.tube(.010, .30, (x, y, DESK + .16), M["brass"]); o = R.tube(.062, .27, (x - .02, y - .05, DESK + .335), M["green"], n=40); o.rotation_euler = (0, math.pi / 2, 0); o.scale = (.75, 1, 1); l = bpy.data.lights.new("desk", "AREA"); l.energy, l.size, l.color = 8, .20, (1, .80, .50); s.desk = bpy.data.objects.new("desk", l); bpy.context.scene.collection.objects.link(s.desk); s.desk.location = (x - .04, y - .06, DESK + .255); s.desk.rotation_euler = (0, math.radians(-24), 0)
    def plate(s):
        y = -.755; f = s.W + "/Fredoka.ttf"; R.box((.355, .035, .090), (0, y + .02, DESK + .045), s.M["wood"], .006); R.box((.335, .004, .072), (0, y, DESK + .045), s.M["tag"], .002); L = [R.sign("DENNIS'S BRAIN", (0, y - .0032, DESK + .060), 0, .046, s.M["ink"], f), R.sign("ATTORNEY AT NAP", (0, y - .0032, DESK + .027), 0, .0325, s.M["ink"], f)]
        for o in L: o.data.extrude = 0; o.data.space_character = 1.06; o.visible_shadow = False          # flat, or the letters shade each other
    def card(s, k):
        x, y = STACK[k]; c = R.box((.13, .006, .058), (x, y - .085, DESK + .030), s.M["card"], .002); c.rotation_euler.x = math.radians(-14); t = R.sign(k.upper(), (x, y - .0888, DESK + .031), 0, .044, s.M["red"] if k == "bed" else s.M["ink"], s.W + "/Fredoka.ttf"); t.rotation_euler.x += math.radians(-14); t.data.extrude = 0; t.visible_shadow = False; return c, t
    def stack(s, k, n, drop=0.):
        """n coins on the pile (a fraction is a coin on its way down). drop: how far the pile has gone through the desk."""
        C = s.coins[k]; x, y = STACK[k]; rnd = random.Random(k)
        while len(C) < math.ceil(n): i = len(C); a = R.tube(.036, COIN * .94, (0, 0, 0), s.M["gold"], n=36, bevel=.0014); a["at"] = (x + rnd.uniform(-.004, .004), y + rnd.uniform(-.004, .004)); a.rotation_euler.z = rnd.uniform(0, 6); C.append(a)
        for i, c in enumerate(C): fall = clamp(n - i); c.hide_render = n <= i; c.location = (*c["at"], DESK + .002 + COIN * (i + .5) + .35 * (1 - fall) ** 2 - drop)
    def light(s):
        sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .55, .5, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .06
        def lamp(at, to, watt, col, size): l = bpy.data.lights.new("a", "AREA"); l.energy, l.color, l.size = watt, col, size; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler(); return o
        lamp((-1.5, -1.9, 2.3), (0, 0, 1.2), 27, (1, .80, .58), .8); lamp((1.7, -.8, 1.7), (0, .1, 1.2), 11, (.62, .74, 1), .8); lamp((0, 1.0, 2.75), (0, .15, 1.2), 30, (1, .55, .40), .7); lamp((0, -.6, 2.9), (0, 1.4, 1.6), 9, (1, .50, .45), 1.2); s.sun = lamp((0, WALL + .3, 2.3), (0, -.3, 1.0), 0, (1, .95, .85), .9)
    def pose(s, t, say=None, nod=0., tilt=0., look=(0, -2.2, 1.33), smile=.25, brow=0., fear=0., hand=0., blink=0., lean=0., reach=None):
        """He sits behind the desk. hand: the right hand lifts the pen; reach: a point his left hand goes to."""
        P = s.P; b = .006 * math.sin(t * 1.5); hip = (P.rest["upperleg01.L"].translation + P.rest["upperleg01.R"].translation) / 2; P.start(V((0, .10, SEAT)), Quaternion((1, 0, 0), .05 + lean - .16 * fear), hip); P.turn("spine03", Quaternion((1, 0, 0), .04 + b)); P.turn("spine01", Quaternion((1, 0, 0), .03 - b))
        eye = P.head_of("head") + V((0, 0, .07)); d = (V(look) - eye).normalized(); d.z -= nod; P.face_to("head", d, UP + V((tilt, 0, 0)), (("neck01", .25), ("neck02", .25), ("neck03", .3))); P.gaze(V(look))
        for q, sd in (("L", 1), ("R", -1)):
            h = P.head_of(f"upperleg01.{q}"); P.reach(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", V((sd * .14, -.36, .09)), h + V((0, -1, .8))); sh = P.head_of(f"upperarm01.{q}"); rest = V((sd * .165, -.34, DESK + .035))
            if q == "R": w = rest + V((.02, -.02, .13 * hand)); f = V((.55, -.62, -.12 + .5 * hand)); n = V((.25, .1, -1))
            else: w = rest; f = V((-.62, -.55, -.10)); n = V((-.1, .05, -1))
            if q == "L" and reach: u, at = reach; w = w.lerp(V(at), u); f = f.lerp(V((.3, -.8, -.45)), u)
            if fear: w = w.lerp(P.head_of("head") + V((sd * .115, -.045, -.135)), ease(fear)); f = f.lerp(V((-sd * .12, -.10, 1)), ease(fear)); n = n.lerp(V((-sd * .5, .9, .1)), ease(fear))
            P.reach(f"upperarm01.{q}", f"lowerarm01.{q}", f"wrist.{q}", w, sh + V((sd * .8, .25, -.75))); P.hold(q, f, n); P.curl(q, 42 if q == "R" and not fear else 20 + 10 * fear, 18)
        H = P.hand["R"]; a = P.head_of("finger2-1.R"); s.pen.location = a + V((.0, -.005, .012)); s.pen.rotation_euler = V((.35, -.25, .9)).to_track_quat("Z", "Y").to_euler(); s.pen.hide_render = fear > .05
        F = dict(mouthSmile=smile * (1 - fear), browOuterUp=brow + .5 * fear, browInnerUp=.4 * brow + .9 * fear, eyeWide=.25 * brow + .9 * fear, eyeBlink=clamp(blink + .12 * (1 - fear) + (0 if brow else .06)), mouthStretch=.5 * fear, mouthFrown=.4 * fear, jawOpen=.35 * fear); [F.__setitem__(k, max(F.get(k, 0), v)) for k, v in (say or {}).items()]; P.face(**F); P.show()


def camera(at, to, lens, size, focus=None, f=2.8):
    sc = bpy.context.scene; c = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); c.name in sc.collection.objects or sc.collection.objects.link(c); tall = size[1] > size[0]; c.data.lens = lens; c.data.sensor_fit = "VERTICAL" if tall else "HORIZONTAL"; c.data.sensor_height = c.data.sensor_width = 36; c.location = at; c.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler(); sc.camera = c; c.data.dof.use_dof = focus is not None
    if focus is not None: c.data.dof.focus_distance = (V(focus) - V(at)).length; c.data.dof.aperture_fstop = f
    return c


def studio(size, samples):
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; r.resolution_x, r.resolution_y = size; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35; return sc


if __name__ == "__main__":
    W, out = sys.argv[1:3]; num = [int(a) for a in sys.argv[3:] if a.isdigit()]; opt = dict(a.split("=") for a in sys.argv[3:] if "=" in a); size = tuple(num[:2]) or (432, 768); n = num[2] if len(num) > 2 else 12
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = Office(W); g = lambda k, d: float(opt.get(k, d)); s.stack("bed", g("bed", 6)); s.stack("door", g("door", 4)); s.open(g("blind", 0)); s.pose(1.0, fear=g("fear", 0), brow=g("brow", .3), smile=g("smile", .35), hand=g("hand", 0)); tall = size[1] > size[0]
    camera((.12, -2.35, 1.46), (0, 0, 1.24), 44 if tall else 40, size, s.P.head_of("head")); sc = studio(size, n); sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
