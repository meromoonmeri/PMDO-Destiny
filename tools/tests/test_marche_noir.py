#!/usr/bin/env python3
"""Contrôles statiques du marché noir ; ne remplace pas l'essai dans PMDO."""
from collections import deque
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUND = ROOT / 'game/Data/Ground/reverie_marche_noir.rsground'
MUSIC = ROOT / 'game/Content/Music/Shady Shop.ogg'


def test_market_music_and_walkable_route() -> None:
    ground = json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']
    assert ground['AssetName'] == 'reverie_marche_noir'
    assert ground['Music'] == 'Shady Shop.ogg'
    assert MUSIC.is_file() and MUSIC.read_bytes().startswith(b'OggS')

    # Verrouille des points sentinelles du rendu : murs, deux comptoirs et pilier
    # doivent bloquer ; l'arène centrale doit rester praticable.
    for x, y in ((336, 8), (120, 168), (552, 168), (184, 296), (648, 224)):
        assert ground['obstacles'][x // 8][y // 8]['Tags'], f"obstacle traversable à {(x, y)}"
    assert ground['obstacles'][336 // 8][224 // 8]['Tags'] == 0

    # Les cellules ouvertes au pied de la pile sud-ouest doivent bloquer.
    for x in (19, 20):
        for y in range(37, 44):
            assert ground['obstacles'][x][y]['Tags'], f"pile sud-ouest traversable à {(x, y)}"
    fouinar = next(c for c in ground['Entities'][0]['MapChars'] if c['EntName'] == 'Fouinar')
    assert fouinar['serializationLoc'] == {'X': 232, 'Y': 336}

    # L'étal d'Ectoplasma a été décalé d'une cellule vers la droite : le
    # personnage et les deux rangées du comptoir doivent rester alignés.
    ectoplasma = next(c for c in ground['Entities'][0]['MapChars'] if c['EntName'] == 'Ectoplasma')
    assert ectoplasma['serializationLoc'] == {'X': 128, 'Y': 138}
    counter = ground['Layers'][2]['Tiles']
    for y in (19, 20):
        assert not counter[10][y]['Layers']
        assert counter[22][y]['Layers'], f"comptoir d'Ectoplasma non décalé à droite (rangée {y})"

    # La grille d'obstacles est en cellules de 8 px ; on modélise le joueur
    # par une boîte de 16 × 16 px et on vérifie le raccord entrée -> retour.
    obstacles = ground['obstacles']
    width, height = len(obstacles), len(obstacles[0])
    entities = ground['Entities'][0]
    blocks = [
        (obj['Collider']['X'], obj['Collider']['Y'],
         obj['Collider']['Width'], obj['Collider']['Height'])
        for obj in entities['GroundObjects'] if not obj['Passable']
    ]

    def free(x: int, y: int) -> bool:
        if not (0 <= x <= width * 8 - 16 and 0 <= y <= height * 8 - 16):
            return False
        for gx in range(x // 8, (x + 15) // 8 + 1):
            for gy in range(y // 8, (y + 15) // 8 + 1):
                if obstacles[gx][gy]['Tags']:
                    return False
        return not any(
            x < bx + bw and x + 16 > bx and y < by + bh and y + 16 > by
            for bx, by, bw, bh in blocks
        )

    markers = {marker['EntName']: marker for marker in entities['Markers']}
    start = (markers['entrance']['Collider']['X'], markers['entrance']['Collider']['Y'])
    finish = (markers['retour']['Collider']['X'], markers['retour']['Collider']['Y'])
    assert free(*start) and free(*finish)
    visited = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            point = (x + dx, y + dy)
            if point not in visited and free(*point):
                visited.add(point)
                queue.append(point)
    assert finish in visited, 'le passage entre les deux marqueurs est bloqué'

    # Vérifie aussi que chaque personnage reste approchable dans une portée
    # conservatrice de 24 px (modèle de dialogue, à confirmer en jeu).
    for character in entities['MapChars']:
        npc = character['serializationLoc']
        close_enough = any(
            max(0, abs(x - npc['X']) - 16) + max(0, abs(y - npc['Y']) - 16) <= 24
            for x, y in visited
        )
        assert close_enough, f"personnage inaccessible : {character['EntName']}"


if __name__ == '__main__':
    test_market_music_and_walkable_route()
    print('OK : musique et raccord entrée-sortie (contrôle statique uniquement).')
