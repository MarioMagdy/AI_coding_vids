"""Dennis in his pyjamas, his brain (the same man, awake, in a very good suit) and my mother, made with MakeHuman like Gerald (worlds/waiter/people.py): python cast.py <dennis|brain|mum|me> <out.blend> [portrait.png]"""
import glob, os, sys
import bpy, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/../waiter"); import people as P

FACE = {"head/head-round": .45, "head/head-fat-incr": .35, "nose/nose-volume-incr": .5, "nose/nose-scale-horiz-incr": .3, "ears/l-ear-scale-incr": .6, "ears/r-ear-scale-incr": .6, "mouth/mouth-lowerlip-volume-incr": .5, "chin/chin-width-incr": .2}
MAN = dict(macro=dict(gender=1.0, age=.52, muscle=.42, weight=.60, proportions=.5, height=.52), race=dict(asian=.1, caucasian=.75, african=.15), skin="young_caucasian_male2", brows="eyebrow010", tint=(.055, .032, .02), lid="eyelashes01", shape=FACE)
WHO = dict(dennis=dict(MAN, hair="culturalibre_hair_05", wear=["male_casualsuit03"]),
    brain=dict(MAN, hair="short04", wear=["toigo_male_double-breasted_suit", "shoes02"]),
    me=dict(MAN, macro=dict(MAN["macro"], weight=.5), skin="middleage_asian_male", hair="short02", wear=["male_casualsuit02"]),          # only an arm and two feet are ever seen
    mum=dict(macro=dict(gender=0.0, age=.86, muscle=.40, weight=.70, proportions=.4, height=.30), race=dict(asian=.1, caucasian=.70, african=.20), skin="middleage_caucasian_female", hair="rehmanpolanski_hair_bun_brown", brows="eyebrow002", tint=(.045, .026, .018), lid="eyelashes02", wear=["mindfront_kimono"],
        shape={"head/head-round": .5, "head/head-fat-incr": .45, "nose/nose-volume-incr": .4, "nose/nose-hump-incr": .3, "head/head-age-incr": .6, "eyes/l-eye-scale-incr": .6, "eyes/r-eye-scale-incr": .6, "chin/chin-width-incr": .2, "neck/neck-scale-vert-decr": .3, "mouth/mouth-scale-horiz-incr": .15}))


def pyjamas(c):
    """A striped shirt and jeans become striped pyjamas. The texture lies as an n x n picture, its first row at the bottom."""
    n = int(len(c) ** .5); k = np.arange(len(c)); x, y = k % n / n, k // n / n; light = c.max(1); base, white, navy = np.array([.42, .60, .80]), np.array([.93, .94, .95]), np.array([.10, .16, .36])
    red = np.clip((c[:, 0] - c[:, 1]) * 4, 0, 1)[:, None]; grey = (np.clip((light - .32) * 4, 0, 1) * (c[:, 0] - c[:, 1] < .12))[:, None]; shirt = base * (1 - red) + white * red; shirt = shirt * (1 - grey) + white * grey
    jeans = (y > .405) & (x < .83) & (c[:, 2] > c[:, 0] + .02) | ((y > .405) & (x > .06) & (x < .83) & (light > .5)); u = (x * 1024 / 19.6) % 1; stripe = np.clip(1 - np.abs(u - .5) * 5.2, 0, 1)[:, None] ** .5; shade = .9 + .2 * (light - .45)[:, None]
    return np.where(jeans[:, None], (base * (1 - stripe) + white * stripe) * np.clip(shade, .82, 1.05), shirt)


def curlers(hair, body, rig):
    """Three rows of pink rollers, because nobody was supposed to see her this early."""
    pink, pin = P.mat("roller", (.93, .22, .42), .45), P.mat("pin", (.75, .75, .78), .3, 1); h = rig.matrix_world @ rig.data.bones["head"].tail_local; V = P.Vector; out = []
    for row, (tip, xs) in enumerate(((52, (-.048, 0, .048)), (82, (-.062, -.021, .021, .062)), (112, (-.050, 0, .050)), (142, (-.030, .030)))):
        for x in xs:
            a = P.math.radians(tip); d = V((x * 7, -P.math.cos(a), P.math.sin(a))).normalized(); c = V((0, h.y + .015, h.z - .075)); q = P.ray([hair, body], c + d * .4, -d)
            if not q: continue
            p, r = q[0] + d * .012, .0165; bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=.043, vertices=28, location=p); o = bpy.context.object; o.rotation_euler = (0, P.math.pi / 2, P.math.atan2(d.x, 1) * .4); P.smooth(o, pink); b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = .004, 3; out.append(o)
            for k in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.0022, major_segments=28, minor_segments=8, location=p + V((k * .0175, 0, 0)), rotation=o.rotation_euler); out.append(P.smooth(bpy.context.object, pink))
            bpy.ops.mesh.primitive_cylinder_add(radius=.0014, depth=.056, vertices=8, location=p + d * r, rotation=(0, P.math.pi / 2, .25)); out.append(P.smooth(bpy.context.object, pin))
    bpy.context.view_layer.update(); P.on_head(rig, out); return out


