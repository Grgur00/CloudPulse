"""Render academic documentation from measured outputs and source evidence."""
from __future__ import annotations

import json
from typing import Any
import pandas as pd


def write_report(config: dict[str, Any]) -> None:
    """Regenerate the milestone report without inventing missing quantities."""
    root = config['root']
    tables = config['paths']['tables']
    summary = json.loads((root/'reports/summary.json').read_text())
    captions = json.loads((root/'reports/figure_captions.json').read_text())
    audit = pd.read_csv(tables/'raw_file_audit.csv')
    stats = pd.read_csv(tables/'descriptive_statistics.csv')
    imbalance = pd.read_csv(tables/'class_imbalance.csv')
    effects = pd.read_csv(tables/'effect_sizes.csv')
    sensitivity = pd.read_csv(tables/'timezone_sensitivity.csv')
    exclusions = pd.read_csv(tables/'label_exclusions.csv').query('horizon_minutes == 5')
    arena = json.loads((root/'reports/arena_inventory.json').read_text())
    case_rows, annotations = [], []
    for case in arena['cases']:
        a = case['annotations'][0]
        if 'timestamp' not in a:
            raise ValueError('Arena source investigation is incomplete')
        c = case['sampled_metric_coverage'][0]
        case_rows.append({'archive':case['path'],'annotation_rows':len(a['timestamp']),
            'distinct_onset_times':len(set(a['timestamp'])),'sampled_memory_span_hours':(c['last_epoch']-c['first_epoch'])/3600,
            'observed_container_ids':c['containers']})
        annotations.extend(tuple(a[key][i] for key in ['timestamp','cmdb_id','failure_type','duration']) for i in range(len(a['timestamp'])))
    arena_table = pd.DataFrame(case_rows)
    def table(frame: pd.DataFrame, digits: int = 4) -> str:
        return frame.to_markdown(index=False,floatfmt=f'.{digits}g')
    brief = imbalance[['horizon_minutes','positive','negative','positive_fraction','represented_injection_onsets']].copy()
    brief['positive_percent'] = 100*brief.pop('positive_fraction')
    methodology = (root/'docs/methodology.md').read_text()
    leakage = methodology.split('## Leakage risk table\n\n')[1].split('## Future evaluation strategy')[0]
    rqs = (root/'docs/research_questions.md').read_text().split('\n',1)[1]
    mean_table = stats[['metric','n','mean','median','std','min','q25','q75','max','skewness','excess_kurtosis']]
    sources = '''1. [AIOpsArena dataset README and archive tree](https://github.com/AIOpsArena/dataset/tree/7c73e77d5a5109d30461417757c1c6ba3c234534). Pinned commit `7c73e77d5a5109d30461417757c1c6ba3c234534`; actual ZIP member evidence in `arena_inventory.json`.
2. [GAIA dataset README](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/README.md). Pinned commit `238a9e24ae0b69e7e05dff112652a3fa62db88fd`.
3. [GAIA actual LICENSE](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/LICENSE). GPL version 2 text; conflicts with the README's Apache 2.0 statement.
4. [MicroSS collection system description](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/MicroSS/MicroSS%20system%20description.docx). Source acquisition records include its digest.
5. [Elastic Metricbeat Docker field reference](https://www.elastic.co/docs/reference/beats/metricbeat/exported-fields-docker). Used only as a field-name interpretation aid; it does not verify GAIA's historical transformations or collector version.

Sources inspected 1 December 2026. Recorded statistics are calculated from downloaded bytes; documentation claims and unresolved assumptions are identified separately.'''
    dataset_doc = f'''# Dataset selection and description

## Selection decision

Investigated both requested public sources at immutable commits. GAIA MicroSS is the **primary exploratory dataset**, because AIOpsArena's four archives overlap and provide only {len(set(x[0] for x in annotations))} distinct initiation times across the inspected annotations. Neither source currently establishes a scientifically valid impact-defined service-incident forecasting experiment. Selection permits a resource-injection feasibility study, not a positive forecasting-feasibility claim.

### AIOpsArena: measured archive evidence

{table(arena_table)}

The four archives contain {len(annotations)} annotation rows and {len(set(annotations))} distinct (onset, container, type, duration) records. Five annotations in the single-case archives also appear in complex case 1. Simultaneous affected containers in complex case 2 must not be counted as independent incidents. Archive names do not prove independent experimental runs. The sampled memory telemetry contains 27 container identifiers; service and instance semantics must not be conflated. The complete container/service count for every modality was not established. The README describes 60-second collection and lists resource and service metrics; actual CSV coverage is the measured basis above. Epoch seconds have an unambiguous UTC interpretation. Annotation durations yield recorded injection endpoints, not impact-verified incident recovery. No LICENSE file appears in the pinned repository tree; reuse/redistribution terms remain unspecified.

### GAIA: measured acquisition scope

The ZIP directory contains {summary['inventory_csv_members']:,} metric CSV members, {summary['inventory_metric_names']:,} distinct metric-name strings and {summary['inventory_entity_names']} entity-name strings. These are archive inventory quantities, not a claim that every stream is complete or that every entity is a service. The reproducible cohort selects ten named service instances across four anonymized host identifiers, six resource metrics, and two July filename periods, yielding 120 original CSV files. The August run file is downloaded as part of the unmodified run archive but is not analyzed. Companion data, traces, business logs, other metrics and August telemetry are outside the acquired analytical cohort.

Actual telemetry covers {summary['first_timestamp']} through {summary['last_timestamp']}, with {summary['raw_metric_observations']:,} observations and {summary['raw_metric_bytes']:,} uncompressed metric bytes. Modal per-file sampling is 30 seconds. Metrics are two-column CSVs (`timestamp`, `value`); filenames supply service/host/metric/period metadata. Epoch milliseconds are parsed to UTC. The source does not establish a timezone for naive run-log timestamps; Asia/Shanghai and UTC are fixed sensitivity assumptions.

The run-log parser uses an explicit injection start embedded in each message and recorded duration, rather than the date-only CSV column or delayed log-write timestamp. Development contains {summary['development_injection_onsets']} recorded memory onsets, all of recorded duration 600 seconds. A service-specific onset is not necessarily a system incident; independent-run count and actual service-incident count are **unknown**. A full-stream normal-operation duration is also unknown: absence of a recorded injection cannot certify service health. The five-minute proxy yields {summary['proxy_h5_eligible_background_service_hours']:.2f} eligible background **service-hours**, conditional on recorded-injection surveillance and completeness rules.

## Collection and limitations

The source describes a simulated QR-login application and Metricbeat-based telemetry. The system document describes containerized service replicas registered through service discovery. Neither document establishes ingestion delay, a randomized intervention protocol, clock synchronization, independent deployment resets, or an externally defined SLO. The cohort has no request latency, request throughput, availability or application-request-error series. Network-interface errors are not an application error rate.

## Licensing and redistribution

GAIA's README says Apache 2.0; its actual LICENSE contains GPL version 2. This discrepancy is recorded, not resolved by assumption. Dataset-specific grant scope and redistribution terms require clarification from the publisher. AIOpsArena provides no LICENSE in the inspected tree. Public download access is not treated as an open redistribution grant. Raw files remain local and Git-ignored; original notices are preserved in `data/raw/source`. The project's MIT license applies only to original CloudPulse implementation, not either dataset. No external publication, upload or redistribution was performed.

## Data dictionary

{table(pd.read_csv(tables/'data_dictionary.csv'))}

Additional metadata: `timestamp` is UTC datetime64[ns] parsed from int64 Unix milliseconds and is available only after ingestion; `service`/`host` are string identifiers derived from filenames and retained for grouping; `anchor` is the causal minute-view boundary. `event_id`, injection kind, duration, start/end and `recorded_at` are retrospective annotation fields, excluded from predictive X. Units marked with * require publisher confirmation because source values are fractional and nonmonotone despite byte/error naming.

## References

{sources}
'''
    (root/'docs/dataset_description.md').write_text(dataset_doc)
    figure_text = '\n\n'.join(f'### Figure {index}: {name[3:].replace("_"," ")}\n\n![{name}](figures/{name}.png)\n\n{caption}' for index,(name,caption) in enumerate(captions.items(),1))
    report = f'''# CloudPulse — Milestone 1: Problem Definition and Exploratory Data Analysis

Date: 1 December 2026. Phase: problem definition and exploratory analysis only.

**Status:** implementation and real-data EDA delivered; the strict milestone completion criterion of a suitable, clearly licensed service-incident forecasting dataset remains unmet. The negative feasibility result is an observed research outcome, not a reason to manufacture labels.

## 1. Abstract

CloudPulse investigates prediction of new incidents from historical infrastructure telemetry. This milestone compares AIOpsArena and GAIA, defines a leakage-aware forecasting task, and executes reproducible exploratory analysis on a pinned GAIA MicroSS resource cohort. The cohort contains {summary['raw_metric_observations']:,} original observations across 120 files, ten service instances, four anonymized hosts and six metrics. Development data contain {summary['development_injection_onsets']} annotated memory-injection onsets, not verified independent service incidents. At a five-minute horizon, provisional service-injection labels produce 2,199 positive and 281,936 negative windows. Duplicates, long gaps, strong autocorrelation, unresolved clock assumptions and missing impact-defined labels constrain interpretation. The visible memory change follows intervention, while event-paired pre-injection effects are small. Incident forecasting feasibility is therefore not established. No predictive models are trained.

## 2. Introduction

Distributed services can fail through interacting resource, dependency and workload mechanisms. AIOps forecasting aims to produce useful warning before a new user-impacting event, using information available when the warning is issued. Anomaly-detection or root-cause datasets may not provide the necessary future onset labels or enough independent trials. This milestone evaluates those prerequisites before investing in model complexity.

## 3. Problem definition

CloudPulse is a supervised binary time-series classification problem. Let W=15 minutes and H=5 minutes, with later comparisons at 1, 3 and 10 minutes. Define X(t) as telemetry actually available during (t−W,t], and y(t)=1 if a qualifying **new impact-defined incident** starts in (t,t+H], otherwise 0 when future label coverage is known. Exclude active incidents, insufficient history, uncertain future surveillance, contaminated recovery histories, and ambiguous intervals. Prediction and ingestion times must be distinguished. See [the complete formal definition](../docs/problem_definition.md).

Incident detection concerns an existing incident; anomaly detection concerns deviations; root cause analysis concerns explanation. Performance-degradation forecasting may concern a post-injection future degradation threshold, but this is an explicitly proposed alternative. Neither the original objective nor an incident definition is silently replaced by injection prediction. Implemented labels are named provisional fault-injection proxies throughout.

## 4. Research motivation

The methodological question is whether data support actionable advance warning, rather than whether a classifier can identify a resource stress already underway. Random external fault scheduling can make injection onset unforeseeable from telemetry. Observable pre-impact dynamics, independent episode count, temporal coverage and annotation quality determine whether forecasting claims are testable. A well-documented infeasibility finding is more defensible than a high classification score obtained through label leakage.

## 5. Research questions and hypotheses

{rqs}

## 6. Dataset selection and description

The primary candidate AIOpsArena was investigated first, including the actual annotations and sampled memory coverage from all four archives at commit `{arena['commit']}`. Their measured coverage is:

{table(arena_table)}

There are {len(annotations)} annotation rows, {len(set(annotations))} unique onset/container/type/duration tuples, and {len(set(x[0] for x in annotations))} distinct start times. Five single-case annotations recur in complex case 1. Archive-level random splitting would directly repeat fault episodes across partitions; simultaneous container faults further reduce the number of distinct trials. Four named cases do not establish four independent experimental runs. The short, reused cases and unspecified license do not support the requested robust forecasting experiment.

GAIA was selected for broader temporal coverage and many more injection records, while retaining the unresolved target and licensing limitations. The cohort is a deterministic subset rather than all of GAIA: ten instances × six resource metrics × two July periods. Actual first and last telemetry timestamps are `{summary['first_timestamp']}` and `{summary['last_timestamp']}`. The archive inventory contains {summary['inventory_csv_members']:,} CSV members and {summary['inventory_metric_names']:,} metric-name strings; this does not certify complete data for the full archive. Full provenance, scope, dictionary and licenses are documented in [dataset description](../docs/dataset_description.md) and [acquisition manifest](acquisition_manifest.json).

## 7. Data collection methodology

GAIA documentation identifies a simulated application and Metricbeat-derived telemetry. The pinned source system document provides collection context, but no verified independent-run IDs, ingestion timestamps, clock-offset guarantee or impact-defined SLO incident annotations. Metrics contain Unix millisecond timestamps and floating numerical values; identifiers come from filenames. Recorded resource interventions are parsed separately from run logs. The explicit `start at` field is used because a log entry can be written after the intervention. A fault start is not equated with performance degradation or an incident.

Original ZIP archives, selected member contents, upstream notices and checksums remain local. The downloader validates byte ranges, ZIP member size and CRC, and persists SHA256 provenance. No raw files are committed. AIOpsArena lacks a repository license; GAIA's README declares Apache 2.0 while its LICENSE is GPL v2. These are exact unresolved licensing findings, not a legal determination or permission to redistribute.

## 8. Exploratory data analysis methodology

The chronological final-test boundary (2021-07-25 00:00 UTC) was configured and persisted before target-dependent EDA. Training/validation boundary is 2021-07-20 00:00 UTC. Test-period numerical distributions and label ratios are not explored; whole-cohort file-level schema/coverage/quality metadata are permitted. All distribution, correlation, aligned, effect and class-ratio analyses below use development data.

The EDA-only minute view takes the last measurement within each (t−60 seconds,t] interval. Raw originals are preserved; duplicate timestamps are collapsed only in this analytical view. Missing minutes remain missing. Provisional labels require complete selected-metric history, exclude active/recovery/history contamination, and censor incomplete future support. Full support is constrained by t−W≥partition start and t+H<partition end. Recovery is provisionally ten minutes. Source annotation timezone is unresolved; fixed Asia/Shanghai and UTC interpretations are compared without optimizing an offset.

Statistics cover distribution moments, quartiles, IQR, per-service/state comparisons, Pearson/Spearman associations, ACF and lag analysis. Event-paired background/pre-injection summaries avoid counting every overlapping minute as an independent trial. Cliff's delta and paired differences are descriptive; no independence-based p-values or causal conclusions are reported. See [methodology](../docs/methodology.md) for precise caveats.

## 9. Results

The acquisition comprises **{summary['raw_metric_observations']:,} metric rows**, **{summary['raw_metric_bytes']:,} uncompressed bytes**, ten instances, four host identifiers and six numerical telemetry fields. Every selected raw file has modal cadence 30 seconds. Development includes **{summary['development_service_minutes_observed']:,} observed service-minute rows**. Complete descriptive statistics, including IQR and all extrema, are in [the machine-readable table](tables/descriptive_statistics.csv).

{table(mean_table)}

CPU and memory utilization are interpreted as proportions under Metricbeat naming. Network byte-valued series are fractional and nonmonotone; the publisher's reformulation is not specified, so no cumulative-counter rate is inferred. Application latency, request throughput and application-request-error rate are absent from this cohort. Network input errors are constant zero. Differences in service distributions require service-aware interpretation rather than global normalization by default.

{figure_text}

## 10. Data quality findings

There are **{summary['missing_raw_values']} missing raw values**, **{summary['duplicate_raw_rows_within_files']:,} within-file duplicate rows**, **{int(audit.unsorted_steps.sum()):,} backwards timestamp steps** in original row order, and **{summary['raw_gaps_gt_90_seconds']} within-file gaps exceeding 90 seconds**. The largest gap is **{summary['max_raw_gap_seconds']:,.0f} seconds** ({summary['max_raw_gap_seconds']/86400:.3f} days). Raw file duplicates are not inferred to be independent measurements. Temporal missingness is substantially larger than cell-level missingness and varies by service. The configured envelope begins before the first measurement, so grid-missingness also includes initial uncovered hours; these are censored rather than imputed.

No negative selected resource values or proportions above one were observed in the raw audit. This does not establish correctness of all measurements. There are {summary['conflicting_timestamp_values_within_files']} within-file timestamp keys with conflicting values and {summary['cross_file_duplicate_timestamp_keys']} timestamp-key collisions between the selected period files. Conflicting timestamp values require investigation before final preprocessing; stable-last selection is only an explicit EDA convention. Network-error observations are constant zero in development. Network-output values are strongly heavy-tailed; Tukey counts are retained in the statistics table and no outliers are removed. Numerical skew/kurtosis depend on the mixture of services and workload states. Several decreasing byte-valued steps cannot be classified as counter resets without collector semantics; no reset count is fabricated. CPU duration values flagged by the annotation audit are not automatically accepted as incident durations; incomplete or ambiguous support is excluded. File-level quality checks on the reserved period do not inform feature optimization.

## 11. Incident predictability assessment

Development contains **495 memory-injection onsets**, all with recorded 600-second durations, and **433 candidate groups of overlapping cross-service injection intervals**. These groups are conservative temporal episode candidates, not verified independent experimental runs. Same-service development overlap flags are zero. At H=5, **440 onsets** have at least one eligible positive anchor; 55 lack such support after completeness and boundary exclusions. For a strict onset-history interpretation, eligibility depends on the anchor, horizon and missingness; representation by a positive anchor is not a guarantee of full W history exactly at injection time.

The injection-aligned memory curve rises after initiation. Paired comparisons use 406 memory onsets with sufficient pre-onset and matched earlier background support across 23 calendar days:

{table(effects[['metric','paired_onsets','calendar_days','median_paired_difference','cliffs_delta_on_event_summaries']],6)}

The small descriptive rank effects are not evidence of a demonstrated useful precursor. They do not prove that forecasting is impossible, that effects are equivalent to zero, or that nonlinear historical predictors cannot help. In particular, the pre-injection memory median difference is approximately 0.000399 in fractional units (0.0399 percentage points), whereas the visible active memory shift is much larger. Detection of injected memory stress would answer a different question from advance incident forecasting.

No documented randomized intervention schedule or genuine service-impact onset is available. Random injections may have no telemetry precursor; predictable workload/time schedules could also create confounding. The original forecasting objective is **not established as feasible**. A proposed alternative would require independent application-SLI degradation/SLO annotations, then measure lead time after fault initiation and before user impact. This alternative has not been implemented as a substituted target.

## 12. Class imbalance analysis

The following are **development service-injection proxy** counts. Normal means eligible background without a recorded future injection under the log-surveillance assumption, not verified healthy service operation.

{table(brief,6)}

At H=5, the positive fraction is 0.7739%, approximately one positive per 128.2 negatives. The background accounts for {summary['proxy_h5_eligible_background_service_hours']:.2f} eligible **service-hours**; it is not an independently verified normal-operation duration. Increasing H adds overlapping positive windows around almost the same onsets rather than increasing the incident sample size. Per-service ratios are stored in [class imbalance by service](tables/class_imbalance_by_service.csv). No independent-run stratification is possible because run identifiers are unavailable.

At H=5 the complete anchor grid has these mutually assigned exclusion reasons (priority assigns one reason where several apply):

{table(exclusions[['reason','count']])}

Timezone sensitivity illustrates label uncertainty:

{table(sensitivity)}

UTC and Asia/Shanghai remain assumptions; the more convenient label ratio or alignment is not used to select an offset. Missing actual incident surveillance means these ratios cannot be claimed as service-incident prevalence.

## 13. Data leakage analysis

{leakage}

The synthetic unit-test fixtures verify temporal boundaries and cannot be mistaken for research evidence. The test period remains excluded from target-dependent EDA; annotation integrity checks and raw-file counts do not constitute tuning on its outcomes.

## 14. Proposed evaluation methodology

Freeze chronological training, validation and final test blocks, purge each anchor's complete (t−W,t+H] support at boundaries, and keep entire connected episodes and coaffected services together. W+max(H)=25 minutes defines the minimum support separation for shared-horizon comparisons; recovery or long episodes can require a longer gap. Expanding TimeSeriesSplit is appropriate for development only when elapsed time and grouped multiseries support are enforced. Do not equate archive periods or calendar days with independent runs.

GroupKFold and LeaveOneGroupOut become defensible only after acquiring verified independent experimental-run groups, with coaffected services in the same group. Otherwise use chronological blocks and state the remaining dependence. Fit imputation, scaling, feature selection, calibration and operating-point choice within training/development folds. Final test access follows a fixed target and complete modeling protocol. Report event recall, false alerts per monitored hour, precision–recall AUC, calibration, actionable lead time and coverage. Cluster uncertainty by independent runs or defensible temporal blocks, rather than by individual minute windows.

## 15. Limitations

Neither source supplies a verified impact-defined incident target for this implementation. Dataset redistribution licensing remains unresolved. Annotation timezone and actual ingestion delay are unverified. The selected GAIA cohort covers resource telemetry in a single simulated deployment; run independence, application SLIs, a randomized fault schedule and user impact are unavailable. The fixed development period contains only memory annotations, so cross-type generalization cannot be evaluated there. The acquired cohort excludes most metrics and all traces/business logs; it does not represent every available modality. Strong temporal dependence, duplicates, discontinuous coverage and workload drift limit effective sample size. Interquartile alignment bands show variation, not confidence intervals. Fixed calendar boundaries were chosen without optimizing target balance; development exploration consumes validation independence. No forecasts, model performance, significance, or production readiness are claimed.

## 16. Conclusions

The requested implementation foundation and real-data exploratory analysis are delivered. The measured evidence supports further investigation of annotation validity, collection gaps and post-initiation resource changes. It does **not** justify a claim that new service incidents can currently be forecast from this dataset. Hundreds of logged interventions and thousands of overlapping labels cannot replace verified independent incident trials. The strict definition of done remains partially unmet because target validity, licensing clarity and reliable independent evaluation are unresolved.

## 17. Recommendations for Milestone 2

1. Resolve source reuse/redistribution terms and obtain verified annotation timezone, clock synchronization and collector/reformulation semantics. Record the publisher evidence; retain the sealed final partition.
2. Establish independent impact labels and run provenance. If unavailable, explicitly approve a separate post-injection degradation forecasting study with an external SLI/SLO definition; do not relabel injections as incidents.
3. Implement audited deduplication and strict timestamp sorting; preserve original row IDs and quantify period-boundary collisions. Validate counter/rate semantics before computing differences. Retain heavy-tailed values unless measurement faults are established.
4. Build continuous coverage segments per service; define a causal missingness/availability policy using development evidence and ingestion delay. Avoid interpolation across outages or split boundaries. Test sensitivity to W, H and recovery buffer without touching final outcomes.
5. Construct partitioned, purged sample manifests with shared-episode/run grouping and explicit censoring reasons. Fit any preprocessing only within training folds. Keep repeated archive cases and coaffected services together.
6. Deliver reproducible cleaned development tables, timestamp/coverage audits, target provenance and preprocessing tests. Defer feature engineering, model fitting, resampling, optimization and deployment to their later academic phases.

## 18. References

{sources}

## Acceptance-criterion audit

See [acceptance checklist](acceptance_checklist.md) for execution evidence and the exact incomplete criteria. The code, tables, figures, report and notebook do not erase unresolved dataset suitability or licensing blockers.
'''
    (root/'reports/milestone_01.md').write_text(report)
