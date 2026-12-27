"""Dennis in his pyjamas, made with MakeHuman like Gerald (worlds/waiter/people.py): python cast.py dennis <out.blend> [portrait.png]"""
import glob, os, sys
import bpy, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/../waiter"); import people as P

WHO = dict(dennis=dict(macro=dict(gender=1.0, age=.52, muscle=.42, weight=.60, proportions=.5, height=.52), race=dict(asian=.1, caucasian=.75, african=.15), skin="young_caucasian_male2", hair="culturalibre_hair_05", brows="eyebrow010", tint=(.055, .032, .02), lid="eyelashes01", wear=["male_casualsuit03"],
    shape={"head/head-round": .45, "head/head-fat-incr": .35, "nose/nose-volume-incr": .5, "nose/nose-scale-horiz-incr": .3, "ears/l-ear-scale-incr": .6, "ears/r-ear-scale-incr": .6, "mouth/mouth-lowerlip-volume-incr": .5, "chin/chin-width-incr": .2}))


def pyjamas(c):
    """A striped shirt and jeans become striped pyjamas. The texture lies as an n x n picture, its first row at the bottom."""
    n = int(len(c) ** .5); k = np.arange(len(c)); x, y = k % n / n, k // n / n; light = c.max(1); base, white, navy = np.array([.42, .60, .80]), np.array([.93, .94, .95]), np.array([.10, .16, .36])
    red = np.clip((c[:, 0] - c[:, 1]) * 4, 0, 1)[:, None]; grey = (np.clip((light - .32) * 4, 0, 1) * (c[:, 0] - c[:, 1] < .12))[:, None]; shirt = base * (1 - red) + white * red; shirt = shirt * (1 - grey) + white * grey
    jeans = (y > .405) & (x < .83) & (c[:, 2] > c[:, 0] + .02) | ((y > .405) & (x > .06) & (x < .83) & (light > .5)); u = (x * 1024 / 19.6) % 1; stripe = np.clip(1 - np.abs(u - .5) * 5.2, 0, 1)[:, None] ** .5; shade = .9 + .2 * (light - .45)[:, None]
    return np.where(jeans[:, None], (base * (1 - stripe) + white * stripe) * np.clip(shade, .82, 1.05), shirt)


def make(who):
    L, H, T, F = P.mpfb(); c = WHO[who]; data = L.get_user_data(); own = L.get_mpfb_data("targets"); find = lambda kind, name: glob.glob(f"{data}/{kind}/{name}/*.mhclo")[0]
    body = H.create_human(macro_detail_dict={**T.get_default_macro_info_dict(), **c["macro"], "race": c["race"]}, scale=.1); body.name = who
    for k, w in c["shape"].items(): f = f"{own}/{k}.target.gz"; T.load_target(body, f, weight=w) if os.path.exists(f) else print("no such shape:", k)
    rig = H.add_builtin_rig(body, "default_no_toes"); rig.name = who + "_rig"; made = {}
    for kind, name in (("eyes", "high-poly"), ("teeth", "teeth_base"), ("tongue", "tongue01"), ("eyelashes", c["lid"]), ("eyebrows", c["brows"]), ("hair", c["hair"])): made[kind] = H.add_mhclo_asset(find(kind, name), body, asset_type=kind.capitalize(), subdiv_levels=0 if kind != "eyes" else 1, material_type="PROCEDURAL_EYES" if kind == "eyes" else "MAKESKIN")
    for k in c["wear"]: made[k] = H.add_mhclo_asset(find("clothes", k), body, asset_type="Clothes", subdiv_levels=1)
    H.set_character_skin(glob.glob(f"{data}/skins/{c['skin']}/*.mhmat")[0], body, skin_type="ENHANCED_SSS"); F.load_targets(body, load_microsoft_visemes=False, load_meta_visemes=True, load_arkit_faceunits=True); F.interpolate_targets(body)
    for k in ("hair", "eyebrows"): P.tint(made[k], c["tint"])
    P.recolour(made[c["wear"][0]], pyjamas)
    for sl in made[c["wear"][0]].material_slots:
        for n in sl.material.node_tree.nodes:
            if n.type == "NORMAL_MAP": n.inputs["Strength"].default_value = .45
            if n.name == "aoMix": n.inputs[0].default_value = 0             # no painted shadows at the waist and the cuffs: the light makes its own
    bpy.context.view_layer.update(); return body, rig, made


if __name__ == "__main__":
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    who, out = sys.argv[1:3]; body, rig, made = make(who); print("made", {k: o.name for k, o in made.items()}, "height %.2f" % max((body.matrix_world @ v.co).z for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices))
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
    if len(sys.argv) > 3: h = rig.matrix_world @ rig.data.bones["head"].head_local; P.studio((h.x, h.y, h.z - .45), 2.6, os.path.abspath(sys.argv[3]), size=(540, 720), samples=12, lens=55)
