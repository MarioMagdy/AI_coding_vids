"""The restaurant: floor, green walls, wood panels, a kitchen door, tables laid for people who never come. build(folder with the Poly Haven files)"""
import math, os, random
import bpy
from mathutils import Vector as V
from people import mat, smooth

T = V((3.0, 0, .74)); R = .48                                              # Margaret's table


def surface(name, folder, tile, size, tint=None, gain=1, rough=None, bump=1.0):
    """A photographed surface, repeated every `size` metres, whatever the shape of the thing."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; co = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size,) * 3; t.links.new(co.outputs["Object"], mp.inputs[0])
    def img(k, col): n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{folder}/{tile}_{k}.jpg", check_existing=True); n.projection = "BOX"; n.projection_blend = .1; n.image.colorspace_settings.name = "sRGB" if col else "Non-Color"; t.links.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    c = img("col", True)
    if tint: bw = t.nodes.new("ShaderNodeRGBToBW"); t.links.new(c, bw.inputs[0]); v = t.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[0].default_value = tuple(x * gain for x in tint); t.links.new(bw.outputs[0], v.inputs["Scale"]); c = v.outputs[0]
    elif gain != 1: v = t.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs["Scale"].default_value = gain; t.links.new(c, v.inputs[0]); c = v.outputs[0]
    t.links.new(c, b.inputs["Base Color"])
    if rough is None: t.links.new(img("rough", False), b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough
    n = t.nodes.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = bump; t.links.new(img("nor", False), n.inputs["Color"]); t.links.new(n.outputs[0], b.inputs["Normal"]); return m


def box(size, at, m, bevel=.006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel: q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = bevel, 3
    return o
def tube(r, h, at, m, r2=None, n=40, bevel=0):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, vertices=n, location=at); o = bpy.context.object; o.data.materials.append(m); [setattr(p, "use_smooth", len(p.vertices) == 4) for p in o.data.polygons]
    if bevel: q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = bevel, 3
    return o
def ball(r, at, m, sc=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=28, ring_count=16, location=at); o = bpy.context.object; o.scale = sc; return smooth(o, m)
def lathe(pts, at, m, n=40):
    """A shape turned on a wheel: plates, glasses, jars. pts: (radius, height)."""
    vs = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in pts for k in range(n)]; fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pts) - 1) for k in range(n)]; me = bpy.data.meshes.new("lathe"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("lathe", me); bpy.context.scene.collection.objects.link(o); o.location = at; smooth(o, m); q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = 1; return o
def model(folder, name, at, turn=0, tall=None, tip=None):
    """A piece of furniture, optionally scaled to a height in metres."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{folder}/{name}/{name}.gltf"); new = [o for o in bpy.data.objects if o not in old]; root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); bpy.context.view_layer.update(); P = [o.matrix_world @ V(c) for o in new if o.type == "MESH" for c in o.bound_box]; z = max(p.z for p in P) - min(p.z for p in P)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = at; root.rotation_euler = tip or (0, 0, math.radians(turn)); k = tall / z if tall else 1; root.scale = (k,) * 3; return root


