PYTHON ?= python3.11
VENV := .venv
PY := $(VENV)/bin/python
export MPLBACKEND := Agg
export MPLCONFIGDIR := $(CURDIR)/.cache/matplotlib
export JUPYTER_PLATFORM_DIRS := 1
export IPYTHONDIR := $(CURDIR)/.cache/ipython
export JUPYTER_DATA_DIR := $(CURDIR)/.cache/jupyter
export JUPYTER_RUNTIME_DIR := $(CURDIR)/.cache/jupyter/runtime
export XDG_CACHE_HOME := $(CURDIR)/.cache

.PHONY: setup download eda test
setup:
	$(PYTHON) -m venv $(VENV)
	mkdir -p .cache/ipython .cache/jupyter/runtime
	$(PY) -m pip install -r requirements-lock.txt
	$(PY) -m pip install --no-build-isolation -e .
	$(PY) -m ipykernel install --prefix=$(CURDIR)/$(VENV) --name cloudpulse --display-name CloudPulse
download:
	$(PY) scripts/download_dataset.py --config configs/dataset.yaml
eda:
	$(PY) scripts/run_eda.py --config configs/dataset.yaml
	$(PY) scripts/execute_notebook.py
test:
	$(PY) -m pytest -q --junitxml=reports/test-results.xml
