
from core.priority import get_software_priority


def calculate_statistics(data):
    logiciels = data["logiciels"]

    statistiques = {
        "total": len(logiciels),
        "a_jour": 0,
        "mises_a_jour_disponibles": 0,
        "mises_a_jour_securite": 0,
        "non_verifiables": len(data["non_verifiables"]),
        "critiques": 0,
        "geres_par_systeme": data.get("geres_par_systeme", 0)
    }

    for software in logiciels:
        priority = get_software_priority(software)

        # Les logiciels non vérifiables ne sont pas comptés
        # comme à jour ou en attente de mise à jour.
        if not software["verifiable"]:
            continue

        if software["a_jour"] is True:
            statistiques["a_jour"] += 1

        elif software["a_jour"] is False:
            statistiques["mises_a_jour_disponibles"] += 1

            if software["securite"] is True:
                statistiques["mises_a_jour_securite"] += 1

        if priority["niveau"] == "Critique":
            statistiques["critiques"] += 1

    return statistiques
