# Identifier catalog

`src/endstone_ninjos_schematics/data/identifiers.json` is a standalone, versioned JSON reference bundled in the wheel. The plugin writes a copy under its data directory at startup and adds the current server's `destination_server` section. No database connection is needed for that export.

The reference was extracted by starting an isolated vanilla Windows **BDS 1.26.70.3** downloaded from [Mojang's dedicated server download service](https://net-secondary.web.minecraft-services.net/api/v1.0/download/links). Its ZIP SHA-256 is `f6ab4f35d22a74bfe2cb578fe071d58a99ff37bda49baff455319dfd6a9cc82c`. The file records the exact download URL and the version reported by the running executable. Source-defined identifiers have their original JSON file paths.

| Registry | Entries |
| --- | ---: |
| Blocks | 1,507 |
| Items | 1,651 |
| Tools and weapons (subset of items) | 51 |
| Block-state definitions and allowed values | 163 |
| Potion effects/variants | 49 |
| Potion delivery types | 3 |
| Potion effect/delivery combinations | 147 |
| Effects | 39 |
| Enchantments | 42 |
| Entities | 131 |
| Biomes | 90 |

All entries returned by these vanilla runtime registries are included, rather than a hand-maintained item/block shortlist. The tools/weapon grouping uses runtime tags plus explicit utility item IDs; the complete item registry is authoritative for every item. Blocks retain canonical default states and item equivalents; items retain tags, components, and stack sizes. Block-state definitions list allowed values, rather than expanding every possible permutation. The catalog additionally indexes namespaced tokens in **782 shipped JSON files**. Those tokens can name components, events, or references and are deliberately separate from placeable block IDs.

The `block_aliases` section is an explicit compatibility table maintained by the plugin. Placement tries the normalized source ID and its listed vanilla rename against the **live destination server**, preserving full source states before attempting a default-state fallback. The catalog is a reference, not a whitelist: installed custom namespaces are passed through, and future/custom IDs are not rejected merely because the bundled snapshot lacks them. Default-state substitutions are still reported. Item IDs and potion names are never treated as block IDs.

The latest vanilla reference and live Endstone APIs use different names for some concepts. For example, Script API potion delivery identifiers such as `ThrownSplash` are kept verbatim; Endstone potion constants such as `minecraft:potion_type:water` are recorded separately with their API source. Runtime numeric IDs can change between servers and are not used as persistent identifiers.

The live export enumerates every available Endstone `BlockType`, `ItemType`, and `Enchantment`, including custom types installed on that destination. It also lists every effect and potion string exposed by the installed Endstone API. Unsupported registry reads appear in `destination_server.errors`. It does not imply a behavior pack is installed just because its name appears in the vanilla snapshot or in a schematic.

Coverage is bounded by the actual source: internal registries not exposed by Script API/Endstone, content locked in proprietary packed assets, client-only assets, and add-ons not installed on the inspected server cannot be exhaustively claimed from this export. The schema keeps that limitation explicit.

## Regenerate from the latest stable server

On Windows, using Python 3.11+ with the plugin's normal dependencies:

```powershell
python scripts/build_identifier_catalog.py --work C:/scratch/ninjos-catalog-new --output src/endstone_ninjos_schematics/data/identifiers.json
```

Use a new work directory each time. The script discovers Mojang's current stable Windows download, extracts it with safe paths, creates a temporary diagnostic behavior pack and allow-listed disposable world on ports 39431/39432, exports the registries, and stops the server. It preserves its server log and refuses incomplete registry output. It never injects Endstone into an unsupported BDS version. `--api-version` selects a stable Script API version supported by the downloaded server (default `2.10.0`).

To use an existing official ZIP, supply both `--archive PATH` and `--archive-url ORIGINAL_URL`. This records its original provenance rather than labeling an older ZIP as today's latest download.

The extractor uses Microsoft's documented [block catalog](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/blocktypes), [item catalog](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/itemtypes), [block states](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/blockstates), and [potion registries](https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/potions).
