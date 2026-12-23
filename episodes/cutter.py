"""Turns a list of shots and spoken phrases into an edit the renderer and the sound builder both understand."""
import json, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "render"))
import voice


def said(p, t):
    """One phrase on the timeline. Its first sound may begin a little before t (see voice.early)."""
    k = p.get("lead", 0); return dict(file=p["file"], a=p["a"] - k, b=p.get("bp", p["b"]), t=round(t - k, 3), text=p["text"])


class Edit:
    def __init__(self, voices, lines): self.dir, self.lines, self.shots, self.p = voices, lines, [], {}
    def phrases(self, id):
        if id not in self.p: self.p[id] = voice.line(self.dir, id, self.lines[id])
        return self.p[id]

    def shot(self, name, dur=None, say=(), tail=.45, **k):
        """say: ("line", phrase number, when). when is seconds into the shot, or "+0.3" for 0.3 s after the previous phrase ends."""
        end, V, self.at = 0.0, [], {}
        for id, n, when in say:
            p = self.phrases(id)[n]
            t = end + float(when) if isinstance(when, str) else when
            V.append(said(p, t))
            self.at[id, n] = t; end = t + p["b"] - p["a"]
        s = dict(name=f"{len(self.shots) + 1:02d}_{name}", dur=round(dur if dur is not None else end + tail, 2), voice=V, **k)
        for key in ("text", "sfx", "cards", "after", "hush", "speed", "plot"):                     # these may be written as functions of the spoken words
            if callable(s.get(key)): s[key] = s[key](self)
        self.shots.append(s); return s

    def t(self, id, n, word=None, plus=0.0):
        """When a phrase (or a word in it) is heard, in seconds into the current shot."""
        return round(self.at[id, n] + (voice.word(self.phrases(id)[n], word) if word else .06) + plus, 3)
    def end(self, id, n, plus=0.0): p = self.phrases(id)[n]; return round(self.at[id, n] + p["b0"] - p["a"] + plus, 3)

    def save(self, path):
        json.dump(self.shots, open(path, "w"), ensure_ascii=False)
        for s in self.shots:                                              # nobody may run out of film
            if not s.get("data"): continue
            T, left, t = film(f"{os.path.dirname(path)}/data/{s['data']}")[0]["T"] / 50, s["dur"], s.get("t0", 0)
            for d, q in s.get("speed", [[1e9, 1]]): k = min(d, left); t += k * q; left -= k
            if t > T + .02: print(f"!! {s['name']} needs {t:.1f} s of film, the tape has {T:.1f}")
        at, n = 0.0, 0; ts = lambda x: f"{int(x // 3600):02d}:{int(x // 60 % 60):02d}:{int(x % 60):02d},{int(x * 1000 % 1000):03d}"
        with open(path.replace(".json", ".srt"), "w") as f:               # subtitles, straight from the narration
            for s in self.shots:
                for v in s["voice"]: n += 1; f.write(f"{n}\n{ts(at + v['t'])} --> {ts(at + v['t'] + v['b'] - v['a'])}\n{v['text']}\n\n")
                at += s["dur"]
        print(f"{len(self.shots)} shots, {at:.1f} s"); return at


def film(path):
    raw = open(path, "rb").read(); n = int(np.frombuffer(raw[:4], np.uint32)[0]); return json.loads(raw[4:4 + n]), np.frombuffer(raw[4 + n:], np.float32)


def out_of_the_way(path, grid, who, t0, dur, off, r=2.2):
    """Who may stay in a follow shot: everyone who never walks between the camera (at who + off) and the one we follow."""
    h, F = film(path); T = range(int(t0 * h["fps"]), int((t0 + dur) * h["fps"]), 5); pos = {}
    for e in h["eps"]:
        gx, gy = (e["who"] % grid[0]) * grid[1] + grid[3], (e["who"] // grid[0]) * grid[2] + grid[4]; x0, y0 = F[e["off"]:e["off"] + 2]
        for t in T:
            if e["a"] <= t < e["a"] + e["n"]: o = e["off"] + (t - e["a"]) * 63; pos.setdefault(t, {})[e["who"]] = np.array([F[o] - x0 + gx, F[o + 1] - y0 + gy])
    bad = set()
    for t, P in pos.items():
        if who not in P: continue
        a = P[who]; c = a + np.array(off[:2])
        for w, p in P.items():
            u = np.clip(np.dot(p - a, c - a) / np.dot(c - a, c - a), 0, 1)
            if w != who and (np.linalg.norm(p - a - u * (c - a)) < 1.0 or np.linalg.norm(p - c) < r): bad.add(w)
    return sorted({e["who"] for e in h["eps"]} - bad)
