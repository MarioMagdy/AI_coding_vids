"""Keep an episode: films shrink to 16-bit steps of about a millimetre so the whole thing fits in one archive.

python pack.py pack   <episode folder> kit.tar.xz      voice, edit and films
python pack.py unpack kit.tar.xz <episode folder>
"""
import sys, os, io, json, tarfile, numpy as np
K = 850.0


def split(raw): n = 4 + int(np.frombuffer(raw[:4], np.uint32)[0]); return raw[:n], raw[n:]


if __name__ == "__main__":
    mode, a, b = sys.argv[1:4]
    if mode == "pack":
        used = sorted({s["data"] for s in json.load(open(f"{a}/cairo.json")) if s.get("data")})
        with tarfile.open(b, "w:xz", preset=2) as t:
            for f in ["cairo.json", "cairo.srt", "final.log"]: t.add(f"{a}/{f}", f)
            for f in sorted(os.listdir(f"{a}/voice")): t.add(f"{a}/voice/{f}", f"voice/{f}")
            for f in used:
                h, x = split(open(f"{a}/data/{f}", "rb").read()); q = np.round(np.frombuffer(x, np.float32) * K); assert np.abs(q).max() < 32767, f
                d = h + q.astype(np.int16).tobytes(); i = tarfile.TarInfo(f"data/{f}.i16"); i.size = len(d); t.addfile(i, io.BytesIO(d)); print(f, flush=True)
    else:
        with tarfile.open(a) as t: t.extractall(b, filter="data")
        for f in os.listdir(f"{b}/data"):
            if f.endswith(".i16"): h, x = split(open(f"{b}/data/{f}", "rb").read()); open(f"{b}/data/{f[:-4]}", "wb").write(h + (np.frombuffer(x, np.int16).astype(np.float32) / np.float32(K)).tobytes()); os.remove(f"{b}/data/{f}")
