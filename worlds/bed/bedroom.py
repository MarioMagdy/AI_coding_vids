"""Dennis's bedroom and the hall behind its door, and one picture of a recorded moment:

python bedroom.py <work folder> <run in take.json> <second> <room|hall|floor> <out.png> [width height samples]

The work folder holds dennis.blend (cast.py), take.json (take.py), ph/ (textures) and furn/ (furniture.py from worlds/waiter).
"""
import json, math, os, random, sys
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + "/../waiter"]
import people as P, restaurant as R
from people import mat, smooth
from puppet import Puppet
BED, TOP, DOOR, WIDE = 1.05, .50, 3.6, .58                                  # as in sim.py, and half the width of the bed
GAP, TALL, Y0, Y1, X0, X1, H = .47, 2.06, -1.75, 2.15, -1.9, 6.4, 2.75     # the doorway (half its width) and the walls


def rumple(u, v, seed=0): return sum(a * math.sin(fu * u + fv * v + ph + seed) for a, fu, fv, ph in ((.5, 5.1, 2.3, .3), (.35, -3.7, 7.9, 1.1), (.25, 11.3, 5.2, 2.0), (.2, 8.1, -13.7, .7), (.12, 23, 9, 1.9)))


def duvet(x0, x1, m, over=.34, seed=3):
    """A blanket pushed to one end of the bed. It hangs down on both sides and lies in soft folds."""
    NU, NV = 90, 130; vs, w = [], WIDE + over
    for i in range(NU):
        for j in range(NV):
            u, v = i / (NU - 1), j / (NV - 1) * 2 - 1; y = v * w; x = x0 + (x1 - x0) * u + .05 * rumple(v * 1.3, u, 5); d = max(0, abs(y) - WIDE + .02); top = TOP + .06 + .030 * rumple(u * 1.7, v * 1.6, seed) + .010 * rumple(v * 4.1, u * 3.7, 2) + .006 * abs(math.sin(19 * u + 6 * math.sin(3 * v))) + .05 * math.exp(-((u - 1) / .1) ** 2) * (1 + .5 * math.sin(9 * v))
            if d > 0: y, z = math.copysign(WIDE + .035 + .012 * math.sin(26 * u + 3 * v) * min(1, d * 6), y), top - d + .02 * math.sin(7 * u + seed) * d / over
            else: z = top - .05 * max(0, (abs(y) - WIDE + .08) / .08) ** 2
            vs.append((x, y, z))
    fs = [(i * NV + j, i * NV + j + 1, (i + 1) * NV + j + 1, (i + 1) * NV + j) for i in range(NU - 1) for j in range(NV - 1)]; me = bpy.data.meshes.new("duvet"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("duvet", me); bpy.context.scene.collection.objects.link(o); smooth(o, m); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .035; q.offset = 1; s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; return o


def pillow(at, m, size=(.24, .36, .085), turn=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=at); o = bpy.context.object
    for v in o.data.vertices: x, y, z = v.co; r = max(abs(x), abs(y), 1e-6) / max(1e-6, math.hypot(x, y)); k = 1 / (r ** .75) if r else 1; v.co = (x * k, y * k, z * (1 + .12 * rumple(x, y)))
    o.scale = size; o.rotation_euler = (0, math.radians(-8), math.radians(turn)); return smooth(o, m)


def cloth_mat(name, F, c, bump=.5): return R.surface(name, F, "rough_linen", .35, c, 1.5, .95, bump)


def bed(F, M, x):
    """The bed, x is its middle. Everything hangs on one empty, so it can be moved."""
    old = set(bpy.data.objects); B, W = BED, WIDE; wood, sheet = M["bedwood"], M["sheet"]
    q = R.box((2 * B, 2 * W, .22), (0, 0, TOP - .11), sheet, .055); q.modifiers["b"].segments = 6; [setattr(p, "use_smooth", True) for p in q.data.polygons]
    R.box((2 * B + .06, 2 * W + .06, .10), (0, 0, .235), wood, .012); R.box((.05, 2 * W + .10, .80), (-B - .045, 0, .58), wood, .02); R.box((.07, 2 * W + .16, .05), (-B - .045, 0, 1.0), wood, .015)
    for sx in (-1, 1):
        for sy in (-1, 1): R.tube(.018, .10, (sx * (B - .1), sy * (W - .07), .15), M["steel"]); w = R.tube(.05, .032, (sx * (B - .1), sy * (W - .07) + .02, .05), M["rubber"], bevel=.008); w.rotation_euler = (math.pi / 2, 0, 0); h = R.tube(.02, .04, (sx * (B - .1), sy * (W - .07) + .02, .05), M["steel"]); h.rotation_euler = (math.pi / 2, 0, 0)
    pillow((-B + .27, .05, TOP + .07), M["pillow"], turn=8); duvet(-B + .12, B - .75, M["duvet"]); root = bpy.data.objects.new("bed", None); bpy.context.scene.collection.objects.link(root)
    for o in set(bpy.data.objects) - old - {root}:
        if o.parent is None: o.parent = root
    root.location.x = x; return root


def build(F, furn, bed_x, open_door=True, clock="8:52"):
    M = dict(floor=R.surface("floor", F, "wood_floor", 1.7, gain=.95, bump=.6), wall=R.surface("wall", F, "painted_plaster_wall", 2.0, (.50, .60, .58), 1.35, .8, .35), hall=R.surface("hall", F, "painted_plaster_wall", 2.0, (.80, .58, .36), 1.3, .8, .35), white=mat("white", (.80, .78, .73), .42), sheet=cloth_mat("sheet", F, (.86, .85, .83)), pillow=cloth_mat("pillow", F, (.90, .89, .86)), duvet=cloth_mat("duvet", F, (.62, .15, .05), .9),
        bedwood=R.surface("bedwood", F, "wood_table_001", .9, gain=1.0, rough=.42), steel=mat("steel", (.6, .6, .62), .3, 1), rubber=mat("rubber", (.03, .03, .035), .55), ceiling=mat("ceiling", (.82, .80, .76), .9), rug=R.surface("rug", F, "rough_linen", .5, (.20, .27, .36), 1.6, .95, 1.2), glow=mat("sky", (.75, .87, 1), 1, emit=6), brass=mat("brass", (.83, .55, .22), .25, 1), paper=mat("paper", (.95, .87, .45), .8), black=mat("black", (.02, .02, .025), .4))
    box = R.box; box((X1 - X0, Y1 - Y0 + 2, .1), ((X0 + X1) / 2, .2, -.05), M["floor"], 0); box((X1 - X0, Y1 - Y0 + 2, .1), ((X0 + X1) / 2, .2, H + .05), M["ceiling"], 0)
    # the bedroom: a window in the long wall, and the wall with the door
    wx0, wx1, wz0, wz1 = .2, 1.6, .95, 2.15; w = M["wall"]; mid = DOOR + .06
    box((wx0 - X0, .1, H), ((X0 + wx0) / 2, Y1 + .05, H / 2), w, 0); box((mid - wx1, .1, H), ((mid + wx1) / 2, Y1 + .05, H / 2), w, 0); box((wx1 - wx0, .1, wz0), ((wx0 + wx1) / 2, Y1 + .05, wz0 / 2), w, 0); box((wx1 - wx0, .1, H - wz1), ((wx0 + wx1) / 2, Y1 + .05, (H + wz1) / 2), w, 0); box((.1, Y1 - Y0, H), (X0 - .05, (Y0 + Y1) / 2, H / 2), w, 0); box((mid - X0, .1, H), ((X0 + mid) / 2, Y0 - .05, H / 2), w, 0)
    for z in (wz0, (wz0 + wz1) / 2 + .1, wz1): box((wx1 - wx0 + .1, .08, .05), ((wx0 + wx1) / 2, Y1 + .02, z), M["white"], .008)
    for x in (wx0, (wx0 + wx1) / 2, wx1): box((.05, .08, wz1 - wz0), (x, Y1 + .02, (wz0 + wz1) / 2), M["white"], .008)
    box((wx1 - wx0 + .24, .2, .035), ((wx0 + wx1) / 2, Y1 - .06, wz0 - .03), M["white"], .01); sky = box((12, .02, 6), (.9, Y1 + 1.6, 1.6), M["glow"], 0); sky.visible_shadow = False
    for side, m, s in ((DOOR + .03, M["wall"], -1), (DOOR + .09, M["hall"], 1)):
        for a, b in ((Y0, -GAP), (GAP, Y1 + 1)): box((.06, b - a, H), (side, (a + b) / 2, H / 2), m, 0)
        box((.06, 2 * GAP, H - TALL), (side, 0, (H + TALL) / 2), m, 0); f = side + s * .035
        for y in (-GAP - .04, GAP + .04): box((.03, .09, TALL + .08), (f, y, TALL / 2 + .04), M["white"], .008)
        box((.034, 2 * GAP + .174, .094), (f, 0, TALL + .045), M["white"], .008)
    for y in (-GAP + .008, GAP - .008): box((.125, .02, TALL), (DOOR + .06, y, TALL / 2), M["white"], .003)
    for a, b in ((Y0, -GAP - .09), (GAP + .09, Y1)): box((.02, b - a, .10), (DOOR - .01, (a + b) / 2, .05), M["white"], .005); box((.02, b - a, .10), (DOOR + .13, (a + b) / 2, .05), M["white"], .005)
    box((mid - X0, .02, .10), ((X0 + mid) / 2, Y1 - .01, .05), M["white"], .005)
    if open_door: d = box((.86, .04, TALL - .02), (DOOR + .16 + .43, GAP + .045, TALL / 2), M["white"], .006); [box((.62, .012, h), (DOOR + .16 + .43, GAP + .02, z), M["white"], .01) for z, h in ((.55, .72), (1.45, .88))]; R.ball(.03, (DOOR + .95, GAP - .02, 1.0), M["brass"])
    # the hall
    box((.1, 5, H), (X1 + .05, .2, H / 2), M["hall"], 0); box((X1 - DOOR, .1, H), ((X1 + DOOR) / 2 + .06, Y1 + .4, H / 2), M["hall"], 0); box((X1 - X0, .02, .1), ((X1 + DOOR) / 2 + 3, Y1 + .34, .05), M["white"], .004)
    old = set(bpy.data.objects); r = R.tube(.95, .012, (1.0, -.55, .006), M["rug"]); r.scale = (1.25, .8, 1); mdl = lambda n, at, turn=0, tall=None: R.model(furn, n, at, turn, tall)
    mdl("painted_wooden_nightstand", (-1.35, 1.25, 0), 0, .55); mdl("alarm_clock_01", (-1.25, 1.12, .55), -25, .17); mdl("painted_wooden_cabinet_02", (2.75, Y1 - .3, 0), 0, 1.15); mdl("potted_plant_02", (3.2, 1.72, 0), 10, .8); mdl("hanging_picture_frame_01", (2.55, Y1 - .02, 1.7), 0, .55)
    return M, bed(F, M, bed_x)


def lamps():
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.75, .82, 1, 1); b.inputs[1].default_value = .22
    def lamp(kind, at, to, watt, col, size=.5):
        l = bpy.data.lights.new("lamp", kind); l.energy, l.color = watt, col; o = bpy.data.objects.new("lamp", l); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler()
        if kind == "AREA": l.size = size
        elif kind == "SUN": l.angle = size
        else: l.shadow_soft_size = size
        return o
    lamp("SUN", (0, 0, 0), (1.15, -1.0, -.47), 22, (1, .74, .46), .015); lamp("AREA", (.9, Y1 - .15, 1.6), (1.6, 0, .5), 55, (.80, .90, 1), 1.2); lamp("AREA", (1.4, -1.0, 2.65), (2.6, 0, .5), 26, (1, .92, .80), 1.4); lamp("AREA", (5.1, -.3, 2.6), (4.2, 0, 0), 45, (1, .80, .55), .9)


