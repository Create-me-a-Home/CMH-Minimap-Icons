# ![CMH Minimap Icons](docs/images/title.png)

A resource pack for Minecraft 1.20.1 that gives an icon on Xaero's Minimap to the modded creatures of the Create Me a Home modpack that Xaero would otherwise draw as a dot (mostly GeckoLib creatures). Every icon is a capture of the creature made in game; no third-party icon or image is used.

- Requires Xaero's Minimap. Client only.
- The pack source is in `pack/`: one definition `assets/xaerominimap/entity/icon/definition/<ns>/<id>.json` and one 64x64 `outlined_sprite` per creature.

## Supported mods

The pack includes 199 icons for creatures from these mods. Coverage is limited to the entities with definitions in this pack; it does not necessarily cover every creature in each mod.

- The Aether (10)
- [Let's Do] BloomingNature (2)
- [Let's Do] Brewery (1)
- Clutter (11)
- Deeper and Darker (2)
- Fetzi's Asian Decoration (1)
- Fowl Play (14)
- Friends&Foes (4)
- Golem Overhaul (8)
- Hexalia (2)
- Hybrid Aquatic (131)
- [Let's Do] Meadow (1)
- Pale Garden Backport (1)
- Perfect Plushies (1)
- Create: Steam 'n' Rails (1)
- Ribbits (1)
- Spawn (6)
- Supplementaries (1)
- [Let's Do] Vinery (1)

## Works well with

- **Icon Xaero's** ([Modrinth](https://modrinth.com/resourcepack/icon-xaeros)): for [The Aether](https://modrinth.com/mod/aether), [Friends&Foes (Fabric/Quilt)](https://modrinth.com/mod/friends-and-foes), [Deeper and Darker](https://modrinth.com/mod/deeperdarker), [\[Let's Do\] Meadow](https://modrinth.com/mod/lets-do-meadow) and [130 more](docs/compatibility.md#icon-xaeros), with icons for creatures this pack does not cover.
- **Hellim's Xaero's Maps Mob Icons** ([Modrinth](https://modrinth.com/resourcepack/hellims-xaeros-maps-mob-icons)): for [Golem Overhaul](https://modrinth.com/mod/golem-overhaul), [Deeper and Darker](https://modrinth.com/mod/deeperdarker), [Ribbits](https://modrinth.com/mod/ribbits), [Friends&Foes (Fabric/Quilt)](https://modrinth.com/mod/friends-and-foes) and [43 more](docs/compatibility.md#hellims-xaeros-maps-mob-icons).
- **Xaero's Minimap Aether Icons** ([Modrinth](https://modrinth.com/resourcepack/xaeros-minimap-aether-icons)): for [The Aether](https://modrinth.com/mod/aether).
- **Xaero's Naturalist Icons** ([Modrinth](https://modrinth.com/resourcepack/xaeros-naturalist-icons)): for [Naturalist](https://modrinth.com/mod/naturalist).
- **Critters and Companions Xaero Icons** ([Modrinth](https://modrinth.com/resourcepack/critters-and-companions-xaero-icons)): for [Critters and Companions](https://modrinth.com/mod/critters-and-companions).

These are separate resource packs and are not included here. When two packs give an icon to the same creature, the one higher in the resource pack list is shown: move a pack above this one to use its icon.

## Building

Requires Python 3 with Pillow.

```
python gen_minimap_icons.py --zip
```

The pack is written to `build/cmh-minimap-icons-<version>.zip`. Copy it to the modpack's `resourcepacks/` folder.

## Regenerating the icons

`tools/capture.py` lists the modded living entities of the test profile and photographs each creature that has no icon, alone in front of a magenta wall. It uses the modpack's test tools: set `CMH_PACK_DIR` to the `CreateMeAHome` folder of the [pack repository](https://github.com/Create-me-a-Home/cmh-modpack), or keep its `CMH Modpack` checkout next to the folder that holds this repository.

```
python -I tools/capture.py [--limit N] [--only id,id]
python gen_minimap_icons.py        # build/captures -> pack/ and build/minimap-icons-sheet.png
python test_gen_minimap_icons.py
```

Look at the contact sheet before building: a creature that is cut off, empty or too small is left out and listed.

## AI notice

Across Create Me a Home, AI assistants were first used only for automation: the build, release and test scripts, and the checks run before each release. Their role has since grown to speed up development.

This project is written with AI coding assistants, mainly Claude (Anthropic): the Python scripts that capture and assemble the icons, the build and test scripts, and the text of this README and of the Modrinth page.

It stays human-curated: Peyrlac decides what is made and how it looks, tests every change in game and validates it before release. The design and the artistic direction are Peyrlac's.

No image-generation AI is used: every icon is a capture of the creature in game, taken by `tools/capture.py` and checked on the contact sheet before it is kept.

## License

GNU GPL v3, see [LICENSE](LICENSE), with additional terms in [NOTICE](NOTICE): forks must keep the credit and a link to the original, be marked as modified, and never be presented as someone else's work. The creatures shown in the icons were designed by the authors of their mods; this license covers only the captures, their framing and the pack. Made by Peyrlac for the [Create Me a Home](https://modrinth.com/modpack/create-me-a-home) modpack.
