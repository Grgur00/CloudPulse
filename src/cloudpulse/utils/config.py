"""Load paths relative to the project, never the caller's working directory."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any
import yaml


def load_config(path: str | Path) -> dict[str, Any]:
    """Resolve a config and its project-relative output paths."""
    path = Path(path).resolve()
    config = yaml.safe_load(path.read_text())
    config['root'] = path.parent.parent
    config['paths'] = {k: config['root'] / v for k, v in config['paths'].items()}
    return config


def configure_logging() -> None:
    """Write parseable event records without telemetry contents."""
    logging.basicConfig(level=logging.INFO, format='%(message)s')


def log_event(event: str, **fields: Any) -> None:
    """Emit one JSON log event."""
    logging.info(json.dumps({'event': event, **fields}, default=str))
