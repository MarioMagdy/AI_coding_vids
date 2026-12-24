# Gerald works for tips

An AI waiter on one wheel who does anything for a tip. The script is in [SCRIPT.md](SCRIPT.md).

Gerald's movement comes from training him in a physics simulator. The people are made with MakeHuman, the room with free furniture, and Blender draws it. No Blender window is needed.

| File | What it does |
|---|---|
| `sim.py` | The restaurant as physics, and the training (PPO, from `sim/ppo.py`) |
| `raw.py` | Plays a trained Gerald in simple shapes, to see whether it is funny |
| `take.py` | Saves the recordings that the film uses |
| `people.py` | Makes Gerald and Margaret: faces, clothes, moustache, curls, pearls |
| `puppet.py` | Moves a MakeHuman skeleton by saying where hands, feet and eyes should be |
| `furniture.py`, `restaurant.py` | Downloads the furniture and builds the room |
| `voices.py`, `story.py` | Records the lines, and lays out what is said and seen to the second |
| `film.py` | Films a shot of the bow scene. It draws the room once and then only what moves |
| `full.py`, `film_full.py` | The whole story: its timeline, and the shots that the bow scene doesn't have |
| `finish.py` | Captions, coin counter and sound |
| `brain.py` | Three short looks inside Gerald, drawn from what his real networks do |
| `film_two.py` | New shots for version 2. The script for it is [SCRIPT_2.md](SCRIPT_2.md) |

## Making the film again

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

That is the bow scene. The whole story needs its frames, and these steps after it:

```bash
python take.py work/take_full.json && python full.py work/vo work/story_f && python film_full.py work jar
```

```bash
for k in enter roll plank wait tips hall pay push arrive close_ longer try400 try1600 try2500 ride stand fork bowtalk think; do python film_full.py work shot $k; done
```

```bash
python finish.py work gerald_works_for_tips.mp4 --full
```

The furniture and surfaces go in `work/ph`: run `furniture.py` there with the names used in `restaurant.py`, and `blender/textures.py` with the surfaces.

## Who made what

- People, clothes, hair and faces: the MakeHuman community, CC0
- Furniture and surfaces: [Poly Haven](https://polyhaven.com), CC0
- Caption font: Fredoka, Open Font License
- Voices: elevenlabs.io
