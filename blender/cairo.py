"""The Cairo street from episode 1, moved into Blender: real textures, a real sky and soft light. Built once, then kept as a .blend file.

python -c "import cairo; cairo.build('<folder with .glb files>', '<folder with textures>', 'street.blend')"
Textures and sky: polyhaven.com (CC0). Coordinates are the same as in the simulation: x across the road (0 to 13), y along it, metres.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector

WALLS = ["cfae82", "c49a72", "d9c4a0", "b98d68", "cbb692", "c2a58a", "d9c39a", "e6d6b4"]; BRICK = ["a85f42", "c98f72"]; PAVE = ["c9bda3"]; SAND = ["d2bd93"]
lin = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
hexlin = lambda h: tuple(lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
near = lambda c, hs: any(sum(abs(a - b) for a, b in zip(c, hexlin(h))) < .02 for h in hs)


def textured(m, T, name, size, colour=None, amount=1.0, bump=.6, rough=None):
    """Wrap a material in a photographed surface (projected from all sides, so no unwrapping is needed)."""
    t = m.node_tree; b = t.nodes["Principled BSDF"]; co = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size,) * 3; t.links.new(co.outputs["Object"], mp.inputs[0])
    def pic(kind, data):
        x = t.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(f"{T}/{name}_{kind}.jpg", check_existing=True); x.projection = "BOX"; x.projection_blend = .25; t.links.new(mp.outputs[0], x.inputs[0])
        if data: x.image.colorspace_settings.name = "Non-Color"
        return x.outputs[0]
    col = pic("col", False)
    if colour:                                                           # keep our own colour, take only the dirt and the grain from the photo
        g = t.nodes.new("ShaderNodeRGBToBW"); t.links.new(col, g.inputs[0]); im = bpy.data.images[f"{name}_col.jpg"]; px = im.pixels[:4 * 4000 * 40:397 * 4]; mean = max(.02, sum(lin(v) for v in px) / len(px))
        k = t.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = amount / mean; k.inputs[2].default_value = 1 - amount; t.links.new(g.outputs[0], k.inputs[0])
        mx = t.nodes.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; mx.inputs[0].default_value = colour[:3]; t.links.new(k.outputs[0], mx.inputs["Scale"]); col = mx.outputs[0]
    t.links.new(col, b.inputs["Base Color"]); bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02; bw = t.nodes.new("ShaderNodeRGBToBW"); t.links.new(pic("col", False), bw.inputs[0]); t.links.new(bw.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], b.inputs["Normal"])
    if rough is None: t.links.new(pic("rough", True), b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough


def bring(path, name):
    """Import a .glb and melt it into one object per material."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]; groups = {}
    for o in new:
        if o.type == "MESH": m = o.data.materials[0] if o.data.materials else None; groups.setdefault(m.name if m else "-", []).append(o)
    out = []
    for m, L in groups.items():                                          # by hand: joining thousands of objects with the operator takes minutes
        bm = bmesh.new(); uvs = any(o.data.uv_layers for o in L)
        for o in L: me = o.data; me.transform(o.matrix_world); bm.from_mesh(me)
        me = bpy.data.meshes.new(f"{name}_{m}"); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials.get(m)); q = bpy.data.objects.new(f"{name}_{m}", me); bpy.context.scene.collection.objects.link(q); out.append(q)
    for o in new: bpy.data.objects.remove(o)
    return out


def base(m): return tuple(m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3] if m and m.node_tree and "Principled BSDF" in m.node_tree.nodes else (1, 1, 1)


