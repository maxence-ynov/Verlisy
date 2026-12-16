
from core.normalizer import load_report
from core.statistics import calculate_statistics

data = load_report("data/sample_report.json")

statistics = calculate_statistics(data)

print("\n========== STATISTIQUES VERLISY ==========")

print(f"Logiciels détectés : {statistics['total']}")
print(f"Logiciels à jour : {statistics['a_jour']}")
print(f"Mises à jour disponibles : {statistics['mises_a_jour_disponibles']}")
print(f"Mises à jour de sécurité : {statistics['mises_a_jour_securite']}")
print(f"Logiciels critiques : {statistics['critiques']}")
print(f"Logiciels non vérifiables : {statistics['non_verifiables']}")

print("==========================================")
