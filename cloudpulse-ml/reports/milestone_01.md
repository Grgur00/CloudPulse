# CloudPulse — Milestone 1: Problem Definition and Exploratory Data Analysis

Date: 1 December 2026. Phase: problem definition and exploratory analysis only.

**Status:** implementation and real-data EDA delivered; the strict milestone completion criterion of a suitable, clearly licensed service-incident forecasting dataset remains unmet. The negative feasibility result is an observed research outcome, not a reason to manufacture labels.

## 1. Abstract

CloudPulse investigates prediction of new incidents from historical infrastructure telemetry. This milestone compares AIOpsArena and GAIA, defines a leakage-aware forecasting task, and executes reproducible exploratory analysis on a pinned GAIA MicroSS resource cohort. The cohort contains 4,482,646 original observations across 120 files, ten service instances, four anonymized hosts and six metrics. Development data contain 495 annotated memory-injection onsets, not verified independent service incidents. At a five-minute horizon, provisional service-injection labels produce 2,199 positive and 281,936 negative windows. Duplicates, long gaps, strong autocorrelation, unresolved clock assumptions and missing impact-defined labels constrain interpretation. The visible memory change follows intervention, while event-paired pre-injection effects are small. Incident forecasting feasibility is therefore not established. No predictive models are trained.

## 2. Introduction

Distributed services can fail through interacting resource, dependency and workload mechanisms. AIOps forecasting aims to produce useful warning before a new user-impacting event, using information available when the warning is issued. Anomaly-detection or root-cause datasets may not provide the necessary future onset labels or enough independent trials. This milestone evaluates those prerequisites before investing in model complexity.

## 3. Problem definition

CloudPulse is a supervised binary time-series classification problem. Let W=15 minutes and H=5 minutes, with later comparisons at 1, 3 and 10 minutes. Define X(t) as telemetry actually available during (t−W,t], and y(t)=1 if a qualifying **new impact-defined incident** starts in (t,t+H], otherwise 0 when future label coverage is known. Exclude active incidents, insufficient history, uncertain future surveillance, contaminated recovery histories, and ambiguous intervals. Prediction and ingestion times must be distinguished. See [the complete formal definition](../docs/problem_definition.md).

Incident detection concerns an existing incident; anomaly detection concerns deviations; root cause analysis concerns explanation. Performance-degradation forecasting may concern a post-injection future degradation threshold, but this is an explicitly proposed alternative. Neither the original objective nor an incident definition is silently replaced by injection prediction. Implemented labels are named provisional fault-injection proxies throughout.

## 4. Research motivation

The methodological question is whether data support actionable advance warning, rather than whether a classifier can identify a resource stress already underway. Random external fault scheduling can make injection onset unforeseeable from telemetry. Observable pre-impact dynamics, independent episode count, temporal coverage and annotation quality determine whether forecasting claims are testable. A well-documented infeasibility finding is more defensible than a high classification score obtained through label leakage.

## 5. Research questions and hypotheses


| Question | Milestone 1 investigation | Remaining requirement |
|---|---|---|
| RQ1: Can infrastructure telemetry provide useful signals before observable service degradation? | Examine development trajectories around recorded injections, explicitly a proxy | Independently timed degradation/SLO labels and forecasting evaluation |
| RQ2: Which metrics contain the strongest predictive signals? | Descriptive effects, correlations and service heterogeneity; no ranking asserted to be predictive | Grouped forecasting experiments and uncertainty |
| RQ3: How does the horizon influence predictability? | Quantify eligible proxy labels at 1, 3, 5 and 10 minutes | Matched-event horizon comparison with forecasting models |
| RQ4: Are normal and pre-incident distributions significantly different? | Report event-paired descriptive effects for background/pre-injection periods | Valid incident labels, sufficient independent groups, blocked inference and multiplicity correction |
| RQ5: How different are services, incident types and runs? | Service distributions and available injection categories; audit run provenance | Additional categories in development and genuinely independent runs |
| RQ6: How do dependency and overlapping windows cause leakage? | Temporal support tests, ACF, overlap and partition audit | Enforce the documented design in subsequent modeling |
| RQ7: Are there sufficient independent incidents for reliable evaluation? | Count onsets and candidate shared episodes separately from window counts | Independence is unverified; impact-defined incidents and repeated deployments required |

