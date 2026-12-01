# Milestone 1 acceptance audit

The engineering and EDA work can be completed while the research-data suitability criterion fails. This checklist distinguishes delivered analysis from unsupported forecasting claims. Execution evidence is in `notebook_execution.json`, `test-results.xml`, `reproducibility.json` and the measured report tables.

| Criterion | Status | Evidence or exact remaining blocker |
|---|---|---|
| Inspect workspace and preserve existing work | Complete | Project files live at the `CloudPulse` repository root. Git history retains the original README and nested layout. |
| Investigate both public candidates | Complete | Both pinned source trees/docs; all four actual AIOpsArena annotation members and sampled memory coverage inspected |
| Acquire real primary exploratory data | Complete | 120 GAIA cohort CSVs; pinned commit, ZIP CRC/size validation and SHA256 manifest |
| Acquire a suitable impact-defined incident forecasting dataset | **Incomplete** | Neither source establishes independent, impact-defined service incident onsets with reliable label surveillance; GAIA is an exploratory fallback |
| Document dataset source/version/scope | Complete | Dataset YAML, acquisition manifest, data README and dataset description |
| Document licensing | Complete | AIOpsArena license absent; GAIA Apache README/GPL-v2 LICENSE contradiction recorded |
| Establish clear dataset reuse/redistribution terms | **Incomplete** | Publisher clarification required; no grant inferred from public availability; no raw redistribution performed |
| Repository structure and Python foundation | Complete | Requested folders, modular typed functions, configuration, pinned direct/full dependencies, Make targets and structured logging |
| Formal supervised binary forecasting definition | Complete | W=15, H=5 and {1,3,10}; (t−W,t] and (t,t+H] boundaries; activity, recovery, censoring and availability semantics |
| Research questions and hypotheses | Complete | RQ1–RQ7 and H1–H5; investigated versus untested distinctions |
| Real-data statistics and data dictionary | Complete | Generated CSV tables; annotations and metrics separated; uncertain units identified |
| Data quality and temporal analysis | Complete | Missing-grid/CSV values, duplicates, ordering, gaps, constant fields, outliers, proportion limits and counter-semantics audit; ACF and lag tables |
| Execute EDA notebook from a clean kernel | Complete | `notebook_execution.json`; notebook outputs contain measured tables, all figures and interpretations |
| Generate relevant visualizations | Complete | 16 figures; injection labels explicitly distinguished from service incidents; unavailable SLIs not fabricated |
| Evaluate target feasibility and imbalance | Complete | Four horizon tables, per-service counts, per-onset eligibility, censoring reasons and timezone sensitivity; negative original-target feasibility conclusion |
| Establish independent incident/run counts | **Incomplete** | Annotation onsets and candidate shared episodes measured; actual incident count/run independence unknown |
| Resolve annotation timezone and ingestion availability | **Incomplete** | Naive source annotation timezone unverified; fixed UTC/Asia-Shanghai sensitivity; no ingestion-time data |
| Reserve final test before target-dependent EDA | Complete | Frozen `partition_protocol.json`; final distributions, aligned outcomes and proxy ratios excluded |
| Leakage risk table and future evaluation | Complete | Explicit operation/feature risk table, chronology, purging, episode grouping, conditional GroupKFold/LOGO proposal |
| Academic report | Complete | All 18 requested sections, measured tables, figures, interpretations, references and limitations |
| Automated temporal tests | Complete | Deterministic fixtures; timestamp parsing, interval/observation/horizon endpoints, recovery, future coverage, future-access prevention and partition support |
| Reproduction commands verified | Complete | `reproducibility.json` identifies commands, environment and source-export checks; platform limits explicit |
| Scope restrictions honored | Complete | No predictive model, neural net, tuning, SMOTE, production API, lab/dashboard or deployment |
| Limitations and Milestone 2 recommendations | Complete | Report sections 15–17; README and methodology |
| Strict overall milestone definition of done | **Incomplete** | Valid target, independent evaluation provenance, annotation clocks and clear licensing remain unresolved |

No missing research prerequisite is replaced with fabricated data, assumed incident labels, simulated statistics, or model scores. Small synthetic fixtures occur only in software tests. Platform compatibility is designed for Linux, WSL and macOS; execution evidence here is macOS arm64 with Python 3.11.14.

Verified execution: **20 tests passed**, **24 notebook code cells executed**, and **16 figures generated**. A separate clean source export installed a fresh environment and acquired data into empty raw storage; 24 CSV tables and three metadata/provenance JSON artifacts were byte-identical across runs. See `reproducibility.json`.
