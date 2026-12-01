"""Acquire pinned public files and CRC-validated members of GAIA's split ZIP.

HTTP byte ranges avoid acquiring 1.8 GB of unrelated metric streams. ZIP central
directory offsets locate compressed members across the original 51,380,224-byte
parts. Unsupported range servers cause a clear error, never a partial dataset.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import time
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from cloudpulse.utils.config import log_event


def fetch(url: str, start: int | None = None, end: int | None = None) -> bytes:
    """Download with bounded retries and strict range validation."""
    headers = {'User-Agent': 'CloudPulse-academic-EDA/0.1'}
    if start is not None:
        headers['Range'] = f'bytes={start}-{end}'
        url += f'?cloudpulse={start}-{end}'
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as response:
                if start is not None:
                    expected = f'bytes {start}-{end}/'
                    if response.status != 206 or not response.headers.get('Content-Range', '').startswith(expected):
                        raise RuntimeError(f'Server ignored requested range: {url}')
                result = response.read()
            if start is not None and len(result) != end - start + 1:
                raise RuntimeError('Truncated byte range')
            return result
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
    raise AssertionError('unreachable')


def digest(data: bytes) -> str:
    """Return a SHA256 provenance digest."""
    return hashlib.sha256(data).hexdigest()


def acquire(config: dict[str, Any]) -> dict[str, Any]:
    """Acquire a deterministic resource cohort, run logs, and source evidence."""
    raw = config['paths']['raw']
    raw.mkdir(parents=True, exist_ok=True)
    source = config['source']
    base = f"https://raw.githubusercontent.com/{source['repository']}/{source['commit']}/"
    records: list[dict[str, Any]] = []

    def file(relative: str, local: str) -> Path:
        target = raw / local
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            content = fetch(base + relative)
            temp = target.with_suffix(target.suffix + '.part')
            temp.write_bytes(content)
            temp.replace(target)
        content = target.read_bytes()
        records.append({'source': base + relative, 'path': local, 'bytes': len(content), 'sha256': digest(content)})
        return target

    central = file('MicroSS/metric/metric_split.zip', 'source/metric_split.zip')
    run = file('MicroSS/run/run.zip', 'source/run.zip')
    file('README.md', 'source/GAIA_README.md')
    file('LICENSE', 'source/GAIA_LICENSE')
    file('MicroSS/MicroSS%20system%20description.docx', 'source/MicroSS.docx')
    with zipfile.ZipFile(run) as archive:
        for name in archive.namelist():
            if name.endswith('.csv'):
                target = raw / 'run' / Path(name).name
                target.parent.mkdir(exist_ok=True)
                content = archive.read(name)
                if target.exists() and target.read_bytes() != content:
                    raise ValueError(f'Raw file modified: {target}')
                if not target.exists():
                    target.write_bytes(content)

    inventory = []
    pattern = re.compile(r'metric/([^_]+)_([\d.]+)_(.+)_(\d{4}-\d{2}-\d{2}_\d{4}-\d{2}-\d{2})\.csv$')
    with zipfile.ZipFile(central) as archive:
        members = []
        for item in archive.infolist():
            match = pattern.fullmatch(item.filename)
            if not match:
                continue
            service, host, metric, period = match.groups()
            inventory.append({'file': item.filename, 'service': service, 'host': host, 'metric': metric, 'period': period, 'bytes': item.file_size, 'compressed_bytes': item.compress_size})
            if service in config['cohort']['services'] and metric in config['cohort']['metrics'] and period in config['cohort']['periods']:
                members.append(item)
    (raw / 'source/metric_inventory.json').write_text(json.dumps(inventory, indent=2))

    def part_url(disk: int) -> str:
        suffix = 'zip' if disk == source['last_disk'] else f'z{disk + 1:02d}'
        return base + f'MicroSS/metric/metric_split.{suffix}'

    def read_at(disk: int, offset: int, length: int) -> bytes:
        chunks = []
        while length:
            if disk > source['last_disk']:
                raise ValueError('ZIP member extends beyond last part')
            size = central.stat().st_size if disk == source['last_disk'] else source['split_bytes']
            count = min(length, size - offset)
            if count <= 0:
                raise ValueError('Invalid split ZIP offset')
            if disk == source['last_disk']:
                with central.open('rb') as stream:
                    stream.seek(offset)
                    chunks.append(stream.read(count))
            else:
                chunks.append(fetch(part_url(disk), offset, offset + count - 1))
            length -= count
            disk += 1
            offset = 0
        return b''.join(chunks)

    def member(item: zipfile.ZipInfo) -> dict[str, Any]:
        target = raw / item.filename
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            # Local header is 30 bytes followed by filename, extra data, payload.
            first = read_at(item.volume, item.header_offset, 30)
            header = struct.unpack('<4s5H3I2H', first)
            if header[0] != b'PK\x03\x04' or header[3] != 8:
                raise ValueError('Unsupported local ZIP header or compression')
            skip = 30 + header[-2] + header[-1]
            disk = item.volume + (item.header_offset + skip) // source['split_bytes']
            offset = (item.header_offset + skip) % source['split_bytes']
            compressed = read_at(disk, offset, item.compress_size)
            content = zlib.decompress(compressed, -15)
            if len(content) != item.file_size or zlib.crc32(content) != item.CRC:
                raise ValueError(f'CRC/size mismatch: {item.filename}')
            temp = target.with_suffix('.part')
            temp.write_bytes(content)
            temp.replace(target)
            log_event('member_acquired', file=item.filename, bytes=len(content))
        content = target.read_bytes()
        if len(content) != item.file_size or zlib.crc32(content) != item.CRC:
            raise ValueError(f'Corrupt or modified cached raw file: {target}')
        return {'source_member': item.filename, 'disk': item.volume, 'header_offset': item.header_offset, 'crc32': f'{item.CRC:08x}', 'path': item.filename, 'bytes': len(content), 'sha256': digest(content)}

    expected = len(config['cohort']['services']) * len(config['cohort']['metrics']) * len(config['cohort']['periods'])
    if len(members) != expected:
        raise ValueError(f'Incomplete cohort: expected {expected} files; found {len(members)}')
    with ThreadPoolExecutor(max_workers=source['workers']) as pool:
        records.extend(pool.map(member, sorted(members, key=lambda x: x.filename)))
    manifest = {'dataset': config['dataset'], 'repository': source['repository'], 'commit': source['commit'], 'selection': config['cohort'], 'files': sorted(records, key=lambda x: x['path'])}
    manifest_path = config['root'] / 'reports/acquisition_manifest.json'
    if manifest_path.exists() and json.loads(manifest_path.read_text()) != manifest:
        raise ValueError('Acquired files differ from recorded manifest; investigate before replacing provenance')
    manifest_path.write_text(json.dumps(manifest, indent=2))
    log_event('acquisition_complete', selected_metric_files=len(members), bytes=sum(r['bytes'] for r in records))
    return manifest
