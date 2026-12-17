import json
import re
import unicodedata
import requests

from pathlib import Path
from datetime import datetime, timedelta, timezone


# ============================================================
# CONFIGURATION
# ============================================================

API_URL = "https://endoflife.date/api/v1/products"

CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "cache"

CACHE_DURATION = timedelta(hours=24)

REQUEST_TIMEOUT = (3, 10)


# ============================================================
# GESTION DU CACHE
# ============================================================

def load_cache(product):
    """
    Charge les données du cache si elles existent.
    Retourne les données et leur date de récupération.
    """

    cache_file = CACHE_DIR / f"{product}.json"

    if not cache_file.is_file():
        return None

    try:
        with cache_file.open("r", encoding="utf-8") as file:
            cached_data = json.load(file)

        fetched_at = datetime.fromisoformat(
            cached_data["fetched_at"]
        )

        product_data = cached_data["data"]

        if (
            not isinstance(product_data, dict)
            or not isinstance(product_data.get("releases"), list)
        ):
            return None

        return fetched_at, product_data

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        json.JSONDecodeError
    ):
        print("[CACHE] Cache invalide ou illisible.")
        return None


def save_cache(product, data):
    """
    Enregistre les données récupérées depuis l'API.
    """

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    cache_file = CACHE_DIR / f"{product}.json"

    cached_data = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "data": data
    }

    with cache_file.open("w", encoding="utf-8") as file:
        json.dump(
            cached_data,
            file,
            indent=4,
            ensure_ascii=False
        )


# ============================================================
# RÉCUPÉRATION DES DONNÉES API
# ============================================================

def get_product_data(product):
    """
    Récupère les informations d'un produit depuis endoflife.date.

    Utilise le cache pendant 24 heures.
    En cas d'erreur réseau, utilise le dernier cache disponible.
    """

    cached_result = load_cache(product)

    if cached_result is not None:

        cached_date, cached_data = cached_result

        age = datetime.now(timezone.utc) - cached_date

        if age < CACHE_DURATION:
            print("[CACHE] Données réutilisées.")
            return cached_data

    url = f"{API_URL}/{product}/"

    try:

        response = requests.get(
            url,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        api_response = response.json()

        if (
            not isinstance(api_response, dict)
            or not isinstance(api_response.get("result"), dict)
        ):
            raise ValueError(
                "Format de réponse API inattendu."
            )

        product_data = api_response["result"]

        if not isinstance(product_data.get("releases"), list):
            raise ValueError(
                "Liste des versions absente de la réponse API."
            )

        save_cache(product, product_data)

        print("[API] Données récupérées avec succès.")

        return product_data

    except (
        requests.RequestException,
        ValueError
    ) as error:

        print(f"[INFO] API indisponible : {error}")

        # Utilisation du cache même s'il est ancien
        if cached_result is not None:

            print(
                "[CACHE] Utilisation des dernières données "
                "disponibles malgré leur ancienneté."
            )

            return cached_result[1]

        print("[INFO] Aucune donnée en cache disponible.")

        return None


# ============================================================
# RECHERCHE D'UNE VERSION
# ============================================================

def find_release(product_data, version):
    """
    Recherche une version précise dans les releases de l'API.
    """

    if not product_data:
        return None

    releases = product_data.get("releases", [])

    for release in releases:

        if not isinstance(release, dict):
            continue

        release_name = release.get("name")

        if (
            isinstance(release_name, str)
            and release_name.lower() == version.lower()
        ):
            return release

    return None


# ============================================================
# IDENTIFICATION DES CYCLES WINDOWS
# ============================================================

def remove_accents(text):
    """
    Exemple : "éducation" devient "education".
    """

    decomposed = unicodedata.normalize("NFKD", text)

    return "".join(
        char for char in decomposed
        if not unicodedata.combining(char)
    )


def get_windows_cycle(os_name, os_version):
    """
    Convertit le nom et la version de Windows en identifiant
    de cycle utilisé par endoflife.date.
    """

    # Windows fournit le nom de l'édition dans la langue
    # du système (français ou anglais ici).
    name = remove_accents(os_name.lower())
    version = os_version.strip().lower()

    # Windows 11
    if "windows 11" in name:

        # "Pro" est testé en premier : "Pro Education" suit
        # le calendrier des éditions Home et Pro.
        if re.search(r"\b(pro|professionnel|home|famille)\b", name):
            edition = "w"

        elif re.search(r"\b(enterprise|entreprise|education)\b", name):
            edition = "e"

        else:
            print(
                "[INFO] Édition Windows 11 non identifiée."
            )
            return None

        if not re.fullmatch(r"\d{2}h\d", version):
            print(
                f"[INFO] Version Windows 11 non reconnue : {version}"
            )
            return None

        return f"11-{version}-{edition}"

    # Windows 10
    if "windows 10" in name:

        if not re.fullmatch(r"\d{2}h\d", version):
            print(
                f"[INFO] Version Windows 10 non reconnue : {version}"
            )
            return None

        return f"10-{version}"

    print(
        f"[INFO] Version Windows non prise en charge : {os_name}"
    )

    return None


# ============================================================
# NORMALISATION DE LA VERSION UBUNTU
# ============================================================

def normalize_ubuntu_version(os_version):
    """
    Récupère la version majeure et mineure d'Ubuntu.

    Exemple :
    24.04.3 devient 24.04.
    """

    match = re.match(
        r"^(\d{2}\.\d{2})",
        os_version.strip()
    )

    if match:
        return match.group(1)

    return None


# ============================================================
# VÉRIFICATION DE LA FIN DU SUPPORT
# ============================================================

def get_os_support(os_name, os_version):
    """
    Récupère la date de fin du support standard de l'OS.

    Systèmes pris en charge :
    - Ubuntu
    - Windows 10
    - Windows 11

    Retourne une date ou None si elle est indisponible.
    """

    name = os_name.lower()

    # --------------------------------------------------------
    # UBUNTU
    # --------------------------------------------------------

    if "ubuntu" in name:

        product = "ubuntu"

        release_name = normalize_ubuntu_version(
            os_version
        )

        if release_name is None:
            print(
                f"[INFO] Version Ubuntu non reconnue : {os_version}"
            )
            return None

    # --------------------------------------------------------
    # WINDOWS
    # --------------------------------------------------------

    elif "windows" in name:

        product = "windows"

        release_name = get_windows_cycle(
            os_name,
            os_version
        )

        if release_name is None:
            return None

    # --------------------------------------------------------
    # AUTRES SYSTÈMES
    # --------------------------------------------------------

    else:

        print(
            f"[INFO] OS non pris en charge : {os_name}"
        )

        return None

    # --------------------------------------------------------
    # RÉCUPÉRATION DES DONNÉES
    # --------------------------------------------------------

    product_data = get_product_data(product)

    if product_data is None:
        return None

    release = find_release(
        product_data,
        release_name
    )

    if release is None:

        print(
            f"[INFO] Version introuvable : "
            f"{os_name} {os_version} ({release_name})"
        )

        return None

    support_date = release.get("eolFrom")

    if not support_date:
        print(
            "[INFO] Date de fin du support standard indisponible."
        )
        return None

    return support_date