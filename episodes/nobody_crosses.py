"""Roblox short: "Nobody Crosses This Road".   python nobody_crosses.py <folder with data/ and voice/> <blender work folder> [join]

One road nobody has crossed in ten years. Hamada fails, learns, fails better, and gets there. His house is on the other side.
Writes story.json (when things happen; blender/nobody_crosses.py films it). With "join": captions, sound, and the finished video.
Every spoken line comes from episode 1's recordings. What they do not cover is told by signs, faces and silence.
"""
import json, math, os, re, subprocess, sys
from parts import Part, D
from cutter import said
B = os.path.abspath(sys.argv[2]); FPS = 24; E = Part(1); P = E.phrases; SHOTS = []
PC = json.load(open(sys.argv[1] + "/pc/pc.json"))                          # the simulator's own voice (computer_voice.py)


def shot(name, dur=None, say=(), tail=.3, sfx=(), music="lazy", hud=None, notes=(), film=None, cues=None, **k):
    """say: (line, phrase, when); when may be "+0.3", after the last one. notes: (from, to, words) shown where nobody speaks. film: name of the pictures, if another shot already has them."""
    end, V = 0.0, []
    for id, n, w in say:
        t = end + float(w) if isinstance(w, str) else w
        if id.startswith("pc_"): p = PC[id[3:]][n]; V.append(dict(id=id, n=n, file=p["file"], a=p["a"], b=p["b"], t=round(t, 3), text=p["text"], words=[(x, round(t + q - p["a"], 3)) for x, q in p["words"]], end=round(t + p["b0"] - p["a"], 3), g=.9)); end = t + p["b"] - p["a"]; continue
        p = P(id)[n]; V.append(dict(said(p, t), id=id, n=n, words=[(m.group(), round(t + p["chars"][m.start()] - p["a"] - (p.get("lead", 0) if m.start() == 0 else 0), 3)) for m in re.finditer(r"\S+", p["text"])], end=round(t + p["b0"] - p["a"], 3))); end = t + p["b"] - p["a"]
    s = dict(name=name, dur=round(round((dur if dur is not None else end + tail) * FPS) / FPS, 4), voice=V, music=music, hud=hud, notes=list(notes), film=film or name, **k); s["cues"] = {a: (f(s) if callable(f) else f) for a, f in (cues or {}).items()}
    s["sfx"] = [[a, round(f(s) if callable(f) else f, 3), *g] for a, f, *g in sfx]; SHOTS.append(s); return s


word = lambda v, w, plus=0: lambda s: round(next(t for x, t in s["voice"][v]["words"] if w in x) + plus, 3)
done = lambda v, plus=0: lambda s: round(s["voice"][v]["end"] + plus, 3)
steps = lambda a, b, w: [["slap", a + i * math.pi / w, .28] for i in range(int((b - a) * w / math.pi))]      # flip-flops
cars = lambda *t: [["passby", max(0, x - .7), .55] for x in t]

