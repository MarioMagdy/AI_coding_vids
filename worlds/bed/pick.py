"""Listens to every take and measures it: python pick.py <takes folder> <out.json> [part of n]     Then: python pick.py cut <takes folder> <out folder> <heard.json> ... name=take[:speed] ...

For every take: what a speech recogniser hears, when each word is said, how high and how loud the voice is, and how much of it is voiced (a whisper is not)."""
import glob, json, os, re, sys, warnings; import numpy as np; warnings.filterwarnings("ignore")
clean = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()

def listen(files, threads=2):
    import librosa; from faster_whisper import WhisperModel; m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", threads))); out = {}
    for f in files:
        x, sr = librosa.load(f, sr=16000); f0, v, _ = librosa.pyin(x, fmin=60, fmax=500, sr=sr, hop_length=512); q = f0[v]; r = librosa.feature.rms(y=x)[0]; s, _ = m.transcribe(x, beam_size=5, word_timestamps=True); w = [(round(k.start, 3), round(k.end, 3), k.word.strip()) for a in s for k in a.words]
        out[os.path.basename(f)[:-4]] = dict(words=w, dur=round(len(x) / sr, 2), pitch=round(float(np.median(q)) if len(q) else 0), low=round(float(np.percentile(q, 10)) if len(q) else 0), high=round(float(np.percentile(q, 90)) if len(q) else 0), voiced=round(float(v.mean()), 2), loud=round(20 * np.log10(np.percentile(r, 90) + 1e-9), 1))
    return out

# ---- cutting: every line gets its own sound file and the times of the words in the script (not of what the recogniser thought it heard)
LAWYER = dict(two_feet="Two feet on the floor", keep1="And how much of the bed can we keep", most="Most of it", lovely1="Lovely", keep2="And how much of the bed can we keep", none2="None", flat="Is there anything else flat", todoor="To the door without falling", keep3="And how much of the bed can we keep", oh="Oh", wheels="It has wheels", four="Four times wonderful", keep4="And how much of the bed can we keep", same="The same", lovely4="Lovely",
              seven="Seven o'clock", objection="Objection", keep6="And how much of the bed can we k", _x="None None of the bed")
MOTHER = dict(noon="It's almost noon", pay="Pay", and_you="And you"); SCARED = dict(none6="None", none_bed="None of the bed")

def place(script, heard, dur):
    """When each word of the script is said."""
    import difflib; A, B = [clean(w)[0] for w in script], [(clean(w) or [""])[0] for *_, w in heard]; T = [None] * len(A)
    for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and i1 - i0 == j1 - j0):
            for i, j in zip(range(i0, i1), range(j0, j1)): T[i] = list(heard[j][:2])
        elif tag == "replace": a, b = heard[j0][0], heard[j1 - 1][1]; n = i1 - i0; [T.__setitem__(i0 + k, [a + (b - a) * k / n, a + (b - a) * (k + 1) / n]) for k in range(n)]
    for i in range(len(T)):
        if T[i] is None: a = T[i - 1][1] if i and T[i - 1] else 0; k = next((k for k in range(i, len(T)) if T[k]), None); b = T[k][0] if k else dur; n = (k or len(T)) - i; T[i] = [a, a + (b - a) / max(1, n)]
    return T

