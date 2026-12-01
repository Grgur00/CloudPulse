# Research questions and hypotheses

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
