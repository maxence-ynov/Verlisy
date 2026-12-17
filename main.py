import platform
import subprocess
import json
import sys

from pathlib import Path

from core.normalizer import load_report, validate_report
from core.support_checker import get_os_support
from core.report import display_inventory
from core.exporter import export_csv


# ============================================================
# 1. DÉTECTION DU SYSTÈME D'EXPLOITATION
# ============================================================

def detect_operating_system():
    """
    Détecte le système d'exploitation sur lequel Verlisy fonctionne.
    """

    system = platform.system()

    if system == "Windows":
        return "windows"

    elif system == "Linux":
        return "linux"

    else:
        raise OSError(
            f"Système d'exploitation non pris en charge : {system}"
        )


# ============================================================
# 2. LANCEMENT DES COLLECTEURS
# ============================================================

def run_collector():
    """
    Détecte l'OS, lance le collecteur correspondant
    et retourne les données collectées.
    """

    project_dir = Path(__file__).resolve().parent
    collectors_dir = project_dir / "collecteurs"

    system = detect_operating_system()

    # --------------------------------------------------------
    # COLLECTEUR WINDOWS
    # --------------------------------------------------------

    if system == "windows":

        script_path = collectors_dir / "windows.ps1"

        if not script_path.is_file():
            raise FileNotFoundError(
                f"Collecteur Windows introuvable : {script_path}"
            )

        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy", "Bypass",
                "-File", str(script_path)
            ],
            capture_output=True,
            check=True,
            timeout=120
        )

        try:
            json_output = result.stdout.decode("utf-8-sig")
            data = json.loads(json_output)

        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ValueError(
                f"Le collecteur Windows a produit un JSON invalide : {error}"
            ) from error

        if not isinstance(data, dict):
            raise ValueError(
                "Le collecteur Windows n'a pas retourné un objet JSON valide."
            )

    # --------------------------------------------------------
    # COLLECTEUR LINUX
    # --------------------------------------------------------

    elif system == "linux":

        script_path = collectors_dir / "linux.py"
        output_path = project_dir / "data" / "rapport_linux.json"

        if not script_path.is_file():
            raise FileNotFoundError(
                f"Collecteur Linux introuvable : {script_path}"
            )

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Supprime l'ancien rapport pour éviter de lire
        # accidentellement des données précédentes.
        if output_path.exists():
            output_path.unlink()

        subprocess.run(
            [
                "/usr/bin/python3",
                str(script_path),
                "--output",
                str(output_path)
            ],
            capture_output=True,
            text=True,
            check=True,
            cwd=project_dir,
            timeout=120
        )

        if not output_path.is_file():
            raise FileNotFoundError(
                "Le collecteur Linux n'a pas généré son fichier JSON."
            )

        data = load_report(output_path)

        if not isinstance(data, dict):
            raise ValueError(
                "Le collecteur Linux n'a pas retourné un objet JSON valide."
            )

    else:
        raise OSError("Système d'exploitation non pris en charge.")

    print(f"[OK] Collecteur {system} exécuté.")

    return data


# ============================================================
# 3. ANALYSE DU RAPPORT
# ============================================================

def main():

    try:

        # Lancement automatique du collecteur
        data = run_collector()

        # Vérification de la structure du rapport
        validate_report(data)

        print("[OK] Rapport collecté.")
        print("[OK] Structure JSON valide.")

        # ----------------------------------------------------
        # INFORMATIONS SUR LE SYSTÈME
        # ----------------------------------------------------

        os_name = data["os"]["nom"]
        os_version = data["os"]["version"]

        print(f"\nSystème détecté : {os_name} {os_version}")

        # ----------------------------------------------------
        # VÉRIFICATION DE LA FIN DU SUPPORT
        # ----------------------------------------------------

        support_date = get_os_support(os_name, os_version)

        if support_date:
            data["os"]["fin_support"] = support_date

            print(
                f"[OK] Fin du support standard : {support_date}"
            )

        else:
            data["os"]["fin_support"] = None

            print(
                "[INFO] Date de fin de support indisponible."
            )

        # ----------------------------------------------------
        # RÉSUMÉ DU RAPPORT
        # ----------------------------------------------------

        print("\n========== RAPPORT VERLISY ==========")

        print(f"Machine : {data['machine']}")
        print(f"Système : {data['os']['nom']}")
        print(f"Version : {data['os']['version']}")

        print(
            f"Fin du support standard : "
            f"{data['os'].get('fin_support') or 'Inconnue'}"
        )

        print(f"Logiciels détectés : {len(data['logiciels'])}")

        print("=====================================")

        # ----------------------------------------------------
        # AFFICHAGE DE L'INVENTAIRE
        # ----------------------------------------------------

        display_inventory(data)

        # ----------------------------------------------------
        # EXPORT CSV
        # ----------------------------------------------------

        export_csv(data)

        print("\n[OK] Analyse Verlisy terminée.")

        return 0

    # ========================================================
    # 4. GESTION DES ERREURS
    # ========================================================

    except subprocess.TimeoutExpired:

        print(
            "[ERREUR] Le collecteur a dépassé "
            "le délai maximal de 120 secondes."
        )

        return 1

    except subprocess.CalledProcessError as error:

        print("[ERREUR] Échec du lancement du collecteur.")

        if error.stderr:

            if isinstance(error.stderr, bytes):
                details = error.stderr.decode(
                    "utf-8-sig",
                    errors="replace"
                )
            else:
                details = error.stderr

            print(details)

        return 1

    except (FileNotFoundError, ValueError, OSError) as error:

        print(f"[ERREUR] {error}")

        return 1

    except Exception as error:

        print(f"[ERREUR INATTENDUE] {error}")

        return 1


# ============================================================
# 5. POINT D'ENTRÉE DU PROGRAMME
# ============================================================

if __name__ == "__main__":
    sys.exit(main())
