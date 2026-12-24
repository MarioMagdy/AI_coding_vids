"""The office, drawn pixel by pixel on a 216 x 384 canvas (five times smaller than the video)."""
import math, os
from PIL import Image, ImageDraw, ImageFont
W, H = 216, 384; HERE = os.path.dirname(os.path.abspath(__file__)); F = {}
def font(n, z): return F.setdefault((n, z), ImageFont.truetype(f"{HERE}/../fonts/{n}.ttf", z))
SMALL, BIG = lambda: font("PressStart2P", 8), lambda z=25: font("Jersey25", 25 if z < 38 else 50)        # only at the sizes it was drawn for
INK, CREAM, SCREEN, GLOW, RED, YEL, GRN = "#14122b", "#e9e2cf", "#10241f", "#7dffb0", "#ff4d5e", "#ffd24a", "#57e08a"
NAPC, PHOC, TYPC = "#4f7dff", "#c06bff", "#2fbf71"


def text(d, x, y, s, f, c, edge=INK, a="mm", w=2):
    d.fontmode = "1"
    for i, l in enumerate(s.split("\n")):
        Y = y + i * (f.size + 1)
        if edge:
            for dx in range(-w, w + 1):
                for dy in range(-w, w + 1):
                    if dx or dy: d.text((x + dx, Y + dy), l, font=f, fill=edge, anchor=a)
        d.text((x, Y), l, font=f, fill=c, anchor=a)


def mixc(a, b, u): A, B = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]; return tuple(round(p + (q - p) * u) for p, q in zip(A, B))


def room(d, day=.3, t=0.0):
    """Wall, window (the sky follows the clock), poster, plant, lamps. day: 0 = nine o'clock, 1 = five."""
    d.rectangle([0, 0, W, H], fill="#2c3563"); d.rectangle([0, 0, W, 64], fill="#262e57")
    for x in range(0, W, 36): d.line([x, 64, x, 170], fill="#29325e")
    d.rectangle([0, 62, W, 65], fill="#1f264a")
    for x in (34, 150): d.rectangle([x, 28, x + 34, 32], fill="#fff3c4"); d.rectangle([x - 2, 24, x + 36, 28], fill="#4a5488"); d.line([x + 17, 0, x + 17, 24], fill="#4a5488")
    sky = [("#8fd3ff", "#d9f1ff"), ("#6fbaff", "#cfeaff"), ("#ff9d6b", "#ffd9a0"), ("#1c1f4a", "#3b2f6b")]; k = min(2.999, max(0, day * 3)); i = int(k); a, b = mixc(sky[i][0], sky[i + 1][0], k - i), mixc(sky[i][1], sky[i + 1][1], k - i)
    X, Y = 150, 78; d.rectangle([X - 3, Y - 3, X + 55, Y + 53], fill="#e8ecff"); d.rectangle([X, Y, X + 52, Y + 50], fill=a); d.rectangle([X, Y + 26, X + 52, Y + 50], fill=b)
    for j, (bx, bw, bh) in enumerate([(0, 9, 18), (9, 12, 30), (21, 8, 14), (29, 13, 25), (42, 11, 19)]):
        d.rectangle([X + bx, Y + 50 - bh, X + bx + bw - 1, Y + 50], fill="#39437a")
        for wy in range(Y + 53 - bh, Y + 49, 5):
            for wx in range(X + bx + 2, X + bx + bw - 2, 4): d.point([wx, wy], fill="#ffe08a" if (wx * 7 + wy * 3 + j) % 5 < 2 + 3 * (day > .75) else "#5a659e")
    d.line([X + 26, Y, X + 26, Y + 50], fill="#e8ecff"); d.line([X, Y + 26, X + 52, Y + 26], fill="#e8ecff")
    d.rectangle([12, 80, 46, 122], fill="#f6efe0"); d.rectangle([15, 83, 43, 108], fill="#ff8a5c"); d.polygon([(18, 108), (28, 90), (40, 108)], fill="#7a4bd0"); d.rectangle([17, 112, 41, 113], fill="#4b4770"); d.rectangle([20, 116, 38, 117], fill="#4b4770")      # a motivational poster
    d.ellipse([66, 78, 92, 104], fill="#f4f4ff", outline="#1f264a"); h = (9 + 8 * day); cx, cy = 79, 91
    d.line([cx, cy, cx + round(9 * math.sin(h % 1 * 6.283)), cy - round(9 * math.cos(h % 1 * 6.283))], fill=INK); d.line([cx, cy, cx + round(6 * math.sin(h / 12 * 6.283)), cy - round(6 * math.cos(h / 12 * 6.283))], fill=RED)


