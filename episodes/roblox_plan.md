# The Roblox version

"AI learns to cross the street in Cairo", remade in Roblox style. There are two halves: the training really runs in Roblox's own language (`roblox/`),
and the pictures are made in Blender (`blender/`), because that is how the popular Roblox videos are made.

## What the popular ones really do (looked up 2026-12-22)

The first Roblox short was rejected: no plot, and it did not look like Roblox videos. This is what was wrong.

| | Popular Roblox shorts | Our first try | Now |
|---|---|---|---|
| Made in | Blender or code, with Roblox's real avatar files. Hardly ever filmed in the game | Our own viewer, flat colours | Blender, the official avatar, soft light |
| Characters | Close up, painted clothes, a drawn face that changes on a word, elbows and knees bend | Tiny, no clothes, one face | The same Hamada as a real avatar: 7 faces, undershirt, shorts, flip-flops |
| World | Photographed surfaces, a real sky, blurred background | Flat boxes | The same Cairo street with real asphalt, brick, plaster and sky |
| Story | One strange rule, one hero, one disaster, about 2 minutes | Three lessons in 50 seconds | See the scripts below |
| Talking | About 195 to 220 words a minute | 135 | About 190, silences kept for the jokes |
| Text | One word at a time, nothing else | Chat, counter, rule and captions at once | One word at a time |
| Shots | A new one every 1.5 to 2 seconds, and the camera always moves | Every 5 seconds | Every 1 to 3 seconds |

Sources: SensBlox's "The Ocean Pulls Back" (38M views, 440 words in 136 s), and the workflow videos by Kreelux, Cash Kali and What If Animator.
One warning: the "In this town..." story is so common now that a parody of it has 11 million views. Take the look and the pace, not the formula. Never their characters or lines.

## Stories (not produced yet)

1. **Nobody Crosses This Road** (about 50 s). The best koshary in Egypt is on the other side of this road. In ten years nobody has made it across. The mayor tried. He is still on lane three. We throw him sandwiches.
   My name is Hamada, and I am hungry. So I made a thousand of me. If a car hits one, the others remember. First try: *bonk*. Tenth try: *bonk*, but further. Fortieth try: nobody gets hit, because nobody moves. *(silence)*
   So I put the koshary where they can smell it. Try one hundred and twenty: one of me steps out. Stops. Lets the bus pass. Waves to the mayor. And he is across. I eat. It is the best day of my life. *(silence)* My house is on the other side.
2. **The Cat Crosses Every Day.** Only the cat can cross this road. Hamada follows it for a week and copies everything it does. All of it.
3. **The Mayor of Lane Three.** What it is like to live between two lanes, told by the mayor. He does not want to be rescued.

## What is reused, what is new

| Need | Used | Licence |
|---|---|---|
| Neural networks, PPO training, saving brains | [NanoRBX](https://github.com/iscode0/NanoRBX) 4.0.0, copied into `roblox/vendor/nano` | MIT |
| Turning the code into a Roblox place file | [Rojo](https://github.com/rojo-rbx/rojo) | MPL-2.0 (a tool, not part of the game) |
| Running Roblox code without Roblox | [Lune](https://github.com/lune-org/lune) | MPL-2.0 (a tool, not part of the game) |
| The avatar's body and joints | `BlockyCharacter.fbx` from [Roblox's creator documentation](https://create.roblox.com/docs/avatar/resources) (downloaded when needed, not copied into this repo) | Roblox's terms |
| Surfaces and sky | [Poly Haven](https://polyhaven.com) | CC0 |
| Animation and rendering | [Blender](https://www.blender.org), as the `bpy` Python package | GPL (a tool) |
| Street, traffic, rules, clothes, faces, animation | Written for this repo | |

Looked at and left out: [rl_framework](https://github.com/g0ofycat/rl_framework) (only DQN), DataPredict (not open source, own terms),
and Roblox's City People Cars template (realistic look, glitches reported, and it can only be opened in Studio).

The first plan was to reuse the brain from the first video. It was easier to train a new one: a Roblox crowd learns this in minutes.

## Where it stands (2026-12-22)

- Done: the street, 20 Hamadas on camera, three lessons trained in Roblox's language, live training in the game, saved batches, a place file, and a vertical reel.
- Tested without Roblox: the real game scripts run against a stand-in that knows Roblox's class and property names.
- **Not done: nobody has opened it in Roblox Studio yet.** How it looks, how fast live training runs, and whether the Arabic signs show correctly has to be checked there.

## Next

1. Produce "Nobody Crosses This Road" in the new look, if the look test is approved.
2. The Roblox game itself is still worth finishing: people could train their own Hamada. Open `hamada_cairo.rbxl` in Studio, press Play, and write down what looks wrong.
