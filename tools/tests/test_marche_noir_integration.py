#!/usr/bin/env python3
"""Contrôles des candidats d'intégration 8124 du Marché noir (voir le dossier
artwork/reverie-marche-noir/version-integree-meublee-v1/). Ne remplace pas
l'essai dans PMDO ; le runtime installé 1.0.0 est contrôlé par
tools/tests/test_marche_noir.py.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERIFIEUR = (ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1"
             / "verifier_integration_8124.py")


def test_integration_8124():
    spec = importlib.util.spec_from_file_location("verifieur_marche_8124", VERIFIEUR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    erreurs = module.verifier()
    assert erreurs == [], "\n".join(erreurs)


if __name__ == "__main__":
    test_integration_8124()
    print("OK : intégration Marché noir 8124 (contrôle statique uniquement).")
