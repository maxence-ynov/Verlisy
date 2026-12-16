
#!/usr/bin/env python3
"""Verlisy : inventaire local des paquets APT."""

import argparse
import json
import platform
import socket
import sys
import tempfile

from pathlib import Path


# ============================================================
# 1. IDENTIFICATION DES MISES À JOUR DE SÉCURITÉ
# ============================================================

def est_depot_securite(origine):
    """Reconnaît les dépôts de sécurité officiels Ubuntu et Debian."""

    if not origine.trusted:
        return False

    if origine.origin in (
        "Ubuntu",
        "UbuntuESMApps",
        "UbuntuESM",
        "UbuntuESMInfra"
    ):
        return origine.archive.endswith("-security")

    if origine.origin == "Debian":
        return (
            origine.archive.endswith("-security")
            or origine.label == "Debian-Security"
        )

    return False


# ============================================================
# 2. CONSTRUCTION D'UN LOGICIEL NON VÉRIFIABLE
# ============================================================

def logiciel_non_verifiable(nom, installee, raison):
    """
    Construit une entrée standardisée lorsqu'une vérification
    de mise à jour est impossible.
    """

    return {
        "nom": nom,
        "installee": installee,
        "disponible": None,
        "a_jour": None,
        "securite": None,
        "source": "APT",
        "verifiable": False,
        "raison": raison
    }


# ============================================================
# 3. ANALYSE D'UN PAQUET
# ============================================================

def analyser_paquet(paquet, comparer_versions):
    """
    Analyse un paquet installé et retourne une entrée
    conforme au format JSON commun de Verlisy.
    """

    installee = paquet.installed.version
    candidate = paquet.candidate

    if candidate is None:
        return logiciel_non_verifiable(
            paquet.name,
            installee,
            "Aucune version candidate disponible dans APT"
        )

    if not candidate.downloadable:
        return logiciel_non_verifiable(
            paquet.name,
            installee,
            "Version candidate non téléchargeable"
        )

    disponible = candidate.version

    comparaison = comparer_versions(
        disponible,
        installee
    )

    if comparaison < 0:
        return logiciel_non_verifiable(
            paquet.name,
            installee,
            "Version candidate inférieure à la version installée"
        )

    mise_a_jour = comparaison > 0

    securite = mise_a_jour and any(
        est_depot_securite(origine)
        for origine in candidate.origins
    )

    return {
        "nom": paquet.name,
        "installee": installee,
        "disponible": disponible,
        "a_jour": not mise_a_jour,
        "securite": securite,
        "source": "APT",
        "verifiable": True,
        "raison": None
    }


# ============================================================
# 4. COLLECTE DE L'INVENTAIRE
# ============================================================

def collecter(cache, comparer_versions, os_info, machine):
    """
    Construit le rapport JSON commun à Verlisy.
    """

    logiciels = []
    non_verifiables = []

    for paquet in cache:

        if not paquet.is_installed:
            continue

        resultat = analyser_paquet(
            paquet,
            comparer_versions
        )

        logiciels.append(resultat)

        if not resultat["verifiable"]:
            non_verifiables.append(resultat["nom"])

    # Sécurité d'abord, puis mises à jour disponibles,
    # logiciels à jour, et enfin états non vérifiables.
    ordre_etat = {
        False: 0,
        True: 1,
        None: 2
    }

    logiciels.sort(
        key=lambda logiciel: (
            not (logiciel["securite"] is True),
            ordre_etat[logiciel["a_jour"]],
            logiciel["nom"].casefold(),
            logiciel["installee"] or ""
        )
    )

    return {
        "machine": machine,

        "os": {
            "nom": os_info.get("NAME", "Linux"),
            "version": os_info.get("VERSION_ID", "Inconnue"),
            "fin_support": None
        },

        "logiciels": logiciels,

        "non_verifiables": non_verifiables,

        "geres_par_systeme": 0
    }


# ============================================================
# 5. EXPORT DU RAPPORT JSON
# ============================================================

