"""Tests unitaires sur données simulées, sans modifier la machine."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

from collector_linux import analyser_paquet, collecter, exporter, est_depot_securite


def origine(archive="noble-updates", origin="Ubuntu", label="Ubuntu", trusted=True):
    return NS(archive=archive, origin=origin, label=label, trusted=trusted)


def paquet(nom="test", installee="1", disponible="2", origines=(),
           downloadable=True, installed=True):
    return NS(name=nom, is_installed=installed, installed=NS(version=installee),
              candidate=None if disponible is None else NS(
                  version=disponible, downloadable=downloadable, origins=origines))


def comparaison_test(a, b):
    # Simule uniquement des versions entières pour tester la logique.
    # Le vrai collecteur utilise apt_pkg.version_compare.
    return (int(a) > int(b)) - (int(a) < int(b))


class CollecteurTests(unittest.TestCase):
    def test_a_jour(self):
        r = analyser_paquet(paquet(disponible="1"), comparaison_test)
        self.assertTrue(r["a_jour"])
        self.assertFalse(r["securite"])

    def test_mise_a_jour(self):
        r = analyser_paquet(paquet(origines=[origine()]), comparaison_test)
        self.assertFalse(r["a_jour"])
        self.assertFalse(r["securite"])

    def test_securite_ubuntu(self):
        r = analyser_paquet(paquet(origines=[origine(), origine("noble-security")]), comparaison_test)
        self.assertTrue(r["securite"])

    def test_securite_debian(self):
        self.assertTrue(est_depot_securite(origine("stable-security", "Debian", "Debian-Security")))
        self.assertTrue(est_depot_securite(origine("oldstable", "Debian", "Debian-Security")))

    def test_depot_non_officiel(self):
        self.assertFalse(est_depot_securite(origine("test-security", "Tiers")))
        self.assertFalse(est_depot_securite(origine("noble-security", trusted=False)))

    def test_non_verifiables(self):
        for p in (paquet(disponible=None), paquet(downloadable=False), paquet(installee="3")):
            self.assertIsNone(analyser_paquet(p, comparaison_test))

    def test_rapport_tri_et_comptage(self):
        cache = [paquet("a-jour", disponible="1"), paquet("standard"),
                 paquet("securite", origines=[origine("noble-security")]),
                 paquet("inconnu", disponible=None), paquet("non-installe", installed=False)]
        r = collecter(cache, comparaison_test, {"NAME": "Ubuntu", "VERSION_ID": "24.04"}, "VM")
        self.assertEqual(list(r), ["machine", "os", "logiciels", "non_verifiables"])
        self.assertEqual(r["non_verifiables"], 1)
        self.assertEqual([p["nom"] for p in r["logiciels"]], ["securite", "standard", "a-jour"])
        self.assertIsNone(r["os"]["fin_support"])

    def test_export(self):
        rapport = collecter([], comparaison_test, {}, "VM")
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "rapport.json"
            exporter(rapport, chemin)
            self.assertEqual(json.loads(chemin.read_text()), rapport)
            self.assertEqual(list(Path(dossier).iterdir()), [chemin])

    def test_cache_vide(self):
        r = collecter([], comparaison_test, {}, "VM")
        self.assertEqual(r["logiciels"], [])
        self.assertEqual(r["non_verifiables"], 0)


if __name__ == "__main__":
    unittest.main()
