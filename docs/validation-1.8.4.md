# v1.8.4 validation

Validated on Windows with Endstone **0.11.16**, matching BDS **1.26.65.1**, and Python **3.12**. The latest vanilla catalog was extracted separately on **BDS 1.26.70.3** using Script API **2.10.0**, with no Endstone injection. Both tests used disposable allow-listed worlds and stopped their servers afterward.

- Automated suite: **241 passed**, **6 skipped**. The skipped cases require an isolated MySQL/MariaDB test database, which was not configured. No database schema or persistence implementation was changed.
- Real Endstone wheel probe: **75 cases**, each checking placement, unchanged skipping, undo, and redo. Includes ordinary blocks, legacy names, an omitted namespace, partial/default states, and all 16 depths of still/flowing water/lava.
- Mixed real-server paste: two unavailable identifiers and one malformed identifier were skipped; the valid final stone block was placed. Cursor and result accounting reached all four records.
- Live Endstone catalog: **1,480 blocks**, **2,080 items**, **42 enchantments**, **37 effects**, and **47 potion API identifiers**, with no registry errors. The scheduled, tick-bounded startup export was compared with direct registry reads, and the wheel's bundled reference was loaded through package resources.
- Latest vanilla catalog: all ten runtime categories completed without extraction errors; includes **1,507 blocks**, **1,651 items**, **49 potion effects**, **3 delivery types**, **147 combinations**, and the other counts documented in `identifier-catalog.md`. The server exited cleanly.

Unit regressions cover omitted namespaces, exact-state resolution through a known rename, unchanged saved palettes, custom namespace preservation, default skip behavior on existing configurations, reads throwing, both setters throwing, writes silently ignored, wrong state readback, unavailable strict metadata, and mutation-before-exception history capture. Explicit abort modes remain covered. Diagnostics are tested for bounded samples and readable JSON output.

Run the automated suite with `PYTHONPATH=src python -m pytest tests -q`. Build with `python -m build --wheel`, then run:

```powershell
python scripts/test_live_paste.py --server C:/scratch/disposable-matching-bds/server --wheel dist/endstone_ninjos_schematics-1.8.4-py3-none-any.whl --output C:/scratch/new-paste-evidence
```

The matching server directory must be below a `scratch` directory and contain no installed plugins. Use a new output folder. The runner records the wheel hash, loaded plugin source hash, all checks, full live catalog, mixed-paste outcome, server exit code, and server log.

The committed summary in `validation/1.8.4-windows-wheel.json` identifies the final tested wheel. No production server was modified, and no release was published during validation. Linux and a live BlockData native bridge were not exercised in this run; metadata failure behavior is covered by regressions.
