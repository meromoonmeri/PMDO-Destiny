#!/usr/bin/env python3
"""Collisions des allées du Marché noir (défilé ; les lacets sont retirés en 1.0.0).

Les grilles ont été dérivées du rendu dessiné (luminance des cases 8x8,
seuil + composante connectée depuis l'entrée) : le couloir marchable suit
le sentier peint, sans déborder sur les rochers comme l'ancienne bande
rectangulaire. On verrouille : Bounds sérialisés, cases des marqueurs et
des PNJ libres, patrouilles sur cases libres, traversée complète du joueur
(boîte 16x16) d'une extrémité à l'autre, bouches des passages atteignables.
"""
import copy
import json
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUND = ROOT / 'game/Data/Ground'


def boitier(obstacles, x, y):
    """Vrai si la boîte joueur 16x16 en (x,y) px ne recouvre que des cases libres."""
    return all(obstacles[gx][gy]['Tags'] == 0
               for gx in range(x // 8, (x + 15) // 8 + 1)
               for gy in range(y // 8, (y + 15) // 8 + 1))


def cases_libres(obstacles, px, py):
    return all(obstacles[gx][gy]['Tags'] == 0
               for gx in range(px // 8, (px + 15) // 8 + 1)
               for gy in range(py // 8, (py + 15) // 8 + 1))


def visite(obstacles, start):
    width, height = len(obstacles) * 8, len(obstacles[0]) * 8
    seen = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            p = (x + dx, y + dy)
            if p in seen or not (0 <= p[0] <= width - 16 and 0 <= p[1] <= height - 16):
                continue
            if boitier(obstacles, p[0], p[1]):
                seen.add(p)
                queue.append(p)
    return seen


def segment_cases(pa, pb):
    cases = set()
    n = max(abs(pb[0] - pa[0]), abs(pb[1] - pa[1])) // 4 + 1
    for i in range(n + 1):
        x = pa[0] + (pb[0] - pa[0]) * i // max(n, 1)
        y = pa[1] + (pb[1] - pa[1]) * i // max(n, 1)
        cases.add((x // 8, y // 8))
    return cases


def verifier(nom, entree, retour, pnj, segments, bouches, grille_ouverte=False):
    obj = json.loads((GROUND / f'{nom}.rsground').read_text(encoding='utf-8-sig'))['Object']
    obstacles = obj['obstacles']
    if grille_ouverte:
        # Grille du défilé rouverte par la cinématique (SetObstacle) : la
        # traversée complète se vérifie dans cet état (gx19-28, gy4-10 libérés).
        obstacles = copy.deepcopy(obstacles)
        for gx in range(19, 29):
            for gy in range(4, 11):
                obstacles[gx][gy]['Tags'] = 0
    for gx, colonne in enumerate(obstacles):
        for gy, cell in enumerate(colonne):
            assert cell.get('Bounds') == {'X': gx * 8, 'Y': gy * 8, 'Width': 8, 'Height': 8}, (nom, gx, gy)
            assert cell.get('Tags') in (0, 1), (nom, gx, gy)
    # Marqueurs et PNJ (y compris les extrémités de patrouille) sur cases libres.
    for px, py in [entree, retour] + list(pnj):
        assert cases_libres(obstacles, px, py), (nom, 'case bloquée sous', (px, py))
    # Les trajets de patrouille restent sur des cases libres.
    for pa, pb in segments:
        for gx, gy in segment_cases(pa, pb):
            assert obstacles[gx][gy]['Tags'] == 0, (nom, 'patrouille sur obstacle', (gx, gy))
    assert boitier(obstacles, *entree) and boitier(obstacles, *retour), nom
    seen = visite(obstacles, entree)
    assert retour in seen, f'{nom}: retour inaccessible depuis l’entrée'
    for positions, etiquette in bouches:
        assert any(p in seen for p in positions), f'{nom}: bouche {etiquette} inaccessible'


def test_allees():
    # Défilé 1.0.0 (384x576) : entrée sud (200,528) -> retour nord via la
    # grille rouverte par la cinématique ; gardes devant la grille. Le
    # marqueur retour est en (180,40), hors du pas de 8 px depuis l'entrée :
    # on vérifie le point de pas adjacent (184,40), dans la même zone libre.
    verifier(
        'reverie_defile', entree=(200, 528), retour=(184, 40),
        pnj=[(160, 104), (184, 104), (208, 104)],
        segments=[((160, 104), (160, 104)), ((184, 104), (184, 104)), ((208, 104), (208, 104))],
        bouches=[
            ([(x, 544) for x in (184, 192, 200, 208)], 'sud (Passage0)'),
            ([(184, 40)], 'nord grille ouverte (Passage1)'),
        ], grille_ouverte=True)


if __name__ == '__main__':
    test_allees()
    print('OK : allées traversables de bout en bout, PNJ et patrouilles sur cases libres.')
