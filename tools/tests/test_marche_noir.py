#!/usr/bin/env python3
"""Vérifie le marché v16 runtime, ses quatre ambiances et son cheminement."""
from collections import deque
import copy
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import render_ground_moteur as renderer
GROUND = ROOT / 'game/Data/Ground/reverie_marche_noir.rsground'
SCENE = ROOT / 'game/Data/Script/destiny/marche_noir_scene.lua'
LEGACY_ENTRY = ROOT / 'game/Data/Script/destiny/ground/reverie_marche_noir/init.lua'
ZONE = ROOT / 'game/Data/Zone/reverie.json'
ZONE_INDEX = ROOT / 'game/Data/Zone/index.idx'
MAP_SCRIPT_ENTRY = ROOT / 'game/Data/Script/origin/ground/reverie_marche_noir/init.lua'
MUSIC = ROOT / 'game/Content/Music/Shady Shop.ogg'
SOURCE = ROOT / 'artwork/reverie-marche-noir/runtime-map-source'
BASE_OBSTACLES = ROOT / 'tools/tests/fixtures/marche-noir-obstacles-base.json'
MOODS = ('jour', 'aube', 'crepuscule', 'nuit')
CADENCE = {'jour': 9, 'aube': 9, 'crepuscule': 3, 'nuit': 3}


# Rectangles (px) des stands reconstruits en Mission 3 : les bustes et
# comptoirs peints dans les tuiles y ont été remplacés par le fond de
# grotte ; les objets .dir posés par-dessus ne font pas partie du rendu
# de tuiles comparé aux previews sources.
STALL_RECTS_PX = ((88, 64, 224, 192), (280, 48, 400, 168), (464, 64, 624, 192))


def mask_stalls(image):
    image = image.copy()
    for x0, y0, x1, y1 in STALL_RECTS_PX:
        image.paste(Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)), (x0, y0))
    return image


def render_mood(ground_obj: dict, mood: str, tick: int = 0):
    copy_obj = copy.deepcopy(ground_obj)
    layer_index = MOODS.index(mood)
    for i, layer in enumerate(copy_obj['Layers']):
        layer['Visible'] = i == layer_index
    return renderer.rendu(renderer.prepare(copy_obj), tick)


