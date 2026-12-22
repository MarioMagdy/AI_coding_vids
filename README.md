# AI coding videos

Small AI experiments that are meant to be fun to watch. First one: **Hamada, an AI, learns to cross the street in Cairo.**

The training is real and it is filmed. Hamada learns with reinforcement learning (PPO) inside a physics engine (MuJoCo),
and a "tape" writes down what the practising crowd does at chosen batches, from the very first attempt to the last.
The video replays those tapes. Scenery, camera, faces, captions, sound and narrator are added on top.

## How it works

| Step | File | What it does |
|---|---|---|
| Body | `sim/hamada.py` | An egg with six leg motors. The arms have none; they just flap. |
| Lessons | `sim/walk.py`, `sim/cross.py` | Walking, then traffic. `RULES` holds each set of rewards, including the ones that went wrong. |
| Trainer | `sim/ppo.py` | The learning algorithm. |
| Filmed training | `sim/live.py` | Runs the lessons in full physics and records batches as they happen. |
| Finding the jokes | `sim/scout.py` | Lists who got hit by what, who crossed and who refused to move on a tape. |
| Developing the film | `sim/film.py` | Turns a tape into something the renderer can play. When a car hits him his motors switch off and he flies. |
| Script | `episodes/cairo_lines.py` | Every spoken word. `\|` marks a cut so pauses can be timed. |
| Edit | `episodes/cairo.py`, `cairo_end.py` | The shots: camera, captions, what is said when. Also writes the subtitles (`.srt`). |
| Narrator | `render/voice.py` | Makes the spoken lines, or uses your own recordings. |
| Picture | `render/` | three.js: the street and everyone on it (`world.js`), the rooftop (`roof.js`), Hamada (`hamada.js`), camera and captions (`page.js`). |
| Sound | `render/sound.py` | Music and effects, all synthesised here, plus the narrator mixed on top. |

## Run it

```bash
pip install mujoco numpy scipy torch
cd render && npm install && cd ..
python sim/live.py walk runs/walk 9                                 # 9 minutes on 4 cores
python sim/live.py cross runs/fear fear 52 runs/walk/last.pt        # also: careful 52, nopave 40, final 250
python sim/film.py runs/fear/tape/it0042.npz out/data/fear_42.bin
python sim/scout.py out/data/fear_42.bin
python episodes/cairo.py out && node render/render.mjs out/cairo.json out/seg && python render/sound.py out/cairo.json out/sound.wav
render/build.sh out/cairo.json out/seg out/sound.wav out/final.mp4
```

`render.mjs` needs Playwright with Chromium. Add `--still 1,2.5` to render single frames instead of video.
Training is not exactly repeatable, so a new run gives new tapes, and the edit has to be pointed at new moments.

## What is real and what is not

- Real: every step, fall, hesitation and decision of every Hamada, the batch numbers, and the scores on screen.
- Practice time is added up over all copies: walking took about nine minutes on the clock and 82 hours of practice.
- A crowd shares one brain and one street, which is why it often moves as a pack.
- Exaggerated on purpose: how high he flies when he is hit.
- Added by hand: the scenery, the café, the judges, the sheep, the cat (and its walk), the eyes, the camera and the captions.

Next up: [the same video in Roblox](episodes/roblox_plan.md).