def partition(d):
    d.rectangle([0, 162, W, 216], fill="#55649f"); d.rectangle([0, 159, W, 163], fill="#c9d1f2")
    for x in range(6, W, 12):
        for y in range(170, 212, 8): d.point([x + (y // 8 % 2) * 6, y], fill="#6676b5")
    d.rectangle([20, 172, 40, 190], fill="#ffe47a"); d.line([23, 177, 37, 177], fill="#b99a2e"); d.line([23, 182, 34, 182], fill="#b99a2e"); d.rectangle([44, 178, 62, 194], fill="#ff9ec7"); d.line([47, 183, 58, 183], fill="#b8557f")


def boss(d, x, dr, mood="", t=0.0):
    """Seen from the waist up, over the partition. x in pixels, dr = -1 or 1."""
    x = round(x); y = 98 + (round(abs(math.sin(t * 7)) * -3) if mood == "walk" else 0); s = dr or 1; SK, SU = "#ffb08a", "#3a2f55"
    d.rectangle([x - 25, y + 36, x + 25, 165], fill=SU); d.rectangle([x - 22, y + 33, x + 22, y + 40], fill=SU); d.polygon([(x - 9, y + 33), (x + 9, y + 33), (x, y + 52)], fill="#f7f4ff"); d.polygon([(x - 3, y + 36), (x + 3, y + 36), (x + 4, y + 54), (x, y + 59), (x - 4, y + 54)], fill="#e0483f")
    d.rectangle([x - 17, y + 2, x + 17, y + 33], fill=SK); d.rectangle([x - 15, y - 2, x + 15, y + 3], fill=SK); d.rectangle([x - 19, y + 10, x - 15, y + 22], fill="#4a3428"); d.rectangle([x + 15, y + 10, x + 19, y + 22], fill="#4a3428"); d.rectangle([x - 6, y - 1, x + 2, y], fill="#ffd2b8")
    e = 4 * s; ang = mood == "angry"
    for q in (-7, 7):
        d.rectangle([x + e + q - 4, y + 12, x + e + q + 3, y + 18], fill="#ffffff"); d.rectangle([x + e + q - 1 + s, y + 14, x + e + q + 1 + s, y + 17], fill=INK)
        b = 3 if ang else 0; d.line([x + e + q - 5, y + 9 + (b if q > 0 else -1), x + e + q + 4, y + 9 + (b if q < 0 else -1)], fill="#4a3428", width=3)
    if ang: d.rectangle([x + e - 8, y + 23, x + e + 8, y + 30], fill="#7a1f2b"); d.rectangle([x + e - 6, y + 23, x + e + 6, y + 25], fill="#ffffff")
    elif mood == "happy": d.arc([x + e - 8, y + 18, x + e + 8, y + 29], 10, 170, fill="#7a1f2b", width=2); d.rectangle([x + e - 6, y + 25, x + e + 6, y + 27], fill="#ffffff")
    else: d.line([x + e - 5, y + 26, x + e + 5, y + 26], fill="#7a1f2b", width=2)
    if mood == "happy": d.rectangle([x + 23, y + 28, x + 37, y + 41], fill=SK); d.rectangle([x + 23, y + 21, x + 28, y + 29], fill=SK); d.rectangle([x + 23, y + 21, x + 28, y + 23], fill="#ffd2b8"); [d.line([x + 30, y + 31 + 3 * k, x + 37, y + 31 + 3 * k], fill="#d9805c") for k in range(3)]; d.rectangle([x + 21, y + 41, x + 38, y + 45], fill="#f7f4ff")       # thumbs up
    else: m = x + 20 * s; d.rectangle([m - 6, y + 42, m + 5, y + 54], fill="#ffffff"); d.rectangle([m - 6, y + 46, m + 5, y + 48], fill=RED); d.rectangle([m - 9 if s < 0 else m + 6, y + 45, m - 7 if s < 0 else m + 8, y + 51], outline="#ffffff")


def head(d, cx, top, face, t=0.0, w=58, h=44, look=0):
    """Dave's head is an old computer screen."""
    x0 = cx - w // 2; d.rectangle([x0 - 1, top - 1, x0 + w + 1, top + h + 1], fill=INK); d.rectangle([x0, top, x0 + w, top + h], fill=CREAM); d.rectangle([x0, top + h - 6, x0 + w, top + h], fill="#cdc4ab"); d.rectangle([x0 + 5, top + 5, x0 + w - 5, top + h - 9], fill=SCREEN)
    d.rectangle([x0 + w - 10, top + h - 4, x0 + w - 6, top + h - 2], fill=RED if face == "caught" else GRN); d.line([cx, top - 1, cx, top - 8], fill=INK, width=2); d.ellipse([cx - 3, top - 12, cx + 3, top - 7], fill=YEL if face != "nap" else "#8d8455", outline=INK)
    c = "#ff6b6b" if face == "caught" else GLOW; y = top + 17; L = look
    for y1 in range(top + 6, top + h - 9, 4): d.line([x0 + 6, y1, x0 + w - 6, y1], fill="#143029")
    if face == "nap":
        for q in (-12, 12): d.rectangle([cx + q - 5, y + 2, cx + q + 4, y + 3], fill=c)
        d.rectangle([cx - 3, y + 11, cx + 2, y + 11 + (1 if math.sin(t * 2.4) > 0 else 3)], fill=c)
    elif face == "caught":
        for q in (-12, 12): d.rectangle([cx + q - 6, y - 5, cx + q + 5, y + 6], outline=c, width=2); d.rectangle([cx + q - 1, y, cx + q, y + 1], fill=c)
        d.rectangle([cx - 5, y + 10, cx + 4, y + 15], outline=c, width=2)
    elif face == "smug":
        for q in (-12, 12): d.line([cx + q - 5, y + 3, cx + q, y - 2], fill=c, width=2); d.line([cx + q, y - 2, cx + q + 5, y + 3], fill=c, width=2)
        d.arc([cx - 7, y + 4, cx + 7, y + 14], 20, 160, fill=c, width=2)
    else:
        blink = (t * .37) % 1 < .04; dn = {"type": 2, "phone": 5, "stare": 6}.get(face, 0)
        for q in (-12, 12):
            if blink: d.rectangle([cx + q - 5, y + 2, cx + q + 4, y + 3], fill=c)
            else: d.rectangle([cx + q - 4 + L, y - 4 + dn, cx + q + 3 + L, y + 4 + dn], fill=c); d.rectangle([cx + q - 1 + L, y + dn, cx + q + 1 + L, y + 4 + dn], fill=SCREEN)
        if face == "phone": d.arc([cx - 5, y + 8, cx + 5, y + 14], 20, 160, fill=c, width=1)
        else: d.rectangle([cx - 4, y + 12, cx + 3, y + 13], fill=c)


def dave(d, st, t=0.0, cx=108, keys=0.0, look=0):
    """st: type, nap, phone, face, caught, smug, stare. Drawn in front of the partition, before the desk."""
    SH = "#f4f6ff"
    if st == "face":
        d.rectangle([cx - 24, 194, cx + 24, 216], fill=SH); return
    low = {"nap": 20, "phone": 4, "stare": 6}.get(st, 0); top = 146 + low + (round(math.sin(t * 2.4) * 1.4) if st == "nap" else round(math.sin(t * 24)) if st == "type" and keys else 0)
    d.rectangle([cx - 24, 194, cx + 24, 216], fill=SH); d.rectangle([cx - 4, 190, cx + 4, 196], fill="#8b86a8"); d.polygon([(cx - 3, 196), (cx + 3, 196), (cx + 4, 212), (cx, 216), (cx - 4, 212)], fill=RED)
    head(d, cx, top, st, t, look=look)


def desk(d, st, t=0.0, cx=108, name="DAVE (AI)", keys=0.0):
    d.rectangle([0, 216, W, H], fill="#1f2650"); d.rectangle([0, 216, W, 219], fill="#3d4a80"); [d.point([(x * 9 + y * 5) % W, y], fill="#2b3468") for y in range(224, H, 4) for x in range(24)]; d.rectangle([10, 268, 206, 272], fill="#161b3d")
    d.rectangle([14, 213, 202, 224], fill="#d68a55"); d.rectangle([14, 213, 202, 214], fill="#f0ab78"); d.rectangle([18, 224, 198, 268], fill="#a85f38"); d.rectangle([14, 224, 202, 227], fill="#8a4a2a")
    d.rectangle([66, 236, 150, 252], fill="#1b1838"); text(d, 109, 245, name, SMALL(), YEL, None)
    d.rectangle([164, 203, 176, 216], fill="#7fe0ff"); d.rectangle([176, 206, 180, 212], outline="#7fe0ff"); d.rectangle([24, 209, 50, 216], fill="#f4f1e6"); d.rectangle([26, 205, 52, 209], fill="#e2dcc8"); d.line([28, 212, 46, 212], fill="#a9a289")
    d.rectangle([cx - 27, 215, cx + 27, 222], fill="#3b3f63"); d.rectangle([cx - 27, 215, cx + 27, 215], fill="#5b608c")
    for i in range(12):
        for j in range(2): d.rectangle([cx - 25 + i * 4 + j, 217 + j * 2, cx - 23 + i * 4 + j, 217 + j * 2], fill="#c8cdf0" if not (keys and (i * 7 + j * 3 + int(t * 22)) % 9 == 0) else YEL)
    SH = "#f4f6ff"
    if st in ("type", "caught"):
        for s in (-1, 1): b = round(math.sin(t * 26 + (s > 0) * 3.1) * 2) if keys else 0; d.line([cx + 26 * s, 200, cx + 30 * s, 212, cx + 14 * s, 216 + b], fill=INK, width=8); d.line([cx + 26 * s, 200, cx + 30 * s, 212, cx + 14 * s, 216 + b], fill=SH, width=6); d.rectangle([cx + 14 * s - 4, 213 + b, cx + 14 * s + 4, 219 + b], fill=CREAM, outline=INK)
    elif st == "nap": d.rectangle([cx - 34, 208, cx + 34, 217], fill=SH, outline=INK); d.rectangle([cx - 9, 209, cx + 9, 216], fill=CREAM, outline=INK)
    elif st in ("phone", "stare", "smug"):
        if st == "phone": d.rectangle([cx + 16, 194, cx + 28, 214], fill=INK); d.rectangle([cx + 17, 196, cx + 27, 211], fill="#9fd4ff"); o = int(t * 9) % 12; [d.rectangle([cx + 18, 197 + (k * 5 + o) % 13, cx + 26, 198 + (k * 5 + o) % 13], fill="#ffffff" if k % 2 else "#ff7aa8") for k in range(3)]; d.rectangle([cx + 13, 204, cx + 18, 212], fill=CREAM, outline=INK)
        else: [d.rectangle([cx + 26 * s - 5, 208, cx + 26 * s + 5, 216], fill=CREAM, outline=INK) for s in (-1, 1)]
    elif st == "face":                                                         # the top of a computer, resting on a keyboard
        y = 184 + round(math.sin(t * 2.4) * 1); d.rectangle([cx - 30, y - 1, cx + 30, 219], fill=INK); d.rectangle([cx - 29, y, cx + 29, 218], fill=CREAM); d.rectangle([cx - 29, y, cx + 29, y + 3], fill="#fffaf0"); d.rectangle([cx - 29, 211, cx + 29, 218], fill="#cdc4ab")
        for k in range(7): d.rectangle([cx - 20 + k * 6, y + 9, cx - 18 + k * 6, y + 19], fill="#9a927a")
        d.line([cx, y - 1, cx, y - 7], fill=INK, width=2); d.ellipse([cx - 3, y - 11, cx + 3, y - 6], fill="#8d8455", outline=INK); [d.rectangle([cx + 40 * s - 5, 213, cx + 40 * s + 5, 220], fill=CREAM, outline=INK) for s in (-1, 1)]


def zzz(d, x, y, t):
    for k in range(3):
        u = (t * .55 + k / 3) % 1; d.fontmode = "1"
        if u < .92: d.text((x + 6 * k + 5 * math.sin(u * 5), y - 34 * u), "Z", font=SMALL() if u > .45 else font("PressStart2P", 8), fill="#cfe0ff")


def bubble(d, x, y, s, c="#ffffff", ink=RED, tip=0):
    f = SMALL(); w = max(d.textlength(l, font=f) for l in s.split("\n")); h = 10 * len(s.split("\n")); x = max(w / 2 + 8, min(W - w / 2 - 8, x)); d.rectangle([x - w / 2 - 6, y - 6, x + w / 2 + 5, y + h + 2], fill=INK); d.rectangle([x - w / 2 - 5, y - 5, x + w / 2 + 4, y + h + 1], fill=c)
    if tip: d.polygon([(tip - 4, y + h + 1), (tip + 4, y + h + 1), (tip, y + h + 8)], fill=c)
    text(d, x, y + 3, s, f, ink, None)


def note(img, s, title, u, c=YEL):
    """A sticky note slapped on the screen."""
    k = 1 + max(0, .16 - u) * 5; n = Image.new("RGBA", (196, 104), (0, 0, 0, 0)); d = ImageDraw.Draw(n); d.rectangle([3, 3, 195, 103], fill=(0, 0, 0, 90)); d.rectangle([0, 0, 192, 100], fill=c); d.rectangle([0, 0, 192, 14], fill="#e8b92e"); text(d, 96, 27, title, BIG(), "#a1261f", None); text(d, 96, 54, s, BIG(), INK, None)
    n = n.rotate(3, Image.NEAREST, expand=True).resize((round(201 * k), round(114 * k)), Image.NEAREST); img.paste(n, (108 - n.width // 2, 124 - n.height // 2), n)
