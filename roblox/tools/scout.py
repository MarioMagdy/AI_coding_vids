#!/usr/bin/env python3
"""Film several seeds of one brain quickly and list what happened, to pick the best moment.
python3 tools/scout.py <work folder> <brains.json> <batch> <seconds> <seed,seed,...> [each]"""
import json, os, subprocess, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); w, brains, batch, sec, seeds = sys.argv[1:6]; each = int(sys.argv[6]) if len(sys.argv) > 6 else 20; os.makedirs(w, exist_ok=True)
subprocess.run([sys.executable, here + "/tools/lune.py", w], check=True)
for s in seeds.split(","):
    n = f"b{batch}_s{s}"; json.dump(dict(name=n, brains=os.path.abspath(brains), batch=int(batch), seconds=float(sec), seed=int(s), each=each), open(f"{w}/{n}.shot.json", "w"))
    r = subprocess.run([os.environ.get("LUNE", "lune"), "run", f"{w}/code/film.luau", f"{w}/{n}.shot.json", w], capture_output=True, text=True, cwd=w); print(r.stdout.strip() or r.stderr[-600:])
    ev = json.load(open(f"{w}/{n}.json"))["events"]; T = {}
    for e in ev:
        if e["kind"] != "chat": T.setdefault((e["kind"], round(e["t"], 0)), []).append(e["name"])
    print("   ", "  ".join(f"{t:.0f}s {k}x{len(v)}" for (k, t), v in sorted(T.items(), key=lambda q: q[0][1])))