# ---- the opening is the look test
w = P("open")[1]; K = w["chars"][w["text"].index("koshary")] - w["a"]
shot("wave", 1.4167, [("open", 0, .12)], sfx=[["pop", .16, .4]])
shot("want", .9167, [("open", 1, .9167 - K)])
shot("koshary", 1.25, sfx=[["coin", .05, .5]])
shot("road", 1.9583, [("one", 0, .08), ("small", 0, 1.18)], sfx=[["horn", .3, .3]], hush=[[1.15, 99]])
shot("bus", 2.7083, [("prob", 0, .02)], sfx=[["slap", .06, .5], ["microbus", .5, .6], ["crickets", 1.55, .5]], hush=[[0, 99]])
# ---- the road
shot("sign", 2.6, sfx=[["pop", 1.35, .6], ["ding", 1.38, .5], *cars(.9, 2.2)], cues=dict(flip=1.35), quiet=.8)
shot("mayor", 5.0, [("sheep", 1, 2.35)], notes=[(.55, 1.2, "the mayor"), (1.2, 2.25, "tried to cross\nin 2016")], sfx=[["horn", .15, .3], ["slap", 4.05, .9], ["thud", 4.05, .5], ["horn", 4.5, .2], *cars(.72, 2.6, 4.6)], hush=[[.4, 99]], cues=dict(reveal=.45, splat=4.05), quiet=.9)
# ---- the plan
shot("brain", say=[("brain", 0, .08)], tail=.25, sfx=[["pop", word(0, "brain", .05), .8], ["thud", word(0, "brain", .05), .6]], cues=dict(plop=word(0, "brain", .08)), fresh=1, music="main")
shot("point", say=[("brain", 1, .05)], tail=.3, music="main", cues=dict(arm=word(0, "koshary", -.15)))
shot("copies", say=[("roof", 0, .05)], tail=.75, music="main", sfx=[["pop", .55 + .12 * i, .35] for i in range(8)], cues=dict(start=.5))
shot("onebrain", say=[("yard", 2, .05)], tail=.45, music="main")
shot("try1", 4.4, [("brain", 4, .06)], music="main", hud="try 1", cues=dict(hit=done(0, -.02), flop=3.35), sfx=[["bonk", done(0, -.02), 1.0], ["slap", 3.35, .8], *steps(.5, 1.9, 12), *cars(1.9)], hush=[[1.98, 99]])
shot("learn", say=[("yard", 3, .05)], tail=.35, music="lazy", cues=dict(bus=word(0, "bus")), quiet=.6, sfx=[["bonk", word(0, "bus", -.05), .5], *cars(2.13)])
shot("nod", say=[("yard", 4, .05)], tail=.45, music="main", cues=dict(nod=word(0, "learn")), sfx=[["ding", word(0, "something"), .6]], fresh=1)
# ---- the science: somebody pauses the film, and it turns out to be running inside a simulator (render/lab.js)
F = lambda name, i: f"{B}/fr/{name}/{i:03d}.png"
shot("pause", 1.5417, [("pc_science", 0, .52)], music=None, lab=dict(kind="window", film=F("nod", 43)), cues=dict(pause=.44, scene=1.36), sfx=[["scratch", .38, .5], ["tick", .44, .8], ["tick", 1.36, .8]], quiet=.3)
s = shot("live", say=[("pc_sees", 0, .12), ("pc_sees", 1, "+0.12"), ("pc_does", 0, "+0.16"), ("pc_score", 0, "+0.16"), ("pc_score", 1, "+0.14"), ("pc_score", 2, "+0.08")], tail=.5, music="lazy", quiet=.5,
         cues=dict(sees=.12, rays=word(0, "numbers", -.2), does=word(2, "picks", -.5), score=word(3, "Closer"), hit=word(4, "hit", -.02)), sfx=[["bonk", word(4, "hit", -.02), .85], ["buzz", word(5, "minus"), .35]] + [["tick", 4.6 + .2 * i, .12] for i in range(10)])
s["lab"] = dict(kind="live", data="fear_1.bin", who=22)
s = shot("ppo", say=[("pc_ppo", 0, .2), ("pc_means", 0, "+0.16"), ("pc_means", 1, "+0.3")], tail=1.0, music="lazy", quiet=.4, cues=dict(ppo=word(0, "PPO", -.05), update=word(0, "updates"), learn=word(1, "learn", -.1), but=word(2, "but"), play=lambda s: round(s["dur"] - .55, 3)),
         sfx=[["pop", word(0, "PPO"), .6], ["ding", word(0, "updates"), .4], ["pop", word(1, "learn", -.1), .4], ["buzz", word(2, "overreact"), .2]])