| Hypothesis | Testable future comparison | EDA status |
|---|---|---|
| H1: Historical telemetry adds information beyond instantaneous values | Equal-capacity instantaneous versus trailing-history features on the same chronological folds | Temporal persistence assessed; hypothesis untested |
| H2: Combined resource and application metrics outperform individual resource metrics | Resource-only versus application-only versus combined models | Application SLIs absent from acquired cohort; untested |
| H3: Random train-test splitting overestimates performance | Diagnostic random split versus purged chronological/group split, never using the final test for development | Leakage mechanism established by shared temporal support; performance effect untested |
| H4: Longer horizons reduce predictive performance | Same incident cohorts, calibrated predictions and event-level recall/lead time across horizons | Class-ratio changes measured; performance hypothesis untested |
| H5: Predictive signal differs across incident types | Prespecified category-stratified evaluation with sufficient independent episodes per type | Development annotations contain memory injections only; untested |

These are hypotheses, not findings. No predictive model, significance test, feature selection, or hyperparameter search is part of Milestone 1. Failure to find a proxy distribution difference does not establish equivalence or absence of nonlinear forecasting signal.


## 6. Dataset selection and description

The primary candidate AIOpsArena was investigated first, including the actual annotations and sampled memory coverage from all four archives at commit `7c73e77d5a5109d30461417757c1c6ba3c234534`. Their measured coverage is:

| archive                  |   annotation_rows |   distinct_onset_times |   sampled_memory_span_hours |   observed_container_ids |
|:-------------------------|------------------:|-----------------------:|----------------------------:|-------------------------:|
| single/case1/Case-1.zip  |                 3 |                      3 |                       9.333 |                       27 |
| single/case2/Case-2.zip  |                 2 |                      2 |                       5.996 |                       27 |
| complex/case1/Case-1.zip |                12 |                     12 |                      35     |                       27 |
| complex/case2/Case-2.zip |                23 |                      7 |                      12     |                       27 |

There are 40 annotation rows, 35 unique onset/container/type/duration tuples, and 19 distinct start times. Five single-case annotations recur in complex case 1. Archive-level random splitting would directly repeat fault episodes across partitions; simultaneous container faults further reduce the number of distinct trials. Four named cases do not establish four independent experimental runs. The short, reused cases and unspecified license do not support the requested robust forecasting experiment.

GAIA was selected for broader temporal coverage and many more injection records, while retaining the unresolved target and licensing limitations. The cohort is a deterministic subset rather than all of GAIA: ten instances × six resource metrics × two July periods. Actual first and last telemetry timestamps are `2021-07-01 10:00:01+00:00` and `2021-07-31 15:59:57+00:00`. The archive inventory contains 10,689 CSV members and 2,215 metric-name strings; this does not certify complete data for the full archive. Full provenance, scope, dictionary and licenses are documented in [dataset description](../docs/dataset_description.md) and [acquisition manifest](acquisition_manifest.json).

## 7. Data collection methodology

GAIA documentation identifies a simulated application and Metricbeat-derived telemetry. The pinned source system document provides collection context, but no verified independent-run IDs, ingestion timestamps, clock-offset guarantee or impact-defined SLO incident annotations. Metrics contain Unix millisecond timestamps and floating numerical values; identifiers come from filenames. Recorded resource interventions are parsed separately from run logs. The explicit `start at` field is used because a log entry can be written after the intervention. A fault start is not equated with performance degradation or an incident.

Original ZIP archives, selected member contents, upstream notices and checksums remain local. The downloader validates byte ranges, ZIP member size and CRC, and persists SHA256 provenance. No raw files are committed. AIOpsArena lacks a repository license; GAIA's README declares Apache 2.0 while its LICENSE is GPL v2. These are exact unresolved licensing findings, not a legal determination or permission to redistribute.

## 8. Exploratory data analysis methodology

