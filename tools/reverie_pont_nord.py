#!/usr/bin/env python3
"""Pont nord de Réverie : bords nets, plus de pixels d'eau cuits dans les planches, ombre sur l'eau.

Les planches du pont (colonnes 93..98, lignes 33..80, calque 6) venaient de
`Reverie_Geo_14_Paysages_composites` (56..61 × 131..138). Dans cette banque, deux planches sur cinq
avaient des pixels d'eau bleue figés sur le bord droit (qui ne suivent pas l'animation de l'eau :
encoche bleue statique) et le bord droit n'avait ni la même arête que le bord gauche ni de
silhouette régulière. Nouvelle banque `Destiny_Reverie_Pont_Nord` : même motif de planches, bord
droit retourné depuis le bord gauche, pixels d'eau retirés ; une ombre translucide de 3 pixels est
posée sur l'eau le long du bord est (colonne 99, lignes 36..77).

`annuler(layers)` rétablit exactement les cases d'origine, pour les tests historiques.
"""
from __future__ import annotations
import copy, gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTE = ROOT / 'tools/reverie_pont_nord.json.gz'
CALQUE = 6
COL0, COL1, LIG0, LIG1 = 93, 98, 33, 80
OMBRE_COL, OMBRE_LIG0, OMBRE_LIG1 = 99, 36, 77
ANCIENNE = 'Reverie_Geo_14_Paysages_composites'
BANQUE = 'Destiny_Reverie_Pont_Nord'


def charger() -> dict:
    return json.loads(gzip.decompress(MANIFESTE.read_bytes()))


def annuler(layers: list, donnees: dict | None = None) -> list:
    donnees = donnees or charger()
    for x, y, cellule in donnees['cellules']:
        layers[CALQUE]['Tiles'][x][y] = copy.deepcopy(cellule)
    return layers
