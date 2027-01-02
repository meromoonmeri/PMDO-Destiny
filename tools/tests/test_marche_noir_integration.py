#!/usr/bin/env python3
"""Contrôles de la cuisson 8124 installée du Marché noir (grounds livrés
vérifiés contre le bake éditeur et l'init.lua des PNJ nommés). Ne remplace
pas l'essai dans PMDO ; les anciens candidats runtime v1 ne sont plus la
référence (voir verifier_integration.py).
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
    print("OK : cuisson 8124 installée du Marché noir (contrôle statique uniquement).")
