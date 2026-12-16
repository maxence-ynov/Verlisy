# Verlisy

Verlisy fait l'inventaire des logiciels d'un PC Windows ou Linux et indique ceux qui ne sont pas à jour. Il donne aussi la date de fin de support du système d'exploitation.

Projet réalisé en 12 h pendant le hackathon « Automatise ta flemme » (Ynov Lille, B2 cybersécurité).

## Pourquoi

Un logiciel pas à jour est une des premières portes d'entrée pour un attaquant, mais personne ne vérifie ses logiciels un par un. Avec Verlisy, une seule commande suffit.

## Comment ça marche

1. `main.py` **détecte le système** et lance le bon collecteur : `winget` sur Windows, `apt` sur Linux.
2. Le collecteur produit un **JSON au même format** sur les deux systèmes.
3. `main.py` vérifie ce JSON, cherche la **fin de support** du système sur endoflife.date (avec un cache de 24 h), calcule les **priorités**, affiche le rapport et l'exporte en CSV.

Chaque logiciel est classé **à jour**, **mise à jour disponible**, **géré par le système** (applis du Microsoft Store) ou **non vérifiable**. L'outil ne dit jamais « à jour » s'il ne peut pas le prouver.

Chaque mise à jour reçoit une priorité : **Critique** (mise à jour de sécurité), **Haute** (logiciel sensible), **Moyenne**, **À qualifier** (nature de la mise à jour inconnue), **À surveiller** (logiciel non vérifiable) ou **Aucune**.

## Installation

```bash
git clone https://github.com/maxence-ynov/Verlisy.git
cd Verlisy
python -m pip install -r requirements.txt
```

**Windows** (sans droits admin) :

```powershell
Install-Module Microsoft.WinGet.Client -Scope CurrentUser
```

**Linux** (Ubuntu ou Debian) :

```bash
sudo apt install python3 python3-apt
```

## Utilisation

```bash
python main.py      # Windows
python3 main.py     # Linux
```

Le rapport s'affiche dans le terminal. L'inventaire est aussi exporté dans `output/inventaire_verlisy.csv` (séparateur `;`, s'ouvre directement dans Excel).

Sur Linux, utilisez le Python du système : le collecteur a besoin de `python3-apt`, qui n'est pas disponible dans un environnement virtuel.

## Sécurité

- L'outil ne fait que **lire** : il n'installe et ne modifie rien.
- **Pas besoin d'être admin** pour l'analyse.
- La liste des logiciels n'est **envoyée nulle part** : seul le système d'exploitation sert à interroger endoflife.date.
- L'inventaire est une donnée sensible : le dossier `output/` est exclu de Git.

## Limites

- Les mises à jour de Windows lui-même (Windows Update) ne sont pas vérifiées.
- Certains logiciels installés à la main ne sont pas reconnus par winget : ils sont signalés comme « non vérifiables ».
- Sur Linux, seuls les paquets apt sont pris en compte.
- Une mise à jour disponible ne veut pas dire qu'il y a une faille : Verlisy aide à prioriser, ce n'est pas un scanner de vulnérabilités.

## Équipe

- Matheo : collecteur Windows
- Karl-Emmanuel Aby : Programme principal
- Maxence Marchand : collecteur Linux 