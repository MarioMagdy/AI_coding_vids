"""Version 2 to the second: python two.py <voice folder> <out folder>      writes story_two.json. Every time below counts from the start of its own shot.
src: frames that exist already (folder, first frame, how many), "film" for a new shot (film_two.py), or "look" for a picture drawn by brain.py."""
import json, os, sys
import story as B
ME, G, M, SP = "me", "gerald", "margaret", 1.12
def me(t, f, a, b, w, sp=SP): return (ME, t, f, a, b, sp, w)
def ge(t, f, a, b, w, sp=1.0): return (G, t, f, a, b, sp, w)
def ma(t, f, a, b, w, sp=.86): return (M, t, f, a, b, sp, w)
X = lambda name, dur, src, say=(), **k: dict(name=name, dur=dur, src=src, say=say, **k)
FILM = [
    # the hook
    X("enter", 1.80, ("full/enter", 0, 43), [ge(.04, "g_evening", .16, 1.14, "Good evening, mad-")], fx=[(0, "squeak", .4), (1.04, "slam", .85), (1.10, "balls", .8)], hits=[(1.04, .7)], music=[(0, 1.04, "lounge", .30)]),
    X("roll", 3.50, ("full/roll", 0, 85), [me(2.35, "m_made", .22, 1.36, "The meatball|made it.", 1.05)], fx=[(.05, "roll", .9), (.70, "tap", .6), (1.56, "tap", .9)]),
    # the problem
    X("plank", 2.90, ("full/plank", 0, 72), [me(.15, "m_this", .12, 1.08, "This is Gerald."), me(1.12, "m_this", 1.76, 2.60, "He's an AI,"), me(1.95, "m_this", 3.02, 3.88, "he's my new waiter,")]),
    X("problem", 7.70, "film", [me(.12, "m_problem", .12, .82, "and this..."), me(.95, "m_problem", 1.20, 2.16, "is my problem."), me(2.40, "m_problem", 4.06, 4.68, "Margaret."), me(3.05, "m_problem", 5.30, 6.62, "My only customer."), me(4.32, "m_problem", 7.80, 9.66, "She ordered meatballs|on Tuesday."), me(6.70, "m_problem", 11.82, 12.86, "It's Thursday.")], view="lady", take=("first", 5.9, 0), hide=1, fx=[(6.02, "rumble", .9)]),
    X("goal", 3.10, "film", [me(.10, "m_goal", .02, 1.30, "So I need|one thing."), me(1.30, "m_goal", 2.22, 3.04, "Meatballs."), me(2.05, "m_goal", 3.94, 4.88, "On that plate.")], view="dish", take=("first", 5.9, 0), hide=1, plate=[(2.35, 0)], fx=[(2.35, "pop", .5)]),
    # the plan
    X("jar", 4.00, ("full/tips", 0, 72), [me(.10, "m_plan", .10, 2.18, "I can't teach a robot|to be a waiter."), me(2.08, "m_plan", 3.52, 5.28, "But I can|pay him.")], hold=1.0, count=[(3.55, 1)]),
    X("look1", 6.70, "look", [me(.10, "m_look", .24, 1.98, "This is reinforcement|learning."), me(1.95, "m_look", 4.56, 5.94, "This one fell|on his face."), me(3.28, "m_look", 6.96, 7.70, "Plus three."), me(4.22, "m_look", 8.52, 9.96, "This one fell|on his back."), me(5.60, "m_look", 10.74, 11.66, "Minus four.")], fx=[(0, "hall2", .7), (1.62, "freeze", .8), (3.30, "good", .6), (4.10, "whoosh", .35), (5.62, "bad", .6)]),
    X("pay", 6.00, "film", [ge(.12, "g_pay", .20, 1.36, "Does falling pay?"), me(1.62, "m_no", .28, 1.18, "No, Gerald."), me(2.95, "m_abit", .10, .60, "Well...", 1.0), me(3.55, "m_abit", 1.42, 2.72, "on your face.", 1.1), me(4.78, "m_abit", 3.42, 3.98, "A bit.", 1.1), ge(5.30, "g_ah2", .10, .72, "Aah.")], view="plank", take=("first", 5.9, 0), fx=[(0, "stop", .7)]),
    # tip 1
    X("push", 5.90, ("full/push", 17, 141), [me(.10, "m_first", 1.60, 4.62, "One coin for every|meatball that gets|close to Margaret."), me(3.80, "m_yes", .06, 1.08, "Yes! Good!"), me(4.84, "m_yes", 1.42, 2.18, "He's going the right w-")], labels=[(.05, 2.2, "tip 1"), (2.95, 5.9, "try 13,000")], fx=[(2.97, "slam", .5), (3.04, "balls", .7), (3.9, "shovel", .8), (5.3, "shovel", .9)], hits=[(2.97, .35)]),
    X("arrive", 3.40, ("full/arrive", 0, 84), [me(.10, "m_yes", 3.44, 4.00, "No."), me(.78, "m_yes", 6.16, 6.98, "Pick them up."), me(1.75, "m_why", .12, 1.90, "Why is he|DOING that?")], speed=1.02, fx=[(.6, "shovel", .5)]),
    X("look2", 5.40, "look", [ge(.30, "g_floor", .10, 1.38, "Am I lying|on the floor?"), ge(1.80, "g_floor", 1.96, 2.46, "Yes."), ge(2.46, "g_floor", 3.00, 4.12, "Does that cost me|anything?"), ge(3.80, "g_floor", 4.80, 5.20, "No."), ge(4.48, "g_floor", 5.80, 6.54, "Splendid.")], music=[(0, 5.40, "lounge", .20)], fx=[(0, "whoosh", .5), (1.80, "tick", .5), (3.80, "tick", .5), (4.50, "good", .4)]),
    X("coins5", 1.90, ("full/arrive", 84, 46), count=[(.40 + .25 * k, 2 + k) for k in range(5)]),
    X("close_", 4.20, ("full/close_", 0, 101), [ge(.20, "g_bon", .08, 1.24, "Bon appétit."), me(1.55, "m_floor", .14, 1.72, "They're on the floor!"), ge(3.25, "g_close", .16, .94, "They're close.")]),
    X("longer", 4.10, ("full/longer", 14, 104), [ma(2.17, "l_longer", .04, 1.46, "Have you got|a longer one?")], wobble=[(3.75,)]),
    # tip 2
    X("try400", .95, ("full/try400", 2, 23), [me(.05, "m_new", 1.48, 2.06, "Stay up,"), me(.68, "m_new", 2.30, 4.08, "and keep the food|on the plate.")], labels=[(0, .95, "tip 2")], fx=[(0, "whoosh", .5), (.44, "slam", .8)], hits=[(.44, .7)]),
    X("try1600", .95, ("full/try1600", 2, 23), labels=[(0, .95, "try 1,600")], fx=[(0, "squeak2", .4), (.67, "slam", .8)], hits=[(.67, .7)]),
    X("try2500", 1.00, ("full/try2500", 2, 24), labels=[(0, 1.0, "try 2,500")], fx=[(.69, "slam", .7), (.77, "balls", .7)], hits=[(.69, .6)]),
    X("ride", 4.10, ("full/ride", 8, 100), [me(.55, "m_doing", .10, 1.04, "He's doing it.", 1.0), me(2.05, "m_doing", 2.16, 3.30, "Nobody breathe.", 1.0)], labels=[(0, 4.1, "try 33,000")], music=[(0, 4.10, "angels", .34)]),
    X("stand", 4.60, ("full/stand", 0, 111), [me(.25, "m_joy", .20, .92, "GERALD!", 1.0), ge(1.40, "g_madam2", .02, .62, "Madam."), ma(2.40, "l_lovely", .16, 2.08, "Oh, he's lovely.", .90)], count=[(.30, 7), (.55, 8)], fx=[(.02, "tap", .7)], music=[(.4, 6.0, "lounge", .16)]),
    X("fork", 1.65, ("full/fork", 0, 40)),
    X("give1", 1.90, "film", [me(.12, "m_give", .04, .56, "Gerald."), me(.78, "m_give", 1.18, 2.16, "Give her|the food.")], view="stand", take=("ride", 5.9, 0)),
    X("keep", 3.05, "film", [ge(.28, "g_keep", .08, 2.38, "You are paying me|to keep it on the plate, sir.")], view="think", take=("ride", 5.9, 0)),
    X("give2", 5.55, "film", [me(.45, "m_notthat", .10, 2.16, "Not THAT plate."), me(2.60, "m_lean", .02, .40, "Okay."), me(3.00, "m_lean", 1.32, 2.34, "He leans forward,"), me(3.95, "m_lean", 2.54, 3.80, "and they roll|onto hers."), me(5.10, "m_lean", 4.52, 5.02, "Easy.")], view="stand", take=("ride", 5.9, 0), wobble=[(.9,), (4.6,)]),
    # tip 3
    X("lean", 3.95, "film", [ge(.30, "g_lean", .08, 1.12, "How much|is leaning?"), me(1.62, "m_second", 1.16, 2.52, "I don't know."), me(2.86, "m_second", 2.88, 3.94, "A coin a second?")], view="think", take=("ride", 5.9, 0)),
    X("think", .65, ("full/think", 0, 16), fx=[(.05, "clock3", .55)]), X("coins", .67, ("full/coins", 0, 16)), X("think2", 1.65, ("full/think", 32, 40)),
    X("over", 3.35, ("over2", 0, 80), [ge(.64, "g_evening", .16, 1.14, "Good evening, mad-")], labels=[(0, 1.7, "tip 3")], count=[(3.0, 9)], fx=[(0, "squeak", .5), (1.71, "slam", 1), (1.76, "glass", .8), (1.93, "balls", .8)], hits=[(1.71, 1)], music=[(0, 1.71, "lounge", .30)]),
    X("face", 6.55, ("05_face", 322, 157), [me(.85, "m_polite", 1.80, 2.54, "Very polite.", 1.0), me(2.00, "m_polite", 3.74, 4.64, "You can get up now.", 1.0), me(4.90, "m_gerald", .14, .84, "Gerald.", 1.0), ge(5.92, "g_madam", .04, .62, "Madam.", .95)], count=[(.6 + k, 10 + k) for k in range(6)]),
    X("lady", 2.75, ("06_lady", 479, 66), [ma(.47, "l_alright", .10, 1.28, "Is he all right, dear?"), me(2.10, "m_sixty", .08, .72, "", 1.0)], count=[(.05 + k, 16 + k) for k in range(3)]),
    X("side", 3.95, ("07_side", 545, 95), [me(.08, "m_sixty", 1.48, 3.38, "He's on sixty coins|a minute, Margaret.", 1.04), me(2.40, "m_sixty", 4.50, 5.94, "He is never|getting up.", 1.0)], count=[(.3 + k, 19 + k) for k in range(4)]),
    X("look3", 6.55, "look", [ge(.25, "g_table", .14, 1.16, "Standing nicely."), ge(1.35, "g_table", 1.56, 2.48, "Half a coin."), ge(2.60, "g_table", 3.56, 5.04, "Face on the table..."), ge(4.72, "g_table", 5.86, 7.34, "a whole coin.")], hit=4.30, fx=[(0, "whoosh", .5), (1.40, "tick", .5), (4.30, "slam", .8), (4.42, "good", .8)], music=[(1.9, 6.4, "angels", .36)]),
    X("night", 3.40, ("08_night", 677, 48), [me(.75, "m_expect", 10.88, 13.12, "That's the best idea|he's ever had.")], loop=24, labels=[(.10, 3.2, "six hours later")], count=[(0, 21600)] + [(.8 + k, 21601 + k) for k in range(3)], wobble=[(2.9,)]),
    # the idea, and tip 4
    X("eye", 4.05, ("09_eye", 774, 33), [me(.25, "m_idea", .10, 1.62, "He never|got it wrong.", 1.05), me(1.98, "m_idea", 2.50, 4.58, "He did exactly|what I paid for.", 1.05)], hold=1.6, fx=[(2.13, "blinkopen", .6)], count=[(.75, 21604), (1.75, 21605)]),
    X("goal2", 4.85, "film", [me(.12, "m_last", .08, .80, "Last tip."), me(.95, "m_last", 1.60, 2.52, "One coin."), me(1.88, "m_last", 3.42, 4.06, "ONE."), me(2.52, "m_last", 4.60, 7.06, "For a meatball|on HER plate.", 1.16)], view="dish", take=("first", 5.9, 0), hide=1, coins=34, wobble=[(3.95,)]),
    X("last", 2.75, "film", [me(.35, "m_come", .44, 1.10, "Come on.", 1.0), me(1.45, "m_come", 1.50, 2.40, "Come on.", 1.0)], view="over", take=("serve422", 0, .86), coins=34, labels=[(0, 2.75, "tip 4")], fx=[(0, "squeak", .35)]),
    X("dish", 6.75, ("full/two_dish", 0, 120), [me(.62, "m_stay", .06, .96, "No.", 1.2), me(1.42, "m_stay", 1.70, 2.26, "Stay.", 1.0), me(2.15, "m_stay", 2.74, 3.46, "Stay.", 1.0), me(3.00, "m_stay", 4.64, 5.74, "Staaay.", 1.0), me(5.00, "m_made2", .02, .98, "The meatball...", 1.0), me(6.02, "m_made2", 1.58, 2.16, "made it.", 1.0)], fx=[(.05, "bump", .35), (.45, "bump", .35), (.60, "tap", .6), (.92, "china", .5), (1.05, "china", .3)], count=[(4.35, 21606)], plate=[(4.35, 1)]),
    X("soup", 3.95, ("full/two_soup", 6, 100), [ma(1.50, "l_ordered", .18, 1.36, "I ordered|the soup.")]),
    X("ask", 2.45, "film", [ge(1.15, "g_soup", .12, 1.08, "How much|is soup?")], view="ask", take=("serve422", 5.9, 0), coins=34),
    X("black", 1.75, None, fx=[(.12, "crash", 1.0)])]


