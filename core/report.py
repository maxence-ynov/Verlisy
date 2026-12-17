from core.priority import get_software_priority, sort_by_priority
from core.statistics import calculate_statistics


def format_security_count(statistics):
    """
    Évite d'afficher 0 quand la nature des mises à jour
    n'est pas connue (cas de winget).
    """

    identified = statistics["mises_a_jour_securite"]
    unknown = statistics["securite_inconnue"]

    if unknown == 0:
        return str(identified)

    if identified == 0:
        return f"Indéterminé (nature inconnue pour {unknown} mise(s) à jour)"

    return (
        f"{identified} identifiée(s), "
        f"nature inconnue pour {unknown} autre(s)"
    )


def display_inventory(data):
    """
    Affiche les statistiques et les logiciels nécessitant
    une attention particulière.
    """

    statistics = calculate_statistics(data)

    # ========================================================
    # STATISTIQUES GLOBALES
    # ========================================================

    print("\n========== STATISTIQUES VERLISY ==========")

    print(f"Logiciels détectés : {statistics['total']}")
    print(
        f"Logiciels gérés par le système : "
        f"{statistics['geres_par_systeme']}"
    )
    print(f"Logiciels à jour : {statistics['a_jour']}")
    print(
        f"Mises à jour disponibles : "
        f"{statistics['mises_a_jour_disponibles']}"
    )
    print(
        f"Mises à jour de sécurité : "
        f"{format_security_count(statistics)}"
    )

    print("\n--- Répartition des priorités ---")

    print(f"Critiques : {statistics['critiques']}")
    print(f"Hautes : {statistics['hautes']}")
    print(f"À qualifier : {statistics['a_qualifier']}")
    print(f"À surveiller : {statistics['a_surveiller']}")

    print(
        f"\nLogiciels non vérifiables : "
        f"{statistics['non_verifiables']}"
    )

    print("==========================================")

    # ========================================================
    # LOGICIELS À EXAMINER
    # ========================================================

    logiciels_a_examiner = [
        software
        for software in data["logiciels"]
        if (
            not software["verifiable"]
            or software["a_jour"] is False
            or software["a_jour"] is None
        )
    ]

    print("\n========== LOGICIELS À EXAMINER ==========")

    if not logiciels_a_examiner:
        print("Aucun logiciel ne nécessite d'examen.")

    else:

        for software in sort_by_priority(logiciels_a_examiner):

            priority = get_software_priority(software)

            print(f"\nLogiciel : {software['nom']}")
            print(f"Version installée : {software['installee']}")

            print(f"Source : {software['source']}")

            if software["disponible"]:
                print(
                    f"Version disponible : {software['disponible']}"
                )
            else:
                print("Version disponible : Inconnue")

            # État du logiciel
            if not software["verifiable"]:

                print("État : Non vérifiable")

                if software["raison"]:
                    print(f"Raison : {software['raison']}")

            elif software["a_jour"] is False:

                print("État : Mise à jour disponible")

            else:

                print("État : Inconnu")

            print(f"Priorité : {priority['niveau']}")
            print(f"Motif : {priority['raison']}")

    print("\n==========================================")