
import json
from pathlib import Path


def load_report(file_path):
    """
    Charge un rapport JSON depuis un fichier.
    """

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Fichier introuvable : {path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"JSON invalide : {error}"
        ) from error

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
            raise ValueError(
                f"Champ obligatoire manquant : {field}"
            )

    # Vérification de la machine
    if not isinstance(data["machine"], str) or not data["machine"].strip():
        raise ValueError("Nom de machine invalide.")

    # Vérification du système d'exploitation
    if not isinstance(data["os"], dict):
        raise ValueError("Le champ os doit être un objet.")

    for field in ["nom", "version", "fin_support"]:
        if field not in data["os"]:
            raise ValueError(f"Information OS manquante : {field}")

    for field in ["nom", "version"]:
        if not isinstance(data["os"][field], str):
            raise ValueError(f"Le champ os.{field} doit être du texte.")

    if data["os"]["fin_support"] is not None and not isinstance(
        data["os"]["fin_support"], str
    ):
        raise ValueError("fin_support doit être une date ou null.")

    # Vérification des logiciels
    if not isinstance(data["logiciels"], list):
        raise ValueError("logiciels doit être une liste.")

    software_fields = [
        "nom",
        "installee",
        "disponible",
        "a_jour",
        "securite"
    ]

    for software in data["logiciels"]:

        if not isinstance(software, dict):
            raise ValueError("Un logiciel doit être un objet JSON.")

        for field in software_fields:
            if field not in software:
                raise ValueError(
                    f"Champ logiciel manquant : {field}"
                )

        for field in ["nom", "installee", "disponible"]:
            if not isinstance(software[field], str):
                raise ValueError(
                    f"{field} doit être une chaîne de caractères."
                )

        if not isinstance(software["a_jour"], bool):
            raise ValueError("a_jour doit être un booléen.")

        security = software["securite"]

        if security is not True and security is not False and security is not None:
            raise ValueError(
                "securite doit être true, false ou null."
            )

    # Vérification des logiciels non vérifiables
    count = data["non_verifiables"]

    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError(
            "non_verifiables doit être un entier positif ou nul."
        )

    return True