def build(voice, out):
    t = 0.0; S, SAY, J = [], [], dict(fx=[], hits=[], music=[], labels=[], count=[], plate=[], wobble=[])
    for x in FILM:
        x = dict(x); say = x.pop("say"); a = round(t * 24) / 24; b = round((t + x["dur"]) * 24) / 24; n = round((b - a) * 24); src = x["src"]
        SAY += [(w, round(a + r, 3), f, p, q, sp, words) for w, r, f, p, q, sp, words in say]; [J[k].append([round(a + e[0], 3), *([round(a + e[1], 3), *e[2:]] if k in ("labels", "music") else e[1:])]) for k in J for e in x.pop(k, [])]
        S.append(dict(x, a=a, b=b, view=x.get("view", x["name"]), kind=src if isinstance(src, str) else "black" if src is None else "old", dir="full/two2_" + x["name"] if src == "film" else src[0] if isinstance(src, tuple) else "", first=src[1] if isinstance(src, tuple) else 0, count=src[2] if isinstance(src, tuple) else n)); t = b
    B.SAY[:] = SAY; B.SHOTS[:] = [(s["name"], s["a"], s["b"]) for s in S]; B.COINS[:] = []; B.FX[:] = []; B.LABELS[:] = []; B.main(voice, out); K = json.load(open(out + "/story.json")); os.remove(out + "/story.json"); K.update(J, shots=S, end=t, coins=[c[0] for c in J["count"] if c[1] != 21600], night=next(s["a"] for s in S if s["name"] == "night")); json.dump(K, open(out + "/story_two.json", "w")); return K

if __name__ == "__main__":
    K = build(*sys.argv[1:3])
    for s in K["shots"]: print(f"{s['a']:7.2f} {s['b'] - s['a']:5.2f}  {s['name']:8s} {s['kind']:5s}", " / ".join(l["words"].replace("|", " ") for l in K["say"] if s["a"] <= l["t"] < s["b"]))
