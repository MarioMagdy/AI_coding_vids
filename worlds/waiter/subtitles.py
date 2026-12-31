"""Subtitle files for the English film: python subtitles.py <story_two.json> <out without ending>       writes <out>.en.srt and <out>.ar.srt (Egyptian Arabic, words from two_eg.py, English timing)"""
import json, sys
import two, two_eg
J = json.load(open(sys.argv[1])); out = sys.argv[2]
clock = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
shot = lambda t: next(s for s in reversed(J["shots"]) if s["a"] <= t + .02)


def write(L, p):
    """L: start, end, who, words. Very short ones of the same speaker are shown together, and everything stays long enough to read."""
    M = []
    for t, e, w, s in L:
        if M and M[-1][2] == w and M[-1][1] - M[-1][0] < .9 and t - M[-1][1] < .45 and len(M[-1][3] + s) < 44: M[-1][1], M[-1][3] = e, M[-1][3] + " " + s
        elif M and M[-1][2] == w and e - t < .7 and t - M[-1][1] < .45 and any(0 <= n[0] - e < .1 for n in L): M[-1][1], M[-1][3] = e, M[-1][3] + " " + s      # no time to read it alone
        else: M.append([t, e, w, s])
    for i, m in enumerate(M): m[1] = min(max(m[1] + .25, m[0] + max(1.0, len(m[3]) / 15)), M[i + 1][0] - .04 if i + 1 < len(M) else J["end"])
    open(p, "w", encoding="utf-8").write("\n".join(f"{i + 1}\n{clock(a)} --> {clock(b)}\n{s}\n" for i, (a, b, w, s) in enumerate(M))); print(p, len(M), "subtitles, shortest %.2f s, fastest %.0f letters a second" % (min(b - a for a, b, *_ in M), max(len(s) / (b - a) for a, b, w, s in M)))


EN = [(s["t"], s["end"], s["who"], s["words"].replace("|", " ")) for s in J["say"] if s["words"]]; AR = []
for s in J["shots"]:
    E = [l for l in EN if shot(l[0])["name"] == s["name"]]; A = two_eg.SAY.get(s["name"], [])
    for k, (r, who, _, words) in enumerate(A):
        t = E[k][0] if len(A) == len(E) else s["a"] + r; nxt = (E[k + 1][0] if len(A) == len(E) else s["a"] + A[k + 1][0]) if k + 1 < len(A) else s["b"] + .3; AR.append((t, min(E[k][1] if len(A) == len(E) else t + 1.4, nxt - .03), who, words.replace("|", " ")))
write(EN, out + ".en.srt"); write(AR, out + ".ar.srt")
