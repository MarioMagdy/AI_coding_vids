"""The whole story to the second: python full.py <voice folder> <out folder>     writes story_full.json. The bow scene (story.py) is its last part."""
import json, os, sys
import story as B

ME, SP = "me", 1.1
BOW = 70.6; AFTER = BOW + 3.35 - 13.4                                       # the bow scene starts here; after the slam it jumps straight to his face
SAY = [
    ("gerald", .04, "g_evening", .16, 1.14, 1.0, "Good evening, mad-"),
    (ME, 4.15, "m_made", .22, 1.36, 1.05, "The meatball|made it."),
    (ME, 5.50, "m_this", .12, 1.08, SP, "This is Gerald."), (ME, 6.55, "m_this", 1.76, 2.60, SP, "He's an AI,"), (ME, 7.40, "m_this", 3.02, 3.88, SP, "he's my new waiter,"), (ME, 8.42, "m_this", 4.48, 5.82, SP, "and he has one job."), (ME, 9.85, "m_this", 6.72, 8.58, SP, "Five meatballs,|for Margaret."),
    (ME, 11.85, "m_tips", 1.94, 3.02, SP, "So he works for tips."), (ME, 12.95, "m_tips", 3.72, 4.60, SP, "Do something right,"), (ME, 13.85, "m_tips", 5.00, 5.62, SP, "get a coin."),
    (ME, 14.85, "m_tips", 6.40, 8.26, SP, "He tries it|thousands of times,"), (ME, 16.65, "m_tips", 8.70, 10.02, SP, "and he keeps|whatever paid."), (ME, 18.05, "m_tips", 10.96, 12.44, SP, "It's called|reinforcement learning,"), (ME, 19.50, "m_tips", 12.90, 14.14, SP, "and the cleverest|part is,"), (ME, 20.68, "m_tips", 14.50, 15.60, SP, "you never have|to tell him h-"),
    ("gerald", 21.75, "g_pay", .20, 1.36, 1.0, "Does falling pay?"), (ME, 23.20, "m_no", .28, 1.18, SP, "No, Gerald."), ("gerald", 24.45, "g_ah", .08, .60, 1.0, "Ah."),
    (ME, 25.50, "m_first", .10, .72, SP, "First tip."), (ME, 26.20, "m_first", 1.60, 4.62, SP, "One coin for every|meatball that gets|close to Margaret."),
    (ME, 29.90, "m_yes", .06, 1.08, SP, "Yes! Good!"), (ME, 30.95, "m_yes", 1.42, 2.18, SP, "He's going the right w-"), (ME, 32.10, "m_yes", 3.44, 4.00, SP, "No."), (ME, 32.90, "m_yes", 5.14, 5.68, SP, "Gerald."), (ME, 33.55, "m_yes", 6.16, 6.98, SP, "Pick them up."), (ME, 34.60, "m_yes", 7.94, 8.86, SP, "GERALD!"),
    ("gerald", 37.60, "g_bon", .08, 1.24, 1.0, "Bon appétit."), (ME, 38.95, "m_floor", .14, 1.72, SP, "They're on the floor!"), ("gerald", 40.65, "g_close", .16, .94, 1.0, "They're close."),
    ("margaret", 44.75, "l_longer", .04, 1.46, .86, "Have you got|a longer one?"),
    (ME, 46.95, "m_new", .0, .70, SP, "New tip."), (ME, 47.85, "m_new", 1.48, 2.06, SP, "Stay up,"), (ME, 48.50, "m_new", 2.30, 4.08, SP, "and keep the food|on the plate."),
    (ME, 51.00, "m_doing", .10, 1.04, 1.0, "He's doing it."), (ME, 52.50, "m_doing", 2.16, 3.30, 1.0, "Nobody breathe."),
    (ME, 54.85, "m_joy", .20, .92, 1.0, "GERALD!"), ("gerald", 56.00, "g_madam2", .02, .62, 1.0, "Madam."), ("margaret", 57.00, "l_lovely", .16, 2.08, .90, "Oh, he's lovely."),
    (ME, 61.20, "m_wait", .10, .34, 1.0, "Wait."), (ME, 61.60, "m_wait", 1.06, 1.72, SP, "One more thing."), (ME, 62.55, "m_wait", 4.94, 5.60, 1.0, "He should bow."), ("gerald", 63.60, "g_much", .08, 1.10, 1.0, "How much is a bow?"), (ME, 64.95, "m_second", 1.16, 2.52, SP, "I don't know."), (ME, 66.40, "m_second", 2.88, 3.94, SP, "A coin a second?"),
] + [(w, round(t + (BOW if t < 3.35 else AFTER), 3), f, a, b, sp, words) for w, t, f, a, b, sp, words in B.SAY if t < 3.35 or t >= 13.4]
# name, from, to, view, recording, how film time becomes recording time (a line: at the start, speed)
NEW = [("enter", 0, 1.80, "hello", "first", (-.28, 1)), ("roll", 1.80, 5.35, "roll", "first", (.80, .55)), ("plank", 5.35, 8.35, "plank", "first", (5.9, 0)), ("wait", 8.35, 11.75, "lady", "first", (5.9, 0)), ("tips", 11.75, 14.75, "jar", "first", (5.9, 0)), ("hall", 14.75, 21.70, "hall", "hall", (0, 1)), ("pay", 21.70, 25.40, "plank", "first", (5.9, 0)),
       ("push", 25.40, 32.00, "floor2", "floor", (-3.2, 1)), ("arrive", 32.00, 37.40, "side", "floor", (3.4, 1)), ("close_", 37.40, 42.00, "face2", "floor", (5.9, 0)), ("longer", 42.00, 46.90, "lady", "floor", (5.9, 0)),
       ("try400", 46.90, 47.95, "first", "try400", (.10, 1)), ("try1600", 47.95, 49.00, "fall2", "try1600", (1.35, 1)), ("try2500", 49.00, 50.10, "first", "try2500", (.75, 1)), ("ride", 50.10, 54.60, "over", "ride", (.9, .55)), ("stand", 54.60, 59.40, "stand", "ride", (3.7, 1)), ("fork", 59.40, 62.30, "fork", "ride", (5.9, 0)), ("bowtalk", 62.30, 67.60, "stand", "ride", (5.9, 0)), ("think", 67.60, BOW, "think", "ride", (5.9, 0))]
