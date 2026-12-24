"""Moves a MakeHuman skeleton by saying where things point in the room, instead of by joint angles."""
import math
import bpy
from mathutils import Matrix, Quaternion, Vector as V

up = V((0, 0, 1)); lerp = lambda a, b, u: a + (b - a) * u
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def frame(fwd, top):
    """A turn whose -Y looks along fwd and whose Z is as close to top as it can be (the way MakeHuman people stand)."""
    y = -fwd.normalized(); z = (top - y * top.dot(y)).normalized(); x = y.cross(z); return Matrix((x, y, z)).transposed().to_quaternion()


class Puppet:
    def __init__(s, name, scale):
        s.name, s.rig, s.k = name, bpy.data.objects[name + "_rig"], scale; s.rig.rotation_mode = "QUATERNION"; s.rest = {b.name: b.matrix_local.copy() for b in s.rig.data.bones}; s.par = {b.name: b.parent.name if b.parent else None for b in s.rig.data.bones}; s.len = {b.name: b.length for b in s.rig.data.bones}
        for b in s.rig.pose.bones: b.rotation_mode = "QUATERNION"
        s.basis, s.sx = {}, {}; s.meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == s.rig and o.data.shape_keys]; s.hand = {q: s._hand(q) for q in "LR"}; s.used, s.moves = set(), set()
    # ---- where everything is, worked out here and not by Blender, so a whole take is written in a second
    def start(s, at, turn, pivot): s.root = Matrix.Translation(at) @ turn.to_matrix().to_4x4() @ Matrix.Scale(s.k, 4) @ Matrix.Translation(-V(pivot)); s.q = turn.copy(); s.basis = {}; s.sx = {}; s.memo = {}
    def pose(s, b):
        if b in s.memo: return s.memo[b]
        p = s.par[b]; m = s.rest[b] if p is None else s.pose(p) @ s.rest[p].inverted() @ s.rest[b]
        if b in s.basis: m = m @ s.basis[b].to_matrix().to_4x4()
        if b in s.sx: m = m @ Matrix.Diagonal((1, s.sx[b], 1, 1))
        s.memo[b] = m; return m
    def head_of(s, b): return s.root @ s.pose(b).translation
    def tail_of(s, b): return s.root @ (s.pose(b) @ V((0, s.len[b], 0)))
    def turn(s, b, q):
        """Turn a bone by q, given in room directions."""
        w = s.q.inverted() @ q @ s.q; m = s.pose(b).to_3x3().normalized().to_quaternion(); s.basis[b] = s.basis.get(b, Quaternion()) @ (m.inverted() @ w @ m); s.memo = {}
    def aim(s, b, d, tip=None): e = s.head_of(tip) if tip else s.tail_of(b); s.turn(b, (e - s.head_of(b)).rotation_difference(d))
    def face_to(s, b, fwd, top, share=()):
        """Turn a bone (the head) until it looks along fwd. share: bones below it that take part of the way first."""
        for c, u in share: q = s._look(b, fwd, top); s.turn(c, Quaternion().slerp(q, u))
        s.turn(b, s._look(b, fwd, top))
    def _look(s, b, fwd, top): now = s.q @ (s.pose(b) @ s.rest[b].inverted()).to_3x3().normalized().to_quaternion(); return frame(fwd, top) @ now.inverted()
    def reach(s, a, b, c, at, pole, stretch=1.12):
        """Two bones to a point: a (with everything up to b) and b (up to c) bend so that the start of c lands on `at`; the middle joint goes towards pole."""
        A = s.head_of(a); la, lb = (s.head_of(b) - A).length, (s.head_of(c) - s.head_of(b)).length; d = at - A; n = d.length; f = clamp(n / (la + lb) * 1.002, 1, stretch)
        if f > 1:
            for x in (a, b): s.sx[x] = f
            s.memo = {}; la, lb = (s.head_of(b) - A).length, (s.head_of(c) - s.head_of(b)).length
        n = clamp(n, abs(la - lb) + 1e-3, la + lb - 1e-4); d = d.normalized(); p = (pole - A); p = (p - d * p.dot(d)).normalized(); x = (la * la - lb * lb + n * n) / (2 * n); h = math.sqrt(max(0, la * la - x * x)); knee = A + d * x + p * h
        s.aim(a, knee - A, b); s.aim(b, A + d * n - s.head_of(b), c)
    def gaze(s, at):
        """Both eyes look at a point, as far as eyes can turn."""
        for b in ("eye.L", "eye.R"):
            w = s.q @ (s.pose(b) @ s.rest[b].inverted()).to_3x3().normalized().to_quaternion() @ V((0, -1, 0)); d = (at - s.head_of(b)).normalized(); q = w.rotation_difference(d); a = min(q.angle, .42); s.turn(b, Quaternion(q.axis, a) if q.angle > 1e-4 else Quaternion())
    # ---- hands
    def _hand(s, q):
        h = lambda b: s.rest[b].translation; w = h(f"wrist.{q}"); f = (h(f"finger3-1.{q}") - w).normalized(); a = (h(f"finger2-1.{q}") - h(f"finger5-1.{q}")).normalized(); a = (a - f * a.dot(f)).normalized(); n = f.cross(a); n = n if n.z < 0 else -n; return dict(f=f, a=a, n=n, palm=(h(f"finger3-1.{q}") + w) / 2 + n * .02)
    def hold(s, q, fingers, palm, share=.5):
        """Turn the hand: fingers point one way, the palm faces another. Part of the twist goes to the forearm, as in a real arm."""
        H = s.hand[q]; b = f"wrist.{q}"; R = Matrix((H["f"], H["n"], H["f"].cross(H["n"]))).transposed(); f = fingers.normalized(); n = (palm - f * palm.dot(f)).normalized(); T = Matrix((f, n, f.cross(n))).transposed()
        want = lambda: ((T @ R.inverted()).to_quaternion() @ (s.q @ (s.pose(b) @ s.rest[b].inverted()).to_3x3().normalized().to_quaternion()).inverted())
        x = (s.tail_of(f"lowerarm02.{q}") - s.head_of(f"lowerarm02.{q}")).normalized(); w = want(); t = 2 * math.atan2(V((w.x, w.y, w.z)).dot(x), w.w); t = (t + math.pi) % (2 * math.pi) - math.pi; s.turn(f"lowerarm02.{q}", Quaternion(x, t * share)); s.turn(b, want())
    def curl(s, q, deg, thumb=None):
        H = s.hand[q]; probe = Quaternion(H["a"], .5) @ H["f"]; sg = 1 if probe.dot(H["n"]) > 0 else -1
        for i in range(2, 6):
            for j in range(1, 4): b = f"finger{i}-{j}.{q}"; r = s.rest[b].to_3x3().normalized().to_quaternion(); s.basis[b] = r.inverted() @ Quaternion(H["a"], sg * math.radians(deg * (.8 if j == 1 else 1))) @ r
        for j in (2, 3): b = f"finger1-{j}.{q}"; r = s.rest[b].to_3x3().normalized().to_quaternion(); s.basis[b] = r.inverted() @ Quaternion(H["f"], (1 if q == "L" else -1) * math.radians(thumb if thumb is not None else deg * .45)) @ r
        s.memo = {}
    # ---- writing it down
    def show(s):
        """Put the pose on the skeleton right now, without the timeline."""
        l, q, k = s.root.decompose(); s.rig.location, s.rig.rotation_quaternion, s.rig.scale = l, q, k; s.used |= set(s.basis) | set(s.sx)
        for b in s.used: p = s.rig.pose.bones[b]; p.rotation_quaternion = s.basis.get(b, Quaternion()); p.scale = (1, s.sx.get(b, 1), 1)
    def key(s, fr):
        l, q, k = s.root.decompose(); r = s.rig; r.location, r.rotation_quaternion, r.scale = l, q, k; [r.keyframe_insert(c, frame=fr) for c in ("location", "rotation_quaternion", "scale")]; s.used |= set(s.basis) | set(s.sx)
        for b in s.used: p = r.pose.bones[b]; new = s.basis.get(b, Quaternion()); new = -new if new.dot(p.rotation_quaternion) < 0 else new; p.rotation_quaternion = new; p.scale = (1, s.sx.get(b, 1), 1); p.keyframe_insert("rotation_quaternion", frame=fr); (b in s.sx or p.get("sx")) and (p.__setitem__("sx", 1), p.keyframe_insert("scale", frame=fr))
    def face(s, fr=None, **w):
        """Face muscles by name, 0 to 1. A name without a side moves both."""
        full = {}
        for n, x in w.items(): [full.__setitem__(m, x) for m in ((n,) if n.startswith("viseme") or n in ONE else (n + "Left", n + "Right"))]
        for o in s.meshes:
            K = o.data.shape_keys.key_blocks
            for n in FACE:
                if n in K: K[n].value = full.get(n, 0); fr is not None and (n in s.moves or full.get(n)) and (s.moves.add(n), K[n].keyframe_insert("value", frame=fr))

ONE = {"jawOpen", "jawForward", "jawLeft", "jawRight", "mouthClose", "mouthFunnel", "mouthPucker", "mouthLeft", "mouthRight", "mouthRollLower", "mouthRollUpper", "mouthShrugLower", "mouthShrugUpper", "browInnerUp", "cheekPuff", "tongueOut"}
VIS = ["viseme_" + v for v in "sil PP FF TH DD kk CH SS nn RR aa E I O U".split()]
FACE = sorted(ONE) + [n + q for n in "eyeBlink eyeSquint eyeWide eyeLookUp eyeLookDown eyeLookIn eyeLookOut browDown browOuterUp cheekSquint noseSneer mouthSmile mouthFrown mouthDimple mouthStretch mouthPress mouthLowerDown mouthUpperUp".split() for q in ("Left", "Right")] + VIS
