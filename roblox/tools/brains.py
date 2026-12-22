#!/usr/bin/env python3
"""Pick the saved brains the game offers as buttons.   python3 tools/brains.py final.json:1,20,60 fear.json:20,40"""
import json, os, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = {}
for a in sys.argv[1:]:
    f, want = a.rsplit(":", 1); d = json.load(open(f)); want = [int(x) for x in want.split(",")]
    out[d["rule"]] = dict(brains=[b for b in d["brains"] if b["batch"] in want], crossed={str(r["batch"]): round(r["crossed"], 3) for r in d["log"] if r["batch"] in want or r["batch"] == want[-1] - 1})
json.dump(out, open(here + "/src/shared/Brains.json", "w")); print({k: [b["batch"] for b in v["brains"]] for k, v in out.items()}, os.path.getsize(here + "/src/shared/Brains.json") // 1024, "KB")
