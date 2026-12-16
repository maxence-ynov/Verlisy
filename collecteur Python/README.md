# PATCH - Collecteur Linux

Module du projet PATCH permettant de recenser les paquets installés
sur Ubuntu et Debian et d'identifier les mises à jour disponibles.

Les données sont exportées dans un fichier JSON exploitable par
l'application PATCH.

## Prérequis

- Ubuntu ou Debian
- Python 3
- python3-apt

## Installation

```bash
sudo apt update
sudo apt install python3 python3-apt
```

## Utilisation

Depuis le dossier du collecteur :

```bash
/usr/bin/python3 collector_linux.py
```

Le fichier `report.json` est généré dans le dossier courant.

Il est également possible de modifier le nom du fichier de sortie :

```bash
/usr/bin/python3 collector_linux.py --output ubuntu.json
```

## Fonctionnement

Le collecteur récupère les informations suivantes :

- Nom de la machine
- Système d'exploitation et version
- Liste des paquets installés
- Versions installées et disponibles
- Mises à jour de sécurité identifiées
- Nombre de paquets non vérifiables

La collecte repose sur les informations disponibles localement dans
APT. Le script ne réalise aucune installation ni mise à jour.

## Tests

Lancer les tests unitaires :

```bash
/usr/bin/python3 -m unittest -v
```

Pour comparer les résultats du collecteur avec ceux d'APT :

```bash
apt list --upgradable
```

Les tests unitaires reposent sur des données simulées. Une validation
sur une machine Ubuntu ou Debian reste nécessaire.

## Limites

- Seuls les paquets APT sont pris en compte.
- Les résultats dépendent de la configuration et de la dernière
  actualisation des index APT.
- La détection des mises à jour de sécurité ne constitue pas un
  audit de vulnérabilités.
- La fin de support du système et l'intégration OSV ne sont pas
  encore implémentées.
- En cas d'échec du collecteur, vérifier que le rapport utilisé
  ne provient pas d'une ancienne exécution.