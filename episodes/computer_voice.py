"""The simulator's own voice, for the science parts.   python computer_voice.py <folder with the Kokoro files> <out folder> [extra_lines]

Kokoro is open source (Apache 2.0): free, runs on this computer, and may be used in videos that earn money.
Files: kokoro-v1.0.onnx and voices-v1.0.bin from https://github.com/thewh1teagle/kokoro-onnx/releases
"""
import json, os, re, subprocess, sys
import numpy as np

VOICE, SPEED = "bf_emma", 1.2
SAY = dict(                                    # | marks a cut, so the pause can be timed to the picture (as in cairo_lines.py)
    science="Science break.",
    sees="He sees thirty-one numbers. | Mostly, how soon he gets hit.",
    does="Five times a second, he picks a speed and a direction.",
    score="Closer to koshary: points. | Getting hit: | minus twelve.",
    ppo="Then an algorithm called PPO updates the brain.",
    means="It says: learn from the taxi... | but don't overreact.",
    optimum="Scientists call this | a local optimum.",
)
SPOKEN = dict(sees="He sees thirty one numbers. Mostly, how soon he gets hit.", score="Closer to koshari... points. Getting hit... minus twelve.", ppo="Then an algorithm called P P O, updates the brain.", means="It says: learn from the taxi... but don't overreact.")


def words(x, sr, text):
    """When is every word said? A speech recogniser listens; its words are matched to ours in order."""
    from faster_whisper import WhisperModel
    from difflib import SequenceMatcher
    m = words.m = getattr(words, "m", None) or WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32); heard = [w for s in m.transcribe(y, word_timestamps=True, beam_size=3)[0] for w in s.words]
    ours = [(a.start(), a.group()) for a in re.finditer(r"\S+", text)]; key = lambda s: re.sub(r"\W", "", s.lower()); A, H = [key(w) for _, w in ours], [key(w.word) for w in heard]; at = [None] * len(A)
    for i, j, n in SequenceMatcher(None, A, H, autojunk=False).get_matching_blocks():
        for k in range(n): at[i + k] = heard[j + k].start
    loud = np.flatnonzero(np.abs(x) > .02); a, b = loud[0] / sr, loud[-1] / sr; at[0] = a
    known = [i for i, t in enumerate(at) if t is not None] + [len(at)]; T = [at[i] for i in known[:-1]] + [b]; L = [len(w) + 1 for w in A]
    for q in range(len(known) - 1):                                                       # words it misheard: spread them by length
        i, j = known[q], known[q + 1]; tot = sum(L[i:j]); s = 0
        for k in range(i, j): at[k] = T[q] + (T[q + 1] - T[q]) * s / tot; s += L[k]
    return [(c, w, round(float(t), 3)) for (c, w), t in zip(ours, at)], a, b, " ".join(w.word.strip() for w in heard)


if __name__ == "__main__":
    import soundfile as sf
    from kokoro_onnx import Kokoro
    if len(sys.argv) > 3: import importlib; M = importlib.import_module(sys.argv[3]); SAY, SPOKEN = M.SAY, M.SPOKEN                # another video's lines
    k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin"); O = sys.argv[2]; os.makedirs(O, exist_ok=True); J = f"{O}/pc.json"; out = json.load(open(J)) if os.path.exists(J) else {}
    for id, script in SAY.items():
        parts = [x.strip() for x in script.split("|")]; 
        if [q["text"] for q in out.get(id, [])] == parts: continue                               # already recorded
        text = " ".join(parts); x, sr = k.create(SPOKEN.get(id, text), voice=VOICE, speed=SPEED, lang="en-gb" if VOICE[0] == "b" else "en-us"); sf.write(f"{O}/raw.wav", x, sr); f = f"{O}/pc_{id}.wav"
        # a little speaker inside a computer: no deep bass, no sparkle
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{O}/raw.wav", "-af", "highpass=f=190,lowpass=f=6800,equalizer=f=2300:t=q:w=1.1:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-18:TP=-3", "-ar", "44100", f], check=True)
        y, sr = sf.read(f); y = y if y.ndim == 1 else y.mean(1); W, a, b, heard = words(y, sr, text); out[id] = []; n = 0
        for q in parts:                                                                   # cut in the quietest moment just before the next phrase
            w = W[n:n + len(q.split())]; n += len(w); s = w[0][2]; e = b
            if n < len(W): z = W[n][2]; L = np.abs(y[int((z - .28) * sr):int((z + .06) * sr)]); L = np.convolve(L, np.ones(441) / 441, "same"); e = z - .28 + int(L.argmin()) / sr
            if out[id]: s = cut
            cut = e; loud = np.flatnonzero(np.abs(y[int(s * sr):int(e * sr)]) > .015); s0, e0 = s + loud[0] / sr, s + loud[-1] / sr
            out[id].append(dict(file=os.path.abspath(f), a=max(s, s0 - .03), b=min(e if n < len(W) else len(y) / sr, e0 + .08), b0=e0, text=q, words=[(c, max(t, s0)) for _, c, t in w]))
        print(f"{id:9s}{b - a:5.2f} s  heard: {heard}   ", " | ".join(f"{v['a']:.2f}-{v['b0']:.2f}" for v in out[id]))
        json.dump(out, open(J, "w"), indent=0)
    json.dump(out, open(f"{O}/pc.json", "w"), indent=0); print("total", round(sum(v["b0"] - v["a"] for L in out.values() for v in L), 1), "s")
