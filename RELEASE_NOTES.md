# Schematics v1.8.8

Schematics 1.8.8 targets Endstone 0.11.19, BDS 1.26.71.1 (26.71, protocol 2259) and optional BlockData 0.6.13.

The 1.8.7 wheel already supports this runtime. Its installation ZIP included older instructions for 1.8.4. This release corrects the wheel filename, startup example and provider instructions. A regression test now checks them against the package version. Existing 1.8.7 installations need no data changes.

Stop the server and back up the plugin data before replacing the old wheel. Keep your configuration, MySQL or MariaDB database and add-on packs. For block metadata retention, use the [BlockData 0.6.13 inspector wheel](https://github.com/TheNINJALLO/endstone-blockdata-api/releases/tag/v0.6.13) on Linux x86-64 with CPython 3.14 and glibc 2.38 or newer. The wheel includes its own native provider.

## Historical v1.8.4 notes

Individual block read, write, verification, or strict metadata failures now skip that record and continue. Completion messages retain honest failure counts; console and `paste_reports/*.json` record identifiers, coordinates, and reasons, with up to 20 samples per operation. Available undo includes observed changes made before a native setter threw.

Placement fills omitted vanilla namespaces and tries explicit vanilla renames before default-state fallback. Saved palettes and database payloads stay intact. The wheel bundles a separate catalog extracted from official vanilla BDS 1.26.70.3: 1,507 blocks, 1,651 items, 147 potion combinations, tool/weapon grouping, all exposed states, effects, enchantments, entities, biomes, and namespaced references in shipped JSON. Startup exports the actual destination Endstone block/item/enchantment registries and its potion/effect API identifiers alongside that reference. Native catalog reads are spread across ticks; file serialization runs on a worker.

Keep Endstone 0.11.16 / BDS 1.26.65.1 for this plugin's qualified runtime. The newer vanilla catalog is a reference and does not make that newer BDS version compatible with Endstone 0.11.16. Install the matching custom behavior packs when their blocks are needed.

`placement.block_error_policy = "skip"` merges automatically into existing configurations. `"abort"` restores stopping after `performance.max_paste_failures` is exceeded. An explicit `missing_block_policy = "abort"` still stops missing types. Keep verification enabled. Chunk residency and unavailable dimensions retain their existing operation-level checks.

See [catalog scope and regeneration](docs/identifier-catalog.md), [installation](INSTALL.md), and [validation](docs/validation-1.8.4.md). This release does not change the save format or database schema.

## Historical v1.8.2 notes

Fixes a reproduced false paste failure where `minecraft:flowing_lava {'liquid_depth': 0}` reads back as `minecraft:lava {'liquid_depth': 0}`. The same issue affects flowing water and other liquid depths. Registry resolution alone did not fix this because `create_block_data` preserves the flowing name while the placed world block uses the still name.

Paste verification now treats only the vanilla lava/flowing-lava and water/flowing-water name pairs as equivalent, while comparing their complete states exactly. This comparison also applies to unchanged-block checks and retries. Wrong depths, wrong materials, custom namespaces and ignored writes still fail. Saved palettes remain unchanged; undo/redo retains the actual world block identifiers and states.

## Upgrade

If an earlier paste stopped and partial undo is available, use `/schem undo` before shutting down when you need to restore the destination. Undo history does not survive a restart.

Stop Endstone, remove older schematic wheels, install `endstone_ninjos_schematics-1.8.2-py3-none-any.whl`, and restart. `/schem version` should report build `fluid-paste-verification-20261003`.

Keep existing saves, categories, configuration and add-on packs. This patch adds no database schema changes. Keep `verify_paste_writes = true` and `max_paste_failures = 0`; disabling verification can hide genuinely incomplete pastes.

## Validation

**226 automated tests passed**; six database integration cases were skipped because no disposable database was configured. The 90 new liquid regressions cover both alias directions, every depth, retries, unchanged checks, undo/redo and strict failures. An isolated Windows Endstone 0.11.11 / BDS 1.26.51.1 run reproduced 32 false flowing-liquid failures in v1.8.1. The packaged v1.8.2 wheel passed all **74 real-server cases**, including placement, unchanged-block skipping, undo and redo.

See the [validation record](https://github.com/TheNINJALLO/endstone-schematic-cloud/blob/v1.8.2/docs/validation-1.8.2.md) for reproduction commands, wheel hashes and scope. The player's complete schematic and production world were not part of the isolated run.
