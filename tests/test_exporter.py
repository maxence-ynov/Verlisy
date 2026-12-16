
from core.normalizer import load_report
from core.exporter import export_csv

data = load_report("data/sample_report.json")

export_csv(data)
