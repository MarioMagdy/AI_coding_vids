"""The Roblox version, as a vertical reel. Everything on the street is played by brains trained in Roblox's own language.

python roblox_reel.py <folder with voice/ and data/> <folder with final.json and fear.json>  ->  reel_roblox.json
Films the scenes first (roblox/tools/film.luau, needs lune), then cuts them. Draw with render/roblox.mjs.
"""
import json, os, subprocess, sys
import reels
from reels import Reel, T, RED, YEL, GRN
D, BR = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENES = dict(
    rb_intro=dict(rule="fear", batch=40, seconds=6, seed=21, each=1, noise=False),
    rb_first=dict(rule="fear", batch=1, seconds=8, seed=3),
    rb_leave=dict(rule="fear", batch=20, seconds=15, seed=1),
    rb_afk=dict(rule="fear", batch=40, seconds=10, seed=8),
    rb_try=dict(rule="final", batch=20, seconds=12, seed=5),
    rb_win=dict(rule="final", batch=120, seconds=12, seed=8),
    rb_home=dict(rule="fear", batch=40, seconds=6, seed=21, each=1, noise=False, stand=[["Hamada_01", 14.0, 3.4, 3.1416]]),
)


def film(names):
    w = D + "/rbwork"; os.makedirs(w, exist_ok=True); subprocess.run([sys.executable, HERE + "/roblox/tools/lune.py", w], check=True); jobs = []
    for n in names:
        q = dict(SCENES[n]); q.update(name=n, brains=f"{BR}/{q.pop('rule')}.json"); json.dump(q, open(f"{w}/{n}.shot.json", "w"))
        jobs.append(subprocess.Popen([os.environ.get("LUNE", "lune"), "run", f"{w}/code/film.luau", f"{w}/{n}.shot.json", D + "/data"], cwd=w))
    assert not any(j.wait() for j in jobs), "a scene could not be filmed"


def noises(name, t0, dur, loud=1.0):
    """Sounds for what really happens in the scene: an oof for every oof, a coin for every koshary."""
    out, last = [], -9
    for e in json.load(open(f"{D}/data/{name}.json"))["events"]:
        t = e["t"] - t0
        if not 0 <= t < dur - .1: continue
        if e["kind"] == "oof" and t - last > .1: out += [["oof", t, .6 * loud], ["bonk", t, .4 * loud]]; last = t
        if e["kind"] == "won": out.append(["coin", t, .4 * loud])
        if e["kind"] == "left": out.append(["pop", t, .5 * loud])
    return out


