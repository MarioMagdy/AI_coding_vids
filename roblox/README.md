# Hamada crosses the street, in Roblox

The same experiment as the video, playable and trainable inside Roblox: a Cairo street, 20 blocky Hamadas who share one brain,
and a chat window where they complain. The street is built from about 2,500 plain parts: no meshes, no uploads, nothing from the Toolbox.

## Open it

1. Install Roblox Studio (free, Windows or Mac) and open `hamada_cairo.rbxl`.
2. Press **Play** (F5). There is no player character; you are the camera.
3. The blue buttons replay saved batches, the red ones replay "Rule 1", and **TRAIN LIVE** starts a new brain from zero while you watch.

Keys: `1`-`6` cameras, `H` hides the buttons, `J` hides everything (for filming), `L` slow motion, `P` pause, `T` train live.

## What is what

| Folder | What it does |
|---|---|
| `src/shared/World.luau` | The street, the traffic, the rules. Only numbers. |
| `src/shared/Learner.luau` | Collects experience from the whole crowd and hands it to NanoRBX to learn from. |
| `src/shared/Build.luau` | Builds the street, the vehicles and the people from parts. |
| `src/shared/Show.luau`, `Talk.luau` | Walking, panicking, falling apart, and the chat. |
| `src/server/`, `src/client/` | Live training on the server; screen, buttons and cameras on the client. |
| `vendor/nano/` | [NanoRBX](https://github.com/iscode0/NanoRBX) 4.0.0 by I.S., MIT licence, unchanged apart from leaving out its example worker. |
| `tools/` | Run all of the above without Roblox. |

## Work on it without Roblox

Uses [Rojo](https://rojo.space) (builds the place file) and [Lune](https://lune-org.github.io/docs) (runs the code). Both install with `cargo install rojo` and `cargo install lune`.

```bash
export LUNE=lune
python3 tools/lune.py /tmp/work train final 240 13 final.json 1,20,60,120,240    # train; keeps the brains of those batches
python3 tools/brains.py final.json:1,20,60,120,240 fear.json:20,40               # choose the ones that get a button
python3 tools/lune.py /tmp/work testgame                                         # play the real game scripts against a stand-in
rojo build -o raw.rbxl && python3 tools/lune.py /tmp/work place raw.rbxl hamada_cairo.rbxl
```

`tools/film.luau` films a brain and `../render/roblox.mjs` draws the film, which is how `../episodes/roblox_reel.py` makes its reel.
That picture shows the same parts in the same places, but not Roblox's own lighting.

## How good is he?

First attempts on 60 new five-lane streets he never practised on (`tools/exam.luau`):

| Batch | 1 | 10 | 20 | 40 | 60 | 90 | 120 | 160 | 200 | 240 |
|---|---|---|---|---|---|---|---|---|---|---|
| Made it across | 2% | 26% | 49% | 61% | 64% | 67% | 71% | 68% | 67% | 69% |

A brain trained with the smaller settings used by TRAIN LIVE reached 64% after 60 batches.
With only "Rule 1" (getting hit costs 12 points) nobody crosses: around batch 20 they all walk away from the street, and by batch 40 they stand still until time runs out.

## Differences from the first video

- Roblox characters already know how to walk, so there is no walking lesson, and they are faster (up to 2.6 m/s instead of 1.4). Crossing is easier here.
- Bodies do not bump into each other, and a car always wins. Falling apart is only for show.
