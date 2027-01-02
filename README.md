# Dorm bed

An adjustable university dorm bed for Blender, with oak ends and a steel spring deck, as a single, raised, bunk or loft bed.

![An oak dorm bed with a black steel spring deck](images/preview.jpg)

- **Four layouts:** single, raised, bunk and loft
- **Adjustable:** the deck moves up and down in 3-inch steps, like a real one, and the bolts and holes follow
- **Every piece is separate:** posts, rungs, rails, bolts, plates and guard rail
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds, built when you need them
- **CC0:** free for anything, with no credit needed

## Quick start

The parts and materials come from other repositories, so those folders have to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/dorm-bed
python3 asset-format/asset_tool.py fetch dorm-bed
```

Then link or append the **Dorm bed** collection from `Dorm bed.blend`. It has no scripts inside.

It's 215 cm long and 97 cm wide, for an 80 × 36 inch mattress. Move or turn it with the **Dorm bed** empty, which is at floor level. Made and tested in Blender 5.3. Older versions haven't been tested.

![Single, raised, bunk and loft layouts](images/layouts.jpg)

## Adding a mattress

There's no mattress here. [Mattress](https://github.com/StoryUniverseStudio/mattress) is a separate model that fits. Put it in the middle, at the height of the springs:

| Bed | Height of the springs |
|---|---|
| Dorm bed | 0.419 m |
| Dorm bed raised | 0.800 m |
| Dorm bunk bed | 0.267 m and 1.410 m |
| Dorm loft bed | 1.562 m |

![The bed with a mattress](images/mattress.jpg)

## Changing it

Open `Dorm bed.blend`, select the **Dorm bed** empty and change its custom properties:

| Setting | What it does | Range |
|---|---|---|
| Mattress length, Mattress width | The mattress it should fit | 1.80 to 2.20 m, 0.75 to 1.55 m |
| End height | Of one end. Bunk and loft beds stack two | 0.60 to 1.70 m |
| Deck step | Which holes hold the deck. Each step is 3 inches | 0 to 20, up to the last hole |
| Layout | What kind of bed it is | 0 single bed, 1 bunk bed, 2 loft bed |
| Upper deck step | The same as Deck step, for a bunk or loft bed | 0 to 20, up to the last hole |
| Rungs | In each end | 2 to 8 |
| Post width | Front to back | 45 to 90 mm |
| Guard rail | A rail on the highest deck | 0 off, 1 on |
| Sag | How far the springs have dropped | 0 to 30 mm |
| Wear | Knocks and rubbed edges | 0 to 1 |
| Wood colour | The stain on the oak | 0 light, 1 honey, 2 brown |
| Steel colour | The paint on the steel | 0 black, 1 grey, 2 beige, 3 brown, 4 white |

- **There's no ladder.**
- **The woven springs are one object.** Everything else is separate.

![Close-up of the springs and a corner bracket](images/close-up.jpg)

![Close-up of the guard rail](images/rail.jpg)

## Where the design comes from

It's a common type of American university bed. The main sizes, the 3-inch steps and the number of wires and springs follow published size sheets for this kind of furniture. The smaller details are estimates, and it isn't a copy of any maker's bed.

## What it's made from

| Part | Repository |
|---|---|
| Posts and rungs | [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) and [Varnished oak](https://github.com/StoryUniverseStudio/wood-oak-varnished) |
| Bolts | [Metal bolt](https://github.com/StoryUniverseStudio/metal-bolt) |
| Springs and woven wires | [Spring fabric](https://github.com/StoryUniverseStudio/spring-fabric), which uses [Coil spring](https://github.com/StoryUniverseStudio/coil-spring) and Metal bar |
| Rails | [Steel angle](https://github.com/StoryUniverseStudio/steel-angle) |
| Bolt holes | [Hole row](https://github.com/StoryUniverseStudio/hole-row) |
| Tubes, guard rail and stacking pins | [Metal bar](https://github.com/StoryUniverseStudio/metal-bar) |
| Plates and corner braces | [Metal sheet](https://github.com/StoryUniverseStudio/metal-sheet) |
| Feet | [Metal fastener](https://github.com/StoryUniverseStudio/metal-fastener) |
| Coating on the steel, and the plastic feet | [Powder coat](https://github.com/StoryUniverseStudio/powder-coat) |

## Rebuilding it

You only need this if you change the design. The bed is described in one file, `Dorm bed.json`, which lists its settings, its parts and where each piece goes. There are no scripts here. The shared compiler in [asset-format](https://github.com/StoryUniverseStudio/asset-format) builds the Blender files from it:

```
python3 asset-format/asset_tool.py fetch dorm-bed --build
blender -b --factory-startup --python-exit-code 1 -P asset-format/compile.py -- "dorm-bed/Dorm bed.json" --make adjustable
```

## Ready-made versions

These are plain meshes that can't be adjusted, for finished scenes. They aren't stored here. Build one with `--make`, such as `--make "Dorm bed raised:Standard"`, or leave out `--make` to build everything.

| Bed | Height | Faces: Hero, Standard, Background |
|---|---|---|
| Dorm bed | 91 cm | 1,449,000, 423,000, 32,000 |
| Dorm bed raised | 91 cm, plus a guard rail | 1,640,000, 432,000, 33,000 |
| Dorm bunk bed | 183 cm | 3,081,000, 855,000, 65,000 |
| Dorm loft bed | 183 cm | 2,276,000, 522,000, 35,000 |

How recipes work is explained in [RECIPES.md](https://github.com/StoryUniverseStudio/asset-format/blob/v1.4.0/RECIPES.md).

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. Nothing here uses any image files.

The mattress in the picture is [Mattress](https://github.com/StoryUniverseStudio/mattress), with [Coated fabric](https://github.com/StoryUniverseStudio/coated-fabric).

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the recipe, the parts and the program that builds it, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **2.1.3:** now lists Spring fabric 1.0.1. It looks and works the same as before
- **2.1.2:** the hidden shapes that cut its holes no longer show when you link it into a scene. It looks and works the same as before
- **2.1.1:** its file list names the newest version of every part, and its recipe passes the new check on moving parts. It looks and works the same as before
- **2.1.0:** the recipe says where each part comes from. The tooltip of a setting with a fixed set of choices now lists them. It looks and works the same as before
- **2.0.0:** now built from a recipe, `Dorm bed.json`, instead of its own scripts. The ready-made files are no longer stored here, because the recipe can build them. The adjustable bed looks and works the same. The old files and scripts are in version 1.1.0
- **1.1.0:** links to its parts instead of holding copies, so it needs their folders beside it too. Settings can now be changed where it is linked into another file. New **Shown** setting, which hides everything. It looks the same as before
- **1.0.0:** first version
