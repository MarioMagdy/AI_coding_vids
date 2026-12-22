"""The narrator. Lines are written with | between phrases; each phrase can then be placed on its own, so the pauses are ours.

Uses ElevenLabs (key supplied by the environment). Every line is made once and kept in <dir>; delete a file to redo it.
To use your own voice instead: record <id>.mp3 with a short breath at every |, and it is cut at the silences.
"""
import base64, hashlib, json, os, re, subprocess

NARRATOR = "bIHbv24MWmeRgasZH58o"


def _make(text, voice, stab, speed):
    body = dict(text=text, model_id="eleven_v3", voice_settings=dict(stability=stab, similarity_boost=.8, speed=speed))
    r = subprocess.run(["curl", "-sS", "-m", "90", "-X", "POST", f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                        "-H", "Content-Type: application/json", "-d", json.dumps(body)], capture_output=True, text=True)
    d = json.loads(r.stdout)
    if "audio_base64" not in d:
        raise SystemExit("voice service said no: " + str(d)[:300])
    return base64.b64decode(d["audio_base64"]), d["alignment"]


def line(folder, id, text, voice=NARRATOR, stab=.5, speed=1.0):
    os.makedirs(folder, exist_ok=True)
    mp3, js = f"{folder}/{id}.mp3", f"{folder}/{id}.json"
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
    for k, p in enumerate(out):                                        # a little air on both sides, but never into the next phrase
        lo = out[k - 1]["b0"] if k else 0
        hi = out[k + 1]["a"] if k + 1 < len(out) else b[-1] + .25
        p["b0"] = p["b"]
        p["a0"] = p["a"]
        p["a"] = max(p["a"] - .06, (lo + p["a"]) / 2 if k else 0)
        p["b"] = min(p["b"] + .16, (p["b"] + hi) / 2 if k + 1 < len(out) else hi)
    return out


def word(p, w):
    """Seconds into the phrase at which a word starts."""
    return p["chars"][p["text"].index(w)] - p["a"]
