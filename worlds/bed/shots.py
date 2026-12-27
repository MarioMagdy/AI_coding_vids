"""Keeps the drawn pictures as one clip per shot, without captions (pack), and turns them back into pictures for finish.py (unpack).

python shots.py pack work story.json saved/shots [--wide]
python shots.py unpack work saved/shots [--wide]"""
import os, subprocess, sys
from multiprocessing import Pool
WIDE = "wide" if "--wide" in sys.argv else "tall"
ARGS = sys.argv[1:]


def pack(name):
    sys.argv = ["finish.py", ARGS[1], ARGS[2], "-"]; import finish as F, numpy as np          # finish.py reads its own command line
    d = f"{ARGS[1]}/frames/{WIDE}/{name}"; n = len([f for f in os.listdir(d) if f[:4].isdigit() and f.endswith(".png")]); first = np.asarray(F.between(d, 0, n)); h, w = first.shape[:2]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "9", "-preset", "slow", "-pix_fmt", "yuv444p", "-threads", "1", f"{ARGS[3]}/{name}.mp4"], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(np.asarray(F.between(d, k, n)).tobytes())
    p.stdin.close(); return name, n, p.wait()


if __name__ == "__main__":
    if sys.argv[1] == "pack":
        os.makedirs(sys.argv[4], exist_ok=True); L = sorted(x for x in os.listdir(f"{sys.argv[2]}/frames/{WIDE}"))
        for r in Pool(4).imap_unordered(pack, L): print(*r, flush=True)
    else:
        for f in sorted(os.listdir(sys.argv[3])): d = f"{sys.argv[2]}/frames/{WIDE}/{f[:-4]}"; os.makedirs(d, exist_ok=True); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{sys.argv[3]}/{f}", "-start_number", "0", f"{d}/%04d.png"], check=True)
