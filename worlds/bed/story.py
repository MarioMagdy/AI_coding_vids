"""The film to the second: python story.py <voices folder> <out.json> [--hook five|asleep|lawyer|none]

A line starts a moment after the one before it (gap), or at a time of the shot (at). The rest of a shot can wait for a line: any number below may be a function of the lines. voices folder: one .wav per line and voice.json with the words (pick.py)."""
import json, os, sys
import voices
FPS = 24; LOOP = 66; VISEME = dict(a="aa", e="E", i="I", y="I", o="O", u="U", w="U", m="PP", p="PP", b="PP", f="FF", v="FF", t="DD", d="DD", n="nn", l="nn", s="SS", z="SS", c="SS", r="RR", k="kk", g="kk", h="E", j="CH")
def me(k, gap=.12, cap=None, **o): return dict(who="me", id=k, gap=gap, cap=cap if cap is not None else voices.ME[k][0], **o)
def br(k, gap, cap, **o): return dict(who="brain", id=k, gap=gap, cap=cap, **o)
def mu(k, gap, cap, **o): return dict(who="mum", id=k, gap=gap, cap=cap, **o)
def mm(k="mm1", gap=.35, **o): return dict(who="dennis", id=k, gap=gap, cap="Mm-hm.", **o)
ON = {2: "b_feet b_flat b_wheels b_four b_seven h_brain b_none b_kept five feet_land up_again soup flipflop", 3: "small walk rise hall hall4 toe mum_door one_eye what_pay and_you working", 4: "face job feet_reveal on_floor training"}          # only every second, third or fourth picture is drawn, except where something is `fast`; finish.py makes the ones in between
ON = {n: k for k, v in ON.items() for n in v.split()}
X = lambda name, say=(), **o: dict(name=name, say=list(say), **({"on": ON[name]} if name in ON else {}), **({"fast": FAST[name]} if name in FAST else {}), **o)
TAKES = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/saved/take.json"))
def share(run, sec, start=0., rate=1., every=.14, dur=6.):
    """The real number from the simulation, all through a shot: from this second of the run, starting at this second of the shot."""
    S = TAKES[run]["share"]; out = [(0, S[min(len(S) - 1, int(sec * 50))])]; u = 0.
    while u < dur:
        v = S[min(len(S) - 1, int((sec + u * rate) * 50))]
        if v != out[-1][1]: out.append((start + u, v))
        u += every
    return out
FAST = dict(five=[(0, .75), (1.80, 2.10), (2.62, 3.70)],
            feet_land=[(0, 2.2)],
            small=lambda L: [(L["m_point"][1] - .55 + .35, L["m_point"][1] - .55 + 1.7)],
            soup=lambda L: [(L["m_no"][1] - .25 + .9, L["m_no"][1] - .25 + 2.6)],
            hall=lambda L: [(1.4, 1.9), (L["again"] + .65, L["again"] + 1.05)],
            hall4=[(.9, 1.4)],
            up_again=[(0, 1.0)])
KEEP = "And how much of the bed|can we keep?"

# the end of the alarm clock shot. The other two hooks need it: "he can't either" only works after "I can't get out of bed"
CANT = X("h_cant", [me("m_cant", at=1.32)], src="five", first=57, tail=.12, fx=[(.05, "alarm", .55, .35), (.40, "slap", .6), (.62, "rustle", .5), (.72, "buried", .5, 2.0)])
HOOKS = dict(
    five=[X("five", [me("m_five", at=.80), me("m_five2", at=2.12), me("m_cant", at=3.70)], tail=.12, fx=[(0, "alarm", .55, .62), (.24, "tap", .5), (.30, "glass", .5), (.62, "slap", .9), (1.65, "alarm", .55, .30), (1.95, "slap", .9), (2.43, "alarm", .55, .35), (2.78, "slap", .5), (3.0, "rustle", .5), (3.10, "buried", .5, 2.2)]),
          X("feet_land", [me("m_built", at=.10), me("m_up", at=lambda L: L["land"] + .22)], wait=.75, marks=dict(land=1.93), tail=.25, music=[(.2, 9, "angels", .30)], fx=[(1.93, "pat", .9), (2.03, "pat", .8)]),
          X("feet_reveal", [me("m_hisfeet", at=1.95, cap="...His FEET are up.")], loop=0, tail=.45, fx=[(0, "stop", .5)], snore=.9)],
    asleep=[X("h_pull", [me("m_asleep", at=.25), me("m_work", gap=.35, cap="He's also on his way|to work.")], src="rise", first=20, tail=.1, fx=[(.0, "squeaks", .45, 3)], snore=.6),
            X("h_bonk", [me("m_explain", at=1.55)], src="hall", first=12, tail=.35, fx=[(1.06, "bonk", 1)], hits=[(1.06, .8)], snore=.6), CANT,
            X("h_man", [me("m_built", at=.12, cap="So I built|a man who can.")], src="job", loop=0, tail=.3, snore=.8)],
    lawyer=[X("h_brain", [me("m_lawyer", at=.15, cap="There's a small lawyer|in your head."), me("m_before", gap=.25, cap="He wakes up|before you do.")], film="b_seven", up=lambda L: L["m_before"][0] - .1, tail=.0, music=[(0, 9, "bass", .28)]),
            X("b_seven", [br("seven", 0, "Seven o'clock.", at=.15), br("objection", .55, "Objection.")], tail=.45, music=[(0, 9, "bass", .28)]),
            CANT, X("h_built", [me("m_beat", at=.15, cap="I wanted to beat him.|So I built my own.")], src="job", loop=0, tail=.3, snore=.8)], none=[])

