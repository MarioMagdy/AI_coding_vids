"""The pictures for "Nobody Crosses This Road".   python nobody_crosses.py <work folder> <shot> [scale %] [samples] [frames, e.g. 1,20]

Timings come from story.json (episodes/nobody_crosses.py writes it). x runs across the road, 0 to 13; the shop is at 16. A character with turn=0 looks towards -y, 90 towards the shop.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from stage import *
W, NAME = sys.argv[1], sys.argv[2]; PCT, SPP = [int((sys.argv + [""] * 5)[i] or d) for i, d in ((3, 50), (4, 5))]; FR = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
ST = {s["name"]: s for s in json.load(open(W + "/story.json"))}[NAME]; DUR, Q = ST["dur"], ST["cues"]; s = Stage(W, NAME)
FACES = [("happy", (0, 0)), ("happy", (0, -.9)), ("sly", (0, 0)), ("sly", (.7, 0)), ("shock", (0, 0)), ("worry", (0, 0)), ("flat", (0, 0)), ("flat", (-.8, 0)), ("dead", (0, 0)), ("worry", (.6, .1))]
HAPPY, UP, SLY, SLYR, SHOCK, WORRY, FLAT, FLATL, DEAD, WORRYR = FACES
hero = lambda *m: s.actor(list(m or FACES))
def up(t, a, d=.22): return back((t - a) / d) if t > a else 0
def squash(a, k): a.root.scale = (.34 * (1 + k / 2), .34 * (1 + k / 2), .34 * (1 - k))
def rows(skip=(), n=4, y=(-4.6, 4.6), turn=90, x0=-.75, stagger=0):
    """A crowd on the kerb. stagger: arms that touch at exactly the same depth turn black when nobody moves, so put every second one a little back."""
    out = []
    for r in range(n):
        for i in range(int((y[1] - y[0]) / .84) + 1):
            p = (x0 - r * .82 - stagger * (i % 2), y[0] + i * .84 + (.42 if r % 2 else 0))
            if not any(abs(p[0] - q[0]) < .45 and abs(p[1] - q[1]) < .5 for q in skip): out.append((*p, turn))
    return out
def traffic(*L): [s.car(*c) for c in L]
def through(kind, x, v, t, y=0): s.car(kind, x, y - v * t, v)              # a car that is at y at time t
def fly(a, t, hit, x, y, vy, vx=.6, vz=8.5):
    """Launched by a car."""
    q = t - hit; a.place(x + vx * q, y + vy * q, turn=90, z=max(0, .1 + vz * q - 5 * q * q)); a.root.rotation_euler = (q * 9, q * 5, math.radians(90) + q * 7); a.pose(LeftUpperArm=(20, 110, 0), RightUpperArm=(-20, 110, 0), LeftUpperLeg=(40, 10, 0), RightUpperLeg=(-40, 10, 0)); a.now = DEAD
def signboard(first=0):
    T = lambda n, c: [("DAYS SINCE", 112, "#2a1a10", .14), ("SOMEBODY CROSSED", 80, "#2a1a10", .29), ("THIS ROAD", 112, "#2a1a10", .43), (n, 330, c, .74)]
    return s.board([T("3,652", "#c3221c"), T("3,653", "#c3221c"), T("0", "#2f9e44")], (-.45, 2.2, 0), turn=-90)
def lounge(plant=-1.15):
    """Lane three. Ten years is long enough to furnish."""
    red, gold, wood, pot, leaf, cream, dark = [paint(*a) for a in (("rug", "#a3262a", .95), ("gold", "#d9a441", .9), ("table", "#7a4c28", .6), ("pot", "#b4552d", .8), ("leaf2", "#3f8f4f", .7), ("shade", "#ffe2a8", .8, 1.2), ("pole", "#2b2624", .5))]
    s.box((1.12, 2.7, .015), (7.8, 0, .012), red, .004); s.box((.98, 2.54, .015), (7.8, 0, .016), gold, .004); s.box((.9, 2.44, .015), (7.8, 0, .02), red, .004); [s.box((.3, .3, .004), (7.8, y, .029), gold, .001) for y in (-.7, 0, .7)]
    s.tube(.1, .03, (8.0, 1.15, .04), dark); s.tube(.016, 1.55, (8.0, 1.15, .8), dark); s.tube(.21, .26, (8.0, 1.15, 1.62), cream, .13)
    s.tube(.13, .24, (8.0, plant, .14), pot, .17); [s.ball(.13, (8.0 + C(i * 2.1) * .12, plant + S(i * 2.1) * .12, .42 + (i % 3) * .12), leaf) for i in range(7)]
    s.box((.34, .34, .03), (8.02, .72, .5), wood, .008); [s.box((.03, .03, .48), (8.02 + a * .13, .72 + b * .13, .25), wood, .005) for a in (1, -1) for b in (1, -1)]; s.tube(.035, .09, (7.95, .66, .56), paint("tea", "#a8431c", .2), .042); s.box((.09, .19, .13), (8.08, .76, .58), dark, .01); s.ball(.028, (8.03, .8, .59), gold, (.4, 1, 1))
def sandwich_to(o, t, hit, a, b, stick=.45):
    """Thrown from a to b, lands at hit, sticks, slides off."""
    u = clamp((t - hit + .62) / .62); o.scale = (1, 1, 1) if t > hit - .62 else (0, 0, 0); p = mix(a, b, u); z = p[2] + .9 * S(math.pi * u); q = max(0, t - hit - stick); o.location = (p[0], p[1], max(b[2] - .35 * clamp((t - hit) / stick) - 5 * q * q, .06) if t > hit else z); o.rotation_euler = (t * 9, t * 7, 0) if t < hit else (1.45 + q * 3, .2, -1.1)

if NAME == "sign":                                                        # he reads it. It goes up by one
    b, F = signboard(); h = hero(FLATL, WORRY, SHOCK); traffic(("1_0", 1.5, -8, 9), ("0_1", 4.0, 7, -10), ("2_0", 1.5, -20, 11), ("0_2", 6.6, -2, 8), ("0_0", 4.0, 19, -10)); s.fill((-4.4, -.6, 3.0), (-.6, 1.6, 1.2), 330); s.focus = (-.5, 1.7, 1.4)
    view = lambda t: (mix((-5.15, 1.62, 1.3), (-4.8, 1.64, 1.32), t / DUR), (-.5, 1.64, 1.2), 54)
    def act(t): k = up(t, Q["flip"], .25); w = S((t - Q["flip"]) * 26) * clamp(1 - (t - Q["flip"]) / .5) * (t > Q["flip"]); F[0].default_value = float(t >= Q["flip"]); b.rotation_euler[0] = .07 * w; u = 1 - ease((t - 1.85) / .3); h.place(-1.0, .80, turn=-90); h.pose(**ARMS, Head=(0, -4 * u, -46 * u), UpperTorso=(0, 0, -10 * u)); h.now = FLATL if t < 1.95 else WORRY
elif NAME == "mayor":
    lounge(); m = s.mayor(); sw = s.sandwich(); through("2_0", 6.25, 13, .10, -.9); traffic(("0_0", 9.35, 5, -11), ("1_0", 9.35, 24, -11), ("0_1", 11.7, -9, 9), ("0_2", 6.2, -46, 14), ("0_0", 9.35, 46, -11)); s.fill((4.2, -3.4, 3.4), (7.8, 0, 1.2), 420); s.focus = (7.6, -.1, 1.5); s.f = 4
    view = lambda t: (mix((3.2, -2.5, 1.5), (4.9, -1.55, 1.52), ease(t / 4.2)), (7.8, 0, 1.18), 41)
    def act(t): j = bump(t, Q["splat"], .3); m.place(7.78, 0, turn=-64, z=.02); m.pose(**{**ARMS, "LeftUpperArm": (6, 9, 0), "RightUpperArm": (6, 9, 0)}, Head=(-15 * j, 0, 3 * S(t * 1.3)), UpperTorso=(-5 * j + 1.2 * S(t * 2), 0, 0)); m.now = m.moods[0]; sandwich_to(sw, t, Q["splat"], (4.6, -2.9, 1.1), (7.50, -.17, 1.56))
elif NAME == "brain":
    h = hero(HAPPY, UP, SHOCK, SLY); b = s.brain(); traffic(("0_1", 1.5, -5, 7), ("1_0", 4.0, 6, -6), ("2_0", 6.6, -9, 8), ("0_0", 1.5, -20, 9)); s.fill((-3.4, -2.0, 2.9), (-.75, 0, 1.5), 230); s.focus = (-.95, 0, 1.6); s.f = 3.5; view = lambda t: (mix((-3.75, -.7, 1.62), (-3.35, -.6, 1.62), t / DUR), (-.7, 0, 1.66), 42)
    def act(t):
        p = Q["plop"]; u = ease((t - .1) / .5); d = clamp((t - p + .14) / .14); b.location = (-.75, 0, lerp(lerp(3.1, 2.28, u) + .03 * S(t * 7), 1.68, d * d)); b.rotation_euler = (0, .12 * S(t * 5), math.radians(-90)); b.scale = (1.15 * (1 - .75 * d),) * 3 if t < p + .02 else (0, 0, 0)
        k = bump(t, p, .22) * .2 - bump(t, p + .22, .2) * .08; squash(h, k); h.place(-.75, 0, turn=-90); q = ease((t - 1.75) / .3); h.pose(**ARMS, Head=(-12 * u * (t < p) + 8 * bump(t, p, .3), 0, 6 * S(t * 40) * clamp(1 - (t - p) / .5) * (t > p)), UpperTorso=(0, 0, 0)); h.now = HAPPY if t < .25 else UP if t < p else SHOCK if t < 1.75 else SLY
elif NAME == "point":
    s.seller(); h = hero(SLY); traffic(("0_0", 1.5, -14, 10), ("1_0", 4.0, 9, -8), ("0_2", 6.6, -5, 9), ("0_1", 9.2, 12, -9), ("3_0", 11.7, -6, 7)); s.fill((-3.2, -2.4, 3.2), (-.5, 0, 1.2), 220); s.focus = (0, 0, 1.4); s.f = 7; view = lambda t: (mix((-3.75, .62, 1.95), (-3.45, .56, 1.9), t / DUR), (6, .12, 1.0), 42)
    def act(t): u = up(t, Q["arm"], .24); h.place(-.65, 0, turn=90); h.pose(**{**ARMS, "LeftUpperArm": (92 * u, 7 - 7 * u, 0), "LeftLowerArm": (14 - 14 * u, 0, 0)}, Head=(0, 0, 0), UpperTorso=(0, 0, -6 * u)); h.now = SLY
elif NAME == "copies":
    h = hero(HAPPY, SHOCK, SLY); c = hero(HAPPY); K = s.crowd(c, rows(skip=[(-.75, .02)])); s.move(*K); s.fill((3.4, -3.6, 4.6), (-1.6, 0, .9), 1100, 4); s.focus = (-.75, 0, 1.2); s.f = 8; traffic(("0_1", 9.2, 9, -8)); view = lambda t: (mix((3.3, -2.3, 2.2), (5.0, -3.5, 3.3), ease(t / DUR)), (-1.5, .25, .8), 48)
    def act(t):
        c.place(0, 0); j = .10 * abs(S(t * 9)); c.root.location[2] += j; c.pose(**ARMS, Head=(0, 7 * S(t * 9), 0)); h.place(-.75, .02, turn=90); q = ease((t - .75) / .2); h.pose(**ARMS, Head=(0, 0, 50 * q * S((t - .75) * 7) * (t > .75))); h.now = HAPPY if t < .6 else SHOCK
        for e in K: d = math.hypot(e.location[0] + .75, e.location[1]); a = Q["start"] + .05 + d * .19; e.scale = (max(0, up(t, a, .26)),) * 3
elif NAME == "onebrain":
    c = hero(HAPPY, SLY); o = hero(HAPPY, WORRYR); K = s.crowd(c, rows(skip=[(-.75, .5)], y=(-3.7, 3.7))); s.fill((2.6, -2.4, 3.2), (-1, 0, 1.3), 520, 3); s.focus = (-.75, .1, 1.4); s.f = 6; view = lambda t: (mix((3.5, -.75, 1.62), (3.0, -.6, 1.6), t / DUR), (-.9, .14, 1.32), 42)
    def act(t): a = 17 * S(t * 7.4); c.place(0, 0); c.pose(**ARMS, Head=(0, a, 0), UpperTorso=(0, a * .3, 0)); c.now = HAPPY; o.place(-.75, .44, turn=90); k = ease((t - .95) / .2); o.pose(**ARMS, Head=(0, lerp(-a, a, k), 0), UpperTorso=(0, lerp(-a, a, k) * .3, 0)); o.now = WORRYR if .55 < t < 1.05 else HAPPY
elif NAME == "try1":
    c = hero(HAPPY, SHOCK, WORRY); s.crowd(c, rows(skip=[(-.75, 0)], n=3)); h = hero(HAPPY, DEAD); f = s.flop(); H = Q["hit"]; through("2_0", 1.45, 15, H, -2.45); s.fill((5.6, -3.6, 4.2), (0, 0, 1), 900, 3.5); s.focus = (.6, 0, 1.1); s.f = 8; view = lambda t: (mix((6.9, -2.9, 1.75), (6.2, -2.5, 1.65), ease(t / DUR)), (.5, .35, 1.12), 45)
    def act(t):
        if t < H: u = clamp((t - .45) / (H - .45)); h.place(lerp(-.75, 1.35, u), 0, turn=90, z=.04 * abs(S(t * 12)) * (u > 0)); h.pose(**(stride(t * 12) if u > 0 else ARMS), Head=(0, 0, 0)); h.now = HAPPY
        else: fly(h, t, H, 1.35, 0, 4.2)
        L = Q["flop"]; q = clamp((t - L + .75) / .75); f.scale = (1.3, 1.3, 1.3) if t > L - .75 else (0, 0, 0); f.location = (1.15, .35, .05 + 4.6 * (1 - q * q) + .12 * bump(t, L, .2)); f.rotation_euler = (9 * (1 - q), 7 * (1 - q), .7)
        k = ease((t - H) / .25); d = ease((t - 2.7) / .4); c.place(0, 0); c.pose(**ARMS, Head=(-30 * k * (1 - d) + 13 * d, 0, 22 * k * (1 - d))); c.now = HAPPY if t < H + .05 else SHOCK if t < L + .1 else WORRY
elif NAME == "learn":
    c = hero(HAPPY, SHOCK, FLAT, FLATL); s.crowd(c, rows(y=(-3.7, 3.7))); h = hero(DEAD); s.fill((2.8, -2.4, 3.4), (-1, 0, 1.3), 560, 3); s.focus = (-.75, .1, 1.4); s.f = 6; through("2_0", 1.0, 15, Q["bus"] - .12, 7.5); view = lambda t: (mix((3.9, -1.0, 1.7), (3.1, -.8, 1.68), t / DUR), (-1.0, .2, 1.5), 44); B0 = Q["bus"]
    def act(t):
        q = t - B0 + .1; h.place(-1.9, 4.5 - 9 * q, turn=90, z=1.9 + 1.6 * q - 2.2 * q * q) if q > 0 else h.place(-40, 0); h.root.rotation_euler = (q * 9, q * 6, q * 4); h.pose(LeftUpperArm=(0, 120, 0), RightUpperArm=(0, 120, 0), LeftUpperLeg=(35, 0, 0), RightUpperLeg=(-35, 0, 0)); h.now = DEAD
        k = ease((t - B0 + .25) / .18); g = ease((t - B0 - .12) / .45); c.place(0, 0); c.pose(**ARMS, Head=(-10 * k * (1 - g) + 2 * S(t * 3), 3 * S(t * 2.2), lerp(38 * k, -30, g) if t > B0 - .25 else 0)); c.now = HAPPY if t < B0 - .2 else SHOCK
elif NAME == "nod":
    c = hero(SHOCK, SLY, HAPPY); s.crowd(c, rows(y=(-3.7, 3.7))); s.fill((2.8, -2.4, 3.4), (-1, 0, 1.3), 560, 3); s.focus = (-.75, .1, 1.4); s.f = 6; view = lambda t: (mix((3.0, -.75, 1.66), (2.75, -.65, 1.64), t / DUR), (-1.0, .18, 1.42), 44)
    def act(t): n = Q["nod"]; k = S((t - n) * 15) * clamp((t - n) * 6) * clamp((n + .95 - t) * 6) if t > n else 0; a = up(t, .72, .22); c.place(0, 0); c.pose(**{**ARMS, "RightUpperArm": (150 * a, 7, 0), "RightLowerArm": (14 - 14 * a, 0, 0)}, Head=(9 * k + 3, 0, 0)); c.now = SHOCK if t < n - .1 else SLY
elif NAME == "try10":
    h = hero(SLY, DEAD); c = hero(HAPPY, SHOCK); s.crowd(c, rows(n=2)); H = Q["hit"]; through("1_0", 3.95, -15, H, 2.3); through("0_0", 1.35, 13, .8); traffic(("0_2", 6.6, 6, 7)); s.fill((6.4, -3.0, 3.6), (2.6, 0, 1), 520, 3); s.focus = (3, 0, 1.1); s.f = 7; view = lambda t: (mix((8.0, -2.6, 1.35), (7.3, -2.3, 1.35), t / DUR), (2.9, .25, 1.12), 42)
    def act(t):
        if t < H: u = t / H; h.place(lerp(.9, 3.85, u), 0, turn=90, z=.05 * abs(S(t * 13))); h.pose(**stride(t * 13, 38), Head=(-4, 5 * S(t * 13), 0)); h.now = SLY
        else: fly(h, t, H, 3.85, 0, -5)
        c.place(0, 0); c.pose(**ARMS, Head=(-14 * ease((t - H) / .2), 0, -14 * ease((t - H) / .2))); c.now = HAPPY if t < H else SHOCK
elif NAME in ("try25", "hello"):
    lounge(-1.15 if NAME == "try25" else -1.66); m = s.mayor(); h = hero(HAPPY, DEAD, SLY); s.fill((9.4, -4.0, 3.6), (7.2, 0, 1.2), 480, 3); s.focus = (7.1, -.2, 1.4); s.f = 6; traffic(("0_1", 1.5, -6, 8), ("0_0", 4.0, 12, -9), ("2_0", 1.5, -22, 9)); view = lambda t: (mix((10.7, -3.7, 1.55), (10.2, -3.4, 1.52), t / DUR), (7.05, -.02, 1.18), 41) if NAME == "try25" else (mix((10.9, -4.1, 1.6), (11.0, -3.9, 1.6), t / DUR), (lerp(6.7, 7.8, t / DUR), -.15, 1.2), 44)
    if NAME == "try25":
        H = Q["hit"]; through("3_0", 6.3, 15, H, -1.6)
        def act(t):
            if t < H: u = ease(t / .6); a = up(t, .65, .25); h.place(lerp(4.7, 6.25, u), -.1, turn=58, z=.04 * abs(S(t * 12)) * (u < 1)); h.pose(**({**ARMS, "LeftUpperArm": (0, 7 + 108 * a, 0), "LeftLowerArm": (0, 26 * a + 18 * S(t * 15) * a, 0)} if u >= 1 or a else stride(t * 12)), Head=(0, 6 * S(t * 7) * a, 6)); h.now = HAPPY
            else: fly(h, t, H, 6.25, -.1, 5)
            k = ease((t - .8) / .5); g = ease((t - H - .3) / .35); m.place(7.8, .05, turn=-8, z=.02); m.pose(**ARMS, Head=(0, 0, -44 * k * (1 - g) + 30 * g)); m.now = m.moods[0]
    else:
        def act(t): u = t / DUR; n = bump(t, Q["tip"], .5); h.place(lerp(5.6, 8.9, u), -.95, turn=90 - 14 * n, z=.04 * abs(S(t * 11))); h.pose(**stride(t * 11), Head=(14 * n, 0, 40 * ease((t - .35) / .2) * (1 - ease((t - 1.35) / .25)))); h.now = SLY; a = up(t, Q["tip"] - .1, .25) * (1 - ease((t - 1.5) / .3)); m.place(7.8, .1, turn=-20, z=.02); m.pose(**{**ARMS, "RightUpperArm": (30 * a, 7 + 118 * a, 0), "RightLowerArm": (14, -58 * a, 0)}, Head=(11 * n, 0, 0)); m.now = m.moods[2] if .65 < t < 1.6 else m.moods[0]
elif NAME == "try42":
    c = hero(HAPPY, FLAT, FLATL); s.crowd(c, rows(y=(-5.4, 6.2), n=3)); k9, paws = s.cat(); s.fill((3.5, -6.5, 4.5), (-1, -1, 1), 1200, 4); s.focus = (-.75, -3.6, 1.3); s.f = 7; traffic(("0_1", 4.0, 14, -4), ("1_0", 6.6, -3, 5), ("0_0", 9.2, 16, -5)); view = lambda t: (mix((2.5, -8.0, 1.75), (1.9, -6.7, 1.5), ease(t / DUR)), (lerp(-.75, .1, ease((t - 2.4) / 1.5)), .2, 1.02), 41)
    def act(t): u = clamp((t - 2.7) / 2.5); k9.scale = (1.5,) * 3 if u > 0 else (0, 0, 0); k9.location = (lerp(-.4, 4.4, u), -1.6, .03 * abs(S(t * 16))); k9.rotation_euler = (0, .04 * S(t * 16), -.12); [setattr(q, "rotation_euler", (0, .6 * S(t * 16 + a), 0)) for q, a in zip(paws, (0, math.pi, math.pi, 0))]; k = ease((t - 3.0) / .7); c.place(0, 0); c.pose(**ARMS, Head=(3 * S(t * 1.8) + 6 * k, 0, -40 * k * (1 - .35 * u))); c.now = HAPPY if t < 1.7 else FLAT
elif NAME == "fortune":
    m = s.seller(); g = paint("coin", "#ffc02e", .3, emit=.12, metal=.25); K = []; s.fill((13.4, -2.0, 3.6), (16, 0, 1.4), 300); s.focus = (15.9, 0, 1.4); s.f = 4; view = lambda t: (mix((12.5, -.95, 1.85), (13.5, -.7, 1.72), ease(t / DUR)), (16.1, .08, 1.5), 40)
    for i in range(46): K.append(s.move(s.tube(.062, .014, (0, 0, 0), g)))
    def act(t):
        b = S(t * 9)
        for i, o in enumerate(K):
            a = i * 2.399; r = .24 + .62 * ((i * 37) % 46) / 46; L = .35 + i * .032; q = clamp((t - L + .5) / .5); x, y = 15.86 + C(a) * r * .42, S(a) * r * 1.0; o.location = (x, y, 1.09 + (i % 3) * .015 + 2.4 * (1 - q * q) + .07 * bump(t, L, .16)); o.rotation_euler = ((1 - q) * 11 + .1 * (i % 3), (1 - q) * 8, i)
        m.pose(LeftUpperArm=(60 + 8 * b, 20, 0), LeftLowerArm=(34, 0, 0), RightUpperArm=(60 - 8 * b, 20, 0), RightLowerArm=(34, 0, 0), Head=(5 * b, 5 * S(t * 4.5), 0)); m.now = m.moods[0] if t < .75 else m.moods[1]
elif NAME == "hungry":
    c = hero(FLAT, SLY, SHOCK); s.crowd(c, rows(y=(-3.7, 3.7), stagger=.025)); s.fill((2.8, -2.4, 3.4), (-1, 0, 1.3), 560, 3); s.focus = (-.75, .1, 1.4); s.f = 6; view = lambda t: (mix((3.6, -.9, 1.66), (2.4, -.6, 1.6), up(t, Q["look"], .3)), (-1.0, .18, 1.42), 44)
    def act(t): k = up(t, Q["look"], .2); c.place(0, 0); c.pose(**{**ARMS, "LeftUpperArm": (10 * k, 7, 0), "RightUpperArm": (10 * k, 7, 0)}, Head=(-7 * k, 0, 0), UpperTorso=(13 * k, 0, 0)); c.now = FLAT if t < Q["look"] else SLY
elif NAME == "step":                                                      # the same kerb, the same bus. This time he knows
    h = hero(HAPPY, SLY, FLAT, SLYR); H = Q["bus"]; s.car("4_0", 1.75, -17 * H - 4.6, 17); traffic(("0_1", 4.0, 5, -7), ("1_0", 6.6, -7, 8), ("0_2", 4.0, 22, -8)); s.fill((-2.0, 3.2, 3.0), (-.4, 0, 1.3), 300); s.focus = (-.3, .1, 1.4); s.f = 5; view = lambda t: (mix((-1.75, 4.1, 1.3), (-1.55, 3.7, 1.32), t / DUR), (.02, -.4, 1.28), 46)
    def act(t):
        a = ease((t - .35) / .25) * (1 - ease((t - 1.0) / .2)); L = ease((t - 1.05) / .18) * (1 - ease((t - 1.75) / .3)); g = clamp((t - 2.0) / .7); h.place(-.55 + 1.5 * g * g, 0, turn=lerp(128, 95, ease((t - 1.9) / .3)), z=.03 * abs(S(t * 11)) * (g > 0))
        p = stride((t - 2) * 11) if g > 0 else {**ARMS, "LeftUpperLeg": (38 * a, 0, 0), "LeftLowerLeg": (-34 * a, 0, 0), "RightUpperLeg": (0, 0, 0), "RightLowerLeg": (0, 0, 0), "RightUpperArm": (70 * L, 10, 0), "RightLowerArm": (14 + 50 * L, 0, 0)}
        c = ease((t - 1.35) / .2) * (1 - ease((t - 1.95) / .2)); h.pose(**p, Head=(-3 * L, 0, 50 * c), UpperTorso=(-9 * L, 0, 8 * c)); h.now = HAPPY if t < 1.0 else SLY
elif NAME == "lanes":
    h = hero(WORRY, SLY, SHOCK); c = hero(SHOCK); s.crowd(c, rows(n=2)); through("1_0", 3.95, -13, .78); through("0_1", 1.4, 13, 1.5); through("0_2", 6.45, 13, 2.12); through("0_0", 3.95, -13, 2.75); through("0_1", 9.2, -10, 1.6); through("0_0", 1.4, 13, 2.9); through("3_0", 11.7, 9, 1.4); s.fill((5, -5, 5), (3.5, 0, 1), 900, 4); s.f = 10
    X = lambda t: lerp(1.0, 2.62, ease(t / .5)) + 2.55 * ease((t - 1.05) / .8) + 1.0 * ease((t - 2.5) / .6)
    view = lambda t: ((lerp(5.4, 9.0, ease(t / DUR)), -4.6, 3.6), (lerp(2.2, 5.4, ease(t / DUR)), .1, .85), 42)
    def act(t): x = X(t); w = X(t + .03) - X(t - .03) > .012; h.place(x, 0, turn=90, z=.05 * abs(S(t * 14)) * w); h.pose(**(stride(t * 14, 36) if w else {**ARMS, "LeftUpperArm": (-10, 34, 0), "RightUpperArm": (-10, 34, 0)}), Head=(0, 0, 0 if w else 34 * S(t * 9)), UpperTorso=(0 if w else -6, 0, 0)); h.now = SLY if w else SHOCK; c.place(0, 0); c.pose(**{**ARMS, "LeftUpperArm": (150, 0, 0), "RightUpperArm": (150, 0, 0), "LeftLowerArm": (20, -30, 0), "RightLowerArm": (20, -30, 0)}); c.now = SHOCK
elif NAME == "last":
    h = hero(WORRY, SHOCK, HAPPY); c = hero(SHOCK); s.crowd(c, rows(n=2)); lounge(); m = s.mayor(); m.place(7.8, 1.0, turn=90, z=.02); m.now = m.moods[0]; through("0_1", 11.75, 14, .75); through("1_0", 9.2, -13, 1.75); through("0_0", 11.75, 14, 2.15); traffic(("0_2", 4.0, 6, -8), ("2_0", 1.5, -8, 9)); s.fill((14.6, -2.8, 3.4), (12.5, 0, 1.2), 420, 3); s.focus = (12.6, 0, 1.3); s.f = 6; view = lambda t: (mix((16.5, -1.5, 1.72), (16.35, -1.35, 1.74), t / DUR), (lerp(11.4, 13.2, ease((t - .6) / 1.5)), .05, 1.2), 44)
    def act(t): J = Q["jump"]; u = clamp((t - .95) / (J - .95)); j = clamp((t - J) / .42); x = 10.35 + 2.1 * u + 1.15 * j; h.place(x, 0, turn=90, z=.55 * S(math.pi * j) + .05 * abs(S(t * 15)) * (0 < u < 1)); run = 0 < u < 1; a = clamp(j * 3) * (1 - ease((t - J - .45) / .2)); h.pose(**(stride(t * 15, 44) if run else {**ARMS, "LeftUpperArm": (0, 7 + 120 * a, 0), "RightUpperArm": (0, 7 + 120 * a, 0), "LeftUpperLeg": (40 * a, 8 * a, 0), "RightUpperLeg": (-30 * a, 8 * a, 0), "LeftLowerLeg": (-30 * a, 0, 0), "RightLowerLeg": (-30 * a, 0, 0)}), Head=(0, 0, 0 if run or a else 40 * S(t * 7))); h.now = WORRY if t < .95 else SHOCK if t < J + .3 else HAPPY; c.place(0, 0); c.pose(**ARMS); m.pose(**ARMS, Head=(0, 0, 0))
elif NAME == "zero":
    b, F = signboard(); c = hero(HAPPY); s.crowd(c, [(-1.05, .72, -90), (-.15, -.55, -90), (-.15, 3.55, -90)]); s.fill((-4.6, .4, 3.4), (-.6, 2.2, 1.3), 480, 3); s.focus = (-.8, 1.6, 1.5); s.f = 6; traffic(("0_1", 4.0, 9, -8)); view = lambda t: (mix((-5.2, 1.62, 1.3), (-4.75, 1.6, 1.36), ease(t / DUR)), (-.5, 1.6, 1.38), 56); P = [paint("cf%d" % i, k, .6) for i, k in enumerate(("#ff5a45", "#ffd12b", "#5ee06a", "#3b7dd8", "#f28bb0"))]; K = [s.move(s.box((.085, .055, .005), (0, 0, 0), P[i % 5], .001)) for i in range(70)]
    def act(t):
        F[0].default_value = 1.0; F[1].default_value = float(t >= Q["flip"]); w = S((t - Q["flip"]) * 24) * clamp(1 - (t - Q["flip"]) / .6) * (t > Q["flip"]); b.rotation_euler[0] = .1 * w; k = ease((t - .4) / .15); c.place(0, 0, z=.24 * abs(S((t - .4) * 8.5)) * k); c.pose(**{**ARMS, "LeftUpperArm": (0, 7 + 122 * k + 7 * S(t * 20) * k, 0), "RightUpperArm": (0, 7 + 122 * k - 7 * S(t * 20) * k, 0)}, Head=(0, 7 * S(t * 8.5) * k, 0)); c.now = HAPPY
        for i, o in enumerate(K): q = max(0, t - .35 - (i % 7) * .03); r = (i * 61 % 70) / 70; o.location = (-2.4 + 1.6 * r, 1.6 + (S(i * 2.4) * 1.9) * (1 - math.exp(-q * 3)), (1.0 + (2.6 + r * 1.2) * (1 - math.exp(-q * 3.2)) - 1.1 * q * q * .55) if q > 0 else -3); o.rotation_euler = (q * (4 + r * 9), q * (7 - r * 5), i)
elif NAME == "eat":
    s.seller(); h = hero(HAPPY, FLAT, WORRY, SHOCK); b = s.bowl(); s.fill((12.6, -2.2, 3.0), (14.7, 0, 1.3), 300); s.focus = (14.4, 0, 1.5); s.f = 3.5; view = lambda t: (mix((11.7, -.85, 1.55), (12.3, -.62, 1.55), ease((t - .8) / 2)), (14.7, .06, 1.42), 38)
    def act(t): e = 1 - ease((t - Q["stop"]) / .12); k = S(t * 13) * e; h.place(14.65, 0, turn=-90, z=.025 * abs(k)); h.pose(LeftUpperArm=(46 + 5 * k, -9, 0), LeftLowerArm=(48, -14, 0), RightUpperArm=(46 - 5 * k, -9, 0), RightLowerArm=(48, -14, 0), Head=(10 * e + 7 * k, 0, 0)); b.location = (14.13, 0, 1.13 + .02 * k); b.scale = (1.7,) * 3; h.now = HAPPY if t < Q["stop"] else FLAT if t < 1.9 else WORRY if t < 2.75 else SHOCK
elif NAME == "home":
    lounge(); m = s.mayor(); h = hero(FLAT); c = hero(HAPPY); s.crowd(c, rows(y=(-4.6, 4.6), n=3)); b = s.bowl(); traffic(("0_0", 11.7, -13, 9), ("1_0", 9.3, 12, -8), ("0_1", 6.25, -9, 9), ("2_0", 4.0, 14, -8), ("0_2", 1.5, -14, 8), ("0_1", 9.3, 26, -9), ("3_0", 11.7, -24, 9)); s.fill((15.2, -2.6, 3.4), (13.6, 0, 1.3), 330); s.focus = (13.6, 0, 1.4); s.f = 9; view = lambda t: (mix((16.45, -.62, 2.1), (16.3, -.58, 2.05), t / DUR), (7.5, -.12, 1.0), 45)
    def act(t): k = ease((t - 1.95) / .4); h.place(13.65, 0, turn=-90); h.pose(LeftUpperArm=(46, -9, 0), LeftLowerArm=(48, -14, 0), RightUpperArm=(46, -9, 0), RightLowerArm=(48, -14, 0), Head=(0, 0, 66 * k), UpperTorso=(0, 0, 44 * k)); b.location = (13.65 - .52 * C(.77 * k), -.52 * S(.77 * k), 1.13); b.scale = (1.7,) * 3; h.now = FLAT; w = S(t * 9); c.place(0, 0); c.pose(**{**ARMS, "LeftUpperArm": (0, 130 + 12 * w, 0)}); m.place(7.8, .5, turn=90, z=.02); m.pose(**{**ARMS, "LeftUpperArm": (0, 7 + 118 * ease((t - .8) / .3) + 10 * w * (t > 1), 0)}); m.now = m.moods[0]
elif NAME == "lane3":
    lounge(); m = s.mayor(); h = hero(FLAT, FLATL); sw = s.sandwich(); b, b2 = s.bowl(), s.bowl(); through("2_0", 6.25, 13, .10, -.9); through("1_0", 6.2, 14, 1.45, -.9); traffic(("0_0", 9.35, 3, -11), ("2_0", 9.35, 19, -11), ("0_1", 11.7, -9, 9), ("0_2", 9.35, 36, -11)); s.fill((4.2, -3.4, 3.4), (7.8, 0, 1.2), 420); s.focus = (7.6, -.1, 1.5); s.f = 5; view = lambda t: (mix((3.3, -2.45, 1.5), (4.0, -2.0, 1.5), ease(t / DUR)), (7.8, .16, 1.14), 43)
    def act(t):
        j = bump(t, Q["splat"], .3); k = ease((t - .75) / .3) * (1 - ease((t - 1.6) / .3)); hold = dict(LeftUpperArm=(46, -9, 0), LeftLowerArm=(48, -14, 0), RightUpperArm=(46, -9, 0), RightLowerArm=(48, -14, 0)); m.place(7.86, .52, turn=-62, z=.02); m.pose(**hold, Head=(0, 0, 26 * k)); m.now = m.moods[0]; h.place(7.74, -.42, turn=-62, z=.02); h.pose(**hold, Head=(-15 * j, 0, 0), UpperTorso=(-5 * j, 0, 0)); h.now = FLAT
        for q, x, y in ((b, 7.86, .52), (b2, 7.74, -.42)): q.location = (x - .52 * S(math.radians(62)), y - .52 * C(math.radians(62)), 1.15); q.scale = (1.7,) * 3
        sandwich_to(sw, t, Q["splat"], (4.4, -3.2, 1.1), (7.45, -.57, 1.56))
else: raise SystemExit("no such shot")
s.film(DUR, view, act, f"{W}/fr/{NAME}", PCT, SPP, FR)
