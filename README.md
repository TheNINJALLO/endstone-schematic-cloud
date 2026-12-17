> Compatibility build **1.8.6** targets **Endstone 0.11.18 / BDS 1.26.71.1**, protocol **2259**, API level **0.11**. Use **BlockData 0.6.12** on Linux x86-64 with CPython **3.14** for the optional native integration. Preserve configuration and player data. Earlier validation records apply to their original builds.

[Download releases](https://github.com/TheNINJALLO/endstone-schematic-cloud/releases).

> **1.8.4** targets **Endstone 0.11.16 / BDS 1.26.65.1**, protocol **2225**, Python **3.11+**. It bundles an identifier reference extracted from vanilla **BDS 1.26.70.3**. The running destination registry determines which blocks can actually be placed. API level remains **0.11**. Keep configuration and player data when replacing the wheel.

### Identifier catalog and resilient placement (1.8.4)

Individual block read, placement, verification, or strict metadata failures now skip that record and continue the paste. Failures remain visible in completion counts, console messages, and `paste_reports/*.json` under the plugin data folder. Diagnostic samples are capped at 20 per operation. Available undo retains observed changes, including native writes that changed a block before throwing. Missing destination dimensions or lost chunk residency still stop an operation because its remaining world writes cannot be verified safely.

```toml
[placement]
block_error_policy = "skip"
missing_block_policy = "skip"
```

New settings merge into existing configurations. Use `block_error_policy = "abort"` to restore stopping after `performance.max_paste_failures` is exceeded; zero means the first failure. An explicit `missing_block_policy = "abort"` always stops on a missing type. Keep `verify_paste_writes = true`; strict metadata restoration counts an incomplete restoration as a failed record rather than accepting it as successful.

Placement adds omitted `minecraft:` prefixes and tries explicit vanilla renames from the catalog, preserving custom namespaces and trying full states before default-state fallback. Saved palettes and database payloads remain unchanged.

The separate [identifier catalog](src/endstone_ninjos_schematics/data/identifiers.json) contains blocks and default states, item IDs/tags/components, tools and weapons, all exposed potion effects and delivery combinations, effects, enchantments, entities, biomes, and allowed block-state values. It also indexes namespaced identifiers in shipped JSON files. On startup, the plugin exports `identifiers.json` in its data folder with a `destination_server` section containing live Endstone registries, including installed custom block/item types. Runtime IDs are not reused across server versions. [Sources, scope, and regeneration instructions](docs/identifier-catalog.md).

<!-- endstone-professional-header:start -->
<p align="center">
  <img src="docs/assets/banner.svg" width="100%" alt="Ninj-OS Schematic Cloud — streamed cross-server blueprints for Minecraft Bedrock">
</p>

<p align="center">
  <a href="https://github.com/TheNINJALLO/endstone-schematic-cloud/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/TheNINJALLO/endstone-schematic-cloud?display_name=tag&amp;style=for-the-badge&amp;label=Release"></a>
  <a href="https://github.com/TheNINJALLO/endstone-schematic-cloud/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/TheNINJALLO/endstone-schematic-cloud/total?style=for-the-badge&amp;label=Downloads"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/github/license/TheNINJALLO/endstone-schematic-cloud?style=for-the-badge"></a>
</p>

<p align="center">
  <img alt="Endstone API 0.11" src="https://img.shields.io/badge/Endstone_API-0.11-52b7a8?style=flat-square">
  <img alt="Bedrock 26.x" src="https://img.shields.io/badge/Bedrock-26.x-63b8ff?style=flat-square">
  <img alt="Python 3.10 or newer" src="https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white">
  <img alt="MySQL 8 or MariaDB 10.5" src="https://img.shields.io/badge/MySQL_8%2B%20%7C%20MariaDB_10.5%2B-f2b84b?style=flat-square&amp;logo=mysql&amp;logoColor=white">
  <img alt="Optional BlockData integration" src="https://img.shields.io/badge/BlockData-Optional-c084fc?style=flat-square">
</p>

<p align="center">
  <strong>Save once. Preview, paste, back up, and export anywhere in your Endstone network.</strong>
</p>

<p align="center">
  <a href="#overview">Overview</a> &bull;
  <a href="#quick-start">Quick start</a> &bull;
  <a href="#how-to-use-it">How to use</a> &bull;
  <a href="#commands">Commands</a> &bull;
  <a href="#configuration">Configuration</a> &bull;
  <a href="#large-schematic-safety">Large builds</a> &bull;
  <a href="https://github.com/TheNINJALLO/endstone-schematic-cloud/releases">Releases</a>
</p>
<!-- endstone-professional-header:end -->

## Overview

Ninj-OS Schematic Cloud is an Endstone plugin for capturing Minecraft Bedrock structures and sharing them through a central MySQL or MariaDB library. Builders can select a region, upload it once, then load, preview, rotate, and paste it on any connected server using commands or in-game forms.

The plugin is designed for large builds:

- Streams large records through temporary files instead of keeping several full copies in memory.
- Stores compressed payloads in packet-safe, checksum-verified database chunks.
- Divides world reads and writes across server ticks.
- Applies a real-time paste budget to protect the Bedrock main thread.
- Holds and verifies each chunk before reading or writing it.
- Organizes shared saves into categories, with destination selection and moves.
- Supports undo and redo within configurable history limits.
- Retains canonical block-entity NBT and container inventories through the optional BlockData API.
- Continues active world operations if the initiating player disconnects.
- Exports lossless native backups and Sponge Schematic v3 files for WorldEdit or Amulet.

```mermaid
flowchart LR
    A[Select a build] --> B[Stream and verify]
    B --> C[(Shared MySQL library)]
    C --> D[Load on any server]
    D --> E[Preview and rotate]
    E --> F[Chunk-safe paste]
    C --> G[Native NSCM backup]
    C --> H[WorldEdit / Amulet export]
```

## Quick start

### Requirements

| Component | Supported |
|---|---|
| Endstone API | `0.11` |
| Endstone runtime | `0.11.18` |
| Minecraft Bedrock / BDS | `1.26.71.1` (runtime `26.71`) |
| Python | `3.11+` |
| Database | MySQL `8.0+` or MariaDB `10.5+` |
| Plugin release | `v1.8.6` |
| Block metadata | Optional [BlockData `0.6.12`](https://github.com/TheNINJALLO/endstone-blockdata-api/releases/tag/v0.6.12), Linux x86-64 / CPython `3.14` |

### 1. Download and install

Download the latest wheel from [GitHub Releases](https://github.com/TheNINJALLO/endstone-schematic-cloud/releases/latest), or use the GitHub CLI:

```bash
gh release download v1.8.6 \
  --repo TheNINJALLO/endstone-schematic-cloud \
  --pattern "*.whl"
```

Stop the server, remove every older `endstone_ninjos_schematics-*.whl`, place the new wheel in the top-level `plugins/` directory, and start Endstone once so the default configuration is created.

> [!IMPORTANT]
> Replace the wheel while the server is fully stopped. Do not use `/reload` for wheel upgrades.

### 2. Create the database

Edit the host and password placeholders in [database/create_database_example.sql](database/create_database_example.sql), then run it as a database administrator:

```bash
mysql -u root -p < database/create_database_example.sql
```

The plugin can create and upgrade its own tables when `auto_create_schema = true`; the database account still needs the permissions shown in the example SQL file.

### 3. Configure the connection

Open the generated plugin `config.toml` and set the database connection:

```toml
[database]
host = "10.0.0.25"
port = 3306
user = "schematics"
password = "replace-with-a-strong-password"
database = "ninjos_schematics"
namespace = "global"
table_prefix = "ninjos_"
auto_create_schema = true

[server]
server_id = "survival-1"

[blockdata]
enabled = true
strict_restore = true
max_uncompressed_mb = 64
```

For multiple servers:

- Point every server at the same database.
- Use the same `database.namespace` for servers that should share a library.
- Give every server a unique `server.server_id` for audit metadata.
- Keep database credentials in each server's local configuration, never in Git.

Environment variables can override sensitive connection values:

| Variable | Setting |
|---|---|
| `NINJOS_SCHEM_DB_HOST` | Database host |
| `NINJOS_SCHEM_DB_PORT` | Database port |
| `NINJOS_SCHEM_DB_USER` | Database user |
| `NINJOS_SCHEM_DB_PASSWORD` | Database password |
| `NINJOS_SCHEM_DB_NAME` | Database name |
| `NINJOS_SCHEM_DB_SSL_CA` | CA certificate path |
| `NINJOS_SCHEM_NAMESPACE` | Shared library namespace |

### 4. Verify the installation

Restart Endstone and run:

```text
/schem version
/schem dbtest
/schem status
```

The startup log for this release contains:

```text
Enabled v1.8.4 build=identifier-resilient-paste-20261208
```

If BlockData is installed, startup also reports its API version and active adapter. `/schem status` shows `BlockData retention: Ready`.

## Access control

Every player-facing action requires either server operator status or the configured scoreboard tag. The default tag is `architect`:

```mcfunction
/tag <player> add architect
/tag <player> remove architect
```

Change it in `config.toml` if your network uses another role:

```toml
[access]
architect_tag = "architect"
denied_message = "Only server operators and players with the architect tag can use Ninj-OS Schematics."
```

The console may run `/schem version` and `/schem dbtest`; placement and library workflows require an authorized in-game player.

## How to use it

The easiest entry point is:

```text
/schem menu
```

The form UI covers selection saving, cloud browsing, placement, undo/redo, diagnostics, tools, and active-job cancellation.

### Save a structure to the cloud

1. Set both selection corners:

   ```text
   /schem pos1
   /schem pos2
   ```

   Running these commands without coordinates uses your current block position. You can also provide exact coordinates, for example `/schem pos1 -32 64 48`.

2. Confirm the selection with `/schem status`.
3. Save it:

   ```text
   /schem save castle-gate true false
   ```

   The optional arguments are `include_air`, `overwrite`, and `category`.

   - `include_air = true` stores the complete selected volume. When pasted, saved air clears destination blocks.
   - `include_air = false` creates a sparse schematic and leaves unspecified destination blocks untouched.
   - `overwrite = true` replaces an existing cloud entry with the same normalized name.

4. Watch `/schem status` while the selection is scanned, compressed, uploaded, and verified.

Schematic names normalize to lowercase and may contain letters, numbers, dots, underscores, and dashes. Names are limited to 64 characters.

### Organize storage categories

Open **Storage Categories** in `/schem menu` to create and browse categories. **Save Current Selection** asks for a destination before opening the save form. Open an existing library item and choose **Move to Category** to relocate it, including back to **Uncategorized**. Category and library lists have previous/next pages.

```text
/schem category create castles
/schem save castle-gate true false castles
/schem category browse castles
/schem move castle-gate castles
/schem move castle-gate uncategorized
```

Create the destination category before moving. Existing saves appear under Uncategorized after upgrading. Categories are shared within `database.namespace`; moves leave the saved block data intact. Schematic names remain unique across all categories in that namespace. Omitting the save category preserves an existing entry's category on overwrite; new entries default to Uncategorized. Use `uncategorized` explicitly to clear the category.

### Load, position, and paste a structure

1. Browse the shared library:

   ```text
   /schem list
   /schem list castle
   ```

2. Download a schematic:

   ```text
   /schem load castle-gate
   ```

3. Move and rotate the preview:

   ```text
   /schem anchor
   /schem rotate cw
   /schem preview
   ```

   `/schem anchor` uses your current position. Exact coordinates are also supported.

4. Review the confirmation screen with `/schem paste`.
5. Start the paste with `/schem confirm`.
6. Use `/schem status` to monitor progress. Use `/schem cancel` to stop the job or `/schem undo` after completion.

> [!NOTE]
> Paste, undo, and redo jobs continue if the initiating player disconnects. Reconnect with the same account to view status or cancel the operation.

### Retain block-entity data with BlockData

Install the native plugin and matching platform/Python bridge from the same [`endstone-blockdata`](https://github.com/TheNINJALLO/endstone-blockdata-api/releases) release as the running BDS and Endstone build. Restart the server; do not mix bridge and native-plugin versions.

Schematic Cloud uses the installed Python API and live bridge; it neither pins a BlockData release number nor downloads the latest release. The `v2` in `endstone:blockdata:v2` identifies the service ABI, not the BlockData package version. The plugin's `api_version = "0.11"` refers to Endstone.

The native `blockdata_api` plugin is an optional load dependency. If detection fails during startup, Schematic Cloud retries on the next tick, then every 100 ticks while no save or paste is active. It reports the connected API version and adapter when detection succeeds. An unavailable-service error identifies whether the native plugin is missing, disabled, or loaded without its service; installing only the Python package does not provide the native service.

When the live `endstone:blockdata:v2` service is available, a cloud save captures coordinate-free canonical actor NBT and occupied container slots into the sparse NSCM v2 metadata section. Paste performs these operations on the primary thread:

1. Capture destination metadata for undo.
2. Place and verify the base block and states.
3. Restore supported actor NBT through a force patch.
4. Restore occupied items and explicitly clear every empty container slot.
5. Capture the result for redo history.

Typed NBT byte, short, long, and float values are preserved. Metadata coordinates rotate with their blocks. `strict_restore = true` counts an incomplete metadata restoration as a failed record and retains available undo. `placement.block_error_policy` selects continuing or stopping after that failure.

The integration is optional for ordinary blocks. If it is unavailable, block types and states still save and paste normally. A schematic that actually contains retained metadata requires BlockData on the destination while strict restoration is enabled.

> [!IMPORTANT]
> NSCM v1 cloud rows and backups remain readable in v1.8.2. New saves use NSCM v2; update every connected schematic server before sharing newly saved v2 entries.

### Use the optional in-game tools

Activate both packs from `addon/` on the world, then run:

```text
/schem tools
```

| Tool | Interaction |
|---|---|
| Selection Wand | Left-click a block for position 1; right-click for position 2 |
| Placement Anchor | Right-click a block to move the loaded schematic |
| Rotator | Right-click to rotate the current placement clockwise |
| Cloud Tablet | Right-click to open the main menu |
| Undo Tool | Right-click to undo |
| Redo Tool | Right-click to redo |
| Confirm Tool | Right-click to confirm the current paste |

Commands remain available if you choose not to install the add-on packs.

### Back up or export a cloud schematic

Native backups preserve the exact cloud payload:

```text
/schem export castle-gate
```

WorldEdit and Amulet exports use Sponge Schematic v3:

```text
/schem export-worldedit castle-gate
```

| Format | Extension | Intended use |
|---|---|---|
| Native NSCM | `.nscm` | Lossless Ninj-OS backup and database-level recovery |
| Sponge Schematic v3 | `.schem` | Modern WorldEdit and Amulet workflows |

The Sponge exporter preserves dimensions, the block palette, mapped states, author metadata, source server, and origin. Native `.nscm` backups retain the BlockData sidecar exactly. Sponge v3 conversion does not currently translate that Bedrock actor data, so container inventories, sign text, command-block commands, lectern books, spawner data, entities, and biomes are not exported to `.schem`.

> [!CAUTION]
> `/schem remove` permanently deletes a cloud row and its payload for every connected server. Prefer `/schem backup-remove` when a recoverable native copy is required. `/schem archive` hides an entry without deleting its database row.

## Commands

All aliases reach the same centralized operator-or-architect access check.

See [commands.md](commands.md) for the dedicated command reference, argument rules, aliases, examples, and recommended workflows.

### Selection and menu

| Command | What it does |
|---|---|
| `/schem menu` | Opens the main form UI. Aliases: `ui`, `form` |
| `/schem pos1 [x y z]` | Sets selection corner one. Alias: `p1` |
| `/schem pos2 [x y z]` | Sets selection corner two. Alias: `p2` |
| `/schem selection` | Displays selection and job status. Alias: `sel` |
| `/schem clearselection` | Clears the current selection and outline. Alias: `clearsel` |
| `/schem tools` | Gives the optional add-on tools |

### Cloud library and storage

| Command | What it does |
|---|---|
| `/schem save <name> [include_air] [overwrite] [category]` | Scans and uploads to the selected category |
| `/schem category [list\|create <name>\|browse <name>]` | Creates and browses shared categories |
| `/schem move <name> <category\|uncategorized>` | Moves an existing save without rewriting its payload |
| `/schem list [search]` | Browses or searches active cloud entries. Alias: `browse` |
| `/schem load <name>` | Downloads, validates, and previews a cloud schematic |
| `/schem export <name> [overwrite]` | Writes a native `.nscm` backup. Aliases: `download`, `disk-save` |
| `/schem export-worldedit <name> [overwrite]` | Writes a Sponge v3 `.schem`. Aliases: `worldedit`, `amulet`, `sponge-v3` |
| `/schem diskpath` | Displays the configured native backup directory |
| `/schem worldeditpath` | Displays the configured Sponge export directory |
| `/schem backup-remove <name> [overwrite]` | Verifies a native backup, then permanently removes the MySQL entry. Alias: `export-remove` |
| `/schem remove <name>` | Permanently removes an entry and its payload. Alias: `delete` |
| `/schem archive <name>` | Hides an entry while retaining its database row |

### Placement and history

| Command | What it does |
|---|---|
| `/schem anchor [x y z]` | Moves the loaded schematic anchor; defaults to your position |
| `/schem rotate [0\|90\|180\|270\|cw\|ccw]` | Sets or changes placement rotation |
| `/schem preview` | Refreshes the particle bounding box |
| `/schem paste` | Opens placement confirmation. Alias: `place` |
| `/schem confirm` | Builds the paste plan and begins placement. Alias: `commit` |
| `/schem undo` | Reverts the last completed or recorded partial paste |
| `/schem redo` | Reapplies the last undone paste |
| `/schem cancel` | Cancels the active scan, preparation, paste, or preview |

### Diagnostics

| Command | What it does | Console |
|---|---|:---:|
| `/schem status` | Shows database, storage, selection, placement, history, and job status | No |
| `/schem dbtest` | Tests the configured MySQL/MariaDB connection | Yes |
| `/schem version` | Shows the loaded version, build ID, and module path. Alias: `ver` | Yes |
| `/schem help` | Displays command help. Alias: `?` | No |

## Configuration

The packaged [config.toml](src/endstone_ninjos_schematics/config.toml) is the complete reference. Existing runtime files are merged with newly introduced defaults without replacing administrator values.

| Section | Controls |
|---|---|
| `[database]` | Connection, namespace, payload chunking, retries, timeouts, TLS, and schema creation |
| `[server]` | Unique source-server identifier |
| `[disk]` | Native `.nscm` backup location and limits |
| `[worldedit]` | Sponge v3 export location, Java data version, and reports |
| `[access]` | Operator-or-scoreboard-tag authorization |
| `[performance]` | Scan/paste budgets, chunk loading, physics, verification, and progress |
| `[streaming]` | Spill threshold, temporary workspace, disk reserve, and cleanup |
| `[schematics]` | Default air and overwrite choices |
| `[placement]` | Missing custom-block behavior |
| `[preview]` | Selection and placement particles |
| `[history]` | Undo/redo operation and block limits |
| `[blockdata]` | Optional actor/container capture, strict restoration, and metadata memory limit |
| `[tools]` | Custom item identifiers and interaction debounce |

### Missing custom blocks

A cloud schematic may reference a custom block that is not registered on the destination server:

```toml
[placement]
missing_block_policy = "skip"
missing_block_fallback = "minecraft:stone"
missing_block_report_limit = 20
```

Available policies:

- `skip`: leave the destination block unchanged.
- `air`: substitute air.
- `fallback`: use `missing_block_fallback`.
- `abort`: stop on the first missing block.

Exact restoration requires the same behavior packs and block identifiers on source and destination servers.

## Paste verification troubleshooting

v1.8.2 fixes false `write verification failed` errors when flowing lava or water reads back under its still-liquid name. `minecraft:flowing_lava` / `minecraft:lava` and `minecraft:flowing_water` / `minecraft:water` are equivalent only when their full state maps match. Liquid depth remains strict. The same comparison applies to unchanged-block checks, placement and retries; saved palettes remain unchanged and undo/redo retains actual world names and states. See [liquid validation](docs/validation-1.8.2.md).

v1.8.1 fixed false verification errors caused by older or partial block palettes. Endstone can resolve a saved block name to its current name (for example, `minecraft:grass` to `minecraft:grass_block`) and add default states. The plugin compares the actual world block with that resolved block data, preserving strict orientation/state checks for the resolved target. It caches that target per palette entry and uses it for unchanged-block checks and retries.

Keep `verify_paste_writes = true`. Missing writes or incorrect states are counted as failures and skipped by default. Use `placement.block_error_policy = "abort"` with `max_paste_failures = 0` to stop on the first failure. Console diagnostics and bounded JSON reports retain expected/actual state comparisons. If a paste already stopped, use `/schem undo` when partial history was saved, upgrade while the server is stopped, then retry the schematic.

An isolated Endstone 0.11.11 / BDS 1.26.51.1 test reproduced eight false failures in ten representative block cases before this fix. See [validation](docs/validation-1.8.1.md) for the final wheel checks and limits. The exact block in a truncated player report still requires its full server-console error.

## Large schematic safety

v1.8.2 combines record, changed-block, and wall-clock limits. Streaming plans visit each destination chunk once, even when a chunk's records cross planning batches.

```toml
[performance]
scan_blocks_per_tick = 2500
scan_time_budget_ms = 5
paste_blocks_per_tick = 1200
paste_changed_blocks_per_tick = 256
paste_adaptive_pacing = true
chunk_loads_per_tick = 1
paste_time_budget_ms = 10
max_blocks_per_schematic = 2000000
apply_physics = false
skip_unchanged_blocks = true
auto_load_missing_chunks = true
chunk_load_timeout_ticks = 1200
chunk_stabilize_ticks = 4
verify_paste_writes = true
max_paste_failures = 0
```

Paste work yields when any limit is reached. Limits are shared across active paste, undo, and redo jobs. `paste_changed_blocks_per_tick` counts records that attempt a world write, including failed placements; unchanged blocks use only the record/time budgets. An individual record may retry a write or restore metadata. The time limit yields between records and cannot interrupt a native call already running.

`chunk_loads_per_tick` staggers new chunk tickets across save and paste jobs, reducing bursts of generation in unexplored worlds. New settings are merged into existing configs automatically. Native palette data is reused, and unchanged blocks skip optional BlockData history capture.

Save scans share a 5 ms elapsed-time budget and rotate between builders. Optional BlockData capture uses small batches instead of one large native region call. The limits yield between operations; an individual native call cannot be interrupted.

With adaptive pacing enabled, the change budget is capped at 256 by default and backs off when ticks exceed 75 ms. The old adaptive default of 1,200 is migrated to 256 to reduce client update bursts; other custom limits and fixed limits with adaptive pacing disabled are preserved. Server tick timing alone does not measure client/network capacity.

A verified resident chunk always permits one record before yielding, so a slow residency check cannot consume every tick without progress. On legacy APIs, positively verified, plugin-held source and destination chunks reuse that confirmation for up to 10 ticks and receive a fresh check at completion. Native checks remain immediate. Unknown residency never permits reads or writes. A source chunk that loses residency has its current region discarded and rescanned; a partially written destination chunk that loses residency stops the paste and retains available undo history. `/schem status` reports save destinations, scan limits, actual paste records/sec, work timings, and wait ticks.

Newer Endstone runtimes prefer plugin chunk tickets, with shared ownership counted across jobs. Runtimes with only native chunk loading use counted holds and deferred release when available. Older API 0.11 runtimes fall back to temporary preloaded ticking areas:

```toml
[performance]
legacy_tickingarea_fallback = true
legacy_tickingarea_preload = true
legacy_tickingarea_max_active = 8
```

Bedrock permits at most ten ticking areas per world, so the default leaves two slots for administrators. Cheats must be enabled when this legacy fallback is required.

### Temporary workspace capacity

Each stored record uses 16 bytes before compression. Large operations spill to disk:

```toml
[streaming]
enabled = true
memory_spill_threshold_mb = 8
plan_batch_records = 32768
temp_directory = "streaming_work"
max_temp_workspace_mb = 16384
minimum_free_disk_mb = 1024
cleanup_orphans_on_startup = true
```

Approximate temporary-space planning:

- Save: about 32 bytes per selected block plus 64 MiB.
- Load/paste without undo: about 32 bytes per stored record plus the compressed payload.
- Load/paste with undo: about 64 bytes per stored record plus the compressed payload.

Undo is automatically disabled for an individual paste above `history.max_blocks_per_operation`. Raise that limit only when the temporary disk has room for both before and after streams.

## Troubleshooting

### Database reports unavailable

1. Run `/schem dbtest`.
2. Confirm the host, port, database, user, and namespace.
3. Verify firewall access from the Minecraft server to the database.
4. Confirm the account has the permissions from `database/create_database_example.sql`.
5. For TLS connections, verify `ssl_ca` or `NINJOS_SCHEM_DB_SSL_CA`.

### A chunk will not load

- Keep `auto_load_missing_chunks = true`.
- Increase `chunk_load_timeout_ticks` for slow storage or newly generated areas.
- On older Endstone builds, enable cheats and confirm the console can run `/tickingarea`.
- Avoid consuming all ten Bedrock ticking-area slots with unrelated systems.

### Large paste performance

- Keep `paste_time_budget_ms = 10` as the first safety setting.
- Do not raise both paste limits aggressively on a production server.
- Leave physics disabled for bulk placement unless block-update behavior is required.
- Place the streaming workspace on fast local storage with adequate free space.
- Use `/schem status` to distinguish preparation, chunk waiting, and active placement.

### A custom block is skipped

Install the same behavior pack used by the source server, or select an intentional `missing_block_policy`. The completion message and server log report unavailable identifiers.

### BlockData retention is unavailable

- Install the native BlockData plugin and its matching platform-specific CPython bridge from one release bundle.
- Match that bundle to the exact BDS and Endstone versions shown in the BlockData release.
- Fully restart instead of using `/reload`.
- Check the startup warning and `/schem status` for the rejected bridge version, missing service, or unsupported adapter capability.
- Detection retries automatically when saves and pastes are idle. A service that remains missing requires checking the native `blockdata_api` startup log; retries cannot repair a missing or incompatible binary.
- Keep `strict_restore = true` to count incomplete container or actor restoration as a failed record. Set `placement.block_error_policy = "abort"` when it must also stop the operation.

## Upgrading

See [INSTALL.md](INSTALL.md) for the clean wheel-upgrade procedure and capacity guidance. Keep the existing plugin data directory and database, but remove old wheel and cached package copies before starting the new version.

## Development

Run the test suite:

```bash
python -m pytest -q
```

Build the wheel:

```bash
python -m build --wheel
```

The suite covers categories and forms, NSCM v1/v2 compatibility, BlockData, codecs, streaming, rotations, delayed chunk loading, complete scans, shared holds, pacing, undo, and exports. `tests/test_categories_database.py` also supports real MariaDB/MySQL testing: set `SCHEM_TEST_DB_PORT` to an isolated loopback database named `schem_test` with a root account and empty password. These opt-in tests create unique tables and remove only those tables afterward. Live BDS/client timeout validation remains an on-server check.

## License

Released under the [MIT License](LICENSE).
