"""Gerald and Margaret, made with MakeHuman (the MPFB add-on for Blender). Bodies, clothes, hair and faces are all CC0.

python people.py <gerald|margaret> <out.blend> [portrait.png]        BLENDER_USER_RESOURCES must point at a folder with MPFB and its packs (see README.md)
"""
import glob, math, os, sys
import bpy, addon_utils, numpy as np
from mathutils import Matrix, Quaternion, Vector

WHO = dict(
    gerald=dict(macro=dict(gender=1.0, age=.66, muscle=.42, weight=.42, proportions=.4, height=.56), skin="middleage_caucasian_male", hair="short04", brows="eyebrow010", tint=(.045, .028, .02), lid="eyelashes01",
        wear=["toigo_suit_with_jacket_and_bowtie", "shoes02"],
        shape={"head/head-scale-vert-incr": .7, "head/head-oval": .5, "nose/nose-scale-vert-incr": .7, "nose/nose-scale-depth-incr": 1.0, "nose/nose-hump-incr": .7, "nose/nose-point-down": .4, "cheek/l-cheek-bones-incr": .6, "cheek/r-cheek-bones-incr": .6, "chin/chin-height-incr": .35, "chin/chin-width-decr": .4, "ears/l-ear-wing-incr": .9, "ears/r-ear-wing-incr": .9, "ears/l-ear-scale-incr": .5, "ears/r-ear-scale-incr": .5, "eyes/l-eye-scale-incr": 1.0, "eyes/r-eye-scale-incr": 1.0, "neck/neck-scale-vert-incr": .7, "neck/neck-scale-horiz-decr": .5}),
    margaret=dict(macro=dict(gender=0.0, age=.97, muscle=.3, weight=.68, proportions=.35, height=.3), skin="old_caucasian_female", hair="rehmanpolanski_hair_bun_brown", brows="eyebrow003", tint=(.70, .68, .74), lid="eyelashes02",
        wear=["female_elegantsuit01", "shoes03", "spamrakuen_sagerfrogs_glasses_01"],
        shape={"head/head-round": .6, "head/head-fat-incr": .5, "nose/nose-volume-incr": .5, "nose/nose-point-up": .3, "eyes/l-eye-scale-incr": 1.0, "eyes/r-eye-scale-incr": 1.0, "head/head-age-incr": 1.0, "chin/chin-width-incr": .2, "neck/neck-scale-vert-decr": .4}))


def mpfb():
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
    from bl_ext.user_default.mpfb.services.faceservice import FaceService as F
    return L, H, T, F


def tint(o, c, gain=1.0, rough=.55):
    """Hair and brows come as brown pictures: keep the light and dark of the picture, change the colour."""
    for sl in o.material_slots:
        t = sl.material.node_tree; b = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b: continue
        i = b.inputs["Base Color"]; b.inputs["Roughness"].default_value = rough
        if i.is_linked: f = i.links[0].from_socket; bw = t.nodes.new("ShaderNodeRGBToBW"); m = t.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; r = t.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = .25; r.inputs["To Max"].default_value = 2.2 * gain; r.inputs["From Max"].default_value = .45; t.links.new(f, bw.inputs[0]); t.links.new(bw.outputs[0], r.inputs[0]); v = t.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[0].default_value = c; t.links.new(r.outputs[0], v.inputs["Scale"]); t.links.new(v.outputs[0], i)
        else: i.default_value = (*c, 1)


def recolour(o, f):
    """Dye the clothes: f gets the picture as (pixels, 3) sRGB values and gives it back in new colours."""
    for sl in o.material_slots:
        for n in sl.material.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and "diff" in n.image.filepath.lower() + n.image.name.lower(): im = n.image; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); q = a.reshape(-1, 4); q[:, :3] = np.clip(f(q[:, :3].copy()), 0, 1); im.pixels.foreach_set(a); im.update(); im.pack()