FILM = [
    X("face", [me("m_dennis", at=.25, cap="This is Dennis.|He's an AI."), me("m_either", .65)], loop=0, tail=.35, snore=.75),
    X("job", [me("m_job", at=.15), me("m_all1", .30), me("m_through", .22), me("m_nine1", .22)], loop=0, tail=.75, clock=[(0, "7:00")], bed=[(.35, 100)], fx=[(.05, "tick", .4)], snore=.5),
    X("training", [me("m_rl", at=.35, cap="This is reinforcement|learning."), me("m_tries", .18, cap="He tries things.|What pays, he does again.")], loop=0, tail=1.1, snore=0, music=[(0, 9, "choir", .5)]),
    X("toe", [me("m_try", at=1.95, cap="He does have to|TRY things.")], dur=3.7, labels=[(.05, 9, "try 819")], fx=[(1.1, "toe", .5), (1.52, "toe", .35)], snore=.7),
    # rule one
    X("small", [me("m_small", at=.15), me("m_point", .15, cap="One point|for every foot|on the floor.")], go=lambda L: L["m_point"][1] - .55, tail=2.3, labels=[(.05, 9, "rule 1: feet")], bed=lambda q: share("feet", .10, q["go"]), fx=lambda q: [(q["go"] + 1.10, "pat", .8), (q["go"] + 1.12, "point", .7), (q["go"] + 1.34, "point2", .7)], snore=.6),
    X("b_feet", [br("two_feet", 0, "Two feet.|On the floor.", at=.45), br("keep1", .35, KEEP), br("most", .95, "Most of it."), br("lovely1", .55, "Lovely.")], tail=.55, music=[(0, 20, "bass", .28)], snore=.22),
    X("mm_face", [mm(at=.45)], src="face", loop=0, first=10, tail=.55, snore=0),
    # rule two
    X("soup", [me("m_no", at=.10, cap="No. ALL of you.|Out of the bed."), me("m_zero", at=lambda L: L["thump"] + .35, cap="Zero! He's out!|He's out of b-")], go=lambda L: L["m_no"][1] - .25, marks=dict(thump=lambda L: L["m_no"][1] - .25 + 2.08), tail=.0, labels=[(.05, 9, "rule 2: all of him")], bed=lambda q: share("up", 0, q["go"]), fx=lambda q: [(q["go"] + .7, "slide", .5), (q["go"] + 2.05, "thump", 1), (q["go"] + 2.45, "thump", .5)], hits=lambda q: [(q["go"] + 2.05, .5)], snore=0),
    X("on_floor", [me("m_name", at=1.75), me("m_floor", .45)], loop=0, tail=.45, bed=[(0, 0)], snore=.9),
    X("b_flat", [br("keep2", 0, KEEP, at=.30), br("none2", .85, "None."), br("flat", .80, "Is there anything else...|flat?")], tail=.45, music=[(0, 20, "bass", .28)], snore=.22),
    X("mm_floor", [mm("mm2", at=.35)], src="on_floor", loop=0, first=10, tail=.5, snore=0, bed=[(0, 0)]),
    # rule three
    X("door", [me("m_door", at=.10, cap="The DOOR, Dennis!|Points for the DOOR!"), me("m_fall", .18, cap="And if you fall over,|you start again!")], src="job", loop=0, tail=.25, clock=[(0, "8:31")], bed=[(0, 100)], labels=[(.05, 9, "rule 3: the door")], fx=[(0, "tick", .5)], snore=.5),
    X("walk", [me("m_walk", at=1.55), me("m_walk2", .35), me("m_what", at=5.2)], dur=lambda L: L["m_what"][1] + .05, bed=[(0, None)], snore=.35, steps=1),
    X("rise", [], dur=3.3, snore=.6, fx=[(0, "squeaks", .5, 3.3)], bed=share("door_slow", 3.0, rate=.55)),
    X("b_wheels", [br("todoor", 0, "To the door.|Without falling.", at=.35), br("keep3", .30, KEEP), br("oh", .85, "Oh."), br("wheels", .55, "It has WHEELS.")], tail=.75, music=[(0, 20, "bass", .28)], snore=.22),
    X("hall", [me("m_fit", at=.12, cap="It won't fit, Dennis."), me("m_okay", at=3.35, cap="Okay."), me("m_ninety", .35, cap="Ninety-one percent|of him is out."), me("m_ninep", at=lambda L: L["again"] + 1.75, cap="The other nine percent|is asleep.")], marks=dict(bonk=1.58, again=lambda L: L["m_ninety"][1] + .10), again=lambda L: L["again"], tail=.35, bed=share("door_slow", 3.5), fx=lambda q: [(0, "squeaks", .5, 1.5), (1.58, "bonk", 1), (q["again"] + .87, "bonk", .8)], hits=lambda q: [(1.58, .9), (q["again"] + .87, .6)], snore=.55),
    # the offer
    X("fine", [me("m_fine", at=.15, cap="Fine! FOUR times|the points!")], src="hall", first=lambda L: -1, loop=1, tail=.15, clock=[(0, "8:52")], bed=[(0, 9)], fx=[(0, "tick", .5)], snore=.5),
    X("b_four", [br("four", 0, "Four times. Wonderful.", at=.45), br("keep4", .45, KEEP), br("same", 1.0, "The same."), br("lovely4", .50, "Lovely.")], tail=.5, music=[(0, 20, "bass", .28)], snore=.22),
    X("hall4", [me("m_three", at=3.55, cap="...He's three hundredths|of a second faster."), mm(gap=.55)], film="hall", run="door_x4", **{"from": 1.30, "till": 3.9}, marks=dict(bonk=1.08), tail=.45, bed=share("door_x4", 1.30), labels=[(.0, 9, "watch")], fx=[(0, "squeaks", .6, 1.0), (1.08, "bonk", 1), (1.95, "point", .5)], hits=[(1.08, .9)], snore=.55),
    # my mother
    X("flipflop", [me("m_ohno", at=2.35)], tail=.3, clock=[(0, "8:57")], bed=[(0, 100)], fx=[(.14, "flip", .9), (.69, "flop", .9), (1.24, "flip", .9), (1.79, "flop", .9)], snore=.35),
    X("mum_door", [mu("noon", 0, "It's almost noon.", at=1.55)], tail=1.15, fx=[(.0, "door", .6), (.5, "tock", .5), (1.0, "tock", .5)], quiet=1),
    X("one_eye", dur=1.85, fx=[(.0, "tock", .4), (.55, "eye", .6)], quiet=1),
    X("b_none", [br("keep6", 0, "And how much of the bed|can we k-", at=.12), br("none6", 0, "None.", at=lambda L: L["snap"] + 1.25), br("none_bed", .55, "None of the bed.")], marks=dict(snap=lambda L: L["keep6"][1] - .10), snap=lambda L: L["snap"], tail=.35, fx=lambda q: [(q["snap"], "blind", .9), (q["snap"] + .35, "heart", .8), (q["snap"] + 1.0, "heart", .8)], quiet=1),
    X("escape", dur=2.75, fx=[(.0, "skid", .7), (.42, "thump", .7), (.85, "thump", .6), (1.22, "whoosh", .8), (1.66, "smack", .8), (1.95, "faraway", .8)], bed=share("mum", 2.75), clock=[(0, "8:57"), (1.9, "8:58")], quiet=1, hits=[(1.66, .3)]),
    X("what_pay", [me("m_stand", at=1.25, cap="He didn't even|stand up."), me("m_pay", .50, cap="What did you|PAY him?"), mu("pay", .75, "Pay?")], pay=lambda L: L["pay"][0], tail=.85, bed=[(0, 0)], quiet=1),
    X("b_kept", [me("m_kept", at=.25, cap="I kept making|the door better."), me("m_she", .55, cap="She just made|the bed worse.")], drop=lambda L: L["m_she"][0] + .25, tail=1.0, fx=lambda q: [(q["drop"], "fall", .9)], hits=lambda q: [(q["drop"] + .55, .5)], quiet=1),
    X("and_you", [mu("and_you", 0, "And you?", at=2.05)], tail=.45, quiet=1, fx=[(.4, "tock", .4), (1.2, "tock", .4)], clock=[(0, "8:58")]),
    X("working", [me("m_working", at=.85)], **{"raise": lambda L: L["m_working"][1] + .55}, tail=1.35, bed=[(0, 100)], who="me", clock=lambda q: [(0, "8:58"), (q["raise"] + .15, "8:59")], fx=lambda q: [(q["raise"] + .05, "whoosh", .6)], quiet=1),
    X("up_again", [me("m_imup", at=.05)], rate=1.9, film="up_again", dur=1.75, fx=[(.72, "pat", .9), (.80, "pat", .8)], quiet=1),
    X("black", dur=1.9, snore=1)]