def build(glb, T, out):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); st = bring(glb + "/street.glb", "street"); seen = set()
    for o in st:
        m = o.data.materials[0]
        if not m or m.name in seen: continue
        seen.add(m.name); c = base(m); b = m.node_tree.nodes["Principled BSDF"]; pic = next((l.from_node for l in m.node_tree.links if l.to_socket == b.inputs["Base Color"]), None)
        if pic: 
            if max(v.co.x for v in o.data.vertices) < 13.1 and min(v.co.x for v in o.data.vertices) > -.1 and max(v.co.z for v in o.data.vertices) < .05: textured(m, T, "asphalt_02", 3.2, (.105, .1, .098), .9, .8)
            continue
        if near(c, BRICK): textured(m, T, "red_brick_03", 1.6, c, .8, .9)
        elif near(c, PAVE): textured(m, T, "concrete_pavement", 2.4, tuple(v * 1.05 for v in c), .75, .7)
        elif near(c, SAND): textured(m, T, "concrete_floor_02", 5, c, .6, .5)
        elif near(c, WALLS): textured(m, T, "plastered_wall", 3.4, c, .8, .8)
        elif b.inputs["Alpha"].default_value > .99 and sum(c) > .1 and b.inputs["Emission Strength"].default_value == 0 or b.inputs["Roughness"].default_value > .6: textured(m, T, "plastered_wall_02", 1.4, c, .35, .3, .6)
    for k in ("0_0", "0_1", "0_2", "1_0", "2_0", "3_0", "4_0", "5_0"):      # cars: glossy paint, kept in a hidden collection and copied from there
        C = bpy.data.collections.new("car_" + k)
        for o in bring(f"{glb}/{k}.glb", "car" + k):
            bpy.context.scene.collection.objects.unlink(o); C.objects.link(o); b = o.data.materials[0].node_tree.nodes.get("Principled BSDF") if o.data.materials[0] else None
            if b and b.inputs["Roughness"].default_value > .6 and sum(base(o.data.materials[0])) > .25 and not any(l.to_socket == b.inputs["Base Color"] for l in o.data.materials[0].node_tree.links): b.inputs["Roughness"].default_value = .28; b.inputs["Coat Weight"].default_value = .6
        C.use_fake_user = True
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print(f"{len(st)} street objects, {time.time() - t0:.0f} s")


def car(kind, x, y, turn=0):
    """turn 0 drives towards +y."""
    e = bpy.data.objects.new("car", None); e.instance_type = "COLLECTION"; e.instance_collection = bpy.data.collections["car_" + kind]; bpy.context.scene.collection.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, math.radians(turn)); return e


def light(T, sun=(38, 215), strength=3.6, sky=.9, turn=0):
    sc = bpy.context.scene; w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; n = w.node_tree; e = n.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(T + "/kloofendal_48d_partly_cloudy_puresky.hdr")
    co = n.nodes.new("ShaderNodeTexCoord"); mp = n.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(turn)); n.links.new(co.outputs["Generated"], mp.inputs[0]); n.links.new(mp.outputs[0], e.inputs[0]); cl = n.nodes.new("ShaderNodeMixRGB"); cl.blend_type = "DARKEN"; cl.inputs[0].default_value = 1; cl.inputs[2].default_value = (3, 3, 3, 1); n.links.new(e.outputs[0], cl.inputs[1]); n.links.new(cl.outputs[0], n.nodes["Background"].inputs[0]); n.nodes["Background"].inputs[1].default_value = sky      # its sun is replaced by ours
    l = bpy.data.lights.new("sun", "SUN"); l.energy = strength; l.angle = math.radians(2.2); l.color = (1, .88, .7); o = bpy.data.objects.new("sun", l); sc.collection.objects.link(o); el, az = map(math.radians, sun); d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o


def camera(pos, at, fov=40, focus=None, f=2.2):
    sc = bpy.context.scene; c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = "VERTICAL"; c.angle = math.radians(fov); o.location = pos; o.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); c.clip_end = 500
    if focus: c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus) - Vector(pos)).length; c.dof.aperture_fstop = f
    return o


def settings(w=1080, h=1920, samples=32, scale=100, look="AgX - Punchy", exposure=.35):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 2; s.cycles.transparent_max_bounces = 4; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, scale; s.render.use_persistent_data = True; s.view_settings.view_transform = "AgX"; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.image_settings.file_format = "PNG"
