"""An 8 second test of the Roblox look: Hamada, koshary, and the road.   python look_test.py <work folder> <shot> [scale %] [samples] [frames, e.g. 1,20]

Everything moves by formula: act(t) says where things are at a moment, and is written to the timeline frame by frame.
"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import cairo
from avatar import Avatar, Look

W, SHOT, PCT, SMP = sys.argv[1], sys.argv[2], int((sys.argv + [50] * 9)[3]) if len(sys.argv) > 3 else 50, int(sys.argv[4]) if len(sys.argv) > 4 else 12
FPS = 24; T = W + "/tex"; FBX = W + "/rig/BlockyCharacter.fbx"
clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ease = lambda u: (lambda u: u * u * (3 - 2 * u))(clamp(u)); lerp = lambda a, b, u: a + (b - a) * u; mix = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b)); S = math.sin
def back(u): u = clamp(u) - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2     # shoots past and settles, as cartoon arms should
MOODS = [("happy", (0, 0)), ("sly", (.75, .1)), ("happy", (.8, -.1)), ("shock", (0, 0)), ("worry", (.5, .2)), ("shock", (.7, 0)), ("flat", (0, 0))]

bpy.ops.wm.open_mainfile(filepath=W + "/street.blend"); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; sc = bpy.context.scene; sc.render.fps = FPS
h = Avatar(FBX, tmp=W + "/tmp", moods=MOODS, look=Look(skin="#3fd8c4")); cars = []
def car(kind, x, y, v, turn=0): cars.append((cairo.car(kind, x, y, turn), x, y, v))
def fill(pos, at, watt=260, size=2.2):                                    # every character gets a soft light of his own, or faces go dark
    from mathutils import Vector; l = bpy.data.lights.new("fill", "AREA"); l.energy, l.size, l.color = watt, size, (1, .95, .88); o = bpy.data.objects.new("fill", l); sc.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat("Z", "Y").to_euler(); o.rotation_euler = (-(Vector(at) - Vector(pos))).to_track_quat("Z", "Y").to_euler()

ARM0 = dict(LeftUpperArm=(4, 7, 0), LeftLowerArm=(14, 0, 0), RightUpperArm=(4, 7, 0), RightLowerArm=(14, 0, 0))
cam = None; f = 4.5; sun = (48, 240)
if SHOT == "wave":                                                        # "This is Hamada."
    DUR = 1.42; [car(*c) for c in (("1_0", 1.5, -6.5, 5), ("2_0", 4.0, 7.0, -4), ("0_1", 6.6, -8, 9), ("3_0", 9.2, 1, 6), ("0_2", 4.0, 14, -4))]; view = lambda t: (mix((-5.3, -.9, 1.1), (-4.7, -.7, 1.15), t / DUR), (1.5, .3, 1.5), 45); focus = (-.9, 0, 1.4); fill((-4.2, -2.4, 3.0), (-.75, 0, 1.2))
    def act(t):
        u = back((t - .12) / .4); w = S(t * 13) * 16 * clamp((t - .4) * 5); b = S(t * 6.5)
        h.place(-.75, 0, turn=-90, z=.05 * abs(S(t * 6.5)) * (t > .1)); h.pose(**{**ARM0, "LeftUpperArm": (0, 7 + 108 * u, 0), "LeftLowerArm": (0, 26 * u + w, 0)}, Head=(2 * b, 7 * b, 6), UpperTorso=(0, 3 * b, 3)); return MOODS[0]
elif SHOT == "want":                                                      # "Hamada wants..."
    DUR = .92; [car(*c) for c in (("0_0", 1.5, -4, 7), ("1_0", 4.0, 7, -5), ("0_1", 6.6, 3, 9))]; view = lambda t: (mix((-2.75, -1.0, 1.62), (-2.45, -.85, 1.62), t / DUR), (-.7, .02, 1.5), 34); focus = (-.95, 0, 1.6); f = 2.8; fill((-3.4, -2.2, 2.8), (-.75, 0, 1.5), 170)
    def act(t): u = ease((t - .1) / .3); h.place(-.75, 0, turn=-90); h.pose(**ARM0, Head=(-4 * u, -6 * u, 34 * u), UpperTorso=(0, 0, 10 * u)); return MOODS[0] if t < .14 else MOODS[1]
elif SHOT == "koshary":                                                   # "...koshary."
    DUR = 1.25; view = lambda t: (mix((12.0, -1.0, 1.8), (13.7, -.6, 1.68), ease(t / DUR)), (16.2, .1, 1.5), 37); focus = (15.8, 0, 1.4); fill((12.6, -2.6, 3.4), (16, 0, 1.3), 240)
    man = Avatar(FBX, tmp=W + "/tmp", moods=[("happy", (-.3, .1))], look=Look(skin="#b9764a", shirt="#f7f5ef", shorts="#f7f5ef", dots="#f7f5ef", hair=None)); man.place(16.72, .1, turn=-80, z=.16)
    bpy.ops.mesh.primitive_cylinder_add(radius=.52, depth=.75, location=(0, 0, 3.45), vertices=40); hat = bpy.context.object; bpy.ops.mesh.primitive_uv_sphere_add(radius=.62, location=(0, 0, 3.85)); puff = bpy.context.object; puff.scale = (1, 1, .5); white = bpy.data.materials.new("white"); white.use_nodes = True; white.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.9, .9, .88, 1)
    for o in (hat, puff): o.data.materials.append(white); m0 = o.matrix_basis.copy(); man.stick(o, "Head", m0); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    def act(t): h.place(-30, 0); b = S(t * 7); man.pose(LeftUpperArm=(52 + 8 * b, 4, 0), LeftLowerArm=(30, 0, 0), RightUpperArm=(46 - 8 * b, 4, 0), RightLowerArm=(34, 0, 0), Head=(4 * b, 3 * b, -6)); return MOODS[0]
elif SHOT == "road":                                                      # "And there is one... small..."
    DUR = 1.95; [car(*c) for c in (("1_0", 1.5, -9, 9), ("0_1", 1.5, -20, 9), ("2_0", 4.0, 9, -8), ("0_0", 4.0, 21, -8), ("3_0", 6.6, -2, 6), ("0_2", 6.6, -13, 9), ("1_0", 9.2, 7, -10), ("0_1", 9.2, 17, -10), ("4_0", 11.7, -4, 8), ("0_2", 11.7, -14, 9))]
    view = lambda t: (mix((-3.4, -1.1, 1.9), (-4.3, -1.5, 3.1), ease(t / DUR)), (7.0, .5, .7), 52); focus = (3, 0, 1); f = 8; fill((-3.2, -2.4, 3.2), (-.5, 0, 1.2), 200)
    def act(t): u = ease((t - .15) / .5); h.place(-.55, 0, turn=90); h.pose(**{**ARM0, "RightUpperArm": (0, 9 + 12 * u, 0), "LeftUpperArm": (0, 9 + 12 * u, 0)}, Head=(0, 0, 38 * S(t * 3.4)), UpperTorso=(0, 0, 9 * S(t * 3.4))); return MOODS[0]
elif SHOT == "bus":                                                       # "...problem." One step, and a bus where his nose was
    DUR = 2.7; HIT = .62; [car(*c) for c in (("0_1", 4.0, 5, -7), ("1_0", 6.6, -7, 8))]; bus = [(cairo.car("4_0", 1.75, 0, 0), 1.75, -17 * HIT - 4.6, 17)]; cars += bus; view = lambda t: (mix((-1.75, 4.1, 1.3), (-1.55, 3.7, 1.32), t / DUR), (.02, -.4, 1.28), 46); focus = (-.3, .1, 1.4); fill((-2.0, 3.2, 3.0), (-.4, 0, 1.3), 300)
    def act(t):
        s = ease(t / .42); k = clamp((t - HIT + .08) / .16); j = back(k); sh = S(t * 60) * .012 * clamp(1 - (t - HIT) / .5) * (t > HIT)
        h.place(-.75 + .42 * s - .36 * j + sh, 0, turn=128, z=.10 * S(math.pi * clamp((t - HIT + .05) / .28))); w = s * (1 - k); d = 1 - ease((t - 1.15) / .4); c = ease((t - 1.5) / .45)                       # the bus is gone. He lowers his arms, turns his head, and looks at us
        h.pose(LeftUpperLeg=(34 * S(math.pi * clamp(t / .42)) * (1 - k), 0, 0), LeftLowerLeg=(-40 * S(math.pi * clamp(t / .42)) * (1 - k), 0, 0), RightUpperLeg=(-14 * w, 0, 0), LeftUpperArm=(-20 * w - 26 * j * d, 7 + 34 * j * d, 0), RightUpperArm=(24 * w - 26 * j * d, 7 + 34 * j * d, 0), LeftLowerArm=(14, 0, 0), RightLowerArm=(14, 0, 0), Head=(4 - 14 * j * d, 0, 12 * (1 - j) + 52 * c), UpperTorso=(4 * w - 12 * j * d, 0, 10 * c)); return MOODS[2] if t < HIT - .04 else MOODS[3] if t < 1.62 else MOODS[6]
else: raise SystemExit("no such shot")

p0, a0, fov = view(0); cam = cairo.camera(p0, a0, fov, focus, f); cairo.light(T, sun=sun, strength=7.5, sky=1.9, turn=60); cairo.settings(samples=SMP, scale=PCT, look="AgX - Medium High Contrast", exposure=.55)
from mathutils import Vector
N = round(DUR * FPS); sc.frame_start, sc.frame_end = 1, N; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4
for i in range(0, N + 2):
    t = (i - 1) / FPS; m = act(t); fr = i
    for b in (man.rig.pose.bones if SHOT == "koshary" else []): b.keyframe_insert("rotation_quaternion", frame=fr)
    for o in [h.root]: o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr)
    for b in h.rig.pose.bones: b.keyframe_insert("rotation_quaternion", frame=fr)
    for o, x, y, v in cars: o.location = (x, y + v * t, 0); o.keyframe_insert("location", frame=fr); o.rotation_euler[2] = math.pi if v < 0 else 0
    p, a, fov = view(t); cam.location = p; cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_euler", frame=fr); bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"; h.show(m, fr); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
frames = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(1, N + 1); os.makedirs(f"{W}/fr/{SHOT}", exist_ok=True); t0 = time.time()
for fr in frames:
    sc.render.filepath = f"{W}/fr/{SHOT}/{fr:03d}.png"
    if len(sys.argv) <= 5 and os.path.exists(sc.render.filepath): continue                       # carry on where it stopped
    sc.frame_set(fr); bpy.ops.render.render(write_still=True)
print(f"DONE {SHOT}: {N} frames, {(time.time() - t0) / len(list(frames)):.1f} s each")
