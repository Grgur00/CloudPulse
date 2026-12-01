"""Read real GAIA files; keep raw data immutable and uncertain labels explicit."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

FILENAME = re.compile(r'([^_]+)_([\d.]+)_(.+)_(\d{4}-\d{2}-\d{2}_\d{4}-\d{2}-\d{2})\.csv$')
INJECTION = re.compile(r'\[(memory|cpu)_anomalies\].*?start at (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:\.\d+)?) and lasts ([\d.]+) seconds', re.S)


def parse_epoch(values: pd.Series, unit: str = 'ms') -> pd.Series:
    """Parse an explicitly specified epoch unit into aware UTC timestamps."""
    if unit not in {'s', 'ms', 'us', 'ns'}:
        raise ValueError('Specify an explicit supported timestamp unit')
    return pd.to_datetime(values, unit=unit, utc=True, errors='raise')


def parse_local(value: str, timezone: str) -> pd.Timestamp:
    """Localize a source timestamp under a documented timezone assumption."""
    result = pd.Timestamp(value)
    if result.tzinfo is not None:
        return result.tz_convert('UTC')
    return result.tz_localize(timezone, ambiguous='raise', nonexistent='raise').tz_convert('UTC')


def causal_snapshot(frame: pd.DataFrame, at: pd.Timestamp, window: pd.Timedelta) -> pd.DataFrame:
    """Return only observations in the formal left-open, right-closed window."""
    return frame.loc[(frame['timestamp'] > at - window) & (frame['timestamp'] <= at)].copy()


def read_metrics(config: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Audit raw streams and create an unfilled, causal last-value minute view.

    This EDA-only view is not final preprocessing. Observations in (t-60s,t]
    appear at t; no future observation or forward/backward fill is permitted.
    """
    pieces, audits = [], []
    seen_timestamps: dict[tuple[str, str], pd.DatetimeIndex] = {}
    for path in sorted((config['paths']['raw'] / 'metric').glob('*.csv')):
        match = FILENAME.fullmatch(path.name)
        if not match:
            raise ValueError(f'Unexpected filename {path.name}')
        service, host, metric, period = match.groups()
        raw = pd.read_csv(path)
        if list(raw.columns) != ['timestamp', 'value']:
            raise ValueError(f'Unexpected schema {path.name}: {list(raw.columns)}')
        raw['timestamp'] = parse_epoch(raw['timestamp'])
        raw['value'] = pd.to_numeric(raw['value'], errors='raise')
        ordered = raw.sort_values('timestamp', kind='stable')
        dt = ordered['timestamp'].diff().dt.total_seconds()
        nonzero = dt[dt > 0]
        cadence = float(nonzero.mode().iloc[0]) if len(nonzero) else np.nan
        finite = np.isfinite(ordered['value'])
        audits.append({'file': path.name, 'service': service, 'host': host, 'metric': metric, 'period': period,
            'rows': len(raw), 'bytes': path.stat().st_size, 'timestamp_dtype': str(raw.timestamp.dtype), 'value_dtype': str(raw.value.dtype),
            'first': raw.timestamp.min(), 'last': raw.timestamp.max(), 'missing': int(raw.value.isna().sum()),
            'nonfinite': int((~finite).sum()), 'duplicate_timestamps': int(raw.timestamp.duplicated().sum()),
            'duplicate_rows': int(raw.duplicated().sum()), 'unsorted_steps': int((raw.timestamp.diff().dt.total_seconds() < 0).sum()),
            'cadence_mode_seconds': cadence, 'median_interval_seconds': float(nonzero.median()),
            'irregular_intervals': int(((dt > 0) & (dt != cadence)).sum()),
            'gaps_gt_90s': int((dt > config['analysis']['max_raw_gap_seconds']).sum()),
            'max_gap_seconds': float(nonzero.max()), 'negative_values': int((raw.value < 0).sum()),
            'fraction_above_one': int((raw.value > 1).sum()) if metric.endswith('_pct') else 0,
            'decreasing_steps': int((ordered.value.diff() < 0).sum())})
        key = (service, metric)
        current = pd.DatetimeIndex(raw.timestamp.unique())
        previous = seen_timestamps.get(key, pd.DatetimeIndex([], tz='UTC'))
        audits[-1]['cross_file_duplicate_timestamp_keys'] = int(current.isin(previous).sum())
        conflicts = raw.groupby('timestamp').value.nunique(dropna=False)
        audits[-1]['conflicting_timestamp_values'] = int((conflicts > 1).sum())
        seen_timestamps[key] = previous.union(current)
        # Stable last resolves duplicate timestamps only in the analytical view.
        ordered = ordered.drop_duplicates('timestamp', keep='last')
        ordered['anchor'] = ordered.timestamp.dt.ceil('min')
        sampled = ordered.groupby('anchor', sort=True).last().reset_index()
        sampled['service'], sampled['metric'] = service, metric
        pieces.append(sampled[['anchor', 'timestamp', 'value', 'service', 'metric']])
    if not pieces:
        raise FileNotFoundError('No telemetry. Run make download first.')
    long = pd.concat(pieces, ignore_index=True).sort_values('timestamp', kind='stable')
    # Period files can share endpoints; preserve counts above, collapse only here.
    long = long.drop_duplicates(['anchor', 'service', 'metric'], keep='last')
    wide = long.pivot(index=['service', 'anchor'], columns='metric', values='value').reset_index()
    wide.columns.name = None
    return wide, pd.DataFrame(audits)


def read_injections(config: dict[str, Any], timezone: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Parse July run messages; no injection is promoted to a service incident."""
    timezone = timezone or config['analysis']['annotation_timezone']
    path = config['paths']['raw'] / 'run/run_table_2021-07.csv'
    raw = pd.read_csv(path)
    events, unparsed = [], []
    for index, row in raw.iterrows():
        message = str(row['message'])
        match = INJECTION.search(message)
        if not match:
            if '_anomalies]' in message:
                unparsed.append({'source_row': index, 'service': row.service, 'message': message})
            continue
        kind, start, duration = match.groups()
        seconds = float(duration)
        onset = parse_local(start, timezone)
        logged = parse_local(message.split(' | ')[0].replace(',', '.'), timezone)
        events.append({'event_id': f'july-row-{index}', 'service': row.service, 'kind': kind,
            'start': onset, 'end': onset + pd.Timedelta(seconds=seconds), 'duration_seconds': seconds,
            'recorded_at': logged, 'recording_delay_seconds': (logged - onset).total_seconds(),
            'questionable_duration': seconds <= 0 or seconds > 3600,
            'annotation_timezone_assumption': timezone})
    events = pd.DataFrame(events).sort_values(['start', 'service']).reset_index(drop=True)
    events['duplicate_annotation'] = events.duplicated(['service', 'start', 'kind', 'duration_seconds'])
    events['same_service_overlap'] = False
    events['episode_group'] = ''
    # Connected overlapping intervals across services are candidate shared episodes.
    frontier = None
    group = -1
    for index, row in events.iterrows():
        if frontier is None or row.start > frontier:
            group += 1
            frontier = row.end
        else:
            frontier = max(frontier, row.end)
        events.loc[index, 'episode_group'] = f'episode-{group:04d}'
    for _, subset in events.groupby('service'):
        previous_end = None
        for index, row in subset.iterrows():
            if previous_end is not None and row.start < previous_end:
                events.loc[index, 'same_service_overlap'] = True
            previous_end = row.end if previous_end is None else max(previous_end, row.end)
    return events, pd.DataFrame(unparsed)
