# Dataset selection and description

## Selection decision

Investigated both requested public sources at immutable commits. GAIA MicroSS is the **primary exploratory dataset**, because AIOpsArena's four archives overlap and provide only 19 distinct initiation times across the inspected annotations. Neither source currently establishes a scientifically valid impact-defined service-incident forecasting experiment. Selection permits a resource-injection feasibility study, not a positive forecasting-feasibility claim.

### AIOpsArena: measured archive evidence

| archive                  |   annotation_rows |   distinct_onset_times |   sampled_memory_span_hours |   observed_container_ids |
|:-------------------------|------------------:|-----------------------:|----------------------------:|-------------------------:|
| single/case1/Case-1.zip  |                 3 |                      3 |                       9.333 |                       27 |
| single/case2/Case-2.zip  |                 2 |                      2 |                       5.996 |                       27 |
| complex/case1/Case-1.zip |                12 |                     12 |                      35     |                       27 |
| complex/case2/Case-2.zip |                23 |                      7 |                      12     |                       27 |

The four archives contain 40 annotation rows and 35 distinct (onset, container, type, duration) records. Five annotations in the single-case archives also appear in complex case 1. Simultaneous affected containers in complex case 2 must not be counted as independent incidents. Archive names do not prove independent experimental runs. The sampled memory telemetry contains 27 container identifiers; service and instance semantics must not be conflated. The complete container/service count for every modality was not established. The README describes 60-second collection and lists resource and service metrics; actual CSV coverage is the measured basis above. Epoch seconds have an unambiguous UTC interpretation. Annotation durations yield recorded injection endpoints, not impact-verified incident recovery. No LICENSE file appears in the pinned repository tree; reuse/redistribution terms remain unspecified.

### GAIA: measured acquisition scope

The ZIP directory contains 10,689 metric CSV members, 2,215 distinct metric-name strings and 13 entity-name strings. These are archive inventory quantities, not a claim that every stream is complete or that every entity is a service. The reproducible cohort selects ten named service instances across four anonymized host identifiers, six resource metrics, and two July filename periods, yielding 120 original CSV files. The August run file is downloaded as part of the unmodified run archive but is not analyzed. Companion data, traces, business logs, other metrics and August telemetry are outside the acquired analytical cohort.

Actual telemetry covers 2021-07-01 10:00:01+00:00 through 2021-07-31 15:59:57+00:00, with 4,482,646 observations and 131,988,982 uncompressed metric bytes. Modal per-file sampling is 30 seconds. Metrics are two-column CSVs (`timestamp`, `value`); filenames supply service/host/metric/period metadata. Epoch milliseconds are parsed to UTC. The source does not establish a timezone for naive run-log timestamps; Asia/Shanghai and UTC are fixed sensitivity assumptions.

The run-log parser uses an explicit injection start embedded in each message and recorded duration, rather than the date-only CSV column or delayed log-write timestamp. Development contains 495 recorded memory onsets, all of recorded duration 600 seconds. A service-specific onset is not necessarily a system incident; independent-run count and actual service-incident count are **unknown**. A full-stream normal-operation duration is also unknown: absence of a recorded injection cannot certify service health. The five-minute proxy yields 4698.93 eligible background **service-hours**, conditional on recorded-injection surveillance and completeness rules.

## Collection and limitations

The source describes a simulated QR-login application and Metricbeat-based telemetry. The system document describes containerized service replicas registered through service discovery. Neither document establishes ingestion delay, a randomized intervention protocol, clock synchronization, independent deployment resets, or an externally defined SLO. The cohort has no request latency, request throughput, availability or application-request-error series. Network-interface errors are not an application error rate.

## Licensing and redistribution

GAIA's README says Apache 2.0; its actual LICENSE contains GPL version 2. This discrepancy is recorded, not resolved by assumption. Dataset-specific grant scope and redistribution terms require clarification from the publisher. AIOpsArena provides no LICENSE in the inspected tree. Public download access is not treated as an open redistribution grant. Raw files remain local and Git-ignored; original notices are preserved in `data/raw/source`. The project's MIT license applies only to original CloudPulse implementation, not either dataset. No external publication, upload or redistribution was performed.

## Data dictionary

| feature                   | label                | unit                       | meaning                                                               | dtype   | source                                              | prediction_time_availability                                   |
|:--------------------------|:---------------------|:---------------------------|:----------------------------------------------------------------------|:--------|:----------------------------------------------------|:---------------------------------------------------------------|
| docker_cpu_total_norm_pct | CPU utilization      | fraction                   | CPU time normalized by cores; Metricbeat-name interpretation          | float64 | GAIA MicroSS metric CSV; filename identifies stream | after actual collection/ingestion; ingestion delay unavailable |
| docker_memory_usage_pct   | Memory utilization   | fraction                   | Container memory usage proportion; Metricbeat-name interpretation     | float64 | GAIA MicroSS metric CSV; filename identifies stream | after actual collection/ingestion; ingestion delay unavailable |
| docker_memory_usage_total | Memory usage         | bytes                      | Container memory usage; source reformulation undocumented             | float64 | GAIA MicroSS metric CSV; filename identifies stream | after actual collection/ingestion; ingestion delay unavailable |
| docker_network_in_bytes   | Network input        | source byte-valued units*  | Nonmonotone fractional values; counter/rate transformation unverified | float64 | GAIA MicroSS metric CSV; filename identifies stream | after actual collection/ingestion; ingestion delay unavailable |
| docker_network_out_bytes  | Network output       | source byte-valued units*  | Nonmonotone fractional values; counter/rate transformation unverified | float64 | GAIA MicroSS metric CSV; filename identifies stream | after actual collection/ingestion; ingestion delay unavailable |
| docker_network_in_errors  | Network input errors | source error-valued units* | Resource-interface errors, not application request errors             | float64 | GAIA MicroSS metric CSV; filename identifies stream | after actual collection/ingestion; ingestion delay unavailable |

Additional metadata: `timestamp` is UTC datetime64[ns] parsed from int64 Unix milliseconds and is available only after ingestion; `service`/`host` are string identifiers derived from filenames and retained for grouping; `anchor` is the causal minute-view boundary. `event_id`, injection kind, duration, start/end and `recorded_at` are retrospective annotation fields, excluded from predictive X. Units marked with * require publisher confirmation because source values are fractional and nonmonotone despite byte/error naming.

## References

1. [AIOpsArena dataset README and archive tree](https://github.com/AIOpsArena/dataset/tree/7c73e77d5a5109d30461417757c1c6ba3c234534). Pinned commit `7c73e77d5a5109d30461417757c1c6ba3c234534`; actual ZIP member evidence in `arena_inventory.json`.
2. [GAIA dataset README](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/README.md). Pinned commit `238a9e24ae0b69e7e05dff112652a3fa62db88fd`.
3. [GAIA actual LICENSE](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/LICENSE). GPL version 2 text; conflicts with the README's Apache 2.0 statement.
4. [MicroSS collection system description](https://github.com/CloudWise-OpenSource/GAIA-DataSet/blob/238a9e24ae0b69e7e05dff112652a3fa62db88fd/MicroSS/MicroSS%20system%20description.docx). Source acquisition records include its digest.
5. [Elastic Metricbeat Docker field reference](https://www.elastic.co/docs/reference/beats/metricbeat/exported-fields-docker). Used only as a field-name interpretation aid; it does not verify GAIA's historical transformations or collector version.

Sources inspected 1 December 2026. Recorded statistics are calculated from downloaded bytes; documentation claims and unresolved assumptions are identified separately.
