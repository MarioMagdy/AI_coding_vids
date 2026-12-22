#!/usr/bin/env python3
"""Pick the saved brains the game offers as buttons.   python3 tools/brains.py final.json:1,20,60 fear.json:20,40"""
import json, os, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = {}
for a in sys.argv[1:]:
    f, want = a.rsplit(":", 1); d = json.load(open(f)); want = [int(x) for x in want.split(",")]
    out[d["rule"]] = dict(brains=[b for b in d["brains"] if b["batch"] in want], crossed={str(r["batch"]): round(r["crossed"], 3) for r in d["log"] if r["batch"] in want or r["batch"] == want[-1] - 1})
d = here + "/src/shared/Brains"; os.makedirs(d, exist_ok=True)                    # one small script per brain: Studio does not like scripts over 200 KB
for f in os.listdir(d): os.remove(f"{d}/{f}")
lua = "-- Made by tools/brains.py\nreturn {\n"
for rule, v in out.items():
    for b in v["brains"]: json.dump(b, open(f"{d}/{rule}_{b['batch']}.json", "w"))
    lua += f"\t{rule} = {{ crossed = {{ " + ", ".join(f'["{k}"] = {x}' for k, x in v["crossed"].items()) + " }, brains = { " + ", ".join(f"require(script.{rule}_{b['batch']})" for b in v["brains"]) + " } },\n"
open(d + "/init.luau", "w").write(lua + "}\n"); print({k: [b["batch"] for b in v["brains"]] for k, v in out.items()}, max(os.path.getsize(f"{d}/{f}") for f in os.listdir(d)) // 1024, "KB for the largest")
