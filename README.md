# Ash bed

An adjustable bed of ash with bits of charcoal in it, for Blender: fireplaces, campfires and burnt patches.

![Five beds of ash made from the same model](images/shapes.jpg)

- **Soft edges:** the ash thins out into specks, so it blends into any ground
- **Real charcoal:** the bits are modelled, and can glow
- **Any state:** a deep fresh bed, a thin old one, or a raked-out hollow
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Ash bed.blend`, or append the **Ash bed** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
3. **For a common size,** use the settings under [Common sizes](#common-sizes).
4. Replace the two placeholder materials. The pictures here show [Ash](https://github.com/StoryUniverseStudio/ash) and [Charred wood](https://github.com/StoryUniverseStudio/wood-charred). Use **Glowing embers** from the same place for a live fire.

The origin is in the middle, at ground level. The underside goes about 1 cm below it.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length, Width, Height | The size of the heap. The outline is a little smaller, because it wanders |
| Seed | A different heap for each number |
| Uneven edge | How far the outline wanders from an oval |
| Lumps | Soft mounds and dips |
| Hollow | Sinks the middle, as if raked out or rained on |
| Bits, Bit size | How many pieces of charcoal, and how big the largest are. None at Background |
| Soot | Blackens the outer part |
| Fade | How much of the edge thins out and lets the ground show |
| Ash, Charcoal | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "ash-bed-700:Hero"
```

| Piece | Length | For |
|---|---|---|
| Ash bed 700 | 70 cm | A small fireplace |
| Ash heap 300 | 30 cm | Tipped out in a pile |
| Old ash bed 1100 | 1.1 m | Thin, sunken and sooty |
| Fresh ash bed 1100 | 1.1 m | Under a burning fire |
| Cold ash bed 1100 | 1.1 m | Deeper and lumpier |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Ash bed 700 |
||---|---|
| Hero | About 370,960 |
| Standard | 3,570 |
| Background | 160 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- Three point attributes, from 0 to 1, are there for your materials to use: `soot` on the outer part, `fade` where the ash should disappear, and `cavity` in cracks in the charcoal.
- **Your ash material must use `fade` for transparency,** or you'll see the hard edge and sides of the shape.
- The UV map is called `UVMap`. One unit is 1 metre, seen from above.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. The model and the materials in the pictures use no images.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version
