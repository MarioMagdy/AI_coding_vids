"""Everything a Roblox-style scene needs besides the avatar: a stage that writes motion to the timeline, a crowd with one mind, and props."""
import math, os, time
import bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont
import cairo
from avatar import Avatar, Look, Mayor, mixc, rgb

FPS = 24
clamp = lambda x, a=0., b=1.: max(a, min(b, x)); lerp = lambda a, b, u: a + (b - a) * u; mix = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b)); S, C = math.sin, math.cos
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def back(u): u = clamp(u) - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2      # shoots past and settles
def bump(t, a, d): return S(math.pi * clamp((t - a) / d))                 # up and down again
ARMS = dict(LeftUpperArm=(4, 7, 0), LeftLowerArm=(14, 0, 0), RightUpperArm=(4, 7, 0), RightLowerArm=(14, 0, 0))
def stride(p, a=32): s = S(p); return dict(LeftUpperLeg=(a * s, 0, 0), RightUpperLeg=(-a * s, 0, 0), LeftLowerLeg=(-a * max(0, C(p)) * .9, 0, 0), RightLowerLeg=(-a * max(0, -C(p)) * .9, 0, 0), LeftUpperArm=(-a * s * 1.1, 7, 0), RightUpperArm=(a * s * 1.1, 7, 0), LeftLowerArm=(18, 0, 0), RightLowerArm=(18, 0, 0))


def paint(name, c, rough=.55, emit=0, metal=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; lin = cairo.hexlin(c.lstrip("#")); b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*lin, 1); b.inputs["Emission Strength"].default_value = emit
    return m


