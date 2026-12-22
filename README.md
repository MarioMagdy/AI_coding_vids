# AI coding videos

Small AI experiments that are meant to be fun to watch. First one: **Hamada, an AI, learns to cross the street in Cairo.**

Rough prototype. The behaviour is real: Hamada is trained with reinforcement learning (PPO), moves in a real physics
engine (MuJoCo), and the video replays what his trained brain did. The scene, captions and sound are added on top.

## How it works

| Step | File | What it does |
|---|---|---|
| Body | `sim/hamada.py` | An egg with six leg motors. The arms have none; they just flap. |
| Lesson 1 | `sim/walk.py` | Learns to walk by following a speed and a direction. |
| Lesson 2 | `sim/cross.py` | Learns to cross traffic. `RULES` holds each set of rewards, including the ones that went wrong. |
| Trainer | `sim/ppo.py` | The learning algorithm. |
| Recorder | `sim/record.py` | Plays a trained brain in full physics and saves the movement. |
| Picture | `render/` | three.js scene (`models.js`), camera and captions (`page.js`), frame renderer (`render.mjs`). |
| Edit | `render/cairo.py` | The shot list for the concept video. |
| Sound | `render/sound.py` | Music and effects, all generated, nothing sampled. |

## Run it

```bash
pip install mujoco numpy scipy torch
cd render && npm install && cd ..
python sim/walk.py runs/walk 9                               # minutes of training (4 cores)
python sim/cross.py runs/final final 5                       # also: fear, careful, nopave
python sim/record.py runs/final last runs/walk/last.pt --n 24 --seed 22 --save out/data/g_22.json
python render/cairo.py && node render/render.mjs out/cairo.json out/seg && python render/sound.py out/cairo.json out/sound.wav
render/build.sh out/cairo.json out/seg out/sound.wav out/final.mp4
```

`render.mjs` needs Playwright with Chromium. Add `--still 1,2.5` to render single frames instead of video.
The trained brains used in the concept video are in `brains/`.

## What is real and what is not

- Real: every step, fall, hesitation and decision, and the attempt counts.
- The crossing brain is trained in a simplified, faster version of the street, then played in full physics.
- Exaggerated on purpose: how high he flies when he is hit.
- Added by hand: the scenery, the café, the camera, the eyes and the captions.
- Every Hamada in a group shot faces the same traffic with the same brain, which is why they move as a pack.
