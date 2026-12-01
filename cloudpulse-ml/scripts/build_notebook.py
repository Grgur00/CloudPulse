"""Build the reviewable, executable EDA notebook from the pinned workflow."""
from pathlib import Path
import nbformat as nbf

root = Path(__file__).resolve().parents[1]
cells = []


def md(text: str) -> None:
    cells.append(nbf.v4.new_markdown_cell(text))


def code(text: str) -> None:
    cells.append(nbf.v4.new_code_cell(text))


md('''# CloudPulse — Milestone 1 EDA

This notebook executes the real, pinned GAIA resource-cohort analysis. It reports
**fault-injection proxies**, not verified service-incident forecasting results.
Only development data receive target-dependent exploratory analysis. The final
chronological test is reserved before analytical modules load telemetry.

Run `make setup`, `make download`, then `make eda` from the project root.
No models, imputation, feature selection or resampling are implemented here.''')
code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Markdown, Image
from cloudpulse.utils.config import load_config
from cloudpulse.analysis.eda import run_analysis
from cloudpulse.analysis.report import write_report

ROOT = Path.cwd()
if not (ROOT / 'configs/dataset.yaml').exists():
    ROOT = ROOT.parent
config = load_config(ROOT / 'configs/dataset.yaml')
tables = config['paths']['tables']
summary = run_analysis(config)
write_report(config)
display(pd.Series(summary).to_frame('measured value'))''')
md('''## Formal task and source selection

For W=15 minutes and H∈{1,3,5,10}, X(t) contains only telemetry available in
(t−W,t]. A positive target means a new qualifying incident starts in (t,t+H].
Active incidents are excluded. Impact-defined incident labels are unavailable,
so this notebook evaluates explicitly provisional injection labels.

AIOpsArena has repeated episodes across its archives and simultaneous container
faults. GAIA provides longer coverage, but its licensing, clock assumptions,
impact labels and independent-run provenance remain unresolved.''')
code('''display(Markdown((ROOT/'docs/dataset_description.md').read_text()))
display(Markdown('Frozen partition protocol:'))
display(json.loads((ROOT/'reports/partition_protocol.json').read_text()))''')
md('''## Schema, coverage and quality

The immutable raw CSVs are audited before creating a causal, unfilled minute
view. Whole-cohort schema and file-quality metadata do not authorize exploring
test metric distributions. Missing calendar intervals are counted separately
from missing cells in observed CSV rows.''')
code('''audit = pd.read_csv(tables/'raw_file_audit.csv')
display(audit.head())
display(pd.read_csv(tables/'observations_by_service.csv'))
display(pd.read_csv(tables/'data_dictionary.csv'))
display(pd.read_csv(tables/'missing_minute_grid.csv'))''')
md('''## Development descriptive statistics

Sample standard deviation and excess kurtosis are reported. Extreme resource
values remain in the data. Constant network-interface error values cannot be
interpreted as evidence of zero application request errors.''')
code('''display(pd.read_csv(tables/'descriptive_statistics.csv'))
display(pd.read_csv(tables/'statistics_by_service.csv'))
display(pd.read_csv(tables/'statistics_by_annotation_state.csv'))''')
md('''## Provisional target feasibility and imbalance

Labels are unknown when selected-metric history, annotation reliability or
future label coverage is insufficient. Active/recovery intervals and their
contaminated observation histories are excluded. Multiple positive windows
around an onset remain one annotated intervention. Eligible background is not
verified healthy service operation.''')
code('''display(pd.read_csv(tables/'class_imbalance.csv'))
display(pd.read_csv(tables/'class_imbalance_by_service.csv'))
display(pd.read_csv(tables/'label_exclusions.csv'))
display(pd.read_csv(tables/'timezone_sensitivity.csv'))''')
md('''## Temporal dependence and descriptive event comparisons

ACF preserves the regular calendar grid and its missingness. Pooled correlation
mixes service and temporal effects. Paired event summaries reduce window
pseudoreplication but do not establish independence among deployment episodes.
No naive significance tests, causal claims or performance claims are made.''')
code('''display(pd.read_csv(tables/'pearson.csv', index_col=0))
display(pd.read_csv(tables/'spearman.csv', index_col=0))
display(pd.read_csv(tables/'autocorrelation.csv').head(18))
display(pd.read_csv(tables/'lag_correlations.csv').head())
display(pd.read_csv(tables/'effect_sizes.csv'))''')
md('''## Figures and interpretations

Figures are generated from the downloaded cohort. Each caption states the
scope and inferential limits. Interquartile alignment bands show variation
rather than confidence intervals.''')
code("captions = json.loads((ROOT/'reports/figure_captions.json').read_text())")
names = ['01_dataset_overview','02_missingness','03_feature_histograms','04_service_boxplots',
         '05_pearson','06_spearman','07_injection_timeline','08_telemetry_time_series',
         '09_injection_aligned','10_proxy_class_imbalance','11_injection_durations',
         '12_observations_per_service','13_injections_by_category','14_temporal_autocorrelation',
         '15_pre_injection_distributions','16_coverage_and_partitions']
for name in names:
    md(f'### {name[:2]}. {name[3:].replace("_", " ").capitalize()}')
    code(f"display(Image(filename=str(config['paths']['figures']/'{name}.png')))\ndisplay(Markdown(captions['{name}']))")
md('''## Leakage audit, hypotheses and next milestone

Strong autocorrelation and overlapping temporal supports preclude treating
minute windows as independent trials. Service incident forecasting remains
unestablished. Post-injection degradation forecasting would require a separately
justified target and independent application-SLI onset annotations.''')
code('''display(Markdown((ROOT/'docs/methodology.md').read_text()))
display(Markdown((ROOT/'docs/research_questions.md').read_text()))
display(Markdown('**Verdict:** ' + summary['forecasting_verdict']))
assert summary['raw_metric_observations'] > 0
assert summary['figures'] == len(captions)
assert config['analysis']['test_start'] == '2021-07-25T00:00:00Z'
display(Markdown('Full academic report: `reports/milestone_01.md`. Milestone 2 must first resolve labels, clocks, licensing, coverage and partitioned preprocessing.'))''')
nb = nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'CloudPulse','language':'python','name':'cloudpulse'},'language_info':{'name':'python','version':'3.11'}})
nbf.write(nb,root/'notebooks/01_eda.ipynb')