def cloth(at, r, drop, m, folds=11, seed=1):
    """A round tablecloth that hangs in folds."""
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(4)]; N, vs, fs = 220, [(0, 0, 0)], []; rings = [(r * u, 0, 0) for u in (.35, .7, .95)] + [(r, -.004, 0)] + [(r + .012, -.02, .15)] + [(r + .02 + .05 * u, -.02 - drop * u, u) for u in (.2, .4, .6, .8, 1)]
    for rr, z, w in rings:
        for k in range(N): a = 2 * math.pi * k / N; f = .55 * math.sin(folds * a + ph[0]) + .3 * math.sin((folds + 4) * a + ph[1]) + .25 * math.sin(5 * a + ph[2]); q = rr + .045 * w * f; vs.append((q * math.cos(a), q * math.sin(a), z - .012 * w * math.sin(3 * a + ph[3])))
    fs += [(0, 1 + k, 1 + (k + 1) % N) for k in range(N)] + [(1 + i * N + k, 1 + (i + 1) * N + k, 1 + (i + 1) * N + (k + 1) % N, 1 + i * N + (k + 1) % N) for i in range(len(rings) - 1) for k in range(N)]
    me = bpy.data.meshes.new("cloth"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("cloth", me); bpy.context.scene.collection.objects.link(o); o.location = at; smooth(o, m); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .003; q.offset = -1; return o


def table(F, M, at, r=.48, chairs=((0, 1),), seed=1, laid=True, night=False):
    x, y = at; tube(r - .01, .02, (x, y, .722), M["wood"]); tube(.035, .7, (x, y, .36), M["wood"]); tube(.24, .03, (x, y, .02), M["wood"], .16); c = cloth((x, y, .738), r, .2, M["linen"], seed=seed); out = [c]
    for k, (dx, dy) in enumerate(chairs):
        d = V((dx, dy, 0)).normalized(); turn = math.degrees(math.atan2(d.x, -d.y))
        if night and laid: q = model(F, "dining_chair_02", (x + d.x * .12, y + d.y * .12, .74 + .50), turn, tip=(math.pi, 0, math.radians(turn)))
        else: q = model(F, "dining_chair_02", (x + d.x * (r + .22), y + d.y * (r + .22), 0), turn)
    if laid and not night: lathe(PLATE, (x, y - .22, .742), M["china"]); candle(M, (x, y, .742))
    return out


PLATE = [(0, .006), (.07, .006), (.085, .010), (.125, .020), (.128, .017), (.09, .004), (.06, 0), (0, 0)]
GLASS = [(0, .002), (.032, .002), (.034, .004), (.006, .012), (.004, .03), (.004, .075), (.012, .085), (.034, .11), (.040, .14), (.034, .185), (.0325, .185), (.038, .14), (.032, .112), (.01, .089), (0, .088)]
JAR = [(0, .004), (.052, .004), (.056, .012), (.056, .105), (.047, .12), (.049, .135), (.046, .135), (.044, .12), (.053, .103), (.053, .014), (.05, .008), (0, .008)]
def candle(M, at, tall=.12): x, y, z = at; tube(.032, .012, (x, y, z + .006), M["brass"], .028); tube(.011, tall, (x, y, z + .01 + tall / 2), M["wax"]); o = ball(.007, (x, y, z + .028 + tall), M["burning"] if tall != .12 else M["flame"], (1, 1, 2.3)); l = bpy.data.lights.new("candle", "POINT"); l.energy, l.color, l.shadow_soft_size = 1.3, (1, .55, .22), .02; q = bpy.data.objects.new("candle", l); q.location = (x, y, z + .05 + tall); bpy.context.scene.collection.objects.link(q); return o


def glassy(name, c=(1, 1, 1), rough=0):
    """Glass that lets light straight through, so there is no noise under it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Transmission Weight"].default_value = 1; b.inputs["Roughness"].default_value = rough; b.inputs["IOR"].default_value = 1.3; lp = t.nodes.new("ShaderNodeLightPath"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); mx = t.nodes.new("ShaderNodeMixShader"); t.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes["Material Output"].inputs["Surface"]); return m


def sign(text, at, turn, size, m, font=None):
    c = bpy.data.curves.new("t", "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude = text, size, "CENTER", "CENTER", .003
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new("sign", c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); o.location = at; o.rotation_euler = (math.pi / 2, 0, math.radians(turn)); return o


def build(F, night=False):
    M = dict(floor=surface("floor", F, "herringbone_parquet", 1.6, gain=.75, bump=.6), wall=surface("wall", F, "painted_plaster_wall", 2.0, (.06, .20, .155), 1.35, .75, .5), panel=surface("panel", F, "dark_wood", 1.1, gain=1.1, rough=.42, bump=.5), wood=surface("wood", F, "wood_table_001", .9, gain=.8, rough=.4), linen=surface("linen", F, "rough_linen", .35, (.90, .87, .81), 1.55, .85, .35),
        china=mat("china", (.93, .92, .89), .12, coat=.6), brass=mat("brass", (.83, .55, .22), .25, 1), wax=mat("wax", (.93, .87, .72), .5), flame=mat("flame", (1, .55, .16), 1, emit=0 if night else 40), burning=mat("burning", (1, .55, .16), 1, emit=40), glass=glassy("glass"), wine=mat("wine", (.20, .005, .02), .05, coat=1), black=mat("black", (.02, .02, .022), .45), steel=mat("steel", (.72, .72, .74), .22, 1), gold=mat("gold", (1.0, .66, .16), .2, 1), white=mat("whitepaint", (.80, .78, .72), .5), ceiling=mat("ceiling", (.55, .50, .42), .9))
    box((9, 7, .1), (1.6, -.2, -.05), M["floor"], 0); X0, X1, Y1, H = -1.75, 5.2, 2.3, 3.0
    box((X1 - X0, .1, H), ((X0 + X1) / 2, Y1 + .05, H / 2), M["wall"], 0); box((.1, 5.4, H), (X0 - .05, -.2, H / 2), M["wall"], 0); box((.1, 5.4, H), (X1 + .05, -.2, H / 2), M["wall"], 0); box((9, 7, .1), (1.6, -.2, H + .05), M["ceiling"], 0)
    for a, b, y in ((X0, X1, Y1),):                                         # wood panels along the back wall
        box((b - a, .03, .95), ((a + b) / 2, y - .015, .475), M["panel"], .004); box((b - a, .07, .05), ((a + b) / 2, y - .035, .97), M["panel"], .01); box((b - a, .05, .14), ((a + b) / 2, y - .025, .07), M["panel"], .01); [box((.62, .02, .56), (a + .45 + k * .78, y - .04, .52), M["panel"], .012) for k in range(int((b - a) / .78))]
    for y in (-2.0, -1.4, 1.35, 1.95): box((.02, .5, .56), (X0 + .04, y, .52), M["panel"], .012)
    for a, b in ((-2.9, -.62), (.62, 2.3)): box((.03, b - a, .95), (X0 + .015, (a + b) / 2, .475), M["panel"], .004); box((.07, b - a, .05), (X0 + .035, (a + b) / 2, .97), M["panel"], .01)
    lit = mat("kitchen", (1, .78, .48), 1, emit=0 if night else 5)                                     # the kitchen door: two swinging halves with round windows
    for sd in (1, -1): box((.05, .52, 2.02), (X0 + .03, sd * .27, 1.03), M["white"], .01); o = tube(.13, .02, (X0 + .06, sd * .27, 1.55), lit); o.rotation_euler = (0, math.pi / 2, 0); bpy.ops.mesh.primitive_torus_add(major_radius=.135, minor_radius=.014, location=(X0 + .065, sd * .27, 1.55), rotation=(0, math.pi / 2, 0)); smooth(bpy.context.object, M["brass"]); box((.012, .14, .26), (X0 + .062, sd * .11, 1.05), M["brass"], .004)
    box((.09, .09, 2.12), (X0 + .04, .59, 1.06), M["panel"]); box((.09, .09, 2.12), (X0 + .04, -.59, 1.06), M["panel"]); box((.09, 1.27, .10), (X0 + .04, 0, 2.15), M["panel"]); sign("KITCHEN", (X0 + .03, 0, 2.37), 90, .17, M["brass"])
    for n, at, turn, tall in (("fancy_picture_frame_01", (.1, Y1 - .02, 1.42), 0, .62), ("fancy_picture_frame_02", (1.35, Y1 - .02, 1.38), 0, .74), ("hanging_picture_frame_01", (4.35, Y1 - .02, 1.45), 0, .6), ("fancy_picture_frame_02", (X0 + .02, 1.45, 1.36), 90, .62), ("fancy_picture_frame_01", (X0 + .02, -1.45, 1.40), 90, .58)): model(F, n, at, turn, tall)
    model(F, "vintage_grandfather_clock_01", (2.55, Y1 - .24, 0), 0, 2.05); model(F, "potted_plant_04", (-1.3, 1.9, 0), 20, 1.15); model(F, "potted_plant_02", (4.75, 1.85, 0), 0, 1.0); model(F, "vintage_cabinet_01", (-.35, Y1 - .28, 0), 0, 1.1)
    for x, y, ch, sd in ((.95, 1.35, ((1, 0), (-1, 0)), 3), (4.1, 1.45, ((1, .2), (-1, .1)), 5), (-.75, -1.65, ((.4, -1), (1, .3)), 7), (1.0, -2.1, ((1, 0), (-1, 0)), 8)): table(F, M, (x, y), chairs=ch, seed=sd, night=night)
    # Margaret's table
    table(F, M, (T.x, T.y), R, chairs=(), seed=2, laid=False); model(F, "dining_chair_02", (3.86, 0, 0), -90); z = .742; S = dict(plate=lathe(PLATE, (3.24, .0, z), M["china"]), glass=lathe(GLASS, (3.12, .27, z), M["glass"]), wine=tube(.030, .045, (3.12, .27, z + .125), M["wine"], .036), jar=lathe(JAR, (2.97, -.30, z), M["glass"]), flame=candle(M, (2.93, .25, z), .035 if night else .12))
    return M, S


def lamps(night=False):
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.10, .13, .22, 1) if night else (.95, .72, .5, 1); bg.inputs[1].default_value = .10 if night else .16
    def lamp(kind, at, to, watt, col, size=.5, sy=None):
        l = bpy.data.lights.new("lamp", kind); l.energy, l.color = watt, col; o = bpy.data.objects.new("lamp", l); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler()
        if kind == "AREA": l.size = size; (sy and (setattr(l, "shape", "RECTANGLE"), setattr(l, "size_y", sy)))
        else: l.shadow_soft_size = size
        return o
    if night: lamp("AREA", (4.6, -2.4, 2.7), (2.9, 0, .8), 26, (.45, .62, 1), .5); lamp("AREA", (1.0, 1.9, 2.6), (2.7, 0, .8), 16, (.40, .58, 1), .7); lamp("AREA", (-.5, -1.8, 2.8), (0, 0, 0), 14, (.40, .55, 1), .6); return
    lamp("AREA", (3.0, 0, 1.98), (3.0, 0, 0), 26, (1, .74, .45), .34); lamp("AREA", (3.7, -2.2, 2.3), (2.7, 0, .8), 46, (1, .86, .70), 1.5); lamp("AREA", (1.6, 1.9, 2.7), (2.6, 0, .9), 34, (1, .70, .42), .8); lamp("AREA", (.2, -.2, 2.9), (.2, 0, 0), 42, (1, .78, .52), 1.2); lamp("AREA", (4.7, 1.0, 2.2), (3.6, 0, 1.0), 14, (.65, .78, 1), .8)
    for x in (.72, 1.98, 3.62): lamp("POINT", (x, 2.14, 1.82), (0, 0, 0), 6, (1, .62, .30), .05)
    for y in (1.0, -1.0): lamp("POINT", (-1.6, y, 1.85), (0, 0, 0), 6, (1, .62, .30), .05)


def pendant(M, night=False):
    shade = lathe([(.03, .16), (.05, .15), (.10, .10), (.19, .0), (.185, 0), (.095, .095), (.045, .145), (.03, .15)], (3.0, 0, 1.98), M["black"]); tube(.004, .9, (3.0, 0, 2.58), M["black"]); return shade, ball(.035, (3.0, 0, 2.03), mat("bulb", (.6, .6, .58) if night else (1, .72, .4), .3, emit=0 if night else 30))
