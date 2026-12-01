"""Deterministic fixtures test temporal semantics, never research outcomes."""
import numpy as np
import pandas as pd
import pytest
from cloudpulse.ingestion.readers import parse_epoch, parse_local, causal_snapshot
from cloudpulse.analysis.labels import labels_for_service, partition_mask

BASE = pd.Timestamp('2021-07-01T00:00:00Z')


def at(minute: float) -> pd.Timestamp:
    return BASE + pd.Timedelta(minutes=minute)


def events(start: float = 30, end: float = 40, **kwargs: bool) -> pd.DataFrame:
    return pd.DataFrame([{'start':at(start),'end':at(end),'event_id':'fixture',
        'questionable_duration':False,'duplicate_annotation':False,**kwargs}])


def label(frame: pd.DataFrame | None = None, complete: np.ndarray | None = None,
          horizon: int = 5, coverage_end: float = 80) -> pd.DataFrame:
    grid = pd.date_range(at(0),at(80),freq='min')
    return labels_for_service(grid,np.ones(len(grid),bool) if complete is None else complete,
        events() if frame is None else frame,at(0),at(coverage_end),horizon_minutes=horizon)


def test_epoch_units_and_utc() -> None:
    a=parse_epoch(pd.Series([1625097600000]),'ms')
    b=parse_epoch(pd.Series([1625097600]),'s')
    assert a.iloc[0]==b.iloc[0]==BASE
    with pytest.raises(ValueError):parse_epoch(pd.Series([1]),'auto')


def test_naive_timezone_is_explicit() -> None:
    assert parse_local('2021-07-01 08:00:00','Asia/Shanghai')==BASE
    assert parse_local('2021-07-01T00:00:00+00:00','Asia/Shanghai')==BASE


def test_future_access_and_left_open_history() -> None:
    f=pd.DataFrame({'timestamp':[at(0),at(1),at(15),at(16)],'value':[100,1,2,999]})
    past=causal_snapshot(f,at(15),pd.Timedelta(minutes=15))
    assert past.value.tolist()==[1,2]
    changed=f.copy();changed.loc[3,'value']=-999
    pd.testing.assert_frame_equal(past,causal_snapshot(changed,at(15),pd.Timedelta(minutes=15)))


@pytest.mark.parametrize('horizon',[1,3,5,10])
def test_prediction_horizon_right_endpoint(horizon: int) -> None:
    out=label(horizon=horizon)
    assert out.loc[30-horizon,'label']==1
    assert out.loc[29-horizon,'label']==0
    assert pd.isna(out.loc[30,'label'])


def test_active_end_and_recovery_boundaries() -> None:
    out=label()
    assert out.loc[30,'reason']=='active_injection'
    assert out.loc[39,'reason']=='active_injection'
    assert out.loc[40,'reason']=='recovery'
    assert out.loc[49,'reason']=='recovery'
    assert pd.isna(out.loc[50,'label']) # history still contains prior recovery
    assert out.loc[65,'label']==0 # (50,65] no longer intersects [40,50)


def test_observation_history_boundary() -> None:
    out=label()
    assert pd.isna(out.loc[14,'label'])
    assert out.loc[15,'label']==0


def test_missing_history_not_filled_from_future() -> None:
    complete=np.ones(81,bool);complete[12]=False
    out=label(complete=complete)
    assert pd.isna(out.loc[26,'label'])
    assert out.loc[27,'label']==1


def test_missing_future_coverage() -> None:
    out=label(coverage_end=70)
    assert out.loc[65,'label']==0
    assert pd.isna(out.loc[66,'label'])


def test_overlapping_intervals_remain_excluded() -> None:
    out=label(pd.concat([events(),events(35,45)],ignore_index=True))
    assert pd.isna(out.loc[35,'label'])
    assert pd.isna(out.loc[44,'label'])
    assert out.loc[70,'label']==0


@pytest.mark.parametrize('flag',['questionable_duration','duplicate_annotation'])
def test_ambiguous_annotations_are_censored(flag: str) -> None:
    out=label(events(**{flag:True}))
    assert pd.isna(out.loc[25,'label'])
    assert out.loc[25,'reason']=='ambiguous_annotation'


def test_no_events_has_only_covered_negatives() -> None:
    out=label(events().iloc[:0])
    assert set(out.label.dropna())=={0}


def test_partition_support_does_not_cross_boundary() -> None:
    anchors=pd.date_range(at(0),at(100),freq='min')
    w,h=pd.Timedelta(minutes=15),pd.Timedelta(minutes=10)
    train=partition_mask(anchors,at(0),at(50),w,h)
    test=partition_mask(anchors,at(50),at(100),w,h)
    assert anchors[train][-1]==at(39)
    assert anchors[test][0]==at(65)
    assert (anchors[train][-1]+h)<(anchors[test][0]-w)


def test_irregular_grid_rejected() -> None:
    with pytest.raises(ValueError,match='regular'):
        labels_for_service(pd.DatetimeIndex([at(0),at(2)]),np.ones(2,bool),events(),at(0),at(80))