class Stage:
    def __init__(s, W, name):
        s.tmp = f"{W}/tmp/{name}"; os.makedirs(s.tmp, exist_ok=True)     # its own folder: shots are filmed side by side, and Hamada once left in the mayor's suit
        s.W, s.T, s.fbx = W, W + "/tex", W + "/rig/BlockyCharacter.fbx"; bpy.ops.wm.open_mainfile(filepath=W + "/street.blend"); s.pref = bpy.context.preferences.edit; s.pref.keyframe_new_interpolation_type = "LINEAR"; s.sc = bpy.context.scene; s.sc.render.fps = FPS; s.actors, s.cars, s.things, s.flags = [], [], [], []; s.focus = None; s.f = 5; Mayor.font = W + "/mont.ttf"
    # ---- people
    def actor(s, moods, look=None, **k): a = Avatar(s.fbx, tmp=s.tmp, moods=moods, look=look or Look(skin="#3fd8c4"), **k); a.now = moods[0]; s.actors.append(a); return a
    def seller(s):
        m = s.actor([("happy", (-.3, .1)), ("sly", (-.2, .1)), ("shock", (0, 0))], Look(skin="#b9764a", shirt="#f7f5ef", shorts="#f7f5ef", dots="#f7f5ef", hair=None)); w = paint("cap", "#f3f2ec")
        for f, k, z, sc in ((bpy.ops.mesh.primitive_cylinder_add, dict(radius=.52, depth=.75, vertices=40), 3.45, (1, 1, 1)), (bpy.ops.mesh.primitive_uv_sphere_add, dict(radius=.62), 3.85, (1, 1, .5))): f(location=(0, 0, z), **k); o = bpy.context.object; o.scale = sc; o.data.materials.append(w); [setattr(p, "use_smooth", True) for p in o.data.polygons]; m.stick(o, "Head", o.matrix_basis.copy())
        m.place(16.72, .1, turn=-80, z=.16); return m
    def mayor(s):
        m = s.actor([("flat", (0, 0)), ("flat", (-.8, 0)), ("happy", (-.8, 0)), ("dead", (0, 0))], Mayor()); grey, red, black = paint("beard", "#a9a6a0", .9), paint("tarboosh", "#b3202a", .8), paint("tassel", "#1a1513", .8); parts = []
        for i in range(26):                                              # ten years of beard
            u = i / 25; a = i * 2.4; bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=14, ring_count=8, location=(C(a) * .30 * (1 - u * .75), -.62 + S(a) * .09, 2.18 - u * 1.25)); o = bpy.context.object; o.scale = (.25 * (1 - u * .5), .17 * (1 - u * .35), .24); o.data.materials.append(grey); parts.append(o)
        bpy.ops.mesh.primitive_cone_add(radius1=.56, radius2=.44, depth=.62, vertices=40, location=(0, .02, 3.40)); o = bpy.context.object; o.data.materials.append(red); parts.append(o)
        for z in (3.70, 3.55, 3.40): bpy.ops.mesh.primitive_uv_sphere_add(radius=.055, segments=10, ring_count=6, location=(.47, -.1, z)); o = bpy.context.object; o.scale = (1, 1, 1.8); o.data.materials.append(black); parts.append(o)
        for o in parts: [setattr(p, "use_smooth", True) for p in o.data.polygons]; m.stick(o, "Head", o.matrix_basis.copy())
        return m
    def crowd(s, a, spots):
        """Many copies of one actor. They do exactly what he does, because they share one brain. spots: (x, y, turn)."""
        c = bpy.data.collections.new("crowd"); fam = [a.root, a.rig, *a.parts.values()] + [o for o in bpy.data.objects if o.parent == a.rig and o not in a.parts.values()]
        for o in fam: [k.objects.unlink(o) for k in list(o.users_collection)]; c.objects.link(o)
        a.home = True; out = []
        for x, y, turn in spots: e = bpy.data.objects.new("copy", None); e.instance_type = "COLLECTION"; e.instance_collection = c; s.sc.collection.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, math.radians(turn)); out.append(e)
        return out
    # ---- things
    def car(s, kind, x, y, v): o = cairo.car(kind, x, y, 180 if v < 0 else 0); s.cars.append((o, x, y, v)); return o
    def move(s, *o): s.things += [q for q in o if q not in s.things]; return o[0]
    def fill(s, pos, at, watt=260, size=2.2): l = bpy.data.lights.new("fill", "AREA"); l.energy, l.size, l.color = watt, size, (1, .95, .88); o = bpy.data.objects.new("fill", l); s.sc.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(pos) - Vector(at)).to_track_quat("Z", "Y").to_euler()
    def join(s, name, parts, hold=True):
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object; o.name = name; s.sc.cursor.location = (0, 0, 0); bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); return o
    def box(s, size, at, m, bevel=.02): bpy.ops.mesh.primitive_cube_add(size=1, location=at); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, scale=True); o.data.materials.append(m); b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; bpy.ops.object.modifier_apply(modifier="b"); return o
    def tube(s, r, h, at, m, r2=None): bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, vertices=32, location=at); o = bpy.context.object; o.data.materials.append(m); [setattr(p, "use_smooth", len(p.vertices) == 4) for p in o.data.polygons]; return o
    def ball(s, r, at, m, sc=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=14, location=at); o = bpy.context.object; o.scale = sc; o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
    def sandwich(s):
        bread, meat, leaf = paint("bread", "#d9a45b", .8), paint("meat", "#8a4a2a", .6), paint("leaf", "#5fae3f", .6); o = s.join("sandwich", [s.box((.34, .16, .07), (0, 0, .07), bread, .03), s.box((.36, .18, .03), (0, 0, .02), leaf, .01), s.box((.33, .15, .04), (0, 0, -.01), meat, .01), s.box((.34, .16, .06), (0, 0, -.06), bread, .02)]); return s.move(o)
    def bowl(s):
        w, r, g = paint("bowl", "#eef0f3", .3), paint("rice", "#c98a3c", .8), paint("pasta", "#f1cf7c", .6); L = [s.tube(.085, .11, (0, 0, 0), w, .15), s.ball(.135, (0, 0, .05), r, (1, 1, .55))]
        for i in range(16): a = i * 2.4; q = .1 * math.sqrt(i / 16); L.append(s.ball(.022, (C(a) * q, S(a) * q, .12 - q * .35), g, (1.7, .8, .8)))
        return s.move(s.join("bowl", L))
    def brain(s):
        """Two halves, folded all over, with a dark gap in the middle and a stem."""
        p, d = paint("brain", "#ff8fa8", .35, coat=.5), paint("fold", "#c94a6c", .5); L = [s.ball(1, (0, 0, 0), d, (.185, .225, .15)), s.tube(.045, .14, (0, .06, -.17), p, .06)]
        for i in range(64):
            z = 1 - 2 * (i + .5) / 64; r = math.sqrt(1 - z * z); a = i * 2.39996; x, y = C(a) * r, S(a) * r
            if abs(x) > .1: o = s.ball(.05, (x * .185 + math.copysign(.012, x), y * .225, z * .15 + .01), p, (.8, 1.5, .8)); o.rotation_euler = (0, 0, i * 1.7)
            if abs(x) > .1: L.append(o)
        return s.move(s.join("brain", L))
    def flop(s): b, w = paint("flop", "#2a62ff", .5), paint("sole", "#f4f4f4", .6); return s.move(s.join("flop", [s.box((.16, .3, .025), (0, 0, 0), w, .01), s.box((.165, .305, .02), (0, 0, -.02), b, .01), s.box((.13, .035, .03), (0, .05, .03), b, .01)]))
    def board(s, texts, at, turn=0, size=(1.25, 1.0), post=1.0):
        """A wooden sign. texts: one list of (words, size, colour, height) per face it can show."""
        wood, dark = paint("wood", "#9b6a3c", .75), paint("post", "#6e4526", .8); cairo.textured(wood, s.T, "plastered_wall_02", .5, cairo.hexlin("9b6a3c"), .9, .8, .75); w, h = size; root = bpy.data.objects.new("board", None); s.sc.collection.objects.link(root); L = [s.box((.09, .09, post + h), (x, .06, (post + h) / 2), dark, .01) for x in (-w * .36, w * .36)] + [s.box((w, .06, h), (0, 0, post + h / 2), wood, .025)]
        me = bpy.data.meshes.new("face"); me.from_pydata([(-w * .47, -.034, post + h * .04), (w * .47, -.034, post + h * .04), (w * .47, -.034, post + h * .96), (-w * .47, -.034, post + h * .96)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", v) for i, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; face = bpy.data.objects.new("face", me); s.sc.collection.objects.link(face); m = paint("ink", "#f3ead2", .7); me.materials.append(m); t = m.node_tree; b = t.nodes["Principled BSDF"]; col = None; vals = []
        for i, T in enumerate(texts):
            im = Image.new("RGB", (1000, round(1000 * h / w)), "#f3ead2"); d = ImageDraw.Draw(im); d.rectangle([14, 14, im.size[0] - 15, im.size[1] - 15], outline="#2a1a10", width=9)
            for x, z, c, y in T: d.text((500, y * im.size[1]), x, font=ImageFont.truetype(s.W + "/mont.ttf", z), fill=c, anchor="mm")
            p = f"{s.tmp}/board_{i}.png"; im.save(p); n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(p, check_existing=False)
            if col is None: col = n.outputs[0]
            else: v = t.nodes.new("ShaderNodeValue"); mx = t.nodes.new("ShaderNodeMixRGB"); t.links.new(v.outputs[0], mx.inputs[0]); t.links.new(col, mx.inputs[1]); t.links.new(n.outputs[0], mx.inputs[2]); col = mx.outputs[0]; vals.append(v.outputs[0]); v.outputs[0].default_value = 0
        t.links.new(col, b.inputs["Base Color"])
        for o in L + [face]: o.parent = root
        root.location = at; root.rotation_euler = (0, 0, math.radians(turn)); s.flags.append(vals); return s.move(root), vals
    def cat(s):
        """Blocky, orange, unimpressed. Returns (body, legs); it walks towards +x."""
        o, d, w, k, p = [paint(*a) for a in (("fur", "#ef8a34", .75), ("stripe", "#b9581c", .75), ("white", "#fbf7ef", .6), ("pupil", "#15110f", .3), ("nose", "#ff9db0", .5))]
        L = [s.box((.46, .2, .19), (0, 0, .29), o, .03), s.box((.21, .23, .2), (.3, 0, .43), o, .03), s.box((.05, .13, .07), (.41, 0, .385), w, .012), s.box((.015, .03, .02), (.437, 0, .405), p, .004), s.box((.05, .05, .3), (-.235, 0, .46), o, .012), s.box((.052, .052, .07), (-.235, 0, .6), d, .012)]
        L += [s.box((.035, .206, .196), (x, 0, .29), d, .004) for x in (-.13, -.03, .07)] + [s.box((.05, .055, .08), (.28, q * .08, .56), o, .01) for q in (1, -1)] + [s.box((.012, .062, .05), (.407, q * .062, .455), w, .004) for q in (1, -1)] + [s.box((.008, .03, .03), (.413, q * .062, .447), k, .002) for q in (1, -1)] + [s.box((.012, .066, .02), (.411, q * .062, .478), o, .003) for q in (1, -1)]
        b = s.move(s.join("cat", L)); G = []
        for x, y in ((.17, .065), (.17, -.065), (-.17, .065), (-.17, -.065)): g = s.join("paw", [s.box((.06, .06, .2), (0, 0, -.1), o, .01), s.box((.066, .066, .045), (0, 0, -.19), w, .01)]); g.parent = b; g.location = (x, y, .21); G.append(s.move(g))
        return b, G
    # ---- filming
    def film(s, dur, view, act, out, pct=50, spp=5, frames=None, sun=(48, 240), sky=1.9, power=7.5, blur=.4):
        """view(t) -> where the camera is, what it looks at, how wide. act(t) puts everything in its place."""
        p, a, fov = view(0); cam = cairo.camera(p, a, fov, s.focus or a, s.f); cairo.light(s.T, sun=sun, strength=power, sky=sky, turn=60); cairo.settings(samples=spp, scale=pct, look="AgX - Medium High Contrast", exposure=.55); c, sc = s.sc.cycles, s.sc; c.use_fast_gi = True; c.fast_gi_method = "REPLACE"; c.ao_bounces_render = 1; sc.world.light_settings.distance = 6
        N = round(dur * FPS); sc.frame_start, sc.frame_end = 1, N; sc.render.use_motion_blur = blur > 0; sc.render.motion_blur_shutter = blur or .4; key = lambda o, *w: [o.keyframe_insert(k, frame=fr) for k in w]
        for fr in range(0, N + 2):
            t = (fr - 1) / FPS
            for o, x, y, v in s.cars: o.location = (x, y + v * t, 0)
            act(t)
            for x in s.actors: key(x.root, "location", "rotation_euler", "scale"); [b.keyframe_insert("rotation_quaternion", frame=fr) for b in x.rig.pose.bones if b.name in KEYED]
            for o, *_ in s.cars: key(o, "location")
            for o in s.things: key(o, "location", "rotation_euler", "scale")
            v = view(t); cam.location = v[0]; cam.rotation_euler = (Vector(v[1]) - Vector(v[0])).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(v[2]); key(cam, "location", "rotation_euler"); cam.data.keyframe_insert("lens", frame=fr); s.pref.keyframe_new_interpolation_type = "CONSTANT"
            for x in s.actors: x.show(x.now, fr)
            for F in s.flags: [q.keyframe_insert("default_value", frame=fr) for q in F]
            s.pref.keyframe_new_interpolation_type = "LINEAR"
        os.makedirs(out, exist_ok=True); t0, n = time.time(), 0
        for fr in frames or range(1, N + 1):
            f = f"{out}/{fr:03d}.png"
            if not frames and os.path.exists(f): continue                  # carry on where it stopped
            sc.frame_set(fr); sc.render.filepath = f; bpy.ops.render.render(write_still=True); n += 1
        print(f"DONE {os.path.basename(out)}: {N} frames, {(time.time() - t0) / max(1, n):.1f} s each", flush=True)

KEYED = {"UpperTorso", "Head", *(f"{a}{b}" for a in ("Left", "Right") for b in ("UpperArm", "LowerArm", "UpperLeg", "LowerLeg"))}
