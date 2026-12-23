"""Roblox's own blocky avatar (R15, from their creator documentation), dressed, given a face, and posed. Runs inside Blender (pip install bpy).

The clothes and faces are painted here with PIL, one picture per side of each body part, the way Roblox's classic clothing works.
"""
import math, os
import bpy
from mathutils import Matrix, Quaternion, Vector
from PIL import Image, ImageDraw, ImageFilter

PX = 220                                                                 # pixels per stud
OUT = "#17110e"
SIDES = dict(front=(0, -1, 0), back=(0, 1, 0), left=(1, 0, 0), right=(-1, 0, 0), top=(0, 0, 1), bottom=(0, 0, -1))
REGION = {"UpperTorso": "torso", "LowerTorso": "torso", "Head": "head", **{f"{s}{p}": r for s in ("Left", "Right") for p, r in dict(UpperArm="arm", LowerArm="arm", Hand="arm", UpperLeg="leg", LowerLeg="leg", Foot="leg").items()}}
BOX = dict(torso=((-1, -.5, 0), (1, .5, 2)), head=((-.6, -.6, 1.94), (.6, .6, 3.14)), arm=((1, -.5, 0), (2, .5, 1.95)), leg=((0, -.5, -2), (1, .5, .18)))

rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
mixc = lambda a, b, u: tuple(round(x + (y - x) * u) for x, y in zip(a, b))


def canvas(w, h, c, s=2):
    im = Image.new("RGB", (round(w * PX * s), round(h * PX * s)), c); d = ImageDraw.Draw(im); k = PX * s
    P = lambda *q: [(x * k, y * k) for x, y in q]; return im, d, P, k


