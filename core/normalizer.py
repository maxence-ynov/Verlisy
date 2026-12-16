
import json

from pathlib import Path


# ============================================================
# 1. CHARGEMENT D'UN RAPPORT JSON
# ============================================================

def load_report(file_path):
    """
    Charge un rapport JSON depuis un fichier.

    utf-8-sig permet de gérer les fichiers JSON
    contenant éventuellement un BOM UTF-8.
    """

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Fichier de rapport introuvable : {path}"
        )

    try:
        with path.open("r", encoding="utf-8-sig") as file:
            data = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Le fichier JSON est invalide : {error}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError(
            "Le rapport doit être un objet JSON."
        )

    return data


# ============================================================
# 2. VALIDATION D'UN RAPPORT
# ============================================================

def validate_report(data):
    """
    Vérifie la structure et les types des données reçues
    depuis un collecteur Windows ou Linux.
    """

    if not isinstance(data, dict):
        raise ValueError(
            "Le rapport doit être un dictionnaire."
        )

    # --------------------------------------------------------
    # INFORMATIONS GÉNÉRALES
    # --------------------------------------------------------

    required_fields = [
        "machine",
        "os",
        "logiciels",
        "non_verifiables"
    ]

    for field in required_fields:
        if field not in data:
            raise ValueError(
                f"Champ obligatoire manquant : {field}"
            )

    if not isinstance(data["machine"], str) or not data["machine"].strip():
        raise ValueError(
            "Le nom de la machine doit être une chaîne non vide."
        )

    # --------------------------------------------------------
    # INFORMATIONS DU SYSTÈME
    # --------------------------------------------------------

    os_data = data["os"]

    if not isinstance(os_data, dict):
        raise ValueError(
            "Le champ 'os' doit être un objet JSON."
        )

    for field in ["nom", "version"]:

        if field not in os_data:
            raise ValueError(
                f"Information système manquante : {field}"
            )

        if not isinstance(os_data[field], str) or not os_data[field].strip():
            raise ValueError(
                f"Le champ os.{field} doit être une chaîne non vide."
            )

    # La date de fin de support est ajoutée après la validation
    # par main.py. Elle reste donc facultative.
    if "fin_support" in os_data:

        support_date = os_data["fin_support"]

        if support_date is not None and not isinstance(support_date, str):
            raise ValueError(
                "Le champ os.fin_support doit être une chaîne ou null."
            )

    # --------------------------------------------------------
    # LOGICIELS
    # --------------------------------------------------------

    logiciels = data["logiciels"]

    if not isinstance(logiciels, list):
        raise ValueError(
            "Le champ 'logiciels' doit être une liste."
        )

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

    non_verifiables_detectes = []

    for index, software in enumerate(logiciels):

        prefix = f"Logiciel numéro {index + 1}"

        if not isinstance(software, dict):
            raise ValueError(
                f"{prefix} : les données doivent être un objet JSON."
            )

        # Vérification des champs obligatoires
        for field in software_fields:

            if field not in software:
                raise ValueError(
                    f"{prefix} : champ manquant '{field}'."
                )

        # Nom du logiciel
        if not isinstance(software["nom"], str) or not software["nom"].strip():
            raise ValueError(
                f"{prefix} : nom du logiciel invalide."
            )

        # Version installée
        if (
            software["installee"] is not None
            and not isinstance(software["installee"], str)
        ):
            raise ValueError(
                f"{prefix} : version installée invalide."
            )

        # Version disponible
        if (
            software["disponible"] is not None
            and not isinstance(software["disponible"], str)
        ):
            raise ValueError(
                f"{prefix} : version disponible invalide."
            )

        # État de mise à jour
        if software["a_jour"] is not None and not isinstance(
            software["a_jour"], bool
        ):
            raise ValueError(
                f"{prefix} : 'a_jour' doit être un booléen ou null."
            )

        # Nature de la mise à jour
        if software["securite"] is not None and not isinstance(
            software["securite"], bool
        ):
            raise ValueError(
                f"{prefix} : 'securite' doit être un booléen ou null."
            )

        # Source du logiciel
        if not isinstance(software["source"], str):
            raise ValueError(
                f"{prefix} : la source doit être une chaîne."
            )

        # Vérifiabilité
        if not isinstance(software["verifiable"], bool):
            raise ValueError(
                f"{prefix} : 'verifiable' doit être un booléen."
            )

        # Raison de non-vérifiabilité
        if (
            software["raison"] is not None
            and not isinstance(software["raison"], str)
        ):
            raise ValueError(
                f"{prefix} : 'raison' doit être une chaîne ou null."
            )

        if not software["verifiable"]:
            non_verifiables_detectes.append(
                software["nom"]
            )

    # --------------------------------------------------------
    # COHÉRENCE DES LOGICIELS NON VÉRIFIABLES
    # --------------------------------------------------------

    non_verifiables = data["non_verifiables"]

    if not isinstance(non_verifiables, list):
        raise ValueError(
            "Le champ 'non_verifiables' doit être une liste."
        )

    for name in non_verifiables:

        if not isinstance(name, str):
            raise ValueError(
                "Chaque élément de 'non_verifiables' doit être une chaîne."
            )

    if non_verifiables != non_verifiables_detectes:
        raise ValueError(
            "Incohérence entre les logiciels marqués "
            "non vérifiables et la liste 'non_verifiables'."
        )

    # --------------------------------------------------------
    # LOGICIELS GÉRÉS PAR LE SYSTÈME
    # --------------------------------------------------------

    geres_par_systeme = data.get("geres_par_systeme", 0)

    if (
        not isinstance(geres_par_systeme, int)
        or isinstance(geres_par_systeme, bool)
        or geres_par_systeme < 0
    ):
        raise ValueError(
            "'geres_par_systeme' doit être un entier positif ou nul."
        )

    # Normalisation de la valeur facultative
    data["geres_par_systeme"] = geres_par_systeme

    return True


# ============================================================
# 3. CHARGEMENT DE PLUSIEURS RAPPORTS
# ============================================================

def load_reports_from_directory(directory="input"):
    """
    Charge et valide tous les rapports JSON présents
    dans un dossier.

    Retourne une liste de rapports valides.
    """

    input_directory = Path(directory)

    if not input_directory.is_dir():
        raise FileNotFoundError(
            f"Dossier de rapports introuvable : {input_directory}"
        )

    report_files = sorted(input_directory.glob("*.json"))

    reports = []

    for report_file in report_files:

        print(f"[INFO] Chargement du rapport : {report_file.name}")

        data = load_report(report_file)

        validate_report(data)

        reports.append(data)

    return reports