def test_market_runtime_four_ambiences_and_walkability() -> None:
    ground = json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']
    assert ground['AssetName'] == 'reverie_marche_noir'
    assert ground['Music'] == 'Shady Shop.ogg'
    assert MUSIC.is_file() and MUSIC.read_bytes().startswith(b'OggS')
    scene_source = SCENE.read_text(encoding='utf-8')
    entry_source = MAP_SCRIPT_ENTRY.read_text(encoding='utf-8')
    assert "destiny.ground.reverie_marche_noir.init" in entry_source, 'le loader PMDO doit atteindre le script Destiny du GroundMap'
    assert "CH('Teammate1') or CH('Partner')" in scene_source, 'le banc d’essai peut appeler le partenaire Partner'
    assert "local partenaire = CH('Teammate1') or CH('Partner')" in scene_source, 'le mode cinématique doit aussi accepter Partner (repli dans premiere_arrivee)'
    assert "return 'crepuscule' end" in scene_source, 'la première arrivée doit forcer le crépuscule'
    assert 'Par ici… Restez près de moi, je vous conduis au marché noir.' in scene_source, 'Crocorible doit guider le duo, pas le saluer comme des inconnus'
    assert struct_tile_size() == 8

    names = [layer['Name'] for layer in ground['Layers']]
    assert names == [
        '00 Jour — eau animée',
        '01 Aube — eau animée',
        '02 Crépuscule — eau et braseros animés',
        '03 Nuit — eau et braseros animés',
    ]
    assert [layer['Visible'] for layer in ground['Layers']] == [True, False, False, False]
    assert all(len(layer['Tiles']) == 84 and len(layer['Tiles'][0]) == 56 for layer in ground['Layers'])

    # Chaque ambiance doit reproduire exactement le premier frame du preview;
    # le frame suivant valide aussi l'animation intégrée dans les .tile.
    for mood in MOODS:
        source = Image.open(SOURCE / f'{mood}.png')
        source.seek(0)
        expected0 = source.convert('RGBA').copy()
        rendered0, orphans = render_mood(ground, mood, 0)
        assert orphans == 0, f'tuile manquante pour {mood}'
        assert ImageChops.difference(mask_stalls(rendered0.convert('RGBA')), mask_stalls(expected0)).getbbox() is None, f'rendu {mood} différent du preview'
        source.seek(1)
        expected1 = source.convert('RGBA').copy()
        rendered1, orphans = render_mood(ground, mood, CADENCE[mood] * 120)
        assert orphans == 0
        assert ImageChops.difference(mask_stalls(rendered1.convert('RGBA')), mask_stalls(expected1)).getbbox() is None, f'animation {mood} différente du preview'

    # Vérifie que les espaces transparents autour de la salle ne deviennent
    # jamais des cases franchissables.
    alpha = np.asarray(Image.open(SOURCE / 'jour.png').convert('RGBA'))[:, :, 3]
    obstacles = ground['obstacles']
    assert len(obstacles) == 84 and all(len(col) == 56 for col in obstacles)
    # Mission 1 : chaque cellule porte son rectangle de collision 8x8 ; sans
    # Bounds, le moteur voit le Tags mais ne bloque rien en jeu.
    for gx in range(84):
        for gy in range(56):
            assert obstacles[gx][gy]['Bounds'] == {'X': gx * 8, 'Y': gy * 8, 'Width': 8, 'Height': 8}, f'Bounds absent ou faux: {(gx, gy)}'
    for gx in range(84):
        for gy in range(56):
            if np.all(alpha[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8] == 0):
                assert obstacles[gx][gy]['Tags'], f'case dans le vide non bloquée: {(gx, gy)}'

    # Les quatre bases de braseros, les trois comptoirs et les piliers ne sont
    # pas des cases de passage; la zone centrale et les sols de service restent
    # accessibles selon la grille de collisions testée avant le remplacement.
    brazier_footprints = (
        (range(30, 34), range(19, 22)),
        (range(50, 54), range(19, 22)),
        (range(29, 34), range(43, 46)),
        (range(50, 55), range(43, 46)),
        # Pieds des trépieds du bas (centres x266 et x412, pieds y336-343) :
        # sans cette rangée, on traversait les jambes du brasero par le nord.
        (range(31, 35), range(42, 43)),
        (range(50, 53), range(42, 43)),
    )
    for xs, ys in brazier_footprints:
        assert all(obstacles[gx][gy]['Tags'] for gx in xs for gy in ys), 'pied de brasero traversable'
    assert all(obstacles[gx][gy]['Tags'] for gx in range(9, 23) for gy in range(16, 22)), 'comptoir gauche non bloqué'
    assert all(obstacles[gx][gy]['Tags'] for gx in range(36, 48) for gy in range(16, 19)), 'comptoir central non bloqué'
    assert all(obstacles[gx][gy]['Tags'] for gx in range(61, 74) for gy in range(16, 22)), 'comptoir droit non bloqué'
    for xs in (range(23, 29), range(55, 61)):
        assert all(obstacles[gx][gy]['Tags'] for gx in xs for gy in range(35, 46)), 'pilier traversable'
    assert obstacles[336 // 8][224 // 8]['Tags'] == 0, 'piste de circulation centrale bloquée'

    # Les cases de la pile retirée restent libérées (Fouinar peut s'y approcher).
    for gx in (19, 20):
        for gy in range(37, 44):
            assert obstacles[gx][gy]['Tags'] == 0
    fouinar = next(c for c in ground['Entities'][0]['MapChars'] if c['EntName'] == 'Fouinar')
    assert fouinar['serializationLoc'] == {'X': 232, 'Y': 336}

    # Le modèle joueur (16×16) doit pouvoir relier l'entrée au retour et
    # atteindre les marchands et habitants sans traverser les collisions.
    entities = ground['Entities'][0]
    blocks = [
        (obj['Collider']['X'], obj['Collider']['Y'], obj['Collider']['Width'], obj['Collider']['Height'])
        for obj in entities['GroundObjects'] if not obj['Passable']
    ]

    def free(x: int, y: int) -> bool:
        if not (0 <= x <= 84 * 8 - 16 and 0 <= y <= 56 * 8 - 16):
            return False
        for gx in range(x // 8, (x + 15) // 8 + 1):
            for gy in range(y // 8, (y + 15) // 8 + 1):
                if obstacles[gx][gy]['Tags']:
                    return False
        return not any(x < bx + bw and x + 16 > bx and y < by + bh and y + 16 > by
                       for bx, by, bw, bh in blocks)

    # Mission 3 : les trois marchands sont masqués derrière leur buste
    # (objet indépendant, sur tapis, derrière le comptoir PMU) ; leur
    # MapChar reste l'acteur des dialogues. Le joueur interagit depuis
    # la case libre au sud du comptoir.
    marchands = {name: ((152, 136), (328, 112), (528, 136))[i]
                 for i, name in enumerate(('Ectoplasma', 'Corboss', 'Mimiqui'))}
    interactions = {'Ectoplasma': (152, 192), 'Corboss': (328, 176), 'Mimiqui': (528, 192)}
    for name, expected in marchands.items():
        merchant = next(c for c in entities['MapChars'] if c['EntName'] == name)
        position = merchant['serializationLoc']
        assert (position['X'], position['Y']) == expected
        assert merchant['serializationDir'] == 0, f'{name} doit regarder vers le sud (comptoir)'
        assert not free(position['X'], position['Y']), f'{name} devrait être en zone bloquée derrière son comptoir'
        assert free(*interactions[name]), f'case d’interaction inaccessible devant le comptoir de {name}'

    markers = {m['EntName']: m for m in entities['Markers']}
    start = (markers['entrance']['Collider']['X'], markers['entrance']['Collider']['Y'])
    finish = (markers['retour']['Collider']['X'], markers['retour']['Collider']['Y'])
    south_intro = (markers['arrivee_sud']['Collider']['X'], markers['arrivee_sud']['Collider']['Y'])
    assert markers['arrivee_sud']['Collider'] == markers['retour']['Collider']
    assert free(*start) and free(*finish) and free(*south_intro)

    # La zone encadrée dans la capture fournie correspond au sol est du marché.
    # Elle doit pouvoir accueillir un personnage 16×16 et rester connectée au sud.
    for gx in range(63, 73):
        for gy in range(29, 46):
            assert obstacles[gx][gy]['Tags'] == 0, f"zone demandée encore bloquée: {(gx, gy)}"

    def reachable(origin):
        visited = {origin}
        queue = deque([origin])
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
                point = (x + dx, y + dy)
                if point not in visited and free(*point):
                    visited.add(point)
                    queue.append(point)
        return visited

    visited = reachable(start)
    assert finish in visited, 'le trajet entrée ouest → sortie sud est bloqué'
    depuis_sud = reachable(south_intro)
    assert (520, 288) in depuis_sud, 'la zone est n’est pas reliée à l’arrivée sud'
    etapes_visite = ((320, 256), (344, 272), (320, 192), (344, 208), (344, 320), (360, 192),
                     (256, 192), (176, 200), (128, 200), (272, 208), (192, 216), (152, 216), (288, 184), (208, 192),
                     (208, 208), (320, 200), (384, 200), (224, 208), (336, 200), (416, 200), (224, 192), (432, 200),
                     (456, 208), (480, 208), (464, 224), (512, 208), (456, 192), (528, 192),
                     (416, 248), (400, 192), (336, 240))
    assert all(point in depuis_sud for point in etapes_visite), 'une étape de la visite guidée est bloquée'
    depuis_centre = reachable((320, 256))
    assert (128, 200) in depuis_centre and (480, 208) in depuis_centre, 'le tour des comptoirs n’est pas praticable'
    guide = next(c for c in entities['MapChars'] if c['EntName'] == 'Crocorible')
    assert guide['Data']['BaseForm']['Species'] == 'krookodile'
    assert guide['serializationLoc'] == {'X': 344, 'Y': 352} and free(344, 352), 'Crocorible doit accueillir le groupe près de l’entrée'
    assert (344, 352) in depuis_sud, 'Crocorible doit être accessible depuis l’entrée sud'
    for character in entities['MapChars']:
        # Mission 3 : les trois marchands sont derrière leur comptoir
        # (zone bloquée, interaction au toucher du comptoir) ; les autres
        # habitants doivent rester joignables depuis l'allée.
        if character['EntName'] in ('Ectoplasma', 'Corboss', 'Mimiqui'):
            continue
        npc = character['serializationLoc']
        close = any(max(0, abs(x - npc['X']) - 16) + max(0, abs(y - npc['Y']) - 16) <= 24
                    for x, y in visited)
        assert close, f"personnage inaccessible : {character['EntName']}"


LAYER_NAMES = {
    'jour': '00 Jour — eau animée',
    'aube': '01 Aube — eau animée',
    'crepuscule': '02 Crépuscule — eau et braseros animés',
    'nuit': '03 Nuit — eau et braseros animés',
}


def test_four_ambiance_grounds_mission2() -> None:
    """Mission 2 : 4 grounds indépendants dérivés du ground historique.

    Chaque variante porte un seul calque visible ; tuiles, obstacles
    (Bounds inclus), entités, passages et marqueurs sont identiques au
    ground historique reverie_marche_noir, conservé comme repli des
    anciennes sauvegardes. Le rendu de chaque variante doit reproduire
    exactement les previews des 4 ambiances.
    """
    legacy = json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']
    legacy_layers = {layer['Name']: layer for layer in legacy['Layers']}

    for mood in MOODS:
        path = ROOT / f'game/Data/Ground/reverie_marche_noir_{mood}.rsground'
        assert path.is_file(), f'ground manquant: {path.name}'
        obj = json.loads(path.read_text(encoding='utf-8-sig'))['Object']
        assert obj['AssetName'] == f'reverie_marche_noir_{mood}'
        assert obj['Music'] == legacy['Music'] and obj['Name'] == legacy['Name']
        assert [layer['Name'] for layer in obj['Layers']] == [LAYER_NAMES[mood]], f'{mood}: calque unique attendu'
        assert [layer['Visible'] for layer in obj['Layers']] == [True], f'{mood}: calque non visible'
        assert obj['Layers'][0]['Tiles'] == legacy_layers[LAYER_NAMES[mood]]['Tiles'], f'{mood}: tuiles différentes du source'
        assert obj['obstacles'] == legacy['obstacles'], f'{mood}: obstacles (Tags/Bounds) différents du source'
        assert obj['Entities'] == legacy['Entities'], f'{mood}: entités/passages/marqueurs différents du source'

        # Mission 3 : tapis + buste + comptoir indépendants par marchand.
        objets = {o['EntName']: o for o in obj['Entities'][0]['GroundObjects']}
        for vendeur in ('Ectoplasma', 'Corboss', 'Mimikyu'):
            comptoir = objets[f'Comptoir{vendeur}']
            assert comptoir['triggerType'] == 2 and comptoir['Passable'] is False, f'{vendeur}: comptoir tactile bloquant attendu'
            assert comptoir['ObjectAnim']['AnimIndex'].startswith('Guilde_PMU_Cpt_')
            buste = objets[f'Buste{vendeur}']
            assert buste['triggerType'] == 0 and buste['Passable'] is False
            assert buste['ObjectAnim']['AnimIndex'] == f'Destiny_Marche_Buste_{vendeur}'
            tapis = objets[f'Tapis{vendeur}']
            assert tapis['Passable'] is True and 'tapis_embleme' in tapis['ObjectAnim']['AnimIndex']
        # Les .dir des bustes suivent le format projet (PNG prémultiplié + w,h,0,1).
        import struct as _struct
        for vendeur in ('Ectoplasma', 'Corboss', 'Mimikyu'):
            raw = (ROOT / f'game/Content/Object/Destiny_Marche_Buste_{vendeur}.dir').read_bytes()
            n = _struct.unpack_from('<q', raw)[0]
            assert len(raw) == 8 + n + 16
            w, h, d, f = _struct.unpack_from('<iiii', raw, 8 + n)
            assert (w, d, f) == (123, 0, 1) and h > 0

        for tick, frame in ((0, 0), (CADENCE[mood] * 120, 1)):
            source = Image.open(SOURCE / f'{mood}.png')
            source.seek(frame)
            expected = source.convert('RGBA').copy()
            rendered, orphans = renderer.rendu(renderer.prepare(copy.deepcopy(obj)), tick)
            assert orphans == 0, f'tuile manquante pour {mood}'
            assert ImageChops.difference(mask_stalls(rendered.convert('RGBA')), mask_stalls(expected)).getbbox() is None, \
                f'rendu {mood} (variante) différent du preview'

    # Scripts : module partagé, entrées Destiny + loaders origin, gardes M1.
    scene_source = SCENE.read_text(encoding='utf-8')
    assert scene_source.count('GAME:CutsceneMode(true)') == 1, 'un seul armement cinématique dans le module partagé'
    assert scene_source.count('GAME:CutsceneMode(false)') == 1, 'un seul désarmement cinématique dans le module partagé'
    for needle in ('PassageMarcheNoir', 'synchroniser_carte', 'restaurer_passage',
                   'AccesDirectDevSansScenario', "GAME:EnterGroundMap('reverie', attendue, 'entrance')"):
        assert needle in scene_source, f'logique de migration absente du module partagé: {needle}'
    assert "make('legacy')" in LEGACY_ENTRY.read_text(encoding='utf-8'), 'le ground historique doit rester le repli legacy'
    for mood in MOODS:
        entry = ROOT / f'game/Data/Script/destiny/ground/reverie_marche_noir_{mood}/init.lua'
        assert f"make('{mood}')" in entry.read_text(encoding='utf-8'), f'entrée Destiny {mood} absente'
        loader = ROOT / f'game/Data/Script/origin/ground/reverie_marche_noir_{mood}/init.lua'
        assert f'destiny.ground.reverie_marche_noir_{mood}.init' in loader.read_text(encoding='utf-8'), f'loader origin {mood} absent'

    # Zone : les 4 variantes sont ajoutées en fin de liste (les indices des
    # cartes existantes, dont reverie_marche_noir en 17, ne bougent pas) et
    # index.idx reflète exactement la liste de la zone.
    grounds = json.loads(ZONE.read_text(encoding='utf-8-sig'))['Object']['GroundMaps']
    assert grounds[17] == 'reverie_marche_noir', 'le repli legacy doit conserver son index de zone'
    assert grounds[-4:] == [f'reverie_marche_noir_{mood}' for mood in MOODS], 'variantes attendues en fin de GroundMaps'
    index = json.loads(ZONE_INDEX.read_text(encoding='utf-8-sig'))['Object']
    assert index['reverie']['Grounds'] == grounds, 'index.idx désynchronisé de reverie.json'

    # Routage : le réseau entre sur la variante du moment via le helper météo.
    souterrain = (ROOT / 'game/Data/Script/destiny/souterrain_scene.lua').read_text(encoding='utf-8')
    assert 'CarteMarcheNoir()' in souterrain, 'souterrain_scene doit router vers la variante du moment'
    meteo = (ROOT / 'game/Data/Script/destiny/meteo_reverie.lua').read_text(encoding='utf-8')
    assert 'local cartes_marche_noir = {' in meteo and 'function meteo.CarteMarcheNoir()' in meteo
    assert "return 'reverie_marche_noir_crepuscule'" in meteo, 'la première arrivée doit viser le crépuscule'


def struct_tile_size() -> int:
    import struct
    return struct.unpack_from('<i', (ROOT / 'game/Content/Tile/Destiny_reverie_marche_noir.tile').read_bytes(), 0)[0]


if __name__ == '__main__':
    test_market_runtime_four_ambiences_and_walkability()
    test_four_ambiance_grounds_mission2()
    print('OK : 4 ambiances animées, collisions et trajet entrée-sortie vérifiés.')
    print('OK : Mission 2 — 4 grounds du marché identiques au source, zone et routage vérifiés.')
