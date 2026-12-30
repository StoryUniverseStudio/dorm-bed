# Dorm bed: notes for AI agents

An assembly of separate objects that follow one control object. The pieces come from other repositories. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. If `asset-format` is beside this folder, it's `../asset-format/AGENT_GUIDE.md`. This file covers only what is special about the bed.

## Files

| File | What it is |
|---|---|
| `Dorm bed.json` | The recipe: every setting, part and position. **This is the master** |
| `Dorm bed.blend` | The adjustable assembly, built from the recipe. Don't edit it by hand |
| `asset.json` | The version, its settings, and which other repositories it needs |

## What to rely on

- **Origin:** the **Dorm bed** empty is under the middle of the bed, at floor level. The bed lies along X, with the head at -X. The open side with the guard rail faces -Y.
- **Collections:** `Dorm bed`. Ready-made versions are named after themselves, such as `Dorm loft bed`. The empty inside is always `Dorm bed`.
- **Mattress height:** `0.0765 + 0.0762 * (Deck step + 0.5)`. For the upper deck, use Upper deck step and add End height.
- **Pieces:** `Dorm bed, <part>`, such as `Dorm bed, deck front rail` and `Dorm bed, upper head rung 3`.

## Known traps

- **Steps stop at the last pair of holes,** so a high number may do nothing on a short end.
- **Ready-made versions aren't stored here.** Build them with `--make`, and don't commit them.
- **Unused pieces are hidden, not deleted.** In `Dorm bed.blend`, drivers set `hide_render` and `hide_viewport`.
- **Hole objects are cutters.** They're needed and never render.
- **Nothing checks for headroom** between bunks, or between the bed and a ceiling.

## Change it

Edit `Dorm bed.json`, then follow the shared guide. Check every layout at several sizes, and render the corner brackets.
