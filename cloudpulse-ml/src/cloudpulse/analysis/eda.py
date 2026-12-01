"""Deterministic descriptive analysis; target-dependent work is development-only."""
from __future__ import annotations

import json
from typing import Any
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import rankdata
from cloudpulse.analysis.labels import create_labels
from cloudpulse.ingestion.readers import read_injections, read_metrics
from cloudpulse.utils.config import log_event

METRIC_INFO = {
 'docker_cpu_total_norm_pct': ('CPU utilization', 'fraction', 'CPU time normalized by cores; Metricbeat-name interpretation'),
 'docker_memory_usage_pct': ('Memory utilization', 'fraction', 'Container memory usage proportion; Metricbeat-name interpretation'),
 'docker_memory_usage_total': ('Memory usage', 'bytes', 'Container memory usage; source reformulation undocumented'),
 'docker_network_in_bytes': ('Network input', 'source byte-valued units*', 'Nonmonotone fractional values; counter/rate transformation unverified'),
 'docker_network_out_bytes': ('Network output', 'source byte-valued units*', 'Nonmonotone fractional values; counter/rate transformation unverified'),
 'docker_network_in_errors': ('Network input errors', 'source error-valued units*', 'Resource-interface errors, not application request errors'),
}


def descriptive(frame: pd.DataFrame, metrics: list[str], groups: list[str] | None = None) -> pd.DataFrame:
    """Compute distribution summaries without assuming observations independent."""
    rows = []
    iterator = frame.groupby(groups, observed=True) if groups else [((), frame)]
    for key, subset in iterator:
        key = key if isinstance(key, tuple) else (key,)
        for metric in metrics:
            s = subset[metric].dropna()
            q = s.quantile([.25, .5, .75])
            rows.append({**dict(zip(groups or [], key)), 'metric': metric, 'n': len(s), 'mean': s.mean(),
                'median': s.median(), 'std': s.std(), 'min': s.min(), 'max': s.max(),
                'q25': q.loc[.25], 'q75': q.loc[.75], 'iqr': q.loc[.75] - q.loc[.25],
                'skewness': s.skew(), 'excess_kurtosis': s.kurt(),
                'constant': s.nunique() <= 1,
                'modal_fraction': s.value_counts(normalize=True).max() if len(s) else np.nan,
                'tukey_outliers': int(((s < q.loc[.25]-1.5*(q.loc[.75]-q.loc[.25])) | (s > q.loc[.75]+1.5*(q.loc[.75]-q.loc[.25]))).sum())})
    return pd.DataFrame(rows)


def cliffs_delta(first: np.ndarray, second: np.ndarray) -> float:
    """Rank-based descriptive effect size, not an independence-based test."""
    first, second = first[np.isfinite(first)], second[np.isfinite(second)]
    if not len(first) or not len(second):
        return float('nan')
    ranks = rankdata(np.concatenate([first, second]))
    u = ranks[:len(first)].sum() - len(first) * (len(first) + 1) / 2
    return float(2*u/(len(first)*len(second)) - 1)


