"""Mixed-block pastes must reach valid blocks after failures, with honest accounting."""
import copy
import json
from dataclasses import replace
from types import SimpleNamespace

import pytest

from endstone_ninjos_schematics.codec import append_record
from endstone_ninjos_schematics.identifiers import block_candidates, bundled_catalog, normalize_identifier
from test_missing_blocks import Data, Dimension, Server, _job, _plugin


def job_with_types(*identifiers):
    job = _job(len(identifiers))
    records = bytearray()
    for index in range(len(identifiers)):
        append_record(records, index, 0, 0, index)
    job.plan = replace(job.plan, palette=[{"type": identifier, "states": {}} for identifier in identifiers], records=bytes(records))
    return job


def test_namespace_and_known_alias_keep_states_and_cache_without_editing_save():
    plugin = _plugin("skip")
    plugin._block_error_policy = "skip"

    class AliasServer(Server):
        def create_block_data(self, identifier, states=None):
            self.calls.append((identifier, states))
            if identifier == "minecraft:grass":
                raise ValueError("old name no longer registered")
            return Data(identifier, states)

    plugin.server = AliasServer()
    job = job_with_types(" grass ", "medieval:wall")
    job.plan.palette[0]["states"] = {"snowy": True}
    original = copy.deepcopy(job.plan.palette)
    dimension = Dimension()
    assert plugin._paste_batch(job, dimension, 2) == 2
    assert dimension.get_block_at(0, 64, 0).data.type.id == "minecraft:grass_block"
    assert dimension.get_block_at(0, 64, 0).data.block_states == {"snowy": True}
    assert ("minecraft:grass_block", {"snowy": True}) in plugin.server.calls
    assert job.plan.palette == original
    assert job.missing_blocks == 0


@pytest.mark.parametrize("failure", ["read", "write", "ignored", "wrong_state", "metadata", "metadata_restore"])
def test_failed_record_continues_to_later_valid_blocks_across_ticks(failure):
    plugin = _plugin("skip")
    plugin._block_error_policy = "skip"
    plugin._history_max_blocks_per_operation = 100
    job = job_with_types("minecraft:stone", "minecraft:dirt")
    job.capture_history = True
    dimension = Dimension()
    bad = dimension.get_block_at(0, 64, 0)
    if failure == "read":
        get_block = dimension.get_block_at
        def fail_read(x, y, z):
            if x == 0:
                raise RuntimeError("target read failed")
            return get_block(x, y, z)
        dimension.get_block_at = fail_read
    elif failure == "write":
        def fail_write(*_args, **_kwargs):
            raise RuntimeError("write rejected")
        bad.set_data = bad.set_type = fail_write
    elif failure == "ignored":
        bad.set_data = lambda *_args, **_kwargs: None
    elif failure == "wrong_state":
        bad.set_data = lambda *_args, **_kwargs: setattr(bad, "data", Data("minecraft:stone", {"bad": 1}))
    else:
        job.plan.block_entities[(0, 0, 0)] = {"retained": True}
        plugin._blockdata_strict_restore = True
        plugin._blockdata_error = "missing bridge"
        if failure == "metadata_restore":
            def fail_restore(*_args):
                raise RuntimeError("native metadata restore rejected")
            plugin._blockdata = SimpleNamespace(capture=lambda *_args: None, restore=fail_restore)
    assert plugin._paste_batch(job, dimension, 1) == 1
    assert job.failed == 1
    assert plugin._paste_batch(job, dimension, 1) == 1
    assert job.placed == 1
    assert job.cursor == 2
    assert plugin._paste_integrity_error(job) is None
    assert dimension.get_block_at(1, 64, 0).data.type.id == "minecraft:dirt"
    assert job.failure_samples[0]["identifier"] == "minecraft:stone"
    assert job.failure_samples[0]["position"] == [0, 64, 0]


def test_mutation_before_setter_throws_still_has_undo_and_continues():
    plugin = _plugin("skip")
    plugin._block_error_policy = "skip"
    plugin._history_max_blocks_per_operation = 100
    job = job_with_types("minecraft:stone", "minecraft:dirt")
    job.capture_history = True
    dimension = Dimension()
    bad = dimension.get_block_at(0, 64, 0)
    def mutate_then_throw(data, **_kwargs):
        bad.data = data
        raise RuntimeError("set_data raised after write")
    def fail_type(*_args, **_kwargs):
        raise RuntimeError("set_type failed")
    bad.set_data = mutate_then_throw
    bad.set_type = fail_type
    plugin._paste_batch(job, dimension, 2)
    assert job.failed == 1 and job.placed == 1
    assert job.captured_blocks == 2
    assert job.before_palette == [{"type": "minecraft:air", "states": {}}]
    assert job.after_palette[0]["type"] == "minecraft:stone"
    assert plugin._paste_integrity_error(job) is None


