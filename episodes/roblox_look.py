"""Sound and captions for the Roblox look test (pictures: blender/look_test.py).   python roblox_look.py <folder with data/ and voice/> <blender work folder>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from parts import Part, D
B = sys.argv[2]; FPS = 24; DUR = dict(wave=1.42, want=.92, koshary=1.25, road=1.95, bus=2.7)
E = Part(1); P = E.phrases; w = P("open")[1]; K = w["chars"][w["text"].index("koshary")] - w["a"]             # where "koshary" starts inside the sentence
V = [("wave", P("open")[0], .12), ("want", w, DUR["want"] - K), ("road", P("one")[0], .08), ("road", P("small")[0], 1.18), ("bus", P("prob")[0], .02)]
at, t = {}, 0
for k, d in DUR.items(): at[k] = t; t += round(d * FPS) / FPS
total = t; voice = [dict(file=p["file"], a=p["a"], b=p["b"], t=round(at[s] + q, 3), text=p["text"]) for s, p, q in V]; words = []
for (s, p, q) in V:
    import re
    M = list(re.finditer(r"\S+", p["text"]))
    for i, m in enumerate(M): words.append((m.group().strip(".,"), at[s] + q + p["chars"][m.start()] - p["a"], at[s] + q + (p["chars"][M[i + 1].start()] if i + 1 < len(M) else p["b0"] + .12) - p["a"]))
if __name__ == "__main__":
    print("'koshary' starts", round(at["want"] + DUR["want"], 2)); print([(a, round(b, 2), round(c, 2)) for a, b, c in words])
    ed = [dict(name="look", dur=round(total, 3), voice=voice, music="lazy", quiet=1.0, hush=[[at["road"] + 1.15, 99]], text=[], sfx=[["pop", .16, .4], ["coin", at["koshary"] + .05, .5], ["horn", at["road"] + .3, .3], ["microbus", at["bus"] + .5, .6], ["slap", at["bus"] + .06, .5], ["crickets", at["bus"] + 1.55, .5]])]
    json.dump(ed, open(B + "/look.json", "w")); F = ImageFont.truetype(B + "/mont.ttf", 104); os.makedirs(B + "/cap", exist_ok=True); n = 0; miss = 0
    for k, d in DUR.items():
        for i in range(1, round(d * FPS) + 1):
            f = f"{B}/fr/{k}/{i:03d}.png"
            if not os.path.exists(f): miss += 1; continue
            im = Image.open(f).convert("RGB").resize((1080, 1920), Image.LANCZOS); t = at[k] + (i - 1) / FPS; q = next((x for x, a, b in words if a <= t + .02 < b), None)
            if q: ImageDraw.Draw(im).text((540, 1330), q, font=F, anchor="mm", fill="white", stroke_width=13, stroke_fill="#0d0b0a")
            n += 1; im.save(f"{B}/cap/{n:04d}.jpg", quality=95)
    print(n, "frames,", miss, "missing")
