import tomllib
from pathlib import Path


def test_no_direct_dimension_id_access_remains():
    source_root = Path(__file__).parents[1] / "src" / "endstone_ninjos_schematics"
    combined = "\n".join(path.read_text(encoding="utf-8") for path in source_root.glob("*.py"))
    assert ".dimension.id" not in combined
    assert "block.dimension.id" not in combined


def test_build_marker_is_present():
    plugin_source = (
        Path(__file__).parents[1]
        / "src"
        / "endstone_ninjos_schematics"
        / "plugin.py"
    ).read_text(encoding="utf-8")
    version = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text("utf-8"))["project"]["version"]
    assert f'PLUGIN_VERSION = "{version}"' in plugin_source
    assert 'BUILD_ID = "identifier-resilient-paste-20261208"' in plugin_source


def test_installation_guides_match_the_released_wheel():
    root = Path(__file__).parents[1]
    version = tomllib.loads((root / "pyproject.toml").read_text("utf-8"))["project"]["version"]
    instructions = (root / "INSTALL.md").read_text("utf-8")
    assert f"endstone_ninjos_schematics-{version}-py3-none-any.whl" in instructions
    for guide in (instructions, (root / "README.md").read_text("utf-8")):
        assert f"Enabled v{version} build=" in guide
        assert "BlockData 0.6.13" in guide
    assert (root / "RELEASE_NOTES.md").read_text("utf-8").startswith(f"# Schematics v{version}\n")
