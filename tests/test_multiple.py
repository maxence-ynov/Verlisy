
from core.normalizer import load_reports_from_directory

reports = load_reports_from_directory("input")

print("\n========== RAPPORTS CHARGÉS ==========")

for report in reports:
    print(f"Machine : {report['machine']}")
    print(f"Système : {report['os']['nom']} {report['os']['version']}")

print(f"\nNombre de machines : {len(reports)}")
