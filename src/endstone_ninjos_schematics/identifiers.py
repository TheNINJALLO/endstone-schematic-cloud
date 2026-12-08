"""Identifier handling and versioned catalogs. The destination registry is authoritative."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Any

_IDENTIFIER = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
# Only known vanilla renames. Never strip a custom namespace or guess a material.
_RENAMES = (
    ("grass", "grass_block"), ("grass_path", "dirt_path"),
    ("wooden_door", "oak_door"), ("trapdoor", "oak_trapdoor"),
    ("wooden_button", "oak_button"), ("wooden_pressure_plate", "oak_pressure_plate"),
    ("fence", "oak_fence"), ("reeds", "sugar_cane"),
    ("waterlily", "lily_pad"), ("web", "cobweb"),
    ("noteblock", "note_block"), ("lit_pumpkin", "jack_o_lantern"),
)


def normalize_identifier(value: str) -> str:
    value = str(value).strip()
    if ":" not in value:
        value = "minecraft:" + value
    if not _IDENTIFIER.fullmatch(value):
        raise ValueError(f"invalid namespaced identifier: {value!r}")
    return value


def block_candidates(value: str) -> tuple[str, ...]:
    """Try the saved name first, then a small set of explicit vanilla renames."""
    identifier = normalize_identifier(value)
    candidates = [identifier]
    aliases = bundled_catalog().get("block_aliases", {
        "minecraft:" + old: "minecraft:" + new for old, new in _RENAMES
    })
    for a, b in aliases.items():
        if identifier == a:
            candidates.append(b)
        elif identifier == b:
            candidates.append(a)
    return tuple(candidates)


@lru_cache(maxsize=1)
def bundled_catalog() -> dict[str, Any]:
    return json.loads(files(__package__).joinpath("data/identifiers.json").read_text(encoding="utf-8"))


def iter_live_catalog(server: Any):
    """Read every entry exposed by Endstone, including installed custom content.

    Potion/effect constants are API identifiers, not placeable block types. Keep
    their source separate from registries which were successfully enumerated.
    """
    from endstone.block import BlockType
    from endstone.inventory import ItemType
    from endstone.enchantments import Enchantment
    from endstone.effect import EffectType
    from endstone.potion import PotionType

    result: dict[str, Any] = {
        "minecraft_version": str(server.minecraft_version),
        "endstone_version": str(server.version),
        "registries": {}, "errors": {},
    }
    for category, kind in (("blocks", BlockType), ("items", ItemType), ("enchantments", Enchantment)):
        try:
            entries = []
            for entry in server.get_registry(kind):
                record: dict[str, Any] = {"identifier": str(entry.id)}
                if category == "blocks":
                    try:
                        record["default_states"] = dict(entry.create_block_data().block_states)
                    except Exception as exc:
                        result["errors"][f"blocks/{entry.id}"] = str(exc)
                entries.append(record)
                yield
            result["registries"][category] = sorted(entries, key=lambda row: row["identifier"])
        except Exception as exc:
            result["errors"][category] = str(exc)
    for category, kind in (("effects", EffectType), ("potions", PotionType)):
        result["registries"][category] = sorted({
            getattr(kind, key) for key in dir(kind)
            if key.isupper() and isinstance(getattr(kind, key), str)
        })
    result["constant_sources"] = {"effects": "endstone.effect.EffectType", "potions": "endstone.potion.PotionType"}
    return result


def collect_live_catalog(server: Any) -> dict[str, Any]:
    """Synchronous wrapper for offline diagnostics and isolated test servers."""
    iterator = iter_live_catalog(server)
    while True:
        try:
            next(iterator)
        except StopIteration as completed:
            return completed.value


def write_json_atomic(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)
