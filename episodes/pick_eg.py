"""Cuts the Egyptian recordings into phrases and keeps the best take of each: python pick_eg.py <hamada|gerald> <takes> <out> <listener model> [group ...]      writes <out>/<phrase>.wav

A speech recognizer (faster-whisper) listens to every take and says when each word is spoken: that is where the phrases are cut, at the nearest silence. Best = heard right, then lively
(the pitch moves), then a good speed. "?" in the list: not heard as written, so listen to it. The silence around a phrase is cut, and all phrases get the same loudness."""
import difflib, glob, json, os, re, subprocess, sys
import librosa, numpy as np, soundfile as sf
from types import SimpleNamespace
from faster_whisper import WhisperModel
from voices_eg import groups, LOUD
SR = 24000; CUT = dict(brain_4=.22, rule3_2=.14, push_2=.16)                 # somebody is interrupted here: this much of the last word is never said
NUMBER = {"13": "تلتاشر", "32": "اتنين وتلاتين", "1000": "ألف", "60": "ستين", "42": "اتنين وأربعين", "768": "سبعمية تمنية وستين", "24": "أربعة وعشرين", "10": "عشرة", "9": "تسعة", "8": "تمنية", "6": "ست", "5": "خمس", "4": "أربعة", "3": "تلاتة", "2": "اتنين", "1": "واحد"}
def norm(s):
    s = re.sub(r"\d+", lambda m: NUMBER.get(m[0], m[0]), s)
    s = re.sub(r"[\u064b-\u0652\u0640]", "", s)
    for a, b in ("أا", "إا", "آا", "ىي", "ةه", "ؤو", "ئي"): s = s.replace(a, b)
    return re.sub(r"[^\u0621-\u064a]", "", s)
def lively(x):
    f, v, _ = librosa.pyin(x, fmin=60, fmax=500, sr=SR, frame_length=1536, hop_length=480); f = f[v & ~np.isnan(f)]; return (0., 0.) if len(f) < 5 else (float(np.median(f)), float(np.std(12 * np.log2(f / np.median(f)))))
