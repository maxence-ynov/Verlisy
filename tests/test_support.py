
from core.support_checker import get_os_support


date_support = get_os_support("Ubuntu", "24.04")

print("\n--- VÉRIFICATION DU SUPPORT ---")

if date_support:
    print("Système : Ubuntu 24.04")
    print("Fin du support standard :", date_support)
else:
    print("Date de fin de support indisponible.")
