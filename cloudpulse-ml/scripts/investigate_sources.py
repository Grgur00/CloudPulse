"""Inventory all four pinned AIOpsArena archives using public HTTP ranges."""
from __future__ import annotations
import io
import json
import struct
import tempfile
import zipfile
import zlib
from pathlib import Path
from cloudpulse.ingestion.download import fetch
from cloudpulse.utils.config import load_config


def investigate() -> None:
    """Record actual annotation counts without acquiring trace/log payloads."""
    config = load_config('configs/dataset.yaml')
    commit = config['source']['arena_commit']
    cases = []
    for kind in ['single', 'complex']:
        for case in [1, 2]:
            path = f'{kind}/case{case}/Case-{case}.zip'
            pointer = fetch(f'https://raw.githubusercontent.com/AIOpsArena/dataset/{commit}/{path}').decode()
            size = int(pointer.split('size ')[1].strip())
            url = f'https://media.githubusercontent.com/media/AIOpsArena/dataset/{commit}/{path}'
            tail = fetch(url, size - 65536, size - 1)
            with tempfile.TemporaryFile() as sparse:
                sparse.seek(size - len(tail)); sparse.write(tail)
                sparse.seek(0)
                with zipfile.ZipFile(sparse) as archive:
                    names = archive.namelist()
                    real = [x for x in archive.infolist() if '__MACOSX/' not in x.filename and not Path(x.filename).name.startswith('._')]
                    selected = [x for x in real if x.filename.endswith('groundtruth.json')]
                    selected += [x for x in real if x.filename.endswith('kpi_container_memory_usage_bytes.csv')]
                    annotations = []
                    coverage = []
                    for item in selected:
                        head = fetch(url, item.header_offset, item.header_offset + 29)
                        header = struct.unpack('<4s5H3I2H', head)
                        start = item.header_offset + 30 + header[-2] + header[-1]
                        content = fetch(url, start, start + item.compress_size - 1)
                        content = zlib.decompress(content, -15) if item.compress_type == 8 else content
                        assert len(content) == item.file_size and zlib.crc32(content) == item.CRC
                        if item.filename.endswith('.json'):
                            evidence = config['paths']['raw'] / 'source' / f'arena_{kind}_case{case}_groundtruth.json'
                            evidence.write_bytes(content)
                            try:
                                annotations.append(json.loads(content.decode('utf-8-sig')))
                            except (ValueError, UnicodeDecodeError):
                                annotations.append({'parse_error': 'Invalid JSON in original annotation', 'raw_preview': content[:1000].decode('utf-8',errors='replace')})
                        else:
                            import csv
                            rows = list(csv.DictReader(io.StringIO(content.decode())))
                            times = [int(x['timestamp']) for x in rows]
                            coverage.append({'metric': 'container_memory_usage_bytes', 'rows': len(rows), 'first_epoch': min(times), 'last_epoch': max(times), 'containers': len({x['cmdb_id'] for x in rows})})
                    cases.append({'path': path, 'lfs_pointer': pointer, 'archive_bytes': size, 'member_count': len(names), 'annotations': annotations, 'sampled_metric_coverage': coverage})
    (config['root'] / 'reports/arena_inventory.json').write_text(json.dumps({'commit': commit, 'cases': cases}, indent=2))


if __name__ == '__main__':
    investigate()