The chronological final-test boundary (2021-07-25 00:00 UTC) was configured and persisted before target-dependent EDA. Training/validation boundary is 2021-07-20 00:00 UTC. Test-period numerical distributions and label ratios are not explored; whole-cohort file-level schema/coverage/quality metadata are permitted. All distribution, correlation, aligned, effect and class-ratio analyses below use development data.

The EDA-only minute view takes the last measurement within each (t−60 seconds,t] interval. Raw originals are preserved; duplicate timestamps are collapsed only in this analytical view. Missing minutes remain missing. Provisional labels require complete selected-metric history, exclude active/recovery/history contamination, and censor incomplete future support. Full support is constrained by t−W≥partition start and t+H<partition end. Recovery is provisionally ten minutes. Source annotation timezone is unresolved; fixed Asia/Shanghai and UTC interpretations are compared without optimizing an offset.

Statistics cover distribution moments, quartiles, IQR, per-service/state comparisons, Pearson/Spearman associations, ACF and lag analysis. Event-paired background/pre-injection summaries avoid counting every overlapping minute as an independent trial. Cliff's delta and paired differences are descriptive; no independence-based p-values or causal conclusions are reported. See [methodology](../docs/methodology.md) for precise caveats.

## 9. Results

The acquisition comprises **4,482,646 metric rows**, **131,988,982 uncompressed bytes**, ten instances, four host identifiers and six numerical telemetry fields. Every selected raw file has modal cadence 30 seconds. Development includes **300,408 observed service-minute rows**. Complete descriptive statistics, including IQR and all extrema, are in [the machine-readable table](tables/descriptive_statistics.csv).

| metric                    |      n |         mean |     median |          std |       min |          q25 |          q75 |       max |   skewness |   excess_kurtosis |
|:--------------------------|-------:|-------------:|-----------:|-------------:|----------:|-------------:|-------------:|----------:|-----------:|------------------:|
| docker_cpu_total_norm_pct | 300358 |    0.2703    |    0.2548  |    0.07296   | 2.352e-05 |    0.2482    |    0.3109    | 0.5092    |    0.4898  |            3.422  |
| docker_memory_usage_pct   | 300379 |    0.3359    |    0.3446  |    0.08687   | 0.02851   |    0.2779    |    0.3864    | 0.7974    |   -0.07633 |            0.9759 |
| docker_memory_usage_total | 300379 |    1.741e+09 |    1.6e+09 |    7.358e+08 | 1.18e+08  |    1.241e+09 |    2.083e+09 | 5.233e+09 |    0.9623  |            0.791  |
| docker_network_in_bytes   | 300346 | 3056         | 2895       | 1408         | 0         | 2165         | 3833         | 4.749e+04 |    8.435   |          185.5    |
| docker_network_out_bytes  | 300346 | 3784         | 2454       |    3.761e+04 | 0         | 1822         | 3229         | 1.848e+06 |   33.8     |         1211      |
| docker_network_in_errors  | 300346 |    0         |    0       |    0         | 0         |    0         |    0         | 0         |    0       |            0      |

CPU and memory utilization are interpreted as proportions under Metricbeat naming. Network byte-valued series are fractional and nonmonotone; the publisher's reformulation is not specified, so no cumulative-counter rate is inferred. Application latency, request throughput and application-request-error rate are absent from this cohort. Network input errors are constant zero. Differences in service distributions require service-aware interpretation rather than global normalization by default.

### Figure 1: dataset overview

![01_dataset_overview](figures/01_dataset_overview.png)

All ten selected instances have the requested metric-period files. Cadence is measured per raw stream; documentation alone does not establish sampling regularity. Observed modal cadence is 30 seconds in all 120 files.

### Figure 2: missingness

![02_missingness](figures/02_missingness.png)

Missing minutes are measured on the full development calendar grid. Complete raw CSV values do not imply complete temporal coverage; no gaps were filled. Mean per-service missing-minute fractions range from 9.7% to 16.4% on the configured envelope, including its initial uncovered hours.

### Figure 3: feature histograms

![03_feature_histograms](figures/03_feature_histograms.png)

Development distributions use a fixed-seed sample of at most 50,000 service-minutes. Resource and network fields have distinct scales and potentially skewed distributions. Network-output excess kurtosis is 1210.9; network input errors are constant zero.

