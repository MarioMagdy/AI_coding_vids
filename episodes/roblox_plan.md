# Next: the same video in Roblox

Idea: remake "AI learns to cross the street in Cairo" inside Roblox, using what other people have already built.
Checked on 2026-12-22 from the projects' own pages. Nothing here has been installed or tried yet.

| Need | Use this | Licence / status | Notes |
|---|---|---|---|
| Training and brains inside Roblox | [NanoRBX](https://github.com/iscode0/NanoRBX) | MIT, young project (2 stars, version 4.0.0) | PPO, SAC and DQN included. Its docs cover training in PyTorch and loading the weights in Roblox, and running one brain on about 100 characters at 60 fps. |
| Backup for training | [rl_framework](https://github.com/g0ofycat/rl_framework) | Apache-2.0, work in progress | DQN only. |
| Not this one | [DataPredict](https://github.com/AqwamCreates/DataPredict) | Source-available with its own terms, **not open source** | The biggest library, but read its terms before using it. |
| City, cars and pedestrians | [City People Cars](https://devforum.roblox.com/t/new-tech-demo-city-people-cars/1013509) | Free template released by Roblox in 2021 | Realistic look. Users reported memory leaks and glitchy pedestrians, so take the cars and roads and test early. |
| Claude working in Studio | [Studio's built-in MCP server](https://github.com/Roblox/creator-docs) (Assistant > ... > Manage MCP Servers) | Official | Replaces the older open-source `studio-rust-mcp-server`, which is no longer developed. |

## What we keep from this version

The script, the jokes, the rules, the edit and the sound. The trained crossing brain only decides a speed and a direction five times a second,
so it could steer a Roblox character directly. The walking lesson has to change: Roblox characters already know how to walk.

Loading our brain into NanoRBX (from its guide `guides/training-externally.md`): it is a small net (two layers of 128, ELU), so it fits easily.
Weights must be transposed, parameters go in alphabetical order (`bias` before `weight`), and the input scaling (`mean`, `var` in `sim/ppo.py`) has to be copied too.
Check: the same input must give the same output in Python and in Roblox before anything else is built.

## What it needs

Roblox Studio runs on Windows and Mac, not on the Linux machine this video was made on. So that version has to be built on a computer with Studio installed.

## Order of work

1. Smallest test: one blocky Hamada, one road, NanoRBX, our existing brain. Does he cross?
2. Train in Roblox with a crowd, film the batches.
3. Cairo dressing: microbus, café, koshary, the judges, the cat.
