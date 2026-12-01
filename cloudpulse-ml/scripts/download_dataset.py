"""Download the pinned cohort without modifying upstream data."""
import argparse
from cloudpulse.ingestion.download import acquire
from cloudpulse.utils.config import configure_logging, load_config

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='configs/dataset.yaml')
    args = parser.parse_args()
    configure_logging()
    acquire(load_config(args.config))
