"""A 35 second test of RULES.md: the same Susan, but the narrator reacts and she answers back.   python denial.py <kokoro folder> <voice folder>

He: the ElevenLabs narrator, with acting directions in [brackets]. She: a flat computer voice, because she is a machine that sees no problem.
"""
import json, os, subprocess, sys, numpy as np, soundfile as sf
sys.path += [os.path.dirname(os.path.abspath(__file__)) + "/../../render", os.path.dirname(os.path.abspath(__file__)) + "/../../episodes"]; import voice
HE = dict(
    a="[warm] This is Susan. | [proud] It took her twenty generations to learn not to bump into things. | [confident] Watch. She won't touch a sin-",
    b="[quiet, stunned] Susan. | [worried] What was that?",
    c="[alarmed] That was the cat!",
    d="[deadpan] Yes, Susan. | [tired] It got dark.",
    e="[suspicious] Zero? | [slowly, realizing] Hang on. Are you driving... backwards?",
    f="[groans] Oh, that's brilliant. | [defeated] That's brilliant, and I hate it.",      # only the second half is used
)
SHE = dict(what="What was what?", felt="I felt nothing.", no1="Nothing.", no2="Nope.", no3="Nope!", no4="Nope.", dark="Did it get dark?", zero="Zero bumps. Perfect score.", front="The bumper is on the front.")

FAST = 1.08                                                                   # he talks a bit faster than the service makes him

if __name__ == "__main__":
    K, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); V = {}
    for id, text in HE.items():
        for k, p in enumerate(voice.line(O + "/he", id, text)):
            w = f"{O}/{id}{k}.wav"; a = max(0, p["a"] - p.get("lead", 0)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(p["bp"] - a), "-i", p["file"], "-af", f"atempo={FAST}", "-ac", "1", "-ar", "44100", w], check=True)
            c, t, words = p["chars"], p["text"], []; i = 0
            for q in t.split(" "): words.append([q, round((c[min(i, len(c) - 1)] - a) / FAST, 3)]); i += len(q) + 1
            V[f"{id}{k}"] = [dict(file=w, a=0, b=(p["bp"] - a) / FAST, b0=(p["b0"] - a) / FAST, text=t, words=words, who="he")]; print(f"{id}{k} {p['b0'] - a:.2f} s  {t}")
    from kokoro_onnx import Kokoro; k = Kokoro(f"{K}/kokoro-v1.0.onnx", f"{K}/voices-v1.0.bin")
    for id, t in SHE.items():
        x, sr = k.create(t, voice="bf_emma", speed=.92, lang="en-gb"); on = np.nonzero(np.abs(x) > .012)[0]; x = x[max(0, on[0] - 600):on[-1] + 1500]; x = np.interp(np.arange(0, len(x), 1.16), np.arange(len(x)), x); m = np.arange(len(x)) / sr; x = x * (.93 + .07 * np.sin(6.283 * 48 * m))      # smaller and more tin
        w = f"{O}/{id}.wav"; sf.write(w, x, sr); d = len(x) / sr; n = len(t); V[id] = [dict(file=w, a=0, b=d, b0=d - .05, text=t, words=[[q, round(d * t.index(q) / n, 3)] for q in t.split(" ")], who="she")]; print(f"{id} {d:.2f} s  {t}")
    json.dump(V, open(O + "/pc.json", "w"))