def exporter(rapport, destination):
    """
    Exporte le rapport JSON sans laisser un fichier partiel
    en cas d'erreur.
    """

    destination = Path(destination)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporaire = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=".verlisy-",
            suffix=".tmp",
            delete=False
        ) as fichier:

            temporaire = Path(fichier.name)

            json.dump(
                rapport,
                fichier,
                indent=2,
                ensure_ascii=False
            )

            fichier.write("\n")

        temporaire.replace(destination)

    finally:

        if temporaire is not None:
            temporaire.unlink(missing_ok=True)


# ============================================================
# 6. PROGRAMME PRINCIPAL
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Verlisy : collecteur Linux APT"
    )

    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=Path("report.json"),
        help="Chemin du rapport JSON"
    )

    args = parser.parse_args()

    # --------------------------------------------------------
    # Vérification du système
    # --------------------------------------------------------

    if platform.system() != "Linux":

        print(
            "Erreur : ce collecteur fonctionne sous Linux.",
            file=sys.stderr
        )

        return 1

    try:

        os_info = platform.freedesktop_os_release()

        if os_info.get("ID") not in ("ubuntu", "debian"):

            print(
                "Erreur : seuls Ubuntu et Debian sont pris en charge.",
                file=sys.stderr
            )

            return 1

        import apt
        import apt_pkg

    except ImportError:

        print(
            "Erreur : python3-apt absent. "
            "Installez-le avec sudo apt install python3-apt, "
            "puis utilisez /usr/bin/python3.",
            file=sys.stderr
        )

        return 1

    except OSError as erreur:

        print(
            f"Erreur de lecture du système : {erreur}",
            file=sys.stderr
        )

        return 1

    # --------------------------------------------------------
    # Initialisation APT
    # --------------------------------------------------------

    try:

        apt_pkg.init()

        listes = Path(
            apt_pkg.config.find_dir("Dir::State::lists")
        )

        if not any(
            fichier.is_file()
            for fichier in listes.glob("*_Packages*")
        ):

            print(
                "Erreur : aucun index APT local détecté. "
                "Exécutez sudo apt update avant la collecte.",
                file=sys.stderr
            )

            return 1

        print(
            "Analyse des paquets APT en cours...",
            file=sys.stderr
        )

        print(
            "Note : les résultats utilisent les index APT locaux. "
            "Actualisez-les au préalable pour un rapport récent.",
            file=sys.stderr
        )

        cache = apt.Cache(memonly=True)

        try:

            rapport = collecter(
                cache,
                apt_pkg.version_compare,
                os_info,
                socket.gethostname()
            )

        finally:

            cache.close()

        exporter(
            rapport,
            args.output
        )

    except (
        apt_pkg.Error,
        OSError,
        SystemError,
        ValueError
    ) as erreur:

        print(
            f"Échec de la collecte ou de l'export : {erreur}",
            file=sys.stderr
        )

        return 1

    # --------------------------------------------------------
    # Résumé de la collecte
    # --------------------------------------------------------

    logiciels = rapport["logiciels"]

    a_jour = sum(
        logiciel["a_jour"] is True
        for logiciel in logiciels
    )

    mises_a_jour = sum(
        logiciel["a_jour"] is False
        for logiciel in logiciels
    )

    securite = sum(
        logiciel["securite"] is True
        for logiciel in logiciels
    )

    print(f"\nMachine : {rapport['machine']}")

    print(
        f"Système : {rapport['os']['nom']} "
        f"{rapport['os']['version']}"
    )

    print(f"Paquets APT inventoriés : {len(logiciels)}")
    print(f"À jour : {a_jour}")
    print(f"À mettre à jour : {mises_a_jour}")

    print(
        f"Mises à jour de sécurité identifiées : {securite}"
    )

    print(
        f"Paquets non vérifiables : "
        f"{len(rapport['non_verifiables'])}"
    )

    print(
        f"Rapport : {args.output.resolve()}"
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
