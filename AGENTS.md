# Ash bed: notes for AI agents

An adjustable bed of ash with bits of charcoal. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Ash bed.blend` | The adjustable model. The node group is called `Ash bed` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Ash bed.blend", link=False) as (src, dst):
    dst.node_groups = ["Ash bed"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Ash bed", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.9, "Height": 0.05, "Bits": 0.8, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Position:** the origin is in the middle at ground level, so place it at the height of the ground.
- **It's a closed shape** with a flat underside. The sides and underside have `fade` at 1, so [Ash](https://github.com/StoryUniverseStudio/ash) hides them.
- **On bumpy ground,** a shrinkwrap modifier placed after this one would flatten the heap. Raise the bed slightly instead.
- **Materials:** two slots, set through the **Ash** and **Charcoal** sockets.
- **Attributes:** `soot`, `fade` and `cavity`, all on points, 0 to 1.
- **The charcoal bits are part of the mesh,** in the same places at Hero and Standard. For lumps you can move, use [Log](https://github.com/StoryUniverseStudio/log).
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `ash-bed/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
