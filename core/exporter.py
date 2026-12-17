import csv

from pathlib import Path
from core.priority import get_software_priority, sort_by_priority


# Chemin calculé depuis la racine du projet, pour que le CSV
# soit créé au même endroit quel que soit le dossier de lancement.
DEFAULT_OUTPUT = (
    Path(__file__).resolve().parent.parent
    / "output"
    / "inventaire_verlisy.csv"
)


def export_csv(data, output_path=DEFAULT_OUTPUT):
    """
    Exporte l'inventaire logiciel au format CSV.
    Crée automatiquement le dossier de destination
    s'il n'existe pas.
    """

    output_file = Path(output_path)

    # Création automatique du dossier parent
    output_file.parent.mkdir(parents=True, exist_ok=True)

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

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            delimiter=";"
        )

        writer.writeheader()

        for software in sort_by_priority(data["logiciels"]):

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

    print(f"[OK] Export CSV créé : {output_file}")