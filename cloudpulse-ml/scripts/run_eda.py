"""Execute CloudPulse's descriptive analysis and regenerate the academic report."""
import argparse
from cloudpulse.analysis.eda import run_analysis
from cloudpulse.analysis.report import write_report
from cloudpulse.utils.config import configure_logging, load_config

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='configs/dataset.yaml')
    args = parser.parse_args()
    configure_logging()
    config = load_config(args.config)
    run_analysis(config)
    write_report(config)
