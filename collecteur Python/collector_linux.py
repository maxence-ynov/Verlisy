#!/usr/bin/env python3
"""PATCH : inventaire APT local, sans installation ni accès réseau."""

import argparse
import json
import platform
import socket
import sys
import tempfile
from pathlib import Path


def est_depot_securite(origine):
    """Reconnaît les dépôts de sécurité officiels Ubuntu et Debian."""
    if not origine.trusted:
        return False
    if origine.origin in ("Ubuntu", "UbuntuESMApps", "UbuntuESM", "UbuntuESMInfra"):
        return origine.archive.endswith("-security")
    if origine.origin == "Debian":
        return (origine.archive.endswith("-security")
                or origine.label == "Debian-Security")
    return False


def analyser_paquet(paquet, comparer_versions):
    """Retourne une ligne de rapport, ou None si l'état est invérifiable."""
    candidate = paquet.candidate
    if candidate is None or not candidate.downloadable:
        return None

    installee = paquet.installed.version
    disponible = candidate.version
    comparaison = comparer_versions(disponible, installee)

    # Une version candidate inférieure n'est pas une mise à jour.
    # Le contrat ne prévoit pas ce cas : on le classe comme non vérifiable.
    if comparaison < 0:
        return None

    mise_a_jour = comparaison > 0
    securite = mise_a_jour and any(
        est_depot_securite(origine) for origine in candidate.origins
    )
    return {
        "nom": paquet.name,
        "installee": installee,
        "disponible": disponible,
        "a_jour": not mise_a_jour,
        "securite": securite,
    }


def collecter(cache, comparer_versions, os_info, machine):
    """Construit le JSON commun, indépendamment de l'affichage."""
    logiciels = []
    non_verifiables = 0

    for paquet in cache:
        if not paquet.is_installed:
            continue
        resultat = analyser_paquet(paquet, comparer_versions)
        if resultat is None:
            non_verifiables += 1
        else:
            logiciels.append(resultat)

    # Sécurité d'abord, puis autres mises à jour, puis paquets à jour.
    logiciels.sort(key=lambda p: (
        not p["securite"], p["a_jour"], p["nom"].casefold(), p["installee"]
    ))

    return {
        "machine": machine,
        "os": {
            "nom": os_info.get("NAME", "Linux"),
            "version": os_info.get("VERSION_ID", "Inconnue"),
            # Le module commun de fin de support complète cette valeur.
            "fin_support": None,
        },
        "logiciels": logiciels,
        "non_verifiables": non_verifiables,
    }


def exporter(rapport, destination):
    """Écrit le JSON sans laisser un rapport partiel en cas d'erreur."""
    destination = Path(destination)
    temporaire = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent,
            prefix=".patch-", suffix=".tmp", delete=False
        ) as fichier:
            temporaire = Path(fichier.name)
            json.dump(rapport, fichier, indent=2, ensure_ascii=False)
            fichier.write("\n")
        temporaire.replace(destination)
    finally:
        if temporaire is not None:
            temporaire.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="PATCH : collecteur Linux APT")
    parser.add_argument("--output", "-o", type=Path, default=Path("report.json"),
                        help="Chemin du rapport JSON (défaut : report.json)")
    args = parser.parse_args()

    if platform.system() != "Linux":
        print("Erreur : ce collecteur fonctionne sous Linux.", file=sys.stderr)
        return 1

    try:
        os_info = platform.freedesktop_os_release()
        if os_info.get("ID") not in ("ubuntu", "debian"):
            print("Erreur : seuls Ubuntu et Debian sont pris en charge.", file=sys.stderr)
            return 1
        import apt
        import apt_pkg
    except ImportError:
        print("Erreur : python3-apt absent. Installez-le avec sudo apt install python3-apt, "
              "puis utilisez /usr/bin/python3.", file=sys.stderr)
        return 1
    except OSError as erreur:
        print(f"Erreur de lecture du système : {erreur}", file=sys.stderr)
        return 1

    try:
        apt_pkg.init()
        listes = Path(apt_pkg.config.find_dir("Dir::State::lists"))
        if not any(p.is_file() for p in listes.glob("*_Packages*")):
            print("Erreur : aucun index APT local détecté. "
                  "Exécutez sudo apt update avant la collecte.", file=sys.stderr)
            return 1

        print("Analyse des paquets APT en cours...", file=sys.stderr)
        print("Note : les résultats utilisent les index APT locaux. "
              "Actualisez-les au préalable pour un rapport récent.", file=sys.stderr)
        cache = apt.Cache(memonly=True)
        try:
            rapport = collecter(cache, apt_pkg.version_compare, os_info, socket.gethostname())
        finally:
            cache.close()
        exporter(rapport, args.output)
    except (apt_pkg.Error, OSError, SystemError, ValueError) as erreur:
        print(f"Échec de la collecte ou de l'export : {erreur}", file=sys.stderr)
        return 1

    logiciels = rapport["logiciels"]
    a_jour = sum(p["a_jour"] for p in logiciels)
    securite = sum(p["securite"] for p in logiciels)
    print(f"\nMachine : {rapport['machine']}")
    print(f"Système : {rapport['os']['nom']} {rapport['os']['version']}")
    print(f"Paquets APT vérifiés : {len(logiciels)}")
    print(f"À jour : {a_jour}")
    print(f"À mettre à jour : {len(logiciels) - a_jour}")
    print(f"Dont mises à jour de sécurité identifiées : {securite}")
    print(f"Paquets APT non vérifiables : {rapport['non_verifiables']}")
    print(f"Rapport : {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