class Dennis(Puppet):
    """Puts the recorded body on the MakeHuman skeleton. Turned by a, he leans a radians towards the door."""
    def pose_from(s, r, k, apart=.10, look=None, face=None):
        A = lambda b, y=0: V((r["at"][b][k][0], y, r["at"][b][k][1])); T = lambda b: r["turn"][b][k]; stand = lambda a: Quaternion((0, 1, 0), a) @ Quaternion((0, 0, 1), math.pi / 2); hip = (s.rest["upperleg01.L"].translation + s.rest["upperleg01.R"].translation) / 2; s.start(A("pelvis"), stand(T("pelvis")), hip); bend = T("torso") - T("pelvis"); spine = ["spine05", "spine04", "spine03", "spine02", "spine01"]
        for b in spine: s.turn(b, Quaternion((0, 1, 0), bend / len(spine)))
        fwd = lambda a: V((math.cos(a), 0, -math.sin(a))); top = lambda a: V((math.sin(a), 0, math.cos(a))); h = T("head"); s.face_to("head", fwd(h) + V((0, look or 0, 0)), top(h), share=(("neck01", .3), ("neck02", .3), ("neck03", .3)))
        for q, l, sd in (("L", "_l", 1), ("R", "_r", -1)):                 # he faces the door (+x), so his left is +y
            H0 = s.head_of(f"upperleg01.{q}"); off = V((s.root.translation.x * 0, H0.y, 0)); D = lambda b: A(b) - A("thigh" + l); s.reach(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", H0 + (D("foot" + l)) * s.leg + V((0, sd * apart * .5, 0)), H0 + D("shin" + l) * s.leg + V((0, sd * apart, 0))); a = T("foot" + l); s.face_to(f"foot.{q}", fwd(a) + V((0, sd * .12, 0)), top(a))
            S0 = s.head_of(f"upperarm01.{q}"); E = lambda b: A(b) - A("upper" + l); s.reach(f"upperarm01.{q}", f"lowerarm01.{q}", f"wrist.{q}", S0 + E("hand" + l) * s.arm + V((0, sd * .10, 0)), S0 + E("fore" + l) * s.arm + V((0, sd * .22, 0))); s.curl(q, 24)
        s.face(**(face or dict(eyeBlink=1.0, jawOpen=.42, browInnerUp=.25))); s.show()


def shoot(cam_at, look_at, lens, size, samples, out, focus=None, f=3.2):
    sc = bpy.context.scene; c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); c.data.lens = lens; c.data.sensor_fit = "VERTICAL" if size[1] > size[0] else "AUTO"; c.data.sensor_height = 24 if size[1] <= size[0] else 36; c.location = cam_at; c.rotation_euler = (V(look_at) - V(cam_at)).to_track_quat("-Z", "Y").to_euler(); sc.camera = c
    if focus is not None: c.data.dof.use_dof = True; c.data.dof.focus_distance = (V(focus) - V(cam_at)).length; c.data.dof.aperture_fstop = f
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.resolution_x, sc.render.resolution_y = size; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35; sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)


