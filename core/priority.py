
def get_software_priority(software):
    """
    Détermine le niveau de priorité d'un logiciel.
    """

    # Cas 1 : logiciel impossible à vérifier
    if not software["verifiable"]:
        return {
            "niveau": "À surveiller",
            "raison": "Logiciel non vérifiable"
        }

    # Cas 2 : état des mises à jour inconnu
    if software["a_jour"] is None:
        return {
            "niveau": "À surveiller",
            "raison": "État des mises à jour inconnu"
        }

    # Cas 3 : logiciel déjà à jour
    if software["a_jour"] is True:
        return {
            "niveau": "Aucune",
            "raison": "Aucune mise à jour en attente"
        }

    # Cas 4 : mise à jour de sécurité disponible
    if software["securite"] is True:
        return {
            "niveau": "Critique",
            "raison": "Mise à jour de sécurité disponible"
        }

    # Cas 5 : mise à jour disponible, mais nature inconnue
    if software["securite"] is None:
        return {
            "niveau": "À qualifier",
            "raison": "Nature de la mise à jour inconnue"
        }

    # Cas 6 : mise à jour classique
    return {
        "niveau": "Moyenne",
        "raison": "Mise à jour disponible"
    }
