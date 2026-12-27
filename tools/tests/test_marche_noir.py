#!/usr/bin/env python3
"""Contrôles statiques du marché noir ; ne remplace pas l'essai dans PMDO."""
from collections import deque
import json
import re
import struct
from pathlib import Path
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import render_ground_moteur as renderer
GROUND = ROOT / 'game/Data/Ground/reverie_marche_noir.rsground'
MUSIC = ROOT / 'game/Content/Music/Shady Shop.ogg'
REFERENCE = ROOT / 'tools/tests/fixtures/marche-noir-sol-reference.png'
BASE_OBSTACLES = ROOT / 'tools/tests/fixtures/marche-noir-obstacles-base.json'


def test_market_music_and_walkable_route() -> None:
    ground = json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']
    assert ground['AssetName'] == 'reverie_marche_noir'
    # RogueEssence ne se contente pas des Tags : chaque case doit avoir son
    # rectangle Bounds sérialisé comme sur WaterfallVillageCapital.
    for gx, column in enumerate(ground['obstacles']):
        for gy, cell in enumerate(column):
            assert cell.get('Bounds') == {'X': gx * 8, 'Y': gy * 8, 'Width': 8, 'Height': 8}, (gx, gy)
            assert cell.get('Tags') in (0, 1)
    assert ground['Music'] == 'Shady Shop.ogg'
    assert MUSIC.is_file() and MUSIC.read_bytes().startswith(b'OggS')

    # Les caisses/barils et les ombres des quatre zones annotées ont été
    # retirés par les tuiles source; l'aperçu doit y correspondre au sol propre.
    removed_layers = {'Correction Ombres Caisses', 'Fond des caisses', 'Caisses complètes'}
    assert not (removed_layers & {layer['Name'] for layer in ground['Layers']})
    assert struct.unpack_from('<i', (ROOT / 'game/Content/Tile/Destiny_reverie_marche_noir.tile').read_bytes(), 0)[0] == 8
    rendered, orphan_cells = renderer.rendu(renderer.prepare(ground), 0)
    assert orphan_cells == 0
    reference = Image.open(REFERENCE).convert('RGBA')
    assert reference.size == rendered.size == (672, 448)
    actual = np.asarray(rendered)
    clean = np.asarray(reference)
    mask = np.zeros((448, 672), dtype=bool)
    sx, sy = 862 / 672, 578 / 448
    ellipses = (
        (112.5, 416.0, 64.0, 56.0),
        (778.0, 322.0, 136.0, 86.0),
        (165.5, 520.5, 133.0, 64.0),
        (769.5, 517.0, 112.0, 101.0),
    )
    for gx in range(84):
        for gy in range(56):
            px, py = (gx * 8 + 4) * sx, (gy * 8 + 4) * sy
            if any(((px-cx)/rx)**2 + ((py-cy)/ry)**2 <= 1 for cx,cy,rx,ry in ellipses):
                mask[gy*8:(gy+1)*8, gx*8:(gx+1)*8] = True
    assert np.array_equal(actual[mask], clean[mask]), 'les zones marquées doivent correspondre au sol propre sans caisses/ombres'
    before = json.loads(BASE_OBSTACLES.read_text(encoding='utf-8'))
    expected_obstacles = json.loads(json.dumps(before['obstacles']))
    for gx, column in enumerate(expected_obstacles):
        for gy, cell in enumerate(column):
            cell['Bounds'] = {'X': gx * 8, 'Y': gy * 8, 'Width': 8, 'Height': 8}
    for gx in range(36, 48):
        expected_obstacles[gx][18]['Tags'] = 1
    for gx in (19, 20):
        for gy in range(37, 44):
            expected_obstacles[gx][gy]['Tags'] = 0
    brazier_footprints = (
        (range(30, 34), range(19, 22)),
        (range(50, 54), range(19, 22)),
        (range(29, 34), range(43, 46)),
        (range(50, 55), range(43, 46)),
    )
    for xs, ys in brazier_footprints:
        for gx in xs:
            for gy in ys:
                expected_obstacles[gx][gy]['Tags'] = 1
    assert ground['obstacles'] == expected_obstacles, 'seuls les pieds des braseros, le comptoir et l’ancienne pile doivent être corrigés'
    assert all(ground['obstacles'][gx][gy]['Tags'] for gx in range(9, 23) for gy in range(16, 22)), 'comptoir gauche traversable'
    assert all(ground['obstacles'][gx][gy]['Tags'] for gx in range(36, 48) for gy in range(16, 19)), 'comptoir central traversable'
    assert all(ground['obstacles'][gx][gy]['Tags'] for gx in range(61, 74) for gy in range(16, 22)), 'comptoir droit traversable'
    assert all(not ground['obstacles'][gx][gy]['Tags'] for gx in (19, 20) for gy in range(37, 44)), 'collision invisible après retrait de la pile'
    for xs,ys in brazier_footprints:
        assert all(ground['obstacles'][gx][gy]['Tags'] for gx in xs for gy in ys), 'pied de brasero traversable'
    for xs in (range(23, 29), range(55, 61)):
        assert all(ground['obstacles'][gx][gy]['Tags'] for gx in xs for gy in range(35, 46)), 'tronc/pilier traversable'
    reference_alpha = np.asarray(Image.open(REFERENCE).convert('RGBA'))[:,:,3]
    for gx in range(84):
        for gy in range(56):
            if np.all(reference_alpha[gy*8:(gy+1)*8,gx*8:(gx+1)*8] == 0):
                assert ground['obstacles'][gx][gy]['Tags'], f'cellule dans le vide noir non bloquée: {(gx,gy)}'

    # Verrouille des points sentinelles du rendu : murs, deux comptoirs et pilier
    # doivent bloquer ; l'arène centrale doit rester praticable.
    for x, y in ((336, 8), (120, 168), (552, 168), (184, 296), (648, 224)):
        assert ground['obstacles'][x // 8][y // 8]['Tags'], f"obstacle traversable à {(x, y)}"
    assert ground['obstacles'][336 // 8][224 // 8]['Tags'] == 0

    # L’ancienne pile sud-ouest ayant été retirée, son ancienne collision
    # invisible doit également être libérée (vérifiée ci-dessus).
    fouinar = next(c for c in ground['Entities'][0]['MapChars'] if c['EntName'] == 'Fouinar')
    assert fouinar['serializationLoc'] == {'X': 152, 'Y': 336}, 'Fouinar doit être replacé hors du pilier sud-ouest'
    fx, fy = fouinar['serializationLoc']['X'], fouinar['serializationLoc']['Y']
    assert all(not ground['obstacles'][gx][gy]['Tags']
               for gx in range(fx // 8, (fx + 15) // 8 + 1)
               for gy in range(fy // 8, (fy + 15) // 8 + 1)), 'Fouinar doit apparaître sur quatre cellules libres'
    scene = (ROOT / 'game/Data/Script/destiny/souterrain_scene.lua').read_text(encoding='utf-8')
    assert "if hero then hero.CollisionDisabled=false end" in scene, 'les collisions du joueur doivent être réactivées à l’entrée'

    # L'étal d'Ectoplasma a été décalé d'une cellule vers la droite : le
    # personnage et les deux rangées du comptoir doivent rester alignés.
    # Le marchand est collé à la face avant du comptoir (bas de sa boîte =
    # face avant, y=176) : le moteur cherche l'interlocuteur dans la boîte
    # du joueur décalée d'1 px, un écart rendrait le dialogue impossible.
    ectoplasma = next(c for c in ground['Entities'][0]['MapChars'] if c['EntName'] == 'Ectoplasma')
    # Y=128 (et non 160) : le bloc du marchand est allongé vers le nord
    # (Collider 16x48, bas de boîte toujours sur la face avant en y=176) pour
    # remonter le centre du sprite de 16 px ; sinon la bande du comptoir en
    # Premier plan (rangées 19-20, y152-167) ne laissait voir que ses pieds.
    assert ectoplasma['serializationLoc'] == {'X': 128, 'Y': 128}
    assert ectoplasma['Collider'] == {'X': 0, 'Y': 0, 'Width': 16, 'Height': 48}
    counter_layer = next(layer for layer in ground['Layers'] if layer['Name'] == 'Premier plan')
    counter = counter_layer['Tiles']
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
    # Les MapChars immobiles du marché ont aussi leur boîte de collision;
    # leur ancien alignement fermait le passage vers Mimiqui.
    for character in entities['MapChars']:
        if character.get('CollisionDisabled'):
            continue
        loc = character['serializationLoc']
        collider = character.get('Collider', {'X': 0, 'Y': 0, 'Width': 16, 'Height': 16})
        blocks.append((loc['X'] + collider['X'], loc['Y'] + collider['Y'],
                       collider['Width'], collider['Height']))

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

    # Les deux protagonistes ont un départ libre à l'entrée; leurs boîtes de
    # 16x16 ne doivent ni commencer dans un obstacle ni pouvoir traverser un
    # comptoir (la grille moteur est la même pour héros et compagnon).
    assert free(*start) and free(start[0] + 16, start[1])
    assert (start[0] + 16, start[1]) in visited

    # Le trio du tapis se tient contre sa table : Cornebre/Roublenard au nord,
    # Gloupti/Scorvol assis sur la table, Farfuret/Tenefix au sud.
    expected_crowd = {'Cornebre': (251, 208), 'Gloupti': (232, 224), 'Farfuret': (251, 248),
                      'Roublenard': (397, 208), 'Scorvol': (424, 224), 'Tenefix': (397, 248)}
    for name, point in expected_crowd.items():
        actor = next(c for c in entities['MapChars'] if c['EntName'] == name)
        assert (actor['serializationLoc']['X'], actor['serializationLoc']['Y']) == point, name
    # Gloupti et Scorvol sont assis sur la table : leur boîte 16x16 est
    # entièrement dans les cases solides de la table.
    for name in ('Gloupti', 'Scorvol'):
        loc = next(c for c in entities['MapChars'] if c['EntName'] == name)['serializationLoc']
        assert all(obstacles[gx][gy]['Tags']
                   for gx in range(loc['X'] // 8, (loc['X'] + 15) // 8 + 1)
                   for gy in range(loc['Y'] // 8, (loc['Y'] + 15) // 8 + 1)), name

    # Chaque marchand se tient derrière son comptoir, face au sud, collé à la
    # face avant : le bas de sa boîte est exactement sur la face avant des
    # cases solides du comptoir, et une position joueur atteignable au sud du
    # comptoir touche cette boîte (le moteur détecte l'interlocuteur dans la
    # boîte du joueur avancée d'1 px vers l'avant).
    #
    # Correction visuelle (audit collisions §1.5) : le moteur dessine le
    # Premier plan APRÈS les acteurs ; avec une boîte 16x16, le sprite du
    # marchand était centré sur la bande du comptoir (Ectoplasma/Mimiqui :
    # rangées 19-20 ; Corboss : 16-17) et n'en dépassait que les pieds.
    # La boîte est donc allongée vers le nord (16x48, même bas collé à la
    # face avant) : le centre du sprite remonte de 16 px, tête et yeux
    # passent au-dessus de la bande, le bas du sprite reste caché derrière
    # le comptoir. Dialogue et raccord BFS inchangés (empreinte dans les
    # cases déjà solides du comptoir).
    # (position, hauteur du Collider, face avant, centre du sprite attendu)
    marchands = {'Ectoplasma': ((128, 128), 48, 176, 152),
                 'Corboss': ((328, 104), 48, 152, 128),
                 'Mimiqui': ((536, 128), 48, 176, 152)}
    for name, (point, collider_h, front, centre_y) in marchands.items():
        character = next(c for c in entities['MapChars'] if c['EntName'] == name)
        npc = character['serializationLoc']
        assert character['serializationDir'] == 0, f"{name} doit regarder vers la clientèle"
        assert (npc['X'], npc['Y']) == point, f"{name} mal replacé: {(npc['X'], npc['Y'])}"
        assert character['Collider'] == {'X': 0, 'Y': 0, 'Width': 16, 'Height': collider_h}, name
        assert npc['Y'] + collider_h == front, f"{name} n'est pas collé à la face avant de son comptoir"
        assert npc['Y'] + collider_h // 2 == centre_y, f"{name} : centre du sprite mal remonté"
        assert all(obstacles[gx][gy]['Tags']
                   for gx in range(npc['X'] // 8, (npc['X'] + 15) // 8 + 1)
                   for gy in range(npc['Y'] // 8, (npc['Y'] + collider_h - 1) // 8 + 1)), f"{name} hors des cases de son comptoir"
        contact = [(x, y) for (x, y) in visited
                   if y == front and x < npc['X'] + 16 and x + 16 > npc['X'] and free(x, y)]
        assert contact, f"aucune position de dialogue au sud du comptoir de {name}"

    # Le script réactive la collision du héros à l'entrée, mais le compagnon
    # suiveur doit rester non bloquant : un corps solide + son IA de suivi
    # deadlockent les couloirs étroits des allées (vérifié en jeu au Défilé).
    scene = (ROOT / 'game/Data/Script/destiny/souterrain_scene.lua').read_text(encoding='utf-8')
    assert 'hero.CollisionDisabled=false' in scene
    assert 'partner.CollisionDisabled=true' in scene

    # Cinématique d'entrée réécrite (v14) : l'hôte est le Cornebre déjà
    # placé sur la carte (251,208), déplacé par trajets alignés ; aucun
    # téléport, aucune création de personnage, aucune collision touchée
    # pendant la scène, et des pauses courtes du guide (<= 30 frames).
    cinematic = scene[scene.index('cinematic_marche = function'):scene.index(' local function go(hero,delta)')]
    assert "local corb = CH('Cornebre')" in cinematic, 'hôte = le Cornebre existant de la carte'
    for forbidden in ('TeleportTo', 'CreateCharacter', 'AddMapChar', 'RemoveCharacter',
                      'CollisionDisabled', 'ligne_libre', 'attendre_a'):
        assert forbidden not in cinematic, forbidden
    assert 'marcher(corb, 251, 208' in cinematic, 'Cornebre doit regagner son poste (251,208)'
    pauses = [int(x) for x in re.findall(r'Respirer\((\d+)\)', cinematic)]
    assert pauses and max(pauses) <= 30, pauses
    from executer_lua import run
    run(ROOT / 'tools/tests/test_marche_noir_runtime.lua', ROOT)


if __name__ == '__main__':
    test_market_music_and_walkable_route()
    print('OK : musique et raccord entrée-sortie (contrôle statique uniquement).')
