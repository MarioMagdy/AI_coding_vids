"""The narrator. Lines are written with | between phrases; each phrase can then be placed on its own, so the pauses are ours.

Uses ElevenLabs (key supplied by the environment). Every line is made once and kept in <dir>; delete a file to redo it.
To use your own voice instead: record <id>.mp3 with a clear pause at every |, and put it there without its .json file.
"""
import base64, hashlib, json, os, re, subprocess
import numpy as np

NARRATOR = "bIHbv24MWmeRgasZH58o"


def _make(text, voice, stab, speed):
    body = dict(text=text, model_id="eleven_v3", voice_settings=dict(stability=stab, similarity_boost=.8, speed=speed))
    r = subprocess.run(["curl", "-sS", "-m", "90", "-X", "POST", f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                        "-H", "Content-Type: application/json", "-d", json.dumps(body)], capture_output=True, text=True)
    d = json.loads(r.stdout)
    if "audio_base64" not in d:
        raise SystemExit("voice service said no: " + str(d)[:300])
    return base64.b64decode(d["audio_base64"]), d["alignment"]


def silences(mp3):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp3, "-af", "silencedetect=n=-36dB:d=0.1", "-f", "null", "-"], capture_output=True, text=True).stderr
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout)
    a, b = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(a, b + [end])), end


def recorded(mp3, text):
    """Your own recording: find the pauses, cut at the longest ones. Word times inside a phrase are estimated from its length."""
    (gaps, end), said = silences(mp3), [re.sub(r"\[[^\]]*\]", "", p).strip() for p in text.split("|")]
    first = gaps[0][1] if gaps and gaps[0][0] < .05 else 0
    last = gaps[-1][0] if gaps and gaps[-1][1] > end - .06 else end
    inner = sorted(sorted((g for g in gaps if g[0] > first and g[1] < last), key=lambda g: g[0] - g[1])[:len(said) - 1])
    if len(inner) < len(said) - 1:
        raise SystemExit(f"{mp3}: heard {len(inner) + 1} phrases, the script has {len(said)}. Leave a clear pause at every |")
    A, B = [first] + [g[1] for g in inner], [g[0] for g in inner] + [last]
    return [dict(file=os.path.abspath(mp3), a=max(0, x - .06), b=min(end, y + .16), a0=x, b0=y, text=t, chars=[x + (y - x) * i / len(t) for i in range(len(t))]) for x, y, t in zip(A, B, said)]


def line(folder, id, text, voice=NARRATOR, stab=.5, speed=1.0):
    os.makedirs(folder, exist_ok=True)
    mp3, js = f"{folder}/{id}.mp3", f"{folder}/{id}.json"
    if os.path.exists(mp3) and not os.path.exists(js):
        return recorded(mp3, text)
    clean = re.sub(r"\s*\|\s*", " ", text)
    key = hashlib.sha1(json.dumps([clean, voice, stab, speed]).encode()).hexdigest()
    old = json.load(open(js)) if os.path.exists(js) else {}
    if old.get("key") != key:
        audio, al = _make(clean, voice, stab, speed)
        open(mp3, "wb").write(audio)
        old = dict(key=key, text=clean, al=al)
        json.dump(old, open(js, "w"))
    ch, a, b = old["al"]["characters"], old["al"]["character_start_times_seconds"], old["al"]["character_end_times_seconds"]
    said, out, pos = "".join(ch), [], 0
    for p in text.split("|"):
        p = re.sub(r"\[[^\]]*\]", "", p).strip()
        i = said.index(p, pos)
        j = i + len(p) - 1
        pos = j + 1
        out.append(dict(file=os.path.abspath(mp3), a=a[i], b=b[j], text=p, chars=a[i:j + 1]))
    gaps = silences(mp3)[0]
    for p in out:                                                      # the service reports phrase ends late; listen for the real one
        for x, y in gaps:
            if p["a"] + .12 < x < p["b"] and y >= p["b"] - .04: p["b"] = x
    for k, p in enumerate(out):                                        # a little air on both sides, but never into the next phrase
        lo = out[k - 1]["b0"] if k else 0
        hi = out[k + 1]["a"] if k + 1 < len(out) else b[-1] + .25
        p["b0"] = p["b"]
        p["a0"] = p["a"]
        p["a"] = max(p["a"] - .06, (lo + p["a"]) / 2 if k else 0)
        p["b"] = min(p["b"] + .16, (p["b"] + hi) / 2 if k + 1 < len(out) else hi)
    return early(mp3, out)


def early(mp3, out):
    """The service also reports many phrase starts late, up to .4 s, which clips the first sound ("Ten!" became "en!"). Listen for the real start.
    p["lead"]: this much sound before p["a"] belongs to the phrase. p["bp"]: stop playing here, so the next phrase is not heard early.
    Both only change what is played, never the timing of the pictures."""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); e = np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same"))
    for k, p in enumerate(out):
        stop, i = int((out[k - 1]["b0"] if k else 0) * 16000), min(int(p["a"] * 16000), len(e) - 1); j = i
        while j > stop and e[j] > .012: j -= 16
        p["lead"] = round(min(.5, (i - j) / 16000 + .02 if i - j > 160 else 0, p["a"] - stop / 16000), 3); p["bp"] = p["b"]
        if k: q = out[k - 1]; q["bp"] = min(q["b"], max(q["b0"], p["a"] - p["lead"]))
    return out


def word(p, w):
    """Seconds into the phrase at which a word starts."""
    return p["chars"][p["text"].index(w)] - p["a"]
