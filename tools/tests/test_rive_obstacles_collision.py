#!/usr/bin/env python3
"""Collision des obstacles Rive Est et des allées : les .rsground sérialisent
désormais leurs Bounds 8x8 dans le fichier. Le moteur répare aussi les Bounds
vides à la désérialisation (GroundMap.OnDeserializedMethod) en filet de
sécurité ; sans Bounds, findWalls produisait des murs (0,0,0,0) et le joueur
traversait falaises et mer (validé en jeu).

Ce test rejoue la désérialisation + réparation en Python pour les 9 cartes,
et verrouille la présence des deux correctifs moteur (obstacles et cache
GetZone, irrigation par SyncGroundMaps depuis l'Update Rive Est).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUND = ROOT / 'game/Data/Ground'
CARTES = (
    [f'falaise_promontoire_{a}' for a in ('jour', 'aube', 'crepuscule', 'nuit')]
    + [f'rive_est_reverie_{a}' for a in ('jour', 'aube', 'crepuscule', 'nuit')]
    + ['reverie_marche_noir', 'reverie_defile', 'reverie_lacets']
)


def obstacles(nb: str) -> list:
    return json.loads((GROUND / f'{nb}.rsground').read_text(encoding='utf-8'))['Object']['obstacles']


def borne(cell: dict) -> tuple[int, int, int, int]:
    b = cell.get('Bounds') or {}
    return (b.get('X', 0), b.get('Y', 0), b.get('Width', 0), b.get('Height', 0))


def main() -> None:
    for nb in CARTES:
        obs = obstacles(nb)
        murs = 0
        for x, colonne in enumerate(obs):
            for y, cell in enumerate(colonne):
                if cell.get('Tags', 0) <= 0:
                    continue
                murs += 1
                attendu = (x * 8, y * 8, 8, 8)
                # Simulation de OnDeserializedMethod : Bounds vide + Tags>0
                # est reconstruit en tuile 8x8 ; sinon le Bounds sérialisé
                # doit déjà être exactement la tuile (Promontoire, Marché).
                actuel = borne(cell) if borne(cell) != (0, 0, 0, 0) else attendu
                assert actuel == attendu, (nb, x, y, actuel, attendu)
        assert murs > 0, nb
        print(f'{nb} : {murs} murs avec Bounds 8x8 effectifs après réparation')

    # Les Rive Est et les allées sérialisent leurs Bounds 8x8 dans le fichier.
    for nb in [f'rive_est_reverie_{a}' for a in ('jour', 'aube', 'crepuscule', 'nuit')] + ['reverie_defile', 'reverie_lacets']:
        for x, colonne in enumerate(obstacles(nb)):
            for y, cell in enumerate(colonne):
                assert cell.get('Bounds') == {'X': x * 8, 'Y': y * 8, 'Width': 8, 'Height': 8}, (nb, x, y)
    moteur = (ROOT / 'engine/RogueEssence/RogueEssence/Ground/Maps/GroundMap.cs').read_text(encoding='utf-8')
    assert re.search(r'wall\.Bounds = new Rect\(ii \* divSize, jj \* divSize, divSize, divSize\)', moteur), \
        'réparation des Bounds absente de GroundMap.OnDeserializedMethod'

    # Cache zone : GetZone ne doit plus vider le cache sur un hit (le hit
    # retournait l'entrée puis la clearait, forçant un rechargement disque à
    # chaque appel suivant de SyncGroundMaps).
    dm = (ROOT / 'engine/RogueEssence/RogueEssence/Data/DataManager.cs').read_text(encoding='utf-8')
    m = re.search(r'public ZoneData GetZone\(string index\)\s*\{(.*?)\n        \}\n', dm, re.S)
    assert m, 'GetZone introuvable'
    corps = m.group(1)
    assert not re.search(r'TryGetValue\(index, out data\)\)\s*\{\s*zoneCache\.Clear\(\)', corps), \
        'GetZone vide encore le cache sur un hit'
    assert 'zoneCache.Add(index, data);' in corps, 'GetZone ne met pas en cache après chargement'

    print('OK : obstacles Rive Est collisionnent après réparation moteur ; cache GetZone stable.')


if __name__ == '__main__':
    main()
