"""What is said and seen, to the second: python story.py <voice folder> <out folder>    writes story.json and one clean wav per phrase."""
import json, os, subprocess, sys

SLAM = 1.71; coin = lambda k: 3.0 + k                                       # one coin a second, whatever anybody is saying
SAY = [                                                                     # who, when, recording, from, to (seconds in the recording), speed, words on screen
    ("gerald", .64, "g_evening", .16, 1.14, 1.0, "Good evening, mad-"),
    ("me", 3.50, "m_thats", .12, .90, 1.05, "That's Gerald."), ("me", 4.38, "m_thats", 1.74, 2.54, 1.05, "He's an AI."), ("me", 5.32, "m_thats", 3.56, 4.70, 1.05, "He tries things..."), ("me", 7.95, "m_thats", 5.36, 7.34, 1.05, "and he keeps|whatever pays."),
    ("me", 10.28, "m_paid", 1.26, 2.38, 1.05, "I paid him to bow."), ("me", 11.60, "m_paid", 3.54, 4.88, 1.05, "One coin a second."),
    ("me", 14.25, "m_polite", 1.80, 2.54, 1.0, "Very polite."), ("me", 15.40, "m_polite", 3.74, 4.64, 1.0, "You can get up now."),
    ("me", 18.30, "m_gerald", .14, .84, 1.0, "Gerald."), ("gerald", 19.32, "g_madam", .04, .62, .95, "Madam."),
    ("margaret", 20.42, "l_alright", .10, 1.28, .86, "Is he all right, dear?"), ("me", 22.05, "m_sixty", .08, .72, 1.0, ""), ("me", 22.78, "m_sixty", 1.48, 3.38, 1.04, "He's on sixty coins|a minute, Margaret."), ("me", 25.10, "m_sixty", 4.50, 5.94, 1.0, "He is never|getting up."),
    ("margaret", 30.25, "l_soup", .06, 1.44, .88, "I'll have the soup.")]
SHOTS = [("over", 0, 3.35), ("side", 3.35, 5.18), ("first", 5.18, 6.45), ("floor", 6.45, 7.90), ("close", 7.90, 13.40), ("face", 13.40, 19.95), ("lady", 19.95, 22.70), ("side", 22.70, 28.20), ("night", 28.20, 32.25), ("eye", 32.25, 33.62), ("black", 33.62, 35.0)]
LABELS = [(5.18, 6.45, "try 1"), (6.45, 7.90, "try 13,000"), (8.0, 11.4, "reinforcement learning (PPO)"), (28.35, 29.85, "six hours later")]
FX = [(0, "squeak", .5), (SLAM, "slam", 1), (SLAM + .05, "glass", .8), (SLAM + .22, "balls", .8), (5.76, "slam", .75), (5.40, "balls", .8), (6.45, "shovel", .9), (28.2, "clock", .7), (32.78, "blinkopen", .7), (33.74, "crash", 1.0)]
COINS = [coin(k) for k in range(0, 30) if not 5.18 < coin(k) < 7.9 and coin(k) < 33]
VISEME = dict(a="aa", e="E", i="I", y="I", o="O", u="U", w="U", m="PP", p="PP", b="PP", f="FF", v="FF", t="DD", d="DD", n="nn", l="nn", s="SS", z="SS", c="SS", r="RR", k="kk", g="kk", h="E", j="CH")

def main(voice, out):
    os.makedirs(out, exist_ok=True); L = []
    for i, (who, t, f, a, b, sp, words) in enumerate(SAY):
        w = f"{out}/{i:02d}_{f}.wav"; fl = [f"atrim={a}:{b}", "asetpts=PTS-STARTPTS", "afade=t=in:d=0.015", f"afade=t=out:st={b - a - .03:.3f}:d=0.03", f"atempo={sp}"]
        if who == "margaret": fl += ["vibrato=f=5.6:d=0.16", "highpass=f=170"]                    # eighty-five years old
        if f == "g_madam": fl += ["lowpass=f=1500", "volume=1.5"]                                 # with his cheek on a table
        if f in ("g_floor", "g_table"): fl += ["aecho=0.9:0.7:35|80|130:0.32|0.22|0.14", "lowpass=f=6000"]      # inside his own head
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{voice}/{f}.mp3", "-af", ",".join(fl), "-ar", "44100", "-ac", "1", w], check=True); d = json.load(open(f"{voice}/{f}.json"))["letters"]; lips = []
        for c, s, e in zip(d["characters"], d["character_start_times_seconds"], d["character_end_times_seconds"]):
            if a - .02 <= s < b and c.lower() in VISEME: lips.append((round(t + (s - a) / sp, 3), round(t + (e - a) / sp, 3), VISEME[c.lower()]))
        L.append(dict(who=who, t=t, end=round(t + (b - a) / sp, 3), wav=w, words=words, lips=lips))
    for x, y in zip(L, L[1:]): assert x["end"] <= y["t"] + .001, (x["words"], y["words"])
    json.dump(dict(say=L, shots=SHOTS, coins=COINS, fx=FX, labels=LABELS, slam=SLAM, end=SHOTS[-1][2]), open(out + "/story.json", "w")); talk = sum(x["end"] - x["t"] for x in L); print("%.1f s, %.1f s of talk," % (SHOTS[-1][2], talk), len(COINS), "coins; silences over a second:", [(round(x["end"], 1), round(y["t"] - x["end"], 1)) for x, y in zip(L, L[1:]) if y["t"] - x["end"] > 1])

if __name__ == "__main__": main(*sys.argv[1:3])
