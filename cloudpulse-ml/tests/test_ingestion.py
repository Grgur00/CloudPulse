"""Small synthetic fixtures verify ingestion without simulating research data."""
from pathlib import Path
import pandas as pd
import pytest
from cloudpulse.ingestion.readers import read_metrics, read_injections


def config_at(raw: Path) -> dict:
    return {'paths':{'raw':raw},'analysis':{'max_raw_gap_seconds':90,'annotation_timezone':'Asia/Shanghai'}}


def test_minute_view_never_uses_future_measurements(tmp_path: Path) -> None:
    directory=tmp_path/'metric';directory.mkdir()
    path=directory/'dbservice1_0.0.0.4_docker_cpu_total_norm_pct_2021-07-01_2021-07-15.csv'
    t=pd.Timestamp('2021-07-01T00:15:00Z')
    frame=pd.DataFrame({'timestamp':[(t-pd.Timedelta(seconds=30)).value//10**6,t.value//10**6,(t+pd.Timedelta(seconds=30)).value//10**6], 'value':[.1,.2,.3]})
    frame.to_csv(path,index=False)
    before,_=read_metrics(config_at(tmp_path))
    frame.loc[2,'value']=.9;frame.to_csv(path,index=False)
    after,_=read_metrics(config_at(tmp_path))
    pd.testing.assert_frame_equal(before[before.anchor<=t],after[after.anchor<=t])
    assert before.loc[before.anchor==t,'docker_cpu_total_norm_pct'].iloc[0]==.2


def test_unexpected_schema_fails(tmp_path: Path) -> None:
    directory=tmp_path/'metric';directory.mkdir()
    (directory/'dbservice1_0.0.0.4_docker_cpu_total_norm_pct_2021-07-01_2021-07-15.csv').write_text('time,value\n0,1\n')
    with pytest.raises(ValueError,match='schema'):
        read_metrics(config_at(tmp_path))


def test_explicit_injection_start_overrides_log_write_time(tmp_path: Path) -> None:
    directory=tmp_path/'run';directory.mkdir()
    message='2021-07-01 08:10:00,000 | WARNING | [memory_anomalies] start at 2021-07-01 08:00:00.000000 and lasts 600 seconds'
    pd.DataFrame({'datetime':['2021-07-01'],'service':['dbservice1'],'message':[message]}).to_csv(directory/'run_table_2021-07.csv',index=False)
    events,unparsed=read_injections(config_at(tmp_path))
    assert events.start.iloc[0]==pd.Timestamp('2021-07-01T00:00:00Z')
    assert events.end.iloc[0]==pd.Timestamp('2021-07-01T00:10:00Z')
    assert events.recording_delay_seconds.iloc[0]==600
    assert not events.questionable_duration.iloc[0]
    assert unparsed.empty
