"""Provisional service-injection proxy labels, with explicit censoring reasons."""
from __future__ import annotations
from typing import Any
import numpy as np
import pandas as pd


def partition_mask(anchors: pd.DatetimeIndex, start: pd.Timestamp, end: pd.Timestamp,
                   window: pd.Timedelta, horizon: pd.Timedelta) -> np.ndarray:
    """Keep the complete support (t-W,t+H] inside a half-open partition."""
    return np.asarray((anchors - window >= start) & (anchors + horizon < end))


def labels_for_service(anchors: pd.DatetimeIndex, complete: np.ndarray, events: pd.DataFrame,
                       coverage_start: pd.Timestamp, coverage_end: pd.Timestamp,
                       window_minutes: int = 15, horizon_minutes: int = 5,
                       recovery_minutes: int = 10, cadence_seconds: int = 60) -> pd.DataFrame:
    """Apply y=1 iff an annotated onset lies in (t,t+H]; NA means censored.

    `complete` is a causal per-anchor all-selected-metrics coverage indicator.
    Annotation coverage is an explicit assumption about recorded injections, not
    evidence of complete service-incident surveillance. Endpoints of active
    intervals are [start,end); recovery is [end,end+R). Histories intersecting
    previous activity or recovery are excluded conservatively. Any questionable
    annotation intersecting the support causes exclusion.
    """
    if len(anchors) != len(complete) or not anchors.is_monotonic_increasing or anchors.has_duplicates:
        raise ValueError('Provide aligned, sorted unique anchors')
    step = pd.Timedelta(seconds=cadence_seconds)
    if len(anchors) > 1 and not (anchors[1:] - anchors[:-1] == step).all():
        raise ValueError('Provide a regular anchor grid; gaps belong in complete')
    if window_minutes * 60 % cadence_seconds:
        raise ValueError('Window must be a multiple of cadence')
    history_n = window_minutes * 60 // cadence_seconds
    complete_history = pd.Series(complete).rolling(history_n, min_periods=history_n).sum().to_numpy() == history_n
    window, horizon = pd.Timedelta(minutes=window_minutes), pd.Timedelta(minutes=horizon_minutes)
    reason = np.full(len(anchors), 'eligible', dtype=object)
    reason[~complete_history] = 'incomplete_observation_history'
    reason[anchors - window < coverage_start] = 'insufficient_history'
    reason[anchors + horizon > coverage_end] = 'incomplete_future_label_coverage'
    positive = np.zeros(len(anchors), dtype=bool)
    next_event = np.full(len(anchors), '', dtype=object)
    for row in events.itertuples():
        active = (anchors >= row.start) & (anchors < row.end)
        recovery_end = row.end + pd.Timedelta(minutes=recovery_minutes)
        after = (anchors >= row.end) & (anchors < recovery_end)
        history_intersection = (anchors > row.start) & (anchors - window < recovery_end)
        reason[history_intersection] = 'history_contains_activity_or_recovery'
        reason[after] = 'recovery'
        reason[active] = 'active_injection'
        soon = (anchors < row.start) & (anchors + horizon >= row.start)
        if row.questionable_duration or row.duplicate_annotation:
            reason[(anchors + horizon >= row.start) & (anchors - window < recovery_end)] = 'ambiguous_annotation'
        else:
            positive |= soon
            next_event[soon] = row.event_id
    result = pd.DataFrame({'anchor': anchors, 'reason': reason, 'event_id': next_event})
    result['label'] = pd.array(positive.astype(int), dtype='Int64')
    result.loc[result.reason != 'eligible', 'label'] = pd.NA
    return result


def create_labels(wide: pd.DataFrame, events: pd.DataFrame, config: dict[str, Any], horizon: int,
                  timezone: str | None = None) -> pd.DataFrame:
    """Label development data only, purging the held-out test boundary."""
    options = config['analysis']
    start = pd.Timestamp(options['coverage_start'])
    test_start = pd.Timestamp(options['test_start'])
    end = min(pd.Timestamp(options['coverage_end']), test_start)
    # Exclude an anchor exactly at test start; strict support purging below.
    grid = pd.date_range(start.ceil('min'), end, freq='min', inclusive='left')
    outputs = []
    for service in config['cohort']['services']:
        frame = wide[wide.service == service].set_index('anchor').reindex(grid)
        complete = frame[config['cohort']['metrics']].notna().all(axis=1).to_numpy()
        subset = events[events.service == service]
        result = labels_for_service(grid, complete, subset, start, end,
            window_minutes=options['window_minutes'], horizon_minutes=horizon,
            recovery_minutes=options['recovery_minutes'])
        retained = partition_mask(grid, start, end, pd.Timedelta(minutes=options['window_minutes']), pd.Timedelta(minutes=horizon))
        result.loc[~retained, 'label'] = pd.NA
        result.loc[~retained, 'reason'] = 'partition_boundary'
        result['service'] = service
        result['horizon_minutes'] = horizon
        outputs.append(result)
    return pd.concat(outputs, ignore_index=True)