### Figure 4: service boxplots

![04_service_boxplots](figures/04_service_boxplots.png)

Service distributions differ in their medians and dispersion. Fliers are hidden only for legibility; every source observation remains retained for analysis.

### Figure 5: pearson

![05_pearson](figures/05_pearson.png)

Pooled development correlations are descriptive and mix within-service and between-service variation. Blank cells indicate undefined correlations, including constant metrics; no causal or significance claim is made.

### Figure 6: spearman

![06_spearman](figures/06_spearman.png)

Pooled development correlations are descriptive and mix within-service and between-service variation. Blank cells indicate undefined correlations, including constant metrics; no causal or significance claim is made.

### Figure 7: injection timeline

![07_injection_timeline](figures/07_injection_timeline.png)

Markers represent logged fault initiations, not confirmed service incidents. Repeated onsets within one simulated deployment do not establish independent experiments. All 495 development onsets in this partition are annotated memory injections.

### Figure 8: telemetry time series

![08_telemetry_time_series](figures/08_telemetry_time_series.png)

CPU, memory, and network telemetry are present. Shading uses retrospective injection annotations. Request throughput, application error rate and response latency are not in this selected cohort.

### Figure 9: injection aligned

![09_injection_aligned](figures/09_injection_aligned.png)

Median and interquartile envelope of development memory trajectories, relative to each onset's -30 to -16 minute baseline. This is retrospective alignment; timezone uncertainty and onset quantization limit causal interpretation. Median memory shift is 0.025 percentage points at -1 minute and 24.77 at +2 minutes: the visible shift occurs after initiation.

### Figure 10: proxy class imbalance

![10_proxy_class_imbalance](figures/10_proxy_class_imbalance.png)

Longer horizons expand the number of positive anchors around the same onsets. These overlapping windows are not additional independent incidents; labels forecast recorded injection starts only. At H=5, 2,199 positive anchors represent 440 onsets, with positive rate 0.774%.

### Figure 11: injection durations

![11_injection_durations](figures/11_injection_durations.png)

Durations belong to fault annotations rather than measured SLO incidents. Test-period duration values are excluded from this development plot; problematic duration annotations are audited separately. The development duration range is 600–600 seconds; the point-mass distribution reflects a fixed injection design.

### Figure 12: observations per service

![12_observations_per_service](figures/12_observations_per_service.png)

Whole-cohort counts are acquisition/coverage metadata. Unequal counts indicate coverage differences, not differences in the number of independent experiments.

### Figure 13: injections by category

![13_injections_by_category](figures/13_injections_by_category.png)

Category counts are parsed memory/CPU injections. The selected resource cohort does not establish incident severity, user impact, or the onset of an SLO violation.

### Figure 14: temporal autocorrelation

![14_temporal_autocorrelation](figures/14_temporal_autocorrelation.png)

Autocorrelation preserves the minute calendar and missingness. Persistent dependence motivates grouping and purging; a daily-lag coefficient alone cannot establish seasonality in this short collection. CPU utilization lag-one ACF for dbservice1 is 0.994. Memory utilization lag-one ACF for dbservice1 is 0.964.

### Figure 15: pre injection distributions

![15_pre_injection_distributions](figures/15_pre_injection_distributions.png)

Eligible background and pre-injection ECDFs use development data only. Pooled distribution differences can reflect service mix, load schedules, and temporal dependence; event-level paired effects are reported without naive p-values.

### Figure 16: coverage and partitions

![16_coverage_and_partitions](figures/16_coverage_and_partitions.png)

Bars show actual observed minute coverage for any selected metric; white interruptions are missing intervals. Complete-window eligibility additionally requires every selected metric. Chronological boundaries were fixed before target-dependent EDA; full observation-plus-horizon support must remain inside each future evaluation partition.

## 10. Data quality findings

There are **0 missing raw values**, **22,401 within-file duplicate rows**, **2,496 backwards timestamp steps** in original row order, and **915 within-file gaps exceeding 90 seconds**. The largest gap is **216,984 seconds** (2.511 days). Raw file duplicates are not inferred to be independent measurements. Temporal missingness is substantially larger than cell-level missingness and varies by service. The configured envelope begins before the first measurement, so grid-missingness also includes initial uncovered hours; these are censored rather than imputed.

