# Methodology and leakage audit

## Acquisition and analysis protocol

Pin both source commits; archive the GAIA run records and a prespecified July resource cohort. Inventory every metric archive member before selecting by exact service, metric, and filename period. Validate each selected member's CRC32 and uncompressed size against the original ZIP central directory, and record SHA256 digests. Download split-ZIP members by verified HTTP ranges across part boundaries. A 134-byte Git LFS pointer is not telemetry; the AIOpsArena investigation fetches actual archive members from GitHub's media endpoint. Keep raw originals immutable and excluded from Git.

Reserve the final chronological block beginning 2021-07-25 00:00 UTC before target-dependent EDA. Training ends 2021-07-20 00:00 UTC, followed by development validation. `reports/partition_protocol.json` records the fixed calendar choice; changing it in place causes execution to fail. The final block is read only for ingestion, schema, outer coverage, and file-level quality checks. Its metric distributions, aligned trajectories, label ratios and predictive performance are not examined. Development EDA pools training and validation and is therefore exploratory; future tuning cannot treat validation as entirely untouched.

Parse metric epochs as milliseconds in UTC. Naive injection timestamps have no established timezone in the inspected documentation. Report fixed UTC and Asia/Shanghai alternatives rather than choosing an offset to maximize alignment. Asia/Shanghai is the provisional assumption in figures and primary proxy tables. Causal minute views use the last measurement in (t−60 seconds,t]; no interpolation, backward fill or centered smoothing is used. Raw 30-second metrics remain unchanged. Collapse duplicate timestamps only in this EDA view and report the raw duplicates. Missing any selected metric at any of the 15 minute anchors censors a window. This completeness policy does not certify ingestion timeliness or detect every shorter sub-minute gap.

Injection proxies assume complete surveillance of the **recorded resource-injection category** within the declared July log envelope. This assumption does not extend to actual incidents or unlogged interventions. Uncertain CPU durations, duplicate annotations, activity, recovery, missing history and incomplete horizon coverage censor anchors. Label future outcomes using annotations, but never expose annotations or future measurements to X(t). Raw anomaly logs may be written after injection; parse the explicit `start at` field rather than the log-write time or date-only CSV column.

## Statistics and interpretation

Descriptive summaries include count, mean, median, sample standard deviation, extrema, quartiles, IQR, skewness and excess kurtosis. Report per-service, proxy-period and annotation-state tables. Inspect missingness on a complete calendar grid as well as within CSV rows. Count duplicate rows, timestamp collisions, gaps, nonmonotone ordering, impossible negative resource values, out-of-range proportions, constant/near-constant streams and Tukey outliers. Outliers remain in the data. A decreasing purported counter is a measurement-semantics flag, not proof of a restart; the fractional nonmonotone network fields require clarification before differencing.

Calculate Pearson and Spearman correlations on development minute values. Pooled coefficients mix within-service and between-service effects. Preserve gaps when computing ACF and lag correlations: for positive lag k, `corr(CPU(t), memory(t-k))` compares current CPU with past memory. This descriptive retrospective computation is not a forecast feature. ACF at a daily lag is only a seasonality diagnostic; the short, interrupted simulated collection cannot establish stable daily or weekly seasonality.

For distribution comparisons, summarize each development memory injection using the −5 to 0 minute pre-onset interval and an earlier −45 to −30 minute eligible-background control from the same service. Require at least four pre-onset and twelve background minute values. Report paired median differences and rank-based Cliff's delta on event summaries. Event summaries still share deployment, calendar and workload dependence. No naive row-level p-values, independent-observation confidence bands, or multiple uncorrected tests are produced. Future inference should resample independent runs or sufficiently long calendar/episode blocks and apply Holm or false-discovery-rate correction across prespecified comparisons.

## Leakage risk table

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

## Future evaluation strategy

Use the frozen chronological train–validation–test protocol. Retain an anchor in partition [a,b) only if t−W ≥ a and t+H < b; apply W+max(H)=25 minutes of support separation for shared comparisons. If a failure episode crosses a boundary, move the entire connected episode to one partition or censor it, including its recovery buffer. Train preprocessing inside each fold. The present code produces development feasibility labels and tests the support rule; final production-ready partitioned samples belong to Milestone 2.

Use expanding TimeSeriesSplit with gaps expressed in elapsed time, not merely row counts in irregular multiseries data. Calendar days and the two July archive periods are **not independent runs**. GroupKFold or LeaveOneGroupOut is appropriate only after genuinely independent experimental-run identifiers are available and all coaffected services share a group; otherwise report that grouped run evaluation is unavailable. Avoid grouping by service alone when workload/interventions are shared.

Later report event recall, false alerts per monitored hour, precision–recall AUC, calibrated probabilities, actionable lead time, and coverage/exclusion rates. Match alarms to distinct episodes under a prespecified deduplication policy. Use uncertainty intervals clustered by independent runs or defensible temporal blocks. Thousands of overlapping windows must never be treated as thousands of independent incident trials. Keep the final test closed until the target, preprocessing, model and operating point are fixed.