def cut():
    E = Reel(); X = dict(tags=True, chat=False, board=False)
    def S(name, film, dur=None, t0=0, loud=1.0, sfx=(), **k):
        s = E.shot(name, dur, wide=1, film=film, t0=t0, sfx=(lambda e: noises(film, t0, 60, loud) + list(sfx(e) if callable(sfx) else sfx)), **k); s["sfx"] = [q for q in s["sfx"] if q[1] < s["dur"]]; return s
    S("hamada", "rb_intro", t0=.5, say=[("open", 0, .1), ("open", 1, "+0.15")], tail=.2, **X, clear=7, fov=40, cam=dict(follow=0, pos=[3.6, .3, 1.0], at=[0, .05, .72]), music="lazy", quiet=.3, city=.4, text=[T(-.3, "AI LEARNS TO", y=215, size=58), T(-.3, "CROSS THE STREET\nIN CAIRO", y=310, size=72, c=YEL), T(-.3, "(IN ROBLOX)", y=405, size=50)])
    P = E.phrases("brain"); HIT = .1 + P[4]["b0"] - P[4]["a"] - .03; first = next(e["t"] for e in json.load(open(D + "/data/rb_first.json"))["events"] if e["kind"] == "oof")
    S("first", "rb_first", round(HIT + 3.4, 2), t0=round(max(0, first - HIT), 3), say=[("brain", 4, .1)], clear=5.5, fov=60, count=1, cam=dict(pos=[9.2, -5.5, 3.2], at=[1.0, .8, 1.0]), music="main", hush=[[HIT, 99]])
    S("judges", "rb_intro", t0=1, say=[("judges", 0, .3), ("judges", 1, "+0.2"), ("judges", 2, "+0.3")], tail=.5, **{**X, "tags": False}, scores=[9, 8, 2], cards=lambda e: [e.t("judges", 0, plus=-.12), e.t("judges", 1, plus=-.12), e.t("judges", 2, "two", -.12)], clear=9, fov=62, cam=dict(pos=[3.5, 5.6, 1.5], at=[-2.6, 5.6, 1.12]), quiet=.2, city=.4,
      sfx=lambda e: [["pop", e.t("judges", 0, plus=-.1), .5], ["pop", e.t("judges", 1, plus=-.1), .5], ["pop", e.t("judges", 2, "two", -.1), .5]])
    S("leave", "rb_leave", say=[("fear", 0, .1)], tail=4.2, t0=5.2, clear=5, fov=56, count=20, cam=dict(keys=[[0, [4.4, -10.4, 3.0], [-1.4, 0, .8]], [9.5, [2.8, -9.4, 2.4], [-1.8, 0, .8]]]), music="main", hush=[[5.4, 99]],
      text=[T(.2, "RULE 1", y=520, size=66, c=YEL), T(.9, "GETTING HIT: -12 POINTS", y=585, size=46), T(6.0, "THEY LEFT THE GAME.", y=930, size=70, c=RED)])
    S("afk", "rb_afk", say=[("fear", 2, 1.7), ("fear", 3, "+0.6")], tail=.7, clear=8, fov=56, count=40, cam=dict(keys=[[0, [2.6, -9.2, 2.0], [-.8, 0, .95]], [8, [2.0, -7.2, 1.5], [-.9, 0, .95]]]), music="lazy", hush=[[1.5, 99]],
      text=[T(.3, "HIT: 0", y=520, size=66, c=GRN), T(1.6, "CROSSED: 0", y=600, size=66, c=RED)], sfx=[["crickets", 1.6, .5]], extra=[dict(t=.6, kind="chat", name="Hamada_mom", text="brb 4 years")])
    S("try", "rb_try", 6.3, say=[("prize", 1, 1.6)], t0=5.0, clear=4, fov=58, count=20, cam=dict(keys=[[0, [14.6, -8.6, 3.6], [7.0, 1.4, .6]], [6, [14.4, -7.0, 2.8], [9.6, 1.2, .6]]]), music="tense")
    won = next(e["t"] for e in json.load(open(D + "/data/rb_win.json"))["events"] if e["kind"] == "won") - 2.4
    S("win", "rb_win", 8.6, t0=2.4, clear=6.5, fov=58, count=120, cam=dict(keys=[[0, [14.8, -8.4, 4.6], [6.0, 1.2, .2]], [4, [15.0, -7.4, 3.2], [10.0, 1.0, .5]], [8.6, [14.9, -6.0, 2.2], [13.2, 1.0, .9]]]), music="fast", text=[T(.3, "100 BATCHES LATER", y=640, size=60, end=2.4), T(won, "KOSHARY!", y=930, size=120, c=YEL)], sfx=[["ulu", won, .6], ["crowd", won + .2, .4]])
    S("home", "rb_home", 5.6, say=[("home", 0, .3), ("home", 1, "+0.5")], clear=3.5, onlyextra=True, fov=60, cam=dict(pos=[16.1, 3.9, 1.95], at=[6, 3.3, .7]), board=False, chatrows=3, music=None, quiet=1.3, black=4.9, extra=[dict(t=.2, kind="chat", name="Hamada_01", text="ez"), dict(t=2.4, kind="chat", name="Hamada_01", text="ok how do i get back")], sfx=[["pop", 2.4, .4], ["bonk", 5.0, .9], ["oof", 5.02, .8]])
    for s in E.shots: s["size"] = [1080, 1920]
    return E


if __name__ == "__main__":
    want = [n for n in SCENES if not sys.argv[3:] or n in sys.argv[3:]]
    if sys.argv[3:] != ["cut"]: film(want)
    cut().save(D + "/reel_roblox.json")
