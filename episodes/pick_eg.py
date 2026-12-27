"""Cuts the Egyptian recordings into phrases and keeps the best take of each: python pick_eg.py <hamada|gerald> <takes> <out> <listener model> [group ...]      writes <out>/<phrase>.wav

A speech recognizer (faster-whisper) listens to every take and says when each word is spoken: that is where the phrases are cut, at the nearest silence. Best = heard right, then lively
(the pitch moves), then a good speed. "?" in the list: not heard as written, so listen to it. The silence around a phrase is cut, and all phrases get the same loudness."""
import difflib, glob, os, re, subprocess, sys
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from voices_eg import groups, LOUD
SR = 24000; CUT = dict(brain_4=.22, rule3_2=.14, push_2=.16)                 # somebody is interrupted here: this much of the last word is never said
def norm(s):
    s = re.sub(r"[\u064b-\u0652\u0640]", "", s)
    for a, b in ("أا", "إا", "آا", "ىي", "ةه", "ؤو", "ئي"): s = s.replace(a, b)
    return re.sub(r"[^\u0621-\u064a]", "", s)
def lively(x):
    f, v, _ = librosa.pyin(x, fmin=60, fmax=500, sr=SR, frame_length=1536, hop_length=480); f = f[v & ~np.isnan(f)]; return (0., 0.) if len(f) < 5 else (float(np.median(f)), float(np.std(12 * np.log2(f / np.median(f)))))
def level(x): return np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, "same"))
def trim(x): on = np.where(level(x) > max(.004, level(x).max() * .035))[0]; return x[max(0, on[0] - 480):on[-1] + 1900] if len(on) else x
def hear(M, x): return [w for s in M.transcribe(librosa.resample(np.pad(x, 7200), orig_sr=SR, target_sr=16000), language="ar", beam_size=2, word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
def split(x, texts, W):
    """Where does each phrase end? Match the letters that were heard with the letters that were written, then step to the longest silence nearby."""
    if len(texts) == 1: return [x]
    L = [(c, w.start - .3 + (w.end - w.start) * i / len(norm(w.word)), w.start - .3 + (w.end - w.start) * (i + 1) / len(norm(w.word))) for w in W for i, c in enumerate(norm(w.word))]; want = "".join(map(norm, texts)); got = "".join(l[0] for l in L); near = {a + i: b + i for a, b, n in difflib.SequenceMatcher(None, want, got, autojunk=False).get_matching_blocks() for i in range(n)}
    e = level(x); q = e < max(.004, e.max() * .05); edge = np.flatnonzero(np.diff(np.r_[0, q, 0].astype(int))); S = [(a / SR, b / SR) for a, b in zip(edge[::2], edge[1::2]) if b - a > .03 * SR]; cuts, n = [0.], 0
    for t in texts[:-1]:
        n += len(norm(t)); a = max((k for k in near if k < n), default=0); b = min((k for k in near if k >= n), default=None); ta = L[near[a]][2] if near else 0; tb = L[near[b]][1] if b is not None else len(x) / SR; m = (ta + tb) / 2
        C = [s for s in S if cuts[-1] + .12 < (s[0] + s[1]) / 2 < len(x) / SR - .12]; s = max(C, key=lambda s: min(s[1] - s[0], .5) - .8 * max(0, abs((s[0] + s[1]) / 2 - m) - (tb - ta) / 2), default=(m, m)); cuts.append((s[0] + s[1]) / 2)
    cuts.append(len(x) / SR); return [x[int(a * SR):int(b * SR)] for a, b in zip(cuts, cuts[1:])]
def main(film, takes, out, model, only):
    os.makedirs(out, exist_ok=True); M = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("TH", 4)))
    for g in groups(film):
        if only and g[0][0] not in only: continue
        C = [[] for _ in g]
        for f in sorted(glob.glob(f"{takes}/{g[0][0]}.*.wav")):
            x = sf.read(f)[0].astype(np.float32); W = hear(M, x)
            for k, ((id, text, who), y) in enumerate(zip(g, split(x, [p[1] for p in g], W))):
                y = trim(y); h = "".join(w.word for w in W) if len(g) == 1 else "".join(w.word for w in hear(M, y)); ok = difflib.SequenceMatcher(None, norm(text), norm(h), autojunk=False).ratio(); hz, st = lively(y); d = len(y) / SR; r = len(norm(text)) / d
                C[k].append(dict(x=y, ok=ok, hz=hz, st=st, d=d, r=r, heard=h.strip(), take=f.split(".")[-2], worth=ok + .03 * min(st, 5) - .15 * abs(np.log(r / 12))))
        for (id, text, who), c in zip(g, C):
            if not c: print("MISSING", id, flush=True); continue
            b = max(c, key=lambda t: t["worth"]); x = b["x"]; x = x[:-1500 - int(CUT[id] * SR)] if id in CUT else x; v = np.abs(x) > .01; x = np.tanh(x * .11 / np.sqrt(np.mean(x[v] ** 2)) / .9) * .9
            n = min(len(x) // 4, 400); x[-n:] *= np.linspace(1, 0, n); sf.write(f"{out}/{id}.wav", x, SR)
            if who == "butler": os.rename(f"{out}/{id}.wav", f"{out}/{id}.high.wav"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{out}/{id}.high.wav", "-af", "rubberband=pitch=0.88:formant=preserved,volume=1.15", f"{out}/{id}.wav"], check=True); os.remove(f"{out}/{id}.high.wav")      # a deeper chest
            print(f"{'  ' if b['ok'] > .84 else '? '}{id:11s} take {b['take']} ok {b['ok']:.2f} ({' '.join('%.2f' % t['ok'] for t in c)}) {b['hz']:.0f} Hz ±{b['st']:.1f} {b['d']:.2f} s | {text} | {b['heard']}", flush=True)
if __name__ == "__main__": main(*sys.argv[1:5], sys.argv[5:])