def cut(folder, out, heard, want):
    import soundfile as sf, voices; H = {}; [H.update(json.load(open(h))) for h in heard]; os.makedirs(out, exist_ok=True); V = {}
    def squeeze(x, sr, words, most):
        """A pause inside a line gets shorter: nothing longer than `most` seconds. The pauses between lines are the timeline's business."""
        h = sr // 100; e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); low = e < .045 * np.percentile(e, 97); keep = np.ones(len(x), bool); i = 0
        while i < len(low):
            j = i
            while j < len(low) and low[j]: j += 1
            if j - i > most * 100 and i > 0 and j < len(low): m = int(most * 50); keep[(i + m) * h:(j - m) * h] = False
            i = max(j, i + 1)
        c = np.concatenate([[0], np.cumsum(keep)]) / sr; at = lambda t: float(c[int(np.clip(t * sr, 0, len(x)))]); return x[keep], [(at(a), at(b), w) for a, b, w in words]
    def save(k, x, sr, words, sp=1):
        x, words = squeeze(x, sr, words, .20 if k.startswith("m_") else .34)
        e = np.array([np.sqrt((x[i:i + sr // 25] ** 2).mean()) for i in range(0, len(x), sr // 25)]); n = int(.008 * sr); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); sf.write(f"{out}/{k}.wav", x / np.abs(x).max() * .9, sr, subtype="PCM_16")
        V[k] = dict(wav=k + ".wav", dur=round(len(x) / sr, 3), words=[(round(max(0, a), 3), round(min(len(x) / sr, b), 3), w) for a, b, w in words], loud=[(round(i * .04 + .02, 2), round(float(min(1, v / (np.percentile(e, 90) + 1e-9))), 2)) for i, v in enumerate(e)]); V[k].update(dict(sp=sp) if sp != 1 else {})
    def sound(x, sr, a, b, floor=.035):
        """The part between a and b in which something is heard, and a little air."""
        h = sr // 100; e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); q = floor * np.percentile(e, 97); i, j = int(a * 100), min(len(e) - 1, int(b * 100)); k = [n for n in range(i, j) if e[n] > q]; return (max(a, k[0] / 100 - .03), min(b, k[-1] / 100 + .09)) if k else (a, b)
    def best(name, script):
        import difflib; S = " ".join(clean(script)); C = [k for k in H if re.fullmatch(name + r"_\d+", k)]; return max(C, key=lambda k: difflib.SequenceMatcher(None, S, " ".join(clean(" ".join(w for *_, w in H[k]["words"])))).ratio())
    def take(name, script): t, _, sp = want.get(name, "").partition(":"); k = f"{name}_{t}" if t else best(name, script); x, sr = sf.read(f"{folder}/{k}.wav"); return k, x if x.ndim == 1 else x.mean(1), sr, float(sp or 1)
    for n, (text, _) in voices.ME.items(): k, x, sr, sp = take(n, text); w = [q for q in re.split(r"[ ]+", text.strip())]; T = place(w, H[k]["words"], len(x) / sr); a, b = sound(x, sr, 0, len(x) / sr); save(n, x[int(a * sr):int(b * sr)], sr, [(p - a, q - a, z) for (p, q), z in zip(T, w)], sp)
    for name, parts in (("brain", LAWYER), ("mum", MOTHER), ("scared", SCARED)):
        for part, (key, text) in enumerate(parts.items()):
            if key[0] == "_": continue
            script = [w for t in parts.values() for w in t.split()]; first = sum(len(t.split()) for t in list(parts.values())[:part]); L = text.split(); own = want.get(key); k, x, sr, sp = take(name, " ".join(script)) if not own else (f"{name}_{own.split(':')[0]}", *(lambda q: (q[0] if q[0].ndim == 1 else q[0].mean(1), q[1]))(sf.read(f"{folder}/{name}_{own.split(':')[0]}.wav")), float((own.split(":") + ["1"])[1])); T = place(script, H[k]["words"], len(x) / sr); T0, T1 = T[first], T[first + len(L) - 1]
            lo = T[first - 1][1] if first else 0; hi = T[first + len(L)][0] if first + len(L) < len(T) else len(x) / sr; a, b = sound(x, sr, max(lo + .02, T0[0] - .18), min(hi - .02, T1[1] + .30)); b = T1[0] + .13 if key == "keep6" else b; save(key, x[int(a * sr):int(b * sr)], sr, [(p - a, q - a, z) for (p, q), z in zip(T[first:first + len(L)], L)], sp)
    for n in ("mm1", "mm2"): k, x, sr, sp = take(n, "Mm hm"); a, b = sound(x, sr, 0, len(x) / sr, .06); save(n, x[int(a * sr):int(b * sr)], sr, [(0, b - a, "Mm-hm")], sp)
    json.dump(V, open(out + "/voice.json", "w"), indent=0, default=float); print(len(V), "lines,", round(sum(v["dur"] for v in V.values()), 1), "seconds")

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "cut": R = a[4:]; cut(a[2], a[3], [r for r in R if r.endswith(".json")], dict(r.split("=") for r in R if "=" in r))
    else:
        L = sorted(glob.glob(a[1] + "/*.wav")); L = [f for f in L if any(re.match(p, os.path.basename(f)) for p in a[4:])] if len(a) > 4 else L; L = L[int(a[3].split("/")[0])::int(a[3].split("/")[1])] if len(a) > 3 else L; json.dump(listen(L), open(a[2], "w"), default=float)
