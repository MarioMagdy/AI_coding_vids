# The man who has to get out of bed

Everything behind "I trained an AI to get out of bed. He brought the bed.": the simulation, the training, the characters, the voices and the film (`videos/dennis_brought_the_bed.mp4`). The script is in [SCRIPT.md](SCRIPT.md).

| File | What it does |
| --- | --- |
| `sim.py` | The bedroom in MuJoCo: Dennis, a bed on wheels, a door. Holds the rules (`feet`, `up`, `door`, `mum`) and trains him with PPO (`sim/ppo.py`) |
| `raw.py` | Plays a trained brain and draws it in simple shapes, without sound |
| `take.py` | Saves the movements of real runs, for the film |
| `share.py` | Works out how much of Dennis is still in bed, by weight, at every recorded moment |
| `cast.py` | Dennis in striped pyjamas, his brain in a good suit, my mother, and me (MakeHuman, through MPFB in Blender) |
| `bedroom.py` | The bedroom and the hallway in Blender, and one picture of a recorded moment |
| `office.py` | The law office inside Dennis's head |
| `voices.py` | Records every line with Qwen3-TTS, which is open source and runs on this computer. Every line has a direction, like a note to an actor |
| `pick.py` | Listens to every take, then cuts out the chosen ones |
| `story.py` | The film to the second: who says what when, what is seen, and the three hooks |
| `film.py` | Films it, shot by shot. The room is drawn once; after that only what moved is drawn again |
| `finish.py` | Puts the pictures together: captions, the clock, "still in bed", and every sound |
| `brains/` | The trained brains. `door_early` is halfway through the training, `door_x4` and `door_x10` got four and ten times the points for the door |
| `still.jpg` | The first test of the look: a real run, 3.6 seconds in |
| `shots.py` | Keeps every drawn shot as a small clip without captions (`saved/shots/`, 70 MB) and turns the clips back into pictures. With them a new cut, such as a short version or another hook, needs no drawing: `python shots.py unpack work saved/shots`, then `finish.py` |
| `saved/` | What can't be made twice in exactly the same way: the four characters as Blender files, the recorded runs, every spoken line (`voices/`), two pictures that hang in the film, and the finished timelines, one for every hook (`stories/`) |

## Do it again

Train a rule for some minutes, starting from an earlier brain:

```bash
python sim.py door out/door 5 brains/feet.pt
```

Four times the points for the door:

```bash
PAY=4 python sim.py door out/pay4 5 brains/feet.pt
```

Draw a run in simple shapes (`label=brain:rule:seed:noise:seconds:which bedroom:when the mother comes`):

```bash
python raw.py mum.mp4 "his_mother=brains/mum.pt:mum:1:0:6:3:2.2"
```

The picture needs a work folder with `ph/` (surfaces, the same ones as for the restaurant) and `furn/` (`worlds/waiter/furniture.py` with `painted_wooden_nightstand alarm_clock_01 painted_wooden_cabinet_02 potted_plant_02 hanging_picture_frame_01`). Making Dennis again needs the MPFB add-on and the MakeHuman packs; [the waiter's guide](../waiter/README.md) says which:

```bash
python take.py work/take.json door=brains/door.pt:door:1:0:9:3
```

```bash
python cast.py dennis work/dennis.blend
```

```bash
python bedroom.py work door 3.6 hall still.png 1080 1920 48
```

Then the film. The work folder also needs `brain.blend`, `mum.blend`, `me.blend`, `folds.npy`, `laptop.png` and `window.png` from `saved/`, and the font `Fredoka.ttf`:

```bash
python story.py saved/voices work/story.json --hook five
```

One shot at a time (about 30 of them; two at once is fine on four cores):

```bash
python film.py work shot hall --story work/story.json
```

```bash
python finish.py work work/story.json film.mp4
```

To see single pictures first, name some seconds: `--sheet look.png 12 47.5`. `--sound` makes only the sound. `--wide` films and finishes it in 16:9.

## How it is drawn without a graphics card

- Each shot has a still camera. `finish.py` moves it a little afterwards, by cropping.
- The room is drawn once per shot. After that, only the boxes in which something moved.
- A shot in which everybody just breathes is one breath, 2.75 seconds, played again and again.
- Slow shots are drawn six to twelve times a second, and the pictures in between are worked out from their neighbours. Falls and bumps are drawn picture by picture.

## Made with

Dennis, his clothes and hair: the MakeHuman community, CC0. Furniture and surfaces: [Poly Haven](https://polyhaven.com), CC0. Physics: MuJoCo. Drawing: Blender. Voices: [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), Apache 2.0: its own speaker "Ryan" for the narrator, voices made from a description for everybody else. Nobody's real voice was copied.