def test_missing_custom_and_malformed_names_do_not_block_valid_records():
    plugin = _plugin("skip")
    plugin._block_error_policy = "skip"
    job = job_with_types("medieval:absent", "minecraft:bad name", "stone")
    dimension = Dimension()
    plugin._paste_batch(job, dimension, 3)
    assert (job.missing_blocks, job.skipped, job.failed, job.placed) == (1, 1, 1, 1)
    assert plugin._paste_integrity_error(job) is None
    assert all(call[0] != "minecraft:absent" for call in plugin.server.calls)


def test_explicit_missing_abort_overrides_continue_policy():
    plugin = _plugin("abort")
    plugin._block_error_policy = "skip"
    with pytest.raises(RuntimeError, match="unavailable in the target server registry"):
        plugin._paste_batch(job_with_types("medieval:absent", "minecraft:stone"), Dimension(), 2)


def test_default_policy_continues_without_requiring_new_configuration():
    plugin = _plugin("skip")
    del plugin._block_error_policy
    job = job_with_types("minecraft:bad name", "stone")
    plugin._paste_batch(job, Dimension(), 2)
    assert job.cursor == 2 and job.failed == 1 and job.placed == 1


def test_diagnostics_are_bounded_and_saved(tmp_path):
    plugin = _plugin("skip")
    plugin._block_error_policy = "skip"
    plugin.data_folder = tmp_path
    warnings = []
    plugin.logger = SimpleNamespace(warning=warnings.append)
    job = job_with_types(*(["minecraft:bad name"] * 40))
    plugin._paste_batch(job, Dimension(), 40)
    assert job.failed == 40 and len(job.failure_samples) == 20
    assert plugin._paste_integrity_error(job) is None
    plugin._report_paste_result(job)
    reports = list((tmp_path / "paste_reports").glob("*.json"))
    report = json.loads(reports[0].read_text())
    assert report["failed"] == 40 and len(report["failure_samples"]) == 20


def test_packaged_catalog_has_complete_nonempty_registries_and_real_provenance():
    catalog = bundled_catalog()
    assert catalog["source"]["archive_sha256"] == "f6ab4f35d22a74bfe2cb578fe071d58a99ff37bda49baff455319dfd6a9cc82c"
    for category in ("blocks", "items", "tools_and_weapons", "potions", "potion_effects",
                     "potion_delivery_types", "effects", "enchantments", "entities", "biomes", "block_states"):
        assert catalog["registries"][category]
        assert len(catalog["registries"][category]) == catalog["counts"][category]
    assert any(row["identifier"] == "minecraft:diamond_pickaxe" for row in catalog["registries"]["tools_and_weapons"])
    assert "minecraft:potion" not in {row["identifier"] for row in catalog["registries"]["blocks"]}
    assert catalog["definition_identifiers_by_file"]
    assert normalize_identifier(" stone ") == "minecraft:stone"
    assert block_candidates("custom:grass") == ("custom:grass",)


def test_state_error_does_not_discard_valid_alias_states():
    plugin = _plugin("skip")
    class AliasStatesServer:
        def create_block_data(self, identifier, states=None):
            if identifier == "minecraft:grass" and states:
                raise ValueError("legacy type cannot accept these states")
            return Data(identifier, states)
    plugin.server = AliasStatesServer()
    job = job_with_types("minecraft:grass")
    job.plan.palette[0]["states"] = {"snowy": True}
    dimension = Dimension()
    plugin._paste_batch(job, dimension, 1)
    assert job.state_fallbacks == 0
    assert dimension.get_block_at(0, 64, 0).data.block_states == {"snowy": True}


def test_live_catalog_reads_pybind_static_properties():
    from endstone_ninjos_schematics.identifiers import collect_live_catalog
    from endstone.block import BlockType
    from endstone.inventory import ItemType
    from endstone.enchantments import Enchantment
    server = SimpleNamespace(
        minecraft_version="test", version="test",
        get_registry=lambda kind: {
            BlockType: [SimpleNamespace(id="custom:block", create_block_data=lambda: Data("custom:block"))],
            ItemType: [SimpleNamespace(id="custom:tool")],
            Enchantment: [SimpleNamespace(id="minecraft:lunge")],
        }[kind],
    )
    result = collect_live_catalog(server)
    assert not result["errors"]
    assert result["registries"]["blocks"][0]["identifier"] == "custom:block"
    assert "minecraft:speed" in result["registries"]["effects"]
    assert "minecraft:potion_type:water" in result["registries"]["potions"]