def shade(im, strength=.18, seed=1):
    """Soft painted folds and darker edges, so cloth does not look like flat plastic."""
    import random; r = random.Random(seed); w, h = im.size; m = Image.new("L", (w // 8, h // 8), 128); d = ImageDraw.Draw(m)
    for _ in range(9):
        x, y, a = r.random() * w / 8, r.random() * h / 8, r.uniform(-.5, .5); L = r.uniform(.2, .5) * h / 8
        d.line([(x, y), (x + math.sin(a) * L, y + math.cos(a) * L)], fill=r.choice((70, 185)), width=max(2, w // 130))
    e = max(1, w // 8 // 26); d.rectangle([0, 0, w // 8 - 1, h // 8 - 1], outline=60, width=e); m = m.filter(ImageFilter.GaussianBlur(w / 8 / 34)).resize((w, h), Image.BICUBIC)
    dark, light = Image.new("RGB", im.size, (20, 14, 30)), Image.new("RGB", im.size, (255, 255, 255))
    im = Image.composite(Image.blend(im, light, strength), im, m.point(lambda v: max(0, (v - 128) * 2))); return Image.composite(Image.blend(im, dark, strength * 1.5), im, m.point(lambda v: max(0, (128 - v) * 2)))


class Look:
    """What a character wears. Every method returns the picture for one side of one body part."""
    def __init__(s, skin="#2fc4b2", vest="#f4f1e8", shorts="#ff6a3c", dots="#ffd23c", flop="#2a62ff", shirt=None, hair="spikes", tash=True, ink=OUT):
        s.__dict__.update({k: v for k, v in locals().items() if k != "s"})
    def torso(s, side):
        w = 1 if side in ("left", "right") else 2; base = s.shirt or s.vest; im, d, P, k = canvas(w, 2 if side not in ("top", "bottom") else 1, rgb(base)); lw = round(k * .022)
        if side == "bottom": return Image.new("RGB", im.size, rgb(s.shorts))
        if side == "top": im.paste(rgb(s.skin), (0, 0, *im.size)); [d.rectangle([k * a, 0, k * b, k], fill=rgb(base)) for a, b in ((.34, .66), (1.34, 1.66))] if not s.shirt else d.rectangle([0, 0, k * 2, k], fill=rgb(base)); return im
        for i in range(int(w / .045)): d.line(P((i * .045, 0), (i * .045, 2)), fill=mixc(rgb(base), (150, 150, 165), .22), width=max(1, round(k * .008)))      # ribbed cotton
        if not s.shirt:
            sk = rgb(s.skin)
            if side in ("left", "right"): d.ellipse([*P((-.02, -.75), (1.02, .78))[0], *P((-.02, -.75), (1.02, .78))[1]], fill=sk, outline=rgb(OUT), width=lw)
            else:
                deep = .78 if side == "front" else .5
                for a, b in ((-.42, .3), (1.7, 2.42)): d.ellipse([*P((a, -.85), (b, .82))[0], *P((a, -.85), (b, .82))[1]], fill=sk, outline=rgb(OUT), width=lw)      # arm holes
                d.ellipse([*P((.62, -deep), (1.38, deep))[0], *P((.62, -deep), (1.38, deep))[1]], fill=sk, outline=rgb(OUT), width=lw)
                if side == "front":
                    for x, y in ((.84, .3), (.93, .42), (1.02, .33), (1.12, .44), (1.0, .55), (.9, .16), (1.1, .2)): d.arc([*P((x, y))[0], *P((x + .075, y + .06))[0]], 160, 420, fill=rgb(OUT), width=round(k * .012))   # three proud chest hairs, and some friends
        im = shade(im, .2, 3); d = ImageDraw.Draw(im)
        d.rectangle([0, 1.6 * k, im.size[0], im.size[1]], fill=rgb(s.shorts)); d.rectangle([0, 1.6 * k, im.size[0], 1.72 * k], fill=mixc(rgb(s.shorts), (90, 10, 0), .28)); d.line(P((0, 1.6), (w, 1.6)), fill=rgb(OUT), width=lw)
        s.spots(d, k, w, 1.72, 2); 
        if side == "front": [d.line(P((1, 1.68), (x, 1.95), (x + .02 * (1 if x > 1 else -1), 2)), fill=(250, 250, 245), width=round(k * .035)) for x in (.93, 1.08)]
        return im
    def spots(s, d, k, w, y0, y1, off=0):
        for j in range(int((y1 - y0) / .3) + 2):
            for i in range(int(w / .34) + 2): x, y = i * .34 + (.17 if j % 2 else 0) + off, y0 + .16 + j * .3; d.ellipse([(x - .062) * k, (y - .062) * k, (x + .062) * k, (y + .062) * k], fill=rgb(s.dots)) if y < y1 - .02 else None
    def arm(s, side):
        top = side in ("top", "bottom"); im, d, P, k = canvas(1, 1 if top else 1.95, rgb(s.skin))
        if s.shirt and side != "bottom": d.rectangle([0, 0, k, k * (1 if top else .95)], fill=rgb(s.shirt)); (not top) and d.line(P((0, .95), (1, .95)), fill=rgb(OUT), width=round(k * .025))
        return shade(im, .1, 5) if not top else im
    def leg(s, side):
        top = side in ("top", "bottom"); im, d, P, k = canvas(1, 1 if top else 2.18, rgb(s.skin) if side != "bottom" else rgb(s.flop))
        if side == "top": return Image.new("RGB", im.size, rgb(s.shorts))
        if side == "bottom": return im
        d.rectangle([0, 0, k, 1.02 * k], fill=rgb(s.shorts)); s.spots(d, k, 1, 0, .98, .05); im = shade(im, .16, 7); d = ImageDraw.Draw(im)
        d.rectangle([0, .97 * k, k, 1.03 * k], fill=mixc(rgb(s.shorts), (90, 10, 0), .35)); d.line(P((0, 1.035), (1, 1.035)), fill=rgb(OUT), width=round(k * .022))
        d.rectangle([0, 2.05 * k, k, 2.18 * k], fill=rgb(s.flop)); d.rectangle([0, 2.02 * k, k, 2.055 * k], fill=(245, 245, 245))
        if side == "front": d.line(P((.08, 2.04), (.5, 1.84), (.92, 2.04)), fill=rgb(s.flop), width=round(k * .085), joint="curve")
        elif side in ("left", "right"): d.line(P((.5, 2.04), (.5, 1.98)), fill=rgb(s.flop), width=round(k * .1))
        return im
    def head(s, side): im = Image.new("RGB", (512, 512), rgb(s.skin)); return im


def face(look, mood="happy", look_at=(0, 0), size=1024):
    """The hand-drawn face. Transparent, sits on the front of the head."""
    S = size * 2; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = lambda *v: [x * S for x in v]; K = (*rgb(OUT), 255); W = (255, 255, 255, 255)
    eye = dict(happy=(.150, .165), shock=(.185, .215), flat=(.150, .165), worry=(.165, .185), angry=(.150, .150), sly=(.150, .165), dead=(0, 0))[mood]; lw = round(S * .014); cx = (.315, .685); cy = .37
    for i, x in enumerate(cx):
        if mood == "dead": [d.line(q(x - .1, cy - .1 * a, x + .1, cy + .1 * a), fill=K, width=round(S * .032)) for a in (1, -1)]; continue
        a, b = eye; d.ellipse(q(x - a, cy - b, x + a, cy + b), fill=W, outline=K, width=lw); r = .03 if mood == "shock" else .052; dx, dy = look_at; px, py = x + dx * (a - r) * .85 + (.012 if i == 0 else -.012), cy + dy * (b - r) * .85
        d.ellipse(q(px - r, py - r, px + r, py + r), fill=K); d.ellipse(q(px - r * .1, py - r * .62, px + r * .42, py - r * .1), fill=W)
        if mood in ("flat", "sly"):                                      # heavy eyelids
            m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m); md.ellipse(q(x - a, cy - b, x + a, cy + b), fill=255); md.rectangle(q(0, cy - .015, 1, 1), fill=0); im.paste((*mixc(rgb(look.skin), (10, 60, 70), .22), 255), (0, 0), m); d.line(q(x - a, cy - .015, x + a, cy - .015), fill=K, width=lw); d.arc(q(x - a, cy - b, x + a, cy + b), 180, 360, fill=K, width=lw)
    brow = dict(happy=(-.03, .0), shock=(-.09, -.02), flat=(.03, .0), worry=(-.05, -.07), angry=(.05, .08), sly=(.0, .05), dead=(.02, -.05))[mood]
    I = (*rgb(look.ink), 255)                                            # hair colour: brows and moustache
    for x, sg in zip(cx, (1, -1)):
        y = cy - max(eye[1], .12) - .035 + brow[0] * .6; pts = [(x - .14 * sg, y - brow[1] * .5), (x - .02 * sg, y - .03), (x + .13 * sg, y + brow[1])]; d.line([(a * S, b * S) for a, b in pts], fill=I, width=round(S * .044), joint="curve"); [d.ellipse(q(a - .022, b - .022, a + .022, b + .022), fill=I) for a, b in (pts[0], pts[2])]
    ty = .655
    if look.tash:                                                        # the moustache comes first, the mouth hides under it
        for sg in (1, -1):
            top = [(0, ty - .035), (.07, ty - .062), (.15, ty - .045), (.22, ty + .005), (.275, ty - .02)]; bot = [(.262, ty + .035), (.2, ty + .07), (.12, ty + .062), (.05, ty + .03), (0, ty + .036)]
            d.polygon([((.5 + sg * a) * S, b * S) for a, b in top + bot], fill=I); [d.ellipse(q(.5 + sg * a - .018, b - .018, .5 + sg * a + .018, b + .018), fill=I) for a, b in ((.07, ty - .044), (.15, ty - .026), (.2, ty + .05), (.12, ty + .044))]
    my = .765; R = (190, 45, 60, 255)
    if mood == "happy": d.chord(q(.36, my - .13, .64, my + .10), 12, 168, fill=(95, 20, 30, 255), outline=K, width=lw); d.chord(q(.42, my + .02, .58, my + .13), 200, 340, fill=R)
    elif mood == "shock": d.ellipse(q(.41, my - .035, .59, my + .175), fill=(95, 20, 30, 255), outline=K, width=lw); d.chord(q(.44, my + .08, .56, my + .19), 190, 350, fill=R)
    elif mood in ("worry", "dead"): d.line([(x * S, y * S) for x, y in [(.4 + i * .025, my + .045 + .014 * (-1) ** i) for i in range(9)]], fill=K, width=round(S * .018), joint="curve")
    elif mood == "sly": d.arc(q(.4, my - .1, .64, my + .06), 20, 130, fill=K, width=round(S * .018))
    else: d.line(q(.42, my + .03, .58, my + .03), fill=K, width=round(S * .018))
    return im.resize((size, size), Image.LANCZOS)


class Mayor(Look):
    """A suit that has seen ten years of exhaust, a sash, and a red tie."""
    def __init__(s, **k): super().__init__(skin="#b9764a", hair=None, ink="#8d8a86", **k); s.suit = "#2b3a5e"
    def torso(s, side):
        if side in ("top", "bottom"): im, d, P, k = canvas(2, 1, rgb(s.suit)); return im
        w = 1 if side in ("left", "right") else 2; im, d, P, k = canvas(w, 2, rgb(s.suit)); lw = round(k * .022)
        for i in range(int(w / .13)): d.line(P((i * .13 + .05, 0), (i * .13 + .05, 2)), fill=mixc(rgb(s.suit), (255, 255, 255), .13), width=max(1, round(k * .01)))
        if side == "front":
            d.polygon(P((.62, 0), (1.38, 0), (1, 1.15)), fill=(244, 241, 232), outline=rgb(OUT)); d.polygon(P((.93, .05), (1.07, .05), (1.13, .85), (1, 1.02), (.87, .85)), fill=(190, 40, 45), outline=rgb(OUT))
            for q in (((.62, 0), (.42, .5), (.62, .56), (1, 1.18)), ((1.38, 0), (1.58, .5), (1.38, .56), (1, 1.18))): d.polygon(P(*q), fill=mixc(rgb(s.suit), (0, 0, 0), .22), outline=rgb(OUT))
            [d.ellipse([(1 - .03) * k, (y - .03) * k, (1 + .03) * k, (y + .03) * k], fill=(210, 180, 90)) for y in (1.3, 1.5)]
        im = shade(im, .2, 11); d = ImageDraw.Draw(im)
        if side == "front":
            from PIL import ImageFont; band = Image.new("RGBA", (round(2.7 * k), round(.34 * k)), (*rgb("#c8322e"), 255)); b = ImageDraw.Draw(band); b.rectangle([0, 0, band.size[0], round(.04 * k)], fill=(240, 200, 90)); b.rectangle([0, band.size[1] - round(.04 * k), *band.size], fill=(240, 200, 90))
            b.text((band.size[0] * .53, band.size[1] / 2), "MAYOR", font=ImageFont.truetype(s.font, round(.23 * k)), fill="white", anchor="mm"); band = band.rotate(-38, expand=True, resample=Image.BICUBIC); im.paste(band, (round(1.0 * k - band.size[0] / 2), round(.92 * k - band.size[1] / 2)), band)
        d.rectangle([0, 1.62 * k, w * k, 1.76 * k], fill=(40, 26, 20)); side == "front" and d.rectangle([.9 * k, 1.61 * k, 1.1 * k, 1.77 * k], fill=(215, 175, 80), outline=rgb(OUT)); return im
    def arm(s, side):
        top = side in ("top", "bottom"); im, d, P, k = canvas(1, 1 if top else 1.95, rgb(s.suit) if side != "bottom" else rgb(s.skin))
        if not top: im = shade(im, .16, 5); d = ImageDraw.Draw(im); d.rectangle([0, 1.62 * k, k, 1.95 * k], fill=rgb(s.skin)); d.rectangle([0, 1.54 * k, k, 1.63 * k], fill=(244, 241, 232)); d.line(P((0, 1.54), (1, 1.54)), fill=rgb(OUT), width=round(k * .02))
        return im
    def leg(s, side):
        top = side in ("top", "bottom"); im, d, P, k = canvas(1, 1 if top else 2.18, rgb(s.suit) if side != "bottom" else (25, 20, 18))
        if top: return im
        im = shade(im, .16, 9); d = ImageDraw.Draw(im)
        if side == "front": d.rectangle([.25 * k, .95 * k, .72 * k, 1.38 * k], fill=(150, 110, 70), outline=rgb(OUT), width=round(k * .02)); [d.line(P((x, .91), (x, .99)), fill=(240, 235, 220), width=round(k * .02)) for x in (.33, .48, .63)]      # patched at the knee
        d.rectangle([0, 1.9 * k, k, 2.18 * k], fill=(32, 24, 20)); return im


class Avatar:
    N = 0
    def __init__(self, fbx, look=None, tmp="/tmp", scale=.34, moods=("happy",)):
        Avatar.N += 1; self.id = f"av{Avatar.N}"; self.look = look or Look(); self.tmp = tmp; before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=fbx); new = [o for o in bpy.data.objects if o not in before]
        self.rig = next(o for o in new if o.type == "ARMATURE"); self.rest = self.rig.matrix_world.to_3x3().copy(); self.parts = {}
        for o in new:
            if o.type == "MESH" and not o.name.split(".")[0].endswith("_Geo"): bpy.data.objects.remove(o)
            elif o.type == "MESH": self.parts[o.name.split(".")[0][:-4]] = o
        for o in [self.rig, *self.parts.values()]: o.animation_data_clear()
        self.root = bpy.data.objects.new(self.id, None); bpy.context.scene.collection.objects.link(self.root); self.rig.parent = self.root; self.root.scale = (scale,) * 3; self.lift = 2.0
        self.mats = {}; [self.dress(n, o) for n, o in self.parts.items()]; self.faces(moods)
        if self.look.hair == "spikes": self.hair()
        for b in self.rig.pose.bones: b.rotation_mode = "QUATERNION"
        self.place(0, 0)
    def picture(self, name, im): p = f"{self.tmp}/{self.id}_{name}.png"; im.save(p); return bpy.data.images.load(p, check_existing=False)
    def material(self, name, im, rough=.55):
        m = bpy.data.materials.new(f"{self.id}_{name}"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .35
        x = t.nodes.new("ShaderNodeTexImage"); x.image = self.picture(name, im); x.extension = "EXTEND"; t.links.new(x.outputs[0], b.inputs["Base Color"]); return m
    def dress(self, name, o):
        """One flat picture per side of the body part, as in Roblox's clothing template."""
        r = REGION[name]; (x0, y0, z0), (x1, y1, z1) = BOX[r]; me = o.data; me.materials.clear(); W = o.matrix_world; mir = name.startswith("Right"); order = []
        for s in SIDES:
            k = (r, s)
            if k not in self.mats: self.mats[k] = self.material(f"{r}_{s}", getattr(self.look, r)(s), .5 if r in ("head", "arm") else .72)
            me.materials.append(self.mats[k]); order.append(s)
        uv = me.uv_layers.new(name="clothes"); me.uv_layers.active = uv; uv.active_render = True; N = W.to_3x3().inverted().transposed()
        for p in me.polygons:
            n = (N @ p.normal).normalized(); side = max(SIDES, key=lambda s: n.dot(Vector(SIDES[s])) + (.12 if s in ("front", "back", "left", "right") else 0)); p.material_index = order.index(side)
            for li in p.loop_indices:
                x, y, z = W @ me.vertices[me.loops[li].vertex_index].co
                if mir: x += 3 if r == "arm" else 1
                a, b, c = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0), (z - z0) / (z1 - z0)
                uv.data[li].uv = dict(front=(a, c), back=(1 - a, c), right=(1 - b, c), left=(b, c), top=(a, b), bottom=(a, 1 - b))[side]
        bpy.context.view_layer.objects.active = o
    def faces(self, moods):
        """All the expressions, one picture each. Switching is a single value, so it can change on a word."""
        h = self.parts["Head"]; m = self.mats["head", "front"].copy(); h.data.materials[list(SIDES).index("front")] = m; self.moods = list(moods); t = m.node_tree; b = t.nodes["Principled BSDF"]; col = next(l.from_socket for l in t.links if l.to_socket == b.inputs["Base Color"]); self.mood = {}
        for k in moods:
            name, at = (k, (0, 0)) if isinstance(k, str) else k; x = t.nodes.new("ShaderNodeTexImage"); x.image = self.picture("face_" + name + "_%d_%d" % (at[0] * 9, at[1] * 9), face(self.look, name, at)); x.extension = "CLIP"
            v = t.nodes.new("ShaderNodeValue"); mu = t.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; t.links.new(x.outputs[1], mu.inputs[0]); t.links.new(v.outputs[0], mu.inputs[1]); mx = t.nodes.new("ShaderNodeMixRGB"); t.links.new(mu.outputs[0], mx.inputs[0]); t.links.new(col, mx.inputs[1]); t.links.new(x.outputs[0], mx.inputs[2]); col = mx.outputs[0]; self.mood[k] = v.outputs[0]
        t.links.new(col, b.inputs["Base Color"]); self.show(moods[0])
    def show(self, mood, frame=None):
        for k, v in self.mood.items():
            v.default_value = 1.0 if k == mood else 0.0
            if frame is not None: v.keyframe_insert("default_value", frame=frame)
    def hair(self):
        cu = bpy.data.curves.new(self.id + "_hair", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .045; cu.bevel_resolution = 3; cu.use_fill_caps = True
        for a in (-.55, 0, .55):
            s = cu.splines.new("BEZIER"); s.bezier_points.add(2)
            for p, (u, q) in zip(s.bezier_points, ((0, 1), (.3, .85), (.52, .35))): p.co = (math.sin(a) * u + a * .22, .02, 3.11 + math.cos(a) * u); p.handle_left_type = p.handle_right_type = "AUTO"; p.radius = q
        m = bpy.data.materials.new("hair"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.008, .006, .005, 1); o = bpy.data.objects.new(self.id + "_hair", cu); cu.materials.append(m); bpy.context.scene.collection.objects.link(o)
        self.stick(o, "Head")
    def stick(self, o, bone, mat=None):
        """Fix an object (made in the avatar's own standing coordinates) to a bone."""
        o.parent = self.rig; o.parent_type = "BONE"; o.parent_bone = bone; B = self.rig.data.bones[bone]; rest = self.rig.matrix_basis @ B.matrix_local @ Matrix.Translation((0, B.length, 0)); o.matrix_parent_inverse = rest.inverted(); o.matrix_basis = (mat or Matrix.Identity(4)); return o
    def place(self, x, y, turn=0, z=0, frame=None):
        """Feet at (x, y, z). turn: degrees, 0 looks towards -y."""
        self.root.rotation_euler = (0, 0, math.radians(turn)); self.root.location = (x, y, z + self.lift * self.root.scale[2])
        if frame is not None: self.root.keyframe_insert("location", frame=frame); self.root.keyframe_insert("rotation_euler", frame=frame)
    def pose(self, frame=None, **k):
        """bone=(forward, away from the body, twist) in degrees. Knees bend with a negative forward. Limbs left out stay as they are."""
        for name, (f, s, w) in k.items():
            f = -f; s = -s if name.startswith("Left") else s
            b = self.rig.pose.bones[name]; q = Quaternion((0, 0, 1), math.radians(w)) @ Quaternion((0, 1, 0), math.radians(s)) @ Quaternion((1, 0, 0), math.radians(f)); A = self.rest.normalized().to_quaternion(); R = self.rig.data.bones[name].matrix_local.to_quaternion(); qa = A.inverted() @ q @ A
            b.rotation_quaternion = R.inverted() @ qa @ R
            if frame is not None: b.keyframe_insert("rotation_quaternion", frame=frame)
