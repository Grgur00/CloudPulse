# CloudPulse problem definition

CloudPulse studies **supervised binary time-series forecasting of new service incidents**. For a service or explicitly defined system boundary, choose observation window W = 15 minutes and horizon H = 5 minutes; investigate H ∈ {1, 3, 5, 10} minutes later.

\[
X(t)=\{\text{telemetry actually available at prediction time in }(t-W,t]\},
\qquad y(t)=\mathbf{1}\{\text{a qualifying incident starts in }(t,t+H]\}.
\]

The model will estimate P(y(t)=1 | X(t)). A qualifying incident must have a documented impact criterion, scope, start, end, and annotation provenance. Fault initiation, measurable degradation, and an incident or SLO violation are three distinct events. Their times must not be equated without evidence. The horizon is left-open and right-closed: an onset at t is already active; an onset exactly at t+H is positive.

Exclude active target incidents. Treat activity as [start,end), followed by an explicit recovery exclusion [end,end+R), provisionally R=10 minutes. The EDA proxy also excludes histories containing previous activity/recovery, missing selected streams, insufficient W history, uncertain annotations, and unavailable future label surveillance. An annotation duration is a recorded duration, not a measured recovery time. Recovery sensitivity belongs in later phases.

Overlapping intervals must be unioned for exclusions, while original event identifiers remain available for auditing. Onsets belonging to an already-active service episode are not independent incident beginnings. Group coaffected services together. Unknown annotation coverage must produce an unknown label rather than a negative label. Telemetry gaps are never evidence of normal operation. Complete future telemetry is not by itself proof of complete future labels.

Telemetry event timestamps and actual ingestion availability may differ. This dataset lacks ingestion timestamps; causal availability therefore requires an explicit zero-delay assumption for descriptive feasibility only. Deployment forecasting must budget collection, ingestion, computation, and alert-delivery delay.

## Task distinctions

| Task | Target and time relation |
|---|---|
| Incident forecasting | A **new future** impact-defined incident |
| Incident detection | An impact-defined incident already active |
| Anomaly detection | A deviation from reference behavior; need not be an incident |
| Root cause analysis | The component or mechanism explaining an observed failure |
| Performance degradation forecasting | A future degradation threshold, potentially after fault initiation but before an SLO violation |

## Dataset feasibility and explicit alternative

Neither investigated source establishes the complete impact-defined incident labels required above. The implemented labels are an explicitly named **service-specific fault-injection proxy**, using GAIA run records under a documented timezone assumption. They do not satisfy the original target definition and are never described as measured service incidents. Negative proxy labels mean no qualifying *recorded injection* within the horizon, not verified healthy service operation.

Random external interventions may have no precursor in telemetry: scheduling randomness can render pre-injection prediction impossible. The sources do not establish that the schedule is independent of historical telemetry, nor provide a schedule-randomization protocol. Near-zero descriptive pre-injection effects cannot prove unpredictability, and predictable load schedules could create spurious associations.

A scientifically defensible future alternative is to forecast independently annotated response-latency, request-error, or availability degradation **after fault initiation but before an SLO violation**. Fix an application SLI, threshold, persistence rule, and minimum actionable lead time using development data or an external SLO, then annotate onset and recovery independently of model features. Preserve the final test. This is a proposed objective change, not an implemented or silently substituted result.
