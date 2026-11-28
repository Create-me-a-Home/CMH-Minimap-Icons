# CMH Minimap Icons

A resource pack for Minecraft 1.20.1 that gives an icon on Xaero's Minimap to the modded creatures of the Create Me a Home modpack that Xaero would otherwise draw as a dot (mostly GeckoLib creatures). Every icon is a capture of the creature made in game; no third-party icon or image is used.

- Requires Xaero's Minimap. Client only.
- The pack source is in `pack/`: one definition `assets/xaerominimap/entity/icon/definition/<ns>/<id>.json` and one 64x64 `outlined_sprite` per creature.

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

This project is developed with the help of AI coding assistants (Claude, Codex, Mistral). They help write and review the code, scripts, configuration and documentation, under Peyrlac's direction: Peyrlac decides what is made, tests it and validates every change before it is released. The design and the artistic direction are Peyrlac's. No image-generation AI is used: every icon is a capture of the creature made in game.

## License

GNU GPL v3, see [LICENSE](LICENSE), with additional terms in [NOTICE](NOTICE): forks must keep the credit and a link to the original, be marked as modified, and never be presented as someone else's work. The creatures shown in the icons were designed by the authors of their mods; this license covers only the captures, their framing and the pack. Made by Peyrlac for the [Create Me a Home](https://modrinth.com/modpack/create-me-a-home) modpack.
