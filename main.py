
from core.normalizer import load_report, validate_report


def main():

    try:
        data = load_report("data/sample_report.json")

        validate_report(data)

        print("[OK] Rapport chargé.")
        print("[OK] Structure valide.")

        print(f"Machine : {data['machine']}")
        print(f"Système : {data['os']['nom']}")
        print(f"Logiciels : {len(data['logiciels'])}")
        print(f"Non vérifiables : {data['non_verifiables']}")

    except (FileNotFoundError, ValueError) as error:
        print(f"[ERREUR] {error}")


if __name__ == "__main__":
    main()