s["sfx"].append(["tick", s["cues"]["play"], .8]); s["lab"] = dict(kind="yard", data="yard_1.bin", film=F("try10", 1))
left = SHOTS[-2]["dur"] + SHOTS[-1]["cues"]["play"]; SHOTS[-3]["lab"]["left"] = left + SHOTS[-3]["dur"]; SHOTS[-2]["lab"]["left"] = left; SHOTS[-1]["lab"]["left"] = SHOTS[-1]["cues"]["play"]      # the countdown
shot("try10", 1.75, music="fast", hud="try 10", cues=dict(hit=1.15), sfx=[["horn", .5, .3], ["bonk", 1.15, .9], *steps(.05, 1.1, 13), *cars(1.2)])
shot("try25", 2.6, music="fast", hud="try 25", cues=dict(hit=1.75), sfx=[["horn", 1.3, .35], ["bonk", 1.75, .9], *steps(.05, .6, 12), *cars(1.8)], hush=[[1.75, 99]])
shot("try42", say=[("look", 0, .1), ("zero", 0, "+0.1"), ("fear", 2, "+1.0")], tail=.6, hud="try 42", music="lazy", hush=[[2.0, 99]], sfx=[["crickets", 2.3, .5], ["crickets", 5.0, .4]], fresh=1)
shot("optimum", say=[("pc_optimum", 0, .25), ("pc_optimum", 1, "+0.3")], tail=.9, music="lazy", quiet=.4, fresh=1, lab=dict(kind="hills"), cues=dict(hill=word(1, "a", -.12), name=word(1, "local", -.05)), sfx=[["pop", word(1, "local", -.05), .5], ["dum", word(1, "a", -.12), .5]])
# ---- the bribe, and the real attempt
shot("fortune", say=[("worth", 0, .05)], tail=.35, music="main", fresh=1, card=dict(kind="points", at=.45), sfx=[["coin", .3 + .17 * i, .4] for i in range(10)])
shot("hungry", 1.15, music="tense", cues=dict(look=.3), sfx=[["dum", .3, .8]], fresh=1)
shot("step", 2.7, [("prize", 1, .25)], music="tense", hud="try 120", cues=dict(bus=1.35), sfx=[["microbus", 1.0, .45], *cars(1.4), *steps(2.05, 2.7, 11)], quiet=1.0)
shot("lanes", 3.0, music="tense", sfx=[["horn", .5, .25], ["horn", 1.7, .3], *steps(.02, .45, 14), *steps(1.1, 1.85, 14), *steps(2.55, 3.0, 14), *cars(.78, 1.5, 2.12, 2.75)], quiet=1.1)
shot("hello", 2.0, music="tense", cues=dict(tip=.75), sfx=[["ding", .8, .4], *steps(.05, 2.0, 11)], quiet=.9)
shot("last", 2.5, music="tense", cues=dict(jump=1.75), sfx=[["horn", .5, .4], ["slap", 2.2, .5], *steps(1.0, 1.7, 15), *cars(.75, 1.75, 2.15)], quiet=1.1)
shot("zero", 2.3, [("yes", 0, .5)], music="fast", fresh=1, card=dict(kind="curve", at=.45), cues=dict(flip=.3), sfx=[["pop", .3, .7], ["ulu", .45, .7], ["crowd", .5, .6]])
# ---- the small problem
shot("eat", say=[("home", 0, 1.35)], tail=.45, music="lazy", fresh=1, cues=dict(stop=1.05), hush=[[1.05, 99]])
shot("home", say=[("home", 1, .35)], tail=1.0, music=None, quiet=1.2, sfx=[["horn", 1.9, .3]])
shot("lane3", 3.3, music=None, hud="try 121", quiet=1.0, cues=dict(splat=2.2), sfx=[["horn", .5, .25], ["slap", 2.2, .9], ["thud", 2.2, .5], *cars(.72, 1.35)], black=2.95)

at = 0
for s in SHOTS: s["at"] = round(at, 4); at += s["dur"]
if "join" not in sys.argv: json.dump(SHOTS, open(B + "/story.json", "w"), indent=0)
KEY = ("koshary", "brain", "thousand", "one", "bus", "fortune", "Yes", "thirty-one", "PPO", "minus", "twelve", "local", "optimum")                                  # these words come in yellow
caps = []                                                                                                # (words, from, to, size)
for s in SHOTS:
    L = [(x, t, v["end"] + .1, "#8dffb8" if v["id"].startswith("pc_") else "white") for v in s["voice"] for x, t in v["words"]]      # the simulator talks in green
    for i, (x, t, e, c) in enumerate(L): caps.append((x.strip(".,!:"), s["at"] + t, s["at"] + (min(L[i + 1][1], e) if i + 1 < len(L) else e), 104, c))
    caps += [(x, s["at"] + a, s["at"] + b, 78, "white") for a, b, x in s["notes"]]


