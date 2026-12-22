# Roblox-style pictures, made in Blender

No Roblox Studio and no Blender window needed: `pip install bpy pillow` gives Python the whole of Blender.

| File | What it does |
|---|---|
| `avatar.py` | Loads Roblox's official blocky avatar, paints its clothes and faces, and poses it (`pose(LeftUpperArm=(forward, outward, twist))`) |
| `cairo.py` | Turns the street from episode 1 into a Blender scene with real surfaces, a real sky and soft light |
| `export.mjs` | Exports that street and the cars from `render/` |
| `textures.py` | Downloads the free surfaces and the sky from Poly Haven |
| `look_test.py` | An 8 second test in five shots. `episodes/roblox_look.py` adds the voice, sound and captions |

Make a work folder with `set/` (from `export.mjs`), `tex/` (from `textures.py`), `tmp/`, and `rig/BlockyCharacter.fbx` from Roblox's
[avatar resources](https://create.roblox.com/docs/avatar/resources). Then:

```bash
python -c "import cairo; W='work'; cairo.build(W+'/set', W+'/tex', W+'/street.blend')"
```

```bash
python look_test.py work wave 50 12
```

The avatar file belongs to Roblox and is not copied into this repo.