def run_analysis(config: dict[str, Any]) -> dict[str, Any]:
    """Generate real tables and figures, retaining a sealed chronological test."""
    np.random.seed(config['seed'])
    paths = config['paths']
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    metrics = config['cohort']['metrics']
    options = config['analysis']
    test_start = pd.Timestamp(options['test_start'])
    validation_start = pd.Timestamp(options['validation_start'])
    # Persist the protocol before loading any telemetry or target labels.
    protocol = {'status': 'frozen before EDA by configured calendar boundaries',
        'train': [options['coverage_start'], options['validation_start']],
        'validation': [options['validation_start'], options['test_start']],
        'test': [options['test_start'], options['coverage_end']],
        'support_rule': 't-W >= partition_start and t+H < partition_end',
        'W_minutes': options['window_minutes'], 'maximum_H_minutes': max(options['horizons_minutes']),
        'target_dependent_eda': 'train + validation only; final test values and labels not analyzed',
        'group_warning': 'calendar blocks are not independent experimental runs'}
    protocol_path = config['root'] / 'reports/partition_protocol.json'
    if protocol_path.exists() and json.loads(protocol_path.read_text()) != protocol:
        raise ValueError('Partition protocol changed; create a separately versioned experiment')
    protocol_path.write_text(json.dumps(protocol, indent=2))
    wide, audit = read_metrics(config)
    events, unparsed = read_injections(config)
    audit.to_csv(paths['tables'] / 'raw_file_audit.csv', index=False)
    # Whole-cohort schema, time coverage and quality only; no test distributions.
    audit.groupby('service')[['rows','bytes','missing','duplicate_rows','gaps_gt_90s']].sum().to_csv(paths['tables'] / 'observations_by_service.csv')
    events.to_parquet(paths['interim'] / 'injection_annotations.parquet', index=False)
    unparsed.to_csv(paths['tables'] / 'unparsed_annotations.csv', index=False)
    dev = wide[wide.anchor < test_start].copy()
    dev.to_parquet(paths['interim'] / 'development_telemetry.parquet', index=False)
    de = events[(events.start < test_start) & (events.end < test_start)].copy()
    de.to_csv(paths['tables'] / 'development_injections.csv', index=False)
    stats = descriptive(dev, metrics)
    stats.to_csv(paths['tables'] / 'descriptive_statistics.csv', index=False)
    by_service = descriptive(dev, metrics, ['service'])
    by_service.to_csv(paths['tables'] / 'statistics_by_service.csv', index=False)
    dictionary = [{'feature': m, 'label': METRIC_INFO[m][0], 'unit': METRIC_INFO[m][1],
        'meaning': METRIC_INFO[m][2], 'dtype': str(dev[m].dtype), 'source': 'GAIA MicroSS metric CSV; filename identifies stream',
        'prediction_time_availability': 'after actual collection/ingestion; ingestion delay unavailable'} for m in metrics]
    pd.DataFrame(dictionary).to_csv(paths['tables'] / 'data_dictionary.csv', index=False)
    labels, imbalance, reason_tables, per_service = {}, [], [], []
    for h in options['horizons_minutes']:
        labeled = create_labels(dev, events, config, h)
        labels[h] = labeled
        eligible = labeled.dropna(subset=['label'])
        npos = int((eligible.label == 1).sum())
        represented = eligible.loc[eligible.label == 1, 'event_id'].nunique()
        imbalance.append({'horizon_minutes': h, 'positive': npos, 'negative': int((eligible.label == 0).sum()),
            'positive_fraction': npos / len(eligible) if len(eligible) else np.nan,
            'represented_injection_onsets': represented, 'total_development_onsets': len(de),
            'warning': 'onsets are not established independent incidents'})
        reason_tables.append(labeled.groupby('reason').size().rename('count').reset_index().assign(horizon_minutes=h))
        for service, group in eligible.groupby('service'):
            per_service.append({'service': service, 'horizon_minutes': h, 'positive': int((group.label==1).sum()),
                'negative': int((group.label==0).sum()), 'represented_onsets': group.loc[group.label==1,'event_id'].nunique()})
        labeled.to_parquet(paths['interim'] / f'proxy_labels_h{h}.parquet', index=False)
    balance = pd.DataFrame(imbalance)
    balance.to_csv(paths['tables'] / 'class_imbalance.csv', index=False)
    onset_eligibility = []
    represented = {h: set(l.loc[l.label==1,'event_id']) for h,l in labels.items()}
    for event in de.itertuples():
        row = {'event_id':event.event_id,'service':event.service,'start':event.start,
               'episode_group':event.episode_group,'same_service_overlap':event.same_service_overlap}
        for h in options['horizons_minutes']:
            row[f'has_eligible_preceding_anchor_h{h}'] = event.event_id in represented[h]
        onset_eligibility.append(row)
    pd.DataFrame(onset_eligibility).to_csv(paths['tables']/'onset_eligibility.csv',index=False)
    pd.concat(reason_tables).to_csv(paths['tables'] / 'label_exclusions.csv', index=False)
    pd.DataFrame(per_service).to_csv(paths['tables'] / 'class_imbalance_by_service.csv', index=False)
    five = dev.merge(labels[5][['service','anchor','label','reason','event_id']], on=['service','anchor'], how='left')
    five['period'] = np.select([five.label.eq(1).fillna(False), five.label.eq(0).fillna(False)], ['pre_injection','eligible_background'], default='excluded')
    descriptive(five, metrics, ['service','period']).to_csv(paths['tables'] / 'statistics_by_proxy_period.csv', index=False)
    # Active/recovery distributions are descriptive, never forecasting inputs.
    states = np.full(len(dev), 'unannotated_background', dtype=object)
    for event in de.itertuples():
        active = (dev.service==event.service)&(dev.anchor>=event.start)&(dev.anchor<event.end)
        recovery = (dev.service==event.service)&(dev.anchor>=event.end)&(dev.anchor<event.end+pd.Timedelta(minutes=options['recovery_minutes']))
        states[active] = f'active_{event.kind}'
        states[recovery] = 'recovery'
    state_frame = dev.assign(state=states)
    descriptive(state_frame, metrics, ['state']).to_csv(paths['tables'] / 'statistics_by_annotation_state.csv', index=False)
    numeric = dev[metrics]
    pearson, spearman = numeric.corr(), numeric.corr(method='spearman')
    pearson.to_csv(paths['tables'] / 'pearson.csv')
    spearman.to_csv(paths['tables'] / 'spearman.csv')
    daily = dev.assign(day=dev.anchor.dt.floor('D')).groupby(['service','day'])[metrics].median().reset_index()
    daily.to_csv(paths['tables'] / 'daily_medians.csv',index=False)
    trend_rows = []
    for service_name, group in daily.groupby('service'):
        elapsed = (group.day-group.day.min()).dt.total_seconds().to_numpy()/86400
        for metric in metrics:
            valid = group[metric].notna().to_numpy()
            slope = np.polyfit(elapsed[valid],group.loc[valid,metric],1)[0] if valid.sum()>1 else np.nan
            trend_rows.append({'service':service_name,'metric':metric,'daily_median_linear_slope_per_day':slope,
                'note':'descriptive calendar trend; no independent-sample inference or seasonality claim'})
    pd.DataFrame(trend_rows).to_csv(paths['tables'] / 'daily_trends.csv',index=False)
    acf_rows, lag_rows = [], []
    for service, frame in dev.groupby('service'):
        frame = frame.set_index('anchor').asfreq('min')
        cpu, mem = metrics[:2]
        for metric in metrics:
            s = frame[metric]
            if s.std() == 0:
                continue
            for lag in [1,3,5,10,15,30,60,120,1440]:
                acf_rows.append({'service': service, 'metric': metric, 'lag_minutes':lag, 'autocorrelation':s.autocorr(lag)})
        for lag in range(-15,16):
            lag_rows.append({'service':service, 'lag_minutes':lag, 'cpu_vs_shifted_memory_pearson':frame[cpu].corr(frame[mem].shift(lag))})
    acf = pd.DataFrame(acf_rows)
    acf.to_csv(paths['tables'] / 'autocorrelation.csv', index=False)
    pd.DataFrame(lag_rows).to_csv(paths['tables'] / 'lag_correlations.csv', index=False)
    # One paired summary per annotated memory onset. Controls must be eligible
    # background in the same service; dependence remains among episodes/days.
    paired, alignments = [], []
    lookup = {s:g.set_index('anchor').sort_index() for s,g in five.groupby('service')}
    for event in de[de.kind=='memory'].itertuples():
        frame = lookup[event.service]
        before = frame[(frame.index>event.start-pd.Timedelta(minutes=5))&(frame.index<=event.start)&(frame.period=='pre_injection')]
        background = frame[(frame.index>event.start-pd.Timedelta(minutes=45))&(frame.index<=event.start-pd.Timedelta(minutes=30))&(frame.period=='eligible_background')]
        if len(before)>=4 and len(background)>=12:
            for m in metrics:
                paired.append({'event_id':event.event_id,'service':event.service,'episode_group':event.episode_group,
                    'day':event.start.floor('D'), 'metric':m, 'pre_median':before[m].median(),
                    'background_median':background[m].median(), 'difference':before[m].median()-background[m].median()})
        times = event.start.floor('min')+pd.to_timedelta(np.arange(-30,41),unit='min')
        trajectory = frame.reindex(times)[metrics[1]]
        baseline_values = trajectory.iloc[:15].dropna()
        if len(baseline_values) < 12:
            continue
        baseline = baseline_values.median()
        for minute, value in zip(range(-30,41), trajectory):
            alignments.append({'event_id':event.event_id,'minute':minute,'memory_delta_percentage_points':100*(value-baseline)})
    paired_frame = pd.DataFrame(paired)
    paired_frame.to_csv(paths['tables'] / 'event_paired_summaries.csv', index=False)
    effects = []
    for metric, group in paired_frame.groupby('metric'):
        effects.append({'metric':metric,'paired_onsets':len(group),'calendar_days':group.day.nunique(),
            'median_paired_difference':group.difference.median(),
            'cliffs_delta_on_event_summaries':cliffs_delta(group.pre_median.to_numpy(),group.background_median.to_numpy()),
            'interpretation':'descriptive; episodes and calendar days remain dependent; no p-values'})
    effect_frame = pd.DataFrame(effects)
    effect_frame.to_csv(paths['tables'] / 'effect_sizes.csv', index=False)
    # Fixed timezone alternatives; neither is selected/optimized on observed labels.
    sensitivity = []
    for timezone in options['timezone_alternatives']:
        ev, _ = read_injections(config, timezone)
        proxy = create_labels(dev, ev, config, 5)
        sensitivity.append({'timezone_assumption':timezone,'positive':int((proxy.label==1).sum()),
            'negative':int((proxy.label==0).sum()),'represented_onsets':proxy.loc[proxy.label==1,'event_id'].nunique()})
    pd.DataFrame(sensitivity).to_csv(paths['tables'] / 'timezone_sensitivity.csv', index=False)
    # Missingness relative to the explicit collection envelope, not observed-only rows.
    grid = pd.date_range(pd.Timestamp(options['coverage_start']), test_start, freq='min', inclusive='left')
    missing_rows = []
    for service, frame in dev.groupby('service'):
        frame = frame.set_index('anchor').reindex(grid)
        for m in metrics:
            missing_rows.append({'service':service,'metric':m,'missing_minute_fraction':frame[m].isna().mean()})
    missing = pd.DataFrame(missing_rows)
    missing.to_csv(paths['tables'] / 'missing_minute_grid.csv', index=False)

    sns.set_theme(style='whitegrid', context='paper', font_scale=1.05)
    plt.rcParams.update({'figure.dpi':120,'savefig.dpi':200,'axes.spines.top':False,'axes.spines.right':False})
    captions: dict[str, str] = {}
    def save(name: str, caption: str) -> None:
        plt.tight_layout()
        plt.savefig(paths['figures'] / f'{name}.png', bbox_inches='tight')
        plt.close()
        captions[name] = caption
    short = {m: METRIC_INFO[m][0] for m in metrics}
    sample = dev.sample(min(len(dev),50000),random_state=config['seed'])

    fig, axes = plt.subplots(1,2,figsize=(11,4))
    audit.groupby('service').size().plot.barh(ax=axes[0],color='#267b93')
    axes[0].set(xlabel='Selected metric files',title='Cohort file coverage')
    audit.cadence_mode_seconds.value_counts().sort_index().plot.bar(ax=axes[1],color='#d68b37')
    axes[1].set(xlabel='Modal raw interval (seconds)',ylabel='Files',title='Observed sampling cadence')
    save('01_dataset_overview','All ten selected instances have the requested metric-period files. Cadence is measured per raw stream; documentation alone does not establish sampling regularity.')
    plt.figure(figsize=(10,5))
    sns.heatmap(missing.pivot(index='service',columns='metric',values='missing_minute_fraction').rename(columns=short),annot=True,fmt='.1%',cmap='YlOrRd',vmin=0)
    plt.xticks(rotation=35,ha='right')
    save('02_missingness','Missing minutes are measured on the full development calendar grid. Complete raw CSV values do not imply complete temporal coverage; no gaps were filled.')
    fig, axes = plt.subplots(2,3,figsize=(13,7))
    for m, ax in zip(metrics,axes.flat):
        sns.histplot(sample[m],bins=50,ax=ax,color='#267b93')
        ax.set(xlabel=METRIC_INFO[m][1],title=short[m])
    save('03_feature_histograms','Development distributions use a fixed-seed sample of at most 50,000 service-minutes. Resource and network fields have distinct scales and potentially skewed distributions.')
    fig, axes = plt.subplots(3,2,figsize=(14,11))
    for m, ax in zip(metrics,axes.flat):
        sns.boxplot(data=sample,x='service',y=m,ax=ax,showfliers=False,color='#8fbac6')
        ax.tick_params(axis='x',rotation=65);ax.set(xlabel='',ylabel=METRIC_INFO[m][1],title=short[m])
    save('04_service_boxplots','Service distributions differ in their medians and dispersion. Fliers are hidden only for legibility; every source observation remains retained for analysis.')
    for name,corr in [('05_pearson',pearson),('06_spearman',spearman)]:
        plt.figure(figsize=(8,6));sns.heatmap(corr.rename(index=short,columns=short),vmin=-1,vmax=1,cmap='vlag',annot=True,fmt='.2f',mask=corr.isna().to_numpy())
        plt.xticks(rotation=40,ha='right')
        save(name,'Pooled development correlations are descriptive and mix within-service and between-service variation. Blank cells indicate undefined correlations, including constant metrics; no causal or significance claim is made.')
    plt.figure(figsize=(12,5))
    sns.scatterplot(data=de,x='start',y='service',hue='kind',s=14,alpha=.7)
    plt.xlabel('Injection start (UTC under Asia/Shanghai annotation assumption)')
    save('07_injection_timeline','Markers represent logged fault initiations, not confirmed service incidents. Repeated onsets within one simulated deployment do not establish independent experiments.')
    service = config['cohort']['services'][0]
    single = dev[dev.service==service].set_index('anchor').sort_index()
    fig,axes = plt.subplots(3,1,figsize=(13,8),sharex=True)
    for m, ax in zip([metrics[0],metrics[1],metrics[3]],axes):
        ax.plot(single.index,single[m],lw=.5,color='#267b93');ax.set_ylabel(f'{short[m]}\n({METRIC_INFO[m][1]})')
        for e in de[de.service==service].itertuples():ax.axvspan(e.start,e.end,color='#cc5d49',alpha=.15)
    axes[0].set_title(f'{service}: development telemetry; shaded = injection interval')
    save('08_telemetry_time_series','CPU, memory, and network telemetry are present. Shading uses retrospective injection annotations. Request throughput, application error rate and response latency are not in this selected cohort.')
    aligned = pd.DataFrame(alignments).groupby('minute').memory_delta_percentage_points.agg(['median',lambda x:x.quantile(.25),lambda x:x.quantile(.75)])
    aligned.columns = ['median','q25','q75']
    aligned.to_csv(paths['tables'] / 'aligned_memory_trajectory.csv')
    plt.figure(figsize=(10,4));plt.plot(aligned.index,aligned.iloc[:,0],color='#267b93',label='Median');plt.fill_between(aligned.index,aligned.iloc[:,1],aligned.iloc[:,2],alpha=.2,color='#267b93',label='Interquartile envelope');plt.axvline(0,color='#cc5d49',ls='--',label='Annotated initiation');plt.axvspan(0,10,color='#cc5d49',alpha=.1);plt.legend(loc='upper right')
    plt.xlabel('Minutes relative to annotated memory injection (floored to minute)');plt.ylabel('Memory change (percentage points)')
    save('09_injection_aligned','Median and interquartile envelope of development memory trajectories, relative to each onset\'s -30 to -16 minute baseline. This is retrospective alignment; timezone uncertainty and onset quantization limit causal interpretation.')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    balance.set_index('horizon_minutes')[['negative','positive']].plot.bar(stacked=True,ax=axes[0],color=['#8fbac6','#cc5d49'])
    axes[0].set(xlabel='Prediction horizon (minutes)',ylabel='Eligible service-minute anchors')
    axes[1].plot(balance.horizon_minutes,100*balance.positive_fraction,marker='o',color='#cc5d49');axes[1].set(xlabel='Prediction horizon (minutes)',ylabel='Positive anchors (%)')
    save('10_proxy_class_imbalance','Longer horizons expand the number of positive anchors around the same onsets. These overlapping windows are not additional independent incidents; labels forecast recorded injection starts only.')
    plt.figure(figsize=(8,4));sns.histplot(data=de,x='duration_seconds',hue='kind',bins=30,multiple='stack');plt.xlabel('Recorded injection duration (seconds)')
    save('11_injection_durations','Durations belong to fault annotations rather than measured SLO incidents. Test-period duration values are excluded from this development plot; problematic duration annotations are audited separately.')
    plt.figure(figsize=(9,4));audit.groupby('service').rows.sum().plot.bar(color='#267b93');plt.ylabel('Raw selected metric observations');plt.xticks(rotation=45,ha='right')
    save('12_observations_per_service','Whole-cohort counts are acquisition/coverage metadata. Unequal counts indicate coverage differences, not differences in the number of independent experiments.')
    plt.figure(figsize=(7,4));de.kind.value_counts().plot.bar(color='#cc5d49');plt.ylabel('Annotated development injection onsets');plt.xticks(rotation=0)
    save('13_injections_by_category','Category counts are parsed memory/CPU injections. The selected resource cohort does not establish incident severity, user impact, or the onset of an SLO violation.')
    plt.figure(figsize=(10,4))
    for m in metrics[:2]:
        subset=acf[(acf.service==service)&(acf.metric==m)&(acf.lag_minutes<=120)]
        plt.plot(subset.lag_minutes,subset.autocorrelation,marker='o',label=short[m])
    plt.legend();plt.xlabel('Lag (minutes)');plt.ylabel('Autocorrelation');plt.ylim(-1,1)
    save('14_temporal_autocorrelation','Autocorrelation preserves the minute calendar and missingness. Persistent dependence motivates grouping and purging; a daily-lag coefficient alone cannot establish seasonality in this short collection.')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    comparison=five[five.period!='excluded']
    for m, ax in zip(metrics[:2],axes):
        sns.ecdfplot(data=comparison,x=m,hue='period',ax=ax);ax.set(xlabel=f'{short[m]} ({METRIC_INFO[m][1]})')
    save('15_pre_injection_distributions','Eligible background and pre-injection ECDFs use development data only. Pooled distribution differences can reflect service mix, load schedules, and temporal dependence; event-level paired effects are reported without naive p-values.')
    fig,ax=plt.subplots(figsize=(12,5))
    origin=pd.Timestamp(options['coverage_start'])
    for y,service_name in enumerate(config['cohort']['services']):
        observed=pd.DatetimeIndex(wide.loc[wide.service==service_name,'anchor'].sort_values())
        breaks=np.flatnonzero(np.asarray(observed[1:]-observed[:-1]>pd.Timedelta(minutes=1)))+1
        for segment in np.split(np.arange(len(observed)),breaks):
            left,right=observed[segment[0]],observed[segment[-1]]+pd.Timedelta(minutes=1)
            ax.barh(y,(right-left).total_seconds()/86400,left=(left-origin).total_seconds()/86400,color='#8fbac6')
    for time,name,color in [(validation_start,'validation starts','#d68b37'),(test_start,'sealed test starts','#cc5d49')]:
        x=(time-origin).total_seconds()/86400;ax.axvline(x,color=color,label=name)
    ax.set_yticks(range(len(config['cohort']['services'])),config['cohort']['services']);ax.set_xlabel('Days since configured collection start (UTC)');ax.set_title('Observed minute coverage (any selected metric); independent runs unverified');ax.legend()
    save('16_coverage_and_partitions','Bars show actual observed minute coverage for any selected metric; white interruptions are missing intervals. Complete-window eligibility additionally requires every selected metric. Chronological boundaries were fixed before target-dependent EDA; full observation-plus-horizon support must remain inside each future evaluation partition.')
    captions['01_dataset_overview'] += f' Observed modal cadence is {audit.cadence_mode_seconds.mode().iloc[0]:g} seconds in all {len(audit)} files.'
    captions['02_missingness'] += f' Mean per-service missing-minute fractions range from {missing.groupby("service").missing_minute_fraction.mean().min():.1%} to {missing.groupby("service").missing_minute_fraction.mean().max():.1%} on the configured envelope, including its initial uncovered hours.'
    captions['03_feature_histograms'] += f' Network-output excess kurtosis is {stats.set_index("metric").loc[metrics[4],"excess_kurtosis"]:.1f}; network input errors are constant zero.'
    captions['07_injection_timeline'] += f' All {len(de)} development onsets in this partition are annotated memory injections.'
    captions['09_injection_aligned'] += f' Median memory shift is {aligned.loc[-1,"median"]:.3f} percentage points at -1 minute and {aligned.loc[2,"median"]:.2f} at +2 minutes: the visible shift occurs after initiation.'
    captions['10_proxy_class_imbalance'] += f' At H=5, {imbalance[2]["positive"]:,} positive anchors represent {imbalance[2]["represented_injection_onsets"]} onsets, with positive rate {imbalance[2]["positive_fraction"]:.3%}.'
    captions['11_injection_durations'] += f' The development duration range is {de.duration_seconds.min():g}–{de.duration_seconds.max():g} seconds; the point-mass distribution reflects a fixed injection design.'
    for metric in metrics[:2]:
        coefficient = acf[(acf.service==service)&(acf.metric==metric)&(acf.lag_minutes==1)].autocorrelation.iloc[0]
        captions['14_temporal_autocorrelation'] += f' {METRIC_INFO[metric][0]} lag-one ACF for {service} is {coefficient:.3f}.'
    (config['root']/'reports/figure_captions.json').write_text(json.dumps(captions,indent=2))

    inventory = json.loads((paths['raw']/'source/metric_inventory.json').read_text())
    summary = {'dataset':config['dataset'],'commit':config['source']['commit'],
        'raw_metric_files':len(audit),'raw_metric_observations':int(audit.rows.sum()),'raw_metric_bytes':int(audit.bytes.sum()),
        'metric_count':len(metrics),'service_instances':int(audit.service.nunique()),'hosts':int(audit.host.nunique()),
        'first_timestamp':str(audit['first'].min()),'last_timestamp':str(audit['last'].max()),
        'raw_cadence_modes_seconds':sorted(audit.cadence_mode_seconds.unique().tolist()),
        'missing_raw_values':int(audit.missing.sum()),'duplicate_raw_rows_within_files':int(audit.duplicate_rows.sum()),
        'cross_file_duplicate_timestamp_keys':int(audit.cross_file_duplicate_timestamp_keys.sum()),
        'conflicting_timestamp_values_within_files':int(audit.conflicting_timestamp_values.sum()),
        'raw_gaps_gt_90_seconds':int(audit.gaps_gt_90s.sum()),'max_raw_gap_seconds':float(audit.max_gap_seconds.max()),
        'development_service_minutes_observed':len(dev),'development_injection_onsets':len(de),
        'development_onsets_by_kind':{str(k):int(v) for k,v in de.kind.value_counts().items()},
        'development_overlap_flags':int(de.same_service_overlap.sum()),'development_candidate_episode_groups':int(de.episode_group.nunique()),
        'verified_independent_experimental_runs':None,'verified_service_incidents':None,
        'proxy_h5_eligible_background_service_hours':float((labels[5].label==0).sum()/60),
        'development_constant_features':stats.loc[stats.constant,'metric'].tolist(),
        'development_near_constant_features':stats.loc[stats.modal_fraction>=options['near_constant_fraction'],'metric'].tolist(),
        'inventory_csv_members':len(inventory),'inventory_metric_names':len({r['metric'] for r in inventory}),
        'inventory_entity_names':len({r['service'] for r in inventory}),
        'test_start_utc':str(test_start),'figures':len(captions),
        'forecasting_verdict':'Original service-incident forecasting is not established: no verified service incident/SLO labels, unresolved annotation timezone, and no independent run identifiers. Injection labels are feasibility proxies only.',
        'class_imbalance':imbalance}
    (config['root']/'reports/summary.json').write_text(json.dumps(summary,indent=2))
    log_event('eda_complete',raw_rows=summary['raw_metric_observations'],figures=len(captions),development_onsets=len(de))
    return summary
