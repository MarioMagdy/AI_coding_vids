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

## Stories

1. **Nobody Crosses This Road** (90 s, produced 2026-12-23). One point: nobody has ever crossed this road, and Hamada is hungry.

   | | What happens | Why it is there |
   |---|---|---|
   | 0:00 | This is Hamada, he wants koshary, there is one small problem | Who, what he wants, what is in the way. The same hook as the numbered parts |
   | 0:08 | A sign: 3,652 days since somebody crossed. It goes up by one. *(silence)* | How bad the problem is, without a word |
   | 0:11 | The mayor, who tried in 2016. "He just lives here." A sandwich hits him. *(silence)* | What happens to people who fail |
   | 0:16 | A brain, one instruction, a thousand copies sharing one mind | The plan |
   | 0:25 | Try 1. A flip-flop comes down. *(silence)* When one gets hit, all of them learn something | How the plan works |
   | 0:34 | **Science break.** Somebody pauses the film, and it turns out to run inside a simulator. What he sees (31 numbers), does (speed and direction, 5 times a second) and scores (+ closer, -12 hit); then PPO, which lets one update change him by 20% at most | How he learns, in 18 seconds, with a countdown so nobody leaves |
   | 0:52 | Try 10, try 25: further each time. Try 42: nobody got hit, nobody went. The cat did | It fails in a new way |
   | 1:01 | The real learning curve, and a hill with Hamada on it: a local optimum | Why he stopped, and that this has a name |
   | 1:04 | Koshary is now worth a fortune. Try 120: the bus, the lanes, the mayor lifts his hat, the last jump | The real attempt |
   | 1:18 | The sign says 0, next to the real success rate (66% at batch 120) | He did it |
   | 1:20 | "There's just one small problem. He lives on the other side." Try 121: two people live on lane three now | The first problem comes back |

   The narrator's lines are episode 1's recordings. The simulator has its own voice, made with [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) (open source, free, allowed in videos that earn money).
   The tries in the story are acted. Everything inside the simulator window is from episode 1's real run: the attempt that ends under a taxi, the 24 streets, the numbers, the points, the curves and the brain's weights.
   Simplified: the hill is an illustration, and the run behind the last curve also had a tiny penalty for waiting.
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

1. See how "Nobody Crosses This Road" does next to the numbered parts, then choose between the cat and the mayor.
2. The Roblox game itself is still worth finishing: people could train their own Hamada. Open `hamada_cairo.rbxl` in Studio, press Play, and write down what looks wrong.