def dinner_suit(c):
    hi, lo = c.max(1), c.min(1); light = hi.copy(); sat = (hi - lo) / (hi + 1e-3); out = c * .42; n = int(len(c) ** .5); k = np.arange(len(c)); shirt = ((k % n > .74 * n) & (k // n > .78 * n)) | (hi > .75);   # the shirt pieces are in the top right corner of the picture
    out[shirt] = (.93 + .05 * (light[shirt, None] - .8)) * np.array([1, .99, .97]); bow = (sat > .16) & ~shirt; out[bow] = (.45 + light[bow, None] * .55) * np.array([.80, .06, .09]); return out


def lilac(c):
    red = np.clip((c[:, 0] - c[:, 1]) * 3, 0, 1)[:, None]; pale = np.clip((c.mean(1) - .35) * 3, 0, 1)[:, None]; skirt = (np.abs(c[:, 0] - c[:, 1]) < .06)[:, None] & (c.mean(1) > .2)[:, None] & (c.mean(1) < .4)[:, None]; base = np.array([.72, .60, .84]); out = base * (1 - np.maximum(red, pale)) + np.array([.97, .93, .96]) * np.maximum(red, pale); return np.where(skirt, np.array([.42, .24, .46]), out)


def mat(name, c, rough=.5, metal=0, coat=0, sheen=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    for k, v in (("Base Color", (*c, 1)), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Sheen Weight", sheen)): b.inputs[k].default_value = v
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    return m


def on_head(rig, objs, bone="head"):
    """Things that ride along with the head: moustache, curls, pearls."""
    b = rig.data.bones[bone]; rest = rig.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))
    for o in objs: w = o.matrix_world.copy(); o.parent, o.parent_type, o.parent_bone = rig, "BONE", bone; o.matrix_parent_inverse = Matrix(); o.matrix_basis = rest.inverted() @ w


def smooth(o, m): o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o


def ray(objs, a, d):
    """First point on the body along a line, in world space."""
    dg = bpy.context.evaluated_depsgraph_get(); best = None
    for o in objs:
        e = o.evaluated_get(dg); i = o.matrix_world.inverted(); ok, p, n, _ = e.ray_cast(i @ Vector(a), (i.to_3x3() @ Vector(d)).normalized())
        if ok: p = o.matrix_world @ p; best = (p, n) if best is None or (p - Vector(a)).length < (best[0] - Vector(a)).length else best
    return best


def moustache(body, rig, c):
    """Two waxed ends, laid on the skin between nose and lip and curled up at the tips."""
    lip = max((body.matrix_world @ v.co for v in [body.data.vertices[i] for i in range(13380)] if abs((body.matrix_world @ v.co).x) < .004 and MOUTH(rig)[0] < (body.matrix_world @ v.co).z < MOUTH(rig)[1]), key=lambda p: -p.y); m = mat("moustache", c, .45, sheen=.3); out = []
    for sd in (1, -1):
        cu = bpy.data.curves.new("m", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0062; cu.bevel_resolution = 5; cu.resolution_u = 10; sp = cu.splines.new("NURBS"); pts = []
        for k in range(8):
            u = k / 7; x = sd * (.002 + .047 * u); z = lip.z + .001 - .006 * math.sin(u * math.pi * .8) + .020 * max(0, u - .55) ** 1.2 * 2.6; h = ray([body], (x, lip.y - .2, z), (0, 1, 0)); y = (h[0].y if h else lip.y + .02) - .003 - .010 * max(0, u - .6); pts.append((x, y, z, max(.12, (1 - u) ** .7 * 1.05 if k else .7)))
        sp.points.add(len(pts) - 1)
        for q, (x, y, z, r) in zip(sp.points, pts): q.co = (x, y, z, 1); q.radius = r
        sp.order_u = 4; sp.use_endpoint_u = True; o = bpy.data.objects.new("moustache", cu); cu.materials.append(m); bpy.context.scene.collection.objects.link(o); out.append(o)
    bpy.context.view_layer.update(); on_head(rig, out); return out


def MOUTH(rig): z = (rig.matrix_world @ rig.data.bones["oris01"].head_local).z; return z + .010, z + .030


def perm(hair, rig, c):
    """A proper set and blow-dry: about two hundred soft curls on top of the hair."""
    import random; rnd = random.Random(4); dg = bpy.context.evaluated_depsgraph_get(); e = hair.evaluated_get(dg); W = hair.matrix_world; P = [(W @ v.co, (W.to_3x3() @ v.normal).normalized()) for v in e.data.vertices]; top = max(p.z for p, _ in P); h = rig.matrix_world @ rig.data.bones["head"].tail_local; keep = []
    for p, n in rnd.sample(P, len(P)):
        if all((p - q).length > .021 for q, _ in keep) and p.z > top - .155: keep.append((p, n))
    m = mat("curls", c, .6, sheen=.5); out = []
    for p, n in keep:
        r = rnd.uniform(.0165, .022); bpy.ops.mesh.primitive_torus_add(major_radius=r * .50, minor_radius=r * .56, major_segments=14, minor_segments=8, location=p + n * .004); o = bpy.context.object; o.rotation_euler = (n.to_track_quat("Z", "Y") @ Quaternion((1, 0, 0), rnd.uniform(-.7, .7))).to_euler(); smooth(o, m); out.append(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in out]; bpy.context.view_layer.objects.active = out[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = "curls"; bpy.context.view_layer.update(); on_head(rig, [o]); return o


def pearls(body, blouse, rig):
    n = rig.matrix_world @ rig.data.bones["neck01"].head_local; m = mat("pearl", (.93, .89, .84), .18, coat=1); out = []
    for k in range(30):
        a = 2 * math.pi * k / 30; front = max(0, -math.sin(a)); p = Vector((n.x + .062 * math.cos(a), n.y + .012 + .058 * math.sin(a), n.z + .022 - .048 * front ** 2)); d = Vector((math.cos(a), math.sin(a), -.15 * front)); h = ray([body], p + d * .25, -d); q = h[0] if h else p; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0068, segments=14, ring_count=8, location=q + d * .005); out.append(smooth(bpy.context.object, m))
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in out]; bpy.context.view_layer.objects.active = out[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = "pearls"; bpy.context.view_layer.update(); on_head(rig, [o], "neck01"); return o


def make(who):
    L, H, T, F = mpfb(); c = WHO[who]; data = L.get_user_data(); own = L.get_mpfb_data("targets"); find = lambda kind, name: glob.glob(f"{data}/{kind}/{name}/*.mhclo")[0]
    macro = {**T.get_default_macro_info_dict(), **c["macro"], "race": dict(asian=0, caucasian=1, african=0)}
    body = H.create_human(macro_detail_dict=macro, scale=.1); body.name = who
    for k, w in c["shape"].items(): T.load_target(body, f"{own}/{k}.target.gz", weight=w)
    rig = H.add_builtin_rig(body, "default_no_toes"); rig.name = who + "_rig"; made = {}
    for kind, name in (("eyes", "high-poly"), ("teeth", "teeth_base"), ("tongue", "tongue01"), ("eyelashes", c["lid"]), ("eyebrows", c["brows"]), ("hair", c["hair"])): made[kind] = H.add_mhclo_asset(find(kind, name), body, asset_type=kind.capitalize(), subdiv_levels=0 if kind != "eyes" else 1, material_type="PROCEDURAL_EYES" if kind == "eyes" else "MAKESKIN")
    for k in c["wear"]: made[k] = H.add_mhclo_asset(find("clothes", k), body, asset_type="Clothes", subdiv_levels=1)
    H.set_character_skin(glob.glob(f"{data}/skins/{c['skin']}/*.mhmat")[0], body, skin_type="ENHANCED_SSS")
    F.load_targets(body, load_microsoft_visemes=False, load_meta_visemes=True, load_arkit_faceunits=True); F.interpolate_targets(body)
    for k in ("hair", "eyebrows"): tint(made[k], c["tint"])
    bpy.context.view_layer.update()
    if who == "gerald": recolour(made[c["wear"][0]], dinner_suit); moustache(body, rig, (.02, .013, .01))
    else: recolour(made[c["wear"][0]], lilac); perm(made["hair"], rig, (.66, .63, .72)); pearls(body, made[c["wear"][0]], rig)
    return body, rig, made


def studio(at, dist, out, size=(720, 900), samples=24, lens=60, up=0):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = size; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.35, .30, .27, 1)
    for p, e, z, col in (((-1.6, -2.2, 2.6), 110, 1.4, (1, .9, .78)), ((2.2, -1.4, 1.6), 35, 1.8, (.75, .85, 1)), ((.6, 2.0, 2.4), 90, .9, (1, .85, .7))): l = bpy.data.lights.new("l", "AREA"); l.energy, l.size, l.color = e, z, col; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = Vector(p) + Vector((at[0], at[1], 0)); o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); cam.data.lens = lens; cam.location = Vector(at) + Vector((dist * .35, -dist, up)); cam.rotation_euler = (Vector(at) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam; sc.view_settings.view_transform = "AgX"; sc.render.filepath = out; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    who, out = sys.argv[1:3]; body, rig, made = make(who); print("made", {k: o.name for k, o in made.items()}, "height %.2f" % max((body.matrix_world @ v.co).z for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)); print("bones", len(rig.data.bones), [b.name for b in rig.data.bones if "finger" not in b.name and "eye" not in b.name][:70])
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
    if len(sys.argv) > 3: h = rig.matrix_world @ rig.data.bones["head"].head_local; studio((h.x, h.y, h.z - .02), 1.35, os.path.abspath(sys.argv[3]))