No negative selected resource values or proportions above one were observed in the raw audit. This does not establish correctness of all measurements. There are 8 within-file timestamp keys with conflicting values and 0 timestamp-key collisions between the selected period files. Conflicting timestamp values require investigation before final preprocessing; stable-last selection is only an explicit EDA convention. Network-error observations are constant zero in development. Network-output values are strongly heavy-tailed; Tukey counts are retained in the statistics table and no outliers are removed. Numerical skew/kurtosis depend on the mixture of services and workload states. Several decreasing byte-valued steps cannot be classified as counter resets without collector semantics; no reset count is fabricated. CPU duration values flagged by the annotation audit are not automatically accepted as incident durations; incomplete or ambiguous support is excluded. File-level quality checks on the reserved period do not inform feature optimization.

## 11. Incident predictability assessment

Development contains **495 memory-injection onsets**, all with recorded 600-second durations, and **433 candidate groups of overlapping cross-service injection intervals**. These groups are conservative temporal episode candidates, not verified independent experimental runs. Same-service development overlap flags are zero. At H=5, **440 onsets** have at least one eligible positive anchor; 55 lack such support after completeness and boundary exclusions. For a strict onset-history interpretation, eligibility depends on the anchor, horizon and missingness; representation by a positive anchor is not a guarantee of full W history exactly at injection time.

The injection-aligned memory curve rises after initiation. Paired comparisons use 406 memory onsets with sufficient pre-onset and matched earlier background support across 23 calendar days:

| metric                    |   paired_onsets |   calendar_days |   median_paired_difference |   cliffs_delta_on_event_summaries |
|:--------------------------|----------------:|----------------:|---------------------------:|----------------------------------:|
| docker_cpu_total_norm_pct |             406 |              23 |                1.12461e-06 |                      -0.0132617   |
| docker_memory_usage_pct   |             406 |              23 |                0.000398795 |                      -0.000406465 |
| docker_memory_usage_total |             406 |              23 |                1.80429e+06 |                       0.000260865 |
| docker_network_in_bytes   |             406 |              23 |                7.45581     |                       0.0057633   |
| docker_network_in_errors  |             406 |              23 |                0           |                       0           |
| docker_network_out_bytes  |             406 |              23 |                9.39799     |                       0.00821423  |

The small descriptive rank effects are not evidence of a demonstrated useful precursor. They do not prove that forecasting is impossible, that effects are equivalent to zero, or that nonlinear historical predictors cannot help. In particular, the pre-injection memory median difference is approximately 0.000399 in fractional units (0.0399 percentage points), whereas the visible active memory shift is much larger. Detection of injected memory stress would answer a different question from advance incident forecasting.

No documented randomized intervention schedule or genuine service-impact onset is available. Random injections may have no telemetry precursor; predictable workload/time schedules could also create confounding. The original forecasting objective is **not established as feasible**. A proposed alternative would require independent application-SLI degradation/SLO annotations, then measure lead time after fault initiation and before user impact. This alternative has not been implemented as a substituted target.

## 12. Class imbalance analysis

The following are **development service-injection proxy** counts. Normal means eligible background without a recorded future injection under the log-surveillance assumption, not verified healthy service operation.

|   horizon_minutes |   positive |   negative |   represented_injection_onsets |   positive_percent |
|------------------:|-----------:|-----------:|-------------------------------:|-------------------:|
|                 1 |        439 |     283736 |                            439 |           0.154482 |
|                 3 |       1319 |     282836 |                            440 |           0.464183 |
|                 5 |       2199 |     281936 |                            440 |           0.773928 |
|                10 |       4399 |     279686 |                            440 |           1.54848  |

At H=5, the positive fraction is 0.7739%, approximately one positive per 128.2 negatives. The background accounts for 4698.93 eligible **service-hours**; it is not an independently verified normal-operation duration. Increasing H adds overlapping positive windows around almost the same onsets rather than increasing the incident sample size. Per-service ratios are stored in [class imbalance by service](tables/class_imbalance_by_service.csv). No independent-run stratification is possible because run identifiers are unavailable.

