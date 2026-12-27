# The man who has to get out of bed

The simulation, the training and the look for "I trained an AI to get out of bed. He brought the bed." The script is in [SCRIPT.md](SCRIPT.md). It is waiting for a yes or no, so the film itself has not been made.

| File | What it does |
| --- | --- |
| `sim.py` | The bedroom in MuJoCo: Dennis, a bed on wheels, a door. Holds the rules (`feet`, `up`, `door`, `mum`) and trains him with PPO (`sim/ppo.py`) |
| `raw.py` | Plays a trained brain and draws it in simple shapes, without sound |
| `take.py` | Saves the movements of real runs, for the film |
| `cast.py` | Dennis with a face, hair and striped pyjamas (MakeHuman, through MPFB in Blender) |
| `bedroom.py` | The bedroom and the hallway in Blender, and one picture of a recorded moment |
| `brains/` | The trained brains. `door_early` is halfway through the training, `door_x4` and `door_x10` got four and ten times the points for the door |
| `still.jpg` | How the film would look: a real run, 3.6 seconds in |
| `saved/` | Dennis as a Blender file, and the recorded runs that the script describes |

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

## Made with

Dennis, his clothes and hair: the MakeHuman community, CC0. Furniture and surfaces: [Poly Haven](https://polyhaven.com), CC0. Physics: MuJoCo. Drawing: Blender.
