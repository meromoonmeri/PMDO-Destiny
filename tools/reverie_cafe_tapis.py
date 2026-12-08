#!/usr/bin/env python3
"""Tapis rouge de l'entrée du café de Réverie : plus rogné par les bases des piliers.

Le tapis (6×3 cases, tuiles `Reverie_Geo_08_Batiments_objets` 483..489 × 8..10) était posé
sur les deux dernières rangées du bâtiment : les bases de piliers, dessinées après lui dans
la même case, rognaient ses coins haut-gauche et haut-droit, et la tuile (489,8) n'existe pas
dans la banque (coin droit sans frange). Le tapis est descendu de deux rangées, sur l'herbe
devant les piliers ; le coin manquant reprend la tuile de frange (489,9) ; le caillou posé en
(136,173) passe en (137,173) pour ne plus être sous la frange.

`annuler(layers)` rétablit exactement les cases d'origine, pour les tests historiques.
"""
from __future__ import annotations
import copy, gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTE = ROOT / 'tools/reverie_cafe_tapis.json.gz'
CALQUE = 6
DECALAGE = 1
X0, X1, Y0, Y1 = 131, 136, 169, 171
SHEET = 'Reverie_Geo_08_Batiments_objets'


def charger() -> dict:
    return json.loads(gzip.decompress(MANIFESTE.read_bytes()))


def annuler(layers: list, donnees: dict | None = None) -> list:
    donnees = donnees or charger()
    for x, y, cellule in donnees['cellules']:
        layers[CALQUE]['Tiles'][x][y] = copy.deepcopy(cellule)
    return layers
