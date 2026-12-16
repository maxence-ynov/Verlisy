
SENSITIVE_SOFTWARE = [
    "google chrome",
    "chrome",
    "mozilla firefox",
    "firefox",
    "microsoft edge",
    "edge",
    "brave",
    "openvpn",
    "wireguard",
    "forticlient",
    "globalprotect",
    "cisco secure client",
    "anyconnect",
    "git",
]


def is_sensitive_software(software_name):
    """
    Vérifie si le logiciel appartient à la liste
    des logiciels considérés comme sensibles.
    """
    name = software_name.lower().strip()

    for sensitive_name in SENSITIVE_SOFTWARE:
        if (
            name == sensitive_name
            or name.startswith(sensitive_name + " ")
            or name.startswith(sensitive_name + "-")
        ):
            return True

    return False


def get_software_priority(software):
    """
    Détermine la priorité d'un logiciel
    en fonction de son état et de sa sensibilité.
    """

    if not software["verifiable"]:
        return {
            "niveau": "À surveiller",
            "raison": "Logiciel non vérifiable"
        }

    if software["a_jour"] is None:
        return {
            "niveau": "À surveiller",
            "raison": "État des mises à jour inconnu"
        }

    if software["a_jour"] is True:
        return {
            "niveau": "Aucune",
            "raison": "Aucune mise à jour en attente"
        }

    if software["securite"] is True:
        return {
            "niveau": "Critique",
            "raison": "Mise à jour de sécurité disponible"
        }

    if is_sensitive_software(software["nom"]):
        return {
            "niveau": "Haute",
            "raison": "Mise à jour disponible pour un logiciel sensible"
        }

    if software["securite"] is None:
        return {
            "niveau": "À qualifier",
            "raison": "Nature de la mise à jour inconnue"
        }

    return {
        "niveau": "Moyenne",
        "raison": "Mise à jour disponible"
    }