VIEWS = dict(room=((1.95, -1.15, 1.55), (3.62, .02, .62), 26), hall=((5.85, -.72, 1.62), (3.72, .03, .70), 31), floor=((2.6, -1.25, .16), (1.45, .1, .40), 24))
if __name__ == "__main__":
    W, run, sec, view, out = sys.argv[1:6]; size = tuple(int(a) for a in sys.argv[6:8]) or (540, 960); n = int(sys.argv[8]) if len(sys.argv) > 8 else 12
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    r = json.load(open(f"{W}/take.json"))[run]; k = min(len(r["bed"]) - 1, int(float(sec) * 50)); M, b = build(f"{W}/ph", f"{W}/furn", min(r["bed"][k], DOOR - BED - .03)); lamps()
    with bpy.data.libraries.load(f"{W}/dennis.blend") as (a, c): c.objects = a.objects
    [bpy.context.scene.collection.objects.link(o) for o in c.objects if o and o.name not in bpy.context.scene.objects]; bpy.context.view_layer.update()
    d = Dennis("dennis", 1.0); L = lambda a, b: (d.rest[a].translation - d.rest[b].translation).length; d.leg = (L("upperleg01.L", "lowerleg01.L") + L("lowerleg01.L", "foot.L")) / .84; d.arm = (L("upperarm01.L", "lowerarm01.L") + L("lowerarm01.L", "wrist.L")) / .59; d.pose_from(r, k); print("scale of legs and arms", round(d.leg, 2), round(d.arm, 2), "head at", [round(x, 2) for x in d.head_of("head")]); at, to, lens = VIEWS[view]; shoot(at, to, lens, size, n, out, focus=d.head_of("head") if view == "room" else None)
