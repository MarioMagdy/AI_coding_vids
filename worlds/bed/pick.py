"""Listens to every take and measures it: python pick.py <takes folder> <out.json> [part of n]     Then: python pick.py cut <takes folder> <out folder> name=take ...

For every take: what a speech recogniser hears, when each word is said, how high and how loud the voice is, and how much of it is voiced (a whisper is not)."""
import glob, json, os, re, sys, warnings; import numpy as np; warnings.filterwarnings("ignore")
clean = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()

def listen(files, threads=2):
    import librosa; from faster_whisper import WhisperModel; m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", threads))); out = {}
    for f in files:
        x, sr = librosa.load(f, sr=16000); f0, v, _ = librosa.pyin(x, fmin=60, fmax=500, sr=sr, hop_length=512); q = f0[v]; r = librosa.feature.rms(y=x)[0]; s, _ = m.transcribe(x, beam_size=5, word_timestamps=True); w = [(round(k.start, 3), round(k.end, 3), k.word.strip()) for a in s for k in a.words]
        out[os.path.basename(f)[:-4]] = dict(words=w, dur=round(len(x) / sr, 2), pitch=round(float(np.median(q)) if len(q) else 0), low=round(float(np.percentile(q, 10)) if len(q) else 0), high=round(float(np.percentile(q, 90)) if len(q) else 0), voiced=round(float(v.mean()), 2), loud=round(20 * np.log10(np.percentile(r, 90) + 1e-9), 1))
    return out

if __name__ == "__main__":
    a = sys.argv
    if a[1] != "cut":
        L = sorted(glob.glob(a[1] + "/*.wav")); L = [f for f in L if len(a) < 5 or any(re.match(p, os.path.basename(f)) for p in a[4:])] if len(a) > 4 else L; L = L[int(a[3].split("/")[0])::int(a[3].split("/")[1])] if len(a) > 3 else L; json.dump(listen(L), open(a[2], "w"))
