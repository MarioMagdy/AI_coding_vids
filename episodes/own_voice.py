"""Cuts somebody's own recording of the script into phrases: python own_voice.py <hamada|gerald> <out> <listener model> <recording> [more recordings]      writes <out>/<phrase>.wav, like pick_eg.py

One long file is enough: read the script from top to bottom, stumble, swear, say a line again. A speech recognizer writes down every word with its time, the words are laid along the script,
and of every line the LAST good attempt is used. Lines it cannot find are listed at the end. A file from the script page's recorder has the start and end of every line written into it, so there it only checks the words. Then: pack_eg.py <out> <voice> as-is, and cairo_eg.py as usual."""
import difflib, json, os, subprocess, sys
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from pick_eg import CUT, SR, level, norm, trim
from voices_eg import phrases
like = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()

def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", "highpass=f=70,afftdn=nr=8:nf=-45", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)

def quiet(x):
    """[(from, to)] in seconds: every silence of a tenth of a second or more. Speech is whatever is well above the noise of the room."""
    e = level(x)[::240]; floor, loud = np.percentile(e, 10), np.percentile(e, 95); q = e < max(floor * 2, loud * .012); k = np.flatnonzero(np.diff(np.r_[0, q, 0].astype(int))); return [(float(a) / 100, float(b) / 100) for a, b in zip(k[::2], k[1::2]) if b - a >= 10], 20 * np.log10(loud / max(floor, 1e-6))

def lay(W, T):
    """The best way to lay the words that were heard along the script: [(phrase, first word, last word + 1, how alike)]. Going on is free, saying it again costs little, jumping costs more, words that fit nowhere are skipped."""
    N, K = [norm(w[0]) for w in W], len(T); hit = [[] for _ in W]
    for i in range(len(W)):
        for q, t in enumerate(T):
            s, m = "", None
            for j in range(i, min(len(W), i + 24)):
                if j > i and W[j][1] - W[j - 1][2] > 2.5: break
                s += N[j]
                if len(s) > 1.5 * len(t) + 3: break
                if len(s) > .55 * len(t): r = like(s, t); m = max(m or (0, 0), (r, j + 1))
            if m and m[0] > .62: hit[i].append((q, m[1], m[0]))
    best = [{-1: (0., None)}] + [{} for _ in W]
    for i in range(len(W)):
        for p, (v, _) in list(best[i].items()):
            def put(j, k, v, how):
                if k not in best[j] or v > best[j][k][0]: best[j][k] = (v, how)
            put(i + 1, p, v - .25 * len(N[i]), (i, p, None))
            for q, j, r in hit[i]: put(j, q, v + len(T[q]) * (2 * r - 1) - (0 if q == p + 1 else .3 if q == p else 1.5 * (q - p - 1) if q > p else 3), (i, p, (q, i, j, r)))
    p = max(best[-1], key=lambda k: best[-1][k][0]); i, out = len(W), []
    while best[i][p][1]:
        a, b, h = best[i][p][1]
        if h: out.append(h)
        i, p = a, b
    return out[::-1]

def marks(f):
    """[[phrase, start, end, what the browser heard]] from the recorder on the script page, or nothing."""
    t = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=lines", "-of", "json", f], capture_output=True, check=True).stdout).get("format", {}).get("tags", {}).get("lines"); return json.loads(t) if t else []