def build(folder, hook):
    V = json.load(open(folder + "/voice.json")); t = 0.; J = dict(shots=[], say=[], fx=[], hits=[], music=[], labels=[], clock=[], bed=[], snore=[], quiet=[])
    for x in HOOKS[hook] + FILM:
        x = dict(x); L = {k: v for k, v in x.get("marks", {}).items() if not callable(v)}; u = 0.; later = {k: v for k, v in x.get("marks", {}).items() if callable(v)}
        def settle():
            for k, v in list(later.items()):
                try: L[k] = v(L); del later[k]
                except KeyError: pass
        settle()
        for l in x["say"]:
            v = V[l["id"]]; sp = l.get("sp", v.get("sp", 1)); d = v["dur"] / sp; a = l.get("at"); a = a(L) if callable(a) else a; a = u + l["gap"] if a is None else a; L[l["id"]] = (a, a + d); u = a + d; settle(); lips = []
            for w0, w1, w in v["words"]:
                c = [k for k in w.lower() if k in VISEME]; n = max(1, len(c)); lips += [(round(t + a + (w0 + (w1 - w0) * i / n) / sp, 3), round(t + a + (w0 + (w1 - w0) * (i + 1) / n) / sp, 3), VISEME[k]) for i, k in enumerate(c)]
            J["say"].append(dict(who=l["who"], id=l["id"], t=round(t + a, 3), end=round(t + a + d, 3), wav=v["wav"], sp=sp, words=l["cap"], lips=lips if l["who"] in ("brain", "mum") else [], words_at=[(round(t + a + p / sp, 3), round(t + a + q / sp, 3), w) for p, q, w in v["words"]], loud=[(round(t + a + p / sp, 3), g) for p, g in v["loud"]]))
        q = {}
        for k in x:
            if k in ("say", "marks", "tail", "music", "fx", "hits", "labels", "clock", "bed", "dur"): continue
            q[k] = x[k](L) if callable(x[k]) else x[k]
        dur = x.get("dur"); dur = dur(L) if callable(dur) else dur; dur = u + x.get("tail", .3) if dur is None else dur; dur = round(dur * FPS) / FPS
        q.update(a=round(t, 4), b=round(t + dur, 4)); J["shots"].append(q); g = lambda k: x[k](q) if callable(x.get(k)) else x.get(k, []); clip = lambda r: round(t + min(r, dur), 3)
        J["fx"] += [(round(t + r[0], 3), *r[1:]) for r in g("fx")]; J["hits"] += [(round(t + a, 3), h) for a, h in g("hits")]; J["music"] += [(clip(a), clip(b), k, v) for a, b, k, v in g("music")]; J["labels"] += [(clip(a), clip(b), s) for a, b, s in g("labels")]; J["clock"] += [(clip(a), s) for a, s in g("clock")]; J["bed"] += [(clip(a), n) for a, n in g("bed")]
        if x.get("snore"): J["snore"].append((round(t, 3), round(t + dur, 3), x["snore"]))
        if x.get("quiet"): J["quiet"].append((round(t, 3), round(t + dur, 3)))
        t += dur
    J["end"] = round(t, 4); return J


if __name__ == "__main__":
    hook = sys.argv[sys.argv.index("--hook") + 1] if "--hook" in sys.argv else "five"; J = build(sys.argv[1], hook); json.dump(J, open(sys.argv[2], "w"), indent=0)
    for q in J["shots"]: print(f"{q['a']:7.2f}  {q['b'] - q['a']:5.2f}  {q['name']:12s}", " / ".join(f"{s['t'] - q['a']:.2f} {s['id']}" for s in J["say"] if q["a"] <= s["t"] < q["b"]))
    print("length", J["end"])