INSERT = ("coins", 68.25, 68.92, "jar", "ride", (5.9, 0))                    # cut into "think": what he is thinking about
OLD = [("over", BOW, "over2", 0, 80), ("face", BOW + 3.35, "05_face", 322, 157), ("lady", 19.95 + AFTER, "06_lady", 479, 66), ("side", 22.70 + AFTER, "07_side", 545, 132), ("night", 28.20 + AFTER, "08_night", 677, 97), ("eye", 32.25 + AFTER, "09_eye", 774, 33), ("black", 33.62 + AFTER, "", 0, 33)]
END = 35.0 + AFTER
COINS = [14.3] + [35.9 + .25 * k for k in range(5)] + [54.9, 55.15] + [BOW + 3.0] + [c + AFTER for c in B.COINS if c >= 13.4]      # one to show him, five meatballs, two meatballs, and then the bow
HITS = [(1.04, .7), (29.08, .35), (47.42, .7), (48.70, .7), (49.77, .6), (BOW + B.SLAM, 1.0)]
FX = [(0, "squeak", .4), (1.04, "slam", .85), (1.10, "balls", .8), (1.85, "roll", .9), (2.50, "tap", .6), (3.36, "tap", .9), (14.75, "hall", .7), (21.68, "stop", .8), (29.08, "slam", .5), (29.15, "balls", .7), (30.0, "shovel", .8), (31.6, "shovel", .9), (33.0, "shovel", .6), (46.90, "whoosh", .5), (47.42, "slam", .8), (47.95, "squeak2", .4), (48.70, "slam", .8), (49.77, "slam", .7), (49.85, "balls", .7), (67.7, "clock3", .55), (54.62, "tap", .7)] + [(t + (BOW if t < 3.35 else AFTER), k, g) for t, k, g in B.FX if t < 3.35 or t >= 13.4]
MUSIC = [(0, 1.04, "lounge", .30), (50.10, 54.60, "angels", .34), (55.0, 61.2, "lounge", .17), (BOW, BOW + B.SLAM, "lounge", .30)]
LABELS = [(18.0, 21.65, "reinforcement learning (PPO)"), (28.75, 32.0, "try 13,000"), (46.9, 47.95, "try 400"), (47.95, 49.0, "try 1,600"), (49.0, 50.1, "try 2,500"), (50.1, 54.6, "try 33,000"), (BOW, BOW + 1.7, "try 48,000"), (28.35 + AFTER, 29.85 + AFTER, "six hours later")]


def shots():
    out = [dict(name=n, a=a, b=b, view=v, dir="full/" + n, first=0, count=round(b * 24) - round(a * 24)) for n, a, b, v, _, _ in NEW]
    q = out.pop(); (n, a, b, v, *_), at = INSERT, lambda t: round(t * 24) - round(q["a"] * 24); out += [dict(q, b=a, count=at(a)), dict(name=n, a=a, b=b, view=v, dir="full/" + n, first=0, count=at(b) - at(a)), dict(q, name="think2", a=b, first=at(b), count=q["count"] - at(b))]
    for i, (n, a, d, f, c) in enumerate(OLD): out.append(dict(name=n, a=a, b=OLD[i + 1][1] if i + 1 < len(OLD) else END, view=n, dir=d, first=f, count=c))
    return out

if __name__ == "__main__":
    B.SAY[:] = SAY; B.SHOTS[:] = [(s["name"], s["a"], s["b"]) for s in shots()]; B.COINS[:] = COINS; B.FX[:] = FX; B.LABELS[:] = LABELS; B.main(*sys.argv[1:3]); p = sys.argv[2] + "/story.json"; J = json.load(open(p)); os.rename(p, sys.argv[2] + "/story_full.json"); J.update(shots=shots(), hits=HITS, music=MUSIC, slam=BOW + B.SLAM, end=END, night=28.2 + AFTER); json.dump(J, open(sys.argv[2] + "/story_full.json", "w")); print(len(COINS), "coins, ends at", round(END, 2))
