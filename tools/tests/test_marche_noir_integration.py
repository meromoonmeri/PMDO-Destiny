#!/usr/bin/env python3
"""Contrôles de l'intégration meublée v1 du Marché noir (voir le dossier
artwork/reverie-marche-noir/version-integree-meublee-v1/). Ne remplace pas
l'essai dans PMDO ; le ground runtime actuel n'est pas modifié par ce lot.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERIFIEUR = (ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1"
             / "verifier_integration.py")


def test_integration_meublee_v1():
    spec = importlib.util.spec_from_file_location("verifier_marche_integration", VERIFIEUR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    erreurs = module.verifier()
    assert erreurs == [], "\n".join(erreurs)


if __name__ == "__main__":
    test_integration_meublee_v1()
    print("OK : intégration Marché noir v1 (contrôle statique uniquement).")