def nightgown(body, rig):
    """White cotton under the dressing gown, up to the collarbone."""
    m = P.mat("cotton", (.90, .89, .86), .9, sheen=.3); body.data.materials.append(m); k = len(body.data.materials) - 1; w = body.matrix_world; n = w.inverted() @ (rig.matrix_world @ rig.data.bones["neck01"].head_local); f = w.to_scale().x
    k_ = body.shape_key_add(name="now", from_mix=True); at = [d.co.copy() for d in k_.data]; body.shape_key_remove(k_)        # with her shape on, not the average person underneath
    for q in body.data.polygons:
        c = sum((at[i] for i in q.vertices), P.Vector()) / len(q.vertices)
        if c.z < n.z - (.030 + .035 * max(0, 1 - (abs(c.x) * f / .09) ** 2)) / f and c.z > n.z - .75 / f and abs(c.x) * f < .20: q.material_index = k


def make(who):
    L, H, T, F = P.mpfb(); c = WHO[who]; data = L.get_user_data(); own = L.get_mpfb_data("targets"); find = lambda kind, name: glob.glob(f"{data}/{kind}/{name}/*.mhclo")[0]
    body = H.create_human(macro_detail_dict={**T.get_default_macro_info_dict(), **c["macro"], "race": c["race"]}, scale=.1); body.name = who
    for k, w in c["shape"].items(): f = f"{own}/{k}.target.gz"; T.load_target(body, f, weight=w) if os.path.exists(f) else print("no such shape:", k)
    rig = H.add_builtin_rig(body, "default_no_toes"); rig.name = who + "_rig"; made = {}
    for kind, name in (("eyes", "high-poly"), ("teeth", "teeth_base"), ("tongue", "tongue01"), ("eyelashes", c["lid"]), ("eyebrows", c["brows"]), ("hair", c["hair"])): made[kind] = H.add_mhclo_asset(find(kind, name), body, asset_type=kind.capitalize(), subdiv_levels=0 if kind != "eyes" else 1, material_type="PROCEDURAL_EYES" if kind == "eyes" else "MAKESKIN")
    for k in c["wear"]: made[k] = H.add_mhclo_asset(find("clothes", k), body, asset_type="Clothes", subdiv_levels=1)
    H.set_character_skin(glob.glob(f"{data}/skins/{c['skin']}/*.mhmat")[0], body, skin_type="ENHANCED_SSS"); F.load_targets(body, load_microsoft_visemes=False, load_meta_visemes=True, load_arkit_faceunits=True); F.interpolate_targets(body)
    for k in ("hair", "eyebrows"): P.tint(made[k], c["tint"])
    if who == "dennis": P.recolour(made[c["wear"][0]], pyjamas)
    if who == "me": P.recolour(made[c["wear"][0]], lambda q: np.repeat(.30 + .42 * q.mean(1)[:, None], 3, 1) * np.array([1, .99, .97]))
    for sl in made[c["wear"][0]].material_slots:
        for n in sl.material.node_tree.nodes:
            if n.type == "NORMAL_MAP": n.inputs["Strength"].default_value = .45
            if n.name == "aoMix": n.inputs[0].default_value = 0             # no painted shadows at the waist and the cuffs: the light makes its own
    bpy.context.view_layer.update(); who == "mum" and (curlers(made["hair"], body, rig), nightgown(body, rig)); return body, rig, made


if __name__ == "__main__":
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    who, out = sys.argv[1:3]; body, rig, made = make(who); print("made", {k: o.name for k, o in made.items()}, "height %.2f" % max((body.matrix_world @ v.co).z for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices))
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
    if len(sys.argv) > 3: h = rig.matrix_world @ rig.data.bones["head"].head_local; P.studio(*(((h.x, h.y, h.z), 1.2) if "--face" in sys.argv else ((h.x, h.y, h.z - .45), 2.6)), os.path.abspath(sys.argv[3]), size=(540, 720), samples=12, lens=55)
