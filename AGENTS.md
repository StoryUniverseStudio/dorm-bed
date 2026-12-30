# Dorm bed: notes for AI agents

An assembly of separate objects that follow one control object. Most pieces come from other repositories. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Dorm bed.blend` | The adjustable assembly |
| `Dorm bed - *.blend`, `Dorm bed raised - *.blend`, `Dorm bunk bed - *.blend`, `Dorm loft bed - *.blend` | Ready-made, as plain meshes |
| `source/dorm_bed.py` | Where every piece goes. **This is the master** |
| `source/bed_parts.py` | Shapes made only for this bed: angle steel, rows of holes, woven springs |
| `source/live.py` | Turns sizes into drivers. The same file is in our other assemblies |
| `source/build.py` | Rebuilds every `.blend` here |
| `asset.json` | The version, and which other repositories this needs, at the exact versions used. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Dorm bed.blend", link=False) as (src, dst):
    dst.collections = ["Dorm bed"]
bpy.context.scene.collection.children.link(dst.collections[0])
bed = bpy.data.objects["Dorm bed"]
bed["Layout"] = 1
bed["Deck step"] = 2
bed["Guard rail"] = 1
bed.update_tag()
bpy.context.view_layer.update()
```

- **Call `update_tag()`** after setting values from a script, or nothing moves.
- **Keep the folders** listed under `open` in `asset.json` beside this one, or its parts and materials are missing.
- Units are metres.

## What to rely on

- **Origin:** the **Dorm bed** empty is under the middle of the bed, at floor level. The bed lies along X, with the head at -X. The open side with the guard rail faces -Y.
- **Collections:** named after the bed, such as `Dorm loft bed`. The empty inside is always `Dorm bed`.
- **Mattress height:** `0.0765 + 0.0762 * (Deck step + 0.5)`. For the upper deck, use Upper deck step and add End height.
- **Pieces:** `Dorm bed, <part>`, such as `Dorm bed, deck front rail` and `Dorm bed, upper head rung 3`.

## Known traps

- **Everything is linked, not copied.** To change a part, change its own repository. Ready-made files here store only the shapes that no other file has.
- **To use it inside something else,** link its collection and make a library override, with `collection.override_hierarchy_create(scene, view_layer, do_fully_editable=True)`. Changed settings are then kept. To hide it, set or drive **Shown** on its control object. Drivers added to its other pieces are lost when the file is saved.
- **Steps stop at the last pair of holes,** so a high number may do nothing on a short end.
- **Unused pieces are hidden, not deleted.** In `Dorm bed.blend`, drivers set `hide_render` and `hide_viewport`.
- **Hole objects are cutters.** They're needed and never render.
- **Nothing checks for headroom** between bunks, or between the bed and a ceiling.
- **Two beds in one scene** need the second one's names, because Blender adds `.001`.
- **Drivers must stay simple,** or they stop working on other computers.

## Change it

1. To change the shape of a part, change that part's repository. To change what goes where, edit `source/dorm_bed.py`.
2. Get every repository it needs with `asset_tool.py fetch dorm-bed --build`.
3. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps.
4. Check every layout at several sizes, and render the corner brackets.
5. Keep object, collection and setting names the same, because other scenes depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
