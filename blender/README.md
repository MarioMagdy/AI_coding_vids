# Roblox-style pictures, made in Blender

No Roblox Studio and no Blender window needed: `pip install bpy pillow` gives Python the whole of Blender.

| File | What it does |
|---|---|
| `avatar.py` | Loads Roblox's official blocky avatar, paints its clothes and faces, and poses it (`pose(LeftUpperArm=(forward, outward, twist))`) |
| `cairo.py` | Turns the street from episode 1 into a Blender scene with real surfaces, a real sky and soft light |
| `export.mjs` | Exports that street and the cars from `render/` |
| `textures.py` | Downloads the free surfaces and the sky from Poly Haven |
| `look_test.py` | The first 8 seconds, in five shots |
| `stage.py` | A film set: actors, a crowd that shares one mind, cars, a cat, a sign, sandwiches, and `film(...)`, which writes the motion and renders it |
| `nobody_crosses.py` | The other 22 shots of "Nobody Crosses This Road". Each one says where the camera is and who does what at every moment |

`episodes/nobody_crosses.py` holds the story: the lines, the timing, the sound and the captions. The simulator shots are not made in Blender:

```bash
python ../episodes/computer_voice.py <folder with the Kokoro files> <data folder>/pc
```

```bash
python ../episodes/lab_data.py <folder with the runs of sim/live.py> <data folder>/lab.json
```

```bash
node ../render/lab.mjs work/story.json <data folder> work/fr <font.ttf>
```

Make a work folder with `set/` (from `export.mjs`), `tex/` (from `textures.py`), `tmp/`, and `rig/BlockyCharacter.fbx` from Roblox's
[avatar resources](https://create.roblox.com/docs/avatar/resources). Then:

```bash
python -c "import cairo; W='work'; cairo.build(W+'/set', W+'/tex', W+'/street.blend')"
```

```bash
python ../episodes/nobody_crosses.py <folder with data/ and voice/> work
```

```bash
python nobody_crosses.py work mayor 50 5
```

Half size with 5 samples takes about 3 seconds a frame on 4 processor cores. A shot that was stopped carries on where it was.
When every shot is there, the first command with `join` at the end adds the captions; `render/sound.py` makes the sound.

The avatar file belongs to Roblox and is not copied into this repo.
