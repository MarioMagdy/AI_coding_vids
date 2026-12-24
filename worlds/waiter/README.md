# Gerald works for tips

An AI waiter on one wheel who does anything for a tip. The script is in [SCRIPT.md](SCRIPT.md).

Gerald's movement comes from training him in a physics simulator. The people are made with MakeHuman, the room with free furniture, and Blender draws it. No Blender window is needed.

| File | What it does |
|---|---|
| `sim.py` | The restaurant as physics, and the training (PPO, from `sim/ppo.py`) |
| `raw.py` | Plays a trained Gerald in simple shapes, to see whether it is funny |
| `take.py` | Saves the three recordings that the scene uses |
| `people.py` | Makes Gerald and Margaret: faces, clothes, moustache, curls, pearls |
| `puppet.py` | Moves a MakeHuman skeleton by saying where hands, feet and eyes should be |
| `furniture.py`, `restaurant.py` | Downloads the furniture and builds the room |
| `voices.py`, `story.py` | Records the lines, and lays out what is said and seen to the second |
| `film.py` | Films a shot. It draws the room once and then only what moves |
| `finish.py` | Captions, coin counter and sound |

## Making the scene again

It needs Python with `bpy`, `mujoco`, `torch` and `pillow`, the [MPFB add-on](https://extensions.blender.org/add-ons/mpfb/) and these [MakeHuman packs](https://static.makehumancommunity.org/assets/assetpacks.html), unpacked in the add-on's data folder: `makehuman_system_assets`, `suits01`, `hair01`, `glasses01`, `eyebrows01`, `faceunits01` and `visemes02`. `BLENDER_USER_RESOURCES` points at the folder with the add-on. The work folder also needs `eye_blue.png` from the system assets.

```bash
python people.py gerald work/gerald.blend && python people.py margaret work/margaret.blend
```

```bash
python take.py work/take.json && python voices.py work/vo && python story.py work/vo work/story
```

```bash
for k in 0 1 2 3 4 5 6 7 8 9; do python film.py work shot $k --size 60 --spp 8; done
```

```bash
python finish.py work gerald_bow.mp4
```

The furniture and surfaces go in `work/ph`: run `furniture.py` there with the names used in `restaurant.py`, and `blender/textures.py` with the surfaces.

## Who made what

- People, clothes, hair and faces: the MakeHuman community, CC0
- Furniture and surfaces: [Poly Haven](https://polyhaven.com), CC0
- Caption font: Fredoka, Open Font License
- Voices: elevenlabs.io
