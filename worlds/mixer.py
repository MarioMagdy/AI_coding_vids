"""The last step for every world: noises + music + voice, then joined with the silent film. Used by <world>/noises.py."""
import json, os, subprocess, sys, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/../render"); from sound import SR, mix; from scipy.io import wavfile; from scipy.signal import butter, sosfilt
T = lambda d: np.arange(int(d * SR)) / SR


def put(n, *k):
    """Several sounds in one: (when, sound, loudness)."""
    b = np.zeros(int(n * SR))
    for t, x, g in k: i = int(t * SR); x = x[:len(b) - i]; b[i:i + len(x)] += x * g
    return b


def build(argv, FX, tune, fx_gain=.8, music=.8, bed=None):
    """argv: cues.json, voice folder, silent film, finished film. tune(kind, seconds) -> mono. bed(shot) -> a sound under the whole shot, or None."""
    cues, voice, silent, out = argv; Q = json.load(open(cues)); V = json.load(open(voice + "/pc.json")); N = int(sum(s["dur"] for s in Q) * SR); fx, mu, vo = np.zeros((N + 3 * SR, 2)), np.zeros(N + SR), np.zeros(N + SR)
    for i, s in enumerate(Q):
        for n, t, g in s["sfx"]: mix(fx, FX[n](), s["at"] + t, g * fx_gain)
        if bed and (x := bed(s)) is not None: mix(fx, x, s["at"], 1)
        for id, t in s["say"]:
            v = V[id][0]; sr, x = wavfile.read(v["file"]); x = x.astype(float) / 32768; x = x if x.ndim == 1 else x.mean(1); x = x[int(v["a"] * sr):int(v["b"] * sr)]; x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); x *= .13 / np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean()); j = int((s["at"] + t) * SR); vo[j:j + len(x)] += x
        if s["music"] and (i == 0 or Q[i - 1]["music"] != s["music"]):
            d, k = 0, i
            while k < len(Q) and Q[k]["music"] == s["music"]: d += Q[k]["dur"]; k += 1
            x = tune(s["music"], d); n = int(.05 * SR); x[-n:] *= np.linspace(1, 0, n); j = int(s["at"] * SR); mu[j:j + len(x)] += x
    talk = np.clip(sosfilt(butter(1, 3, "low", fs=SR, output="sos"), (np.abs(vo) > .01).astype(float)) * 1.6, 0, 1); o = fx[:N] * (1 - .45 * talk[:N, None]) + (mu[:N] * (1 - .55 * talk[:N]))[:, None] * music + vo[:N, None] * 1.5; o = np.tanh(o * 1.1); o = o / np.abs(o).max() * .9
    wavfile.write(out + ".wav", SR, (o * 32767).astype(np.int16)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", out + ".wav", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-2:LRA=11,aresample=48000,alimiter=limit=.78:level=false", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True); os.remove(out + ".wav"); print(f"{N / SR:.1f} s")
