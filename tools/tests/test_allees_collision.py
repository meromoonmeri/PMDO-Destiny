#!/usr/bin/env python3
"""Collisions des allées du Marché noir (défilé, lacets).

Les grilles ont été dérivées du rendu dessiné (luminance des cases 8x8,
seuil + composante connectée depuis l'entrée) : le couloir marchable suit
le sentier peint, sans déborder sur les rochers comme l'ancienne bande
rectangulaire. On verrouille : Bounds sérialisés, cases des marqueurs et
des PNJ libres, patrouilles sur cases libres, traversée complète du joueur
(boîte 16x16) d'une extrémité à l'autre, bouches des passages atteignables.
"""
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


def verifier(nom, entree, retour, pnj, segments, bouches):
    obj = json.loads((GROUND / f'{nom}.rsground').read_text(encoding='utf-8-sig'))['Object']
    obstacles = obj['obstacles']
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
    verifier(
        'reverie_defile', entree=(32, 120), retour=(616, 120),
        pnj=[(88, 140), (176, 140), (559, 120), (465, 120)],
        segments=[((88, 140), (176, 140)), ((559, 120), (465, 120))],
        bouches=[
            ([(x, y) for x in (0, 8) for y in range(80, 176, 8)], 'ouest (Passage0)'),
            ([(656, y) for y in range(80, 176, 8)], 'est (Passage1)'),
        ])
    verifier(
        'reverie_lacets', entree=(152, 32), retour=(152, 432),
        pnj=[(152, 56), (128, 400)],
        segments=[((152, 56), (152, 88)), ((152, 88), (144, 96)), ((144, 96), (144, 112)),
                  ((144, 112), (112, 144)), ((112, 144), (112, 192)), ((112, 192), (144, 224)),
                  ((144, 224), (152, 224)), ((128, 400), (128, 384)), ((128, 384), (168, 344)),
                  ((168, 344), (200, 312)), ((200, 312), (200, 296)), ((200, 296), (176, 272)),
                  ((176, 272), (152, 272))],
        bouches=[
            ([(x, 0) for x in range(128, 192, 8)], 'nord (Passage0)'),
            ([(x, 464) for x in range(128, 192, 8)], 'sud (Passage1)'),
        ])


if __name__ == '__main__':
    test_allees()
    print('OK : allées traversables de bout en bout, PNJ et patrouilles sur cases libres.')
