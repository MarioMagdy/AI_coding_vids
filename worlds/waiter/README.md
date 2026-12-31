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
| `two.py`, `film_two.py`, `finish_two.py` | Version 2: its timeline, its new shots and its cut. The script is [SCRIPT_2.md](SCRIPT_2.md) |
| `again.py` | Records all voices again and fits them to the finished pictures, so nothing is drawn again |
| `subtitles.py` | Subtitle files in English and Egyptian Arabic for version 2 |

## Saved, so that the film can be cut again

`saved/` holds what can't be made twice in exactly the same way: every recorded line with the timing of its letters (`voices/`), Gerald and Margaret as Blender files, and the recordings and timelines of all three films (`takes/`). The voices were recorded on the free plan of elevenlabs.io. The Blender files look for their textures in the MakeHuman packs below. The single drawn pictures (2.6 GB) are not in the repository; `film.py`, `film_full.py` and `film_two.py` draw them again.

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

Version 2 uses the frames of both, and adds its own. `take_two.json` holds one recording, `serve422`: run 422 of 512 with `brains/serve.pt` under the rule `serve` (seed 11, no noise), saved with the function `one` in `take.py`.

```bash
python brain.py work data && python two.py work/vo work/story_two && python film_two.py work hall 1.6
```

```bash
for k in problem goal pay keep lean give1 give2 goal2 last ask; do python film_two.py work shot $k; done
```

```bash
python finish_two.py work gerald_works_for_tips_v2.mp4
```

In Egyptian Arabic: `two_eg.py` (script and timing), `arabic.py` (the words drawn on the pictures) and `finish_eg.py`. How to record it is in the main README.

The furniture and surfaces go in `work/ph`: run `furniture.py` there with the names used in `restaurant.py`, and `blender/textures.py` with the surfaces.

## Who made what

- People, clothes, hair and faces: the MakeHuman community, CC0
- Furniture and surfaces: [Poly Haven](https://polyhaven.com), CC0
- Caption font: Fredoka, Open Font License
- Voices: elevenlabs.io

## New voices for version 2

The saved recordings come from the free plan, so the film may not earn money with them. On a paid plan, three takes of every line cost about 9,700 credits:

```bash
python again.py record work/takes
```

```bash
python again.py fit saved/voices work/takes work/story_two <faster-whisper model folder> && python finish_two.py work gerald.mp4
```

It picks the best take of each line and keeps every phrase at its old place and length. It lists the lines that should be listened to.
