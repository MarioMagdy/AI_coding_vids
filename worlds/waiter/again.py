"""Records Gerald's three voices again (on a paid plan, so that the film may earn money) and fits them to the finished pictures.

python again.py record <takes folder> [takes per line, 3]                  costs about as many credits as the lines have letters, per take
python again.py fit <old voices> <takes folder> <out folder> [recognizer]    picks the best take of every line, writes story_two.json and one wav per phrase

Every phrase keeps the place and the length it had, so the lips still fit and nothing is drawn again. With a recognizer (a faster-whisper model folder) it also checks the words.
"""
import json, os, re, subprocess, sys, numpy as np
import two, voices
USED = sorted({s[2] for x in two.FILM for s in x["say"]}); PARTS = {f: sorted({(s[3], s[4], s[6]) for x in two.FILM for s in x["say"] if s[2] == f}) for f in USED}; SR = 16000
plain = lambda s: re.sub(r"[^a-z' ]", "", s.lower().replace("|", " ").replace("é", "e").replace("’", "'")).split()


def letters(p):
    """The spoken letters only: no directions in brackets, no bars, no blanks."""
    d = json.load(open(p))["letters"]; L, on = [], True
    for c, s, e in zip(d["characters"], d["character_start_times_seconds"], d["character_end_times_seconds"]):
        if c == "[": on = False
        if on and c.isalnum(): L.append((c.lower(), s, e))
        if c == "]": on = True
    return L


def sound(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)


def edges(x, a, b):
    """First and last moment between a and b that can be heard."""
    k = int(.01 * SR); i = max(0, int(a * SR)); y = x[i:int(b * SR)]; n = len(y) // k
    if n < 3: return a, b
    e = np.sqrt((y[:n * k].reshape(n, k) ** 2).mean(1)); e = np.convolve(e, np.ones(3) / 3, "same"); I = np.flatnonzero(e > e.max() * .07); return i / SR + I[0] * .01, i / SR + (I[-1] + 1) * .01


def find(old, new, x0, x, a, b):
    """Where the phrase that lay between a and b in the old recording x0 lies in the new one, x. Letters say roughly where, the sound itself says exactly."""
    I = [i for i, (c, s, e) in enumerate(old) if a - .03 <= (s + e) / 2 <= b + .03]
    if not I:                                                                # a sigh: it lies before the first letter that comes after it
        i = next((i for i, l in enumerate(old) if l[1] >= b - .03), 0); o0, n0 = (old[i - 1][2], new[i - 1][2]) if i else (0, 0); k = (new[i][1] - n0) / max(.05, old[i][1] - o0); return n0 + (a - o0) * k, n0 + (b - o0) * k
    i, j = I[0], I[-1]; A, B = new[i][1] + a - old[i][1], new[j][2] + b - old[j][2]; p0, p1 = edges(x0, a, b); free = lambda t0, t1: max(0, t1 - t0) / 2          # half of the pause to the neighbour may be searched
    l0 = new[i - 1][2] if i else 0; l1 = new[j + 1][1] if j + 1 < len(new) else len(x) / SR; q0, q1 = edges(x, max(0, min(A, new[i][1] - free(l0, new[i][1]))), min(len(x) / SR, max(B, new[j][2] + free(new[j][2], l1))))
    if p0 - a > .012: A = q0 - (p0 - a)                                      # it began after a silence, so it can be measured
    if b - p1 > .012: B = q1 + (b - p1)
    return max(0, A), min(B, len(x) / SR)


def record(out, takes=3):
    n = sum(len(voices.LINES[f][1]) for f in USED) * takes; print(len(USED), "lines,", takes, "takes, about", n, "credits", flush=True)
    for k in range(takes):
        os.makedirs(f"{out}/{k}", exist_ok=True)
        for f in USED:
            if not os.path.exists(f"{out}/{k}/{f}.json"): voices.SEED = 11 + k; print(k, f, round(voices.say(f, *voices.LINES[f], f"{out}/{k}"), 2), "s", flush=True)


def fit(old, takes, out, asr=None):
    if asr: from faster_whisper import WhisperModel; W = WhisperModel(asr, device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
    os.makedirs(out + "/pick", exist_ok=True); K = sorted(k for k in os.listdir(takes) if k.isdigit()); MAP, bad = {}, []
    for f in USED:
        best = None; o = letters(f"{old}/{f}.json"); x0 = sound(f"{old}/{f}.mp3")
        for k in K:
            p = f"{takes}/{k}/{f}"
            if not os.path.exists(p + ".json"): continue
            n = letters(p + ".json"); x = sound(p + ".mp3")
            if [c for c, *_ in n] != [c for c, *_ in o]: print(f, k, "other letters, skipped"); continue
            P = {(a, b): find(o, n, x0, x, a, b) for a, b, _ in PARTS[f]}; r = [(B - A) / (b - a) for (a, b), (A, B) in P.items()]; cost = max(abs(np.log(max(v, .05))) for v in r); miss = 0
            if asr:                                                          # what does a listener hear? All phrases of the line in one go, with pauses between them
                y = np.concatenate([np.zeros(SR // 3)] + [z for A, B in P.values() for z in (x[int(A * SR):int(B * SR)], np.zeros(SR // 2))]).astype(np.float32); h = plain(" ".join(t.text for t in W.transcribe(y, language="en", beam_size=1, condition_on_previous_text=False)[0])); q = plain(" ".join(w for _, _, w in PARTS[f])); miss = sum(v not in h for v in q) / max(1, len(q))
            if best is None or cost + miss < best[0]: best = (cost + miss, k, P, r, miss)
        if best is None: bad.append(f + ": no usable take"); continue
        c, k, P, r, miss = best; MAP[f] = P; [subprocess.run(["cp", f"{takes}/{k}/{f}.{e}", f"{out}/pick/"], check=True) for e in ("mp3", "json")]; note = f"{f:11s} take {k}  speed {min(r):.2f} to {max(r):.2f}  words missed {miss:.1f}"
        if max(r) > 1.25 or min(r) < .8 or miss > .34: bad.append(note)
        print(note, flush=True)
    if bad: print("\nLISTEN TO THESE, or record them again:\n" + "\n".join(bad))
    for x in two.FILM: x["say"] = [(w, t, f, *MAP[f][a, b], sp * (MAP[f][a, b][1] - MAP[f][a, b][0]) / (b - a), words) for w, t, f, a, b, sp, words in x["say"] if f in MAP]
    two.build(out + "/pick", out); return MAP


if __name__ == "__main__":
    if sys.argv[1] == "record": record(sys.argv[2], int((sys.argv[3:] + [3])[0]))
    else: fit(*sys.argv[2:6])
