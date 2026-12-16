import csv
from pathlib import Path


from core.priority import get_software_priority


def export_csv(data, output_path="output/inventaire_verlisy.csv"):
    """
    Exporte l'inventaire logiciel au format CSV.
    """

    fields = [
        "Logiciel",
        "Version installée",
        "Version disponible",
        "État",
        "Priorité",
        "Motif",
        "Source",
        "Vérifiable"
    ]

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields, delimiter=";")
        writer.writeheader()

        for software in data["logiciels"]:
            priority = get_software_priority(software)

            if not software["verifiable"]:
                status = "Non vérifiable"
            elif software["a_jour"] is True:
                status = "À jour"
            elif software["a_jour"] is False:
                status = "Mise à jour disponible"
            else:
                status = "Inconnu"

            writer.writerow({
                "Logiciel": software["nom"],
                "Version installée": software["installee"],
                "Version disponible": software["disponible"] or "Inconnue",
                "État": status,
                "Priorité": priority["niveau"],
                "Motif": priority["raison"],
                "Source": software["source"],
                "Vérifiable": "Oui" if software["verifiable"] else "Non"
            })

    print(f"[OK] Export CSV créé : {output_path}")
