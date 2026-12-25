#!/usr/bin/env python3
"""Vérifie l'animation, les ressources et les passages des cartes Pont/Rive Est."""
from collections import deque
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AMBIANCES = {
    'aube': 'Aube', 'jour': 'Jour', 'crepuscule': 'Crepuscule', 'nuit': 'Nuit'
}


def charge(stem):
    return json.loads((ROOT / f'game/Data/Ground/{stem}.rsground').read_text(encoding='utf-8-sig'))['Object']


def slots(path):
    raw = path.read_bytes()
    tile_size, count = struct.unpack_from('<ii', raw, 0)
    return tile_size, {struct.unpack_from('<iiq', raw, 8 + i * 16)[:2] for i in range(count)}


def reachable(obstacles, start):
    w, h = len(obstacles), len(obstacles[0])
    free = lambda x, y: obstacles[x][y]['Tags'] == 0
    assert free(*start), f'point de départ bloqué: {start}'
    seen, queue = {start}, deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + dx, y + dy)
            if 0 <= p[0] < w and 0 <= p[1] < h and p not in seen and free(*p):
                seen.add(p)
                queue.append(p)
    return seen


def test_pont_rive_animation_and_corridors():
    for amb, bank in AMBIANCES.items():
        ref = charge(f'falaise_promontoire_{amb}')
        ref_anim = ref['Layers'][0]
        for stem in (f'pont_reverie_{amb}', f'rive_est_reverie_{amb}'):
            obj = charge(stem)
            is_rive = stem.startswith('rive_est_')
            # The mirrored Rive has its own mirrored land, road, bridge and
            # foreground layers; Pont remains the two-layer transition map.
            assert len(obj['Layers']) == (6 if is_rive else 2)
            sea, terrain = obj['Layers'][:2]
            path_layer = next((l for l in obj['Layers'] if l['Name'] == 'Chemin Promontoire'), None)
            foreground = next((l for l in obj['Layers'] if l['Name'] == 'Pont Avant-plan'), None)
            assert (foreground is not None) == is_rive
            if foreground:
                assert foreground['Visible'] and foreground['Layer'] == 0
                foreground_cells = [(x, y) for x, col in enumerate(foreground['Tiles'])
                                    for y, cell in enumerate(col) if cell.get('Layers')]
                assert len(foreground_cells) == 4
                assert all(x == 23 and y in (33, 34, 35, 36) for x, y in foreground_cells)
                assert all(frame['Sheet'] == f'Destiny_rive_est_reverie_{amb}'
                           for col in foreground['Tiles'] for cell in col
                           for sub in cell.get('Layers', []) for frame in sub.get('Frames', []))
            assert (path_layer is not None) == is_rive
            if path_layer:
                assert path_layer['Visible'] and path_layer['Layer'] == 0
                path_cells = [(x, y) for x, col in enumerate(path_layer['Tiles'])
                              for y, cell in enumerate(col) if cell.get('Layers')]
                assert 330 <= len(path_cells) <= 370
                assert min(x for x, _ in path_cells) == 16 and max(x for x, _ in path_cells) == 79
                assert min(y for _, y in path_cells) == 30
                assert max(y for _, y in path_cells) == 39
            animated_cells = 0
            sea_cells = set()
            for x, column in enumerate(sea['Tiles']):
                for y, cell in enumerate(column):
                    sublayers = cell.get('Layers') or []
                    if not sublayers:
                        continue
                    sea_cells.add((x, y))
                    animated_cells += 1
                    assert len(sublayers) == 1 and len(sublayers[0]['Frames']) == 12
                    assert sublayers[0]['FrameLength'] == 8
                    expected_sheet = f'Destiny_rive_est_reverie_{amb}' if is_rive else f'Destiny_Promontoire_{bank}'
                    assert all(frame['Sheet'] == expected_sheet for frame in sublayers[0]['Frames'])
            reference_sea = {(x, y) for x, col in enumerate(ref_anim['Tiles'])
                             for y, cell in enumerate(col) if cell.get('Layers')}
            if is_rive:
                expected_sea = {(79 - x, y) for x, y in reference_sea}
                assert sea_cells == expected_sea, 'la mer animée doit être le miroir exact du Promontoire'
                assert animated_cells == 1075
            else:
                assert sea_cells == reference_sea
            # Le fond visuel statique a été dégagé pour montrer ciel, nuages
            # défilants et étoiles animées des mêmes ressources que Promontoire.
            assert all(not terrain['Tiles'][x][y].get('Layers')
                       for x in range(80) for y in range(19))
            bg_layers = obj['Background']['Layers']
            indexes = [entry['BG']['BGAnim']['AnimIndex'] for entry in bg_layers]
            suffix = '_RIVE_EST' if is_rive else ''
            assert indexes[0] == f'FALAISE_PROMONTOIRE_{bank.upper()}_CIEL{suffix}'
            assert indexes[-1] == f'FALAISE_PROMONTOIRE_{bank.upper()}_NUAGES_HORIZON{suffix}'
            west_cloud = next(entry['BG'] for entry in ref['Background']['Layers']
                              if 'NUAGES_HORIZON' in entry['BG']['BGAnim']['AnimIndex'])
            expected_cloud_x = -west_cloud['BGMovement']['X'] if is_rive else west_cloud['BGMovement']['X']
            assert bg_layers[-1]['BG']['BGMovement']['X'] == expected_cloud_x
            assert bg_layers[-1]['BG']['RepeatX'] is True
            if amb in ('aube', 'crepuscule', 'nuit'):
                assert f'FALAISE_PROMONTOIRE_{bank.upper()}_ETOILES{suffix}' in indexes
            for entry in bg_layers:
                name = entry['BG']['BGAnim']['AnimIndex']
                assert (ROOT / f'game/Content/BG/{name}.dir').is_file()

            # Les références de tuiles de l'animation sont toutes résolues.
            atlas_sheet = f'Destiny_rive_est_reverie_{amb}' if is_rive else f'Destiny_Promontoire_{bank}'
            atlas = ROOT / 'game/Content/Tile' / f'{atlas_sheet}.tile'
            tile_size, valid = slots(atlas)
            assert tile_size == 8
            refs = {(f['TexLoc']['X'], f['TexLoc']['Y'])
                    for col in sea['Tiles'] for cell in col for sub in cell.get('Layers', [])
                    for f in sub['Frames']}
            assert refs <= valid
            if path_layer:
                path_atlas = ROOT / f'game/Content/Tile/Destiny_rive_est_reverie_{amb}.tile'
                path_tile_size, path_valid = slots(path_atlas)
                assert path_tile_size == 8
                path_refs = {(f['TexLoc']['X'], f['TexLoc']['Y'])
                             for col in path_layer['Tiles'] for cell in col
                             for sub in cell.get('Layers', []) for f in sub['Frames']}
                assert path_refs and path_refs <= path_valid
                assert all(f['Sheet'] == f'Destiny_rive_est_reverie_{amb}'
                           for col in path_layer['Tiles'] for cell in col
                           for sub in cell.get('Layers', []) for f in sub['Frames'])

            obs = obj['obstacles']
            assert len(obs) == 80 and all(len(c) == 64 for c in obs)
            # Le pont relie ses deux bords; la rive garde l'accès au chemin ouvert.
            if stem.startswith('pont_'):
                seen = set()
                for y in (35, 36):
                    if obs[0][y]['Tags'] == 0:
                        seen |= reachable(obs, (0, y))
                assert any((79, y) in seen for y in (35, 36)), "pont bloqué d'un bord à l'autre"
            else:
                seen = reachable(obs, (5, 36))  # Main_Entrance_Marker (40, 288 px)
                assert any((x, y) in seen for x in range(70, 77) for y in (35, 36)), 'chemin de rive bloqué'

    # Les collisions restent identiques dans les quatre variantes de chaque lieu.
    for place in ('pont_reverie', 'rive_est_reverie'):
        baseline = charge(f'{place}_aube')['obstacles']
        for amb in ('jour', 'crepuscule', 'nuit'):
            assert charge(f'{place}_{amb}')['obstacles'] == baseline


if __name__ == '__main__':
    test_pont_rive_animation_and_corridors()
    print('OK : 8 ambiances animées, références résolues, passages libres, collisions stables.')
