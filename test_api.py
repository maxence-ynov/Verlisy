
from core.support_checker import get_product_data


try:
    ubuntu = get_product_data("ubuntu")

    print("\n--- INFORMATIONS UBUNTU ---")
    print("Produit :", ubuntu["label"])
    print("Nombre de versions :", len(ubuntu["releases"]))

    print("\nVersions disponibles :")

    for release in ubuntu["releases"][:5]:
        print(
            release["name"],
            "| Fin de support :",
            release["eolFrom"]
        )

except Exception as error:
    print("Impossible de récupérer les données :", error)
