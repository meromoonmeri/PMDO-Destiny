#!/usr/bin/env python3
"""Vérifie le raccord direct et aller-retour Promontoire <-> Rive Est."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AMBIANCES = ('jour', 'aube', 'crepuscule', 'nuit')


def load_zone(name):
    return json.loads((ROOT / f'game/Data/Zone/{name}.json').read_text())['Object']['GroundMaps']


def reachable_player_box(ground, start, goal):
    obstacles = ground['obstacles']
    width, height = len(obstacles) * 8, len(obstacles[0]) * 8

    def free(x, y):
        if x < 12 or y < 0 or x + 16 > width or y + 16 > height:
            return False
        return all(obstacles[gx][gy]['Tags'] == 0
                   for gx in range(x // 8, (x + 15) // 8 + 1)
                   for gy in range(y // 8, (y + 15) // 8 + 1))

    seen = {start}; queue = [start]
    for x, y in queue:
        if goal(x, y): return True
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            p = (x + dx, y + dy)
            if p not in seen and free(*p):
                seen.add(p); queue.append(p)
    return False


def test_direct_promont_rive_route():
    promont_maps = set(load_zone('falaise_promontoire'))
    reverie_maps = set(load_zone('reverie'))
    for amb in AMBIANCES:
        prom = f'falaise_promontoire_{amb}'
        rive = f'rive_est_reverie_{amb}'
        prom_script = (ROOT / f'game/Data/Script/destiny/ground/{prom}/init.lua').read_text()
        rive_script = (ROOT / f'game/Data/Script/destiny/ground/{rive}/init.lua').read_text()
        prom_obj = json.loads((ROOT / f'game/Data/Ground/{prom}.rsground').read_text())['Object']
        rive_obj = json.loads((ROOT / f'game/Data/Ground/{rive}.rsground').read_text())['Object']

        assert prom in promont_maps and rive in reverie_maps
        assert f"GAME:EnterGroundMap('reverie','{rive}','pont')" in prom_script, f'{prom}: sortie droite incorrecte'
        assert "aller('falaise_promontoire',meteo_reverie.CartePromontoire(),'entrance_plateau')" in rive_script, f'{rive}: retour ouest incorrect'
        assert "pont_reverie_" not in prom_script and "pont_reverie_" not in rive_script, 'l’itinéraire repasse par la carte-pont redondante'
        prom_markers = {m['EntName']: m for m in prom_obj['Entities'][0]['Markers']}
        rive_markers = {m['EntName']: m for m in rive_obj['Entities'][0]['Markers']}
        assert 'pont' in rive_markers, f'{rive}: marqueur pont absent'
        assert 'entrance_plateau' in prom_markers, f'{prom}: marqueur de retour absent'
        # PassageReseau est ajouté par Init à droite du sentier; vérifier ses coordonnées.
        assert "installer_sortie(map,'PassageReseau',464, 232, 8, 64)" in prom_script
        prom_start = prom_markers.get('entrance', prom_markers['Main_Entrance_Marker'])['Collider']
        rive_start = rive_markers['pont']['Collider']
        assert reachable_player_box(prom_obj, (prom_start['X'], prom_start['Y']),
                                    lambda x, y: x + 16 > 464 and x < 472 and y + 16 > 232 and y < 296), f'{prom}: sortie droite inaccessible'
        assert reachable_player_box(rive_obj, (rive_start['X'], rive_start['Y']),
                                    lambda x, y: x >= 560 and 180 < y < 330), f'{rive}: sentier vers l’est inaccessible'
        assert not any(g['EntName'] == 'Est' for g in rive_obj['Entities'][0]['GroundObjects']), f'{rive}: sortie droite non désirée'


if __name__ == '__main__':
    test_direct_promont_rive_route()
    print('OK : liaison directe Promontoire ↔ Rive Est, sans étape Pont redondante (4 ambiances).')