def card(d, s, t, font):
    """Two small windows from the simulator, over the story: the points that changed, and what the real run did next. Numbers from sim/cross.py and its logs."""
    c = s["card"]; u = min(1, max(0, (t - c["at"]) / .2)); pop = 1 + .10 * math.sin(math.pi * u)
    if t < .08: return
    if c["kind"] == "points":                                                                            # the "fear" rules, then the "final" rules
        d.rounded_rectangle([90, 200, 990, 560], 34, fill="#1b1d21", outline="#4a4e57", width=5); d.text((130, 252), "points", font=font(40), anchor="lm", fill="#8b919b")
        for y, name, a, b, col in ((348, "koshary", "+5", "+10", "#ffd83d"), (478, "getting hit", "-12", "-5", "#ff6a5e")):
            d.text((130, y), name, font=font(66), anchor="lm", fill="white"); d.text((640, y), a, font=font(62), anchor="mm", fill="#6d737d"); w = d.textlength(a, font=font(62)) / 2 + 8; u and d.line([640 - w, y + 4, 640 - w + 2 * w * u, y + 4], fill="#6d737d", width=8)
            u and d.text((850, y), b, font=font(92 * pop), anchor="mm", fill=col)
    else:
        L = json.load(open(sys.argv[1] + "/lab.json"))["final"]; X = lambda i: 110 + 560 * i / (len(L) - 1); Y = lambda v: 560 - 250 * v; n = (len(L) - 1) * min(1, max(0, (t - .15) / 1.1)); d.rounded_rectangle([60, 190, 1020, 610], 34, fill="#1b1d21", outline="#4a4e57", width=5); d.text((100, 242), "the real training run", font=font(40), anchor="lm", fill="#aeb4bd")
        for k, col, name in (("hit", "#ff5a4d", "got hit"), ("crossed", "#6dff9a", "got koshary")):
            P = [(X(i), Y(L[i][k])) for i in range(int(n) + 1)]; f = int(n); g = min(f + 1, len(L) - 1); v = L[f][k] + (L[g][k] - L[f][k]) * (n - f); P.append((X(n), Y(v))); d.line(P, fill=col, width=10, joint="curve"); d.ellipse([P[-1][0] - 13, P[-1][1] - 13, P[-1][0] + 13, P[-1][1] + 13], fill=col); y = 330 if k == "crossed" else 480
            d.text((715, y), f"{round(100 * v)}%", font=font(72), anchor="lm", fill=col); d.text((715, y + 56), name, font=font(40), anchor="lm", fill=col)


def frames(s):
    """One shot: the pictures, enlarged, with the word being said and the number of the try."""
    from PIL import Image, ImageDraw, ImageFont
    font = lambda z: ImageFont.truetype(B + "/mont.ttf", round(z)); n, first = round(s["dur"] * FPS), round(s["at"] * FPS); miss = 0
    for i in range(n):
        f = f"{B}/fr/{s['film']}/{i + 1:03d}.png"; t = i / FPS
        if not os.path.exists(f): miss += 1; continue
        im = Image.open(f).convert("RGB").resize((1080, 1920), Image.LANCZOS) if t < s.get("black", 99) else Image.new("RGB", (1080, 1920)); d = ImageDraw.Draw(im); T = s["at"] + t; q = next((c for c in caps if c[1] <= T + .02 < c[2]), None)
        if q and t < s.get("black", 99): k = 1.14 if T - q[1] < .03 else 1; z = q[3] * k; d.multiline_text((540, 1330), q[0], font=font(z), anchor="mm", align="center", spacing=6, fill="#ffd83d" if q[0] in KEY else q[4], stroke_width=round(z / 8), stroke_fill="#0d0b0a")
        if s["hud"] and t < s.get("black", 99): k = 1.16 if i < 2 else 1.06 if i < 4 else 1; F = font(76 * k); w = d.textlength(s["hud"], font=F) / 2 + 44 * k; d.rounded_rectangle([540 - w, 300 - 62 * k, 540 + w, 300 + 62 * k], 34, fill="#0d0b0a"); d.text((540, 300), s["hud"], font=F, anchor="mm", fill="#ffd83d")
        if s.get("card") and t < s.get("black", 99): card(d, s, t, font)
        im.save(f"{B}/cap/{first + i + 1:04d}.jpg", quality=95)
    return s["name"], n, miss


if __name__ == "__main__" and "join" not in sys.argv:
    for s in SHOTS: print(f"{s['name']:9s}{s['at']:6.2f} {s['dur']:5.2f}  {s['cues']} ", " | ".join(f"{v['t']:.2f}-{v['end']:.2f} {v['text']}" for v in s["voice"]))
    print(f"{at:.1f} s, {round(at * FPS)} frames, {sum(len(v['words']) for s in SHOTS for v in s['voice'])} words")
elif __name__ == "__main__":
    from multiprocessing import Pool
    only = sys.argv[sys.argv.index("join") + 1:]; os.makedirs(B + "/cap", exist_ok=True); json.dump([dict(s, text=[]) for s in SHOTS], open(B + "/story_sound.json", "w"))
    with Pool(4) as p:
        for name, n, miss in p.imap(frames, [s for s in SHOTS if not only or s["name"] in only]): miss and print(name, miss, "of", n, "frames missing")
