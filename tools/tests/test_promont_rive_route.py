#!/usr/bin/env python3
"""Vérifie le raccord direct et aller-retour Promontoire <-> Rive Est."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AMBIANCES = ('jour', 'aube', 'crepuscule', 'nuit')


def load_zone(name):
    return json.loads((ROOT / f'game/Data/Zone/{name}.json').read_text())['Object']['GroundMaps']


def reachable_player_box(ground, start, goal, min_x=12):
    obstacles = ground['obstacles']
    width, height = len(obstacles) * 8, len(obstacles[0]) * 8

    def free(x, y):
        if x < min_x or y < 0 or x + 16 > width or y + 16 > height:
            return False
        return all(obstacles[gx][gy]['Tags'] == 0
                   for gx in range(x // 8, (x + 15) // 8 + 1)
                   for gy in range(y // 8, (y + 15) // 8 + 1))

    if not free(*start):
        return False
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
        assert "aller('falaise_promontoire',meteo_reverie.CartePromontoire(),'rive_est')" in rive_script, f'{rive}: retour ouest incorrect'
        assert "pont_reverie_" not in prom_script and "pont_reverie_" not in rive_script, 'l’itinéraire repasse par la carte-pont redondante'
        prom_markers = {m['EntName']: m for m in prom_obj['Entities'][0]['Markers']}
        rive_markers = {m['EntName']: m for m in rive_obj['Entities'][0]['Markers']}
        assert 'pont' in rive_markers, f'{rive}: marqueur pont absent'
        assert rive_markers['pont']['Collider'] == {'X': 8, 'Y': 288, 'Width': 16, 'Height': 16}, f'{rive}: arrivée du pont à son extrémité ouest'
        assert 'entrance_plateau' in prom_markers, f'{prom}: marqueur de retour absent'
        assert 'rive_est' in prom_markers, f'{prom}: marqueur d’arrivée depuis la Rive absent'
        assert prom_markers['rive_est']['Collider'] == {'X': 616, 'Y': 272, 'Width': 16, 'Height': 16}, f'{prom}: arrivée de la Rive à l’extrémité est du pont'
        # PassageReseau est ajouté par Init à l’extrémité du pont; vérifier ses coordonnées.
        assert "installer_sortie(map,'PassageReseau',632, 256, 8, 64)" in prom_script
        prom_start = prom_markers.get('entrance', prom_markers['Main_Entrance_Marker'])['Collider']
        rive_start = rive_markers['pont']['Collider']
        assert reachable_player_box(prom_obj, (prom_start['X'], prom_start['Y']),
                                    lambda x, y: x + 16 > 632 and x < 640 and y + 16 > 256 and y < 320), f'{prom}: extrémité du pont inaccessible'
        assert reachable_player_box(rive_obj, (rive_start['X'], rive_start['Y']),
                                    lambda x, y: x >= 560 and 180 < y < 330, min_x=0), f'{rive}: plateau vers l’est inaccessible'
        # Retour complet : depuis le plateau de la Rive, traverser le pont et
        # atteindre le déclencheur Ouest à son extrémité.
        assert reachable_player_box(rive_obj, (560, 240),
                                    lambda x, y: x < 8 and 248 < y < 376, min_x=0), f'{rive}: retour au déclencheur ouest inaccessible'
        assert not any(g['EntName'] == 'Est' for g in rive_obj['Entities'][0]['GroundObjects']), f'{rive}: sortie droite non désirée'


if __name__ == '__main__':
    test_direct_promont_rive_route()
    print('OK : liaison directe Promontoire ↔ Rive Est, sans étape Pont redondante (4 ambiances).')
