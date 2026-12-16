
from core.normalizer import load_report, validate_report
from core.support_checker import get_os_support
from core.report import display_inventory
from core.exporter import export_csv

def main():
    try:
        # 1. Charger le rapport JSON
        data = load_report("data/sample_report.json")

        # 2. Vérifier la structure du rapport
        validate_report(data)

        print("[OK] Rapport chargé.")
        print("[OK] Structure valide.")

        # 3. Récupérer les informations du système
        os_name = data["os"]["nom"]
        os_version = data["os"]["version"]

        print(f"\nSystème détecté : {os_name} {os_version}")

        # 4. Vérifier la date de fin de support
        support_date = get_os_support(os_name, os_version)

        if support_date:
            data["os"]["fin_support"] = support_date
            print(f"[OK] Fin du support standard : {support_date}")
        else:
            print("[INFO] Date de fin de support indisponible.")

        # 5. Afficher les informations du rapport
        print("\n--- RAPPORT ---")
        print(f"Machine : {data['machine']}")
        print(f"Système : {data['os']['nom']}")
        print(f"Version : {data['os']['version']}")
        print(f"Fin de support : {data['os'].get('fin_support') or 'Inconnue'}")
        print(f"Logiciels : {len(data['logiciels'])}") 
        display_inventory(data)
        export_csv(data)
        print(f"Non vérifiables : {data['non_verifiables']}")

    except (FileNotFoundError, ValueError) as error:
        print(f"[ERREUR] {error}")

    except Exception as error:
        print(f"[ERREUR INATTENDUE] {error}")


if __name__ == "__main__":
    main()
