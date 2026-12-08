"""Download latest stable vanilla BDS and extract a versioned identifier catalog.

Runs a temporary Script API behavior pack in a NEW disposable server directory.
No production server, plugin installation, or world is touched. Requires Windows.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import time
import urllib.request
import uuid
import zipfile

LINKS = 'https://net-secondary.web.minecraft-services.net/api/v1.0/download/links'
MARKER = 'NINJOS_CATALOG:'


def run_server(server: Path, lines: list[str], done: threading.Event, timeout: int) -> int:
    process = subprocess.Popen(
        [str(server / 'bedrock_server.exe')], cwd=server, stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        encoding='utf-8', errors='replace', creationflags=subprocess.CREATE_NO_WINDOW,
    )

    def reader():
        for line in process.stdout:
            lines.append(line)
            if MARKER in line and '"category":"completion"' in line:
                done.set()

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + timeout
        while process.poll() is None and time.monotonic() < deadline and not done.wait(0.25):
            pass
    finally:
        if process.poll() is None:
            process.stdin.write('stop\n')
            process.stdin.flush()
            try:
                process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        thread.join(timeout=5)
    return process.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True, help='New scratch directory')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--archive', type=Path, help='Use a previously downloaded official server ZIP')
    parser.add_argument('--archive-url', help='Original download URL for --archive provenance')
    parser.add_argument('--api-version', default='2.10.0')
    args = parser.parse_args()
    work = args.work.resolve()
    if work.exists():
        parser.error('Use a NEW work directory to preserve previous evidence')
    if os.name != 'nt':
        parser.error('This extraction runner currently supports Windows BDS')
    if args.archive and not args.archive_url:
        parser.error('--archive requires its original --archive-url')
    work.mkdir(parents=True)
    with urllib.request.urlopen(LINKS, timeout=30) as response:
        links = json.load(response)['result']['links']
    latest_url = next(row['downloadUrl'] for row in links if row['downloadType'] == 'serverBedrockWindows')
    url = args.archive_url if args.archive else latest_url
    archive = args.archive.resolve() if args.archive else work / 'server.zip'
    if not args.archive:
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=60) as source, archive.open('wb') as target:
            while chunk := source.read(1024 * 1024):
                target.write(chunk)
    server = work / 'server'
    server.mkdir()
    # Extended-length Windows path avoids MAX_PATH failures in vanilla structures.
    extraction_root = Path('\\\\?\\' + str(server))
    with zipfile.ZipFile(archive) as package:
        for info in package.infolist():
            if not (server / info.filename).resolve().is_relative_to(server):
                raise ValueError(f'Unsafe ZIP path: {info.filename}')
        package.extractall(extraction_root)
        # Keep source-defined content separate from runtime registries. Retain
        # exact file paths for identifiers in recipes, particles, sounds, etc.
        definitions: dict[str, list[str]] = {}
        for name in package.namelist():
            if name.endswith('.json'):
                content = package.read(name).decode('utf-8-sig', errors='replace')
                identifiers = sorted(set(re.findall(r'"([a-z0-9_.-]+:[a-z0-9_./-]+)"', content)))
                if identifiers:
                    definitions[name] = identifiers
    pack_id = str(uuid.uuid4())
    pack = server / 'behavior_packs' / 'ninjos_catalog_probe'
    (pack / 'scripts').mkdir(parents=True)
    (pack / 'manifest.json').write_text(json.dumps({
        'format_version': 2,
        'header': {'name': 'Isolated identifier extractor', 'description': 'Temporary registry export',
                   'uuid': pack_id, 'version': [1, 0, 0], 'min_engine_version': [1, 26, 0]},
        'modules': [{'type': 'script', 'language': 'javascript', 'entry': 'scripts/main.js',
                     'uuid': str(uuid.uuid4()), 'version': [1, 0, 0]}],
        'dependencies': [{'module_name': '@minecraft/server', 'version': args.api_version}],
    }), encoding='utf-8')
    (pack / 'scripts/main.js').write_text(Path(__file__).with_name('catalog_probe.js').read_text(encoding='utf-8'), encoding='utf-8')
    world = server / 'worlds' / 'catalog'
    world.mkdir(parents=True)
    (world / 'world_behavior_packs.json').write_text(json.dumps([{'pack_id': pack_id, 'version': [1, 0, 0]}]))
    (server / 'server.properties').write_text(
        'server-name=Isolated identifier extractor\nserver-port=39431\nserver-portv6=39432\n'
        'online-mode=true\nallow-list=true\nallow-cheats=true\nlevel-name=catalog\nlevel-type=FLAT\n'
        'view-distance=4\ntick-distance=4\nenable-lan-visibility=false\nemit-server-telemetry=false\n'
        'content-log-console-output-enabled=true\n', encoding='utf-8',
    )
    lines: list[str] = []
    done = threading.Event()
    code = run_server(server, lines, done, timeout=150)
    (work / 'server.log').write_text(''.join(lines), encoding='utf-8')
    registries: dict[str, list[dict]] = {}
    completion = None
    for line in lines:
        if MARKER not in line:
            continue
        row = json.loads(line.split(MARKER, 1)[1].strip())
        if row['category'] == 'completion':
            completion = row['entry']
        else:
            registries.setdefault(row['category'], []).append(row['entry'])
    if code or completion is None or completion['errors']:
        raise RuntimeError(f'Catalog extraction incomplete: exit={code}, completion={completion}; see {work / "server.log"}')
    for category, rows in registries.items():
        rows.sort(key=lambda row: json.dumps(row, sort_keys=True))
    registries['tools_and_weapons'] = [
        row for row in registries['items']
        if any(tag in row['tags'] for tag in (
            'minecraft:is_tool', 'minecraft:is_shears', 'minecraft:is_sword',
            'minecraft:is_trident', 'minecraft:is_mace', 'minecraft:is_spear',
        )) or row['identifier'] in (
            'minecraft:bow', 'minecraft:crossbow', 'minecraft:shield',
            'minecraft:fishing_rod', 'minecraft:flint_and_steel', 'minecraft:brush',
        )
    ]
    # Explicit compatibility mappings, separate from names read from the server.
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
    from endstone_ninjos_schematics.identifiers import _RENAMES
    with archive.open('rb') as source:
        archive_hash = hashlib.file_digest(source, 'sha256').hexdigest()
    catalog = {
        'schema_version': 1,
        'source': {'download_service': LINKS, 'download_url': url, 'archive_sha256': archive_hash,
                   'script_api': args.api_version,
                   'server_version_lines': [line.strip() for line in lines if 'Version:' in line]},
        'scope': 'Every entry exposed by the listed vanilla runtime registries plus namespaced tokens in shipped JSON definitions. Internal registries not exposed by Script API and external add-ons are not included.',
        'registries': registries, 'counts': {key: len(value) for key, value in registries.items()},
        'definition_identifiers_by_file': definitions,
        'block_aliases': {'minecraft:' + old: 'minecraft:' + new for old, new in _RENAMES},
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(catalog['counts'], indent=2), flush=True)
    print(f'Catalog: {args.output.resolve()}', flush=True)


if __name__ == '__main__':
    main()