At H=5 the complete anchor grid has these mutually assigned exclusion reasons (priority assigns one reason where several apply):

| reason                                |   count |
|:--------------------------------------|--------:|
| active_injection                      |    4950 |
| eligible                              |  284135 |
| history_contains_activity_or_recovery |    7425 |
| incomplete_observation_history        |   48740 |
| partition_boundary                    |     200 |
| recovery                              |    4950 |

Timezone sensitivity illustrates label uncertainty:

| timezone_assumption   |   positive |   negative |   represented_onsets |
|:----------------------|-----------:|-----------:|---------------------:|
| UTC                   |       2275 |     281339 |                  455 |
| Asia/Shanghai         |       2199 |     281936 |                  440 |

UTC and Asia/Shanghai remain assumptions; the more convenient label ratio or alignment is not used to select an offset. Missing actual incident surveillance means these ratios cannot be claimed as service-incident prevalence.

## 13. Data leakage analysis

| Feature or operation | Risk level | Explanation | Proposed mitigation |
|---|---|---|---|
| Incident/event IDs | Critical | Encode outcome provenance | Annotation-only, never input features |
| Fault injection labels and type | Critical | Describe intervention and future target | Keep outside X; category used only for evaluation |
| Run log message and write timestamp | Critical | May reveal a completed injection retrospectively | Parse labels separately; never use message content as a predictor |
| Measurements after t | Critical | Direct future access | Explicit (t−W,t] slicing and causal aggregation tests |
| Centered rolling windows / backfill | Critical | Include future measurements | Trailing windows; no backfill |
| Overlapping observation windows | High | Adjacent anchors share most source observations | Purge complete supports at split boundaries |
| Duplicate observations and period endpoints | High | Copies could cross splits | Audit raw keys; deterministic analytical view; group duplicates |
| Active/post-incident telemetry | High | Turns forecasting into detection | Exclude activity, recovery and contaminated histories |
| Random splitting | High | Shares workload, episodes and temporal context | Chronological blocks; expanding-window validation |
| Multiple services affected by one episode | High | The same event can appear in both partitions | Shared episode grouping and chronological purge |
| Service, host and time identifiers | Medium–high | Encode deployment identity, schedules or confounding | Retain as metadata; evaluate transfer and schedule baselines later |
| Full-dataset normalization | High | Test distribution influences features | Fit transformations on each training fold only |
| Full-dataset feature selection | High | Outcome/test-driven selection | Nested development-only decisions |
| Missingness inferred from future outages | High | Uses future coverage as a current predictor | Determine X completeness from history only |
| Inferring SLO onset from the same metric being predicted | High | Circular target construction and threshold tuning | Independent impact labels or external prespecified SLO |
| Choosing timezone or threshold for best test results | Critical | Optimizes labels on held-out outcomes | Fixed sensitivity alternatives; external clock verification |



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

1. [AIOpsArena dataset README and archive tree](https://github.com/AIOpsArena/dataset/tree/7c73e77d5a5109d30461417757c1c6ba3c234534). Pinned commit `7c73e77d5a5109d30461417757c1c6ba3c234534`; actual ZIP member evidence in `arena_inventory.json`.
2. [GAIA dataset README](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/README.md). Pinned commit `238a9e24ae0b69e7e05dff112652a3fa62db88fd`.
3. [GAIA actual LICENSE](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/LICENSE). GPL version 2 text; conflicts with the README's Apache 2.0 statement.
4. [MicroSS collection system description](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/MicroSS/MicroSS%20system%20description.docx). Source acquisition records include its digest.
5. [Elastic Metricbeat Docker field reference](https://www.elastic.co/docs/reference/beats/metricbeat/exported-fields-docker). Used only as a field-name interpretation aid; it does not verify GAIA's historical transformations or collector version.

Sources inspected 1 December 2026. Recorded statistics are calculated from downloaded bytes; documentation claims and unresolved assumptions are identified separately.

## Acceptance-criterion audit

See [acceptance checklist](acceptance_checklist.md) for execution evidence and the exact incomplete criteria. The code, tables, figures, report and notebook do not erase unresolved dataset suitability or licensing blockers.
