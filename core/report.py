
from core.priority import get_software_priority
from core.statistics import calculate_statistics


def display_inventory(data):
    statistics = calculate_statistics(data)

    print("\n========== STATISTIQUES VERLISY ==========")
    print(f"Logiciels détectés : {statistics['total']}")
    print(f"Logiciels gérés par le système : {statistics['geres_par_systeme']}")
    print(f"Logiciels à jour : {statistics['a_jour']}")
    print(f"Mises à jour disponibles : {statistics['mises_a_jour_disponibles']}")
    print(f"Mises à jour de sécurité : {statistics['mises_a_jour_securite']}")
    print(f"Logiciels critiques : {statistics['critiques']}")
    print(f"Logiciels non vérifiables : {statistics['non_verifiables']}")
    print("==========================================")

    print("\n========== INVENTAIRE LOGICIEL ==========")

    for software in data["logiciels"]:
        priority = get_software_priority(software)

        print(f"\nLogiciel : {software['nom']}")
        print(f"Version installée : {software['installee']}")
        print(f"Source : {software['source']}")

        if software["verifiable"]:
            print(f"Version disponible : {software['disponible']}")

            if software["a_jour"] is True:
                print("État : À jour")
            elif software["a_jour"] is False:
                print("État : Mise à jour disponible")
            else:
                print("État : Inconnu")

        else:
            print("État : Non vérifiable")
            print(f"Raison : {software['raison']}")

        print(f"Priorité : {priority['niveau']}")
        print(f"Motif : {priority['raison']}")

    print("\n========== LOGICIELS NON VÉRIFIABLES ==========")

    if data["non_verifiables"]:
        for name in data["non_verifiables"]:
            print(f"- {name}")
    else:
        print("Aucun logiciel non vérifiable.")

    print("\n==========================================")