def level(x): return np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, "same"))
def trim(x): on = np.where(level(x) > max(.004, level(x).max() * .035))[0]; return x[max(0, on[0] - 480):on[-1] + 1900] if len(on) else x
def listen(files, model):
    """Several takes in one go, up to 28 seconds with silence in between; the words are sorted back by their time. Next to every take: <take>.json, so that it is only listened to once."""
    F = [(f, sf.read(f)[0].astype(np.float32)) for f in files if not os.path.exists(f[:-3] + "json")]; M = F and WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("TH", 4))); F.sort(key=lambda q: -len(q[1]))
    while F:
        y, at, n = [np.zeros(SR // 3, np.float32)], [], SR // 3
        for q in list(F):
            if n + len(q[1]) < 28 * SR or not at: at.append((q[0], n / SR, (n + len(q[1])) / SR)); y += [q[1], np.zeros(int(.8 * SR), np.float32)]; n += len(q[1]) + int(.8 * SR); F.remove(q)
        W = {f: [] for f, *_ in at}
        for s in M.transcribe(librosa.resample(np.concatenate(y), orig_sr=SR, target_sr=16000), language="ar", beam_size=2, word_timestamps=True, condition_on_previous_text=False)[0]:
            for w in s.words: m = max((w.start + w.end) / 2, w.end - .25); f, t, _ = min(at, key=lambda q: max(q[1] - m, m - q[2])); W[f].append((w.word, w.start - t, w.end - t))
        for f in W: json.dump(W[f], open(f[:-3] + "json", "w"), ensure_ascii=False)
        print(len(F), "takes left", flush=True)
def split(x, texts, W):
    """Where does each phrase end? Match the letters that were heard with the letters that were written, then step to the longest silence nearby."""
    if len(texts) == 1: return [0., len(x) / SR]
    L = [(c, w.start + (w.end - w.start) * i / len(norm(w.word)), w.start + (w.end - w.start) * (i + 1) / len(norm(w.word))) for w in W for i, c in enumerate(norm(w.word))]; want = "".join(map(norm, texts)); got = "".join(l[0] for l in L); near = {a + i: b + i for a, b, n in difflib.SequenceMatcher(None, want, got, autojunk=False).get_matching_blocks() for i in range(n)}
    e = level(x); q = e < max(.004, e.max() * .05); edge = np.flatnonzero(np.diff(np.r_[0, q, 0].astype(int))); S = [(a / SR, b / SR) for a, b in zip(edge[::2], edge[1::2]) if b - a > .03 * SR]; cuts, n = [0.], 0
    for t in texts[:-1]:
        n += len(norm(t)); a = max((k for k in near if k < n), default=0); b = min((k for k in near if k >= n), default=None); ta = L[near[a]][2] if near else 0; tb = L[near[b]][1] if b is not None else len(x) / SR; m = (ta + tb) / 2
        C = [s for s in S if cuts[-1] + .12 < (s[0] + s[1]) / 2 < len(x) / SR - .12]; s = max(C, key=lambda s: min(s[1] - s[0], .5) - .8 * max(0, abs((s[0] + s[1]) / 2 - m) - (tb - ta) / 2), default=(m, m)); cuts.append((s[0] + s[1]) / 2)
    return cuts + [len(x) / SR]
def main(film, takes, out, model, only):
    os.makedirs(out, exist_ok=True); G = [g for g in groups(film) if not only or g[0][0] in only]; takes_of = lambda g: sorted(glob.glob(f"{takes}/{g[0][0]}.*.wav")); listen([f for g in G for f in takes_of(g)], model)
    for g in G:
        C = [[] for _ in g]
        for f in takes_of(g):
            x = sf.read(f)[0].astype(np.float32); W = [SimpleNamespace(word=a, start=b, end=c) for a, b, c in json.load(open(f[:-3] + "json"))]; E = split(x, [p[1] for p in g], W); E_ = list(zip(E, E[1:]))
            Y = [trim(x[int(a * SR):int(b * SR)]) for a, b in E_]; H = ["".join(w.word for w in W if a <= (w.start + w.end) / 2 < b) if len(g) > 1 else "".join(w.word for w in W) for a, b in E_]
            for k, ((id, text, who), y, h) in enumerate(zip(g, Y, H)):
                ok = difflib.SequenceMatcher(None, norm(text), norm(h), autojunk=False).ratio(); hz, st = lively(y); d = len(y) / SR; r = len(norm(text)) / d
                C[k].append(dict(x=y, ok=ok, hz=hz, st=st, d=d, r=r, heard=h.strip(), take=f.split(".")[-2], worth=ok - .1 * (hz == 0) + .03 * min(st, 5) - .15 * abs(np.log(r / 12))))
        for (id, text, who), c in zip(g, C):
            if not c: print("MISSING", id, flush=True); continue
            b = max(c, key=lambda t: t["worth"]); x = b["x"]; x = x[:-1500 - int(CUT[id] * SR)] if id in CUT else x; v = np.abs(x) > .01; x = np.tanh(x * .11 / np.sqrt(np.mean(x[v] ** 2)) / .9) * .9
            n = min(len(x) // 4, 400); x[-n:] *= np.linspace(1, 0, n); sf.write(f"{out}/{id}.wav", x, SR)
            if who == "butler": os.rename(f"{out}/{id}.wav", f"{out}/{id}.high.wav"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{out}/{id}.high.wav", "-af", "rubberband=pitch=0.88:formant=preserved,volume=1.15", f"{out}/{id}.wav"], check=True); os.remove(f"{out}/{id}.high.wav")      # a deeper chest
            print(f"{'  ' if b['ok'] > .84 else '? '}{id:11s} take {b['take']} ok {b['ok']:.2f} ({' '.join('%.2f' % t['ok'] for t in c)}) {b['hz']:.0f} Hz ±{b['st']:.1f} {b['d']:.2f} s | {text} | {b['heard']}", flush=True)
if __name__ == "__main__": main(*sys.argv[1:5], sys.argv[5:])
