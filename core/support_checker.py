
import json
import requests

from pathlib import Path
from datetime import datetime, timedelta, timezone


API_URL = "https://endoflife.date/api/v1/products"

CACHE_DIR = Path("data/cache")
CACHE_DURATION = timedelta(hours=24)


def get_product_data(product):
    """
    Récupère les informations d'un produit
    depuis endoflife.date avec un cache local.
    """

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    cache_file = CACHE_DIR / f"{product}.json"

    # 1. Vérifier si des données sont déjà en cache
    if cache_file.exists():

        try:
            with cache_file.open("r", encoding="utf-8") as file:
                cached_data = json.load(file)

            cached_date = datetime.fromisoformat(
                cached_data["fetched_at"]
            )

            if datetime.now(timezone.utc) - cached_date < CACHE_DURATION:
                print("[CACHE] Données réutilisées.")
                return cached_data["data"]

        except (ValueError, KeyError, json.JSONDecodeError):
            print("[CACHE] Cache invalide, nouvelle requête.")

    # 2. Interroger l'API en HTTPS
    url = f"{API_URL}/{product}/"

    try:
        response = requests.get(
            url,
            timeout=(3, 10)
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict) or not isinstance(data.get("result"), dict):
            raise ValueError("Format de réponse API inattendu.")

        # 3. Enregistrer les données dans le cache
        cached_data = {
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "data": data["result"]
        }

        with cache_file.open("w", encoding="utf-8") as file:
            json.dump(
                cached_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("[API] Données récupérées avec succès.")

        return data["result"]

    except requests.RequestException as error:
        print(f"[ERREUR API] {error}")
        raise


def find_release(product_data, version):
    """
    Recherche une version précise dans les données de l'API.
    """

    releases = product_data.get("releases", [])

    for release in releases:
        if release.get("name") == version:
            return release

    return None


def get_os_support(os_name, os_version):
    """
    Recherche la date de fin de support d'un OS.
    """

    # Association entre le nom de l'OS et le produit API
    products = {
        "ubuntu": "ubuntu"
    }

    product = products.get(os_name.lower())

    if product is None:
        print(f"[INFO] OS non pris en charge : {os_name}")
        return None

    # Récupération des données de l'API
    product_data = get_product_data(product)

    # Recherche de la version correspondante
    release = find_release(product_data, os_version)

    if release is None:
        print(f"[INFO] Version introuvable : {os_name} {os_version}")
        return None

    # Récupération de la date de fin de support standard
    return release.get("eolFrom")
