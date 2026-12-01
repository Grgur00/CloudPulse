# CloudPulse — Milestone 1

Reproducible problem definition, real-data exploratory analysis and forecasting-feasibility audit for predictive incident detection in distributed systems. Phase 1 only: no predictive models, resampling, optimization, production services or deployments.

The implementation and executed analysis are delivered. **The strict research milestone remains incomplete:** neither investigated source currently establishes clearly licensed, independently grouped, impact-defined service-incident forecasting data. The report records that negative feasibility result explicitly.

## Reproduce

Use Python **3.11** (tested with 3.11.14; project requires ≥3.11), GNU Make, an internet connection and approximately 2 GB of free storage. On Linux, WSL or macOS, enter this `cloudpulse-ml` directory, then run:

```bash
make setup
make download
make eda
make test
```

If the interpreter has a different command name, use `make setup PYTHON=python3.12` (that interpreter must satisfy the dependencies). Setup creates `.venv`, installs `requirements-lock.txt`, installs the local package and registers a project-local Jupyter kernel. `requirements.txt` pins direct research dependencies; the lock records all dependencies used in execution, with a macOS marker for `appnope`. The full Linux/WSL workflow is designed for portability but has not been executed on those systems here.

`make download` downloads and validates the pinned GAIA July cohort. It needs no credentials. Some institutional proxies do not support HTTP Range; the downloader fails explicitly in that case. `make eda` runs the CLI analysis, generates the academic report and executes every notebook code cell in order using a clean kernel. A sandbox must permit Jupyter's local loopback sockets. `make test` validates temporal semantics using small deterministic fixtures, with a JUnit report under `reports/`.

To repeat the original candidate-source investigation:

```bash
.venv/bin/python scripts/investigate_sources.py
```

This retrieves actual annotations and sampled memory coverage from all four pinned AIOpsArena ZIP archives. Its results are already recorded for review. It does not download all trace/log payloads.

## Measured dataset and findings

- GAIA MicroSS, pinned commit `238a9e24ae0b69e7e05dff112652a3fa62db88fd`: 120 original metric CSVs, **4,482,646 observations**, six resource metrics, ten service instances, four anonymized hosts and **131,988,982 uncompressed metric bytes**.
- Actual outer telemetry coverage: **2021-07-01 10:00:01 UTC to 2021-07-31 15:59:57 UTC**. Modal raw sampling: **30 seconds**. This cohort is a subset of GAIA, not the whole dataset.
- **22,401 within-file duplicate rows**, **915 gaps over 90 seconds**, largest gap **216,984 seconds**. There are no missing cells in the acquired raw numeric values; temporal missingness remains substantial.
- Development before **2021-07-25 00:00 UTC** contains **495 recorded memory-injection onsets**, of which **440** have at least one eligible positive five-minute anchor. These are not verified independent service incidents. The final chronological test remains closed to target-dependent EDA.
- W=15 minutes and H=5 minutes give **2,199 positive / 281,936 negative** development proxy windows (**0.7739% positive**), conditional on the explicit injection-log coverage and timezone assumptions.
- Memory rises sharply **after** injection; descriptive pre-injection effects are small. Strong autocorrelation, overlapping windows and repeated AIOpsArena cases make random train/test splitting inappropriate.

## Review artifacts

| Artifact | Location |
|---|---|
| Academic report, all 18 requested sections | [reports/milestone_01.md](reports/milestone_01.md) |
| Executed notebook | [notebooks/01_eda.ipynb](notebooks/01_eda.ipynb) |
| Sixteen figures and their interpretations | [reports/figures](reports/figures), [figure captions](reports/figure_captions.json) |
| Statistics, quality, labels, effects and lag tables | [reports/tables](reports/tables) |
| Source digests and acquisition evidence | [acquisition manifest](reports/acquisition_manifest.json), [AIOpsArena inventory](reports/arena_inventory.json) |
| Research objective and alternatives | [docs/problem_definition.md](docs/problem_definition.md) |
| Dataset scope, dictionary and licenses | [docs/dataset_description.md](docs/dataset_description.md) |
| RQ1–RQ7 and H1–H5 | [docs/research_questions.md](docs/research_questions.md) |
| Leakage audit and proposed evaluation | [docs/methodology.md](docs/methodology.md) |
| Completed and incomplete criteria | [reports/acceptance_checklist.md](reports/acceptance_checklist.md) |
| Acquisition commands and storage | [data/README.md](data/README.md) |

## Forecasting recommendation and Milestone 2

Do not claim service-incident forecasting feasibility from injection labels. First obtain verified incident/SLO onsets, source timezone, ingestion/collector semantics and independent-run provenance. If these cannot be obtained, explicitly define a separate post-injection degradation forecasting study using independently specified application SLIs; do not silently substitute detection for forecasting.

Milestone 2 should resolve those target and license gates, audit duplicates and stream continuity, define causal missingness/availability handling, and create purged chronological sample manifests with shared-episode grouping. Fit preprocessing within training folds. Preserve outliers until measurement faults are established. Keep modeling and feature selection in their later academic phases.

## Licensing and scope

Original CloudPulse code is MIT-licensed. Third-party datasets are excluded: AIOpsArena has no LICENSE in its pinned tree, and GAIA's README states Apache 2.0 while its actual LICENSE contains GPL v2. Those terms remain unresolved; the project's MIT license does not license the data. Original notices and raw telemetry remain local and Git-ignored. No remote repository, push, upload, or publication was performed. The existing parent repository README was preserved.
