#!/usr/bin/env python3
"""Calque Fringe de Réverie : comme Metano Town, rien ne passe devant les personnages.

Dans le moteur, seul le calque `Fringe` est dessiné après les personnages. Les
masques d'herbe et de lisière y étaient posés ; ils sont maintenant rangés dans
les calques ordinaires 8 (Objects Over) ou 9 (Objects Over Anim, uniquement quand
la case y porte déjà une piste), à la suite des pistes existantes : l'ordre de
dessin des pixels hors personnages ne change pas.

`annuler(layers)` rétablit exactement l'état précédent, pour les tests historiques.
"""
from __future__ import annotations
import copy, gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTE = ROOT / 'tools/reverie_fringe_calques.json.gz'


def charger() -> dict:
    return json.loads(gzip.decompress(MANIFESTE.read_bytes()))


def annuler(layers: list, donnees: dict | None = None) -> list:
    """Remet les pistes déplacées dans Fringe (modifie `layers` sur place)."""
    donnees = donnees or charger()
    for x, y, cible, cellule in donnees['cellules']:
        n = len(cellule['Layers'])
        case = layers[cible]['Tiles'][x][y]
        if len(case['Layers']) == n:
            layers[cible]['Tiles'][x][y] = {}
        else:
            del case['Layers'][-n:]
        layers[10]['Tiles'][x][y] = copy.deepcopy(cellule)
    return layers
