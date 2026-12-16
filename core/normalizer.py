
import json
from pathlib import Path


def load_report(file_path):
    """
    Charge un rapport JSON depuis un fichier.
    """

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    try:
        with path.open("r", encoding="utf-8-sig") as file:
            data = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(f"JSON invalide : {error}") from error

    return data


def validate_report(data):
    """
    Vérifie la structure du rapport JSON.
    """

    if not isinstance(data, dict):
        raise ValueError("Le rapport doit être un objet JSON.")

    required_fields = [
        "machine",
        "os",
        "logiciels",
        "non_verifiables"
    ]

    for field in required_fields:
        if field not in data:
            raise ValueError(f"Champ obligatoire manquant : {field}")

    # Vérification de la machine
    if not isinstance(data["machine"], str) or not data["machine"].strip():
        raise ValueError("Nom de machine invalide.")

    # Vérification du système d'exploitation
    os_data = data["os"]

    if not isinstance(os_data, dict):
        raise ValueError("Le champ os doit être un objet.")

    for field in ["nom", "version"]:
        if field not in os_data:
            raise ValueError(f"Information OS manquante : {field}")

        if not isinstance(os_data[field], str) or not os_data[field].strip():
            raise ValueError(f"Le champ os.{field} doit être du texte.")

    fin_support = os_data.get("fin_support")

    if fin_support is not None and not isinstance(fin_support, str):
        raise ValueError("fin_support doit être une date ou null.")

    # Vérification de la liste des logiciels
    if not isinstance(data["logiciels"], list):
        raise ValueError("logiciels doit être une liste.")

    software_fields = [
        "nom",
        "installee",
        "disponible",
        "a_jour",
        "securite",
        "source",
        "verifiable",
        "raison"
    ]

    noms_non_verifiables = []

    for software in data["logiciels"]:

        if not isinstance(software, dict):
            raise ValueError("Un logiciel doit être un objet JSON.")

        for field in software_fields:
            if field not in software:
                raise ValueError(f"Champ logiciel manquant : {field}")

        for field in ["nom", "installee", "source"]:
            if not isinstance(software[field], str) or not software[field].strip():
                raise ValueError(f"Le champ {field} est invalide.")

        if software["disponible"] is not None and not isinstance(
            software["disponible"], str
        ):
            raise ValueError("disponible doit être du texte ou null.")

        if software["a_jour"] is not None and not isinstance(
            software["a_jour"], bool
        ):
            raise ValueError("a_jour doit être true, false ou null.")

        if software["securite"] is not None and not isinstance(
            software["securite"], bool
        ):
            raise ValueError("securite doit être true, false ou null.")

        if not isinstance(software["verifiable"], bool):
            raise ValueError("verifiable doit être un booléen.")

        if software["raison"] is not None and not isinstance(
            software["raison"], str
        ):
            raise ValueError("raison doit être du texte ou null.")

        if software["verifiable"] is False:
            noms_non_verifiables.append(software["nom"])

            if not software["raison"]:
                raise ValueError(
                    f"Une raison est nécessaire pour {software['nom']}."
                )

    # Vérification de la liste des logiciels non vérifiables
    non_verifiables = data["non_verifiables"]

    if not isinstance(non_verifiables, list) or not all(
        isinstance(nom, str) for nom in non_verifiables
    ):
        raise ValueError("non_verifiables doit être une liste de noms.")

    if non_verifiables != noms_non_verifiables:
        raise ValueError(
            "La liste non_verifiables ne correspond pas "
            "aux logiciels marqués comme non vérifiables."
        )

    # Vérification des logiciels gérés par le système
    geres = data.get("geres_par_systeme", 0)

    if not isinstance(geres, int) or isinstance(geres, bool) or geres < 0:
        raise ValueError(
            "geres_par_systeme doit être un entier positif ou nul."
        )

    return True


def load_reports_from_directory(directory="input"):
    """
    Charge et valide tous les rapports JSON d'un dossier.
    """

    directory_path = Path(directory)

    if not directory_path.is_dir():
        raise FileNotFoundError(
            f"Le dossier est introuvable : {directory}"
        )

    report_files = sorted(directory_path.glob("*.json"))

    if not report_files:
        raise FileNotFoundError(
            f"Aucun rapport JSON trouvé dans {directory}"
        )

    reports = []

    for file_path in report_files:
        print(f"\n[CHARGEMENT] {file_path.name}")

        data = load_report(file_path)
        validate_report(data)

        reports.append(data)

        print(f"[OK] Rapport validé : {data['machine']}")

    return reports

