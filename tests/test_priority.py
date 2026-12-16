
from core.normalizer import load_report
from core.priority import get_software_priority

data = load_report("data/sample_report.json")

for software in data["logiciels"]:
    priority = get_software_priority(software)

    print(f"\nLogiciel : {software['nom']}")
    print(f"Priorité : {priority['niveau']}")
    print(f"Raison : {priority['raison']}")
