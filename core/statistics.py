from core.priority import get_software_priority


def calculate_statistics(data):
    """
    Calcule les statistiques globales de l'inventaire Verlisy.
    """

    logiciels = data["logiciels"]

    statistiques = {
        "total": len(logiciels),
        "a_jour": 0,
        "mises_a_jour_disponibles": 0,
        "mises_a_jour_securite": 0,
        "securite_inconnue": 0,
        "non_verifiables": len(data["non_verifiables"]),
        "critiques": 0,
        "hautes": 0,
        "a_qualifier": 0,
        "a_surveiller": 0,
        "geres_par_systeme": data.get("geres_par_systeme", 0)
    }

    for software in logiciels:

        priority = get_software_priority(software)
        niveau = priority["niveau"]

        # Comptage des priorités
        if niveau == "Critique":
            statistiques["critiques"] += 1

        elif niveau == "Haute":
            statistiques["hautes"] += 1

        elif niveau == "À qualifier":
            statistiques["a_qualifier"] += 1

        elif niveau == "À surveiller":
            statistiques["a_surveiller"] += 1

        # Les logiciels non vérifiables ne sont pas
        # comptabilisés dans les états de mise à jour.
        if not software["verifiable"]:
            continue

        if software["a_jour"] is True:
            statistiques["a_jour"] += 1

        elif software["a_jour"] is False:
            statistiques["mises_a_jour_disponibles"] += 1

            if software["securite"] is True:
                statistiques["mises_a_jour_securite"] += 1

            elif software["securite"] is None:
                statistiques["securite_inconnue"] += 1

    return statistiques
