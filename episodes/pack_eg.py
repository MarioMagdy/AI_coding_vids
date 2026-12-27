"""Puts one wav per phrase (<takes>/<line>_<number>.wav) together as the recordings cairo_eg.py expects: <voice>/<line>.mp3 with a short pause between phrases, and <line>.json with the time of every letter.

python pack_eg.py <takes> <voice>"""
import hashlib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../render"]
from cairo_lines_eg import LINES
from voice import NARRATOR
SR, GAP = 44100, .4
def pack(takes, out):
    os.makedirs(out, exist_ok=True)
    for id, text in LINES.items():
        P = [p.strip() for p in text.split("|")]; X, ch, a, b, t = [np.zeros(int(.15 * SR))], [], [], [], .15
        for k, p in enumerate(P):
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{takes}/{id}_{k}.wav", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32); d = len(x) / SR
            for i, c in enumerate(p): ch.append(c); a.append(round(t + d * i / len(p), 3)); b.append(round(t + d * (i + 1) / len(p), 3))
            X += [x, np.zeros(int(GAP * SR))]; t += d
            if k + 1 < len(P): ch.append(" "); a.append(round(t, 3)); b.append(round(t + GAP, 3))
            t += GAP
        w = f"{out}/{id}.wav"; sf.write(w, np.concatenate(X), SR); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", w, "-b:a", "192k", f"{out}/{id}.mp3"], check=True); os.remove(w); clean = re.sub(r"\s*\|\s*", " ", text)
        json.dump(dict(key=hashlib.sha1(json.dumps([clean, NARRATOR, .5, 1.0]).encode()).hexdigest(), text=clean, al=dict(characters=ch, character_start_times_seconds=a, character_end_times_seconds=b)), open(f"{out}/{id}.json", "w"), ensure_ascii=False)
if __name__ == "__main__": pack(*sys.argv[1:3])
