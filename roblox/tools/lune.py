#!/usr/bin/env python3
"""Run the Roblox code outside Roblox. Copies the modules to a folder and rewrites only what Lune needs:
require(script.Parent.X) becomes a normal path, and Roblox's own types come from Lune's Roblox library.

python3 tools/lune.py <work folder> <script in tools/> [arguments]        needs `lune` on the PATH or in $LUNE
"""
import os, re, shutil, subprocess, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
HEAD = 'local Random = require("{up}robloxish").Random; '
TYPES = 'local roblox = require("@lune/roblox"); local Instance, Vector3, CFrame, Color3, Enum, UDim2, UDim, Vector2, Font = roblox.Instance, roblox.Vector3, roblox.CFrame, roblox.Color3, roblox.Enum, roblox.UDim2, roblox.UDim, roblox.Vector2, roblox.Font; '
def put(src, dst, up):
    s = open(src).read(); s = re.sub(r"require\(script\.Parent\.(\w+)\)", r'require("./\1")', s); s = re.sub(r"require\(script\.(\w+)\)", r'require("./\1")', s)
    lines = s.split("\n"); k = 0
    while lines[k].startswith("--!"): k += 1                                    # keep --!native and friends on top, keep line numbers
    lines[k] = HEAD.format(up=up) + (TYPES if "Instance.new" in s or "CFrame." in s else "") + lines[k] if not lines[k].startswith("--[[") else HEAD.format(up=up) + (TYPES if "Instance.new" in s or "CFrame." in s else "") + lines[k]
    open(dst, "w").write("\n".join(lines))
shutil.rmtree(out + "/code", ignore_errors=True); os.makedirs(out + "/code/nano")
for f in os.listdir(here + "/vendor/nano"):
    if f.endswith(".lua") and f != "init.lua": put(f"{here}/vendor/nano/{f}", f"{out}/code/nano/{f}", "../")
put(here + "/vendor/nano/init.lua", out + "/code/nano/main.luau", "../")
for f in os.listdir(here + "/src/shared"):
    if f.endswith(".luau"): put(f"{here}/src/shared/{f}", f"{out}/code/{f}", "./")
    elif f.endswith(".json"): shutil.copy(f"{here}/src/shared/{f}", out + "/code/")
for name in ("client/Game.client", "server/Train.server"):                      # the game's own scripts, for tools/testgame.luau
    s = open(f"{here}/src/{name}.luau").read(); s = s.replace('require(game:GetService("ReplicatedStorage"):WaitForChild("Nano"))', 'require("./nano/main")').replace('require(Shared:WaitForChild("Brains"))', "BRAINS"); s = re.sub(r'require\(Shared:WaitForChild\("(\w+)"\)\)', r'require("./\1")', s)
    open(f"{out}/code/{name.split('/')[1].replace('.', '_')}.luau", "w").write("return function(game, workspace, task, BRAINS, Random) local roblox = require('@lune/roblox'); local Instance, Vector3, CFrame, Color3, Enum, UDim2, UDim, Vector2, Font = roblox.Instance, roblox.Vector3, roblox.CFrame, roblox.Color3, roblox.Enum, roblox.UDim2, roblox.UDim, roblox.Vector2; " + s + "\nend\n")
for f in os.listdir(here + "/tools"):
    if f.endswith(".luau"): shutil.copy(f"{here}/tools/{f}", out + "/code/")
if len(sys.argv) > 2: sys.exit(subprocess.call([os.environ.get("LUNE", "lune"), "run", f"{out}/code/{sys.argv[2]}.luau", *sys.argv[3:]], cwd=out))