def save(x, id, out):
    y = trim(x); y = y[:-1500 - int(CUT[id] * SR)] if id in CUT else y; v = np.abs(y) > .1 * np.abs(y).max(); y = np.tanh(y * .11 / np.sqrt(np.mean(y[v] ** 2)) / .9) * .9
    n = min(len(y) // 4, 400); y[-n:] *= np.linspace(1, 0, n); sf.write(f"{out}/{id}.wav", y, SR); return len(y) / SR

def marked(film, out, model, files):
    """Cut at the marks, then listen to the file once: "?" = the words differ from the script, so change the caption or ask."""
    M, P, got = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("TH", 4))), {i: t for i, t, _ in phrases(film)}, {}
    for f in files:
        x = load(f); W = [w for s in M.transcribe(librosa.resample(x, orig_sr=SR, target_sr=16000), language="ar", beam_size=2, word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
        for id, a, b, h in marks(f): got[id] = (x[int(max(0, a - .05) * SR):int((b + .15) * SR)], h, "".join(w.word for w in W if a - .3 < max((w.start + w.end) / 2, w.end - .25) < b + .3).strip())
    for id, t in P.items():
        if id not in got: print(f"MISSING     {id:11s} {t}"); continue
        x, h, w = got[id]; r = max(like(norm(w), norm(t)), like(norm(h), norm(t)))
        print(f"{'  ' if r > .8 else '? '}{id:11s} {r:.2f}  {save(x, id, out):.2f} s | {t} | {w} | {h}", flush=True)
    print(f"{len(got)} of {len(P)} lines in the file")

def main(film, out, model, files):
    if all(marks(f) for f in files): os.makedirs(out, exist_ok=True); return marked(film, out, model, files)
    os.makedirs(out, exist_ok=True); P = phrases(film); T = [norm(t) for _, t, _ in P]; M = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("TH", 4))); X, W, t = [], [], 0.
    for n, f in enumerate(files):
        x = load(f); X += [x, np.zeros(SR, np.float32)]; w = f"{out}/heard_{n}.json"                                                       # listened to once; delete it for a new recording
        if not os.path.exists(w): json.dump([(w.word, w.start, w.end) for s in M.transcribe(librosa.resample(x, orig_sr=SR, target_sr=16000), language="ar", beam_size=2, word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words if norm(w.word)], open(w, "w"), ensure_ascii=False)
        W += [(a, b + t, c + t) for a, b, c in json.load(open(w))]
        t += len(x) / SR + 1
    x = np.concatenate(X); Q, room = quiet(x); print(f"{t:.0f} s of recording, {len(W)} words, speech is {room:.0f} dB above the room" + ("" if room > 30 else ": NOISY"), flush=True)
    A = lay(W, T); done = {}; mid = [max((a + b) / 2, b - .25) for _, a, b in W]                                                              # where a word surely is: its start is often stamped too early, in the silence before it
    E = [0.] + [m for a, b in Q for m in (a, b)] + [t]; talk = [(a, b) for a, b in zip(E[::2], E[1::2]) if b - a > .12]                        # stretches of speech; very short words are often dropped by the listener, so play them to it alone
    for q, i, j, r in A:
        lo, hi, a0, b0 = mid[i - 1] if i else 0, mid[j] if j < len(W) else t, mid[i], mid[j - 1]
        size = lambda k: k[1] - k[0]; b4 = [k for k in Q if k[1] > lo and k[0] < a0 and k[1] < b0 + .3]; start = ([k for k in b4 if size(k) >= .2][-1:] or [max(b4, key=size)])[0][1] - .06 if b4 else W[i][1] - .05      # the nearest real silence before it, and after it
        af = [k for k in Q if k[0] > max(start + .15, b0 - .15) and k[0] < max(hi, start + .5)]; end = ([k for k in af if size(k) >= .2][:1] or [max(af, key=size)])[0][0] + .12 if af else max(W[j - 1][2] + .05, start + .3)
        more = [k for k in Q if k[0] > end and k[0] < hi - .2 and size(k) >= .2]
        while more and sum(max(0, min(d, end) - max(c, start)) for c, d in talk) < len(T[q]) / 20: end = more.pop(0)[0] + .12                 # nobody talks that fast: the rest of the line comes after a pause
        done.setdefault(q, []).append((r, max(0, start), end, "".join(w[0] for w in W[i:j]).strip()))
    keep = {q: next(c for c in reversed(C) if c[0] > max(d[0] for d in C) - .12) for q, C in done.items()}
    for q in [q for q in range(len(P)) if q not in keep]:
        lo = max((keep[k][2] for k in keep if k < q), default=0); hi = min((keep[k][1] for k in keep if k > q), default=t); C = []
        for a, b in talk:
            if a > lo - .05 and b < hi + .05 and b - a < 1.5 + len(T[q]) / 5:
                y = np.r_[np.zeros(9600), librosa.resample(x[int(a * SR):int(b * SR)], orig_sr=SR, target_sr=16000), np.zeros(9600)].astype(np.float32); h = "".join(s.text for s in M.transcribe(np.r_[y, y], language="ar", beam_size=2, condition_on_previous_text=False)[0]); n = norm(h); C.append((max(like(n, T[q] * 2), like(n, T[q])), a - .04, b + .1, h.strip()))
        C = [c for c in C if c[0] > .5]
        if C: keep[q] = [c for c in C if c[0] > max(C)[0] - .12][-1]
    for q, (id, text, who) in enumerate(P):
        if q not in keep: print(f"MISSING     {id:11s} {text}"); continue
        r, a, b, h = keep[q]; d = save(x[int(max(0, a) * SR):int(b * SR)], id, out); print(f"{'  ' if r > .8 else '? '}{int(a // 60)}:{a % 60:04.1f}  {id:11s} {r:.2f} of {len(done.get(q, [0]))}  {d:.2f} s | {text} | {h}")
    json.dump({P[q][0]: keep[q][1:3] for q in keep}, open(f"{out}/where.json", "w")); print(f"{len(keep)} of {len(P)} lines found"); return keep
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
