# The Roblox version

"AI learns to cross the street in Cairo", remade in Roblox with what other people have already built. The code is in `roblox/`.

## What is reused, what is new

| Need | Used | Licence |
|---|---|---|
| Neural networks, PPO training, saving brains | [NanoRBX](https://github.com/iscode0/NanoRBX) 4.0.0, copied into `roblox/vendor/nano` | MIT |
| Turning the code into a Roblox place file | [Rojo](https://github.com/rojo-rbx/rojo) | MPL-2.0 (a tool, not part of the game) |
| Running Roblox code without Roblox | [Lune](https://github.com/lune-org/lune) | MPL-2.0 (a tool, not part of the game) |
| Street, traffic, rules, animation, chat, filming | Written for this repo | |

Looked at and left out: [rl_framework](https://github.com/g0ofycat/rl_framework) (only DQN), DataPredict (not open source, own terms),
and Roblox's City People Cars template (realistic look, glitches reported, and it can only be opened in Studio).

The first plan was to reuse the brain from the first video. It was easier to train a new one: a Roblox crowd learns this in minutes.

## Where it stands (2026-12-22)

- Done: the street, 20 Hamadas on camera, three lessons trained in Roblox's language, live training in the game, saved batches, a place file, and a vertical reel.
- Tested without Roblox: the real game scripts run against a stand-in that knows Roblox's class and property names.
- **Not done: nobody has opened it in Roblox Studio yet.** How it looks, how fast live training runs, and whether the Arabic signs show correctly has to be checked there.

## Next

1. Open `hamada_cairo.rbxl` in Studio, press Play, and write down what looks wrong.
2. Record batches 1, 20, 60, 120 and 240 plus the two "Rule 1" ones from Studio (`J` hides the screen, `1`-`6` change the camera).
3. Full YouTube cut with the footage from Studio. New jokes that only Roblox has: "left the game", going AFK, the chat, name tags, "how do i get back".
