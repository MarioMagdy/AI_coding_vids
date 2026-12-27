"""The silent test clip: python raw.py <out.mp4> <label=checkpoint:rule:seed[:noise[:seconds[:which[:mum]]]]> ...  [--sheet]      simple shapes, no edit, only what the physics did

`which` is the number of the bedroom to show, out of 48 played at once, and `mum` the second at which his mother appears. --sheet saves one picture with a row for every clip.
"""
import subprocess, sys, numpy as np, mujoco, torch
from PIL import Image, ImageDraw, ImageFont
import sim, ppo
Z = 2; W, H, K, G = 1080 * Z, 560 * Z, 150 * Z, 500 * Z; FONT = lambda z: ImageFont.truetype(sim.os.path.dirname(sim.os.path.abspath(__file__)) + "/../fonts/Jersey25.ttf", z)
SKIN, PYJ, LINE, HAIR = "#f0b98d", "#5b8fd6", "#3f6fb5", "#4a2f22"


def play(ck, rule, seed, noise=0., n=48, time=None, mum=None):
    e = sim.Bedroom(n, rule, seed=seed, threads=2, endless=True); net = ppo.Net(e.nobs, e.nact); net.load_state_dict(torch.load(ck)); torch.manual_seed(seed); e.reset(); Q, X = [], []
    if mum is not None: e.mum[:] = mum
    o = e.obs(); M = e.mum.copy(); alive = np.ones(n, bool)
    for k in range(int((time or sim.TIME[rule]) / sim.DT)):
        o, r, end, _ = e.step(net.act(o, noise)); alive &= ~end; Q.append(e.q.copy()); X.append(np.column_stack([e.q[:, e.ix], e.q[:, e.ibed], e.floor()[:, sim.REST_OF_HIM].any(1), alive, e.P[:, 0, 1], r]))
    return e, np.array(Q), np.array(X), M


def draw(e, q, label, t=0, mum=1e9):
    m, d = e.m, e.datas[0]; d.qpos[:] = q; mujoco.mj_kinematics(m, d); im = Image.new("RGB", (W, H), "#e9e2f3"); g = ImageDraw.Draw(im); X = lambda p: (300 * Z + p[0] * K, G - p[-1] * K)
    def L(a, b, r, c): a, b = X(a), X(b); g.line([a, b], fill=c, width=int(2 * r * K)); [g.ellipse([p[0] - r * K, p[1] - r * K, p[0] + r * K, p[1] + r * K], fill=c) for p in (a, b)]
    box = lambda x0, z0, x1, z1, c, r=0: g.rounded_rectangle([*X((x0, z1)), *X((x1, z0))], int(r * K), fill=c)
    g.rectangle([0, G, W, H], fill="#b98d64"); D = sim.DOOR; box(D - .04, 0, D + .95, 2.12, "#8a5a3c"); box(D + .04, 0, D + .87, 2.04, "#fff3c4" if t > mum else "#a9744f")
    if t > mum: L((D + .45, .1), (D + .45, 1.05), .16, "#c2477f"); L((D + .45, 1.05), (D + .45, 1.2), .14, "#c2477f"); L((D + .42, 1.52), (D + .42, 1.52), .13, SKIN); L((D + .47, 1.62), (D + .5, 1.6), .1, "#777"); L((D + .4, 1.15), (D + .12, 1.5), .045, SKIN); L((D + .08, 1.5), (D + .02, 1.72), .04, "#d33")
    b = q[e.ibed]; B, T = sim.BED, sim.TOP; box(b - B - .06, .06, b - B, .92, "#7a4b2a", .02); box(b - B, .16, b + B, .28, "#7a4b2a", .02); [L((b + s * (B - .12), .07), (b + s * (B - .12), .07), .07, "#333") for s in (-1, 1)]; box(b - B, .28, b + B, T, "#ffffff", .05); box(b - B + .02, T - .02, b - B + .42, T + .08, "#d8e6ff", .05)
    far = lambda n: n.endswith("_r"); geoms = [i for i in range(m.ngeom) if m.geom_contype[i] == 1]; name = lambda i: m.body(m.geom_bodyid[i]).name
    for i in sorted(geoms, key=lambda i: (2 if name(i).endswith("_l") else 0 if far(name(i)) else 1, )):
        p, R, r, h = d.geom_xpos[i], d.geom_xmat[i].reshape(3, 3), m.geom_size[i][0], m.geom_size[i][1]; n = name(i); ax = R[:, 2] * h
        if n == "head":
            L(p, p, r + .015, SKIN); up, fw = d.xmat[m.geom_bodyid[i]].reshape(3, 3)[:, 2], d.xmat[m.geom_bodyid[i]].reshape(3, 3)[:, 0]; L(p + .07 * up - .05 * fw, p + .075 * up + .03 * fw, .062, HAIR); L(p - .06 * fw + .03 * up, p - .07 * fw, .055, HAIR); a = p + .075 * fw + .01 * up; L(a - .012 * up, a + .012 * up, .014, "#222"); L(p + .12 * fw - .02 * up, p + .12 * fw - .02 * up, .025, SKIN); continue
        c = SKIN if n.startswith(("foot", "head")) else LINE if far(n) else PYJ; L(p - ax, p + ax, r, c)
        if n.startswith("fore"): e1 = p - ax if d.xpos[m.geom_bodyid[i]] @ [1, 0, 0] != (p - ax)[0] and np.linalg.norm(p - ax - d.xpos[m.geom_bodyid[i]]) > h else p + ax; L(e1, e1, .05, SKIN)
    g.rectangle([0, 0, W, 78 * Z], fill="#2b2036"); g.text((30 * Z, 40 * Z), label, font=FONT(50 * Z), fill="#ffd24a", anchor="lm"); return im.resize((W // Z, H // Z), Image.LANCZOS)


if __name__ == "__main__":
    out = sys.argv[1]; sheet = "--sheet" in sys.argv; rows = []; ff = None if sheet else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W // Z}x{H // Z}", "-r", "25", "-i", "-", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for a in [a for a in sys.argv[2:] if "=" in a]:
        label, r = a.split("=", 1); ck, rule, seed, *z = r.split(":"); e, Q, X, M = play(ck, rule, int(seed), float(z[0]) if z else 0., time=float(z[1]) if len(z) > 1 else None, mum=float(z[3]) if len(z) > 3 else None); w = int(z[2]) if len(z) > 2 else 0; N = len(Q); print(label, "x", X[-1, w, 0].round(2), "bed", X[-1, w, 1].round(2))
        if sheet: rows.append([draw(e, Q[int(k), w], label.replace("_", " "), k * sim.DT, M[w]).resize((360, 187)) for k in np.linspace(0, N - 1, 6)]); continue
        for k in range(0, N, 2): ff.stdin.write(draw(e, Q[k, w], label.replace("_", " "), k * sim.DT, M[w]).tobytes())
    if sheet: s = Image.new("RGB", (360 * 6, 187 * len(rows))); [s.paste(f, (i * 360, j * 187)) for j, R in enumerate(rows) for i, f in enumerate(R)]; s.save(out)
    else: ff.stdin.close(); ff.wait()
